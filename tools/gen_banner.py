"""Renders assets/banner.svg for the cyberkanji GitHub profile.

Why a generator and not a hand-written file: the wordmark is drawn from a bitmap
font (see pixelfont.py), the glitch layers are the same glyphs offset, and the
scanlines are a generated pattern. Three copies of the same strokes typed by hand
go out of sync the first time anyone edits a letter.

Every line of terminal text is pinned with `textLength`, because the SVG is
rendered inside an `<img>` where no webfont can load and the available monospace
face differs by platform. Pinning the width means the typing reveal ends exactly
at the last glyph on Windows, macOS and Linux alike.

    python tools/gen_banner.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixelfont  # noqa: E402

WIDTH = 1280
HEIGHT = 460

BG = "#080808"
PANEL = "#0b0a0a"
BORDER = "#211d1d"
RED = "#c0392b"
RED_HOT = "#e8543f"
TEXT = "#c8c8b8"
MID = "#999977"
DIM = "#666655"
PINK = "#ff8fb8"
PINK_SOFT = "#ffc9dc"

MONO = (
    "ui-monospace, 'Cascadia Mono', 'SF Mono', Menlo, Consolas, "
    "'DejaVu Sans Mono', monospace"
)

CHROME = 46
MARK_SCALE = 12
MARK_TRACKING = 2
MARK_TEXT = "kanji"

# Each entry: (prefix, body, prefix colour, body colour, delay seconds).
# Timings are deliberately tight: the whole reveal has to be finished before a
# visitor has read the tagline. Anything that runs past about four seconds is
# text they never see, because the eye has already moved to the repositories.
LINES = [
    ("$ ", "whoami", RED, TEXT, 1.1),
    ("", "kanji -- systems developer, reverse engineer, pentester", DIM, MID, 1.5),
    ("$ ", "ls ~/projects", RED, TEXT, 2.2),
    ("", "kagi   meido   oni   shinigami", DIM, TEXT, 2.5),
    ("$ ", "cat ./currently", RED, TEXT, 3.1),
    ("", "fuzzing windows kernel drivers one engine per execution", DIM, MID, 3.4),
]

# The README renders the banner at roughly two thirds of its natural width, so
# the body is set larger than a terminal would be: at 20px it still lands near
# 13px on the profile page instead of turning into grey mush.
BODY_FONT = 20
BODY_CHAR = BODY_FONT * 0.47
LINE_HEIGHT = 28
BODY_TOP = 240
BODY_LEFT = 92


def chrome() -> str:
    dots = []
    for index, colour in enumerate(("#5b2620", "#5b4a20", "#2c4a26")):
        dots.append(
            f'<circle cx="{30 + index * 21}" cy="{CHROME / 2:.0f}" r="6" fill="{colour}"/>'
        )
    return f"""
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{CHROME}" rx="12" fill="#0d0c0c"/>
  <rect x="0.5" y="{CHROME - 12}" width="{WIDTH - 1}" height="12" fill="#0d0c0c"/>
  <line x1="0" y1="{CHROME}" x2="{WIDTH}" y2="{CHROME}" stroke="{BORDER}"/>
  {''.join(dots)}
  <text x="{WIDTH / 2}" y="28" text-anchor="middle" font-family="{MONO}" font-size="13"
        fill="{DIM}">kanji@bench: ~/projects</text>
  <text x="{WIDTH - 30}" y="28" text-anchor="end" font-family="{MONO}" font-size="12"
        fill="#4a4a42">zsh</text>
"""


def wordmark() -> str:
    """Three copies of the same glyphs: body, glow, and two glitch offsets."""
    width = pixelfont.measure(MARK_TEXT, MARK_SCALE, MARK_TRACKING)
    x = (WIDTH - width) / 2
    y = 74

    glyphs = pixelfont.rects(MARK_TEXT, x, y, MARK_SCALE, TEXT, MARK_TRACKING)
    hot = pixelfont.rects(MARK_TEXT, x, y, MARK_SCALE, RED_HOT, MARK_TRACKING)
    pink = pixelfont.rects(MARK_TEXT, x, y, MARK_SCALE, PINK, MARK_TRACKING)

    # The caret after the mark, sized to one cell and blinking on the same beat
    # a terminal uses.
    caret_x = x + width + MARK_SCALE
    caret_y = y
    caret_h = pixelfont.HEIGHT * MARK_SCALE

    return f"""
  <g opacity="0.16" filter="url(#soft)">
{glyphs}
  </g>
  <g>
    <animateTransform attributeName="transform" type="translate"
      values="0 0; -3 0; 0 0; 2 0; 0 0; 0 0" keyTimes="0; 0.08; 0.16; 0.22; 0.3; 1"
      dur="5.5s" repeatCount="indefinite"/>
{hot}
  </g>
  <g opacity="0.55">
    <animateTransform attributeName="transform" type="translate"
      values="0 0; 3 0; 0 0; -2 0; 0 0; 0 0" keyTimes="0; 0.06; 0.12; 0.2; 0.28; 1"
      dur="7.3s" repeatCount="indefinite"/>
{pink}
  </g>
{glyphs}
  <rect x="{caret_x:.1f}" y="{caret_y}" width="{MARK_SCALE * 0.62:.1f}" height="{caret_h}"
        fill="{RED_HOT}" opacity="0.9">
    <animate attributeName="opacity" values="0.9;0.9;0;0;0.9" keyTimes="0;0.45;0.5;0.95;1"
             dur="1.15s" repeatCount="indefinite"/>
  </rect>
"""


def tagline() -> str:
    text = "windows internals · kernel drivers · emulation · reverse engineering"
    return f"""
  <text x="{WIDTH / 2}" y="196" text-anchor="middle" font-family="{MONO}" font-size="17"
        fill="{MID}" letter-spacing="1.2">{text}</text>
  <line x1="{(WIDTH - 560) / 2}" y1="218" x2="{(WIDTH + 560) / 2}" y2="218" stroke="{RED}"
        stroke-opacity="0.35"/>
"""


def body() -> str:
    out = []
    for index, (prefix, text, prefix_colour, body_colour, delay) in enumerate(LINES):
        y = BODY_TOP + index * LINE_HEIGHT
        # Width is pinned per line, so the reveal ends on the last glyph no
        # matter which monospace face the viewer has.
        length = len(text) * BODY_CHAR
        total = length + len(prefix) * BODY_CHAR
        clip = f"line{index}"
        out.append(
            f'<clipPath id="{clip}"><rect x="{BODY_LEFT - 4}" y="{y - 24}" '
            f'width="{total + 6:.0f}" height="36">'
            f'<animate attributeName="width" from="0" to="{total + 6:.0f}" '
            f'begin="{delay}s" dur="{max(0.3, len(text) * 0.022):.2f}s" fill="freeze"/>'
            f"</rect></clipPath>"
        )
        out.append(f'<g clip-path="url(#{clip})">')
        x = BODY_LEFT
        if prefix:
            out.append(
                f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{BODY_FONT}" '
                f'textLength="{len(prefix) * BODY_CHAR:.0f}" lengthAdjust="spacing" '
                f'fill="{prefix_colour}">{prefix}</text>'
            )
            x += len(prefix) * BODY_CHAR
        out.append(
            f'<text x="{x:.0f}" y="{y}" font-family="{MONO}" font-size="{BODY_FONT}" '
            f'textLength="{length:.0f}" lengthAdjust="spacing" '
            f'fill="{body_colour}">{text}</text>'
        )
        out.append("</g>")
    return "\n".join(out)


def footer() -> str:
    y = HEIGHT - 28
    return f"""
  <line x1="30" y1="{y - 22}" x2="{WIDTH - 30}" y2="{y - 22}" stroke="{BORDER}"/>
  <text x="34" y="{y}" font-family="{MONO}" font-size="12" fill="{DIM}">cyberkanji.pages.dev</text>
  <text x="{WIDTH - 34}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12"
        fill="#4a4a42">no frameworks · no templates · one bench</text>
"""


def build() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}"
     viewBox="0 0 {WIDTH} {HEIGHT}" role="img"
     aria-label="kanji — systems developer, reverse engineer, pentester">
  <title>kanji</title>
  <defs>
    <filter id="soft" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="10"/>
    </filter>
    <radialGradient id="glow" cx="50%" cy="30%" r="70%">
      <stop offset="0%" stop-color="{RED}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{RED}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" opacity="0.022"/>
    </pattern>
    <linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{RED_HOT}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{RED_HOT}" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="{RED_HOT}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="frame">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="12"/>
    </clipPath>
  </defs>

  <g clip-path="url(#frame)">
    <rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#glow)"/>
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#scan)"/>
    <rect x="0" y="-140" width="{WIDTH}" height="140" fill="url(#sweep)">
      <animate attributeName="y" from="-140" to="{HEIGHT + 40}" dur="7s"
               repeatCount="indefinite"/>
    </rect>
{chrome()}{tagline()}{wordmark()}{body()}{footer()}
  </g>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" fill="none"
        stroke="{BORDER}"/>
</svg>
"""


def main() -> int:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target = os.path.join(root, "assets", "banner.svg")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    svg = build()
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(svg)
    print(f"wrote {target}  ({len(svg)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
