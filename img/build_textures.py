"""Cut the calendar page's textures out of the source photos.

  white.jpg        off-white gauze (the ground of the page), from the six yellow-on-white photos (06:15-06:16)
  yellow.jpg       one large piece of the yellow cloth (061626974), folds evened out, in the flag's yellow
  edge.webp        a real cut edge of that cloth, laid horizontal, for the header flap (061628475)
  banner-1..5.webp one piece of cloth per section header, each from a different photo and edge
                   (and banner-N-narrow.webp, another stretch of the same edge, for phones)
  ink-*.webp       one printed stroke per black square, from the five 17:00 photos of the flag's print
  cuts.json        the border-image slice sizes of the banners and ink pieces, for previews/build_previews.py

white.jpg repeats without seams: no photo has one area big enough to fill a page, so it is stitched
from many small patches on a wrapping grid.

Run from the repository root:  python3 img/build_textures.py
Needs Pillow and numpy.
"""
import pathlib
import numpy as np
from PIL import Image, ImageOps, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source photos"
OUT = ROOT / "img"
rng = np.random.default_rng(3)

NEW = sorted(SRC.glob("PXL_20261210_061*.jpg"))               # yellow cloth on white gauze
FLAG = [SRC / f"PXL_20261210_{n} color.jpg" for n in ("050653164", "050706833", "050712484")]  # printed letters
FLAG_YELLOW = np.array([235., 211., 95.])                      # mean of the flag's yellow (photo 16)
OFF_WHITE = np.array([241., 238., 230.])


def load(p, reduce=1):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    if reduce > 1:
        im = im.reduce(reduce)
    return np.asarray(im).astype(np.float32)


def yellowness(a):
    return (a[..., 0] + a[..., 1]) / 2 - a[..., 2]


def quilt(patches, patch, step, n, tone, contrast, out, q=80):
    """Lay random patches (turned, flipped) on a wrapping grid and cross-fade them: a seamless tile.
    Each patch is set to the same mean (tone) and its grain scaled by `contrast`."""
    size = n * step
    acc = np.zeros((size, size, 3), np.float32)
    wsum = np.zeros((size, size, 1), np.float32)
    w1 = np.sin(np.linspace(0, np.pi, patch)) ** 2 + 1e-3
    win = (w1[:, None] * w1[None, :])[..., None]
    std_all = np.mean([p.std((0, 1)) for p in patches], 0)
    for gy in range(n):
        for gx in range(n):
            p = patches[rng.integers(len(patches))]
            p = np.rot90(p, rng.integers(4))
            if rng.random() < .5:
                p = p[:, ::-1]
            p = (p - p.mean((0, 1))) / np.maximum(p.std((0, 1)), 1) * std_all * contrast + tone
            ys = (gy * step + np.arange(patch)) % size
            xs = (gx * step + np.arange(patch)) % size
            acc[np.ix_(ys, xs)] += p * win
            wsum[np.ix_(ys, xs)] += win
    img = Image.fromarray(np.clip(acc / wsum, 0, 255).astype(np.uint8))
    img.save(OUT / out, quality=q, optimize=True, progressive=True)
    print(out, img.size, f"from {len(patches)} patches")


def collect(photos, keep, patch, stride, reduce=1, min_frac=.995):
    found = []
    for p in photos:
        a = load(p, reduce)
        m = keep(a)
        for y in range(0, a.shape[0] - patch, stride):
            for x in range(0, a.shape[1] - patch, stride):
                if m[y:y + patch, x:x + patch].mean() >= min_frac:
                    found.append(a[y:y + patch, x:x + patch])
    return found


# --- white gauze: the photos are underexposed; lift to a warm off-white and calm the weave so text reads
white = collect(NEW, lambda a: (yellowness(a) < 18) & (a.mean(2) > 140), 256, 96, reduce=2)
quilt(white, 256, 192, 6, OFF_WHITE, .45, "white.jpg")

# --- yellow cloth, in the flag's yellow: one large piece from 061626974 (most of that frame is yellow).
# Folds and uneven light are taken out by dividing by a heavily blurred copy; weave and specks stay.
a = load(SRC / "PXL_20261210_061626974.jpg")[300:3500, 700:3072]
blur = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(70))).astype(np.float32)
flat = a / np.maximum(blur, 1) * blur.reshape(-1, 3).mean(0)
m_s, s_s = flat.reshape(-1, 3).mean(0), flat.reshape(-1, 3).std(0)
flat = (flat - m_s) * .75 + FLAG_YELLOW
img = Image.fromarray(np.clip(flat, 0, 255).astype(np.uint8))
img = img.resize((1600, round(img.height * 1600 / img.width)), Image.LANCZOS)
img.save(OUT / "yellow.jpg", quality=80, optimize=True, progressive=True)
print("yellow.jpg", img.size, "(one piece; does not tile)")
YEL_MEAN = np.asarray(img).reshape(-1, 3).astype(float).mean(0)     # the edge is matched to this exactly
YEL_STD = np.asarray(img).reshape(-1, 3).astype(float).std(0)

# --- edge: the right-hand edge of the strip in 061628475 (yellow left, gauze right), turned so the
# yellow is on top. Alpha from yellowness (the gauze has none); colour moved to the flag's yellow.
src = load(SRC / "PXL_20261210_061628475.jpg")[:, 640:1440]          # the edge runs near x=1040
band = np.rot90(src, -1)                                                # now 4080 wide, yellow on top
yv = yellowness(band)
alpha = np.clip((yv - 30) / (65 - 30), 0, 1)
alpha[:250] = 1
body = band[:250][yv[:250] > 60]
rgb = np.clip((band - body.mean(0)) / body.std(0) * YEL_STD + YEL_MEAN, 0, 255)   # same colour and grain as yellow.jpg
rows = np.where(alpha.mean(1) > .002)[0]
bottom = min(band.shape[0], rows.max() + 20)
img = Image.fromarray(rgb[150:bottom].astype(np.uint8)).convert("RGBA")
img.putalpha(Image.fromarray((alpha[150:bottom] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)))
img = img.resize((2000, round(img.height * 2000 / img.width)), Image.LANCZOS)
img.save(OUT / "edge.webp", quality=85, method=6)
print("edge.webp", img.size)



# ------------------------------------------------------------------------------------------------
# Cut-outs. Every banner and every black square is its own piece, cut from a different place in the
# photos, with the real edge of the cloth or of the printed stroke. They are drawn with CSS
# border-image: the corners keep their size and the middle stretches, so no end is ever cut square.
# Their slice sizes go to img/cuts.json for previews/build_previews.py.
import json


def boxblur(a, r):
    """Gaussian-like blur of a float array (2-D or 3-D) by three box passes on each axis."""
    r = max(1, int(r))
    out = a.astype(np.float32)
    for ax in (0, 1):
        for _ in range(3):
            pad = [(0, 0)] * out.ndim
            pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(out, pad, mode="edge"), axis=ax)
            hi = np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax)
            lo = np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)
            out = (hi - lo) / (2 * r + 1)
    return out


def rotate_f(a, deg, fill):
    """Rotate a float array (H,W) or (H,W,3) counter-clockwise, filling with `fill`."""
    chans = [a] if a.ndim == 2 else [a[..., i] for i in range(a.shape[2])]
    fills = [fill] if a.ndim == 2 else list(fill)
    res = []
    for c, f in zip(chans, fills):
        im = Image.fromarray(np.clip(c * (255 if a.ndim == 2 else 1), 0, 255).astype(np.uint8))
        im = im.rotate(deg, resample=Image.BICUBIC, fillcolor=int(f * (255 if a.ndim == 2 else 1)))
        res.append(np.asarray(im).astype(np.float32) / (255 if a.ndim == 2 else 1))
    return res[0] if a.ndim == 2 else np.stack(res, 2)


def scaled(a, s):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return np.asarray(im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)).astype(np.float32)


def recolour(rgb, solid, mean, std):
    """Even out the light across the piece (divide by a blur of its solid part), then move it to the target
    colour and grain."""
    w = solid.astype(np.float32)[..., None]
    low = boxblur(rgb * w, 30) / np.maximum(boxblur(w, 30), 1e-3)
    flat = rgb / np.maximum(low, 1) * (rgb[solid].mean(0) if solid.any() else 1)
    m, s = flat[solid].mean(0), flat[solid].std(0)
    return np.clip((flat - m) / np.maximum(s, 1) * std + mean, 0, 255)


def decontaminate(rgb, al, bg, inside):
    """Take the background's colour back out of half-transparent pixels (frayed threads, ink bleed)."""
    a = al[..., None]
    out = (rgb - (1 - a) * bg) / np.maximum(a, .25)
    return np.where(a > .04, out, inside)


def cloth_edge(name, box, k, length):
    """A straight stretch of real cut edge from one photo, turned so the cloth is on top, levelled,
    and scaled so it is `length` px long. Returns rgb, alpha, the row where the cloth ends, and how far
    the fray reaches below it."""
    y0, y1, x0, x1 = box
    a = np.rot90(load(SRC / f"PXL_20261210_{name}.jpg")[y0:y1, x0:x1], k)
    a = scaled(a, length / a.shape[1])
    yv = boxblur(yellowness(a), 1)
    n = a.shape[0]
    cl, bg_y = np.median(yv[: n // 8]), np.median(yv[-n // 8:])
    d = cl - bg_y
    al = np.clip((yv - bg_y - .3 * d) / (.4 * d), 0, 1)
    depth = np.argmax(al < .5, axis=0).astype(float)
    cols = np.arange(a.shape[1])
    keep = np.abs(depth - np.median(depth)) < 80
    slope = np.polyfit(cols[keep], depth[keep], 1)[0]
    deg = np.degrees(np.arctan(slope))
    bgc = np.median(a[-n // 8:].reshape(-1, 3), 0)
    clc = np.median(a[: n // 8].reshape(-1, 3), 0)
    a = rotate_f(a, deg, clc)
    top_fill, bot_fill = rotate_f(al, deg, 1.0), rotate_f(al, deg, 0.0)
    al = np.where(np.arange(n)[:, None] < n // 2, top_fill, bot_fill)
    m = int(abs(slope) * a.shape[1] / 2) + 4                      # drop the corners the turn filled in
    a, al = a[:, m:-m], al[:, m:-m]
    b = int(np.median(np.argmax(al < .5, axis=0)))
    reach = np.where(al.mean(1) > .004)[0].max() - b
    a = decontaminate(a, al, bgc, clc)
    a = recolour(a, al > .98, YEL_MEAN, YEL_STD * .9)
    return a, al, b, int(reach)


def banner(name, box, k, out, seed, Wc, Hb=112, length=2100):
    """One section-header banner: the stretch of edge along the bottom, other stretches of the same
    edge turned to make the top and the two ends."""
    r = np.random.default_rng(seed)
    rgb, al, b, reach = cloth_edge(name, box, k, length)
    fb = min(reach, 120)
    e = t = max(10, min(int(reach * .4), 28))                # top and ends: the same edge, pressed shallower
    Wt, Hc = Wc + 2 * e, t + Hb + fb
    assert b >= Hb + t + 4, (name, b)
    W = al.shape[1]
    x0 = int(r.integers(0, W - Wt))
    pic = rgb[b - Hb - t:b + fb, x0:x0 + Wt]
    A = al[b - Hb - t:b + fb, x0:x0 + Wt].copy()
    Lm = 24

    def seg(width, depth):                                    # a stretch of edge squeezed to `depth` px of fray
        x = int(r.integers(0, W - width))
        raw = al[b - 60:b + fb, x:x + width]
        im = Image.fromarray((raw * 255).astype(np.uint8)).resize((width, Lm + depth), Image.LANCZOS)
        m = np.asarray(im).astype(np.float32) / 255
        m[:Lm] = np.maximum(m[:Lm], np.linspace(1, 0, Lm)[:, None] ** .5)   # keep the body whole
        return m

    A[:t + Lm] *= np.rot90(seg(Wt, t), 2)                     # top
    A[:, :e + Lm] *= np.rot90(seg(Hc, e), -1)                 # left end
    A[:, -(e + Lm):] *= np.rot90(seg(Hc, e), 1)               # right end
    fade = np.minimum(np.minimum(np.arange(Hc)[:, None], np.arange(Hc)[::-1][:, None]),
                      np.minimum(np.arange(Wt)[None], np.arange(Wt)[::-1][None]))
    A = np.maximum(A, np.clip((boxblur(A, 4) - .6) / .3, 0, 1))   # close pinholes in the body; threads stay
    A *= np.clip(fade / 6, 0, 1)                              # no thread ends on the image's own edge
    img = Image.fromarray(pic.astype(np.uint8)).convert("RGBA")
    img.putalpha(Image.fromarray((A * 255).astype(np.uint8)))
    img.save(OUT / out, quality=86, method=6)
    print(out, img.size, f"from {name}, fray {reach}px")
    return {"top": t, "bottom": fb, "side": e, "w": Wt, "h": Hc}


cuts = {"banners": {}, "ink": {}}
BANNERS = [   # photo, (y0, y1, x0, x1) in the upright photo, quarter-turns to put the cloth on top
    ("061600237", (250, 1900, 600, 3072), 2),           # its top edge: frayed, loose threads
    ("061608947", (2300, 4000, 1000, 3072), 0),         # cut edge, ragged
    ("061617024", (0, 4080, 1000, 2900), -1),           # loops
    ("045026878", (1700, 3500, 0, 3072), 0),            # fine even fringe
    ("061552184", (300, 3700, 400, 1800), 1),           # the long side of the narrow strip
]
cuts["banners-narrow"] = {}
for i, (name, box, k) in enumerate(BANNERS, 1):         # a wide piece for screens, a narrow one for phones
    cuts["banners"][i] = banner(name, box, k, f"banner-{i}.webp", seed=i, Wc=1800)
    cuts["banners-narrow"][i] = banner(name, box, k, f"banner-{i}-narrow.webp", seed=i + 10, Wc=800)


# --- black squares: the printed strokes in the five 17:00 photos (yellow flag cloth, black screen print).
# Each square is one stroke cut out with its real end: the end's two corners, the stroke's two long
# sides and the ink's bleed into the cloth. The end is used again, turned round, for the other end.
# The cloth is keyed out, so pinholes in the ink and the bleed show the page's gauze through them.
STROKES = sorted(SRC.glob("20261210_1700*.jpg"))
INK_K = np.array([36., 35., 31.])                      # the flag's ink, as in photo 16


def otsu(v):
    h, _ = np.histogram(v, 256, (0, 256))
    p = h / h.sum()
    best, t = 0, 128
    for k in range(1, 255):
        w0 = p[:k].sum()
        if 0 < w0 < 1:
            m0 = (p[:k] * np.arange(k)).sum() / w0
            m1 = (p[k:] * np.arange(k, 256)).sum() / (1 - w0)
            if w0 * (1 - w0) * (m0 - m1) ** 2 > best:
                best, t = w0 * (1 - w0) * (m0 - m1) ** 2, k
    return t


def stroke(path):
    a = load(path, reduce=2)
    L = a.mean(2)
    Ls = boxblur(L, 6)
    ink = Ls < otsu(Ls)
    cols = np.where(ink.mean(0) > .5)[0]
    run = max(np.split(cols, np.where(np.diff(cols) > 1)[0] + 1), key=len)
    c0, c1 = run[0], run[-1]
    rows = np.where(ink[:, c0:c1].mean(1) > .5)[0]
    r0, r1 = rows.min(), rows.max()
    if r0 > 20:                                   # the end is at the top: turn it to the bottom
        a, L, ink = a[::-1], L[::-1], ink[::-1]
        r0, r1 = L.shape[0] - 1 - r1, L.shape[0] - 1 - r0
    core = ink & (boxblur(ink.astype(np.float32), 10) > .99)
    paper = ~ink & (boxblur(ink.astype(np.float32), 10) < .01)
    return dict(a=a, L=L, c0=c0, c1=c1, r0=r0, r1=r1, inkL=np.median(L[core]), bgL=np.median(L[paper]),
                inkc=np.median(a[core], 0), bgc=np.median(a[paper], 0))


def ink_piece(s, pos, flip, out, H=150):
    w = s["c1"] - s["c0"]
    m = int(.1 * w)
    x0, x1 = s["c0"] - m, s["c1"] + m
    end = int(.45 * w)
    body = int(1.1 * w)
    E = slice(s["r1"] - end, s["r1"] + m)
    lo, hi = s["r0"] + int(.05 * w), s["r1"] - end - body
    rb = int(lo + pos * max(hi - lo, 0))
    B = slice(rb, rb + body)
    paper, inkref = s["bgL"] * .82, s["inkL"] * 1.35            # the weave's own shadows stay paper; the core is solid
    al = np.clip((paper - s["L"]) / (paper - inkref), 0, 1)
    rgb = decontaminate(s["a"], al, s["bgc"], s["inkc"])
    lum = rgb.mean(2, keepdims=True)                              # the flag's warm black, keeping the photo's grain
    rgb = np.clip(INK_K + (lum - s["inkL"]) * .8, 0, 255) * np.ones(3)
    rgba = np.dstack([rgb, al])[:, x0:x1]
    e, bpart = rgba[E], rgba[B]
    parts = [np.rot90(e, 2), bpart, e]
    xf = int(.08 * w)                                     # cross-fade the joins
    pic = parts[0]
    for p in parts[1:]:
        t = np.linspace(0, 1, xf)[:, None, None]
        pic = np.concatenate([pic[:-xf], pic[-xf:] * (1 - t) + p[:xf] * t, p[xf:]], 0)
    pic = np.rot90(pic, 1)                                # lying down: ends left and right
    if flip & 1:
        pic = pic[:, ::-1]
    if flip & 2:
        pic = pic[::-1]
    sc = H / pic.shape[0]
    rgb = scaled(pic[..., :3], sc)
    alp = np.asarray(Image.fromarray((pic[..., 3] * 255).astype(np.uint8)).resize((rgb.shape[1], rgb.shape[0]), Image.LANCZOS))
    img = Image.fromarray(rgb.astype(np.uint8)).convert("RGBA")
    img.putalpha(Image.fromarray(alp))
    img.save(OUT / out, quality=88, method=6)
    edge = round(m * sc) + 4                              # the bleed band along each side
    print(out, img.size)
    return {"edge": edge, "end": edge + round(.06 * w * sc), "w": img.width, "h": img.height}


S = [stroke(p) for p in STROKES]
for p, s in zip(STROKES, S):
    print(p.name, "stroke", s["c1"] - s["c0"], "px wide; ink L", round(s["inkL"]), "cloth L", round(s["bgL"]))
INK = {   # which black square gets which stroke: (stroke, where along it the middle is cut, flips)
    "village": (3, .1, 0), "archive": (4, .2, 0), "btn-1": (0, .5, 0), "btn-2": (1, .4, 0), "btn-3": (2, .5, 0),
    "copy": (3, .7, 1), "v-agenda": (4, .7, 2), "v-week": (0, 0, 3), "v-month": (1, 1, 1),
    "l-ko": (2, 0, 2), "l-en": (3, .4, 3),
}
for key, (si, pos, flip) in INK.items():
    cuts["ink"][key] = ink_piece(S[si], pos, flip, f"ink-{key}.webp")

(OUT / "cuts.json").write_text(json.dumps(cuts, indent=1))
print("cuts.json")
