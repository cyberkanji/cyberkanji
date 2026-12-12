"""A 5x7 bitmap font, drawn as SVG rectangles.

The profile banner needs a wordmark that looks the same on every machine. A
webfont cannot do that: an `<img>`-embedded SVG is not allowed to fetch external
resources, and a system monospace stack renders at a different width on every
OS, which breaks centring. So the mark is drawn -- one rectangle per lit cell of
a 5x7 grid, the same grid a terminal bitmap font uses. It is a real font, just a
tiny one, and it cannot fall back to anything.

Coordinates are in cells. `rects()` returns SVG `<rect>` elements for one
string, so the caller controls scale, position and fill.
"""

GLYPHS = {
    "k": [
        "10000",
        "10000",
        "10010",
        "10100",
        "11000",
        "10100",
        "10010",
    ],
    "a": [
        "00000",
        "01110",
        "00001",
        "01111",
        "10001",
        "10011",
        "01101",
    ],
    "n": [
        "00000",
        "00000",
        "10110",
        "11001",
        "10001",
        "10001",
        "10001",
    ],
    "j": [
        "00010",
        "00000",
        "00010",
        "00010",
        "00010",
        "10010",
        "01100",
    ],
    "i": [
        "00100",
        "00000",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
    ],
    "0": [
        "01110",
        "10001",
        "10011",
        "10101",
        "11001",
        "10001",
        "01110",
    ],
    "1": [
        "00100",
        "01100",
        "00100",
        "00100",
        "00100",
        "00100",
        "01110",
    ],
    "2": [
        "01110",
        "10001",
        "00001",
        "00110",
        "01000",
        "10000",
        "11111",
    ],
    "3": [
        "11111",
        "00010",
        "00100",
        "00010",
        "00001",
        "10001",
        "01110",
    ],
    "4": [
        "00010",
        "00110",
        "01010",
        "10010",
        "11111",
        "00010",
        "00010",
    ],
    "5": [
        "11111",
        "10000",
        "11110",
        "00001",
        "00001",
        "10001",
        "01110",
    ],
    "6": [
        "00110",
        "01000",
        "10000",
        "11110",
        "10001",
        "10001",
        "01110",
    ],
    "7": [
        "11111",
        "00001",
        "00010",
        "00100",
        "01000",
        "01000",
        "01000",
    ],
    "8": [
        "01110",
        "10001",
        "10001",
        "01110",
        "10001",
        "10001",
        "01110",
    ],
    "9": [
        "01110",
        "10001",
        "10001",
        "01111",
        "00001",
        "00010",
        "01100",
    ],
}

WIDTH = 5
HEIGHT = 7


def measure(text, scale, tracking=1):
    """Width in user units for `text` at `scale`, including one cell of gap."""
    return len(text) * WIDTH * scale + max(0, len(text) - 1) * tracking * scale


def rects(text, x, y, scale, fill, tracking=1, opacity=None):
    """SVG rects for `text`, top-left of the first glyph cell at (x, y)."""
    out = []
    if opacity is not None:
        out.append(f'<g fill="{fill}" opacity="{opacity}">')
    else:
        out.append(f'<g fill="{fill}">')
    cursor = x
    for ch in text:
        rows = GLYPHS[ch]
        # Emit horizontal runs rather than one rect per cell: a 5x7 glyph made of
        # single cells is five rects per lit cell, and a hundred-glyph banner
        # turns into thousands of nodes for no visual gain.
        for row, line in enumerate(rows):
            run_start = None
            for col in range(WIDTH + 1):
                lit = col < WIDTH and line[col] == "1"
                if lit and run_start is None:
                    run_start = col
                elif not lit and run_start is not None:
                    out.append(
                        f'<rect x="{cursor + run_start * scale:.1f}" '
                        f'y="{y + row * scale:.1f}" '
                        f'width="{(col - run_start) * scale:.1f}" '
                        f'height="{scale:.1f}"/>'
                    )
                    run_start = None
        cursor += (WIDTH + tracking) * scale
    out.append("</g>")
    return "\n".join(out)
