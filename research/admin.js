/* Admin mode for the research archive (loaded only when "Admin" is clicked).
   #/admin              every item in the master catalogue, with search and filters,
                        plus Export (spreadsheet of the whole catalogue) and Import
   #/admin/A0001        edit one item
   #/admin/new          add an article: pick its file, fill in the fields; the worker gives it the next A-number
   Saving goes through BACKEND (see the bottom of this file): the cloud master behind the worker. */
(function () {
  "use strict";
  const SEP = " | ";
  const FIELDS = [
    ["authors", "Authors (one per line, Surname, Given)", "lines"],
    ["year", "Year (original publication)", "year"],
    ["title_original", "Title (as published)", "text"],
    ["title_en", "Title, English", "text"],
    ["title_ko", "Title, Korean", "text"],
    ["type", "Type (article, book, chapter, thesis, report, magazine, data, other)", "text"],
    ["published_in", "Published in (journal / book / publisher)", "text"],
    ["volume", "Volume", "text"],
    ["issue", "Issue", "text"],
    ["pages", "Pages", "text"],
    ["publisher", "Publisher", "text"],
    ["doi", "DOI (full https://doi.org/... link)", "text"],
    ["publisher_url", "Web link (publisher, Google Books, etc.)", "text"],
    ["open_access_url", "Open-access copy link", "text"],
    ["korean_db_url", "Korean database link (KCI / RISS / DBpia)", "text"],
    ["language", "Language (en, ko, ko-en)", "text"],
    ["translation_status", "Translation status (machine-unreviewed, machine-reviewed, published)", "text"],
    ["collections", "Collections", "collections"],
    ["citation", "Citation", "area"],
    ["abstract_original", "Abstract (original)", "area"],
    ["abstract_en", "Abstract, English", "area"],
    ["abstract_ko", "Abstract, Korean", "area"],
    ["description_en", "Description, English", "area"],
    ["description_ko", "Description, Korean", "area"],
    ["private_note", "Private note (never public)", "area"],
    ["needs_check", "Needs check (one per line; delete a line when fixed)", "lines"],
    ["flags", "Flags (one per line, e.g. unOCR)", "lines"]
  ];
  // Columns the import never changes: identity, file location and de-accession are handled elsewhere.
  const READ_ONLY = new Set(["id", "added", "edited", "file", "original_filename", "old_prefix", "original_folders",
    "status", "deaccessioned_date", "deaccessioned_reason", "deaccessioned_note", "deaccessioned_from", "deaccession_history"]);
  const ARRAYS = new Set(["authors", "collections", "needs_check", "flags", "original_folders"]);

  const $ = s => document.querySelector(s);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]));
  let MASTER = null;                 // the full catalogue, private fields included
  let PENDING = null;                // an import waiting for "Apply"

  const css = document.createElement("style");
  css.textContent = `
    .adm h1 { font-size:16px; margin:0 0 8px; }
    .adm .bar { display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin:8px 0 12px; }
    .adm button, .adm .btn { background:#000; color:#fff; border:0; padding:3px 9px; font-size:12px; cursor:pointer; text-decoration:none;
      white-space:nowrap; flex:none; width:auto; height:auto; overflow:visible; }
    .adm button.sec { background:#ddd; color:#111; }
    .adm button:disabled { opacity:.5; cursor:default; }
    .adm input[type=search], .adm select { font-size:12px; height:24px; }
    .adm .msg { font-size:12px; color:#333; }
    .adm .msg.err { color:#b00; }
    .adm table { border-collapse:collapse; width:100%; font-size:12px; }
    .adm td, .adm th { border-bottom:1px solid #ddd; padding:3px 5px; text-align:left; vertical-align:top; }
    .adm th { background:#f3f3f3; }
    .adm .deac { color:#999; text-decoration:line-through; }
    .adm .chk { color:#b60; }
    .adm .old { color:#a00; } .adm .new { color:#070; }
    .adm label { display:block; color:#777; font-size:11px; margin:8px 0 2px; }
    .adm input[type=text], .adm textarea { width:100%; font:12px Arial, "Malgun Gothic", sans-serif; padding:3px 5px; border:1px solid #aaa; box-sizing:border-box; }
    .adm textarea { min-height:44px; }
    .adm .cols label { display:inline-block; color:#111; margin:2px 10px 2px 0; font-size:12px; }
    .adm .ro { font-size:11px; color:#555; word-break:break-all; }
    .adminlink { margin:10px 0; font-size:12px; }
    .adminlink a { color:#777; }
  `;
  document.head.appendChild(css);

  /* ---------- spreadsheet <-> entries ---------- */
  function columnsOf(list) {
    const cols = [];
    for (const e of list) for (const k of Object.keys(e)) if (k !== "deaccessioned" && k !== "deaccession_history" && !cols.includes(k)) cols.push(k);
    return cols.concat(["deaccessioned_date", "deaccessioned_reason", "deaccessioned_note", "deaccessioned_from"]);
  }
  function toRow(e, cols) {
    const d = e.deaccessioned || {};
    return cols.map(k => {
      let v = k.startsWith("deaccessioned_") ? d[k.slice(14)] : e[k];
      if (Array.isArray(v)) v = v.join(SEP);
      return v == null ? "" : v;
    });
  }
  function cellValue(k, raw) {
    const s = raw == null ? "" : String(raw).trim();
    if (ARRAYS.has(k)) return s ? s.split(/\s*\|\s*/).map(x => x.trim()).filter(Boolean) : [];
    if (k === "year") return s === "" ? null : (/^\d{3,4}$/.test(s) ? parseInt(s, 10) : s);
    return s;
  }
  const same = (a, b) => JSON.stringify(a ?? "") === JSON.stringify(b ?? "");
  function empty(k) { return ARRAYS.has(k) ? [] : (k === "year" ? null : ""); }

  async function sheetLib() {
    if (window.XLSX) return window.XLSX;
    await new Promise((ok, bad) => {
      const s = document.createElement("script");
      s.src = "https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js";
      s.onload = ok; s.onerror = () => bad(new Error("Couldn't load the spreadsheet library."));
      document.head.appendChild(s);
    });
    return window.XLSX;
  }
  async function exportSheet() {
    const XLSX = await sheetLib();
    const cols = columnsOf(MASTER);
    const ws = XLSX.utils.aoa_to_sheet([cols].concat(MASTER.map(e => toRow(e, cols))));
    ws["!cols"] = cols.map(k => ({ wch: k === "id" ? 8 : k === "year" ? 7 : /title|citation|^file$/.test(k) ? 40 : 18 }));
    ws["!autofilter"] = { ref: ws["!ref"] };
    ws["!freeze"] = { xSplit: 1, ySplit: 1 };
    const how = XLSX.utils.aoa_to_sheet([
      ["One row per item, every field. Lists (authors, collections, needs_check, flags) are separated by ' | '."],
      ["Fix cells, keep the header row and the id column, save as .xlsx, then Import it in Admin mode."],
      ["These columns are never changed by an import: " + [...READ_ONLY].join(", ")],
      ["Exported " + new Date().toISOString().slice(0, 16).replace("T", " ") + " UTC: " + MASTER.length + " items."]
    ]);
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, "catalogue");
    XLSX.utils.book_append_sheet(wb, how, "how to use");
    XLSX.writeFile(wb, "catalogue_" + new Date().toISOString().slice(0, 10) + ".xlsx");
  }
  // Read a spreadsheet and work out, per item, which fields differ from the master.
  async function readImport(file) {
    const XLSX = await sheetLib();
    const wb = XLSX.read(await file.arrayBuffer(), { type: "array" });
    const ws = wb.Sheets["catalogue"] || wb.Sheets[wb.SheetNames[0]];
    const rows = XLSX.utils.sheet_to_json(ws, { header: 1, defval: "", raw: false });
    const head = (rows.shift() || []).map(h => String(h).trim());
    const idCol = head.indexOf("id");
    if (idCol < 0) throw new Error("No 'id' column in the first row of the sheet.");
    const byId = new Map(MASTER.map(e => [e.id, e]));
    const changes = [], unknown = [], skipped = new Set();
    for (const r of rows) {
      const id = String(r[idCol] || "").trim();
      if (!id) continue;
      const e = byId.get(id);
      if (!e) { unknown.push(id); continue; }
      const ch = {};
      head.forEach((k, i) => {
        if (!k || READ_ONLY.has(k)) { if (k && k !== "id") skipped.add(k); return; }
        const v = cellValue(k, r[i]);
        const old = e[k] === undefined ? empty(k) : e[k];
        if (!same(old, v)) ch[k] = v;
      });
      if (Object.keys(ch).length) changes.push({ id, changes: ch });
    }
    return { changes, unknown, rows: rows.length };
  }

  /* ---------- views ---------- */
  function shell(html) { $("#main").innerHTML = `<div class="adm">${html}</div>`; }
  const msg = (t, err) => { const m = $("#admMsg"); if (m) { m.textContent = t; m.className = "msg" + (err ? " err" : ""); } };
  function titleOf(e) { return e.title_original || e.title_en || e.title_ko || ""; }

  function renderList(q) {
    const f = q || {};
    const terms = (f.q || "").toLowerCase().split(/\s+/).filter(Boolean);
    const list = MASTER.filter(e => {
      if (f.show === "live" && e.status === "deaccessioned") return false;
      if (f.show === "deac" && e.status !== "deaccessioned") return false;
      if (f.show === "check" && !(e.needs_check || []).length) return false;
      if (!terms.length) return true;
      const h = [e.id, titleOf(e), e.title_en, e.title_ko, (e.authors || []).join(" "), e.year, e.published_in, e.file, e.private_note].join(" ").toLowerCase();
      return terms.every(w => h.includes(w));
    });
    const nCheck = MASTER.filter(e => (e.needs_check || []).length).length;
    const nDeac = MASTER.filter(e => e.status === "deaccessioned").length;
    shell(`<h1>Admin · master catalogue</h1>
      <div class="msg">${MASTER.length} items · ${MASTER.length - nDeac} live · ${nDeac} de-accessioned · ${nCheck} need checking · ${esc(BACKEND.where())}</div>
      <div class="bar">
        <a class="btn" href="#/admin/new">Add article</a>
        <button id="admExport">Export spreadsheet</button>
        <button id="admImportBtn">Import spreadsheet</button><input type="file" id="admFile" accept=".xlsx,.xls,.csv" hidden>
        <button class="sec" id="admReload">Reload</button>
        <button class="sec" id="admLeave">Leave admin</button>
        <span class="msg" id="admMsg"></span>
      </div>
      <div id="admImport"></div>
      <div class="bar">
        <input type="search" id="admQ" placeholder="search id, title, author, file, note" value="${esc(f.q || "")}" style="flex:1;min-width:200px">
        <select id="admShow">
          ${[["all", "all"], ["live", "live only"], ["check", "needs checking"], ["deac", "de-accessioned"]]
            .map(([v, l]) => `<option value="${v}" ${f.show === v ? "selected" : ""}>${l}</option>`).join("")}
        </select>
        <span class="msg">${list.length} shown</span>
      </div>
      <table><tr><th>ID</th><th>Title</th><th>Authors</th><th>Year</th><th>Check</th></tr>
      ${list.map(e => `<tr class="${e.status === "deaccessioned" ? "deac" : ""}">
        <td><a href="#/admin/${esc(e.id)}">${esc(e.id)}</a></td><td>${esc(titleOf(e))}</td>
        <td>${esc((e.authors || []).join("; "))}</td><td>${esc(e.year ?? "")}</td>
        <td class="chk">${(e.needs_check || []).length || ""}</td></tr>`).join("")}
      </table>`);
    const go = () => { LIST_STATE = { q: $("#admQ").value, show: $("#admShow").value }; renderList(LIST_STATE); $("#admQ").focus(); const v = $("#admQ").value; $("#admQ").value = ""; $("#admQ").value = v; };
    let tm; $("#admQ").oninput = () => { clearTimeout(tm); tm = setTimeout(go, 250); };
    $("#admShow").onchange = go;
    $("#admExport").onclick = async () => { msg("Exporting…"); try { await exportSheet(); msg("Exported " + MASTER.length + " items."); } catch (e) { msg(e.message, true); } };
    $("#admImportBtn").onclick = () => $("#admFile").click();
    $("#admFile").onchange = async ev => {
      const file = ev.target.files[0]; ev.target.value = "";
      if (!file) return;
      msg("Reading " + file.name + "…");
      try { PENDING = await readImport(file); msg(""); renderImport(file.name); }
      catch (e) { msg(e.message, true); }
    };
    $("#admReload").onclick = async () => { await loadMaster(true); renderList(LIST_STATE); };
    $("#admLeave").onclick = () => { leave(); };
    if (PENDING) renderImport(PENDING.name);
  }
  let LIST_STATE = {};

  function renderImport(name) {
    if (name) PENDING.name = name;
    const p = PENDING, box = $("#admImport");
    const nf = p.changes.reduce((s, c) => s + Object.keys(c.changes).length, 0);
    const show = v => esc(Array.isArray(v) ? v.join(SEP) : v ?? "");
    box.innerHTML = `<div style="border:1px solid #bbb;padding:8px;margin-bottom:12px;background:#fafafa">
      <b>Import ${esc(p.name)}</b>: ${p.rows} rows read, ${p.changes.length} items with ${nf} changed fields.
      ${p.unknown.length ? `<div class="msg err">Not in the catalogue, ignored: ${esc(p.unknown.join(", "))}</div>` : ""}
      ${p.changes.length ? `<table style="margin-top:6px"><tr><th>ID</th><th>Field</th><th>Now</th><th>From the sheet</th></tr>
        ${p.changes.map(c => Object.entries(c.changes).map(([k, v]) => `<tr><td>${esc(c.id)}</td><td>${esc(k)}</td>
          <td class="old">${show((MASTER.find(e => e.id === c.id) || {})[k])}</td><td class="new">${show(v)}</td></tr>`).join("")).join("")}
        </table>` : ""}
      <div class="bar">${p.changes.length ? `<button id="admApply">Apply ${nf} changes</button>` : "<span class='msg'>Nothing differs from the catalogue.</span>"}
        <button class="sec" id="admDrop">Discard</button><span class="msg" id="admImpMsg"></span></div></div>`;
    $("#admDrop").onclick = () => { PENDING = null; box.innerHTML = ""; };
    const ap = $("#admApply");
    if (ap) ap.onclick = async () => {
      ap.disabled = true; $("#admImpMsg").textContent = "Saving…";
      try {
        const r = await BACKEND.save(p.changes, "import " + p.name);
        PENDING = null; await loadMaster(true); renderList(LIST_STATE); msg(r || "Saved.");
      } catch (e) { $("#admImpMsg").textContent = e.name === "AbortError" ? "Cancelled." : e.message; $("#admImpMsg").className = "msg err"; ap.disabled = false; }
    };
  }

  function valueFor(e, k, kind) {
    const v = e[k];
    if (kind === "lines") return (v || []).join("\n");
    return v == null ? "" : String(v);
  }
  function renderEdit(id) {
    const e = MASTER.find(x => x.id === id);
    if (!e) { shell(`<p>No item ${esc(id)}. <a href="#/admin">← Admin</a></p>`); return; }
    const d = e.deaccessioned;
    let h = `<div class="crumb"><a href="#/admin">← Admin</a> · <a href="#/item/${esc(id)}">public page</a></div>
      <h1>Edit ${esc(id)}</h1>
      ${d ? `<div class="msg err">De-accessioned ${esc(d.date || "")} · ${esc(d.reason || "")}${d.note ? ": " + esc(d.note) : ""}</div>` : ""}
      <div class="ro">File: ${esc(e.file || "")}<br>Added ${esc(e.added || "")}${e.edited ? " · edited " + esc(e.edited) : ""}</div>`;
    h += fieldsHtml(e);
    h += `<div class="bar"><button id="admSave">Save</button><a class="btn" style="background:#ddd;color:#111" href="#/admin">Cancel</a><span class="msg" id="admMsg"></span></div>`;
    shell(h);
    $("#admSave").onclick = async () => {
      const ch = readFields(e, true);
      if (!Object.keys(ch).length) { msg("Nothing changed."); return; }
      $("#admSave").disabled = true; msg("Saving…");
      try { const r = await BACKEND.save([{ id, changes: ch }], "edit " + id); await loadMaster(true); msg(r || "Saved."); setTimeout(() => { if (location.hash === "#/admin/" + id) renderEdit(id); }, 900); }
      catch (err) { msg(err.name === "AbortError" ? "Cancelled." : err.message, true); $("#admSave").disabled = false; }
    };
  }

  // The form fields for one entry (an empty object for a new article).
  function fieldsHtml(e) {
    const cols = window.GRA_COLLECTIONS || [];
    let h = "";
    for (const [k, label, kind] of FIELDS) {
      h += `<label for="f_${k}">${esc(label)}</label>`;
      if (kind === "collections") {
        const cur = e.collections || [];
        h += `<div class="cols" id="f_collections">` + cols.map(c =>
          `<label><input type="checkbox" value="${esc(c.id)}" ${cur.includes(c.id) ? "checked" : ""}> ${esc(c.en)}</label>`).join("") + `</div>`;
      } else if (kind === "area" || kind === "lines") h += `<textarea id="f_${k}">${esc(valueFor(e, k, kind))}</textarea>`;
      else h += `<input type="text" id="f_${k}" value="${esc(valueFor(e, k, kind))}">`;
    }
    return h;
  }
  // What the form holds; with onlyChanged, just the fields that differ from e.
  function readFields(e, onlyChanged) {
      const ch = {};
      for (const [k, , kind] of FIELDS) {
        let v;
        if (kind === "collections") {
          const ticked = [...document.querySelectorAll("#f_collections input:checked")].map(x => x.value);
          const cur = e.collections || [];
          v = cur.filter(x => ticked.includes(x)).concat(ticked.filter(x => !cur.includes(x)));
        } else {
          const raw = $("#f_" + k).value;
          if (kind === "lines") v = raw.split(/\r?\n/).map(s => s.trim()).filter(Boolean);
          else if (kind === "year") v = cellValue("year", raw);
          else v = raw.trim();
        }
        if (!onlyChanged ? !same(empty(k), v) : !same(e[k] === undefined ? empty(k) : e[k], v)) ch[k] = v;
      }
      return ch;
  }

  /* ---------- add an article ---------- */
  const normTitle = s => String(s || "").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "");
  const normDoi = s => String(s || "").toLowerCase().replace(/^https?:\/\/(dx\.)?doi\.org\//, "").trim();
  function renderAdd() {
    let h = `<div class="crumb"><a href="#/admin">← Admin</a></div>
      <h1>Add article</h1>
      <div class="ro">It gets the next accession number (A${String(nextNumber()).padStart(4, "0")} now). Its file is stored in the cloud
        as "A-number_Surname. Title (Year)", and it shows on the site within a minute.</div>
      <label for="f_file">File (PDF)</label><input type="file" id="f_file" accept=".pdf,application/pdf">
      <div class="ro" id="admFileInfo"></div>`;
    h += fieldsHtml({});
    h += `<div id="admDup"></div>
      <div class="bar"><button id="admAdd">Add to the archive</button><a class="btn" style="background:#ddd;color:#111" href="#/admin">Cancel</a><span class="msg" id="admMsg"></span></div>`;
    shell(h);
    $("#f_file").onchange = () => {
      const f = $("#f_file").files[0];
      $("#admFileInfo").textContent = f ? `${f.name} · ${(f.size / 1048576).toFixed(1)} MB` : "";
    };
    let confirmedDup = false;
    const inputs = document.querySelectorAll(".adm input, .adm textarea");
    inputs.forEach(x => x.addEventListener("input", () => { confirmedDup = false; $("#admDup").innerHTML = ""; }));
    $("#admAdd").onclick = async () => {
      const file = $("#f_file").files[0];
      if (!file) { msg("Pick the article's file first.", true); return; }
      const fields = readFields({}, false);
      if (!(fields.title_original || fields.title_en || fields.title_ko)) { msg("Give the article a title.", true); return; }
      if (!confirmedDup) {
        const t = [fields.title_original, fields.title_en, fields.title_ko].map(normTitle).filter(Boolean), d = normDoi(fields.doi);
        const dups = MASTER.filter(e => (d && normDoi(e.doi) === d) || [e.title_original, e.title_en, e.title_ko].map(normTitle).some(x => x && t.includes(x)));
        if (dups.length) {
          $("#admDup").innerHTML = `<div class="msg err" style="margin:8px 0">Already in the catalogue with the same title or DOI: ` +
            dups.map(e => `<a href="#/admin/${esc(e.id)}">${esc(e.id)}</a> ${esc(titleOf(e))}`).join("; ") +
            `. Press the button again to add it anyway.</div>`;
          confirmedDup = true; return;
        }
      }
      $("#admAdd").disabled = true; msg("Uploading " + file.name + "…");
      try {
        const r = await BACKEND.add(file, fields);
        await loadMaster(true);
        shell(`<div class="crumb"><a href="#/admin">← Admin</a></div><h1>Added ${esc(r.id)}</h1>
          <p class="msg">Stored as ${esc(r.key)}. It shows on the site within a minute.</p>
          <div class="bar"><a class="btn" href="#/admin/new">Add another</a><a class="btn" style="background:#ddd;color:#111" href="#/admin/${esc(r.id)}">Edit ${esc(r.id)}</a>
          <a class="btn" style="background:#ddd;color:#111" href="#/item/${esc(r.id)}">Public page</a></div>`);
      } catch (err) { msg(err.message, true); $("#admAdd").disabled = false; }
    };
  }
  function nextNumber() {
    return MASTER.reduce((mx, e) => { const m = /^A(\d{4,})$/.exec(e.id || ""); return m ? Math.max(mx, Number(m[1])) : mx; }, 0) + 1;
  }

  async function loadMaster(force) {
    if (!MASTER || force) MASTER = await BACKEND.load();
    return MASTER;
  }
  function leave() {
    try { localStorage.removeItem("gra-admin"); } catch (e) {}
    BACKEND.logout && BACKEND.logout();
    location.hash = "#/";
  }

  /* ---------- entry point, called by the page's router for #/admin… ---------- */
  async function route(parts) {
    try { localStorage.setItem("gra-admin", "1"); } catch (e) {}
    if (!(await BACKEND.ready())) return;
    try { await loadMaster(); }
    catch (e) { shell(`<p class="msg err">${esc(e.name === "AbortError" ? "No folder picked." : e.message)}</p><p><button id="admRetry">Try again</button></p>`); $("#admRetry").onclick = () => { MASTER = null; route(parts); }; return; }
    if (parts[1] === "new") renderAdd(); else if (parts[1]) renderEdit(parts[1]); else renderList(LIST_STATE);
  }

  /* ---------- BACKEND: the master catalogue lives in the cloud, behind the research worker ----------
     Log in with the admin password; the worker reads and writes R2 _admin/catalogue.json, keeps every
     previous version in _admin/history/, and serves the public catalogue from it (live within a minute).
     catalogue.json on B is a working copy: publish.js and r2_upload.js sync it (master.js). */
  const API = (typeof CONFIG !== "undefined" ? CONFIG.filesBase : "").replace(/\/+$/, "") + "/admin";
  let AUTH = null, VERSION = null;
  try { const s = JSON.parse(localStorage.getItem("gra-admin-token") || "null"); if (s && s.expires > Date.now()) AUTH = s; } catch (e) {}
  function setAuth(a) { AUTH = a; try { a ? localStorage.setItem("gra-admin-token", JSON.stringify(a)) : localStorage.removeItem("gra-admin-token"); } catch (e) {} }
  async function api(method, path, body) {
    let r;
    try {
      r = await fetch(API + path, { method, headers: Object.assign({ "Content-Type": "application/json" }, AUTH ? { Authorization: "Bearer " + AUTH.token } : {}),
        body: body ? JSON.stringify(body) : undefined, cache: "no-store" });
    } catch (e) { throw new Error("Couldn't reach the archive server. Check the connection and try again."); }
    if (r.status === 401 && path !== "/login") { setAuth(null); throw new Error("Your admin login ran out. Log in again; nothing was saved."); }
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.error || ("Server error " + r.status));
    return { data, version: r.headers.get("X-Version") };
  }
  const BACKEND = window.GRA_ADMIN_BACKEND || {
    where: () => "master: cloud (live on the site within a minute of saving)",
    async ready() {
      if (AUTH && AUTH.expires > Date.now()) return true;
      shell(`<h1>Admin</h1>
        <form id="admLogin" class="bar"><input type="password" id="admPw" autocomplete="current-password" placeholder="admin password" style="height:24px;font-size:12px">
        <button type="submit">Log in</button><button type="button" class="sec" id="admLeave">Leave admin</button><span class="msg" id="admMsg"></span></form>`);
      $("#admLeave").onclick = leave;
      $("#admPw").focus();
      $("#admLogin").onsubmit = async ev => {
        ev.preventDefault();
        const pw = $("#admPw").value; if (!pw) return;
        msg("Checking…");
        try {
          const { data } = await api("POST", "/login", { password: pw });
          setAuth(data); MASTER = null;
          route(location.hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent));
        } catch (e) { msg(e.message === "wrong password" ? "Wrong password." : e.message, true); $("#admPw").select(); }
      };
      return false;
    },
    async load() {
      const { data, version } = await api("GET", "/catalogue");
      VERSION = version;
      return data;
    },
    async save(batch, why) {
      const { data } = await api("POST", "/save", { version: VERSION, why, batch });
      VERSION = data.version;
      return `Saved ${data.fields} field${data.fields === 1 ? "" : "s"} (${why}). Live on the site within a minute.`;
    },
    async add(file, fields) {
      const fd = new FormData();
      fd.append("file", file); fd.append("fields", JSON.stringify(fields)); fd.append("version", VERSION || "");
      let r;
      try { r = await fetch(API + "/add", { method: "POST", headers: AUTH ? { Authorization: "Bearer " + AUTH.token } : {}, body: fd, cache: "no-store" }); }
      catch (e) { throw new Error("Couldn't reach the archive server. Check the connection and try again; nothing was added."); }
      if (r.status === 401) { setAuth(null); throw new Error("Your admin login ran out. Log in again; nothing was added."); }
      if (r.status === 404) throw new Error("The archive server can't add articles yet: its update hasn't been deployed.");
      const data = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(data.error || ("Server error " + r.status));
      VERSION = data.version;
      return data;
    },
    logout() { setAuth(null); MASTER = null; }
  };

  window.GRAdmin = { route };
})();
