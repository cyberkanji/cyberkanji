"""Renders assets/banner.svg for the cyberkanji GitHub profile.

The wordmark is a real typeface -- Saira Condensed, bundled under tools/fonts
and outlined into paths at build time (see typeface.py). A bitmap font was the
first version of this banner and it looked like a toy next to the rest of the
page; an outlined display face is the same mark on every OS and needs no webfont,
which an `<img>`-embedded SVG cannot load anyway.

Composition: the name owns the left half at display size, a terminal card holds
the facts on the right, and both sit inside one framed panel with a chrome bar,
scanlines and a slow sweep. Everything that moves resolves inside four seconds,
because a visitor reads the name before the animation and then scrolls.

    python tools/gen_banner.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import typeface as T  # noqa: E402

WIDTH = 1280
HEIGHT = 580

BG = "#080808"
PANEL = "#0b0a0a"
BORDER = "#231e1e"
RED = "#c0392b"
RED_HOT = "#e8543f"
TEXT = "#e9e3d2"
BONE = "#cfc9b6"
MID = "#9a9a7c"
DIM = "#6a6a58"
PINK = "#ff8fb8"

MONO = (
    "ui-monospace, 'Cascadia Mono', 'SF Mono', Menlo, Consolas, "
    "'DejaVu Sans Mono', monospace"
)

MARGIN = 64
CHROME = 44

MARK_SIZE = 320
MARK_TRACKING = 10

MARK = T.Face(T.SHOW_FACE)

# (prefix, text, body colour, delay)
TERMINAL = [
    ("$ ", "whoami", TEXT, 1.30),
    ("", "kanji", BONE, 1.55),
    ("$ ", "ls ~/projects", TEXT, 2.05),
    ("", "kagi  meido  oni  shinigami", BONE, 2.30),
    ("$ ", "cat focus", TEXT, 2.85),
    ("", "kernel drivers · emulation · fuzzing", BONE, 3.10),
]

PANEL_LEFT = 742
PANEL_RIGHT = WIDTH - MARGIN
PANEL_TOP = 96
PANEL_BOTTOM = 404


def chrome() -> str:
    dots = "".join(
        f'<circle cx="{30 + index * 20}" cy="{CHROME / 2:.0f}" r="5.5" fill="{colour}"/>'
        for index, colour in enumerate(("#5b2620", "#5b4a20", "#2c4a26"))
    )
    return f"""
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{CHROME}" fill="#0d0c0c"/>
  <line x1="0" y1="{CHROME}" x2="{WIDTH}" y2="{CHROME}" stroke="{BORDER}"/>
  {dots}
  <text x="{WIDTH / 2}" y="27" text-anchor="middle" font-family="{MONO}" font-size="12"
        fill="{DIM}" letter-spacing="0.6">kanji — profile</text>
  <text x="{WIDTH - 26}" y="27" text-anchor="end" font-family="{MONO}" font-size="11"
        fill="#454540">zsh</text>
"""


def eyebrow() -> str:
    text = "SYSTEMS · REVERSE ENGINEERING · OFFENSIVE SECURITY"
    return f"""
  <text x="{MARGIN}" y="88" font-family="{MONO}" font-size="10" fill="{DIM}"
        letter-spacing="2.6" opacity="0">
    <animate attributeName="opacity" from="0" to="1" begin="0.15s" dur="0.5s" fill="freeze"/>
    {text}
  </text>
  <rect x="{MARGIN}" y="100" width="34" height="1.5" fill="{RED}" opacity="0">
    <animate attributeName="opacity" from="0" to="1" begin="0.4s" dur="0.4s" fill="freeze"/>
    <animate attributeName="width" from="0" to="34" begin="0.4s" dur="0.5s" fill="freeze"/>
  </rect>
"""


def wordmark() -> str:
    run = MARK.run("kanji", MARK_SIZE, tracking=MARK_TRACKING)
    width = run["width"]
    x = MARGIN - 8
    baseline = 356
    wipe = width + 26

    # Three layers of the same outlines: a soft red bloom, the bone body, and a
    # thin hot copy that jitters. The bloom is the depth; the jitter is the tell.
    body = T.emit(run, x, baseline)
    hot = T.emit(run, x, baseline)
    pink = T.emit(run, x, baseline)

    return f"""
  <clipPath id="markClip">
    <rect x="{x - 6}" y="{baseline - MARK_SIZE * 1.05:.1f}" width="{wipe:.1f}"
          height="{MARK_SIZE * 1.35:.1f}">
      <animate attributeName="width" from="0" to="{wipe:.1f}" begin="0.55s"
               dur="1.05s" fill="freeze"/>
    </rect>
  </clipPath>

  <g clip-path="url(#markClip)">
    <g fill="{RED}" opacity="0.22" filter="url(#bloom)">{body}</g>
    <g>
      <animateTransform attributeName="transform" type="translate"
        values="0 0; 0 0; -2.5 0; 2 0; 0 0; 0 0; 1.5 0; 0 0"
        keyTimes="0; 0.30; 0.315; 0.33; 0.345; 0.72; 0.735; 0.75"
        dur="6.4s" repeatCount="indefinite"/>
      <g fill="url(#bone)">{hot}</g>
    </g>
    <g fill="{PINK}" opacity="0">
      <animate attributeName="opacity"
        values="0;0;0.55;0;0;0;0.4;0" keyTimes="0;0.30;0.315;0.345;0.72;0.725;0.735;0.75"
        dur="6.4s" repeatCount="indefinite"/>
      <animateTransform attributeName="transform" type="translate"
        values="0 0; 0 0; 2.5 0; -1.5 0; 0 0; 0 0; -2 0; 0 0"
        keyTimes="0; 0.30; 0.315; 0.33; 0.345; 0.72; 0.735; 0.75"
        dur="6.4s" repeatCount="indefinite"/>
      {pink}
    </g>
  </g>

  <rect x="{x - 6}" y="{baseline - MARK_SIZE * 1.05:.1f}" width="3"
        height="{MARK_SIZE * 1.35:.1f}" fill="{RED_HOT}" opacity="0">
    <animate attributeName="x" from="{x - 6}" to="{x + wipe - 9:.1f}" begin="0.55s"
             dur="1.05s" fill="freeze"/>
    <animate attributeName="opacity" values="0;0.95;0.95;0" keyTimes="0;0.05;0.86;1"
             begin="0.55s" dur="1.15s" fill="freeze"/>
  </rect>
"""


def rule_and_tagline() -> str:
    tagline = "i take software apart to find out how it works."
    y = 486
    return f"""
  <line x1="{MARGIN}" y1="452" x2="{MARGIN + 470}" y2="452" stroke="{RED}"
        stroke-opacity="0.45" stroke-width="1.2"/>
  <line x1="{MARGIN + 470}" y1="452" x2="{WIDTH - MARGIN}" y2="452" stroke="{BORDER}"/>
  <text x="{MARGIN}" y="{y}" font-family="{MONO}" font-size="17" fill="{MID}"
        letter-spacing="0.2">{tagline}</text>
"""


def terminal() -> str:
    width = PANEL_RIGHT - PANEL_LEFT
    inner_left = PANEL_LEFT + 22
    inner_width = width - 44
    line_height = 27
    first = PANEL_TOP + 62

    rows = []
    for index, (prefix, text, colour, delay) in enumerate(TERMINAL):
        y = first + index * line_height
        char = 7.02
        length = len(text) * char
        total = length + len(prefix) * char
        clip = f"t{index}"
        rows.append(
            f'<clipPath id="{clip}"><rect x="{inner_left - 3}" y="{y - 17}" '
            f'width="{total + 4:.1f}" height="24">'
            f'<animate attributeName="width" from="0" to="{total + 4:.1f}" '
            f'begin="{delay}s" dur="{max(0.22, len(text) * 0.016):.2f}s" fill="freeze"/>'
            f"</rect></clipPath>"
        )
        rows.append(f'<g clip-path="url(#{clip})">')
        if prefix:
            rows.append(
                f'<text x="{inner_left}" y="{y}" font-family="{MONO}" font-size="14" '
                f'textLength="{len(prefix) * char:.1f}" lengthAdjust="spacing" '
                f'fill="{RED}">{prefix}</text>'
            )
        rows.append(
            f'<text x="{inner_left + len(prefix) * char:.1f}" y="{y}" font-family="{MONO}" '
            f'font-size="14" textLength="{length:.1f}" lengthAdjust="spacing" '
            f'fill="{colour}">{text}</text>'
        )
        rows.append("</g>")

    caret_y = first + len(TERMINAL) * line_height - 4
    return f"""
  <rect x="{PANEL_LEFT}" y="{PANEL_TOP}" width="{width}" height="{PANEL_BOTTOM - PANEL_TOP}"
        rx="8" fill="{PANEL}" stroke="{BORDER}"/>
  <rect x="{PANEL_LEFT}" y="{PANEL_TOP}" width="{width}" height="30" rx="8" fill="#100e0e"/>
  <rect x="{PANEL_LEFT}" y="{PANEL_TOP + 20}" width="{width}" height="10" fill="#100e0e"/>
  <line x1="{PANEL_LEFT}" y1="{PANEL_TOP + 30}" x2="{PANEL_RIGHT}" y2="{PANEL_TOP + 30}"
        stroke="{BORDER}"/>
  <text x="{inner_left}" y="{PANEL_TOP + 20}" font-family="{MONO}" font-size="10.5"
        fill="{DIM}" letter-spacing="1.6">~/profile · zsh</text>
  <text x="{PANEL_RIGHT - 20}" y="{PANEL_TOP + 20}" text-anchor="end" font-family="{MONO}"
        font-size="10.5" fill="#454540" letter-spacing="1">open source</text>
  {"".join(rows)}
  <rect x="{inner_left}" y="{caret_y - 11}" width="7.5" height="13" fill="{RED_HOT}"
        opacity="0">
    <animate attributeName="opacity" values="0;0;1;0;1;0;1;0" keyTimes="0;0.80;0.84;0.88;0.92;0.96;0.98;1"
             begin="3.6s" dur="1.6s" repeatCount="indefinite"/>
  </rect>
  <text x="{inner_left + 14}" y="{caret_y}" font-family="{MONO}" font-size="10.5"
        fill="#454540" opacity="0">
    <animate attributeName="opacity" from="0" to="1" begin="3.6s" dur="0.4s" fill="freeze"/>
    ready
  </text>
  <line x1="{PANEL_LEFT}" y1="{PANEL_BOTTOM - 34}" x2="{PANEL_RIGHT}"
        y2="{PANEL_BOTTOM - 34}" stroke="{BORDER}"/>
  <text x="{inner_left}" y="{PANEL_BOTTOM - 14}" font-family="{MONO}" font-size="10.5"
        fill="#454540" letter-spacing="1.2">main · signed</text>
  <text x="{PANEL_RIGHT - 20}" y="{PANEL_BOTTOM - 14}" text-anchor="end"
        font-family="{MONO}" font-size="10.5" fill="#454540" letter-spacing="1.2">utf-8</text>
"""


def footer() -> str:
    y = HEIGHT - 40
    return f"""
  <line x1="{MARGIN}" y1="{y - 26}" x2="{WIDTH - MARGIN}" y2="{y - 26}" stroke="{BORDER}"/>
  <text x="{MARGIN}" y="{y}" font-family="{MONO}" font-size="12" fill="{DIM}"
        letter-spacing="0.6">cyberkanji.pages.dev</text>
  <text x="{WIDTH / 2}" y="{y}" text-anchor="middle" font-family="{MONO}" font-size="12"
        fill="#43433c" letter-spacing="0.6">UAE · open source</text>
  <text x="{WIDTH - MARGIN}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12"
        fill="#43433c" letter-spacing="0.6">no templates</text>
"""


def build() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}"
     viewBox="0 0 {WIDTH} {HEIGHT}" role="img"
     aria-label="kanji — systems developer, reverse engineer, pentester">
  <title>kanji</title>
  <defs>
    <linearGradient id="bone" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f4efdf"/>
      <stop offset="58%" stop-color="{TEXT}"/>
      <stop offset="100%" stop-color="#a9a390"/>
    </linearGradient>
    <filter id="bloom" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="14"/>
    </filter>
    <radialGradient id="wash" cx="30%" cy="42%" r="62%">
      <stop offset="0%" stop-color="{RED}" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="{RED}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" opacity="0.02"/>
    </pattern>
    <linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{RED_HOT}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{RED_HOT}" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="{RED_HOT}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="frame">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="10"/>
    </clipPath>
  </defs>

  <g clip-path="url(#frame)">
    <rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#wash)"/>
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#scan)"/>
    <rect x="0" y="-160" width="{WIDTH}" height="160" fill="url(#sweep)">
      <animate attributeName="y" from="-160" to="{HEIGHT + 60}" dur="8s" repeatCount="indefinite"/>
    </rect>
    {chrome()}{eyebrow()}{terminal()}{wordmark()}{rule_and_tagline()}{footer()}
  </g>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="10" fill="none"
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
