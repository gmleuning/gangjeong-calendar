"""Rebuild the timeline page, research/timeline/index.html.

Edit timeline.md, then run:  python research/timeline/build.py
One event per line:  - **date.** Text. *Source:* source; source <url>.
Years are "## 2007" headings. The list after "## References" is printed at the end.
"""
import html, pathlib, re
from urllib.parse import urlsplit

here = pathlib.Path(__file__).resolve().parent
URL = re.compile(r"<(https?://[^>]+)>")

def link(url, label):
    return f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{label}</a>'

def inline(t):
    """Escape text; *italics*, **bold**, <url> and [label](url) become HTML."""
    out, pos = [], 0
    for m in re.finditer(r"<(https?://[^>]+)>|\[([^\]]+)\]\((https?://[^)]+)\)", t):
        out.append(html.escape(t[pos:m.start()], quote=False))
        url = m[1] or m[3]
        out.append(link(url, html.escape(m[2] or urlsplit(url).netloc.removeprefix("www."))))
        pos = m.end()
    out.append(html.escape(t[pos:], quote=False))
    s = "".join(out)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"(?<!\\)\*(.+?)(?<!\\)\*", r"<em>\1</em>", s).replace("\\*", "*")

def source(t):
    """A source that ends in a URL becomes a link on its own name."""
    m = URL.search(t)
    if m and t[:m.start()].strip(" ,"):
        return link(m[1], html.escape(t[:m.start()].strip(" ,"), quote=False))
    return inline(t)

years, refs, count, in_refs = [], [], 0, False
for n, line in enumerate((here / "timeline.md").read_text(encoding="utf-8").splitlines(), 1):
    if line.startswith("## "):
        in_refs = line[3:].strip() == "References"
        if not in_refs:
            years.append((line[3:].strip(), []))
    elif line.startswith("- ") and in_refs:
        refs.append(f"<li>{inline(line[2:])}</li>")
    elif line.startswith("- "):
        m = re.fullmatch(r"- \*\*(.+?)\.?\*\* (.+) \*Source:\* (.+?)\.?", line)
        if not m:
            raise SystemExit(f"timeline.md line {n} is not in the expected form")
        date, text, src = m.groups()
        cites = "; ".join(source(p) for p in src.split("; "))
        cls = "src none" if src == "No source found" else "src"
        years[-1][1].append(f'<li><div class="date">{html.escape(date)}</div><div><p>{inline(text)}</p><p class="{cls}">{cites}</p></div></li>')
        count += 1

body = "\n".join(f'<section id="y{y}">\n<h2>{y}</h2>\n<ol>\n' + "\n".join(ev) + "\n</ol>\n</section>" for y, ev in years)
jump = "\n".join(f'<a href="#y{y}">{y}</a>' for y, _ in years)
page = (here / "template.html").read_text(encoding="utf-8")
for key, val in {"{{EVENTS}}": body, "{{YEARS}}": jump, "{{REFS}}": "\n".join(refs)}.items():
    page = page.replace(key, val)
(here / "index.html").write_text(page, encoding="utf-8")
print(count, "events in", len(years), "years")
