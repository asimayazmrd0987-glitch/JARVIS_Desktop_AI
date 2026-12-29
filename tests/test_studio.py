"""2.0 regressions. No model, browser, microphone or external services needed."""

import json
from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient

from jarvis import instant
from jarvis.memory import Memory
from jarvis.server import create_app


def ask(client, text):
    r = client.post("/v1/chat", json={"text": text})
    assert r.status_code == 200, r.text
    reply = r.json()
    assert reply["elapsed_ms"] >= 0 and reply["spoken"]
    return reply


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Jarvis, what is 18% of 450?", "81,"),
        ("what is 20 percent of 48", "9.6,"),
        ("what is 3 plus 4 times 5", "23,"),
        ("(3+4)*5", "35,"),
        ("calculate 2 ^ 3", "8,"),
        ("1 / 0", "undefined"),
        ("2^99999", "shorter"),
        ("2+3j", None),
        ('__import__("os")', None),
        ("convert 32 f to c", "= 0 c"),
        ("convert 0 c to f", "= 32 f"),
        ("100 degrees celsius to fahrenheit", "= 212 fahrenheit"),
        ("convert 1 mile to km", "1.609344"),
        ("2 hours in minutes", "= 120"),
        ("3 kg in km", "different"),
        ("3.5 kg to g", "3500"),
    ],
)
def test_math(text, expected):
    result = instant.calculate(text.lower().removeprefix("jarvis, ").rstrip("?"))
    if expected is None:
        assert result is None
    else:
        assert expected in result


def test_direct_offline(cfg, headers):
    def blocked(request):
        pytest.fail("No internet or model for direct skills")

    with TestClient(
        create_app(cfg, transport=httpx.MockTransport(blocked)),
        base_url=cfg.base_url,
        headers=headers,
    ) as c:
        for text in [
            "What day is it?",
            "what is the time",
            "convert 2 kg to lb",
            "Jarvis, what is 18% of 450?",
            "Take a note: Launch Day",
            "Find notes about launch",
            "My agenda",
        ]:
            reply = ask(c, text)
            assert reply["route"] == "direct"
        assert "Launch Day" in ask(c, "recall launch")["text"]
        assert c.get("/v1/agenda").json() == []
        assert "Launch Day" not in ask(c, "briefing")["text"]


def test_reminders(client, cfg):
    for q in [
        "Jarvis, remind me in ten minutes to Check Audio.",
        "Remind me to Upload in 2 hours",
        "Set a 5-minute timer",
        "Start a timer for one minute",
    ]:
        assert ask(client, q)["details"][0]["result"]["saved"]
    assert client.get("/v1/reminders").json() == []
    rows = client.get("/v1/agenda").json()
    assert rows == Memory(cfg).agenda()
    assert [i["text"] for i in rows] == [
        "Timer finished",
        "Timer finished",
        "Check Audio",
        "Upload",
    ]
    assert "Check Audio" in ask(client, "Briefing")["text"]
    assert client.delete("/v1/memories/" + str(rows[0]["id"])).is_success
    assert len(Memory(cfg).agenda()) == 3
    assert "between" in ask(client, "set a timer for 0 minutes")["text"]


def test_past_due_agenda(cfg, client):
    m = Memory(cfg)
    item = m.save("Read", datetime.now(UTC) + timedelta(minutes=3))["id"]
    with m.connection() as db:
        db.execute("UPDATE memory SET due=123 WHERE id=?", (item,))
    assert client.get("/v1/agenda").json() == m.due()
    assert client.post(f"/v1/reminders/{item}/ack").is_success
    assert not m.agenda()


def test_site_allowlist(client, monkeypatch):
    launch = Mock()
    monkeypatch.setattr(instant, "browse", launch)
    ask(client, "I want you to open a YouTube for me")
    launch.assert_called_once_with("https://www.youtube.com/")
    ask(client, "Open YouTube and go to the Mr Beast channel")
    launch.assert_called_with("https://www.youtube.com/@MrBeast")
    ask(client, "search GitHub for C++ & Python")
    launch.assert_called_with("https://github.com/search?q=C%2B%2B+%26+Python")
    ask(client, "Search Google for my password")
    assert launch.call_count == 3


def test_disabled(cfg, headers, monkeypatch):
    cfg.desktop_enabled = False
    launch = Mock()
    monkeypatch.setattr(instant, "browse", launch)
    with TestClient(create_app(cfg), base_url=cfg.base_url, headers=headers) as c:
        assert c.post("/v1/chat", json={"text": "open YouTube"}).status_code == 400
        launch.assert_not_called()


def test_modes(cfg, headers):
    messages = []

    def reply(req):
        messages.append(json.loads(req.content))
        return httpx.Response(
            200, json={"message": {"role": "assistant", "content": "Ready, Sir."}, "done": True}
        )

    with TestClient(
        create_app(cfg, transport=httpx.MockTransport(reply)),
        base_url=cfg.base_url,
        headers=headers,
    ) as c:
        assert c.post("/v1/tune", json={"mode": "bad"}).status_code == 422
        for mode, n in [("auto", 384), ("sprint", 128), ("depth", 1024)]:
            assert c.post("/v1/tune", json={"mode": mode}).is_success
            assert c.get("/v1/status").json()["reply_mode"] == mode
            assert ask(c, "Explain recursion")["route"] == mode
            assert messages[-1]["options"]["num_predict"] == n
            assert bool(messages[-1].get("tools")) == (mode != "sprint")
            assert ask(c, "12 / 3")["route"] == "direct"
        assert len(messages) == 3


def test_web_preference_and_private_note(cfg, headers, monkeypatch):
    cfg.web_shortcuts = False
    launch = Mock()
    monkeypatch.setattr(instant, "browse", launch)
    with TestClient(create_app(cfg), base_url=cfg.base_url, headers=headers) as c:
        for text in [
            "Open YouTube and search for guitar lessons",
            "Search for tea on Google",
            "Open Gmail",
        ]:
            assert c.post("/v1/chat", json={"text": text}).status_code == 400
        launch.assert_not_called()
        ask(c, "Take a note: Confirm delivery?")
        assert ask(c, "find notes about delivery")["text"] == "Confirm delivery?"


def test_voice_route(client, monkeypatch):
    launch = Mock()
    monkeypatch.setattr(instant, "browse", launch)
    ask(client, "Jarvis, please open YouTube and then search for Excel tutorials.")
    launch.assert_called_once_with("https://www.youtube.com/results?search_query=Excel+tutorials")
    ask(client, "Find C++ on GitHub")
    launch.assert_called_with("https://github.com/search?q=C%2B%2B")


async def test_voice_turn(cfg):
    from jarvis.brain import Brain
    from jarvis.services import Events
    from jarvis.tools import Router

    events = Events()
    router = Router(cfg, events, Memory(cfg), None)
    brain = Brain(cfg, events, router, None)
    reply = await brain.ask("Jarvis, remind me in five minutes to stretch.", origin="voice")
    assert reply["origin"] == "voice" and reply["route"] == "direct"
    assert router.memory.agenda()[0]["text"] == "stretch"
    assert "stretch" in reply["spoken"]


def test_weather_without_model(client, monkeypatch):
    from jarvis.services import Weather

    async def lookup(self, city):
        assert city == "Chicago"
        return {
            "city": city,
            "current": {"temperature_2m": 11},
            "current_units": {"temperature_2m": "°C"},
        }

    monkeypatch.setattr(Weather, "fetch", lookup)
    assert "11°C" in ask(client, "What is the weather like in Chicago?")["text"]
