"""Build the two design previews from the live index.html, so their markup stays the calendar's own.

  previews/a-one-cloth.html     the page is one piece of yellow cloth, printed in ink; frays out at the bottom
  previews/b-strips-on-ink.html the page is printed ink; each section is a separate strip of frayed cloth

Run from the repository root:  python3 previews/build_previews.py
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")
head, rest = src.split("<style>", 1)
_, body = rest.split("</style>", 1)

# Rough print edges: displace the edges of ink blocks a few pixels, like screen-print ink on cloth.
SVG = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <filter id="rough" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency=".35" numOctaves="3" seed="4"/>
    <feDisplacementMap in="SourceGraphic" scale="3.5"/>
  </filter>
</svg>
'''

COMMON = r'''
:root{
  --cloth:url(../img/cloth.jpg); --ink:url(../img/ink.jpg); --inkf:url(../img/ink-field.jpg); --fray:url(../img/fray.webp);
  --k:#1f1e1b;          /* ink, sampled from the banner photo: used where an image can't be */
  --y:#ebd35f;          /* cloth yellow, sampled from the banner photo */
  --mute:#3f3923;
  --f:"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;
  color-scheme:light;
}
*{box-sizing:border-box;border-radius:0}
body{margin:0;color:var(--k);font:400 17px/1.65 var(--f);word-break:keep-all}
a{color:var(--k);text-decoration-thickness:2px;text-underline-offset:3px}
:focus-visible{outline:3px solid var(--k);outline-offset:2px;box-shadow:0 0 0 6px var(--y)}
.pad{padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.inner{max-width:62rem;margin:0 auto}

/* printed ink: text filled with the photographed ink, multiplied into the cloth so the weave shows through */
.print,h1,h2,.daily .t{background:var(--k) var(--inkf) 0 0/576px;-webkit-background-clip:text;background-clip:text;color:transparent;mix-blend-mode:multiply}
/* ink blocks: the ink photo behind, with rough edges */
.inkblock{position:relative;isolation:isolate;color:var(--y)}
.inkblock::before{content:"";position:absolute;inset:0;z-index:-1;background:var(--k) var(--inkf) 0 0/576px;filter:url(#rough)}

/* toolbar: a printed ink band */
.toolbar{position:sticky;top:0;z-index:10;background:var(--k) var(--inkf) 0 0/576px;color:var(--y);
  font-family:var(--f);line-height:1.3;box-shadow:0 2px 0 rgba(0,0,0,.25);
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.toolbar .tb{display:flex;align-items:stretch;max-width:62rem;margin:0 auto;min-height:52px}
.toolbar a{text-decoration:none}
.toolbar .brand{display:flex;align-items:center;gap:.5rem;margin-right:auto;padding-right:1rem;color:var(--y);font-weight:900;font-size:17px;white-space:nowrap}
.toolbar .brand i{display:block;width:16px;height:16px;background:var(--cloth) center/400px;flex:none}
.toolbar .en{font-weight:400;opacity:.75}
.toolbar .brand .en{font-weight:500;font-size:14px;letter-spacing:.08em}
.toolbar nav{display:flex;align-items:stretch}
.toolbar nav a{display:flex;align-items:center;gap:.4rem;padding:0 1rem;color:var(--y);font-weight:700;font-size:15px;white-space:nowrap}
.toolbar nav a[aria-current="page"]{box-shadow:inset 0 -4px 0 var(--y)}
.toolbar nav a.archive{background:var(--cloth) center/800px;color:var(--k)}
.toolbar nav a.archive .en{opacity:.8}
.toolbar nav a:hover{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px}
.toolbar :focus-visible{outline:3px solid var(--y);outline-offset:-3px;box-shadow:none}
.toolbar .short{display:none}

.village{display:inline-block;font-size:14px;font-weight:700;letter-spacing:.04em;padding:.25rem .6rem;margin:0}
h1{font-size:clamp(34px,7vw,64px);line-height:1.05;margin:.9rem 0 .8rem;font-weight:900;letter-spacing:-.01em;text-wrap:balance}
h1 .en{display:block;font-size:.46em;font-weight:700;margin-top:.4rem;letter-spacing:0}
.lead{margin:0;max-width:44rem;font-size:18px}
h2{font-size:26px;font-weight:900;margin:0 0 1rem;line-height:1.25;padding-bottom:.55rem;position:relative}
h2::after{content:"";position:absolute;left:0;right:0;bottom:0;height:5px;background:var(--k) var(--ink) center/cover;filter:url(#rough)}
h2 .en{font-weight:500;font-size:.72em;margin-left:.4em}
section{min-width:0}

.daily{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.6rem}
.daily li{padding:1rem 1rem 1.1rem;min-width:0}
.daily .t{font-size:34px;font-weight:900;line-height:1.05;font-variant-numeric:tabular-nums;background:none;color:var(--y);mix-blend-mode:normal}
.daily .ko{font-weight:700;margin-top:.5rem}
.daily .en{font-size:15px;line-height:1.4;opacity:.8}

.bar{display:flex;flex-wrap:wrap;gap:.75rem;align-items:flex-end;justify-content:space-between;margin-bottom:1rem;padding-bottom:.55rem;position:relative}
.bar::after{content:"";position:absolute;left:0;right:0;bottom:0;height:5px;background:var(--k) var(--ink) center/cover;filter:url(#rough)}
.bar h2{padding:0}.bar h2::after{display:none}
.seg{display:inline-flex;border:2px solid var(--k)}
.seg button{font:700 15px var(--f);background:transparent;color:var(--k);border:0;padding:.4rem .8rem;cursor:pointer}
.seg button+button{border-left:2px solid var(--k)}
.seg button:hover{background:rgba(255,255,255,.35)}
.seg button[aria-pressed="true"]{background:var(--k) var(--inkf) 0 0/576px;color:var(--y)}
.frame{position:relative;border:3px solid var(--k);background:#fff;box-shadow:5px 5px 0 rgba(31,30,27,.35)}
.frame iframe{display:block;width:100%;border:0}
#cal{height:640px}#map{height:480px}

.actions{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.9rem}
.btn{display:block;text-decoration:none;padding:.9rem 1rem;transition:transform .08s}
.btn:hover{transform:translate(0,-2px)}
.btn b{display:block;font-weight:900;color:var(--y)}
.btn span{font-size:15px;color:var(--y);opacity:.85}
.copy{display:flex;margin-top:1.25rem;min-width:0;border:2px solid var(--k)}
.copy input{flex:1;min-width:0;font:14px ui-monospace,monospace;padding:.55rem .6rem;border:0;background:rgba(255,255,255,.7);color:var(--k)}
.copy button{font:700 15px var(--f);border:0;background:var(--k) var(--inkf) 0 0/576px;color:var(--y);padding:.45rem 1rem;cursor:pointer}
.two{display:grid;grid-template-columns:1fr 1fr;gap:2rem}
.two p{margin:0}
.note{color:var(--mute);font-size:15px;margin:.75rem 0 0}
footer .inner{display:flex;flex-wrap:wrap;gap:.5rem 1.5rem;justify-content:space-between;padding-block:1.5rem 2rem;font-size:15px;color:var(--y)}
footer a{color:var(--y)}

@media (max-width:760px){
  .daily{grid-template-columns:1fr 1fr}
  .two{grid-template-columns:1fr}
  #cal{height:560px}#map{height:380px}
  .toolbar .brand .en{display:none}
  .toolbar nav a{padding:0 .75rem;flex-direction:column;justify-content:center;align-items:flex-start;gap:0;font-size:14px}
  .toolbar nav a .en{font-size:12px;line-height:1.2}
  .toolbar .long{display:none}.toolbar .short{display:inline}
}
@media (prefers-reduced-motion:reduce){.btn{transition:none}}
'''

A = r'''
/* A: one cloth. The cloth stays put behind the page (a fixed layer, which also works on iPhones). */
body::before{content:"";position:fixed;inset:0;z-index:-1;background:var(--cloth) center top/1600px auto var(--y)}
.hero .inner{padding-block:2.5rem 1.5rem}
.wrap{display:grid;gap:3rem;padding-block:1.5rem 2rem}
/* the cloth ends: its frayed edge over the printed-ink footer.
   fray.webp at 1600px wide: solid cloth in rows 0-100, threads in 100-225. The edge box shows rows 54-234,
   so 46px of solid cloth (faded in over the page's cloth) and then the fringe, hanging into the footer. */
footer{position:relative;background:var(--k) var(--inkf) 0 0/576px;margin-top:80px}
footer::before{content:"";position:absolute;left:0;right:0;top:-80px;height:180px;pointer-events:none;
  background:var(--fray) center 100%/max(1600px,100%) auto no-repeat;
  -webkit-mask-image:linear-gradient(transparent,#000 40px);mask-image:linear-gradient(transparent,#000 40px)}
footer .inner{padding-top:7rem}
@media (max-width:760px){ footer::before{height:124px;top:-56px;background-size:1100px auto} footer .inner{padding-top:5rem} }
'''

B = r'''
/* B: strips on ink. The ground is the printed black; each section is its own strip of cloth,
   cut straight at the sides and top, frayed at the bottom. */
html{background:var(--k) var(--inkf) 0 0/576px}
.toolbar{box-shadow:0 1px 0 rgba(235,211,95,.25)}
.strip{position:relative;background:var(--cloth) var(--ox,0) var(--oy,0)/1600px auto var(--y);
  filter:drop-shadow(0 10px 14px rgba(0,0,0,.55));margin:0 0 150px}
/* frayed bottom edge, hanging ~100px below the strip (see A for the fray.webp geometry); tops are cut straight */
.strip::after{content:"";position:absolute;left:0;right:0;height:180px;pointer-events:none;
  background:var(--fray) center 100%/max(1600px,100%) auto no-repeat;   /* never repeats: no seam */
  -webkit-mask-image:linear-gradient(transparent,#000 40px);mask-image:linear-gradient(transparent,#000 40px)}
.strip::after{top:calc(100% - 80px)}
.strip > *{position:relative;z-index:1}
.hero .inner{padding-block:2.5rem 2.75rem}
.wrap{display:block;padding-block:0 1rem}
.wrap .strip{padding:1.75rem 1.5rem 2.25rem}
.wrap .strip:nth-child(2){--ox:-430px;--oy:-300px}
.wrap .strip:nth-child(3){--ox:-820px;--oy:-640px}
.wrap .strip:nth-child(4){--ox:-210px;--oy:-900px}
.wrap .strip:nth-child(5){--ox:-1100px;--oy:-120px}
footer .inner{padding-top:.5rem}
@media (max-width:760px){
  .strip{margin-bottom:110px}
  .strip::after{height:124px;background-size:1100px auto;top:calc(100% - 56px)}
  .wrap .strip{padding:1.5rem 1rem 2rem;margin-inline:-6px}
}
'''


def build(name, css, transform):
    b = transform(body)
    page = head + "<style>" + COMMON + css + "</style>" + b.replace("<body>\n", "<body>\n" + SVG, 1)
    page = page.replace('href="./"', 'href="../"').replace('href="research/"', 'href="../research/"')
    (ROOT / "previews" / name).write_text(page, encoding="utf-8")
    print("wrote previews/" + name)


def mark_ink(b):
    b = b.replace('<p class="village">', '<p class="village inkblock">')
    b = b.replace('<p class="lead">', '<p class="lead print">')
    b = b.replace('<li><div class="t">', '<li class="inkblock"><div class="t">')
    b = b.replace('<a class="btn" ', '<a class="btn inkblock" ')
    return b


def to_strips(b):
    b = mark_ink(b)
    b = b.replace('<div class="hero pad">', '<div class="hero strip pad">')
    b = b.replace('<section aria-labelledby=', '<section class="strip" aria-labelledby=')
    return b


build("a-one-cloth.html", A, mark_ink)
build("b-strips-on-ink.html", B, to_strips)
