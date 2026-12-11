// Table view, charts, events.
const varOf = x => x && (x.s || DEFS.vars[x.v]);
const axname = x => { const v = varOf(x); return v ? v[0] + (v[1] && v[1] !== 'raw' ? ` (${v[1]})` : '') : x && x.v ? 'RAM ' + x.v : 'Unknown input'; };
const axlist = t => [t.x, t.y].filter(Boolean).map(x => { const v = varOf(x); return v ? v[0] : `<span class="dim">${x.v ? 'RAM ' + x.v : 'unknown'}</span>`; }).join(' × ');
const linAx = (x, f, i) => { const n = rd(f.data, x.L[0], 'u16'), lo = rd(f.data, x.L[0] + 2, x.L[1]), hi = rd(f.data, x.L[0] + 4, x.L[1]); return lo + (hi - lo) * i / Math.max(1, n - 1); };
const axRaw = (x, f, i) => x.L ? linAx(x, f, i) : x.a == null ? i : rd(f.data, base(x, f) + i * SZ[x.t], x.t);
const axPhys = (x, f, i) => { const r = axRaw(x, f, i), v = varOf(x); return v && !S.raw && (x.a != null || x.L) ? r * v[2] + v[3] : r; };
const axTxt = (x, f, i) => { const p = axPhys(x, f, i); return Math.abs(p) >= 100 || Number.isInteger(p) ? fnum(p, 0) : fnum(p, Math.abs(p) < 5 ? 2 : 1); };
const isRpm = x => x && x.v && (DEFS.vars[x.v] || [])[1] === 'rpm';
const scale = t => S.raw ? RAWS : t.z || RAWS;
function orient(t) { // which axis runs across
  if (t.ny <= 1) return {across: t.x, down: null, nc: t.nx, nr: 1, idx: (r, c) => c};
  let xAcross = isRpm(t.x) && !isRpm(t.y); if (S.flip[t.a]) xAcross = !xAcross;
  return xAcross ? {across: t.x, down: t.y, nc: t.nx, nr: t.ny, idx: (r, c) => c * t.ny + r} : {across: t.y, down: t.x, nc: t.ny, nr: t.nx, idx: (r, c) => r * t.ny + c};
}
const T = () => tabBy.get(S.view.id);
function tableView() {
  const t = T(), f = F(), b = base(t, f); if (b == null) return `<h2>${esc(label(t))}</h2><p>This table could not be located in build ${bname(f)}.</p>`;
  const g = GROUP.get(t.g), ax = (x, n) => x ? `<tr><td>${n}</td><td><b>${esc(axname(x))}</b>${varOf(x) && x.v && DEFS.vars[x.v] ? ' ' + conf(DEFS.vars[x.v][4]) : ''}<small>${esc((DEFS.vars[x.v] || [])[5] || (x.s ? '' : x.a || x.L ? 'This input is not identified, so its points are shown raw.' : 'The axis was not found; columns are numbered.'))}</small></td><td>${x.n} points${x.a ? ' at ' + hex(base(x, f)) : x.L ? ', evenly spaced, set at ' + hex(x.L[0]) : ''}${x.ro ? '<small>In program code, so it cannot be edited here.</small>' : x.sh ? '<small>Stored separately; other tables may share it.</small>' : ''}</td></tr>` : '';
  return `<h2>${esc(label(t))}</h2><div class="meta"><span>${hex(b)}</span><span>${t.nx}${t.ny > 1 ? ' × ' + t.ny : ''} ${t.t}</span><button class="lnk" data-go="group:${t.g}">${g[1]}</button>${t.n ? conf(t.c) : ''}${t.z ? `<span>Values in ${t.z[2] === '×' ? 'multiples' : t.z[2]}</span>` : '<span>Values shown raw</span>'}${t.u.length ? `<span>Read by ${t.u.map(u => '0x' + u).join(', ')}</span>` : ''}</div>
  ${f.known ? '' : unknownNote(f)}${t.risk > 1 ? '<div class="note bad"><p><b>A wrong value here can damage the engine or gearbox.</b></p></div>' : ''}${t.unc ? '<div class="note warn"><p>The size of this table is uncertain: it overlaps a neighbour. Check that the numbers look sensible before editing.</p></div>' : ''}
  ${t.note ? `<div class="note ${t.risk === 1 ? 'warn' : ''}">${md(t.note)}</div>` : `<p class="dim prose">${esc(g[2].split('. ')[0])}. This table itself has not been identified.</p>`}${t.auto ? '<div class="note warn"><p>The type and layout of this table were guessed from its header. Check that the numbers look sensible before editing.</p></div>' : ''}${t.st ? '<p class="dim">The ECU takes the nearest step here; it does not blend between points.</p>' : ''}
  <div id="tb"></div><div id="gw"></div><div id="ch"></div>
  <h3>Axes</h3><table class="list">${ax(t.x, t.ny > 1 ? 'First' : 'Input')}${ax(t.y, 'Second')}</table>${usernote(t.a)}`;
}
function afterTable() { toolbar(); drawGrid(); drawChart(); }
function toolbar() {
  if (!$('#tb')) return; const t = T(), on = (a, b) => a === b ? 'class="on"' : '', r = ref();
  $('#tb').innerHTML = `<div class="bar"><span class="grp">${[['val', 'Values'], ['ref', r.isOrig ? 'Original' : 'Other file'], ['dif', 'Difference'], ['pct', 'Difference %']].map(m => `<button data-act="mode" data-m="${m[0]}" ${on(S.mode, m[0])}>${m[1]}</button>`).join('')}</span><button data-act="raw" ${S.raw ? 'class="on"' : ''}>Raw</button><button data-act="heat" ${S.heat ? 'class="on"' : ''}>Colors</button>${t.ny > 1 ? '<button data-act="flip">Swap axes</button>' : ''}${S.files.length > 1 ? `<button data-act="all" ${S.all ? 'class="on"' : ''}>Show every file</button>` : ''}</div>
  <div class="bar"><input type="text" id="op" placeholder="Number" aria-label="Number to apply"><button data-act="op" data-o="set">Set</button><button data-act="op" data-o="add">Add</button><button data-act="op" data-o="mul">Change by %</button><button data-act="interp">Interpolate</button><button data-act="smooth">Smooth</button><button data-act="cref">${r.isOrig ? 'Revert cells' : 'Copy cells from other file'}</button><button data-act="trev">Revert table</button><button data-act="selall">Select all</button></div>`;
}
const heatBg = (k, n) => S.heat ? `background:rgba(var(--${n}),${(k * .5).toFixed(2)})` : '';
function gridHtml(t, f, live) {
  const o = orient(t), s = scale(t), r = live ? ref() : F(), dec = s[3], a = base(t, f); if (a == null) return '<p>Not located in this build.</p>';
  const mode = live ? S.mode : 'val', rb = base(t, r), N = n2(t), v = [], w = [];
  for (let i = 0; i < N; i++) { v.push(toPhys(rawAt(t, f, i), s)); w.push(rb == null ? NaN : toPhys(rawAt(t, r, i), s)); }
  const show = i => mode === 'val' ? v[i] : mode === 'ref' ? w[i] : mode === 'dif' ? v[i] - w[i] : w[i] ? (v[i] - w[i]) / Math.abs(w[i]) * 100 : v[i] ? NaN : 0;
  const all = v.map((_, i) => show(i)).filter(isFinite), lo = Math.min(...all), hi = Math.max(...all), mx = Math.max(Math.abs(lo), Math.abs(hi)) || 1, dm = mode === 'dif' || mode === 'pct';
  const q = S.sel, n = q && norm(q);
  let h = `<div class="scroll" ${live ? 'id="grid" tabindex="0" aria-label="Table values"' : ''}><table class="grid"><thead><tr><th class="cn">${o.down ? `${esc(axname(o.down))} ↓<br>` : ''}${esc(axname(o.across))} →</th>`;
  for (let c = 0; c < o.nc; c++) h += `<th class="${live && o.across && o.across.a && !o.across.ro ? 'ax' : ''}" data-axk="c" data-axi="${c}">${o.across ? axTxt(o.across, f, c) : c}</th>`;
  h += '</tr></thead><tbody>';
  for (let y = 0; y < o.nr; y++) {
    h += `<tr><th class="${live && o.down && o.down.a && !o.down.ro ? 'ax' : ''}" data-axk="r" data-axi="${y}">${o.down ? axTxt(o.down, f, y) : 'Value'}</th>`;
    for (let c = 0; c < o.nc; c++) {
      const i = o.idx(y, c), x = show(i), ed = live && rd(f.orig, a + i * SZ[t.t], t.t) !== rawAt(t, f, i), df = v[i] !== w[i];
      const bg = !isFinite(x) ? '' : dm ? (x ? heatBg(Math.abs(x) / mx, x > 0 ? 'pos' : 'neg') : '') : heatBg(hi > lo ? (x - lo) / (hi - lo) : 0, 'heat');
      h += `<td ${live ? `data-r="${y}" data-c="${c}"` : ''} class="${ed ? 'ed ' : ''}${df ? 'df ' : ''}${live && n && y >= n.r0 && y <= n.r1 && c >= n.c0 && c <= n.c1 ? 'sel' : ''}" style="${bg}"${df && isFinite(w[i]) ? ` title="${live ? 'Compared' : 'Editing'}: ${fnum(w[i], dec)}"` : ''}>${dm && x > 0 ? '+' : ''}${isFinite(x) ? fnum(x, mode === 'pct' ? 1 : dec) : '–'}</td>`;
    }
    h += '</tr>';
  }
  return h + '</tbody></table></div>';
}
function drawGrid() {
  const t = T(), f = F(), r = ref(), gw = $('#gw'); if (!gw) return; const old = $('#grid'), sl = old ? [old.scrollLeft, old.scrollTop] : null;
  const ad = axdiff(t, f, r);
  let h = ad && !r.isOrig ? `<p class="warnt">The axis points differ in ${ad} place${ad > 1 ? 's' : ''} between these files, so cells are compared by position.</p>` : '';
  h += gridHtml(t, f, true) + `<p class="dim" id="selinf">${selInfo()}</p>`;
  if (S.all) S.files.forEach((x, i) => { if (i !== S.act && sameEcu(x, f)) h += `<h3><span class="sw" style="background:var(--s${i % 4})"></span>${LET[i]} ${esc(x.name)}</h3>${gridHtml(t, x, false)}`; });
  gw.innerHTML = h; if (sl) { $('#grid').scrollLeft = sl[0]; $('#grid').scrollTop = sl[1]; }
}
function selInfo() { const c = selCells(); if (!c.length) return 'Click a cell to start. Drag to select several.'; const t = T(), s = scale(t), v = c.map(x => toPhys(rawAt(t, F(), x.i), s)); const u = s[2] ? ' ' + s[2] : ''; return c.length === 1 ? `${hex(base(t, F()) + c[0].i * SZ[t.t])}: ${fnum(v[0], s[3])}${u} (raw ${rawAt(t, F(), c[0].i)})` : `${c.length} cells selected, ${fnum(Math.min(...v), s[3])} to ${fnum(Math.max(...v), s[3])}${u}`; }
const norm = q => ({r0: Math.min(q.r0, q.r1), r1: Math.max(q.r0, q.r1), c0: Math.min(q.c0, q.c1), c1: Math.max(q.c0, q.c1)});
function selCells() { if (!S.sel || S.view.k !== 'table') return []; const n = norm(S.sel), o = orient(T()), l = []; for (let r = n.r0; r <= n.r1; r++) for (let c = n.c0; c <= n.c1; c++) l.push({r, c, i: o.idx(r, c)}); return l; }
function paintSel() { const n = S.sel && norm(S.sel); $$('#grid td').forEach(d => d.classList.toggle('sel', !!n && +d.dataset.r >= n.r0 && +d.dataset.r <= n.r1 && +d.dataset.c >= n.c0 && +d.dataset.c <= n.c1)); const i = $('#selinf'); if (i) i.textContent = selInfo(); }
function after() { header(); nav(); drawGrid(); drawChart(); }
function setCells(fn, lbl) { // fn(phys, cell) -> phys, in the units on screen
  const t = T(), f = F(), s = scale(t), c = selCells(); if (!c.length) return toast('Select some cells first.');
  apply(c.map(x => { const raw = rawAt(t, f, x.i), p = fn(toPhys(raw, s), x); return {a: base(t, f) + x.i * SZ[t.t], t: t.t, v: toRaw(p, s)}; }), `${lbl} in ${label(t)}`); after();
}
const num = s => { s = String(s).trim().replace(',', '.'); return s === '' ? NaN : +s; };
function doOp(k) { const v = num($('#op').value); if (!isFinite(v)) return toast('Type a number first.'); setCells(p => k === 'set' ? v : k === 'add' ? p + v : p * (1 + v / 100), k === 'set' ? 'set' : k === 'add' ? 'add' : 'scale'); }
function interp() {
  const n = S.sel && norm(S.sel); if (!n || n.r0 === n.r1 && n.c0 === n.c1) return toast('Select at least two cells in a line or block.');
  const t = T(), f = F(), o = orient(t), s = scale(t), g = (r, c) => toPhys(rawAt(t, f, o.idx(r, c)), s);
  const q = (x, i, a, b) => { if (a === b) return 0; const p = x ? [a, b, i].map(k => axRaw(x, f, k)) : [a, b, i]; return p[1] === p[0] ? (i - a) / (b - a) : (p[2] - p[0]) / (p[1] - p[0]); };
  const A = g(n.r0, n.c0), B = g(n.r0, n.c1), C = g(n.r1, n.c0), D = g(n.r1, n.c1);
  setCells((p, x) => { const u = q(o.across, x.c, n.c0, n.c1), w = q(o.down, x.r, n.r0, n.r1); return (A * (1 - u) + B * u) * (1 - w) + (C * (1 - u) + D * u) * w; }, 'interpolate');
}
function smooth() {
  const t = T(), f = F(), o = orient(t), s = scale(t), m = []; for (let r = 0; r < o.nr; r++) { m.push([]); for (let c = 0; c < o.nc; c++) m[r].push(toPhys(rawAt(t, f, o.idx(r, c)), s)); }
  setCells((p, x) => { let a = 0, w = 0; for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) { const v = m[x.r + y] && m[x.r + y][x.c + z]; if (v == null) continue; const k = (2 - Math.abs(y)) * (2 - Math.abs(z)); a += v * k; w += k; } return a / w; }, 'smooth');
}
function copyCells() { const t = T(), r = ref(), f = F(); if (base(t, r) == null) return toast('That table was not located in the other file.'); const c = selCells(); if (!c.length) return toast('Select some cells first.'); apply(c.map(x => ({a: base(t, f) + x.i * SZ[t.t], t: t.t, v: rawAt(t, r, x.i)})), `copy cells in ${label(t)}`); after(); }
function revTable() { const t = T(), f = F(), it = []; const cp = o => { const a = base(o, f); for (let i = 0; i < n2(o); i++) it.push({a: a + i * SZ[o.t], t: o.t, v: rd(f.orig, a + i * SZ[o.t], o.t)}); }; cp(t); for (const k of ['x', 'y']) if (t[k] && t[k].a && !t[k].ro) cp({...t[k], nx: t[k].n, ny: 1}); apply(it, `revert ${label(t)}`); after(); }
function stepCells(d) { const t = T(), f = F(); apply(selCells().map(x => ({a: base(t, f) + x.i * SZ[t.t], t: t.t, v: rawAt(t, f, x.i) + d})), `step ${label(t)}`); after(); }
function inline(el, val, commit) {
  const i = document.createElement('input'); i.value = val; el.textContent = ''; el.append(i); i.focus(); let done = false;
  const end = (ok, mv) => { if (done) return; done = true; const v = i.value; if (ok) commit(v, mv); else drawGrid(); if (mv && $('#grid')) $('#grid').focus({preventScroll: true}); };
  i.onkeydown = e => { e.stopPropagation(); if (e.key === 'Enter') { e.preventDefault(); end(true, 'd'); } else if (e.key === 'Tab') { e.preventDefault(); end(true, 'r'); } else if (e.key === 'Escape') { e.preventDefault(); end(false, 'x'); } };
  i.onblur = () => end(true); return i;
}
function startEdit(ch) {
  if (!S.sel) return; if (S.mode !== 'val') { S.mode = 'val'; toolbar(); drawGrid(); }
  const {r1: r, c1: c} = S.sel, td = $(`#grid td[data-r="${r}"][data-c="${c}"]`), t = T(), s = scale(t), multi = selCells().length > 1, cur = fnum(toPhys(rawAt(t, F(), orient(t).idx(r, c)), s), s[3]);
  const i = inline(td, ch ?? cur, (v, mv) => {
    const x = num(v); if (v.trim() === cur || !isFinite(x)) { if (v.trim() && !isFinite(x)) toast('That is not a number.'); drawGrid(); } else setCells(() => x, 'set');
    if (mv && !multi) moveSel(mv === 'd' ? 1 : 0, mv === 'r' ? 1 : 0); });
  if (ch == null) i.select();
}
function moveSel(dr, dc, ext) { const o = orient(T()), q = S.sel || {r0: 0, c0: 0, r1: 0, c1: 0}, r = Math.max(0, Math.min(o.nr - 1, q.r1 + dr)), c = Math.max(0, Math.min(o.nc - 1, q.c1 + dc)); S.sel = ext ? {...q, r1: r, c1: c} : {r0: r, c0: c, r1: r, c1: c}; paintSel(); const e = $(`#grid td[data-r="${r}"][data-c="${c}"]`); if (e) e.scrollIntoView({block: 'nearest', inline: 'nearest'}); drawChart(); }
function editAxis(th) {
  const t = T(), f = F(), o = orient(t), x = th.dataset.axk === 'c' ? o.across : o.down, i = +th.dataset.axi; if (!x || !x.a || x.ro) return;
  const v = !S.raw && varOf(x) || ['', '', 1, 0], cur = axTxt(x, f, i);
  inline(th, cur, s => {
    const p = num(s); if (s.trim() === cur) return drawGrid(); if (!isFinite(p)) { toast('That is not a number.'); return drawGrid(); }
    const raw = clampRaw((p - v[3]) / v[2], x.t), a = i ? axRaw(x, f, i - 1) : -Infinity, b = i < x.n - 1 ? axRaw(x, f, i + 1) : Infinity;
    if (raw <= a || raw >= b) { toast('Axis points must keep rising. Use a number between its neighbours.'); return drawGrid(); }
    const oth = TABS.filter(q => q !== t && [q.x, q.y].some(z => z && z.a === x.a));
    if (oth.length && !confirm(`${oth.length} other table${oth.length > 1 ? 's use' : ' uses'} this axis and will change too:\n\n${oth.slice(0, 12).map(label).join('\n')}${oth.length > 12 ? '\n…' : ''}`)) return drawGrid();
    apply([{a: base(x, f) + i * SZ[x.t], t: x.t, v: raw}], `axis of ${label(t)}`); after();
  }).select();
}

/* ---------- charts ---------- */
let surf = null;
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function drawChart() {
  const t = T(), el = $('#ch'); if (!el) return; const f = F(); surf = null;
  const tabs = t.ny > 1 ? `<div class="bar"><span class="grp">${[['surf', '3D surface'], ['row', 'Across'], ['col', 'Down']].map(x => `<button data-act="chart" data-c="${x[0]}" class="${S.chart === x[0] ? 'on' : ''}">${x[1]}</button>`).join('')}</span><span class="dim">${S.chart === 'surf' ? 'Drag to turn it.' : 'Follows the selected cell.'}</span></div>` : '';
  if (t.ny > 1 && S.chart === 'surf') { el.innerHTML = `<h3>Chart</h3>${tabs}<div class="chart"><div class="lg"><span><span class="sw" style="background:rgb(${css('--heat')})"></span>${esc(f.name)}</span>${ref3() ? `<span><span class="sw" style="background:var(--s1)"></span>${esc(ref().name)} (wireframe)</span>` : ''}</div><canvas role="img" aria-label="3D surface of the table above"></canvas><div class="tip"></div></div>`; draw3d(); }
  else { el.innerHTML = `<h3>Chart</h3>${tabs}<div class="chart">${lineChart(t)}<div class="tip"></div></div>`; }
}
const ref3 = () => { const t = T(), r = ref(); return base(t, r) != null && tdiff(t, F(), r) > 0; };
function lineChart(t) {
  const o = orient(t), s = scale(t), f = F(), r = ref(), q = S.sel || {r1: 0, c1: 0}, down = t.ny > 1 && S.chart === 'col', ax = down ? o.down : o.across, n = down ? o.nr : o.nc, ix = k => down ? o.idx(k, Math.min(q.c1, o.nc - 1)) : o.idx(Math.min(q.r1, o.nr - 1), k);
  const W = 820, H = 300, L = 64, R = 16, TT = 16, B = 46, sr = [[f, 'var(--s0)', f.name]]; if (base(t, r) != null) sr.push([r, 'var(--s1)', r.name]);
  const xs = Array.from({length: n}, (_, k) => ax ? axPhys(ax, f, k) : k), ys = sr.map(z => xs.map((_, k) => toPhys(rawAt(t, z[0], ix(k)), s)));
  let lo = Math.min(...ys.flat()), hi = Math.max(...ys.flat()); if (lo === hi) { lo -= Math.abs(lo) * .1 || 1; hi += Math.abs(hi) * .1 || 1; }
  const x0 = xs[0], x1 = xs[n - 1] === x0 ? x0 + 1 : xs[n - 1], X = v => L + (v - x0) / (x1 - x0) * (W - L - R), Y = v => H - B - (v - lo) / (hi - lo) * (H - B - TT);
  let g = ''; for (let k = 0; k <= 4; k++) { const v = lo + (hi - lo) * k / 4; g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${L - 8}" y="${Y(v) + 4}" text-anchor="end">${fnum(v, hi - lo < 1 ? 3 : hi - lo < 20 ? 1 : 0)}</text>`; }
  let last = -99; xs.forEach((v, k) => { const p = X(v); if (p - last > 46) { g += `<text x="${p}" y="${H - B + 18}" text-anchor="middle">${ax ? axTxt(ax, f, k) : k}</text>`; last = p; } });
  const ln = ys.map((l, k) => `<polyline fill="none" stroke="${sr[k][1]}" stroke-width="2" ${k ? 'stroke-dasharray="5 4"' : ''} points="${l.map((v, j) => X(xs[j]) + ',' + Y(v)).join(' ')}"/>`).reverse().join('');
  surf = {line: true, xs: xs.map(X), tip: xs.map((v, j) => `${ax ? axTxt(ax, f, j) : j}\n` + ys.map((l, k) => `${k ? 'Compared' : 'This file'}: ${fnum(l[j], s[3])}`).join('\n')), W};
  const oth = down ? o.across : o.down, at = t.ny > 1 ? ` at ${esc(axname(oth))} ${axTxt(oth, f, down ? Math.min(q.c1, o.nc - 1) : Math.min(q.r1, o.nr - 1))}` : '';
  return `<div class="lg">${sr.map(z => `<span><span class="sw" style="background:${z[1]}"></span>${esc(z[2])}</span>`).join('')}<span>${s[2] ? 'Values in ' + s[2] : 'Raw values'}${at}</span></div><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Line chart of the table above" font-size="12" fill="var(--ink2)">${g}${ln}<line id="xh" y1="${TT}" y2="${H - B}" stroke="var(--ink2)" visibility="hidden"/><text x="${(L + W - R) / 2}" y="${H - 6}" text-anchor="middle">${esc(ax ? axname(ax) : '')}</text></svg>`;
}
function draw3d() {
  const cv = $('#ch canvas'); if (!cv) return; const t = T(), f = F(), r = ref(), o = orient(t), s = scale(t), dpr = devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight; cv.width = W * dpr; cv.height = H * dpr; const c = cv.getContext('2d'); c.scale(dpr, dpr);
  const get = z => Array.from({length: o.nr}, (_, y) => Array.from({length: o.nc}, (_, x) => toPhys(rawAt(t, z, o.idx(y, x)), s))), A = get(f), B = ref3() ? get(r) : null, fl = [...A.flat(), ...(B ? B.flat() : [])];
  let lo = Math.min(...fl), hi = Math.max(...fl); if (hi === lo) hi = lo + 1;
  const [az, el] = S.rot, ca = Math.cos(az), sa = Math.sin(az), ce = Math.cos(el), se = Math.sin(el), k = Math.min(W * .55, H * .7);
  const P = (u, v, z) => { const x = u - .5, y = v - .5, h = (z - lo) / (hi - lo) * .55 - .27, X = x * ca - y * sa, Yd = x * sa + y * ca; return [W / 2 + X * k, H / 2 - (h * ce - Yd * se) * k * .85 - 6, Yd * ce + h * se]; };
  const U = x => o.nc > 1 ? x / (o.nc - 1) : 0, V = y => o.nr > 1 ? y / (o.nr - 1) : 0, hc = css('--heat').split(',').map(Number), bg = css('--pane'), dark = bg === '#191919', q = S.sel && norm(S.sel);
  const g = css('--line'), ink = css('--ink2'); c.font = '12px system-ui'; c.lineWidth = 1; c.strokeStyle = g; c.beginPath(); for (const [a, b] of [[[0, 0], [1, 0]], [[1, 0], [1, 1]], [[1, 1], [0, 1]], [[0, 1], [0, 0]]]) { const p = P(...a, lo), z = P(...b, lo); c.moveTo(p[0], p[1]); c.lineTo(z[0], z[1]); } c.stroke();
  const quads = []; for (let y = 0; y < o.nr - 1; y++) for (let x = 0; x < o.nc - 1; x++) { const pts = [[y, x], [y, x + 1], [y + 1, x + 1], [y + 1, x]], pp = pts.map(([a, b]) => P(U(b), V(a), A[a][b])); quads.push({pp, d: pp.reduce((a, b) => a + b[2], 0), m: pts.reduce((a, b) => a + A[b[0]][b[1]], 0) / 4, sel: q && y >= q.r0 && y < Math.max(q.r1, q.r0 + 1) && x >= q.c0 && x < Math.max(q.c1, q.c0 + 1)}); }
  quads.sort((a, b) => b.d - a.d);
  const path = p => { c.beginPath(); p.forEach((z, i) => i ? c.lineTo(z[0], z[1]) : c.moveTo(z[0], z[1])); };
  for (const z of quads) { const u = (z.m - lo) / (hi - lo), mix = .18 + .75 * u, b0 = dark ? [25, 25, 25] : [255, 255, 255]; c.fillStyle = `rgb(${hc.map((v, i) => Math.round(b0[i] + (v * (dark ? 1 : .8) - b0[i]) * mix))})`; path(z.pp); c.closePath(); c.fill(); c.strokeStyle = z.sel ? css('--ink') : bg; c.lineWidth = z.sel ? 2 : 1; c.stroke(); }
  if (B) { c.strokeStyle = css('--s1'); c.lineWidth = 1.5; for (let y = 0; y < o.nr; y++) { path(B[y].map((v, x) => P(U(x), V(y), v))); c.stroke(); } for (let x = 0; x < o.nc; x++) { path(B.map((l, y) => P(U(x), V(y), l[x]))); c.stroke(); } }
  c.fillStyle = ink; c.textAlign = 'center'; const lb = (x, u, v, i) => { const p = P(u, v, lo); c.fillText(x ? axTxt(x, f, i) : i, p[0], p[1] + 16); }; const mid = (x, u, v) => { const p = P(u, v, lo); c.fillText(axname(x), p[0], p[1] + 30); };
  const ev = ca > 0 ? 0 : 1, eh = sa > 0 ? 1 : 0, fv = (P(0, 0, lo)[1] + P(1, 0, lo)[1]) > (P(0, 1, lo)[1] + P(1, 1, lo)[1]) ? 0 : 1, fu = (P(0, 0, lo)[1] + P(0, 1, lo)[1]) > (P(1, 0, lo)[1] + P(1, 1, lo)[1]) ? 0 : 1;
  if (o.across) { lb(o.across, .04, fv, 0); lb(o.across, .96, fv, o.nc - 1); mid(o.across, .5, fv); } if (o.down) { lb(o.down, fu, .04, 0); lb(o.down, fu, .96, o.nr - 1); mid(o.down, fu, .5); }
  c.textAlign = 'left'; c.fillText(`${fnum(lo, s[3])} to ${fnum(hi, s[3])} ${s[2]}`, 6, 16);
  const pts = []; for (let y = 0; y < o.nr; y++) for (let x = 0; x < o.nc; x++) { const p = P(U(x), V(y), A[y][x]); pts.push([p[0], p[1], p[2], `${axname(o.across)}: ${axTxt(o.across, f, x)}\n${axname(o.down)}: ${axTxt(o.down, f, y)}\nThis file: ${fnum(A[y][x], s[3])} ${s[2]}${B ? `\nCompared: ${fnum(B[y][x], s[3])} ${s[2]}` : ''}`]); }
  surf = {pts};
}

/* ---------- events ---------- */
const typing = e => /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName);
const ACT = {
  open: () => $('#fi').click(), pick: d => { const was = F(); S.act = +d.i; S.sel = null; if (S.ref === 'orig' && was && !sameEcu(was, F())) S.autoref = true; if (S.ref === S.act || S.ref !== 'orig' && !sameEcu(S.files[S.ref], F())) { S.ref = 'orig'; S.autoref = true; } render(); saveSoon(); }, close: d => closeFile(+d.i),
  undo: () => step(S.undo, S.redo, 'o'), redo: () => step(S.redo, S.undo, 'c'), save: saveDlg, dosave: doSave, dlgx: () => $('#dlg').close(),
  theme: () => { const dk = css('--bg') === '#111'; document.documentElement.dataset.theme = dk ? 'light' : 'dark'; ls.set('kn:theme', dk ? 'light' : 'dark'); if (S.view.k === 'table' && F()) drawChart(); },
  mode: d => { S.mode = d.m; toolbar(); drawGrid(); }, raw: () => { S.raw = !S.raw; afterTable(); }, heat: () => { S.heat = !S.heat; toolbar(); drawGrid(); }, flip: () => { const a = S.view.id; S.flip[a] = !S.flip[a]; S.sel = null; afterTable(); }, all: () => { S.all = !S.all; toolbar(); drawGrid(); },
  op: d => doOp(d.o), interp, smooth, cref: copyCells, trev: revTable, selall: () => { const o = orient(T()); S.sel = {r0: 0, c0: 0, r1: o.nr - 1, c1: o.nc - 1}; paintSel(); }, chart: d => { S.chart = d.c; drawChart(); },
  quick: d => doQuick(d.id), copy: d => copyFromRef(d.id), prev: d => { const p = parBy.get(+d.a), f = F(), a = base(p, f); apply([{a, t: p.t, v: rd(f.orig, a, p.t)}], 'revert ' + p.n); render(); },
  hx: d => { S.hexAt = Math.max(0, Math.min(F().data.length - 512, S.hexAt + +d.d)); body(); }, hxgo: () => { const v = parseInt($('#hxa').value.replace(/^0x/i, ''), 16); if (isFinite(v)) { S.hexAt = Math.max(0, Math.min(F().data.length - 16, v >= BASE ? v - BASE : v)); body(); } }, hxat: d => { S.hexAt = +d.a; go('hex'); },
  fixck: () => { const f = F(), c = f.data.slice(), x = PROF.fix(c); apply(x.map(b => ({a: b.at, t: b.t || 'u32', v: rd(c, b.at, b.t || 'u32')})), 'fix checksum'); render(); toast(ckBad(f) ? 'Some blocks are still wrong.' : 'Checksum fixed.'); },
};
document.addEventListener('click', e => { const g = e.target.closest('[data-go]'), a = e.target.closest('[data-act]'); if (g) { if (g.classList.contains('gr') && S.view.k === 'group' && 'group:' + S.view.id === g.dataset.go) { S.open[S.view.id] = 0; S.view = {k: 'home'}; return render(); } go(g.dataset.go); } else if (a && !a.disabled) ACT[a.dataset.act](a.dataset); });
let dragSel = false;
document.addEventListener('mousedown', e => { const td = e.target.closest('#grid td'); if (!td || e.target.tagName === 'INPUT' || e.button) return; const r = +td.dataset.r, c = +td.dataset.c; if (document.activeElement && document.activeElement.closest && document.activeElement.closest('#grid td,#grid th')) document.activeElement.blur(); S.sel = e.shiftKey && S.sel ? {...S.sel, r1: r, c1: c} : {r0: r, c0: c, r1: r, c1: c}; dragSel = true; paintSel(); $('#grid').focus({preventScroll: true}); e.preventDefault(); });
document.addEventListener('mouseover', e => { if (!dragSel) return; const td = e.target.closest('#grid td'); if (td) { S.sel = {...S.sel, r1: +td.dataset.r, c1: +td.dataset.c}; paintSel(); } });
document.addEventListener('mouseup', () => { if (dragSel) { dragSel = false; drawChart(); } });
document.addEventListener('dblclick', e => {
  const th = e.target.closest('#grid th.ax'), td = e.target.closest('#grid td'), hx = e.target.closest('[data-hx]');
  if (e.target.tagName === 'INPUT') return; if (th) editAxis(th); else if (td) startEdit();
  else if (hx) { const a = +hx.dataset.hx, v = prompt(`New byte at ${hex(a)} (hex)`, F().data[a].toString(16).padStart(2, '0')); if (v && /^[0-9a-f]{1,2}$/i.test(v.trim())) { apply([{a, t: 'u8', v: parseInt(v, 16)}], 'byte at ' + hex(a)); render(); } else if (v) toast('Enter two hex digits.'); }
});
document.addEventListener('keydown', e => {
  if ($('#dlg').open) return;
  const ctl = e.ctrlKey || e.metaKey, k = e.key.toLowerCase();
  if (ctl && k === 's' && F()) { e.preventDefault(); return saveDlg(); }
  if (typing(e)) { if (e.key === 'Enter') { if (e.target.id === 'op') doOp('set'); else if (e.target.id === 'hxa') ACT.hxgo(); else if (e.target.matches('[data-par],[data-sc],[data-dtc]')) e.target.blur(); } return; }
  if (ctl && k === 'z') { e.preventDefault(); return e.shiftKey ? ACT.redo() : ACT.undo(); } if (ctl && k === 'y') { e.preventDefault(); return ACT.redo(); }
  if (S.view.k !== 'table' || !F() || !$('#grid') || e.target.closest('button,summary,a')) return; if (ctl && k === 'a') { e.preventDefault(); return ACT.selall(); } if (ctl || e.altKey) return;
  const mv = {ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1]}[e.key];
  if (mv && document.activeElement === $('#grid')) { e.preventDefault(); return moveSel(...mv, e.shiftKey); }
  if (!S.sel || document.activeElement !== $('#grid')) return;
  if (e.key === '+' || e.key === '=') { e.preventDefault(); stepCells(e.shiftKey && e.code !== 'NumpadAdd' && e.key !== '+' ? 10 : e.shiftKey && e.code === 'Equal' ? 10 : 1); $('#grid').focus({preventScroll: true}); }
  else if (e.key === '_' || e.key === '-' ) { e.preventDefault(); stepCells(e.shiftKey ? -10 : -1); $('#grid').focus({preventScroll: true}); }
  else if (/^[0-9.]$/.test(e.key)) { e.preventDefault(); startEdit(e.key); } else if (e.key === 'Enter' || e.key === 'F2') { e.preventDefault(); startEdit(); }
  else if (e.key === 'Escape') { S.sel = null; paintSel(); }
});
document.addEventListener('copy', e => { if (typing(e) || S.view.k !== 'table' || !S.sel || !F() || String(getSelection())) return; const n = norm(S.sel), t = T(), o = orient(t), s = scale(t), l = []; for (let r = n.r0; r <= n.r1; r++) { const q = []; for (let c = n.c0; c <= n.c1; c++) q.push(fnum(toPhys(rawAt(t, F(), o.idx(r, c)), s), s[3] ? s[3] + 2 : 0)); l.push(q.join('\t')); } e.clipboardData.setData('text/plain', l.join('\n')); e.preventDefault(); toast('Copied.'); });
document.addEventListener('paste', e => {
  if (typing(e) || S.view.k !== 'table' || !S.sel || !F()) return; const m = e.clipboardData.getData('text/plain').replace(/\r/g, '').replace(/\n$/, '').split('\n').map(l => l.split('\t').map(num)); e.preventDefault();
  if (m.flat().some(v => !isFinite(v))) return toast('The clipboard has something other than numbers.');
  const t = T(), f = F(), o = orient(t), s = scale(t), n = norm(S.sel), one = m.length === 1 && m[0].length === 1, it = []; if (one) return setCells(() => m[0][0], 'paste');
  m.forEach((l, y) => l.forEach((v, x) => { const r = n.r0 + y, c = n.c0 + x; if (r < o.nr && c < o.nc) it.push({a: base(t, f) + o.idx(r, c) * SZ[t.t], t: t.t, v: toRaw(v, s)}); })); apply(it, `paste into ${label(t)}`); after();
});
document.addEventListener('change', e => {
  const d = e.target.dataset, el = e.target, f = F();
  if (el.id === 'fi') { addFiles([...el.files]); el.value = ''; } else if (el.id === 'refsel') { S.ref = el.value === 'orig' ? 'orig' : +el.value; render(); saveSoon(); }
  else if (el.id === 'filt') { S.filt = el.value; nav(); } else if (el.id === 'sdiff') { S.sdiff = el.checked; body(); }
  else if (d.par) { const p = parBy.get(+d.par), v = num(el.value); if (!isFinite(v)) toast('That is not a number.'); else apply([{a: base(p, f), t: p.t, v: toRaw(v, p.z)}], p.n); render(); }
  else if (d.sc) { const v = num(el.value); if (isFinite(v)) apply([{a: +d.sc, t: d.t, v}], 'value at ' + hex(+d.sc)); else toast('That is not a number.'); render(); }
  else if (d.dton) { apply(PROF.dtcItems(f, +d.dton, el.checked), `${el.checked ? 'switch on' : 'switch off'} fault ${pcode(f, +d.dton)}`); render(); }
  else if (d.dtc) { const v = num(el.value); if (isFinite(v)) apply([{...PROF.dtcCell(+d.dtc), v}], 'fault class ' + pcode(f, +d.dtc)); render(); }
});
document.addEventListener('input', e => { const el = e.target; if (el.dataset.note) ls.set(el.dataset.note, el.value); else if (el.id === 'q') { S.q = el.value; nav(); } else if (el.id === 'sq' || el.id === 'dq') { S[el.id] = el.value; const p = el.selectionStart; body(); const n = $('#' + el.id); n.focus(); n.setSelectionRange(p, p); } });
for (const n of ['dragover', 'dragleave', 'drop']) document.addEventListener(n, e => { e.preventDefault(); document.body.classList.toggle('drag', n === 'dragover'); if (n === 'drop' && e.dataTransfer.files.length) addFiles([...e.dataTransfer.files]); });
let rotD = null; document.addEventListener('pointerdown', e => { if (e.target.matches && e.target.matches('#ch canvas')) { rotD = [e.clientX, e.clientY, ...S.rot]; e.target.setPointerCapture(e.pointerId); } });
document.addEventListener('pointerup', () => rotD = null);
document.addEventListener('pointermove', e => {
  if (rotD) { S.rot = [rotD[2] - (e.clientX - rotD[0]) * .01, Math.max(.1, Math.min(1.4, rotD[3] + (e.clientY - rotD[1]) * .01))]; return draw3d(); }
  const ch = e.target.closest && e.target.closest('.chart'), tip = $('.chart .tip'); if (!tip) return; if (!ch || !surf) { tip.style.display = 'none'; const x = $('#xh'); if (x) x.setAttribute('visibility', 'hidden'); return; }
  const b = ch.getBoundingClientRect(); let tx;
  if (surf.line) { const sv = $('svg', ch).getBoundingClientRect(), x = (e.clientX - sv.left) / sv.width * surf.W; let m = 0; surf.xs.forEach((v, i) => { if (Math.abs(v - x) < Math.abs(surf.xs[m] - x)) m = i; }); tx = surf.tip[m]; const l = $('#xh'); l.setAttribute('x1', surf.xs[m]); l.setAttribute('x2', surf.xs[m]); l.setAttribute('visibility', 'visible'); }
  else { const cv = $('canvas', ch).getBoundingClientRect(), x = e.clientX - cv.left, y = e.clientY - cv.top; let bd = 400, m; for (const p of surf.pts) { const d = (p[0] - x) ** 2 + (p[1] - y) ** 2 + p[2] * 60; if (d < bd) { bd = d; m = p; } } tx = m && m[3]; }
  tip.style.display = tx ? 'block' : 'none'; if (tx) { tip.textContent = tx; tip.style.left = Math.min(e.clientX - b.left + 14, b.width - 190) + 'px'; tip.style.top = e.clientY - b.top + 14 + 'px'; }
});
addEventListener('resize', () => { if (S.view.k === 'table' && F() && surf && surf.pts) draw3d(); });
const th0 = ls.get('kn:theme'); if (th0) document.documentElement.dataset.theme = th0;
render(); if (!/notest/.test(location.hash)) restore();
