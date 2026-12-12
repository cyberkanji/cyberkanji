"""Renders assets/banner.svg for the cyberkanji GitHub profile.

Monochrome by construction. Every colour comes from theme.py, which carries one
rule: black, white and the greys between. No accent, no hue. That is the theme
the avatar already had.

The wordmark is a real typeface -- Saira Condensed, bundled under tools/fonts and
outlined into paths at build time (see typeface.py). An `<img>`-embedded SVG
cannot load a webfont, so shipping the curves is the only way the mark is the
same on Windows, macOS, Linux and inside GitHub's image proxy.

Composition: name at display size on the left over a ghosted skull, telemetry
card on the right, HUD corner ticks around the frame. The glitch resolves inside
four seconds -- a visitor reads the name before it finishes and then scrolls.

Every animation is fail-open: the static attribute already holds the finished
state, and SMIL only overrides it. A renderer without SMIL shows the art, not a
blank panel.

    python tools/gen_banner.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme as TH  # noqa: E402
import typeface as T  # noqa: E402

WIDTH = 1280
HEIGHT = 600

BG = TH.BG
PANEL = TH.PANEL
BORDER = TH.BORDER
BORDER_HI = TH.BORDER_HI
TEXT = TH.TEXT
MID = TH.MID
DIM = TH.DIM
DECOR = TH.DECOR

MONO = TH.MONO

MARGIN = 72
CHROME = 44

MARK_SIZE = 320
MARK_TRACKING = 10
MARK_BASELINE = 376

MARK = T.Face(T.SHOW_FACE)

PANEL_LEFT = 742
PANEL_RIGHT = WIDTH - MARGIN
PANEL_TOP = 96
PANEL_BOTTOM = 416

# (label, value) -- the facts the banner states, in the order they matter.
TELEMETRY = [
    ("identity", "kanji"),
    ("node", "uae"),
    ("focus", "kernel drivers"),
    ("stack", "c / c++ / x86-64"),
    ("repos", "kagi meido oni shinigami"),
]

# Deterministic decoration: same seed, same banner, no git churn.
SERIAL = TH.dots(0x4B414E4A, 8)
HASH = TH.dots(0x5349474E, 28)
GUTTER = TH.dots(0x48455844, 4 * 52)


def gutter() -> str:
    """Hex pairs down the left edge, and a barcode down the right.

    This is the texture: a dense field of meaningless-but-stable data at the
    margins, the way a tool looks when it has been running for a while. It is
    deterministic -- same seed, same bytes -- so the file does not churn.
    """
    rows = []
    for index in range(44):
        y = 74 + index * 10
        chunk = GUTTER[index * 4: index * 4 + 4]
        rows.append(
            f'<text x="22" y="{y}" font-family="{MONO}" font-size="7" fill="{DECOR}" '
            f'letter-spacing="1.4">{chunk[0:2]} {chunk[2:4]}</text>'
        )
    bars = []
    x = WIDTH - 106
    for index in range(22):
        value = int(GUTTER[index * 2: index * 2 + 2], 16)
        height = 10 + 30 * (index % 5) / 4
        bars.append(
            f'<rect x="{x:.1f}" y="{500 - height / 2:.1f}" width="{1.6 if value % 3 else 2.8}" '
            f'height="{height:.1f}" fill="{DECOR}"/>'
        )
        x += 3.4
    return "".join(rows) + "".join(bars)


def top_strip() -> str:
    return f"""
  <text x="{MARGIN}" y="46" font-family="{MONO}" font-size="10" fill="{DIM}"
        letter-spacing="2.6">// KANJI</text>
  <text x="{WIDTH / 2}" y="46" text-anchor="middle" font-family="{MONO}" font-size="10"
        fill="{DECOR}" letter-spacing="2.6">SYS.{SERIAL.upper()}</text>
  <text x="{WIDTH - MARGIN - 26}" y="46" text-anchor="end" font-family="{MONO}" font-size="10"
        fill="{DIM}" letter-spacing="2.6">SIGNAL OK</text>
  <line x1="{MARGIN}" y1="60" x2="{WIDTH - MARGIN}" y2="60" stroke="{BORDER}"/>
"""


def eyebrow() -> str:
    text = "SYSTEMS // REVERSE ENGINEERING // OFFENSIVE SECURITY"
    return f"""
  {TH.skull(MARGIN, 76, 15, TEXT, 0.85)}
  <text x="{MARGIN + 26}" y="95" font-family="{MONO}" font-size="10" fill="{MID}"
        letter-spacing="2.6" opacity="1">
    <animate attributeName="opacity" from="0" to="1" begin="0.15s" dur="0.5s" fill="freeze"/>
    {text}
  </text>
  <rect x="{MARGIN + 26}" y="104" width="308" height="1.4" fill="{TEXT}" opacity="1">
    <animate attributeName="width" from="0" to="308" begin="0.35s" dur="0.6s" fill="freeze"/>
  </rect>
"""


def wordmark() -> str:
    run = MARK.run("kanji", MARK_SIZE, tracking=MARK_TRACKING)
    width = run["width"]
    x = MARGIN - 8
    base = MARK_BASELINE
    top = base - MARK_SIZE * 1.05
    tall = MARK_SIZE * 1.35
    wipe = width + 30

    body = T.emit(run, x, base)
    echo = T.emit(run, x, base)
    band = T.emit(run, x, base)

    # Three layers, no colour: a grey echo six pixels right, the white body, and
    # a displaced band that jumps a few times a minute. The echo is what reads as
    # a screen out of alignment; the band is the tell that it is alive.
    return f"""
  <clipPath id="markClip">
    <rect x="{x - 8}" y="{top:.1f}" width="{wipe:.1f}" height="{tall:.1f}">
      <animate attributeName="width" from="0" to="{wipe:.1f}" begin="0.45s"
               dur="0.9s" fill="freeze"/>
    </rect>
  </clipPath>
  <clipPath id="bandClip">
    <rect x="{x - 40}" y="{base - 150:.1f}" width="{wipe + 80:.1f}" height="34" opacity="0">
      <animate attributeName="opacity" values="0;1;1;0;0;0" keyTimes="0;0.02;0.7;0.72;1;1"
               begin="2.4s" dur="5.4s" repeatCount="indefinite"/>
      <animate attributeName="y" values="{base - 190:.1f};{base - 40:.1f};{base - 240:.1f}"
               keyTimes="0;0.5;1" begin="2.4s" dur="5.4s" repeatCount="indefinite"/>
    </rect>
  </clipPath>

  <g clip-path="url(#markClip)">
    <g fill="{MID}" opacity="0.22" transform="translate(7 0)">{echo}</g>
    <g fill="{TEXT}">{body}</g>
    <g clip-path="url(#bandClip)" fill="{TEXT}" transform="translate(-22 0)">{band}</g>
  </g>

  <rect x="{x - 8}" y="{top:.1f}" width="2" height="{tall:.1f}" fill="{TEXT}" opacity="0">
    <animate attributeName="x" from="{x - 8}" to="{x + wipe - 10:.1f}" begin="0.45s"
             dur="0.9s" fill="freeze"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.06;0.9;1"
             begin="0.45s" dur="1s" fill="freeze"/>
  </rect>
"""


def rule_and_tagline() -> str:
    tagline = "i take software apart to find out how it works."
    y = 504
    return f"""
  <line x1="{MARGIN}" y1="470" x2="{MARGIN + 420}" y2="470" stroke="{TEXT}"
        stroke-opacity="0.85" stroke-width="1.2"/>
  <line x1="{MARGIN + 420}" y1="470" x2="{WIDTH - MARGIN}" y2="470" stroke="{BORDER}"/>
  <text x="{MARGIN}" y="{y}" font-family="{MONO}" font-size="17" fill="{MID}"
        letter-spacing="0.2">{tagline}</text>
"""


def telemetry() -> str:
    width = PANEL_RIGHT - PANEL_LEFT
    inner = PANEL_LEFT + 24
    value_x = inner + 96
    first = PANEL_TOP + 74
    step = 32

    rows = []
    for index, (label, value) in enumerate(TELEMETRY):
        y = first + index * step
        rows.append(
            f'<text x="{inner}" y="{y}" font-family="{MONO}" font-size="9.5" fill="{DIM}" '
            f'letter-spacing="1.8">{label.upper()}</text>'
            f'<text x="{value_x}" y="{y}" font-family="{MONO}" font-size="13" fill="{TEXT}" '
            f'letter-spacing="0.3">{value}</text>'
        )

    # A segmented meter reads as instrumentation; a smooth bar reads as a chart.
    filled = 11
    segments = 18
    segment_w = 9
    gap = 4
    bar_y = PANEL_BOTTOM - 60
    bar = "".join(
        f'<rect x="{inner + i * (segment_w + gap)}" y="{bar_y}" width="{segment_w}" '
        f'height="6" fill="{TEXT if i < filled else BORDER_HI}"/>'
        for i in range(segments)
    )

    return f"""
  <rect x="{PANEL_LEFT}" y="{PANEL_TOP}" width="{width}" height="{PANEL_BOTTOM - PANEL_TOP}"
        fill="{PANEL}" stroke="{BORDER}"/>
  <line x1="{PANEL_LEFT}" y1="{PANEL_TOP + 34}" x2="{PANEL_RIGHT}" y2="{PANEL_TOP + 34}"
        stroke="{BORDER}"/>
  <text x="{inner}" y="{PANEL_TOP + 22}" font-family="{MONO}" font-size="9.5" fill="{MID}"
        letter-spacing="2">// TELEMETRY</text>
  <circle cx="{PANEL_RIGHT - 54}" cy="{PANEL_TOP + 18}" r="3" fill="{TEXT}" opacity="0.35">
    <animate attributeName="opacity" values="0.15;1;0.15" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <text x="{PANEL_RIGHT - 24}" y="{PANEL_TOP + 22}" text-anchor="end" font-family="{MONO}"
        font-size="9.5" fill="{DIM}" letter-spacing="2">LIVE</text>
  {"".join(rows)}
  <line x1="{inner}" y1="{bar_y - 30}" x2="{PANEL_RIGHT - 24}" y2="{bar_y - 30}"
        stroke="{BORDER}"/>
  <text x="{inner}" y="{bar_y - 14}" font-family="{MONO}" font-size="9.5" fill="{DIM}"
        letter-spacing="1.8">BUDGET</text>
  {bar}
  <text x="{inner}" y="{PANEL_BOTTOM - 16}" font-family="{MONO}" font-size="9.5"
        fill="{DECOR}" letter-spacing="1.2">{HASH}</text>
  <text x="{PANEL_RIGHT - 24}" y="{PANEL_BOTTOM - 16}" text-anchor="end"
        font-family="{MONO}" font-size="9.5" fill="{DIM}" letter-spacing="1.8">[ OK ]</text>
"""


def footer() -> str:
    y = HEIGHT - 34
    return f"""
  <line x1="{MARGIN}" y1="{y - 30}" x2="{WIDTH - MARGIN}" y2="{y - 30}" stroke="{BORDER}"/>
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
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" opacity="0.022"/>
    </pattern>
    <clipPath id="frame">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}"/>
    </clipPath>
  </defs>

  <g clip-path="url(#frame)">
    <rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>
    {gutter()}
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#scan)"/>
    {TH.brackets(14, 14, WIDTH - 28, HEIGHT - 28, 24, TH.BORDER_HI, 1.2)}
    {top_strip()}{eyebrow()}{telemetry()}{wordmark()}{rule_and_tagline()}{footer()}
  </g>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" fill="none"
        stroke="{BORDER}"/>
</svg>
"""


def main() -> int:
    if not os.path.exists(T.SHOW_FACE):
        print(f"missing {T.SHOW_FACE}", file=sys.stderr)
        return 2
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
