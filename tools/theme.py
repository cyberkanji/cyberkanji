"""One palette, one monochrome.

Every asset on the profile -- the banner, the work card, the activity card -- is
drawn from this module. It exists because the theme has a rule: no colour. Not
"mostly grey", not "greys with a red accent". Black, white and the greys between,
which is also what the avatar is.

Three levels of grey beyond white are enough for a whole page: TEXT for what the
eye lands on, MID for supporting copy, DIM for labels and metadata. Anything
quieter than DIM is decoration and belongs in DECOR.

    from theme import BG, TEXT, emit_frame
"""

MONO = (
    "ui-monospace, 'Cascadia Mono', 'SF Mono', Menlo, Consolas, "
    "'DejaVu Sans Mono', monospace"
)

BG = "#050505"
PANEL = "#0a0a0a"
PANEL_2 = "#101010"
BORDER = "#1f1f1f"
BORDER_HI = "#3a3a3a"

TEXT = "#f2f2f2"
MID = "#8f8f8f"
DIM = "#5a5a5a"
DECOR = "#2e2e2e"

# Heat and bar steps, darkest first. Monochrome ramps compress badly, so the top
# two steps are deliberately far apart: a filled cell has to be obvious next to
# an empty one at 15 pixels without looking like a different colour.
STEPS = ["#1c1c1c", "#464646", "#7a7a7a", "#b2b2b2", "#f2f2f2"]

# Language bar segments. Same problem, six segments instead of five: alternating
# value is the only cue left, so the ramp is even and the ends are the extremes.
# It starts one step below white so a 58% segment does not out-shout the counters.
BAR_STEPS = ["#dedede", "#b2b2b2", "#888888", "#606060", "#3e3e3e", "#242424"]


def bar_colour(index: int) -> str:
    return BAR_STEPS[index % len(BAR_STEPS)]


def dots(seed: int, count: int) -> str:
    """A deterministic binary string, for hash and address decoration.

    Not random: the same seed has to draw the same banner every build, or the
    file churns in git every night for no reason.
    """
    out = []
    state = seed & 0xFFFFFFFF or 1
    for _ in range(count):
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        out.append("0123456789abcdef"[state >> 16 & 0xF])
    return "".join(out)


def skull(x: float, y: float, size: float, fill: str, opacity: float = 1.0,
          idx: int = 0) -> str:
    """A geometric skull, 100 units wide, drawn at `size` pixels.

    Solid cranium, two sockets, a nose wedge and five teeth, all cut with a mask
    so a translucent watermark still shows background through the sockets.
    `idx` disambiguates the mask id when two skulls land on the same pixel.
    """
    s = size / 100.0
    identifier = f"skull{int(x)}{int(y)}{int(size)}{idx}"
    return f"""
  <g transform="translate({x:.1f} {y:.1f}) scale({s:.5f})" opacity="{opacity}">
    <mask id="{identifier}">
      <rect width="100" height="124" fill="#000"/>
      <path d="M50 4C22 4 6 24 6 52V78C6 86 10 90 17 92L24 94V108C24 114 28 118 34 118H66C72 118 76 114 76 108V94L83 92C90 90 94 86 94 78V52C94 24 78 4 50 4Z" fill="#fff"/>
      <rect x="20" y="40" width="22" height="26" rx="9" fill="#000"/>
      <rect x="58" y="40" width="22" height="26" rx="9" fill="#000"/>
      <path d="M50 74L43 88H57Z" fill="#000"/>
      <rect x="30" y="100" width="5" height="18" fill="#000"/>
      <rect x="40" y="100" width="5" height="18" fill="#000"/>
      <rect x="50" y="100" width="5" height="18" fill="#000"/>
      <rect x="60" y="100" width="5" height="18" fill="#000"/>
    </mask>
    <rect width="100" height="124" fill="{fill}" mask="url(#{identifier})"/>
  </g>"""


def brackets(x: float, y: float, w: float, h: float, length: float = 22,
             colour: str = BORDER_HI, width: float = 1.2) -> str:
    """HUD corner ticks. Four L shapes, no full border -- the frame has to read
    as a viewfinder rather than a card."""
    corners = (
        (x, y, 1, 1),
        (x + w, y, -1, 1),
        (x, y + h, 1, -1),
        (x + w, y + h, -1, -1),
    )
    out = []
    for cx, cy, sx, sy in corners:
        out.append(
            f'<path d="M{cx:.1f} {cy + sy * length:.1f}V{cy:.1f}H{cx + sx * length:.1f}" '
            f'fill="none" stroke="{colour}" stroke-width="{width}"/>'
        )
    return "".join(out)


def emblem(x: float, y: float, size: float, colour: str = TEXT,
           opacity: float = 1.0, idx: int = 0) -> str:
    """The cell mark: a skull inside a ring, torn by three glitch slices.

    Drawn in a 100-unit box so one call sizes it anywhere from a 12-pixel row
    bullet to a 240-pixel watermark. The tear is a mask on the body plus a
    clipped copy displaced right -- the slices read as damage rather than as
    decoration because nothing else in the frame is offset.
    """
    s = size / 100.0
    mask = f"em{idx}"
    band = f"eb{idx}"
    body = (
        f'<circle cx="50" cy="50" r="45" fill="none" stroke="{colour}" stroke-width="5.5"/>'
        f'<circle cx="50" cy="50" r="36.5" fill="none" stroke="{colour}" stroke-width="1.3" '
        f'opacity="0.5"/>'
        f'<g transform="translate(21 12) scale(0.58)">{skull(0, 0, 100, colour, 1, idx)}</g>'
    )
    return f"""
  <g transform="translate({x:.1f} {y:.1f}) scale({s:.5f})" opacity="{opacity}">
    <mask id="{mask}">
      <rect width="100" height="100" fill="#fff"/>
      <rect x="0" y="44" width="100" height="4.5" fill="#000"/>
      <rect x="0" y="66" width="100" height="3.6" fill="#000"/>
      <rect x="49" y="44" width="7" height="26" fill="#000"/>
    </mask>
    <clipPath id="{band}">
      <rect x="0" y="44" width="100" height="4.5"/>
      <rect x="0" y="66" width="100" height="3.6"/>
    </clipPath>
    <g mask="url(#{mask})">{body}</g>
    <g clip-path="url(#{band})" transform="translate(7 0)">{body}</g>
  </g>"""


def gradients(prefix: str = "") -> str:
    """The three fill definitions every card shares.

    Flat black on flat black is a poster; these give the frame depth without
    introducing a hue. `mark` runs white to mid so a large wordmark has weight
    at the top and settles at the baseline the way lit type does.
    """
    p = f"{prefix}-" if prefix else ""
    return f"""
    <radialGradient id="{p}bg" cx="0.32" cy="0.06" r="0.92">
      <stop offset="0" stop-color="#171717"/>
      <stop offset="0.45" stop-color="#0c0c0c"/>
      <stop offset="1" stop-color="#040404"/>
    </radialGradient>
    <linearGradient id="{p}mark" x1="0" y1="0" x2="0.12" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="0.52" stop-color="#e8e8e8"/>
      <stop offset="1" stop-color="#8c8c8c"/>
    </linearGradient>
    <linearGradient id="{p}panel" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#121212"/>
      <stop offset="1" stop-color="#080808"/>
    </linearGradient>
    <linearGradient id="{p}bar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#f2f2f2"/>
      <stop offset="0.55" stop-color="#9a9a9a"/>
      <stop offset="1" stop-color="#3c3c3c"/>
    </linearGradient>
    <linearGradient id="{p}sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#ffffff" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>"""
