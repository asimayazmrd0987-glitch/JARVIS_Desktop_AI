"""Deterministic single-intent commands. Model-independent command routing."""

import re
from datetime import datetime

from .instant import instant

APPS = {
    "browser": "browser",
    "web browser": "browser",
    "terminal": "terminal",
    "vs code": "vscode",
    "vscode": "vscode",
    "visual studio code": "vscode",
    "spotify": "spotify",
}
MEDIA = {
    "play music": "play",
    "resume music": "play",
    "pause music": "pause",
    "pause": "pause",
    "next track": "next",
    "next song": "next",
    "skip track": "next",
    "previous track": "previous",
    "previous song": "previous",
    "volume up": "volume_up",
    "volume down": "volume_down",
    "turn up the volume": "volume_up",
    "turn down the volume": "volume_down",
}


async def quick(text, router, phrase):
    raw = text.strip().replace("’", "'")
    raw = re.sub(r"^(?:hey )?" + re.escape(phrase) + r"\b[ ,]*", "", raw, flags=re.I)
    raw = re.sub(
        r"^(?:please )?(?:could you |can you |would you |i want you to )?(?:please )?",
        "",
        raw,
        flags=re.I,
    )
    if not re.match(r"(?:take a note|save (?:a )?note|remember that)[:, ]+", raw, re.I):
        raw = re.sub(r" please$", "", raw.rstrip("!?. "), flags=re.I)
    s = raw.casefold()
    if s in {
        "what time is it",
        "what's the time",
        "what is the time",
        "time",
        "current time",
        "what is the current time",
        "what time is it now",
        "tell me the time",
    }:
        return f"It is {datetime.now():%I:%M %p}, Sir.", []
    if re.fullmatch(
        r"(?:(?:what is|what's|check|show|show me|read|tell me) )?(?:my |the |my computer\x27s )?(?:current )?(?:cpu(?: and ram)?|ram|memory usage|battery|system (?:status|vitals)|vitals)(?: usage| level| percentage| status)?",
        s,
    ):
        tool = "get_telemetry"
        data = await router.run(tool, {})
        b = data["battery"]
        battery = f"battery {b['percent']} percent" if b else "battery unavailable"
        msg = (
            f"CPU {data['cpu_percent']} percent, RAM {data['ram_percent']} percent, {battery}, Sir."
        )
    elif (m := re.fullmatch(r"(open|start|launch|close|quit) (?:the )?(.+)", s)) and m[2] in APPS:
        closing = m[1] in ("close", "quit")
        tool = "close_app" if closing else "open_app"
        data = await router.run(tool, {"app": APPS[m[2]]})
        msg = (
            f"Please confirm closing {m[2]} on screen, Sir." if closing else f"Opening {m[2]}, Sir."
        )
    elif s in MEDIA:
        tool = "control_media"
        data = await router.run(tool, {"action": MEDIA[s]})
        msg = f"Sent the {s} command, Sir."
    else:
        return await instant(raw, router)
    return msg, [{"name": tool, "result": data}]
