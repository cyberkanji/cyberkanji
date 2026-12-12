"""The wordmark, drawn as FIGlet art instead of as a line of text.

The portfolio opens with the name set in FIGlet's `fraktur` -- a picture of the
word built out of `8`, `@`, `*`, quotes, backticks, slashes and carets. It is
not a typeface; it is a grid. That is the whole point: it is made of characters
that exist on a keyboard.

Putting that grid into an SVG has one requirement that a proportional face
cannot meet: **every character must occupy exactly one cell, at one size.** Set
it as `<text>` with a font stack and the browser picks the advance; outline it
from a display face and the wide glyphs (`@`, `&`) push their neighbours apart
and the picture comes apart into a pile of strokes. Both of those shipped and
both broke.

So: one monospace face, JetBrains Mono (SIL OFL, bundled under `tools/fonts/`,
advance exactly 0.60 em on every glyph), one font size for the whole picture,
and every cell placed by this build. `cell = 0.60 * size` and `line = 2 * cell`
are the terminal metrics the art was drawn in -- 1:2 cell, 1.2 line-height --
so the strokes connect across rows the way they do in a shell. The outlines are
paths, so the result is byte-identical on Windows, macOS, Linux and inside
GitHub's image proxy, and there is no font dependency at render time.

    cells = ascii.wordmark(x, baseline, cell, "k")
    # cells["defs"]  -> one <path> per distinct character
    # cells["body"]  -> one <use> per cell, already positioned
    # cells["width"], cells["height"] -> the picture's box in px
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

# JetBrains Mono advances 0.60 em on every glyph, which is the cell the FIGlet
# art was drawn in. Line pitch is two cells -- a terminal's 1.2 line-height at
# that advance -- so a row of `8`s stacks directly on the row below it.
ADVANCE = 0.60
LINE_RATIO = 2.0

# One Face for the process; outlining 825 cells through a fresh TTFont each
# time is the difference between a second and a minute.
_FACE = None
_GLYPH = {}


def _face():
    global _FACE
    if _FACE is None:
        _FACE = T.Face(T.MONO_FACE, {"wght": 800})
    return _FACE


def _glyph(char):
    """(path data in font units, advance in font units) for one character."""
    if char in _GLYPH:
        return _GLYPH[char]
    face = _face()
    name = face.cmap.get(ord(char))
    if name is None:
        raise KeyError(f"{char!r} is not in {os.path.basename(T.MONO_FACE)}")
    from fontTools.pens.svgPathPen import SVGPathPen

    pen = SVGPathPen(face.glyphs, ntos=lambda value: f"{value:.1f}")
    face.glyphs[name].draw(pen)
    entry = (pen.getCommands(), face.hmtx[name][0])
    _GLYPH[char] = entry
    return entry


def wordmark(x: float, baseline: float, cell: float, prefix: str = "a") -> dict:
    """Outlines the art into a group the caller can `<use>` as many times as it likes.

    `baseline` is the baseline of the first row, `cell` the width of one
    character cell. Font size follows from the face's advance, row pitch follows
    from the cell -- both fixed, so no caller can break the grid. Returns
    `{"defs": str, "body": str, "width": float, "height": float}`.
    """
    face = _face()
    size = cell / ADVANCE
    line = cell * LINE_RATIO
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
            cells.append(
                f'<use href="#{prefix}{ord(char)}" transform="translate('
                f'{x + column * cell:.1f} {y:.1f}) scale({scale:.5f} '
                f'{-scale:.5f})"/>'
            )

    return {
        "defs": "".join(defs),
        "body": "\n    ".join(cells),
        "width": COLUMNS * cell,
        "height": ROWS * line,
    }

