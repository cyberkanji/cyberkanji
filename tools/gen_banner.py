"""Renders assets/banner.svg for the cyberkanji GitHub profile.

Monochrome, but not flat: the frame is a radial falloff, the wordmark is a white
to grey vertical gradient, the telemetry card is a plate rather than a hole.
Every stop comes from theme.py, so there is still exactly one palette and no hue
anywhere in it.

The wordmark is FIGlet art -- `kanji` in fraktur, the same picture the portfolio
opens with, made of `8`, `@`, `*`, quotes and backticks. See ascii.py: this
build places every cell itself, in a face with one advance for every glyph, so
the picture cannot fall apart inside GitHub's image proxy and the strokes sit
where the art put them.

The cell mark -- a skull inside a ring, torn by three glitch slices -- sits on
the eyebrow and again as a lockup under the telemetry card.

Every animation is fail-open: the static attribute already holds the finished
state, and SMIL only overrides it. A renderer without SMIL shows the picture.

    python tools/gen_banner.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascii as A  # noqa: E402
import theme as TH  # noqa: E402

WIDTH = 1280
HEIGHT = 760

BG = TH.BG
BORDER = TH.BORDER
BORDER_HI = TH.BORDER_HI
TEXT = TH.TEXT
MID = TH.MID
DIM = TH.DIM
DECOR = TH.DECOR

MONO = TH.MONO

MARGIN = 72

# The art grid. One cell is the width of one character; the face advances 0.6 em
# and a row sits two cells down, so the picture is a terminal at 24 px. Change
# MARK_CELL and everything -- height, wipe, scan band -- follows from it.
MARK_CELL = 14.4
MARK_SIZE = MARK_CELL / A.ADVANCE
MARK_TOP = 158

MARK_WIDTH = A.COLUMNS * MARK_CELL
MARK_X = MARGIN
MARK_BOTTOM = MARK_TOP + A.ROWS * MARK_CELL * A.LINE_RATIO

PANEL_LEFT = 908
PANEL_RIGHT = WIDTH - MARGIN
PANEL_TOP = 96
PANEL_BOTTOM = 430

# (label, value) -- the facts the banner states, in the order they matter.
TELEMETRY = [
    ("identity", "kanji"),
    ("node", "uae"),
    ("focus", "kernel drivers"),
    ("stack", "c / c++ / x86-64"),
    ("repos", "5 public"),
]

# Deterministic decoration: same seed, same banner, no git churn.
SERIAL = TH.dots(0x4B414E4A, 8)
HASH = TH.dots(0x5349474E, 20)
GUTTER = TH.dots(0x48455844, 4 * 52)

ART = A.wordmark(MARK_X, MARK_TOP, MARK_CELL, "k")


def gutter() -> str:
    """Hex pairs down the left edge.

    This is the texture: a dense field of meaningless-but-stable data at the
    margin, the way a tool looks when it has been running for a while. It is
    deterministic -- same seed, same bytes -- so the file does not churn.
    """
    rows = []
    for index in range(52):
        y = 74 + index * 11
        chunk = GUTTER[index * 4: index * 4 + 4]
        rows.append(
            f'<text x="22" y="{y}" font-family="{MONO}" font-size="7" fill="{DECOR}" '
            f'letter-spacing="1.4">{chunk[0:2]} {chunk[2:4]}</text>'
        )
    return "".join(rows)


def top_strip() -> str:
    return f"""
  <text x="{MARGIN}" y="46" font-family="{MONO}" font-size="10" fill="{DIM}"
        letter-spacing="2.6">// KANJI</text>
  <text x="{WIDTH / 2}" y="46" text-anchor="middle" font-family="{MONO}" font-size="10"
        fill="{DECOR}" letter-spacing="2.6">SYS.{SERIAL.upper()}</text>
  <text x="{WIDTH - MARGIN - 26}" y="46" text-anchor="end" font-family="{MONO}" font-size="10"
        fill="{DIM}" letter-spacing="2.6">SIGNAL OK</text>
  <line x1="{MARGIN}" y1="60" x2="{WIDTH - MARGIN}" y2="60" stroke="{BORDER}"/>
  <line x1="{MARGIN}" y1="60" x2="{MARGIN + 220}" y2="60" stroke="url(#b-sweep)"
        stroke-opacity="0.8"/>
"""


def eyebrow() -> str:
    text = "SYSTEMS // REVERSE ENGINEERING // OFFENSIVE SECURITY"
    return f"""
  {TH.emblem(MARGIN, 72, 22, TEXT, 0.95, 1)}
  <text x="{MARGIN + 34}" y="95" font-family="{MONO}" font-size="10" fill="{MID}"
        letter-spacing="2.6" opacity="1">
    <animate attributeName="opacity" from="0" to="1" begin="0.15s" dur="0.5s" fill="freeze"/>
    {text}
  </text>
  <rect x="{MARGIN + 34}" y="104" width="300" height="1.4" fill="{TH.TEXT}" opacity="1">
    <animate attributeName="width" from="0" to="300" begin="0.35s" dur="0.6s" fill="freeze"/>
  </rect>
"""


def wordmark() -> str:
    top = MARK_TOP - MARK_SIZE * 0.78
    tall = MARK_BOTTOM - top + MARK_SIZE * 0.25
    wipe = MARK_WIDTH + 34

    # A wipe, then the picture sits still. A single scan line drifts down through
    # it every few seconds -- enough to say the thing is running, not enough to
    # compete with the letterforms.
    return f"""
  <clipPath id="b-markclip">
    <rect x="{MARK_X - 8:.1f}" y="{top:.1f}" width="{wipe:.1f}" height="{tall:.1f}">
      <animate attributeName="width" from="0" to="{wipe:.1f}" begin="0.4s"
               dur="1s" fill="freeze"/>
    </rect>
  </clipPath>

  <g clip-path="url(#b-markclip)">
    <use href="#kanji-art" fill="url(#b-mark)"/>
    <rect x="{MARK_X - 8:.1f}" y="{top + 40:.1f}" width="{wipe:.1f}" height="1.4"
          fill="{TEXT}" opacity="0">
      <animate attributeName="y" values="{top + 20:.1f};{top + tall - 20:.1f};{top + 20:.1f}"
               keyTimes="0;0.5;1" begin="2.6s" dur="7.4s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0.45;0.45;0" keyTimes="0;0.08;0.92;1"
               begin="2.6s" dur="7.4s" repeatCount="indefinite"/>
    </rect>
  </g>

  <rect x="{MARK_X - 8:.1f}" y="{top:.1f}" width="2" height="{tall:.1f}" fill="{TEXT}"
        opacity="0">
    <animate attributeName="x" from="{MARK_X - 8:.1f}" to="{MARK_X + wipe - 16:.1f}"
             begin="0.4s" dur="1.05s" fill="freeze"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.06;0.9;1"
             begin="0.4s" dur="1.15s" fill="freeze"/>
  </rect>
"""


def telemetry() -> str:
    width = PANEL_RIGHT - PANEL_LEFT
    inner = PANEL_LEFT + 24
    value_x = inner + 74
    first = PANEL_TOP + 74
    step = 30

    rows = []
    for index, (label, value) in enumerate(TELEMETRY):
        y = first + index * step
        rows.append(
            f'<text x="{inner}" y="{y}" font-family="{MONO}" font-size="9" fill="{DIM}" '
            f'letter-spacing="1.6">{label.upper()}</text>'
            f'<text x="{value_x}" y="{y}" font-family="{MONO}" font-size="12" fill="{TEXT}" '
            f'letter-spacing="0.1">{value}</text>'
        )

    # A segmented meter reads as instrumentation; a smooth bar reads as a chart.
    filled = 9
    segments = 12
    segment_w = 8
    gap = 4
    bar_y = PANEL_BOTTOM - 52
    bar = "".join(
        f'<rect x="{inner + i * (segment_w + gap)}" y="{bar_y}" width="{segment_w}" '
        f'height="6" fill="{TEXT if i < filled else BORDER_HI}"/>'
        for i in range(segments)
    )

    return f"""
  <rect x="{PANEL_LEFT}" y="{PANEL_TOP}" width="{width}" height="{PANEL_BOTTOM - PANEL_TOP}"
        fill="url(#b-panel)" stroke="{BORDER}"/>
  <line x1="{PANEL_LEFT}" y1="{PANEL_TOP + 34}" x2="{PANEL_RIGHT}" y2="{PANEL_TOP + 34}"
        stroke="{BORDER}"/>
  <line x1="{PANEL_LEFT}" y1="{PANEL_TOP + 34}" x2="{PANEL_LEFT + 120}" y2="{PANEL_TOP + 34}"
        stroke="{BORDER_HI}"/>
  <text x="{inner}" y="{PANEL_TOP + 22}" font-family="{MONO}" font-size="9" fill="{MID}"
        letter-spacing="2">// TELEMETRY</text>
  <circle cx="{PANEL_RIGHT - 60}" cy="{PANEL_TOP + 18}" r="3" fill="{TEXT}" opacity="0.35">
    <animate attributeName="opacity" values="0.15;1;0.15" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <text x="{PANEL_RIGHT - 22}" y="{PANEL_TOP + 22}" text-anchor="end" font-family="{MONO}"
        font-size="9" fill="{DIM}" letter-spacing="2">LIVE</text>
  {"".join(rows)}
  <line x1="{inner}" y1="{bar_y - 26}" x2="{PANEL_RIGHT - 22}" y2="{bar_y - 26}"
        stroke="{BORDER}"/>
  <text x="{inner}" y="{bar_y - 11}" font-family="{MONO}" font-size="9" fill="{DIM}"
        letter-spacing="1.6">BUDGET</text>
  {bar}
  <text x="{inner}" y="{PANEL_BOTTOM - 14}" font-family="{MONO}" font-size="8.5"
        fill="{DECOR}" letter-spacing="1">{HASH}</text>
  <text x="{PANEL_RIGHT - 22}" y="{PANEL_BOTTOM - 14}" text-anchor="end"
        font-family="{MONO}" font-size="9" fill="{DIM}" letter-spacing="1.8">[ OK ]</text>
"""


def lockup() -> str:
    """The cell mark, big enough to read as a logo, under the telemetry card."""
    y = PANEL_BOTTOM + 26
    return f"""
  {TH.emblem(PANEL_RIGHT - 40, y, 40, TEXT, 0.9, 2)}
  <text x="{PANEL_RIGHT - 52}" y="{y + 18}" text-anchor="end" font-family="{MONO}"
        font-size="13" fill="{TEXT}" letter-spacing="5.5">DEDSEC</text>
  <text x="{PANEL_RIGHT - 52}" y="{y + 34}" text-anchor="end" font-family="{MONO}"
        font-size="8.5" fill="{DIM}" letter-spacing="2">CELL AE // OPEN</text>
"""


def rule_and_tagline() -> str:
    tagline = "i take software apart to find out how it works."
    return f"""
  <line x1="{MARK_X}" y1="630" x2="{MARK_X + 300}" y2="630" stroke="url(#b-sweep)"
        stroke-width="1.6"/>
  <line x1="{MARK_X + 300}" y1="630" x2="{WIDTH - MARGIN}" y2="630" stroke="{BORDER}"/>
  <text x="{MARK_X}" y="664" font-family="{MONO}" font-size="17" fill="{MID}"
        letter-spacing="0.2">{tagline}</text>
"""


def footer() -> str:
    y = HEIGHT - 30
    return f"""
  <line x1="{MARGIN}" y1="{y - 28}" x2="{WIDTH - MARGIN}" y2="{y - 28}" stroke="{BORDER}"/>
  <text x="{MARGIN}" y="{y}" font-family="{MONO}" font-size="11.5" fill="{MID}"
        letter-spacing="0.8">cyberkanji.pages.dev</text>
  <text x="{WIDTH / 2}" y="{y}" text-anchor="middle" font-family="{MONO}" font-size="11.5"
        fill="{DIM}" letter-spacing="0.8">UAE // open source</text>
  <text x="{WIDTH - MARGIN}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="11.5"
        fill="{DIM}" letter-spacing="0.8">NO TEMPLATES</text>
"""


def build() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}"
     viewBox="0 0 {WIDTH} {HEIGHT}" role="img"
     aria-label="kanji -- systems developer, reverse engineer, pentester">
  <title>kanji</title>
  <defs>
    {TH.gradients("b")}
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" opacity="0.022"/>
    </pattern>
    <clipPath id="frame">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}"/>
    </clipPath>
    {ART["defs"]}
    <g id="kanji-art">{ART["body"]}</g>
  </defs>

  <g clip-path="url(#frame)">
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#b-bg)"/>
    {gutter()}
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#scan)"/>
    {TH.brackets(14, 14, WIDTH - 28, HEIGHT - 28, 26, BORDER_HI, 1.2)}
    {top_strip()}{eyebrow()}{wordmark()}{telemetry()}{lockup()}{rule_and_tagline()}{footer()}
  </g>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" fill="none"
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

