"""Cut the calendar page's textures out of the source photos.

  cloth.jpg  plain yellow cloth (photo 12), colour-matched to the printed banner (photo 16)
  fray.webp  the frayed bottom edge of the same cloth, cut out (transparent below)
  ink.jpg    black screen-print ink from inside a letter stroke of the banner (photo 16)

Run from the repository root:  python3 img/build_textures.py
Needs Pillow and numpy.
"""
import pathlib
import numpy as np
from PIL import Image, ImageOps, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source photos"
OUT = ROOT / "img"
CLOTH_PHOTO = SRC / "PXL_20261210_045026878.jpg"           # cloth + frayed edge on a grey floor
BANNER_PHOTO = SRC / "PXL_20261210_050712484 color.jpg"    # printed "NAVAL", colour-corrected


def load(p):
    return np.asarray(ImageOps.exif_transpose(Image.open(p)).convert("RGB")).astype(np.float32)


cloth_src = load(CLOTH_PHOTO)
banner = load(BANNER_PHOTO)

# --- colour: move the cloth photo's yellow onto the banner's yellow, channel by channel
plain = cloth_src[150:2900]
lum = banner.mean(2)
target = banner[lum > 150]
m_s, s_s = plain.reshape(-1, 3).mean(0), plain.reshape(-1, 3).std(0)
m_t, s_t = target.mean(0), target.std(0)
# keep the photo's own contrast (wrinkles, weave) a little stronger than the flat banner's
gain = np.maximum(s_t / s_s, .75)


WASH = .22   # blend toward the banner's flat yellow, so the weave is calmer under text


def match(a):
    return np.clip(((a - m_s) * gain + m_t) * (1 - WASH) + m_t * WASH, 0, 255)


def save_jpg(a, name, width, q):
    im = Image.fromarray(a.astype(np.uint8))
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(OUT / name, quality=q, optimize=True, progressive=True)
    return im.size


# --- cloth: the plain part above the edge
print("cloth.jpg", save_jpg(match(plain), "cloth.jpg", 1600, 78))

# --- fray: rows around the edge; the floor is grey, the cloth and its threads are saturated
band = cloth_src[2700:3150]          # ends just below the longest threads
# yellowness: how far red+green sit above blue; the grey floor and its shadows have none
yel = (band[..., 0] + band[..., 1]) / 2 - band[..., 2]
alpha = np.clip((yel - 38) / (70 - 38), 0, 1)
alpha[:120] = 1                                   # solid cloth above the fringe
a_img = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
rgba = Image.fromarray(match(band).astype(np.uint8)).convert("RGBA")
rgba.putalpha(a_img)
w = 1600
rgba = rgba.resize((w, round(rgba.height * w / rgba.width)), Image.LANCZOS)
rgba.save(OUT / "fray.webp", quality=82, method=6)
print("fray.webp", rgba.size)

# --- ink: inside the bottom stroke of the "M", used with background-size:cover (mirroring left a seam)
ink = banner[3222:3382, 700:2500]
print("ink.jpg", save_jpg(ink, "ink.jpg", 1800, 80))

# --- ink field: a seamless 1152px tile of printed black for large areas.
# No photo has a solid ink area bigger than ~300px (the print is letter strokes), so patches from
# inside the strokes of photos 15 and 16 are laid on a wrapping grid, turned at random, and
# cross-faded where they overlap.
rng = np.random.default_rng(3)
PATCH, STEP = 176, 128
patches = []
for photo in [BANNER_PHOTO, SRC / "PXL_20261210_050706833 color.jpg", SRC / "PXL_20261210_050653164 color.jpg"]:
    a = load(photo)
    dark = a.mean(2) < 80
    for y in range(0, a.shape[0] - PATCH, 48):
        for x in range(0, a.shape[1] - PATCH, 48):
            if dark[y:y + PATCH, x:x + PATCH].mean() > .985:
                patches.append(a[y:y + PATCH, x:x + PATCH])
print("ink patches found:", len(patches))
mean_all = np.mean([p.mean((0, 1)) for p in patches], 0)
std_all = np.mean([p.std((0, 1)) for p in patches], 0)
N = 9
size = N * STEP
acc = np.zeros((size, size, 3), np.float32)
wsum = np.zeros((size, size, 1), np.float32)
win1 = np.sin(np.linspace(0, np.pi, PATCH)) ** 2 + 1e-3
win = (win1[:, None] * win1[None, :])[..., None]
for gy in range(N):
    for gx in range(N):
        p = patches[rng.integers(len(patches))]
        p = np.rot90(p, rng.integers(4))
        if rng.random() < .5:
            p = p[:, ::-1]
        p = (p - p.mean((0, 1))) / p.std((0, 1)) * std_all + mean_all   # same tone and grain strength
        ys = (gy * STEP + np.arange(PATCH)) % size
        xs = (gx * STEP + np.arange(PATCH)) % size
        acc[np.ix_(ys, xs)] += p * win
        wsum[np.ix_(ys, xs)] += win
field = acc / wsum
print("ink-field.jpg", save_jpg(field, "ink-field.jpg", size, 80))
