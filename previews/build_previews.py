"""Build the design preview from the live index.html, so its markup stays the calendar's own.

  previews/c-gauze.html   off-white gauze ground, dark gray type; yellow cloth for the header flap and a
                          different piece of cloth for each section header; each black square a different
                          printed stroke from the flag. The cut-outs come from img/build_textures.py.

Run from the repository root:  python3 previews/build_previews.py
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")
head, rest = src.split("<style>", 1)
_, body = rest.split("</style>", 1)

# English display type is Oswald, the closest Google Fonts match to the flag's condensed capitals.
# Korean and body text are NanumSquare, self-hosted from fonts/ in four weights (300/400/700/800).
head = head.replace(
    'family=Noto+Sans+KR:wght@400;500;700;900&display=swap',
    'family=Oswald:wght@500;600;700&display=swap')

cuts = json.loads((ROOT / "img" / "cuts.json").read_text())

CSS = r"""
@font-face{font-family:"NanumSquare";font-weight:300;font-style:normal;font-display:swap;src:url(../fonts/NanumSquare-300.woff2) format("woff2")}
@font-face{font-family:"NanumSquare";font-weight:400;font-style:normal;font-display:swap;src:url(../fonts/NanumSquare-400.woff2) format("woff2")}
@font-face{font-family:"NanumSquare";font-weight:700;font-style:normal;font-display:swap;src:url(../fonts/NanumSquare-700.woff2) format("woff2")}
@font-face{font-family:"NanumSquare";font-weight:800;font-style:normal;font-display:swap;src:url(../fonts/NanumSquare-800.woff2) format("woff2")}
:root{
  --gauze:url(../img/gauze.jpg); --yellow:url(../img/yellow.jpg); --edge:url(../img/edge.webp);
  --k:#2f2e2a;          /* text: dark gray */
  --rule:#2c2b28;       /* lines: the ink's black, flat */
  --paper:#f1eee6;      /* the gauze's off-white */
  --y:#ebd35f;          /* the flag's yellow */
  --mute:#4a4740;
  --f:"NanumSquare","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;
  --disp:"Oswald","NanumSquare",sans-serif;
  color-scheme:light;
}
*{box-sizing:border-box;border-radius:0}
html{background:var(--paper) var(--gauze) 0 0/1536px auto}
body{margin:0;color:var(--k);font:400 17px/1.7 var(--f);word-break:keep-all}
b,strong{font-weight:800}
a{color:var(--k);text-decoration-thickness:1.5px;text-underline-offset:3px}
:focus-visible{outline:3px solid var(--rule);outline-offset:2px}
.pad{padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.inner{max-width:62rem;margin:0 auto}
.en{font-family:var(--disp)}
.btn .en,.lead,.two p,.note,.daily .en,footer .en,.copy .en{font-family:var(--f)}

/* black squares: the printed block (img/ink-*.webp), fitted to each box at its own proportions and drawn
   whole, never sliced. Text is knocked out to paper. */
.ink{position:relative;isolation:isolate;color:var(--paper);background:none;border:0}
.ink::before{content:"";position:absolute;inset:0;z-index:-1;background:var(--src) center/100% 100% no-repeat}

/* top bar: white gauze */
.toolbar{position:sticky;top:0;z-index:10;background:var(--paper) var(--gauze) 0 0/1536px auto;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));line-height:1.3;
  border-bottom:2px solid var(--rule)}
.toolbar .tb{display:flex;align-items:center;gap:.5rem;max-width:62rem;margin:0 auto;min-height:60px}
.toolbar a{text-decoration:none}
.toolbar .brand{display:flex;align-items:baseline;gap:.5rem;margin-right:auto;font-size:23px;font-weight:800;white-space:nowrap}
.toolbar .brand i{display:none}
.toolbar .brand .en{font-size:16px;font-weight:600;letter-spacing:.08em}
.toolbar nav{display:flex;align-items:center;gap:.7rem}
.toolbar nav a{display:flex;align-items:baseline;gap:.4rem;padding:.45rem .8rem;color:var(--k);font-size:16px;font-weight:800;white-space:nowrap}
.toolbar nav a .en{font-size:14px;font-weight:500;letter-spacing:.03em}
.toolbar nav a[aria-current="page"]{box-shadow:inset 0 -2px 0 var(--rule)}
.toolbar nav a.archive{color:var(--paper)}
.toolbar .short{display:none}

/* header flap: yellow cloth, full width, its cut edge hanging over the gauze */
.hero{position:relative;background:var(--y) var(--yellow) center/max(1186px,100%) auto;margin-bottom:84px}
.hero::after{content:"";position:absolute;left:0;right:0;top:calc(100% - 28px);height:110px;pointer-events:none;
  background:var(--edge) center bottom/max(2000px,100%) auto no-repeat;
  -webkit-mask-image:linear-gradient(transparent,#000 16px);mask-image:linear-gradient(transparent,#000 16px);
  filter:drop-shadow(0 1px 1.5px rgba(60,56,40,.25))}
.hero .inner{padding-block:3.25rem 3.5rem;position:relative;z-index:1}
.village{display:inline-block;font-size:14px;font-weight:700;letter-spacing:.02em;padding:.35rem .8rem;margin:0 0 .4rem}
.village .en,.village{font-family:var(--f)}
h1{font-size:clamp(40px,7.4vw,70px);font-weight:800;line-height:1.2;margin:1.6rem 0 1.5rem;letter-spacing:.01em;text-wrap:balance}
h1 .en{display:block;font-size:.46em;font-weight:600;line-height:1.15;margin-top:.75rem;letter-spacing:.06em;text-transform:uppercase}
.lead{margin:0;max-width:42rem;font-size:18px;font-weight:700;line-height:1.85}
.lead+.lead,.lead br+span{margin-top:.5rem}

.wrap{display:grid;gap:3.75rem;padding-block:.5rem 3rem}
section{min-width:0}

/* section headers: the strip of yellow cloth (img/banner-N.webp), fitted to each header with its own
   bottom edge and drawn whole. */
h2{display:block;font-size:29px;font-weight:800;line-height:1.25;margin:0 0 1.6rem;padding:.8rem 1.5rem .75rem;
  letter-spacing:.01em;position:relative;isolation:isolate}
h2 .en{font-size:.6em;font-weight:600;margin-left:.6em;letter-spacing:.06em;text-transform:uppercase}
h2::before{content:"";position:absolute;inset:0;z-index:-1;background:var(--src) center/100% 100% no-repeat}
%BANNERS%

.daily{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0}
.daily li{padding:.2rem 1.1rem .6rem;min-width:0;position:relative}
.daily li+li{border-left:1.5px solid var(--rule)}
.daily .t{font:600 44px/1.05 var(--disp);font-variant-numeric:tabular-nums;letter-spacing:.01em}
.daily .ko{margin-top:.5rem;font-weight:800}
.daily .en{color:var(--mute);font-size:15px;font-weight:700;line-height:1.45}

/* the calendar's header band runs full width like the others; its view and language buttons sit under it */
.bar{display:flex;flex-direction:column;align-items:flex-end;gap:0;margin-bottom:1rem}
.bar h2{align-self:stretch}
.seg{display:inline-flex;gap:8px}
.seg button{font:800 15px var(--f);color:var(--k);background:transparent;border:1.5px solid var(--rule);padding:.38rem .85rem;cursor:pointer}
.seg button:hover{background:rgba(235,211,95,.45)}
.seg button[aria-pressed="true"]{color:var(--paper);border-color:transparent;position:relative;isolation:isolate}
.seg button[aria-pressed="true"]::before{content:"";position:absolute;inset:0;z-index:-1;background:var(--src) center/100% 100% no-repeat}
.frame{position:relative;border:2px solid var(--rule);background:#fff}
.frame iframe{display:block;width:100%;border:0}
#cal{height:640px}#map{height:480px}

.actions{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:1.1rem}
.btn{display:block;text-decoration:none;padding:1.05rem 1.2rem}
.btn b{display:block;font-size:18px;font-weight:800}
.btn span{font-size:15px;font-weight:700;opacity:.9}
.btn:hover b,.btn:focus-visible b{text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:4px}
.copy{display:flex;gap:10px;margin-top:1.3rem;min-width:0}
.copy input{flex:1;min-width:0;font:14px ui-monospace,monospace;padding:.55rem .6rem;border:1.5px solid var(--rule);background:rgba(255,255,255,.55);color:var(--k)}
.copy button{font:800 15px var(--f);padding:.45rem 1.1rem;cursor:pointer}
.two{display:grid;grid-template-columns:1fr 1fr;gap:2.25rem}
.two p{margin:0;line-height:1.8;font-weight:700}
.note{color:var(--mute);font-size:15px;font-weight:700;margin:.85rem 0 0}
footer{border-top:2px solid var(--rule)}
footer .inner{display:flex;flex-wrap:wrap;gap:.5rem 1.5rem;justify-content:space-between;padding-block:1.4rem 2rem;font-size:15px;font-weight:700}

@media (max-width:760px){
  .daily{grid-template-columns:1fr 1fr;row-gap:1.2rem}
  .daily li:nth-child(3){border-left:0}
  .two{grid-template-columns:1fr}
  #cal{height:560px}#map{height:380px}
  .toolbar .brand{font-size:21px}.toolbar .brand .en{display:none}
  .toolbar nav{gap:.45rem}
  .toolbar nav a{padding:.3rem .6rem;flex-direction:column;justify-content:center;align-items:flex-start;gap:0;font-size:14px}
  .toolbar nav a .en{font-size:12px;line-height:1.2}
  .toolbar .long{display:none}.toolbar .short{display:inline}
  .hero{margin-bottom:60px}
  .hero .inner{padding-block:2.5rem 3rem}
  .hero::after{height:80px;top:calc(100% - 20px);background-size:1300px auto}
  h1{margin:1.3rem 0 1.2rem}
  h2{font-size:25px;padding:.75rem 1.1rem .65rem}
  .daily .t{font-size:38px}
}
"""

banner_css = [f"section:nth-of-type({n}) h2{{--src:url(../img/banner-{n}.webp)}}" for n in cuts["banners"]]
banner_css.append("@media (max-width:760px){" + "".join(
    f"section:nth-of-type({n}) h2{{--src:url(../img/banner-{n}-narrow.webp)}}" for n in cuts["banners"]) + "}")
CSS = CSS.replace("%BANNERS%", "\n".join(banner_css))
INK_SEL = {"village": ".village", "archive": ".toolbar a.archive", "btn-1": "#sub-google", "btn-2": "#sub-webcal",
           "btn-3": ".actions .btn:nth-child(3)", "copy": "#copy", "v-agenda": "#v-agenda", "v-week": "#v-week",
           "v-month": "#v-month", "l-ko": "#l-ko", "l-en": "#l-en", "archive-narrow": "@media (max-width:760px){.toolbar a.archive"}
CSS += "".join(f"{INK_SEL[k]}{{--src:url(../img/ink-{k}.webp)}}" + ("}" if k == "archive-narrow" else "") + "\n" for k in cuts["ink"])


def mark_live(b):
    b = b.replace('<p class="village">', '<p class="village ink">')
    b = b.replace('<a class="btn" ', '<a class="btn ink" ')
    b = b.replace('<button type="button" id="copy">', '<button type="button" id="copy" class="ink">')
    b = b.replace('<a class="archive" ', '<a class="archive ink" ')
    b = b.replace('<h2 id="h-cal" style="margin:0">', '<h2 id="h-cal">')
    return b


def mark(b):
    b = b.replace('<p class="village">', '<p class="village ink">')
    b = b.replace('<a class="btn" ', '<a class="btn ink" ')
    b = b.replace('<button type="button" id="copy">', '<button type="button" id="copy" class="ink">')
    b = b.replace('<a class="archive" ', '<a class="archive ink" ')
    b = b.replace('<h2 id="h-cal" style="margin:0">', '<h2 id="h-cal">')   # its spacing is set in the CSS here
    b = b.replace('href="./"','href="../"').replace('href="research/"', 'href="../research/"')
    return b


page = head + "<style>" + CSS + "</style>" + mark(body)
(ROOT / "previews" / "c-gauze.html").write_text(page, encoding="utf-8")
print("wrote previews/c-gauze.html")

# --publish: the same page as the live index.html (asset paths from the root). Running this again on the
# published index.html gives the same result: the marking above only matches the original markup.
import sys
if "--publish" in sys.argv:
    live = head + "<style>" + CSS.replace("../img/", "img/").replace("../fonts/", "fonts/") + "</style>" + mark_live(body)
    (ROOT / "index.html").write_text(live, encoding="utf-8")
    print("wrote index.html")
