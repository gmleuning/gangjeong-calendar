"""Cut the calendar page's textures out of the source photos, at the photos' own resolution.

  header.webp      the header flap: "source photos/header fabric.jpg" at full size (2000 px wide, drawn at
                   1000 css px: 2x), its own fringe along the bottom, the dark ground keyed out
  strip-a.webp     the section-header strips: the bottom of the same fabric with its fringe, full size
  strip-b.webp     (b is a, turned left-right)
  ink-*.webp       the two printed blocks (button example.png, 20261210_170053.png), fitted to each black square
  cuts.json        sizes for previews/build_previews.py

Run from the repository root:  python3 img/build_textures.py
Needs Pillow and numpy.
"""
import json
import pathlib
import numpy as np
from PIL import Image, ImageOps, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source photos"
OUT = ROOT / "img"

FLAG = [SRC / f"PXL_20261210_{n} color.jpg" for n in ("050653164", "050706833", "050712484")]  # printed letters
FLAG_YELLOW = np.array([235., 211., 95.])                      # mean of the flag's yellow (photo 16)


def load(p, reduce=1):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    if reduce > 1:
        im = im.reduce(reduce)
    return np.asarray(im).astype(np.float32)


def yellowness(a):
    return (a[..., 0] + a[..., 1]) / 2 - a[..., 2]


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
    img.save(OUT / name, quality=90, method=6)


def low_light(a, k=16, r=12):
    """The light falling across a photo: shrink, blur, grow back."""
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    small = im.resize((max(1, im.width // k), max(1, im.height // k)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(small.resize(im.size, Image.BILINEAR)).astype(np.float32)


cuts = {"ink": {}}

# --- the header fabric: keyed off its dark ground by yellowness (the cloth and its threads are yellow, the
# ground is grey); the light across it evened out, measured on the cloth alone; moved to the flag's yellow
# with its own grain kept. Full size: nothing is scaled.
a = load(SRC / "header fabric.jpg")
yv = boxblur(yellowness(a), 1)
al = np.clip((yv - 12) / (55 - 12), 0, 1)
solid = al > .98
ground = np.median(a[al < .02], 0)
clothc = np.median(a[solid], 0)
a = decontaminate(a, al, ground, clothc)
fill = np.where(solid[..., None], a, clothc)
a = a / np.maximum(low_light(fill, k=16, r=10), 1) * clothc
a = np.clip((a - a[solid].mean(0)) + FLAG_YELLOW, 0, 255)
rows = np.where(al.mean(1) > .995)[0]
edge = int(rows.max())                                   # last row that is cloth all the way across
reach = int(np.where(al.mean(1) > .01)[0].max())          # last row any thread reaches
FAB = np.dstack([a, al])[:reach + 4]
save_rgba(FAB, "header.webp")
print("header.webp", FAB.shape[1], "x", FAB.shape[0], "cloth to row", edge)

# --- strips: the bottom of the same fabric, its fringe included, full size; taller than any header so the
# fringe always sits at the bottom of the box and the cut top is the box's own top.
body = 300
strip = FAB[edge - body:]
save_rgba(strip, "strip-a.webp")
save_rgba(strip[:, ::-1], "strip-b.webp")
cuts["strip"] = {"w": strip.shape[1], "h": strip.shape[0], "fringe": strip.shape[0] - body}
print("strip-a/b.webp", strip.shape[1], "x", strip.shape[0], "fringe", strip.shape[0] - body, "px")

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
    save_rgba(resize_rgba(b, w * 3, h * 3), f"ink-{key}.webp")
    cuts["ink"][key] = {"w": w, "h": h}
print("ink-*.webp", len(INK), "blocks")

(OUT / "cuts.json").write_text(json.dumps(cuts, indent=1))
print("cuts.json")
