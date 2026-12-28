/* Puts the text and pictures of content.txt, the file beside each memorial day's page, into the page.
   Three headings: [한국어], [English], [Photos]. A blank line starts a new paragraph; a line that starts with // is not shown.
   Under [Photos], one picture a line: file name | Korean caption | English caption. The pictures lie beside content.txt. */
(function(){
  function add(parent, tag, text, lang){
    var e = document.createElement(tag);
    if (text) e.textContent = text;
    if (lang) e.lang = lang;
    return parent.appendChild(e);
  }
  function paragraphs(box, text){
    box.textContent = "";
    text.split(/\n\s*\n/).forEach(function(p){ if (p.trim()) add(box, "p", p.trim()); });
  }
  function photo(box, line){
    var part = line.split("|").map(function(s){ return s.trim(); }), src = encodeURIComponent(part[0]);
    var fig = add(box, "figure"), a = add(fig, "a"), img = add(a, "img");
    a.href = src; img.loading = "lazy"; img.alt = part.slice(1, 3).filter(Boolean).join(" "); img.src = src;
    if (!img.alt) return;
    var cap = add(fig, "figcaption");
    if (part[1]) add(cap, "span", part[1], "ko");
    if (part[2]) add(cap, "span", part[2], "en");
  }
  fetch("content.txt").then(function(r){ if (!r.ok) throw new Error("content.txt: " + r.status); return r.text(); }).then(function(all){
    var parts = {}, now = "";
    all.split(/\r?\n/).forEach(function(line){
      var head = line.match(/^\s*\[(.+?)\]\s*$/);
      if (/^\s*\/\//.test(line)) return;
      if (head) now = head[1].toLowerCase(); else parts[now] = (parts[now] || "") + line + "\n";
    });
    paragraphs(document.querySelector(".text[lang=ko]"), parts["한국어"] || "");
    paragraphs(document.querySelector(".text[lang=en]"), parts.english || "");
    var box = document.querySelector(".photos"), lines = (parts.photos || "").split("\n").filter(function(l){ return l.trim(); });
    lines.forEach(function(l){ photo(box, l); });
    box.hidden = !lines.length;
  }).catch(function(e){ console.error(e); });
})();
