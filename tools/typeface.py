"""Outlines a real typeface into SVG paths.

A profile banner is served inside an `<img>`, and an `<img>`-embedded SVG is not
allowed to fetch a webfont. The usual answer is a system font stack, which means
the mark is a different width on every OS, or a bitmap font, which is what this
profile used to do and what it looked like -- a toy.

So the glyphs are outlined here, at build time, into `<path>` data. The result is
a real typeface with real curves, identical on Windows, macOS, Linux and inside
GitHub's image proxy, with no font dependency at render time.

    face = Face(SHOW_FACE, {"wght": 650, "wdth": 88})
    run = face.run("kanji", size=170, tracking=6)
    # run["paths"]  -> list of (x, d) in px, baseline at y=0, y down
    # run["width"]  -> advance width in px

The display face is bundled under `tools/fonts/` rather than referenced from the
system. The first version of this used Agency FB off `C:\\Windows\\Fonts`, which
rendered beautifully on the machine that generated it and crashed the daily
workflow on Ubuntu, where that file does not exist. A face the build depends on
has to travel with the build. Saira Condensed is SIL OFL, so it can.
"""

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

import os

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")

SHOW_FACE = os.path.join(FONT_DIR, "SairaCondensed-Bold.ttf")

# The wordmark is FIGlet art, which is a character grid and only holds together
# in a face with one advance for every glyph. JetBrains Mono is 0.60 em flat.
MONO_FACE = os.path.join(FONT_DIR, "JetBrainsMono.ttf")


class Face:
    def __init__(self, path, axes=None):
        self.font = TTFont(path)
        if axes and "fvar" in self.font:
            self.font = instantiateVariableFont(self.font, axes, inplace=False)
        self.upem = self.font["head"].unitsPerEm
        self.cmap = self.font.getBestCmap()
        self.glyphs = self.font.getGlyphSet()
        self.hmtx = self.font["hmtx"]
        self.missing = 0

    def run(self, text, size=100, tracking=0.0):
        """Returns glyph outlines for `text` at `size` px, baseline at y = 0.

        y grows downward, matching SVG, so a caller can translate to a baseline
        and start emitting. Paths stay in font units and the caller's `<g>`
        carries the scale, which is why the cursor here is in units too.
        """
        scale = size / self.upem
        track = tracking / scale if scale else 0.0
        paths = []
        cursor = 0.0
        for char in text:
            name = self.cmap.get(ord(char))
            if name is None:
                self.missing += 1
                cursor += self.upem * 0.3 * scale + tracking
                continue
            if char != " ":
                pen = SVGPathPen(self.glyphs, ntos=lambda value: f"{value:.1f}")
                self.glyphs[name].draw(pen)
                commands = pen.getCommands()
                if commands:
                    paths.append((cursor / scale, commands))
            cursor += self.hmtx[name][0] * scale + tracking
        advance = cursor - tracking if text else 0.0
        return {"paths": paths, "width": advance, "scale": scale}

    def units(self, text, tracking=0.0):
        """Advance width in font units, for measuring without scaling."""
        total = 0.0
        for char in text:
            name = self.cmap.get(ord(char))
            if name is None:
                total += self.upem * 0.3
                continue
            total += self.hmtx[name][0] + tracking
        return total - tracking if text else 0.0


def emit(run, x, y, scale=None):
    """Wraps a run in one <g> with the y-flip already applied."""
    s = scale if scale is not None else run["scale"]
    body = "\n".join(
        f'<path d="{d}" transform="translate({ox:.1f} 0)"/>' for ox, d in run["paths"]
    )
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.6f} {-s:.6f})">\n'
        f"{body}\n</g>"
    )
