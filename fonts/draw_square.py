"""Draw the calendar page's two single-line fonts with a square pen: flat ends, sharp corners, square dots.

  python3 fonts/draw_square.py PATH_TO/p5-single-line-font-resources      (needs fonttools, brotli, shapely)

Source: https://github.com/golanlevin/p5-single-line-font-resources
Writes KordansunSquare-*.woff2 and HersheySans-*.woff2 beside this file. PENS sets the stroke widths, in
thousandths of an em. After a change, run justify_titles.py: a wider pen moves the edges of the titles.
"""
import pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
from math import atan2, degrees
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
GAP = 26                 # least blank space between a vowel's short arm and its consonant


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


def stretch(line, others, r, hangul):
    """Finish both ends of a stroke. A free end grows by half the pen; the short arm of a vowel (\u3153 \u3155 \u3154 \u3156) grows
    less where it would run into its consonant. An end that meets another stroke stops there, or, if it carries on
    that stroke's line, overlaps it a little."""
    line, laps = list(line), {}
    for end, before in ((0, 1), (-1, -2)):
        (x, y), (px, py) = line[end], line[before]
        d = ((x - px) ** 2 + (y - py) ** 2) ** .5
        ux, uy = (x - px) / d, (y - py) / d
        at = end % len(line)
        own = [i for i, (a, b) in enumerate(line) if abs(i - at) > 2 and abs(a - x) + abs(b - y) < 1]
        if own:
            for bx, by in line[max(0, own[0] - 1):own[0]] + line[own[0] + 1:own[0] + 2]:
                n = ((bx - x) ** 2 + (by - y) ** 2) ** .5
                if ((bx - x) * ux + (by - y) * uy) / n > .7:
                    laps[end] = (x + (bx - x) / n * min(n, r), y + (by - y) / n * min(n, r))
        elif min((LineString(o).distance(Point(x, y)) for o in others), default=99) > 1:
            grow = r
            if hangul and ux < -.95 and others:
                face = LineString([(x, y - r * .95), (x, y + r * .95)])
                ahead = box(x - r - GAP, y - r * .95, x, y + r * .95)
                body = [LineString(o).buffer(r, cap_style="flat", join_style="mitre").intersection(ahead) for o in others]
                room = min((face.distance(b) for b in body if not b.is_empty), default=2 * r)
                if room > GAP / 3:  # nearer than that, the two are meant to touch
                    grow = min(r, max(0, room - GAP))
            line[end] = (x + ux * grow, y + uy * grow)
        else:
            for o in others:
                for a, b in ((o[0], o[1]), (o[-1], o[-2])):
                    n = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5
                    vx, vy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
                    if abs(a[0] - x) + abs(a[1] - y) < 1 and vx * ux + vy * uy > .7:
                        laps[end] = (x + vx * min(n, r), y + vy * min(n, r))
    return [laps[e] for e in (0,) if e in laps] + line + [laps[e] for e in (-1,) if e in laps]


def sharpest(pts):
    """The smallest corner of a stroke, in degrees; below 30 its point would be a long spike, so it is cut off."""
    corners = [180]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        turn = atan2(a[1] - b[1], a[0] - b[0]) - atan2(c[1] - b[1], c[0] - b[0])
        corners.append(abs((degrees(turn) + 180) % 360 - 180))
    return min(corners)


def draw(lines, r, hangul):
    if not lines:
        return None
    merged = linemerge(MultiLineString(lines))
    parts, shapes = list(getattr(merged, "geoms", [merged])), []
    for i, part in enumerate(parts):
        pts = list(part.coords)
        others = [list(o.coords) for o in parts[:i] + parts[i + 1:]]
        if pts[0] == pts[-1]:  # a ring: start it half-way along its first side, so no corner is left open
            mid = tuple((a + b) / 2 for a, b in zip(pts[0], pts[1]))
            pts = [mid] + pts[1:] + [mid]
        else:
            pts = stretch(pts, others, r, hangul)
        shapes.append(LineString(pts).buffer(r, cap_style="flat", join_style="mitre",
                                              mitre_limit=1.5 if sharpest(pts) < 30 else 4))
    x0, y0, x1, y1 = MultiLineString(lines).bounds
    whole = unary_union(shapes).buffer(6, join_style="mitre").buffer(-6, join_style="mitre").buffer(0)  # closes hairline slits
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


def build(name, weight, src):
    path, family, credit = SOURCE[name]
    raw, hangul = read(src / path), name == "KordansunSquare"
    if hangul:  # syllables only, at the size and place of the round-ended Kordansun files
        raw = {c: g for c, g in raw.items() if "\uac00" <= c <= "\ud7a3"}
        k, dx, dy = .95, 0, -132
    else:
        raw["-"] = ([[(220, 284), (430, 284)]], 461)  # the original is as long as a dash
        k = CAP / max(y for l in raw["H"][0] for _, y in l)
        xs = [x for l in raw["H"][0] for x, _ in l]
        dx, dy = (raw["H"][1] - max(xs) - min(xs)) / 2 * k, 0
    glyphs = {c: ([[(x * k + dx, y * k + dy) for x, y in l] for l in ls], adv * k) for c, (ls, adv) in raw.items()}
    pen = PENS[name][weight]
    r, shapes = pen / 2, {}
    for c, (lines, adv) in glyphs.items():
        dots = [] if hangul else [l for l in lines if is_dot(l)]
        solid = [g for g in [draw([l for l in lines if l not in dots], r, hangul)] + [dot(l, r) for l in dots] if g]
        shapes[c] = (unary_union(solid) if solid else None, adv)
    if not hangul:
        stop, adv = shapes["."]
        x = stop.centroid.x
        shapes[","] = (comma(x, r), adv)
        shapes[";"] = (comma(x, r).union(affinity.translate(stop, 0, XHEIGHT + 2 * r - 2.5 * r)), adv)
        close = affinity.translate(comma(x, r), 0, CAP + 2 * r - 2.5 * r)
        shapes["\u2019"], shapes["\u2018"] = (close, adv), (affinity.rotate(close, 180), adv)
        for double, single in (("\u201d", "\u2019"), ("\u201c", "\u2018")):
            one = shapes[single][0]
            shapes[double] = (one.union(affinity.translate(one, 3.6 * r)), adv + 3.6 * r)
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


if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        for job in [pool.submit(build, name, w, pathlib.Path(sys.argv[1])) for name in PENS for w in PENS[name]]:
            job.result()
