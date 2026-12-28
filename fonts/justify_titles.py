"""Justify the Korean and English titles of the calendar, daily event, memorial day and Gureombi pages: every line of a title block runs to the same width.

Each line is an element with class "ln" and one of ko / en / sub (Korean, main English, section English). This script measures the
line's outlines in that font and writes three numbers into its style attribute, so that the ink itself, not the
glyph boxes, starts and ends flush with the block:
  --z  font size, as a fraction of the block's width
  --t2 letter-spacing, em
  --x  left margin, em (takes out the first glyph's side bearing)
data-cap="0.3" limits --z for short words; the rest of the width is then made up with letter-spacing.
data-w="700" sets a Korean line in the lighter bold, where a syllable's strokes run together at 800 (할).

Run it again after changing the words of any title:  pip install fonttools brotli && python3 fonts/justify_titles.py
"""
import html, pathlib, re
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = {k: TTFont(ROOT / f) for k, f in {
    "ko": "fonts/KordansunSquare-800.woff2", "ko700": "fonts/KordansunSquare-700.woff2", "en": "fonts/HersheySans-800.woff2",
    "sub": "fonts/HersheySans-600.woff2"}.items()}
#        fallback order (Hershey Sans has the space), uppercase, letter-spacing, word-spacing: as in the page's CSS
STYLE = {"ko": (("en", "ko"), False, .035, 0), "ko700": (("en", "ko700"), False, .035, 0), "en": (("en",), True, .02, -.1), "sub": (("sub",), True, .02, -.1)}


def measure(text, kind):
    order, upper, track, word = STYLE[kind]
    pen, lo, hi = 0, None, None
    for ch in text.upper() if upper else text:
        font = next(FONTS[k] for k in order if ord(ch) in FONTS[k].getBestCmap())
        em, name = font["head"].unitsPerEm, font.getBestCmap()[ord(ch)]
        glyph = font["glyf"][name]
        if glyph.numberOfContours:
            lo = pen + glyph.xMin / em if lo is None else min(lo, pen + glyph.xMin / em)
            hi = pen + glyph.xMax / em if hi is None else max(hi, pen + glyph.xMax / em)
        pen += font["hmtx"][name][0] / em + track + (word if ch == " " else 0)
    return lo, hi - lo, track


def line(m):
    tag, kind, attrs, text = m["tag"], m["kind"], m["attrs"], html.unescape(m["text"])
    attrs = re.sub(r'\s*style="[^"]*"', "", attrs)
    lo, ink, track = measure(text, "ko700" if 'data-w="700"' in attrs else kind)
    size = 1 / ink
    cap = re.search(r'data-cap="([\d.]+)"', attrs)
    if cap and size > float(cap[1]):
        size = float(cap[1])
        track += (1 / size - ink) / (len(text) - 1)
    return f'<{tag} class="ln {kind}"{attrs} style="--z:{size:.6f};--t2:{track:.4f}em;--x:{-lo:.4f}em">{m["text"]}</{tag}>'


for page in (ROOT / "index.html", ROOT / "gureombi/index.html", *sorted(ROOT.glob("daily/*/index.html")), *sorted(ROOT.glob("memorial/*/index.html"))):
    src = page.read_text(encoding="utf-8")
    out, n = re.subn(r'<(?P<tag>\w+) class="ln (?P<kind>ko|en|sub)"(?P<attrs>[^>]*)>(?P<text>[^<]+)</(?P=tag)>', line, src)
    page.write_text(out, encoding="utf-8")
    print(page.relative_to(ROOT), n, "lines justified")
