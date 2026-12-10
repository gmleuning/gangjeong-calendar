"""Cut the calendar page's textures out of the source photos.

  white.jpg        off-white gauze (the ground of the page), from the six yellow-on-white photos (06:15-06:16)
  yellow.jpg       one large piece of the yellow cloth (061626974), folds evened out, in the flag's yellow
  edge.webp        a real cut edge of that cloth, laid horizontal, for the header flap (061628475)
  banner-N.webp    the strip of cloth in PXL_20261210_083142071 (raw), fitted to each section header with a
                   different bottom edge (banner-N-narrow.webp for phones)
  ink-*.webp       the two printed blocks (button example.png, 20261210_170053.png), fitted to each black square
  cuts.json        the border-image slice sizes of the banners and ink pieces, for previews/build_previews.py

white.jpg repeats without seams: no photo has one area big enough to fill a page, so it is stitched
from many small patches on a wrapping grid.

Run from the repository root:  python3 img/build_textures.py
Needs Pillow, numpy and rawpy.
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


def join(parts, xf):
    """Lay RGBA pieces end to end. Colour is cross-faded over xf px; the outline switches over at the
    column where the two pieces' outlines agree best, so no edge is doubled."""
    out = parts[0]
    for p in parts[1:]:
        t = np.linspace(0, 1, xf)[None, :, None]
        a, b = out[:, -xf:], p[:, :xf]
        cut = int(np.argmin(np.abs(a[..., 3] - b[..., 3]).sum(0)))
        mix = a * (1 - t) + b * t
        mix[:, :cut, 3], mix[:, cut:, 3] = a[:, :cut, 3], b[:, cut:, 3]
        out = np.concatenate([out[:, :-xf], mix, p[:, xf:]], 1)
    return out


def to_aspect(b, ratio, r):
    """Close up or lengthen a piece through its middle to width/height = ratio, keeping both ends."""
    H, W = b.shape[:2]
    want = int(H * ratio)
    xf = int(H * .25)
    end = min(want // 2 + xf, W // 2)
    pieces, total = [b[:, :end]], end
    while total + end - xf < want:
        m = min(W - H, int(H * 1.5))
        x = int(r.integers(H // 2, W - H // 2 - m))
        pieces.append(b[:, x:x + m])
        total += m - xf
    pieces.append(b[:, -end:])
    out = join(pieces, xf)
    over = out.shape[1] - want                       # trim the overlap out of the middle
    if over > 0:
        c = out.shape[1] // 2
        out = np.concatenate([out[:, :c - over // 2], out[:, c - over // 2 + over:]], 1)
    return out


def resize_rgba(x, w, h):
    rgb = Image.fromarray(np.clip(x[..., :3], 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    al = Image.fromarray((np.clip(x[..., 3], 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    return np.dstack([np.asarray(rgb).astype(np.float32), np.asarray(al).astype(np.float32) / 255])


def save_rgba(x, name):
    img = Image.fromarray(np.clip(x[..., :3], 0, 255).astype(np.uint8)).convert("RGBA")
    img.putalpha(Image.fromarray((np.clip(x[..., 3], 0, 1) * 255).astype(np.uint8)))
    img.save(OUT / name, quality=86, method=6)


# --- yellow: the strip of cloth in PXL_20261210_083142071 (the camera's raw file), laid horizontal with
# its real ends. Each section header gets it lengthened through the middle to the header's proportions,
# from different stretches and either long edge at the bottom, so no two bottom fringes are the same.
import rawpy
raw = rawpy.imread(str(SRC / "PXL_20261210_083142071.RAW-02.ORIGINAL.dng"))
a = raw.postprocess(use_camera_wb=True, output_bps=8).astype(np.float32)
yv = boxblur(yellowness(a), 1)
cl, bg_y = np.percentile(yv, 95), np.median(yv)
al = np.clip((yv - bg_y - .35 * (cl - bg_y)) / (.35 * (cl - bg_y)), 0, 1)
bgc = np.median(a[al < .02], 0)
ys, xs = np.where(al > .5)
rows = np.arange(ys.min() + 100, ys.max() - 100)
mid = np.array([np.where(al[y] > .5)[0].mean() for y in rows])          # the strip's centre line
deg = -np.degrees(np.arctan(np.polyfit(rows, mid, 1)[0]))
a = rotate_f(a, deg, bgc)
al = rotate_f(al, deg, 0.0)
ys, xs = np.where(al > .04)
pad = 6
a = a[ys.min() - pad:ys.max() + pad, xs.min() - pad:xs.max() + pad]
al = al[ys.min() - pad:ys.max() + pad, xs.min() - pad:xs.max() + pad]
a = decontaminate(a, al, bgc, np.median(a[al > .98], 0))
a = recolour(a, al > .98, FLAG_YELLOW, YEL_STD)
STRIP = np.rot90(np.dstack([a, al]), 1)                                  # lying down
print("strip", STRIP.shape[1], "x", STRIP.shape[0])

BANNERS = {   # header: (desktop size, phone size) in CSS px, from the preview at 1280 and 390 wide
    1: ((992, 62), (358, 54)), 2: ((992, 62), (358, 54)), 3: ((992, 62), (358, 85)),
    4: ((992, 62), (358, 54)), 5: ((992, 62), (358, 54)),
}
cuts = {"banners": {}, "ink": {}}
for n, sizes in BANNERS.items():
    cuts["banners"][n] = {}
    for kind, (w, h) in zip(("wide", "narrow"), sizes):
        r = np.random.default_rng(n * 10 + (kind == "narrow"))
        s = STRIP[::-1] if n % 2 == 0 else STRIP          # even headers: the other long edge hangs at the bottom
        if r.random() < .5:
            s = s[:, ::-1]
        b = to_aspect(s, w / h, r)
        name = f"banner-{n}{'' if kind == 'wide' else '-narrow'}.webp"
        save_rgba(resize_rgba(b, w * 2, h * 2), name)
        cuts["banners"][n][kind] = {"w": w, "h": h}
print("banner-*.webp", len(BANNERS), "headers x 2")


# --- black squares: the two printed blocks the designer cut out ("button example.png" and
# 20261210_170053.png), repeated: each box gets one of them, alternating, closed up or lengthened through
# its middle to the box's proportions. Corners, sides and the bleed along the bottom stay the block's own.
INK_K = np.array([36., 35., 31.])                      # the flag's ink


def block(path):
    a = load(path)
    L = boxblur(a.mean(2), 1)
    al = np.clip((172 - L) / (172 - 85), 0, 1)              # the cloth and its weave shadows drop out
    ys, xs = np.where(al > .04)
    al, a = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1], a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    paper = np.median(load(path)[:20].reshape(-1, 3), 0)
    rgb = decontaminate(a, al, paper, INK_K)
    lum = rgb.mean(2, keepdims=True)
    rgb = np.clip(INK_K + (lum - 50) * .8, 0, 255) * np.ones(3)
    return np.dstack([rgb, al])


BLOCKS = [block(SRC / "button example.png"), block(SRC / "20261210_170053.png")]
INK = {   # box: its size in CSS px (from the preview at 1280 and 390 wide); drawn at 2x
    "village": (298, 35), "archive": (209, 35), "archive-narrow": (87, 42), "btn-1": (330, 93), "btn-2": (330, 93),
    "btn-3": (330, 93), "copy": (101, 36), "v-agenda": (86, 35), "v-week": (83, 35), "v-month": (89, 35),
    "l-ko": (71, 35), "l-en": (75, 35),
}
for n, (key, (w, h)) in enumerate(INK.items()):
    b = to_aspect(BLOCKS[n % 2], w / h, np.random.default_rng(100 + n))
    save_rgba(resize_rgba(b, w * 2, h * 2), f"ink-{key}.webp")
    cuts["ink"][key] = {"w": w, "h": h}
print("ink-*.webp", len(INK), "blocks")

(OUT / "cuts.json").write_text(json.dumps(cuts, indent=1))
print("cuts.json")
