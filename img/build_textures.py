"""Cut the calendar page's textures out of the source photos.

  white.jpg   off-white gauze (the ground of the page), from the six yellow-on-white photos (06:15-06:16)
  yellow.jpg  one large piece of the yellow cloth (061626974), folds evened out, shifted to the flag's yellow
  edge.webp   a real cut-and-rolled edge of that yellow cloth, laid horizontal: solid yellow on top,
              transparent below (from PXL_20261210_061628475)
  ink.jpg     the flag's black screen-print ink, assembled from patches inside its letter strokes

white.jpg and ink.jpg repeat without seams. Most photos have no single area big enough
to fill a page, so those three are stitched from many small patches on a wrapping grid.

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

# --- ink: inside the flag's letter strokes
ink = collect(FLAG, lambda a: a.mean(2) < 80, 176, 48, min_frac=.985)
quilt(ink, 176, 128, 9, np.mean([p.mean((0, 1)) for p in ink], 0), 1, "ink.jpg")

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

# --- band ends: the outline of a whole strip of the yellow cloth (061552184, lying on the gauze), as
# alpha masks for the section-header bands: band-l.png and band-r.png are its real ends, band-m.png a
# middle stretch mirrored onto itself so it repeats along any width. The strip lies a little off level;
# it is straightened first, by a line fitted to its top edge.
a = load(SRC / "PXL_20261210_061552184.jpg", reduce=2)
m = np.clip((yellowness(a) - 30) / (65 - 30), 0, 1)
ys, xs = np.where(m > .5)
m = m[ys.min() - 20:ys.max() + 20, xs.min() - 20:xs.max() + 20]
m = np.rot90(m, 1)                                         # now lying horizontal
cols = np.arange(int(m.shape[1] * .15), int(m.shape[1] * .85))
top = np.array([np.argmax(m[:, c] > .5) for c in cols])
slope = np.polyfit(cols, top, 1)[0]
im = Image.fromarray((m * 255).astype(np.uint8)).rotate(np.degrees(np.arctan(slope)), resample=Image.BICUBIC)
m = np.asarray(im).astype(float) / 255
ys, xs = np.where(m > .5)
m = m[ys.min() - 4:ys.max() + 4, xs.min() - 4:xs.max() + 4]
H = 240
im = Image.fromarray((m * 255).astype(np.uint8)).resize((round(m.shape[1] * H / m.shape[0]), H), Image.LANCZOS)
m = np.asarray(im)
cap = H // 2


def save_mask(arr, name):
    out = Image.new("RGBA", (arr.shape[1], arr.shape[0]), (0, 0, 0, 0))
    out.putalpha(Image.fromarray(arr))
    out.save(OUT / name, optimize=True)
    print(name, out.size)


save_mask(m[:, :cap], "band-l.png")
save_mask(m[:, -cap:], "band-r.png")
mid = m[:, cap:-cap]
save_mask(np.concatenate([mid, mid[:, ::-1]], 1), "band-m.png")
