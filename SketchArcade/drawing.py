"""Gemma writes SVG. Only bounded path geometry ever reaches the drawing surface."""
import json
import re
from xml.etree import ElementTree as ET

from .model import function, multimodal

PLAN = """Listen to the drawing request. Assign objects to cards A, B, C. Use the named letters or in order starting with A if no letters. Call draw_cards once. Each value is a short object name only. Use an empty string for every unrequested card."""
TOOL = function("draw_cards", "Choose what to draw on each card.", {k: {"type": "string"} for k in "ABC"})
IDEA = """Turn the user's idea into a tiny original arcade game. Call invent_cast once.
A is the player. B is something A wants to catch. C is something A should dodge.
Invent three different, easy-to-draw subjects that tell a little story. If the user suggests subjects, use them. If asked for characters, ALL THREE must be living characters with personalities. Give each a specific animal or creature and a job. Treat references as inspiration for original designs only. Avoid existing characters, logos and public figures.
For each card give a concrete visual description in 3 to 10 words, starting with the subject. Give each a different silhouette, using simple shapes and expressive faces. No card letters in the descriptions.
title is a playful two to four word game title."""
CAST = function("invent_cast", "Cast three distinctive sketches for the game.",
                {k: {"type": "string"} for k in ("A", "B", "C", "title")})
DRAW = """Draw a simple recognizable black line icon of the following object as inline SVG. White background. Use viewBox="0 0 100 100", stroke="black" stroke-width="3" fill="none". Use only basic shapes (circle, ellipse, rect, polygon, polyline, line and path). Draw large centered with a small margin. Include defining details. No words, no groups, no transforms. Output only the SVG (under 350 tokens).
Object: """


def valid_name(value):
    return isinstance(value, str) and len(value) <= 100 and value.isprintable()


def assignment(trace, tool):
    """Read exactly one named call with exactly the declared string fields."""
    choice, = trace["response"]["choices"]
    call, = choice["message"]["tool_calls"]
    fn = call["function"]
    data = json.loads(fn["arguments"])
    definition = tool["function"]
    if (fn["name"] != definition["name"] or not isinstance(data, dict)
            or data.keys() != definition["parameters"]["properties"].keys()
            or not all(map(valid_name, data.values()))):
        raise ValueError()
    return {k: v.strip() for k, v in data.items()}


def plan(wav):
    trace = multimodal("E2B", wav, b"", PLAN, TOOL)
    try:
        names = assignment(trace, TOOL)
        if not any(names.values()):
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        return {"error": "Gemma missed the request. Try again or type the names."}
    return dict(names=names, trace=trace)


def cast_result(trace):
    try:
        names = assignment(trace, CAST)
        title = names.pop("title")
        if (not title or len(title) > 60 or not all(names.values())
                or len({v.casefold() for v in names.values()}) != 3):
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        return {"error": "Gemma missed a role. Try a more specific setting or character."}
    return dict(names=names, title=title, trace=trace)


def invent(text="", wav=b""):
    if not isinstance(text, str) or len(text) > 500 or bool(text.strip()) == bool(wav):
        return {"error": "Give one spoken or written idea, up to 500 characters."}
    prompt = IDEA if wav else IDEA + "\nIdea: " + text.strip()
    return cast_result(multimodal("E2B", wav, b"", prompt, CAST))


def shape(node):
    tag = node.tag.split("}")[-1]
    def numbers(keys):
        values = [float(node.attrib[k]) for k in keys.split()]
        if not all(abs(x) <= 500 for x in values):
            raise ValueError()
        return values

    if tag == "path":
        d = node.attrib["d"].strip()
        if (not re.fullmatch(r"[Mm][MmZzLlHhVvCcSsQqTtAa0-9.,+\s-]{3,1200}", d)
                or any(float(n) > 500 for n in re.findall(r"[0-9.]+", d))):
            raise ValueError()
        return d
    if tag in ("polyline", "polygon"):
        points = [float(n) for n in re.split(r"[,\s]+", node.attrib["points"].strip())]
        if (not 4 <= len(points) <= 160 or len(points) % 2 or
                not all(abs(n) <= 500 for n in points)):
            raise ValueError()
        return "M" + " ".join(map(str, points)) + ("Z" if tag == "polygon" else "")
    if tag == "line":
        a, b, x, y = numbers("x1 y1 x2 y2")
        return f"M{a} {b}L{x} {y}"
    if tag == "rect":
        x, y, w, h = numbers("x y width height")
        return f"M{x} {y}h{w}v{h}h{-w}Z"
    if tag in ("circle", "ellipse"):
        x, y = numbers("cx cy")
        rx, ry = numbers("r r" if tag == "circle" else "rx ry")
        if min(rx, ry) <= 0:
            raise ValueError()
        return f"M{x-rx} {y}a{rx} {ry} 0 1 0 {2*rx} 0a{rx} {ry} 0 1 0 {-2*rx} 0Z"
    raise ValueError()


def paths(text):
    # Ignore presentation attributes. Never load model output as a document or URL.
    if not isinstance(text, str) or len(text) > 8000 or re.search(r"<![^-]", text):
        raise ValueError()
    start, end = text.index("<svg"), text.index("</svg>")
    root = ET.fromstring(text[start:end+6])
    if root.tag.split("}")[-1] != "svg" or not 1 <= len(root) <= 32 or any(len(n) for n in root):
        raise ValueError()
    return [shape(node) for node in root]


def draw(name):
    if not valid_name(name) or not name.strip():
        return {"error": "Enter a short drawing request."}
    trace = multimodal("E2B", b"", b"", DRAW + name.strip(), max_tokens=1000)
    try:
        strokes = paths(trace["response"]["choices"][0]["message"]["content"])
    except (ET.ParseError, ValueError, KeyError, IndexError, TypeError):
        return dict(error="No usable strokes. Try a simpler description.", trace=trace)
    return dict(paths=strokes, trace=trace)
