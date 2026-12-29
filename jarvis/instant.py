"""Bounded local skills for typed and transcribed user turns only."""

import ast
import asyncio
import math
import operator
import os
import re
import sys
from datetime import UTC, datetime, timedelta
from urllib.parse import quote_plus

from . import desktop
from .memory import UserError

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}
UNITS = {}
for dimension, names in enumerate(
    (
        [
            (1, "m meter meters metre metres"),
            (1000, "km kilometer kilometers kilometre kilometres"),
            (0.01, "cm centimeter centimeters"),
            (0.001, "mm millimeter millimeters"),
            (1609.344, "mi mile miles"),
            (0.3048, "ft foot feet"),
            (0.0254, "in inch inches"),
            (0.9144, "yd yard yards"),
        ],
        [
            (1, "kg kilogram kilograms kilos"),
            (0.001, "g gram grams"),
            (0.45359237, "lb lbs pound pounds"),
            (0.028349523125, "oz ounce ounces"),
        ],
        [
            (1, "s second seconds"),
            (60, "min minute minutes"),
            (3600, "h hour hours"),
            (86400, "day days"),
        ],
        [
            (1, "l liter liters litre litres"),
            (0.001, "ml milliliter milliliters"),
            (3.785411784, "gal gallon gallons"),
        ],
        [(1, "c celsius"), (5 / 9, "f fahrenheit"), (1, "k kelvin")],
    )
):
    for scale, aliases in names:
        for alias in aliases.split():
            UNITS[alias] = (
                dimension,
                scale,
                32 if alias in ("f", "fahrenheit") else 273.15 if alias in ("k", "kelvin") else 0,
            )


def arithmetic(node):
    if isinstance(node, ast.Constant) and type(node.value) in (float, int):
        result = float(node.value)
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        result = arithmetic(node.operand) * (-1 if isinstance(node.op, ast.USub) else 1)
    elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
        a, b = arithmetic(node.left), arithmetic(node.right)
        if isinstance(node.op, ast.Pow) and (abs(b) > 32 or not b.is_integer()):
            raise ValueError
        result = OPS[type(node.op)](a, b)
    else:
        raise ValueError
    if not math.isfinite(result) or abs(result) > 1e15:
        raise ValueError
    return result


def calculate(s):
    expr = re.sub(r"^(?:what's|what is|how much is|calculate|convert|compute) ", "", s)
    expr = re.sub(r" degrees? |°", " ", expr)
    if m := re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*([a-z]+) (?:in|to|into) ([a-z]+)", expr):
        if m[2] not in UNITS or m[3] not in UNITS:
            return None
        d, scale, zero = UNITS[m[2]]
        other, factor, offset = UNITS[m[3]]
        if d != other:
            return "Those units measure different things, Sir."
        value = (float(m[1]) - zero) * scale / factor + offset
        if not math.isfinite(value):
            return "That number is too large, Sir."
        return f"{m[1]} {m[2]} = {value:.10g} {m[3]}."
    expr = re.sub(r"(?<=\d)\s*(?:percent|%)\s*of\s*", " / 100 * ", expr)
    for word, sign in [
        ("plus", "+"),
        ("minus", "-"),
        ("divided by", "/"),
        ("times", "*"),
        ("multiplied by", "*"),
        ("to the power of", "^"),
        ("x", "*"),
    ]:
        expr = expr.replace(" " + word + " ", sign)
    expr = expr.replace("×", "*").replace("÷", "/").replace("^", "**").strip()
    if not (re.fullmatch(r"[\d .+*/()-]+", expr) and re.search(r"[\d)]\s*[+*/-]", expr)):
        return None
    try:
        if len(expr) > 120:
            raise ValueError
        result = arithmetic(ast.parse(expr, mode="eval").body)
        return f"The answer is {result:.12g}, Sir."
    except ZeroDivisionError:
        return "Division by zero is undefined, Sir."
    except (ValueError, SyntaxError, OverflowError):
        return "Try a shorter expression with numbers and basic operators, Sir."


SITES = {
    "youtube": "https://www.youtube.com/",
    "github": "https://github.com/",
    "gmail": "https://mail.google.com/",
    "google": "https://www.google.com/",
    "google drive": "https://drive.google.com/",
    "google calendar": "https://calendar.google.com/",
}
SEARCH = {
    "youtube": "https://www.youtube.com/results?search_query=",
    "google": "https://www.google.com/search?q=",
    "github": "https://github.com/search?q=",
}


def browse(url):
    try:
        if os.name == "nt":
            os.startfile(url)
        else:
            desktop.execute(["open" if sys.platform == "darwin" else "xdg-open", url])
    except OSError as exc:
        raise UserError("Could not open the default browser.") from exc


NUMBERS = dict(
    zip(
        "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(),
        range(1, 21),
        strict=True,
    )
)
NUMBERS.update(
    {
        "a": 1,
        "an": 1,
        "thirty": 30,
        "forty": 40,
        "fifty": 50,
        "sixty": 60,
        "ninety": 90,
        "twenty five": 25,
        "forty five": 45,
    }
)
DURATION = (
    r"(?P<num>\d+|"
    + "|".join(NUMBERS)
    + r")[ -](?P<unit>seconds?|minutes?|hours?|days?|mins?|secs?)"
)


async def instant(raw, router):
    s = raw.lower()
    if s in {
        "date",
        "today's date",
        "what is today's date",
        "what's today's date",
        "what is the date",
        "what's the date",
        "what day is it",
        "what day is it today",
    }:
        return f"Today is {datetime.now():%A, %B %d, %Y}, Sir.", []
    if result := calculate(s):
        return result, []
    if s in {
        "briefing",
        "morning briefing",
        "give me a briefing",
        "what's next",
        "show my reminders",
        "my agenda",
    }:
        items = await asyncio.to_thread(router.memory.agenda)
        now = datetime.now()
        lines = [f"{now:%A, %B %d • %I:%M %p}."]
        for item in items[:5]:
            due = datetime.fromisoformat(item["due_at"]).astimezone()
            lines.append(f"{due:%a %d, %I:%M %p} — {item['text'][:110]}")
        if not items:
            lines.append("No pending reminders.")
        elif len(items) > 5:
            lines.append("See Planner for more.")
        return "\n".join(lines), []

    async def tool(name, args, fmt):
        data = await router.run(name, args)
        return fmt(data), [{"name": name, "result": data}]

    if m := re.fullmatch(
        r"(?:what(?:'s| is) |show |check )?(?:the )?(?:current )?weather(?: like)?(?: in (.{1,80}))?",
        raw,
        re.I,
    ):

        def weather(d):
            temp = d["current"].get("temperature_2m")
            if temp is None:
                return "Temperature is unavailable right now."
            return f"{d['city']} is at {temp}{d['current_units'].get('temperature_2m', '')} right now, Sir."

        return await tool("get_weather", {"city": m[1] or ""}, weather)
    if m := re.fullmatch(r"(?:take a note|save (?:a )?note|remember that)[:, ]+(.+)", raw, re.I):
        return await tool("save_memory", {"text": m[1]}, lambda d: "Note saved in Memory, Sir.")
    if m := re.fullmatch(
        r"(?:find (?:my )?notes (?:about|on)|search notes for|recall) (.+)", raw, re.I
    ):
        return await tool(
            "recall_memory",
            {"query": m[1]},
            lambda d: "\n".join(i["text"] for i in d["memories"]) or "No matching notes, Sir.",
        )
    timer = re.fullmatch(
        r"(?:(?:set|start) )?(?:(?:a )?timer for |(?:a )?)(?:"
        + DURATION
        + r")(?: (?:focus )?timer)?",
        raw,
        re.I,
    )
    after = re.fullmatch(r"remind me in " + DURATION + r" to (?P<label>.+)", raw, re.I)
    before = re.fullmatch(r"remind me to (?P<label>.+) in " + DURATION, raw, re.I)
    if m := after or before or (timer if "timer" in s else None):
        number = m["num"].lower()
        count = int(number) if number.isdigit() and len(number) <= 8 else NUMBERS.get(number, 0)
        sec = count * dict(s=1, m=60, h=3600, d=86400)[m["unit"][0].lower()]
        if not 1 <= sec <= 365 * 86400:
            return "Choose a duration between one second and one year, Sir.", []
        due = datetime.now(UTC) + timedelta(seconds=sec)
        label = m.groupdict().get("label") or (
            "Focus complete" if "focus" in s else "Timer finished"
        )
        return await tool(
            "save_memory",
            {"text": label, "due_at": due},
            lambda d: f"Set for {due.astimezone():%a, %b %d at %I:%M:%S %p} — {label}.",
        )
    site = re.fullmatch(r"(?:open|go to|launch) (?:a |the )?(.+?)(?: for me)?", s)
    search = re.fullmatch(
        r"search (youtube|google|github) for (.{1,300})",
        raw,
        re.I,
    )
    combined = re.fullmatch(
        r"open (youtube|google|github) and (?:then )?search for (.{1,300})", raw, re.I
    )
    reverse = re.fullmatch(r"(?:find|search for) (.{1,300}) on (youtube|google|github)", raw, re.I)
    url = None
    if site and site[1] in SITES:
        name = site[1]
        url = SITES[name]
    elif search or combined or reverse:
        provider, query = (reverse[2], reverse[1]) if reverse else (combined or search).groups()
        name = provider.lower()
        url = SEARCH[name] + quote_plus(query)
    elif re.fullmatch(
        r"(?:open youtube and )?(?:open|go to) (?:the )?(?:channel )?mr\.? ?beast(?: channel)?(?: on youtube)?",
        s,
    ):
        name = "MrBeast on YouTube"
        url = SITES["youtube"] + "@MrBeast"
    if url:
        if not router.cfg.desktop_enabled:
            raise UserError("Desktop actions are disabled.")
        if not router.cfg.web_shortcuts:
            raise UserError("Web shortcuts are disabled.")
        await asyncio.to_thread(browse, url)
        return f"Sent {name} to your browser, Sir.", []
    return None
