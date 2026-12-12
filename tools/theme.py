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


def skull(x: float, y: float, size: float, fill: str, opacity: float = 1.0) -> str:
    """A geometric skull, 100 units wide, drawn at `size` pixels.

    Solid cranium, two sockets, a nose wedge and five teeth, all cut with a mask
    so a translucent watermark still shows background through the sockets.
    """
    s = size / 100.0
    identifier = f"skull{int(x)}{int(y)}{int(size)}"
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
