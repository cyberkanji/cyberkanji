"""Renders assets/projects.svg -- the selected-work card.

A markdown table of projects is the single most common thing on a GitHub profile
right after the shields. This replaces it with the same panel language as the
banner: a chrome bar, a numbered row per project, the real description pulled
from the API, and the language the repository is actually written in.

The rows are not links. GitHub serves SVG through an image proxy and strips
interaction, so the card carries the information and a plain link line under it
in the README carries the clicks.

Auth: `GITHUB_TOKEN` if set (the workflow provides one), otherwise the token the
GitHub CLI holds, so the same script works on a workstation.

    python tools/gen_projects.py
"""

import json
import os
import urllib.error
import urllib.request

import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import typeface as T  # noqa: E402
from gen_stats import LANGUAGE_COLOURS, FALLBACK_COLOURS, token  # noqa: E402

LOGIN = os.environ.get("PROFILE_LOGIN", "cyberkanji")

WIDTH = 1000
MARGIN = 40

BG = "#080808"
PANEL = "#0b0a0a"
BORDER = "#211d1d"
RED = "#c0392b"
RED_HOT = "#e8543f"
TEXT = "#e9e3d2"
BONE = "#cfc9b6"
MID = "#999977"
DIM = "#666655"

MONO = (
    "ui-monospace, 'Cascadia Mono', 'SF Mono', Menlo, Consolas, "
    "'DejaVu Sans Mono', monospace"
)

# The order is the argument. Sorted by recency the page would open on whatever
# was touched last; this is the order the work should be read in.
PROJECTS = ["kagi", "meido", "oni", "shinigami"]

ROW_HEIGHT = 104
HEAD_HEIGHT = 84
FOOT_HEIGHT = 42

# Description cells are two lines, fixed. A wrap point that depends on the copy
# would make every row a different height, and a card whose rows breathe by
# however wordy a repository description happens to be reads as a mistake.
DESC_LIMIT = 96
DESC_CHAR = 7.3


def fetch(name, bearer):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{LOGIN}/{name}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "cyberkanji-profile",
            **({"Authorization": f"Bearer {bearer}"} if bearer else {}),
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def collect(bearer):
    rows = []
    for name in PROJECTS:
        repo = fetch(name, bearer)
        if repo is None:
            continue
        rows.append(
            {
                "name": repo["name"],
                "description": repo.get("description") or "",
                "language": repo.get("language") or "",
                "stars": repo.get("stargazers_count", 0),
                "private": bool(repo.get("private")),
            }
        )
    return rows


def html_escape(text):
    return (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    )


def chrome() -> str:
    dots = "".join(
        f'<circle cx="{MARGIN + 8 + index * 16}" cy="{HEAD_HEIGHT / 2 - 22:.0f}" r="4.5" fill="{colour}"/>'
        for index, colour in enumerate(("#5b2620", "#5b4a20", "#2c4a26"))
    )
    return f"""
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="34" fill="#100e0e"/>
  <line x1="0" y1="34" x2="{WIDTH}" y2="34" stroke="{BORDER}"/>
  {dots}
  <text x="{WIDTH / 2}" y="23" text-anchor="middle" font-family="{MONO}" font-size="11"
        fill="{DIM}" letter-spacing="0.8">~/work</text>
  <text x="{WIDTH - MARGIN}" y="23" text-anchor="end" font-family="{MONO}" font-size="10.5"
        fill="#454540" letter-spacing="1">public</text>
"""


def wrap(text, limit):
    """Greedy two-line wrap. Anything past the second line is ellipsized."""
    words = text.split()
    lines, current, index = [], "", 0
    while index < len(words) and len(lines) < 2:
        word = words[index]
        trial = f"{current} {word}".strip()
        if len(trial) <= limit:
            current = trial
            index += 1
            continue
        if not current:
            current = word[: limit - 1] + "..."
            index = len(words)
            break
        lines.append(current)
        current = ""
    if current and len(lines) < 2:
        lines.append(current)
    elif current:
        lines.append(current)
    if index < len(words) and lines:
        lines[-1] = lines[-1][: limit - 1].rstrip(" ,;:-") + "..."
    return lines or [""]


def row(index, entry, y):
    colour = LANGUAGE_COLOURS.get(entry["language"]) or FALLBACK_COLOURS[index % len(FALLBACK_COLOURS)]
    face = T.Face(T.SHOW_FACE)
    title = face.run(entry["name"], size=40, tracking=0.8)
    number = f"{index + 1:02d}"
    text_x = MARGIN + 62

    stars = entry["stars"]
    meta = entry["language"]
    meta_x = WIDTH - MARGIN
    dot = (
        f'<circle cx="{meta_x - 7.5 * len(meta) - 14:.1f}" cy="{y + 40.5:.1f}" r="3.5" '
        f'fill="{colour}"/>'
        if entry["language"]
        else ""
    )
    star_text = (
        f'<text x="{WIDTH - MARGIN}" y="{y + 66}" text-anchor="end" font-family="{MONO}" '
        f'font-size="11" fill="{DIM}">{stars} star{"s" if stars != 1 else ""}</text>'
        if stars
        else ""
    )

    lines = wrap(entry["description"], DESC_LIMIT)
    described = "".join(
        f'<text x="{text_x}" y="{y + 46 + line_index * 19}" font-family="{MONO}" '
        f'font-size="13" fill="{MID}" textLength="{len(line) * DESC_CHAR:.0f}" '
        f'lengthAdjust="spacing">{html_escape(line)}</text>'
        for line_index, line in enumerate(lines)
    )

    return f"""
  <g>
    <text x="{MARGIN}" y="{y + 6}" font-family="{MONO}" font-size="12" fill="{DIM}"
          letter-spacing="1.4">{number}</text>
    <g fill="{BONE}">{T.emit(title, text_x, y + 10)}</g>
    {described}
    {dot}
    <text x="{meta_x}" y="{y + 44}" text-anchor="end" font-family="{MONO}"
          font-size="11" fill="{DIM}" letter-spacing="0.6">{meta}</text>
    {star_text}
  </g>
"""


def build(rows):
    count = len(rows)
    height = HEAD_HEIGHT + count * ROW_HEIGHT + FOOT_HEIGHT
    heading = T.Face(T.SHOW_FACE).run("selected work", size=30, tracking=1.1)
    head = f"""
  <g fill="{TEXT}">{T.emit(heading, MARGIN - 1, HEAD_HEIGHT - 12)}</g>
  <text x="{WIDTH - MARGIN}" y="{HEAD_HEIGHT - 20}" text-anchor="end" font-family="{MONO}"
        font-size="11.5" fill="{DIM}">{count} repositories · in reading order</text>
  <line x1="{MARGIN}" y1="{HEAD_HEIGHT}" x2="{WIDTH - MARGIN}" y2="{HEAD_HEIGHT}"
        stroke="{BORDER}"/>
"""
    body = "".join(
        row(index, entry, HEAD_HEIGHT + index * ROW_HEIGHT + 26)
        + (
            f'<line x1="{MARGIN}" y1="{HEAD_HEIGHT + (index + 1) * ROW_HEIGHT}" '
            f'x2="{WIDTH - MARGIN}" y2="{HEAD_HEIGHT + (index + 1) * ROW_HEIGHT}" '
            f'stroke="{BORDER}"/>'
            if index < count - 1
            else ""
        )
        for index, entry in enumerate(rows)
    )
    foot = f"""
  <text x="{MARGIN}" y="{height - 14}" font-family="{MONO}" font-size="11" fill="#43433c"
        letter-spacing="0.6">github.com/{LOGIN}</text>
  <text x="{WIDTH - MARGIN}" y="{height - 14}" text-anchor="end" font-family="{MONO}"
        font-size="11" fill="#43433c" letter-spacing="0.6">all public</text>
"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}"
     viewBox="0 0 {WIDTH} {height}" role="img"
     aria-label="selected work: {" , ".join(entry["name"] for entry in rows)}">
  <title>selected work</title>
  <defs>
    <radialGradient id="wash" cx="18%" cy="0%" r="90%">
      <stop offset="0%" stop-color="{RED}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{RED}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" opacity="0.016"/>
    </pattern>
    <clipPath id="frame">
      <rect x="0" y="0" width="{WIDTH}" height="{height}" rx="10"/>
    </clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{WIDTH}" height="{height}" fill="{BG}"/>
    <rect width="{WIDTH}" height="{height}" fill="url(#wash)"/>
    <rect width="{WIDTH}" height="{height}" fill="url(#scan)"/>
    {chrome()}{head}{body}{foot}
  </g>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="10" fill="none"
        stroke="{BORDER}"/>
</svg>
"""


def main() -> int:
    rows = collect(token())
    if not rows:
        print("no repositories returned", file=sys.stderr)
        return 2
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target = os.path.join(root, "assets", "projects.svg")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    svg = build(rows)
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(svg)
    print(f"wrote {target}  ({len(svg)} bytes)  {len(rows)} repositories")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
