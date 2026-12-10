"""Build the design preview from the live index.html, so its markup stays the calendar's own.

  previews/c-gauze.html   off-white gauze ground; yellow cloth for the header flap and the section-header
                          banners; everything black is the flag's screen-print ink, with its slight bleed

Run from the repository root:  python3 previews/build_previews.py
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")
head, rest = src.split("<style>", 1)
_, body = rest.split("</style>", 1)

# The flag's lettering is a heavy condensed grotesque: Oswald is the closest match on Google Fonts.
# Korean (and body text) is NanumSquare, self-hosted from fonts/ in four weights; headings use its ExtraBold.
head = head.replace(
    'family=Noto+Sans+KR:wght@400;500;700;900&display=swap',
    'family=Oswald:wght@600;700&display=swap')

# Print: the ink's edge is slightly rough (displacement) and bleeds into the cloth (two soft halos,
# the outer one a little green-grey like the flag's). No offset shadow.
SVG = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <filter id="rough" x="-3%" y="-3%" width="106%" height="106%">
    <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/>
    <feDisplacementMap in="SourceGraphic" scale="2.2"/>
  </filter>
</svg>
'''

CSS = r'''
@font-face{font-family:"NanumSquare";font-weight:300;font-style:normal;font-display:swap;src:url(../fonts/NanumSquare-300.woff2) format("woff2")}
@font-face{font-family:"NanumSquare";font-weight:400;font-style:normal;font-display:swap;src:url(../fonts/NanumSquare-400.woff2) format("woff2")}
@font-face{font-family:"NanumSquare";font-weight:700;font-style:normal;font-display:swap;src:url(../fonts/NanumSquare-700.woff2) format("woff2")}
@font-face{font-family:"NanumSquare";font-weight:800;font-style:normal;font-display:swap;src:url(../fonts/NanumSquare-800.woff2) format("woff2")}
:root{
  --white:url(../img/white.jpg); --yellow:url(../img/yellow.jpg); --ink:url(../img/ink.jpg);
  --edge:url(../img/edge.webp); --patch:url(../img/patch.png);
  --k:#22211e;          /* ink, sampled from the flag: used where an image can't be */
  --paper:#f1eee6;      /* the gauze's off-white */
  --y:#ebd35f;          /* the flag's yellow */
  --mute:#4d4a42;
  --bleed:drop-shadow(0 0 .6px rgba(28,28,24,.85)) drop-shadow(.5px .7px 1.4px rgba(62,66,42,.38));      /* squares, rules */
  --bleed-type:drop-shadow(0 0 .35px rgba(28,28,24,.8)) drop-shadow(.4px .6px 1.1px rgba(62,66,42,.3)); /* type: keeps counters open */
  --f:"NanumSquare","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;
  --disp:"Oswald","NanumSquare",sans-serif;
  color-scheme:light;
}
*{box-sizing:border-box;border-radius:0}
html{background:var(--paper) var(--white) 0 0/1152px}
body{margin:0;color:var(--k);font:400 17px/1.65 var(--f);word-break:keep-all}
a{color:var(--k);text-decoration-thickness:2px;text-underline-offset:3px}
:focus-visible{outline:3px solid var(--k);outline-offset:2px}
.pad{padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.inner{max-width:62rem;margin:0 auto}

/* printed type: the flag's face, filled with its ink, bleeding a little into the cloth */
.print,h1,h2 .p,.daily .t,.toolbar .brand{font-family:var(--disp);font-weight:800;   /* Oswald's 700, NanumSquare's ExtraBold */
  background:var(--k) var(--ink) 0 0/576px;-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:var(--bleed-type)}
h1 .en,h2 .en{font-family:var(--disp)}
h2{font-family:var(--disp);font-weight:800}
/* printed squares: ink blocks with a rough edge and the same bleed; text knocked out to the cloth */
.ink{position:relative;isolation:isolate;color:var(--paper);background:none;border:0}
.ink::before{content:"";position:absolute;inset:0;z-index:-1;background:var(--k) var(--ink) 0 0/576px;
  filter:url(#rough) var(--bleed)}
.rule{position:relative}
.rule::after{content:"";position:absolute;left:0;right:0;bottom:0;height:3px;background:var(--k) var(--ink) 0 0/576px;filter:url(#rough) var(--bleed)}

/* top bar: white gauze, printed */
.toolbar{position:sticky;top:0;z-index:10;background:var(--paper) var(--white) 0 0/1152px;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));line-height:1.3}
.toolbar::after{content:"";position:absolute;left:0;right:0;bottom:0;height:3px;background:var(--k) var(--ink) 0 0/576px;filter:url(#rough) var(--bleed)}
.toolbar .tb{display:flex;align-items:center;gap:.5rem;max-width:62rem;margin:0 auto;min-height:58px}
.toolbar a{text-decoration:none}
.toolbar .brand{display:flex;align-items:center;gap:.45rem;margin-right:auto;font-size:22px;letter-spacing:.01em;white-space:nowrap}
.toolbar .brand i{display:none}
.toolbar .brand .en{font-size:17px;letter-spacing:.06em}
.toolbar nav{display:flex;align-items:center;gap:.5rem}
.toolbar nav a{display:flex;align-items:center;gap:.4rem;padding:.45rem .8rem;color:var(--k);font-weight:700;font-size:15px;white-space:nowrap}
.toolbar nav a .en{font-weight:400}
.toolbar nav a[aria-current="page"]{position:relative}
.toolbar nav a[aria-current="page"]::after{content:"";position:absolute;left:.8rem;right:.8rem;bottom:.1rem;height:3px;background:var(--k) var(--ink) 0 0/576px;filter:url(#rough) var(--bleed)}
.toolbar nav a.archive{color:var(--paper)}
.toolbar .short{display:none}

/* header flap: yellow cloth, full width, its cut edge hanging over the gauze.
   edge.webp at 2000px wide: solid cloth rows 0-100, the rolled edge 100-180. The edge box shows rows 82-192. */
.hero{position:relative;background:var(--y) var(--yellow) center top/1600px auto;margin-bottom:70px}
.hero::after{content:"";position:absolute;left:0;right:0;top:calc(100% - 28px);height:110px;pointer-events:none;
  background:var(--edge) center bottom/max(2000px,100%) auto no-repeat;
  -webkit-mask-image:linear-gradient(transparent,#000 16px);mask-image:linear-gradient(transparent,#000 16px);
  filter:drop-shadow(0 1px 1.5px rgba(60,56,40,.25))}
.hero .inner{padding-block:2.25rem 2.5rem;position:relative;z-index:1}
.village{display:inline-block;font-size:14px;font-weight:700;letter-spacing:.04em;padding:.3rem .65rem;margin:0}
h1{font-size:clamp(40px,8vw,76px);line-height:1;margin:.8rem 0 .7rem;letter-spacing:.005em;text-transform:uppercase;text-wrap:balance}
h1 .en{display:block;font-size:.5em;margin-top:.35rem;letter-spacing:.02em}
.lead{margin:0;max-width:44rem;font-size:18px}

.wrap{display:grid;gap:3.25rem;padding-block:.5rem 3rem}
section{min-width:0}

/* section headers: a band of the yellow cloth across the section, ending in the same cut edge as the flap.
   edge.webp shown at 1000px wide: solid rows 0-50, the edge 50-90; the edge box shows rows 44-96. */
h2{display:block;font-size:30px;line-height:1.1;margin:0 0 1.9rem;padding:.6rem .9rem .5rem;letter-spacing:.01em;text-transform:uppercase;
  position:relative;isolation:isolate}
h2 .en{font-size:.62em;margin-left:.45em;letter-spacing:.03em}
/* the cloth: its outline is the strip in 061552184 (img/band-*.png): the real left and right ends, and a
   middle stretch that repeats between them, kept off the ends by the padding (content-box). */
h2::before{content:"";position:absolute;inset:0 0 6px;padding:0 32px;z-index:-1;background:var(--y) var(--yellow) var(--yx,0) var(--yy,0)/1000px auto;   /* finer weave at band size */
  -webkit-mask:url(../img/band-l.png) left top/32px 100% no-repeat border-box,url(../img/band-r.png) right top/32px 100% no-repeat border-box,
               url(../img/band-m.png) left top/auto 100% repeat-x content-box;
          mask:url(../img/band-l.png) left top/32px 100% no-repeat border-box,url(../img/band-r.png) right top/32px 100% no-repeat border-box,
               url(../img/band-m.png) left top/auto 100% repeat-x content-box}
/* the rolled edge along the bottom thins out before the ends, so the corners are the cloth's own */
h2::after{content:"";position:absolute;left:26px;right:26px;top:calc(100% - 14px);height:52px;z-index:-1;pointer-events:none;
  background:var(--edge) center bottom/max(1000px,100%) auto no-repeat;
  -webkit-mask:linear-gradient(transparent,#000 8px),linear-gradient(90deg,transparent,#000 36px,#000 calc(100% - 36px),transparent);
  -webkit-mask-composite:source-in;
  mask:linear-gradient(transparent,#000 8px),linear-gradient(90deg,transparent,#000 36px,#000 calc(100% - 36px),transparent);
  mask-composite:intersect;
  filter:drop-shadow(0 1px 1px rgba(60,56,40,.22))}
section:nth-of-type(2) h2{--yx:-500px;--yy:-300px} section:nth-of-type(3) h2{--yx:-900px;--yy:-700px}
section:nth-of-type(4) h2{--yx:-200px;--yy:-1200px} section:nth-of-type(5) h2{--yx:-700px;--yy:-1600px}

.daily{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0}
.daily li{padding:.2rem 1rem .6rem;min-width:0;position:relative}
.daily li+li::before{content:"";position:absolute;left:0;top:.4rem;bottom:.4rem;width:2px;background:var(--k) var(--ink) 0 0/576px;filter:url(#rough) var(--bleed)}
.daily .t{font-size:46px;line-height:1.05;font-variant-numeric:tabular-nums}
.daily .ko{font-weight:700;margin-top:.35rem}
.daily .en{color:var(--mute);font-size:15px;line-height:1.4}

/* the calendar's header band runs full width like the others; its view and language buttons sit under it */
.bar{display:flex;flex-direction:column;align-items:flex-end;gap:0;margin-bottom:1rem}
.bar h2{align-self:stretch;margin:0 0 1.9rem}
.seg{display:inline-flex;gap:4px}
.seg button{font:700 15px var(--f);color:var(--k);background:transparent;border:2px solid var(--k);padding:.38rem .8rem;cursor:pointer}
.seg button:hover{background:rgba(235,211,95,.45)}
.seg button[aria-pressed="true"]{color:var(--paper);border-color:transparent;position:relative;isolation:isolate}
.seg button[aria-pressed="true"]::before{content:"";position:absolute;inset:-2px;z-index:-1;background:var(--k) var(--ink) 0 0/576px;filter:url(#rough) var(--bleed)}
.frame{position:relative;border:2px solid var(--k);background:#fff;box-shadow:0 0 1.5px rgba(28,28,24,.6)}
.frame iframe{display:block;width:100%;border:0}
#cal{height:640px}#map{height:480px}

.actions{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.9rem}
.btn{display:block;text-decoration:none;padding:.95rem 1.05rem}
.btn b{display:block;font-weight:700;font-size:18px}
.btn span{font-size:15px;opacity:.85}
.btn:hover b,.btn:focus-visible b{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px}
.copy{display:flex;gap:6px;margin-top:1.1rem;min-width:0}
.copy input{flex:1;min-width:0;font:14px ui-monospace,monospace;padding:.55rem .6rem;border:2px solid var(--k);background:rgba(255,255,255,.55);color:var(--k)}
.copy button{font:700 15px var(--f);padding:.45rem 1rem;cursor:pointer}
.two{display:grid;grid-template-columns:1fr 1fr;gap:2rem}
.two p{margin:0}
.note{color:var(--mute);font-size:15px;margin:.75rem 0 0}
footer{position:relative}
footer::before{content:"";position:absolute;left:0;right:0;top:0;height:3px;background:var(--k) var(--ink) 0 0/576px;filter:url(#rough) var(--bleed)}
footer .inner{display:flex;flex-wrap:wrap;gap:.5rem 1.5rem;justify-content:space-between;padding-block:1.4rem 2rem;font-size:15px}

@media (max-width:760px){
  .daily{grid-template-columns:1fr 1fr;row-gap:1rem}
  .daily li:nth-child(3)::before{display:none}
  .two{grid-template-columns:1fr}
  #cal{height:560px}#map{height:380px}
  .toolbar .brand{font-size:20px}.toolbar .brand .en{display:none}
  .toolbar nav{gap:.35rem}
  .toolbar nav a[aria-current="page"]::after{left:.55rem;right:.55rem;bottom:-.1rem}
  .toolbar nav a{padding:.3rem .55rem;flex-direction:column;justify-content:center;align-items:flex-start;gap:0;font-size:14px}
  .toolbar nav a .en{font-size:12px;line-height:1.2}
  .toolbar .long{display:none}.toolbar .short{display:inline}
  .hero{margin-bottom:50px}
  .hero::after{height:80px;top:calc(100% - 20px);background-size:1300px auto}
  h2{font-size:26px}
  .daily .t{font-size:40px}
}
'''


def mark(b):
    b = b.replace("<body>\n", "<body>\n" + SVG, 1)
    b = b.replace('<p class="village">', '<p class="village ink">')
    b = b.replace('<a class="btn" ', '<a class="btn ink" ')
    b = b.replace('<button type="button" id="copy">', '<button type="button" id="copy" class="ink">')
    b = b.replace('<a class="archive" ', '<a class="archive ink" ')
    b = b.replace('<h2 id="h-cal" style="margin:0">', '<h2 id="h-cal">')   # its spacing is set in the CSS here
    b = re.sub(r'(<h2 [^>]*>)(.*?)(</h2>)', r'\1<span class="p">\2</span>\3', b)
    b = b.replace('href="./"','href="../"').replace('href="research/"', 'href="../research/"')
    return b


page = head + "<style>" + CSS + "</style>" + mark(body)
(ROOT / "previews" / "c-gauze.html").write_text(page, encoding="utf-8")
print("wrote previews/c-gauze.html")
