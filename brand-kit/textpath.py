"""Shape text with HarfBuzz and turn it into SVG path data (no fonts needed to view the SVG)."""
from functools import lru_cache
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from pathlib import Path

FONTS = Path(__file__).parent / "fonts"


@lru_cache(None)
def _font(name):
    path = FONTS / f"{name}.ttf"
    blob = hb.Blob.from_file_path(str(path))
    face = hb.Face(blob)
    return hb.Font(face), TTFont(path), face.upem


def shape(text, name, size, tracking=0.0):
    """Return (glyphs, width). tracking is in em."""
    font, tt, upem = _font(name)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    scale = size / upem
    order = tt.getGlyphOrder()
    glyphs, x = [], 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs.append((order[info.codepoint], x + pos.x_offset * scale, pos.y_offset * scale))
        x += pos.x_advance * scale + tracking * size
    if glyphs and tracking:
        x -= tracking * size
    return glyphs, x


def width(text, name, size, tracking=0.0):
    return shape(text, name, size, tracking)[1]


def path(text, name, size, x, y, anchor="start", tracking=0.0):
    """SVG path data for text with its baseline at y. anchor: start | middle | end."""
    glyphs, w = shape(text, name, size, tracking)
    font, tt, upem = _font(name)
    scale = size / upem
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    gs = tt.getGlyphSet()
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for gname, gx, gy in glyphs:
        gs[gname].draw(TransformPen(pen, (scale, 0, 0, -scale, x + gx, y - gy)))
    return pen.getCommands()
