"""The wordmark, drawn as FIGlet art instead of as a line of text.

The portfolio opens with the name set in FIGlet's `fraktur` -- a picture of the
word built out of `8`, `@`, `*`, quotes, backticks, slashes and carets. It is
not a typeface; it is a grid. That is the whole point: it is made of characters
that exist on a keyboard.

Two ways to put that grid into an SVG. Set it as `<text>` and hope the renderer
picks a monospace face with the advance the art was drawn at -- which is exactly
the bug this replaced: one browser resolved `ui-monospace` wide enough that the
glyphs collided, another resolved it narrow enough that the word fell apart.
Or place every cell yourself, with the glyph outlines from the bundled face, at
an exact x and y. That is what this does. The result is identical on Windows,
macOS, Linux and inside GitHub's image proxy, and the cell size is a number the
caller controls instead of something a font stack decides.

The character cells keep the terminal ratio the art was drawn at (0.6 of the
font size wide, 1.2 tall), so the picture holds together; the outlines are the
display face from typeface.py, so the strokes have weight instead of hairline.

    group = ascii.wordmark(x, baseline, cell, size, line)
    # group["defs"]  -> one <path> per distinct character
    # group["body"]  -> one <use> per cell, already positioned
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import typeface as T  # noqa: E402

TABLE = [
    '      ..                                           .',
    '< .z@8"`                                   ..     @88>',
    ' !@88E                       u.    u.     888>    %8P',
    ' \'888E   u          u      x@88k u@88c.   "8P      .',
    '  888E u@8NL     us888u.  ^"8888""8888"    .     .@88u',
    '  888E`"88*"  .@88 "8888"   8888  888R   u888u. \'\'888E`',
    '  888E .dN.   9888  9888    8888  888R  `\'888E    888E',
    '  888E~8888   9888  9888    8888  888R    888E    888E',
    '  888E \'888&  9888  9888    8888  888R    888E    888E',
    '  888E  9888. 9888  9888   "*88*" 8888"   888E    888&',
    '\'"888*" 4888" "888*""888"    ""   \'Y"     888E    R888"',
    '   ""    ""    ^Y"   ^Y\'                  888E     ""',
    '                                          888E',
    '                                          888P',
    '                                        .J88" "',
]

COLUMNS = max(len(row) for row in TABLE)
ROWS = len(TABLE)

# One Face for the process; outlining 825 cells through a fresh TTFont each
# time is the difference between a second and a minute.
_FACE = None
_GLYPH = {}


def _face():
    global _FACE
    if _FACE is None:
        _FACE = T.Face(T.SHOW_FACE)
    return _FACE


def _glyph(char):
    """(path data in font units, advance in font units) for one character."""
    if char in _GLYPH:
        return _GLYPH[char]
    face = _face()
    name = face.cmap.get(ord(char))
    if name is None:
        raise KeyError(f"{char!r} is not in {os.path.basename(T.SHOW_FACE)}")
    from fontTools.pens.svgPathPen import SVGPathPen

    pen = SVGPathPen(face.glyphs, ntos=lambda value: f"{value:.1f}")
    face.glyphs[name].draw(pen)
    entry = (pen.getCommands(), face.hmtx[name][0])
    _GLYPH[char] = entry
    return entry


def wordmark(x: float, baseline: float, cell: float, size: float, line: float,
             prefix: str = "a") -> dict:
    """Outlines the art into a group the caller can `<use>` as many times as it likes.

    `baseline` is the baseline of the first row, `cell` the width of one
    character cell, `size` the font size the glyphs are drawn at, `line` the
    distance between rows. Returns `{"defs": str, "body": str, "width": float,
    "height": float}`.
    """
    face = _face()
    scale = size / face.upem

    defs = []
    for char in sorted(set("".join(TABLE)) - {" "}):
        commands, _ = _glyph(char)
        defs.append(f'<path id="{prefix}{ord(char)}" d="{commands}"/>')

    cells = []
    for index, row in enumerate(TABLE):
        y = baseline + index * line
        for column, char in enumerate(row):
            if char == " ":
                continue
            _, advance = _glyph(char)
            # A terminal cell is one advance wide; a proportional face is not.
            # Compress the wide glyphs (`@`, `&`, `8`) until each one fits its
            # cell, and leave the narrow ones alone -- that is what keeps the
            # picture a grid instead of a pile.
            shrink = min(scale, cell * 0.96 / advance)
            offset = (cell - advance * shrink) / 2.0
            cells.append(
                f'<use href="#{prefix}{ord(char)}" transform="translate('
                f'{x + column * cell + offset:.1f} {y:.1f}) scale({shrink:.5f} '
                f'{-shrink:.5f})"/>'
            )

    return {
        "defs": "".join(defs),
        "body": "\n    ".join(cells),
        "width": COLUMNS * cell,
        "height": ROWS * line,
    }
