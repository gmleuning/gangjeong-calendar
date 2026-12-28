"""Draw Hershey Sans Narrow, for the English line beside the count of days on the calendar page.

  pip install fonttools brotli shapely Hershey-Fonts && python3 fonts/draw_narrow.py

The English text is longer than the Korean one above it. For both lines to be equally wide and equally high, the letters
are drawn narrower: the centre lines are squeezed, the pen is not, so the strokes stay even (a plain stretch would thin
the upright ones). The centre lines are the same Hershey "futural" set as in HersheySans-*.woff2, from the Python package
Hershey-Fonts; the pen is that of draw_square.py. The squeeze is worked out from TEXT and SHAPE.
"""
import pathlib
from string import ascii_letters, digits
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from HersheyFonts import HersheyFonts
from shapely.geometry import box
from shapely.geometry.polygon import orient
from draw_square import CAP, OUT, SOURCE, XHEIGHT, comma, draw

TEXT = "days of struggle since May 18, 2007"
SHAPE = 16.4   # width of the line over the height of its tall letters: that of the Korean line, 일째 투쟁 2007년 5월 18일부터
PEN = 72       # thousandths of an em: as thick as the Korean strokes once the two lines are equally high
SPACE = 270
TRACK = -20     # the page's letter-spacing for this line
UNIT = CAP / 21

font = HersheyFonts()
font.load_default_font("futural")


def centre(ch):
    """Centre lines on a 1000-unit em, standing on y = 0."""
    return [[(x * UNIT, (9 - y) * UNIT) for x, y in l] for l in font.strokes_for_text(ch)]


def advance(ch):
    a, b = [list(font.lines_for_text(t)) for t in ("l", ch + "l")]
    return (b[-1][0][0] - a[-1][0][0]) * UNIT


chars = ascii_letters + digits
glyphs = {c: (centre(c), advance(c)) for c in chars}
stop = advance(",")


def widths(s):
    return {**{c: adv * s for c, (_, adv) in glyphs.items()}, " ": SPACE, ",": stop * s}


def ink(s):
    w = widths(s)
    left = min(x for l in glyphs[TEXT[0]][0] for x, _ in l) * s - PEN / 2
    right = w[TEXT[-1]] - max(x for l in glyphs[TEXT[-1]][0] for x, _ in l) * s - PEN / 2
    return sum(w[c] for c in TEXT) + TRACK * (len(TEXT) - 1) - left - right


lo, hi = .3, 1
for _ in range(40):
    s = (lo + hi) / 2
    lo, hi = (s, hi) if ink(s) < SHAPE * (CAP + PEN) else (lo, s)

w, r = widths(s), PEN / 2
shapes = {c: draw([[(x * s, y) for x, y in l] for l in lines], r, False) for c, (lines, _) in glyphs.items()}
shapes[" "], shapes[","] = None, comma(w[","] / 2, r)
for c in "ij":  # square dots, as in the other cuts
    lines = [[(x * s, y) for x, y in l] for l in glyphs[c][0]]
    top = max(lines, key=lambda l: min(y for _, y in l))
    x, y = [(min(v) + max(v)) / 2 for v in zip(*top)]
    shapes[c] = draw([l for l in lines if l is not top], r, False).union(box(x - r * 1.25, CAP + r - 2.5 * r, x + r * 1.25, CAP + r))
order, cmap, table, metrics = [".notdef"], {}, {".notdef": TTGlyphPen(None).glyph()}, {".notdef": (400, 0)}
for c, shape in sorted(shapes.items()):
    g, p = f"uni{ord(c):04X}", TTGlyphPen(None)
    for poly in getattr(shape, "geoms", [shape] if shape else []):
        poly = orient(poly.simplify(.4), -1)
        for ring in (poly.exterior, *poly.interiors):
            pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            p.moveTo(pts[0]); [p.lineTo(q) for q in pts[1:]]; p.closePath()
    order.append(g); cmap[ord(c)] = g; table[g] = p.glyph(); metrics[g] = (round(w[c]), 0)
fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(table)
fb.setupHorizontalMetrics({g: (a, getattr(table[g], "xMin", 0) or 0) for g, (a, _) in metrics.items()})
fb.setupHorizontalHeader(ascent=850, descent=-250)
fb.setupNameTable({"familyName": "Hershey Sans Narrow", "styleName": "600", "copyright": SOURCE["HersheySans"][2].split(", by way")[0] + "."})
fb.setupOS2(sTypoAscender=850, sTypoDescender=-250, sTypoLineGap=0, usWinAscent=900, usWinDescent=300, usWeightClass=600, sCapHeight=CAP, sxHeight=XHEIGHT)
fb.setupPost(); fb.font.flavor = "woff2"
fb.save(OUT / "HersheySansNarrow-600.woff2")
print(f"squeeze {s:.3f}, line {ink(s) / 1000:.3f} em wide, letters {(CAP + PEN) / 1000:.3f} em high")
