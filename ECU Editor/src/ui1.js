// State, files, navigation and all views except the table view (ui2.js).
const $ = (q, e = document) => e.querySelector(q), $$ = (q, e = document) => [...e.querySelectorAll(q)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
let PROF, DEFS, TABS, PAR, tabBy, parBy, GROUP; const PCACHE = {};
function useEcu(id) { // switch every table, setting and rule to one ECU
  if (PROF && PROF.id === id) return false;
  PROF = PROFS[id]; BE = PROF.be; const D = DEFS = ALLDEFS[id];
  const c = PCACHE[id] || (PCACHE[id] = {tabBy: new Map(D.tabs.map(t => [t.a, t])), parBy: new Map(D.par.map(p => [p.a, p])), GROUP: new Map(D.groups.map(g => [g[0], g]))});
  TABS = D.tabs; PAR = D.par; tabBy = c.tabBy; parBy = c.parBy; GROUP = c.GROUP; return true;
}
const sameEcu = (a, b) => a.ecu === b.ecu && a.known === b.known;
function sync() { // run before drawing: match the rules and the comparison to the active file
  const f = F(); if (!f) return useEcu(PROF ? PROF.id : Object.keys(PROFS)[0]);
  if (useEcu(f.ecu)) S.sel = null; { const v = S.view; if (v.k === 'table' && !tabBy.has(v.id) || v.k === 'group' && !GROUP.has(v.id)) S.view = {k: 'home'}; }
  if (S.ref !== 'orig' && (!S.files[S.ref] || S.files[S.ref] === f || !sameEcu(S.files[S.ref], f))) S.ref = 'orig';
  if (S.ref !== 'orig') return; const o = S.autoref && S.files.findIndex(x => x !== f && sameEcu(x, f)); if (S.autoref && o >= 0) S.ref = o; S.autoref = false;
}
const locked = f => f && PROFS[f.ecu].lockUnknown && !f.known; // wrong addresses: hex and checksum only
const RAWS = [1, 0, '', 0], LET = 'ABCDEFGHIJ';
const S = {files: [], act: -1, ref: 'orig', view: {k: 'home'}, mode: 'val', raw: false, heat: true, all: false, flip: {}, sel: null, q: '', filt: 'all', open: {}, chart: 'surf', rot: [-.7, .6], sq: '', sdiff: false, hexAt: 0x20000, dq: '', undo: [], redo: []};
const F = () => S.files[S.act];
const axn = x => x && (x.s || DEFS.vars[x.v]) ? (x.s || DEFS.vars[x.v])[0] : '';
const label = t => t.n || (!PROF.plainLabels ? [axn(t.x), axn(t.y)].filter(Boolean).join(' × ') + ' ' : '').trimStart() + (!PROF.plainLabels ? hex(t.a) : 'Table ' + hex(t.a));
const CONF = {v: ['Traced in code', 'v'], p: ['Probable', 'p'], u: ['Unknown', '']};
const conf = c => { const x = CONF[c || 'u']; return `<span class="tag ${x[1]}">${x[0]}</span>`; };
const fnum = (v, d) => { if (!isFinite(v)) return ''; const s = (+v).toFixed(d); return +s === 0 ? (0).toFixed(d) : s; };
const ls = {get: k => { try { return localStorage.getItem(k) || ''; } catch { return ''; } }, set: (k, v) => { try { v ? localStorage.setItem(k, v) : localStorage.removeItem(k); } catch {} }};
let toastT; function toast(m) { const t = $('#toast'); t.textContent = m; t.style.display = 'block'; clearTimeout(toastT); toastT = setTimeout(() => t.style.display = 'none', 4500); }
function md(s) {
  return String(s || '').split('\n\n').map(p => '<p>' + esc(p).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>')
    .replace(/0x([0-9A-F]{5,6})\b/g, (m, h) => { const a = parseInt(h, 16); return tabBy.has(a) ? `<button class="lnk" data-go="table:${a}">${m}</button>` : parBy.has(a) ? `<button class="lnk" data-go="group:${parBy.get(a).g}">${m}</button>` : m; }) + '</p>').join('');
}

/* ---------- reading and editing ---------- */
const base = (o, f) => { const k = PROFS[f.ecu].builds[f.build]; return k ? o[k[0]] : o.a; };          // table / parameter / axis address in this file
const n2 = t => t.nx * t.ny;
function ref() { const f = F(); if (!f) return null; if (S.ref !== 'orig' && S.files[S.ref] && S.files[S.ref] !== f && sameEcu(S.files[S.ref], f)) return S.files[S.ref]; return {name: 'Original ' + f.name, data: f.orig, build: f.build, ecu: f.ecu, isOrig: true}; }
const rawAt = (t, f, i, d = f.data) => { const b = base(t, f); return b == null ? null : rd(d, b + i * SZ[t.t], t.t); };
function tdiff(t, f, g) { // cells that differ between two files
  const a = base(t, f), b = base(t, g); if (a == null || b == null) return 0;
  let n = 0; const w = SZ[t.t]; for (let i = 0, k = n2(t); i < k; i++) for (let q = 0; q < w; q++) if (f.data[a + i * w + q] !== g.data[b + i * w + q]) { n++; break; }
  return n;
}
function axdiff(t, f, g) { let n = 0; for (const k of ['x', 'y']) { const x = t[k]; if (x && x.a && !x.ro && base(x, f) != null && base(x, g) != null) n += tdiff({...x, nx: x.n, ny: 1}, f, g); } return n; }
const origOf = f => ({data: f.orig, build: f.build, ecu: f.ecu});
const editsIn = (t, f) => tdiff(t, f, origOf(f)) + (t.nx ? axdiff(t, f, origOf(f)) : 0);
const P1 = p => ({...p, nx: 1, ny: 1});
function apply(items, lbl, f = F()) { // items: [{a, t, v}] absolute addresses
  const ch = []; let clip = 0;
  for (const {a, t, v} of items) {
    if (a == null || !isFinite(v) || a + SZ[t] > f.data.length) continue;
    const c = clampRaw(v, t); if (c !== Math.round(v)) clip++;
    const o = rd(f.data, a, t); if (o !== c) { ch.push({a, t, o, c}); wr(f.data, a, t, c); }
  }
  if (clip) toast(`${clip} value${clip > 1 ? 's' : ''} limited to what the ECU can store.`);
  if (!ch.length) return 0;
  S.undo.push({f, ch, lbl}); S.redo = []; touched(f); return ch.length;
}
function step(from, to, k) { const e = from.pop(); if (!e) return; useEcu(e.f.ecu); const l = k === 'o' ? [...e.ch].reverse() : e.ch; for (const c of l) wr(e.f.data, c.a, c.t, c[k]); to.push(e); touched(e.f); S.act = S.files.indexOf(e.f); render(); toast((k === 'o' ? 'Undid: ' : 'Redid: ') + e.lbl); }
function touched(f) { f.ck = null; saveSoon(); }
const ck = f => f.ck || (f.ck = PROF.blocks(f.data));
const ckBad = f => ck(f).filter(b => b.checked && !b.ok && !b.soft).length; // soft: only checked when a tester asks
function nEdited(f) { let n = 0; for (let i = 0; i < f.data.length; i++) if (f.data[i] !== f.orig[i]) n++; return n; }

/* ---------- files ---------- */
async function addFiles(list) {
  for (const fl of list) {
    if (S.files.length >= 8) { toast('Eight files at most.'); break; }
    if (fl.size < 0x40000 || fl.size > 16 << 20) { toast(`${fl.name}: this is not a full flash dump. It must be at least 256 KB.`); continue; }
    let d = new Uint8Array(await fl.arrayBuffer()), src;
    if (isHex(d)) try { src = d; d = hexRead(src); } catch (e) { toast(`${fl.name}: this HEX file is damaged, ${e.message}.`); continue; }
    addBin(fl.name, d, d.slice(), src);
  }
  render(); saveSoon();
}
function addBin(name, data, orig, src) { // src: the text of an Intel HEX file
  const e = identify(data, orig); if (!e) return toast(`${name}: no ECU in this editor recognises this file.`); // by content, never by file name
  const f = {name, data, orig, src, ...e};
  S.files.push(f); if (S.act < 0) S.act = 0; if (S.ref === 'orig') S.autoref = true;
}
function closeFile(i) {
  const f = S.files[i]; if (nEdited(f) && !confirm(`Close ${f.name}? Its unsaved edits will be lost.`)) return;
  const a = F(), r = S.files[S.ref]; S.files.splice(i, 1); S.undo = S.undo.filter(e => e.f !== f); S.redo = S.redo.filter(e => e.f !== f);
  S.act = S.files.indexOf(a); if (S.act < 0) S.act = S.files.length ? 0 : -1;
  const ri = S.files.indexOf(r); S.ref = ri < 0 || ri === S.act ? 'orig' : ri; if (S.act < 0) S.view = {k: 'home'}; render(); saveSoon();
}
const bname = f => PROFS[f.ecu].bname(f);
function dl(name, data, type = 'application/octet-stream') { const u = URL.createObjectURL(new Blob([data], {type})), a = document.createElement('a'); a.href = u; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(u), 5000); }
function changeList(f) {
  const out = [], seen = new Set(), o = origOf(f), mark = (a, n) => { for (let i = 0; i < n; i++) seen.add(a + i); };
  if (!locked(f)) for (const p of PAR) if (base(p, f) != null) { const a = base(p, f), x = rd(f.orig, a, p.t), y = rd(f.data, a, p.t); if (x !== y) out.push(`${hex(a)}  ${p.n}: ${fnum(toPhys(x, p.z), p.z[3])} -> ${fnum(toPhys(y, p.z), p.z[3])} ${p.z[2]}`); mark(a, SZ[p.t]); }
  if (!locked(f)) for (const t of TABS) if (base(t, f) != null) { const n = tdiff(t, f, o); if (n && !seen.has(base(t, f))) out.push(`${hex(base(t, f))}  ${label(t)}: ${n} of ${n2(t)} cells`); mark(base(t, f), n2(t) * SZ[t.t]);
    for (const k of ['x', 'y']) { const x = t[k], b = x && x.a && base(x, f); if (b && !seen.has(b)) { const m = tdiff({...x, nx: x.n, ny: 1}, f, o); if (m) out.push(`${hex(b)}  ${label(t)}, axis: ${m} points`); mark(b, x.n * SZ[x.t]); } } }
  if (!locked(f)) for (let i = 0; i < PROF.dtcN; i++) { const {a, t} = PROF.dtcCell(i), x = rd(f.orig, a, t), y = rd(f.data, a, t); if (x !== y) out.push(`${hex(a)}  Fault ${pcode(f, i)}: ${x} -> ${y}`); mark(a, PROF.dtcSize); }
  let r = null; const runs = []; for (let i = 0; i < f.data.length; i++) if (f.data[i] !== f.orig[i] && !seen.has(i)) { if (r && i - r[1] < 2) r[1] = i; else runs.push(r = [i, i]); }
  for (const x of runs) out.push(`${hex(x[0])}  ${x[1] - x[0] + 1} other byte(s)`);
  return out;
}
function saveDlg() {
  const f = F(), l = changeList(f), bad = ckBad(f), warn = locked(f) ? [] : PROF.check(f), d = $('#dlg');
  d.innerHTML = `<h2>Save ${esc(f.name)}</h2><p>${l.length ? `${l.length} item${l.length > 1 ? 's' : ''} changed.` : 'Nothing has been changed in this file.'}</p>
   ${l.length ? `<details><summary>Show the changes</summary><pre style="white-space:pre-wrap;font-size:12px;max-height:200px;overflow:auto">${esc(l.join('\n'))}</pre></details>` : ''}
   ${warn.length ? `<div class="note bad"><p><b>${warn.length > 1 ? 'These edits look' : 'This edit looks'} unsafe:</b></p><ul>${warn.slice(0, 8).map(w => `<li>${esc(w)}</li>`).join('')}</ul>${warn.length > 8 ? `<p>And ${warn.length - 8} more.</p>` : ''}</div>` : ''}
   <label>File name<input type="text" id="svn" value="${esc(f.name.replace(/\.[^.]*$/, '').replace(/_edited$/, '') + '_edited.' + (f.src ? 'hex' : 'bin'))}"></label>
   <label><input type="checkbox" id="svc" checked> Fix the checksum in the saved file</label>
   <p class="dim">${bad ? `${bad} checksum block${bad > 1 ? 's are' : ' is'} wrong right now.` : 'All checksums are correct right now.'} ${PROF.ckNote}</p>
   <label><input type="checkbox" id="svl"> Also save a list of the changes (.txt)</label>
   <p class="dim">The file downloads under the name above. The one you opened is not touched. Keep the original.${f.src ? ' A name ending in .bin saves a binary instead of HEX.' : ''}</p>
   <div class="bar"><button class="pri" data-act="dosave">Save file</button><button data-act="dlgx">Cancel</button></div>`;
  d.showModal();
}
function doSave() {
  const f = F(), out = f.data.slice(), n = $('#svn').value.trim() || 'edited.bin', asHex = /\.hex$/i.test(n); let msg, file = out;
  if (asHex && !f.src) return toast('This file was opened as a .bin, so it can only be saved as one.');
  msg = 'Saved ' + n + '.';
  if ($('#svc').checked) { const x = PROF.fix(out), still = PROF.blocks(out).filter(b => b.checked && !b.ok).length; msg += still ? ` Warning: ${still} checksum block(s) are still wrong.` : x.length ? ` ${x.length} checksum word(s) fixed.` : ' Checksums were already correct.'; }
  else msg += ' Checksum left as it was.';
  if (asHex) try { file = hexWrite(f.src, out); } catch (e) { return toast('Not saved: ' + e.message + '.'); }
  dl(n, file); if ($('#svl').checked) dl(n.replace(/\.(bin|hex)$/i, '') + '_changes.txt', [f.name, '', ...changeList(f)].join('\r\n'), 'text/plain');
  $('#dlg').close(); toast(msg);
}
// session in IndexedDB, so a reload does not lose edits
const idb = fn => new Promise((res, rej) => { try { const r = indexedDB.open('ecu-editor', 1); r.onupgradeneeded = () => r.result.createObjectStore('s'); r.onerror = () => rej(r.error); r.onsuccess = () => { const tx = r.result.transaction('s', 'readwrite'), q = fn(tx.objectStore('s')); tx.oncomplete = () => { res(q.result); r.result.close(); }; tx.onerror = () => rej(tx.error); }; } catch (e) { rej(e); } });
let svT; function saveSoon() { clearTimeout(svT); svT = setTimeout(() => idb(s => s.put({files: S.files.map(f => ({name: f.name, data: f.data, orig: f.orig, src: f.src})), act: S.act, ref: S.ref}, 'session')).catch(() => {}), 600); }
async function restore() { try { const s = await idb(o => o.get('session')); if (s && s.files && s.files.length && !S.files.length) { for (const f of s.files) addBin(f.name, f.data, f.orig, f.src); S.act = Math.min(Math.max(s.act, 0), S.files.length - 1); S.ref = s.ref; S.autoref = false; render(); toast('Reopened your last session.'); } } catch {} }

/* ---------- shell ---------- */
function render() { sync(); header(); nav(); body(); }
function header() {
  const f = F();
  $('#top').innerHTML = `<h1>ECU editor</h1>${f ? `<span class="tag v">${PROF.name}</span>` : ''}` + S.files.map((x, i) => `<div class="chip ${i === S.act ? 'act' : ''}"><button class="nm" data-act="pick" data-i="${i}" aria-pressed="${i === S.act}" title="${esc(x.name)}"><span class="sw" style="background:var(--s${i % 4})"></span><b>${LET[i]}</b> ${esc(x.name)} <span class="dim">${bname(x)}</span></button><button data-act="close" data-i="${i}" aria-label="Close ${esc(x.name)}">×</button></div>`).join('')
    + `<button data-act="open" class="${f ? '' : 'pri'}">${f ? 'Open another' : 'Open files'}</button>`
    + (f ? `<label>Compare with <select id="refsel"><option value="orig">its original</option>${S.files.map((x, i) => i === S.act || !sameEcu(x, f) ? '' : `<option value="${i}" ${String(S.ref) === String(i) ? 'selected' : ''}>${LET[i]} ${esc(x.name)}</option>`).join('')}</select></label>
     <span class="sp"></span><button data-go="checksum" class="${ckBad(f) ? 'warnt' : 'good'}">${ckBad(f) ? 'Checksum wrong' : 'Checksum OK'}</button>
     <button data-act="undo" ${S.undo.length ? '' : 'disabled'}>Undo</button><button data-act="redo" ${S.redo.length ? '' : 'disabled'}>Redo</button><button class="pri" data-act="save">Save…</button>` : '<span class="sp"></span>')
    + `<button data-act="theme" title="Light or dark">Theme</button>`;
}
const PAGES = [['home', 'Findings'], ['quick', 'Quick changes'], ['diff', 'Differences'], ['dtc', 'Fault codes'], ['scal', 'All single values'], ['hex', 'Hex'], ['checksum', 'Checksum'], ['help', 'Help and notes']];
function nav() {
  const f = F(), r = f && ref(), q = S.q.trim().toLowerCase(), v = S.view;
  let h = PAGES.filter(p => !(p[0] === 'quick' && !PROF.quick.length || p[0] === 'dtc' && !PROF.dtcN) && (!locked(f) || ['home', 'hex', 'checksum', 'help'].includes(p[0]))).map(([k, n]) => `<button data-go="${k}" class="${v.k === k ? 'cur' : ''}"><span>${n}</span></button>`).join('') + '<hr>';
  const st = t => { const e = f ? editsIn(t, f) : 0, d = f ? tdiff(t, f, r) : 0; return [e, d]; };
  let any = 0;
  for (const [g, name] of locked(f) ? [] : DEFS.groups) {
    const its = [];
    for (const p of PAR) if (p.g === g) its.push([p, P1(p), 'group:' + g]);
    for (const t of TABS) if (t.g === g) its.push([t, t, 'table:' + t.a]);
    const rows = []; let ne = 0;
    for (const [o, t, go] of its) {
      const [e, d] = st(t); if (e) ne++;
      if (S.filt === 'named' && !o.n || S.filt === 'edit' && !e || S.filt === 'diff' && !d) continue;
      if (q && !(`${label(o)} ${hex(o.a)} ${o.o ? hex(o.o) : ''} ${name} ${o.note || ''}`.toLowerCase().includes(q))) continue;
      rows.push(`<button class="it ${v.k === 'table' && v.id === o.a ? 'cur' : ''}" data-go="${go}"><span>${esc(label(o))}</span>${e ? '<i class="dot e" title="Edited"></i>' : ''}${d ? '<i class="dot d" title="Differs from the comparison"></i>' : ''}<small>${o.nx ? (o.ny > 1 ? o.nx + '×' + o.ny : o.nx) : 'value'}</small></button>`);
    }
    if (!rows.length) continue; any++;
    const op = q || S.filt === 'edit' || S.filt === 'diff' || S.open[g] || v.k === 'group' && v.id === g || v.k === 'table' && tabBy.get(v.id).g === g;
    h += `<button class="gr ${v.k === 'group' && v.id === g ? 'cur' : ''}" data-go="group:${g}" aria-expanded="${!!op}"><span>${name}</span>${ne ? '<i class="dot e" title="Edited"></i>' : ''}<small>${rows.length}</small></button>` + (op ? rows.join('') : '');
  }
  const n = $('#nav'), y = n.scrollTop; n.innerHTML = h + (any || locked(f) ? '' : '<p class="dim" style="padding:0 8px">No tables match.</p>'); n.scrollTop = y;
}
let lastView = '';
function body() {
  const m = $('main'), y = m.scrollTop, key = JSON.stringify(S.view); let h;
  if (!F() && !['home', 'help'].includes(S.view.k)) h = needFile(); else if (locked(F()) && !['home', 'hex', 'checksum', 'help'].includes(S.view.k)) h = unknownNote(F()); else h = VIEWS[S.view.k]();
  m.innerHTML = h; m.scrollTop = key === lastView ? y : 0; lastView = key;
  if (S.view.k === 'table' && F() && !locked(F())) afterTable();
}
function go(s) { const [k, id] = s.split(':'); S.view = {k, id: k === 'table' ? +id : id}; if (k === 'group') S.open[id] = 1; S.sel = null; render(); $('main').focus({preventScroll: true}); }
const drop = () => `<div class="drop"><p><b>Drop one or more .bin or .hex files here</b></p><button class="pri" data-act="open">Open files</button><p class="dim" style="margin:12px 0 0">Files stay on this computer. Nothing is uploaded.</p></div>`;
const needFile = () => `<h2>Open a file first</h2>${drop()}`;
const usernote = k => `<h3>Your notes</h3><textarea data-note="${PROF.notes + k}" aria-label="Your notes" placeholder="Kept in this browser">${esc(ls.get(PROF.notes + k))}</textarea>`;
const pcode = (f, i) => { const c = PROF.dtcCode(f, i), n = 'PCBU'[c >> 14] + (c & 0x3FFF).toString(16).toUpperCase().padStart(4, '0'); return n; };

/* ---------- views ---------- */
const VIEWS = {
  home() {
    if (!F()) return `<h2>Open a file to start</h2>${drop()}<p class="prose">The editor recognises the ECU from the file itself. Files from different ECUs can be open together; a comparison only offers files from the same one.</p><div class="cards">${Object.values(PROFS).map(p => `<div class="card"><h4>${p.name}</h4><p>${ALLDEFS[p.id].tabs.length} tables and ${ALLDEFS[p.id].par.length} named settings ${p.home}</p></div>`).join('')}</div>`;
    return `<h2>${locked(F()) ? 'Unsupported version' : 'Findings'}</h2><p class="prose dim">${TABS.length} tables and ${PAR.length} named settings ${PROF.home}</p>${F().known ? '' : unknownNote(F())}${locked(F()) ? '' : `
    <div class="cards">${PROF.findings.map(c => `<div class="card"><h4>${c[0]}</h4><p>${c[1]}</p><button class="lnk" data-go="${c[2]}">${c[3]}</button></div>`).join('')}</div>`}`;
  },
  group() {
    const [g, name, intro] = GROUP.get(S.view.id), f = F(), r = ref(), ps = PAR.filter(p => p.g === g), ts = TABS.filter(t => t.g === g);
    let h = `<h2>${name}</h2><div class="prose">${md(intro)}</div>`;
    if (ps.length) h += `<h3>Settings</h3><table class="list"><tr><th>Setting</th><th class="num">Value</th><th class="num">${r.isOrig ? 'Original' : 'Compared file'}</th><th></th></tr>` + ps.map(p => {
      const a = base(p, f), rb = base(p, r), v = a != null ? toPhys(rd(f.data, a, p.t), p.z) : null, w = rb != null ? toPhys(rd(r.data, rb, p.t), p.z) : null, ed = a != null && editsIn(P1(p), f);
      return `<tr><td><b>${esc(p.n)}</b> ${conf(p.c)} <span class="dim">${hex(a ?? p.a)}</span><small>${md(p.note)}</small></td><td class="num">${a == null ? 'Not located in this build' : `<input data-par="${p.a}" value="${fnum(v, p.z[3])}" aria-label="${esc(p.n)}"> ${p.z[2]}`}</td><td class="num">${w == null ? '–' : v !== w ? `<b>${fnum(w, p.z[3])}</b>` : fnum(w, p.z[3])}</td><td>${ed ? `<button data-act="prev" data-a="${p.a}">Revert</button>` : ''}</td></tr>`;
    }).join('') + '</table>';
    const row = t => { const e = editsIn(t, f), d = tdiff(t, f, r); return `<tr><td><button class="lnk" data-go="table:${t.a}"><b>${esc(label(t))}</b></button>${t.n ? ' ' + conf(t.c) : ''}${t.risk > 1 ? ' <span class="tag r">Damage risk</span>' : ''}</td><td>${axlist(t)}</td><td class="num">${t.nx}${t.ny > 1 ? ' × ' + t.ny : ''}</td><td>${e ? `<span class="warnt">${e} edited</span> ` : ''}${d && !(r.isOrig && e) ? d + ' different' : ''}</td></tr>`; };
    const named = ts.filter(t => t.n), un = ts.filter(t => !t.n), tb = l => `<table class="list"><tr><th>Table</th><th>Axes</th><th class="num">Size</th><th>Status</th></tr>${l.map(row).join('')}</table>`;
    if (named.length) h += '<h3>Tables</h3>' + tb(named);
    if (un.length) h += `<h3>${named.length ? 'Unnamed tables in this area' : 'Tables'}</h3>` + tb(un);
    return h + usernote('g' + g);
  },
  table() { return tableView(); },
  diff() {
    const f = F(), r = ref(); let rows = [];
    for (const p of PAR) if (tdiff(P1(p), f, r)) { const v = toPhys(rd(f.data, base(p, f), p.t), p.z), w = toPhys(rd(r.data, base(p, r), p.t), p.z); rows.push([p.g, p.n, 'group:' + p.g, `${fnum(w, p.z[3])} → <b>${fnum(v, p.z[3])}</b> ${p.z[2]}`, 'p' + p.a]); }
    for (const t of TABS) {
      const n = tdiff(t, f, r), x = axdiff(t, f, r); if (!n && !x) continue; let up = 0, dn = 0;
      for (let i = 0; i < n2(t); i++) { const q = rawAt(t, f, i) - rawAt(t, r, i); q > 0 ? up++ : q < 0 && dn++; }
      rows.push([t.g, label(t), 'table:' + t.a, `${n ? `${up ? up + ' higher' : ''}${up && dn ? ', ' : ''}${dn ? dn + ' lower' : ''} of ${n2(t)}` : ''}${x ? `${n ? '; ' : ''}${x} axis point${x > 1 ? 's' : ''}` : ''}`, 't' + t.a]);
    }
    const gi = g => DEFS.groups.findIndex(q => q[0] === g); rows.sort((a, b) => gi(a[0]) - gi(b[0]));
    const dt = []; for (let i = 0; i < PROF.dtcN; i++) { const {a, t} = PROF.dtcCell(i), x = rd(r.data, a, t), y = rd(f.data, a, t); if (x !== y) dt.push([i, x, y]); }
    const sc = DEFS.raw.filter(s => { const a = sb(s, f), b = sb(s, r); return a != null && b != null && rd(f.data, a, s[1]) !== rd(r.data, b, s[1]); });
    return `<h2>Differences</h2><p class="prose">How <b>${esc(f.name)}</b> differs from <b>${esc(r.name)}</b>. "Higher" and "lower" describe the file you are editing.${f.build !== r.build && !PROF.sameAddr ? ' These are different builds, so many unnamed single values may be mismatched pairs rather than real changes.' : ''}</p>
    ${rows.length ? `<h3>Tables and settings</h3><table class="list"><tr><th>Name</th><th>Area</th><th>Change</th><th></th></tr>${rows.map(x => `<tr><td><button class="lnk" data-go="${x[2]}">${esc(x[1])}</button></td><td>${GROUP.get(x[0])[1]}</td><td>${x[3]}</td><td><button data-act="copy" data-id="${x[4]}">${r.isOrig ? 'Revert' : 'Copy into ' + LET[S.act]}</button></td></tr>`).join('')}</table>` : '<p>No named setting or table differs.</p>'}
    ${dt.length ? `<h3>Fault codes</h3><table class="list"><tr><th>Code</th><th>Meaning</th><th>Change</th></tr>${dt.map(x => `<tr><td>${pcode(f, x[0])}</td><td>${esc(pdesc(f, x[0]))}</td><td>${x[1]} → <b>${x[2]}</b>${x[2] === 0 ? ' (switched off)' : x[1] === 0 ? ' (switched on)' : ''}</td></tr>`).join('')}</table>` : ''}
    ${sc.length ? `<h3>Unnamed single values</h3><details><summary>${sc.length} differ</summary>${scTable(sc.slice(0, 400), f, r)}</details>` : ''}
    ${f.build === r.build || PROF.sameAddr ? otherBytes(f, r) : ''}`;
  },
  dtc() {
    const f = F(), r = ref(), q = S.dq.toLowerCase(); let h = '', k = 0;
    for (let i = 0; i < PROF.dtcN; i++) {
      const c = pcode(f, i), d = pdesc(f, i), {a, t} = PROF.dtcCell(i), v = rd(f.data, a, t), w = rd(r.data, a, t); if (c === 'P0000' || q && !`${c} ${d} ${i}`.toLowerCase().includes(q)) continue; k++;
      const tx = (x, cd) => PROF.dtcItems ? x ? '0x' + x.toString(16).toUpperCase().padStart(4, '0') : cd ? 'No flags' : 'Off' : x;
      h += `<tr><td><b>${c}</b></td><td>${esc(d) || '<span class="dim">No description</span>'}</td><td class="num">${i}</td><td class="num">${PROF.dtcItems ? `<label><input type="checkbox" data-dton="${i}" ${v || rd(f.data, a + 2, 'u16') ? 'checked' : ''} aria-label="${c} on"> ${tx(v, rd(f.data, a + 2, 'u16'))}</label>` : `<input data-dtc="${i}" type="number" min="0" max="255" value="${v}" aria-label="Class for ${c}">`}</td><td class="num">${v !== w ? `<b>${tx(w, rd(r.data, a + 2, 'u16'))}</b>` : tx(w, rd(r.data, a + 2, 'u16'))}</td></tr>`;
    }
    return `<h2>Fault codes</h2><div class="prose">${md(PROF.dtcIntro)}</div>${PROF.dtcWarn || ''}
    <div class="bar"><input id="dq" placeholder="Search code or text" aria-label="Search fault codes" value="${esc(S.dq)}"><span class="dim">${k} shown</span></div><table class="list"><tr><th>Code</th><th>Meaning</th><th class="num">${PROF.dtcItems ? 'Record' : 'Path'}</th><th class="num">${PROF.dtcItems ? 'On' : 'Class'}</th><th class="num">Compared</th></tr>${h}</table>${usernote('dtc')}`;
  },
  scal() {
    const f = F(), r = ref(), q = S.sq.trim().toLowerCase().replace(/^0x/, '');
    let l = DEFS.raw.filter(s => { const a = sb(s, f), b = sb(s, r); if (a == null) return false; if (S.sdiff && (b == null || rd(f.data, a, s[1]) === rd(r.data, b, s[1]))) return false; return !q || hex(s[0]).toLowerCase().includes(q) || hex(a).toLowerCase().includes(q) || s[3].toLowerCase().includes(q); });
    return `<h2>All single values</h2><p class="prose">Every single calibration value the code reads that is not part of a table. Most have no known meaning. Search by address or by the function that reads it.</p><div class="bar"><input id="sq" placeholder="Address or function" aria-label="Search values" value="${esc(S.sq)}"><label><input type="checkbox" id="sdiff" ${S.sdiff ? 'checked' : ''}> Only different ones</label><span class="dim">${l.length} found${l.length > 300 ? ', first 300 shown' : ''}</span></div>${scTable(l.slice(0, 300), f, r)}`;
  },
  hex() {
    const f = F(), at = S.hexAt & ~15; let h = '';
    for (let y = 0; y < 32; y++) { const a = at + y * 16; if (a >= f.data.length) break; let c = '', s = ''; for (let x = 0; x < 16; x++) { const p = a + x, v = f.data[p]; c += `<td data-hx="${p}" title="${esc(hexTip(p, f))}" class="${v !== f.orig[p] ? 'c' : hexOwner(p, f) ? 't' : ''}">${v.toString(16).padStart(2, '0')}</td>`; s += v > 31 && v < 127 ? String.fromCharCode(v) : '.'; } h += `<tr><td class="dim">${hex(a)}</td>${c}<td class="dim" style="white-space:pre">${esc(s)}</td></tr>`; }
    return `<h2>Hex</h2><p class="prose">Double-click a byte to change it. Blue bytes belong to a known table or setting: hover to see which. Edited bytes are shaded. ${PROF.cal}</p><div class="bar"><button data-act="hx" data-d="-512">Previous</button><button data-act="hx" data-d="512">Next</button><input type="text" id="hxa" value="${hex(at)}" aria-label="Address"><button data-act="hxgo">Go to address</button></div><div class="scroll"><table class="hex">${h}</table></div>`;
  },
  checksum() {
    const f = F(), l = ck(f);
    return `<h2>Checksum</h2><div class="prose">${md(PROF.ckText)}</div>
    <table class="list"><tr><th>Block</th><th>Range</th><th>Status</th></tr>${l.map(b => `<tr><td>${b.n || ({0: 'Boot', 131072: 'Calibration', 262144: 'Program'}[b.seg] + ' ' + b.kind)}</td><td>${b.r ? b.r.map(x => hex(x[0]) + '–' + hex(x[1] - 1)).join(', ') : hex(b.s) + '–' + hex(b.e)}</td><td>${b.bad ? '<span class="dim">Outside this file</span>' : !b.checked ? `<span class="dim">${esc(b.st || 'Not checked by the ECU')}</span>` : b.ok ? '<span class="good">Correct</span>' : b.soft ? '<span class="warnt">Wrong, but only checked when a tester asks</span>' : '<span class="bad">Wrong</span>'}</td></tr>`).join('') || '<tr><td colspan="3">No checksum blocks found. This may not be a supported file.</td></tr>'}</table><div class="bar"><button class="pri" data-act="fixck" ${ck(f).some(b => b.checked && !b.ok && (!b.r || b.fix)) ? '' : 'disabled'}>Fix now</button><span class="dim">Can be undone.</span></div>`;
  },
  quick() { return quickView(); },
  help() {
    return `<h2>Help and notes</h2><div class="prose"><h3>Editing a table</h3><p>Click or drag to select cells. Type a number to replace them all, or use the toolbar to add, multiply, interpolate or smooth. <kbd>+</kbd> and <kbd>−</kbd> move by one step, with <kbd>Shift</kbd> by ten. <kbd>Ctrl</kbd>+<kbd>C</kbd> and <kbd>Ctrl</kbd>+<kbd>V</kbd> work with Excel. <kbd>Ctrl</kbd>+<kbd>Z</kbd> undoes. Double-click an axis number to change it.</p>
    <h3>Comparing files</h3><p>Open two or more files, pick the one to edit by clicking its name, and choose the other under "Compare with". Only files from the same ECU can be compared. An orange underline is your edit; a blue underline differs from the comparison.</p>
    <h3>How sure are the names?</h3><p>${conf('v')} means the code that uses it was followed. ${conf('p')} means inferred from axes, neighbours or the mappack. Units and percentages marked probable can be off even when the table itself is right.</p>
    ${PROF.help}
    <h3>Before flashing</h3><p>Keep a full read of the original. Change one thing at a time. Nothing edited here has been tested on a car. Anything that adds fuel, spark or rpm needs a wideband, knock monitoring and someone watching.</p></div>${usernote('general')}`;
  },
};
const unknownNote = f => PROFS[f.ecu].unknownNote(f);
function pdesc(f, i) { return DEFS.pc[PROF.dtcCode(f, i)] || ''; }
const sb = (s, f) => { const k = PROFS[f.ecu].builds[f.build]; return k ? s[k[1]] : s[0]; };
function scTable(l, f, r) { return `<table class="list"><tr><th>Address</th><th>Type</th><th class="num">Value</th><th class="num">Compared</th><th>Read by</th></tr>${l.map(s => { const a = sb(s, f), b = sb(s, r), v = rd(f.data, a, s[1]), w = b == null ? null : rd(r.data, b, s[1]); return `<tr><td>${hex(a)}</td><td>${s[1]}</td><td class="num"><input data-sc="${a}" data-t="${s[1]}" value="${v}" aria-label="Value at ${hex(a)}"></td><td class="num">${w == null ? '–' : w !== v ? `<b>${w}</b>` : w}</td><td class="dim">0x${s[3]}</td></tr>`; }).join('')}</table>`; }
function otherBytes(f, r) {
  const own = new Uint8Array(f.data.length); const mk = (a, n) => { if (a != null) own.fill(1, a, a + n); };
  for (const p of PAR) mk(base(p, f), SZ[p.t]); for (const s of DEFS.raw) mk(sb(s, f), SZ[s[1]]); for (let i = 0; i < PROF.dtcN; i++) mk(PROF.dtcCell(i).a, PROF.dtcSize);
  for (const t of TABS) { mk(base(t, f), n2(t) * SZ[t.t]); for (const k of ['x', 'y']) if (t[k] && t[k].a) mk(base(t[k], f), t[k].n * SZ[t[k].t]); }
  const runs = []; let c = null; for (let i = 0; i < Math.min(f.data.length, r.data.length); i++) if (f.data[i] !== r.data[i] && !own[i]) { if (c && i - c[1] < 4) c[1] = i; else runs.push(c = [i, i]); }
  return runs.length ? `<h3>Other bytes</h3><p class="prose">Changed bytes that belong to nothing identified, such as checksum words.</p><details><summary>${runs.length} place${runs.length > 1 ? 's' : ''}</summary><p>${runs.slice(0, 200).map(x => `<button class="lnk" data-act="hxat" data-a="${x[0]}">${hex(x[0])}</button> (${x[1] - x[0] + 1})`).join(', ')}${runs.length > 200 ? ' and more' : ''}</p></details>` : '';
}
let hxMap = {}; function hexOwner(p, f) {
  const k = f.ecu + f.build; if (locked(f)) return; if (!hxMap[k]) { const m = hxMap[k] = new Map(), put = (a, n, x) => { if (a != null) for (let i = 0; i < n; i++) m.set(a + i, x); };
    for (const s of DEFS.raw) put(sb(s, f), SZ[s[1]], 'Unnamed value, ' + s[1]);
    for (const t of TABS) { for (const q of ['x', 'y']) if (t[q] && t[q].a) put(base(t[q], f), t[q].n * SZ[t[q].t], label(t) + ', axis'); } for (const t of TABS) put(base(t, f), n2(t) * SZ[t.t], label(t)); for (const x of PAR) put(base(x, f), SZ[x.t], x.n); for (let i = 0; i < PROF.dtcN; i++) put(PROF.dtcCell(i).a, PROF.dtcSize, 'Fault ' + pcode(f, i)); if (PROF.dtcExtra) put(...PROF.dtcExtra); }
  return hxMap[k].get(p);
}
const hexTip = (p, f) => `${hex(p)}${hexOwner(p, f) ? ': ' + hexOwner(p, f) : ''}${f.data[p] !== f.orig[p] ? ` (was ${f.orig[p].toString(16)})` : ''}`;

/* ---------- quick changes ---------- */
const par = (a, v) => { const p = parBy.get(a); return {a: base(p, F()), t: p.t, v}; };
const tab = (a, fn) => { const t = tabBy.get(a), f = F(); return Array.from({length: n2(t)}, (_, i) => ({a: base(t, f) + i * SZ[t.t], t: t.t, v: fn(rawAt(t, f, i), i, t)})); };
const lim = (a, v) => [par(a, v)];
const qval = q => { const e = $(`#q-${q.id}`); return e ? +e.value : q.inp ? q.inp[1] : 0; };
function qItems(q, v) { return q.f(v).filter(x => x.a != null); }
function quickView() {
  let h = `<h2>Quick changes</h2><p class="prose">One-click versions of the changes found so far, for <b>${esc(F().name)}</b>. Each is a single undo step and nothing is saved until you press Save.</p>`, open = false;
  if (!F().known) h += unknownNote(F());
  for (const q of PROF.quick) {
    if (q.only && q.only !== F().build) continue;
    if (Array.isArray(q)) { if (open) h += '</div>'; h += `<h3>${q[0]}</h3><div class="cards">`; open = true; continue; }
    const its = q.inp ? null : qItems(q); if (its && !its.length) continue; const done = its && its.every(x => rd(F().data, x.a, x.t) === clampRaw(x.v, x.t));
    h += `<div class="card"><h4>${q.n}</h4>${md(q.d)}${q.w ? `<p class="warnt">${q.w}</p>` : ''}<div class="bar">${q.inp ? `<input type="number" id="q-${q.id}" value="${q.inp[1]}" min="${q.inp[2]}" max="${q.inp[3]}" style="width:90px" aria-label="${q.inp[0]}"> ${q.inp[0]}` : ''}<button data-act="quick" data-id="${q.id}" ${done ? 'disabled' : ''}>${done ? 'Already set' : 'Apply'}</button></div></div>`;
  }
  return h + '</div>';
}
function doQuick(id) {
  const q = PROF.quick.find(x => x.id === id), v = qval(q); if (q.inp && !(v >= q.inp[2] && v <= q.inp[3])) return toast(`Enter ${q.inp[2]} to ${q.inp[3]} ${q.inp[0]}.`);
  const n = apply(qItems(q, v), q.n); render(); toast(n ? `${q.n}: ${n} value${n > 1 ? 's' : ''} changed.` : 'Already set.');
}
function copyFromRef(id) {
  const f = F(), r = ref(), o = id[0] === 'p' ? P1(parBy.get(+id.slice(1))) : tabBy.get(+id.slice(1)), it = [];
  const cp = o => { const a = base(o, f), b = base(o, r); if (a != null && b != null) for (let i = 0; i < n2(o); i++) it.push({a: a + i * SZ[o.t], t: o.t, v: rd(r.data, b + i * SZ[o.t], o.t)}); };
  const shd = ['x', 'y'].map(k => o[k]).filter(x => x && x.a && x.sh && !x.ro && base(x, f) != null && base(x, r) != null && tdiff({...x, nx: x.n, ny: 1}, f, r)), oth = TABS.filter(t => t.a !== o.a && [t.x, t.y].some(z => z && shd.some(x => x.a === z.a)));
  if (oth.length && !confirm(`The axis points differ too, and ${oth.length} other table${oth.length > 1 ? 's use' : ' uses'} the same axis. Copying will change how ${oth.length > 1 ? 'they read' : 'it reads'}:\n\n${oth.slice(0, 12).map(label).join('\n')}${oth.length > 12 ? '\n…' : ''}`)) return;
  cp(o); for (const k of ['x', 'y']) if (o[k] && o[k].a && !o[k].ro) cp({...o[k], nx: o[k].n, ny: 1});
  const n = apply(it, `copy ${label(o)}`); render(); toast(`${label(o)}: ${n} value${n === 1 ? '' : 's'} copied.`);
}
