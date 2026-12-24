"""Draw the calendar page's two single-line fonts with a square pen: flat ends, sharp corners, square dots.

  python3 fonts/draw_square.py PATH_TO/p5-single-line-font-resources      (needs fonttools, brotli, shapely)

Source: https://github.com/golanlevin/p5-single-line-font-resources
Writes KordansunSquare-*.woff2 and HersheySans-*.woff2 beside this file. PENS sets the stroke widths, in
thousandths of an em. After a change, run justify_titles.py: a wider pen moves the edges of the titles.
"""
import pathlib, re, sys
import xml.etree.ElementTree as ET
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely import affinity
from shapely.geometry import LineString, MultiLineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import linemerge, unary_union

OUT = pathlib.Path(__file__).resolve().parent
PENS = {"KordansunSquare": {400: 64, 700: 82, 800: 102}, "HersheySans": {400: 76, 600: 84, 800: 105}}
SOURCE = {
    "KordansunSquare": ("hangeul_monoline_fonts/p5_hangeul_svgfonts/svg_fonts/KORDANSUN_wansung_svgfont.svg", "Kordansun Square",
        "Hangul centre lines from the AutoCAD font KORDANSUN.SHX (KORdansun.vf), author unknown, by way of "
        "p5-single-line-font-resources by Golan Levin."),
    "HersheySans": ("p5_single_line_svg_fonts/single_line_svg_fonts/Hershey/HersheySans1.svg", "Hershey Sans",
        "Centre lines from the Hershey Fonts, created by Dr. A. V. Hershey at the US National Bureau of Standards, "
        "by way of p5-single-line-font-resources by Golan Levin.")}
CAP, XHEIGHT = 700, 466  # Hershey Sans, after scaling


def read(path):
    glyphs = {}
    for e in ET.parse(path).getroot().iter():
        char = e.get("unicode") or ""
        if e.tag.endswith("}glyph") and len(char) == 1:
            lines = []
            for op, x, y in re.findall(r"([ML])\s*(-?[\d.]+)[ ,]+(-?[\d.]+)", e.get("d") or ""):
                if op == "M":
                    lines.append([])
                if not lines[-1] or lines[-1][-1] != (float(x), float(y)):
                    lines[-1].append((float(x), float(y)))
            glyphs[char] = ([l for l in lines if len(l) > 1], float(e.get("horiz-adv-x", 1000)))
    return glyphs


def is_dot(line):
    xs, ys = zip(*line)
    return line[0] == line[-1] and max(xs) - min(xs) < 90 and max(ys) - min(ys) < 90


def stretch(line, others, r):
    """Lengthen each free end by half the pen; leave an end that lands on another stroke where it is."""
    line = list(line)
    for end, before in ((0, 1), (-1, -2)):
        (x, y), (px, py) = line[end], line[before]
        if min((o.distance(Point(x, y)) for o in others), default=99) > 1:
            d = ((x - px) ** 2 + (y - py) ** 2) ** .5
            line[end] = (x + (x - px) / d * r, y + (y - py) / d * r)
    return line


def draw(lines, r):
    if not lines:
        return None
    merged = linemerge(MultiLineString(lines))
    parts, shapes = list(getattr(merged, "geoms", [merged])), []
    for i, part in enumerate(parts):
        pts = list(part.coords)
        if pts[0] == pts[-1]:  # a ring: start it half-way along its first side, so that no corner is left open
            mid = tuple((a + b) / 2 for a, b in zip(pts[0], pts[1]))
            pts = [mid] + pts[1:] + [mid]
        else:
            pts = stretch(pts, parts[:i] + parts[i + 1:], r)
        shapes.append(LineString(pts).buffer(r, cap_style="flat", join_style="mitre", mitre_limit=4))
    x0, y0, x1, y1 = MultiLineString(lines).bounds
    whole = unary_union(shapes).buffer(6, join_style="mitre").buffer(-6, join_style="mitre")  # closes hairline slits
    return whole.intersection(box(x0 - 2.5 * r, y0 - r, x1 + 2.5 * r, y1 + r))  # flat tops on A, M, N


def dot(line, r):
    side = r * 1.25
    x, y = [(min(v) + max(v)) / 2 for v in zip(*line)]
    if 60 < y < 200:
        y = side - r                 # full stops stand on the line that the letters stand on
    elif 300 < y < 350:
        y = XHEIGHT + r - side       # the upper dot of a colon
    return box(x - side, y - side, x + side, y + side)


def comma(x, r):
    side = r * 1.25
    b = box(x - side, -r, x + side, 2 * side - r)
    return b.union(LineString([(x + side - r * .8, 0), (x - side * .4, -r - side * 1.7)]).buffer(r * .8, cap_style="flat"))


def build(name, src):
    path, family, credit = SOURCE[name]
    raw, hangul = read(src / path), name == "KordansunSquare"
    if hangul:  # syllables only, at the size and place of the round-ended Kordansun files
        raw = {c: g for c, g in raw.items() if "\uac00" <= c <= "\ud7a3"}
        k, dx, dy = .95, 0, -132
    else:
        k = CAP / max(y for l in raw["H"][0] for _, y in l)
        xs = [x for l in raw["H"][0] for x, _ in l]
        dx, dy = (raw["H"][1] - max(xs) - min(xs)) / 2 * k, 0
    glyphs = {c: ([[(x * k + dx, y * k + dy) for x, y in l] for l in ls], adv * k) for c, (ls, adv) in raw.items()}
    for weight, pen in PENS[name].items():
        r, shapes = pen / 2, {}
        for c, (lines, adv) in glyphs.items():
            dots = [] if hangul else [l for l in lines if is_dot(l)]
            solid = [g for g in [draw([l for l in lines if l not in dots], r)] + [dot(l, r) for l in dots] if g]
            shapes[c] = (unary_union(solid) if solid else None, adv)
        if not hangul:
            stop, adv = shapes["."]
            x = stop.centroid.x
            shapes[","] = (comma(x, r), adv)
            shapes[";"] = (comma(x, r).union(affinity.translate(stop, 0, XHEIGHT + 2 * r - 2.5 * r)), adv)
            close = affinity.translate(comma(x, r), 0, CAP + 2 * r - 2.5 * r)
            shapes["\u2019"], shapes["\u2018"] = (close, adv), (affinity.rotate(close, 180), adv)
        order, cmap, table, metrics = [".notdef"], {}, {".notdef": TTGlyphPen(None).glyph()}, {".notdef": (500, 0)}
        for c, (shape, adv) in sorted(shapes.items()):
            g, p = f"uni{ord(c):04X}", TTGlyphPen(None)
            for poly in getattr(shape, "geoms", [shape] if shape else []):
                if poly.area < 20:
                    continue
                poly = orient(poly.simplify(.4), -1)
                for ring in (poly.exterior, *poly.interiors):
                    pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
                    p.moveTo(pts[0]); [p.lineTo(q) for q in pts[1:]]; p.closePath()
            order.append(g); cmap[ord(c)] = g; table[g] = p.glyph()
            metrics[g] = (round(adv), 0)
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(table)
        fb.setupHorizontalMetrics({g: (w, getattr(table[g], "xMin", 0) or 0) for g, (w, _) in metrics.items()})
        fb.setupHorizontalHeader(ascent=850, descent=-250)
        fb.setupNameTable({"familyName": family, "styleName": f"{weight}", "copyright": credit})
        fb.setupOS2(sTypoAscender=850, sTypoDescender=-250, sTypoLineGap=0, usWinAscent=900, usWinDescent=300,
                    usWeightClass=weight, sCapHeight=CAP, sxHeight=XHEIGHT)
        fb.setupPost(); fb.font.flavor = "woff2"
        fb.save(OUT / f"{name}-{weight}.woff2")
        print(f"{name}-{weight}.woff2", len(cmap), "characters", (OUT / f"{name}-{weight}.woff2").stat().st_size // 1024, "KB")


for font in PENS:
    build(font, pathlib.Path(sys.argv[1]))
