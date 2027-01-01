"""Rebuild both timeline pages, research/timeline/ and research/jeju-timeline/.

Edit the timeline.md in either folder, then run:  python research/timeline/build.py
Two lines per event, English then Korean:
- **date.** Text. *Source:* source; source <url>.
  - **날짜.** 본문.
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

PAGES = [
    ("timeline", "강정 연표", "Gangjeong Timeline",
     "강정 마을과 제주 해군기지 연표 / A timeline of Gangjeong village and the Jeju naval base, with sources."),
    ("jeju-timeline", "제주 연표", "Jeju Timeline",
     "제주 4·3을 비롯한 제주 현대사 연표 / A timeline of modern Jeju history, including Jeju 4·3, with sources."),
    ("43-timeline", "4·3 연표", "Jeju 4·3 Timeline",
     "두 차례의 정부 진상조사보고서에 바탕한 제주 4·3 연표 / A timeline of Jeju 4·3 drawn from the two official investigation reports, with sources."),
]

def both(tag, en, ko):
    return f'<{tag} lang="ko">{ko}</{tag}><{tag} lang="en">{en}</{tag}>'

def parse(path):
    years, refs, in_refs = [], [], False
    lines = iter(enumerate(path.read_text(encoding="utf-8").splitlines(), 1))
    for n, line in lines:
        if line.startswith("## "):
            in_refs = line[3:].strip() == "References"
            if not in_refs:
                years.append((line[3:].strip(), []))
        elif line.startswith("- ") and in_refs:
            refs.append(f"<li>{inline(line[2:])}</li>")
        elif line.startswith("- "):
            en = re.fullmatch(r"- \*\*(.+?)\.?\*\* (.+) \*Source:\* (.+?)\.?", line)
            ko = re.fullmatch(r"  - \*\*(.+?)\.?\*\* (.+)", next(lines, (0, ""))[1])
            if not en or not ko:
                raise SystemExit(f"{path} line {n}: event or its Korean line is not in the expected form")
            date, text, src = en.groups()
            if src == "No source found":
                cites = '<p class="src none">' + both("span", src, "출처를 찾지 못함") + "</p>"
            else:
                cites = '<p class="src">' + "; ".join(source(p) for p in src.split("; ")) + "</p>"
            years[-1][1].append(
                f'<li><div class="date">{both("span", html.escape(date), html.escape(ko[1]))}</div>'
                f'<div>{both("p", inline(text), inline(ko[2]))}{cites}</div></li>')
    return years, refs

template = (here / "template.html").read_text(encoding="utf-8")
for folder, title_ko, title_en, description in PAGES:
    out = here.parent / folder
    years, refs = parse(out / "timeline.md")
    values = {
        "{{TITLE_KO}}": title_ko, "{{TITLE_EN}}": title_en, "{{DESCRIPTION}}": description,
        "{{PAGES}}": "\n".join(
            f'<a href="../{f}/"{" aria-current=page" if f == folder else ""} data-ko="{ko}" data-en="{en}">{ko}</a>'
            for f, ko, en, _ in PAGES),
        "{{EVENTS}}": "\n".join(f'<section id="y{y}">\n<h2>{y}</h2>\n<ol>\n' + "\n".join(ev) + "\n</ol>\n</section>" for y, ev in years),
        "{{YEARS}}": "\n".join(f'<a href="#y{y}">{y}</a>' for y, _ in years),
        "{{REFS}}": "\n".join(refs),
    }
    page = template
    for key, val in values.items():
        page = page.replace(key, val)
    (out / "index.html").write_text(page, encoding="utf-8")
    print(folder, sum(len(ev) for _, ev in years), "events in", len(years), "years")
