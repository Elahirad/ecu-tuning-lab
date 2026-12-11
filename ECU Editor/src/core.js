// Pure logic, no DOM: the ECU registry, reading and writing values, and the Bosch ME17 checksum helpers.
const SZ = {u8: 1, s8: 1, u16: 2, s16: 2, u32: 4};
const LIM = {u8: [0, 255], s8: [-128, 127], u16: [0, 65535], s16: [-32768, 32767], u32: [0, 4294967295]};
const hex = (a, n = 5) => '0x' + (a >>> 0).toString(16).toUpperCase().padStart(n, '0');
let BE = false; // byte order of the active ECU
function rd(d, a, t) {
  if (a + SZ[t] > d.length) return 0;
  if (BE) switch (t) {
    case 'u16': return d[a] << 8 | d[a + 1];
    case 's16': return (d[a] << 8 | d[a + 1]) << 16 >> 16;
    case 'u32': return (d[a] << 24 | d[a + 1] << 16 | d[a + 2] << 8 | d[a + 3]) >>> 0;
  }
  switch (t) {
    case 'u8': return d[a];
    case 's8': return d[a] << 24 >> 24;
    case 'u16': return d[a] | d[a + 1] << 8;
    case 's16': return (d[a] | d[a + 1] << 8) << 16 >> 16;
  }
  return (d[a] | d[a + 1] << 8 | d[a + 2] << 16 | d[a + 3] << 24) >>> 0;
}
function wr(d, a, t, v) { const n = SZ[t]; for (let i = 0; i < n; i++) d[a + i] = v >>> 8 * (BE ? n - 1 - i : i) & 255; }
const clampRaw = (v, t) => Math.max(LIM[t][0], Math.min(LIM[t][1], Math.round(v)));
// s = [factor, offset, unit, decimals]
const toPhys = (r, s) => r * s[0] + s[1];
const toRaw = (p, s) => (p - s[1]) / s[0];

/* ---------- ECU registry: each ecus/<id>/profile.js calls ECU({...}) once. See ADDING_AN_ECU.md ---------- */
const PROFS = {};
function ECU(p) {
  const D = ALLDEFS[p.id]; if (!D) throw Error('ECU ' + p.id + ' has no defs.json');
  for (const k of ['groups', 'tabs', 'par', 'raw']) D[k] = D[k] || []; for (const k of ['vars', 'pc']) D[k] = D[k] || {};
  for (const t of D.tabs) t.u = t.u || [];
  PROFS[p.id] = {be: false, notes: 'kn:' + p.id + ':', builds: {}, lockUnknown: true, fallback: false, sameAddr: true, plainLabels: false, cal: '', home: '', help: '',
    detect: () => null, blocks: () => [], fix: () => [], ckText: '', ckNote: '', findings: [], quick: [],
    bname: f => f.known ? p.name : p.name + ', unsupported version',
    unknownNote: f => `<div class="note bad"><p><b>${esc(f.name)} is a ${p.name} file, but not a version this editor knows.</b> Its addresses may be different.</p></div>`,
    check: () => [], dtcN: 0, dtcSize: 1, dtcIntro: '', ...p};
}
// which ECU and build a file is; the fallback profile takes files nobody recognises
function identify(data, orig) {
  for (const p of Object.values(PROFS)) { const r = p.detect(data, orig); if (r) return {ecu: p.id, build: r.build, known: r.known !== false}; }
  const p = Object.values(PROFS).find(p => p.fallback); return p ? {ecu: p.id, build: p.fallback, known: false} : null;
}

/* ---------- checksum (port of re/checksum.py) ---------- */
const CRCT = (() => { const t = new Uint32Array(256); for (let i = 0; i < 256; i++) { let c = i; for (let k = 0; k < 8; k++) c = c & 1 ? c >>> 1 ^ 0xEDB88320 : c >>> 1; t[i] = c >>> 0; } return t; })();
const SEED = 0xFADECAFE, MAGIC = 0xCAFEAFFE, SEGS = [0x00000, 0x20000, 0x40000], BASE = 0x80000000;
// returns the raw register (not inverted)
function crcReg(d, s, e, reg = SEED) { for (let i = s; i < e; i++) reg = reg >>> 8 ^ CRCT[(reg ^ d[i]) & 255]; return reg >>> 0; }
const crcBlk = (d, s, e) => ~crcReg(d, s, e) >>> 0;
// 32-bit word that takes the register from `reg` to a final CRC of `target`
function forceWord(reg, target) {
  const f = w => { let r = reg; for (let i = 0; i < 4; i++) r = r >>> 8 ^ CRCT[(r ^ w >>> 8 * i) & 255]; return ~r >>> 0; };
  const c0 = f(0), cols = []; for (let i = 0; i < 32; i++) cols.push((f(1 << i) ^ c0) >>> 0);
  const rhs = (target ^ c0) >>> 0, rows = [];
  for (let b = 0; b < 32; b++) { let m = 0; for (let i = 0; i < 32; i++) if (cols[i] >>> b & 1) m |= 1 << i; rows.push([m >>> 0, rhs >>> b & 1]); }
  let x = 0, r = 0; const piv = [];
  for (let c = 0; c < 32; c++) {
    let k = r; while (k < 32 && !(rows[k][0] >>> c & 1)) k++;
    if (k === 32) continue;
    [rows[r], rows[k]] = [rows[k], rows[r]];
    for (let j = 0; j < 32; j++) if (j !== r && rows[j][0] >>> c & 1) { rows[j][0] = (rows[j][0] ^ rows[r][0]) >>> 0; rows[j][1] ^= rows[r][1]; }
    piv.push([c, r++]);
  }
  for (const [c, k] of piv) if (rows[k][1]) x |= 1 << c;
  x >>>= 0; if (f(x) !== target) throw Error('checksum word could not be solved');
  return x;
}
function blocks(d) {
  const out = [];
  for (const seg of SEGS) {
    if (seg + 0x50 > d.length) continue;
    const ds = [];
    for (let o = seg + 0x30; o + 0x18 <= d.length; o += 0x20) {
      if (rd(d, o + 16, 'u32') !== SEED || rd(d, o + 20, 'u32') !== MAGIC) break;
      ds.push({kind: 'data', seg, type: rd(d, o + 4, 'u32'), s: rd(d, o + 8, 'u32') - BASE, e: rd(d, o + 12, 'u32') - BASE});
    }
    if (!ds.length) continue;
    out.push({kind: 'header', seg, s: seg, e: seg + 0x33, checked: true, ok: crcBlk(d, seg, seg + 0x34) === MAGIC});
    for (const b of ds) {
      const inside = b.s >= 0 && b.e > b.s + 8 && b.e < d.length;
      b.checked = !(b.type & 0x40000) && inside; b.bad = !inside;
      b.ok = b.checked ? crcBlk(d, b.s, b.e + 1) === MAGIC : null;
      out.push(b);
    }
  }
  return out;
}
// Fixes in place. Headers first: the data ranges may contain their own header.
function fixChecksums(d) {
  const done = [];
  for (let pass = 0; pass < 3; pass++) for (const kind of ['header', 'data']) for (const b of blocks(d)) if (b.kind === kind && b.checked && !b.ok) {
    const at = b.e - 3, w = forceWord(crcReg(d, b.s, at), MAGIC);
    wr(d, at, 'u32', w); done.push({...b, at, w});
  }
  return done;
}

/* ---------- Intel HEX ---------- */
const isHex = d => d[0] === 0x3A && /^:[0-9A-Fa-f]{10}/.test(String.fromCharCode(...d.slice(0, 11)));
// data records of a HEX file: {at: text offset of the data digits, a: address, n: bytes}. Throws on a damaged file.
function hexRecs(src) {
  const nib = c => c >= 48 && c <= 57 ? c - 48 : c >= 65 && c <= 70 ? c - 55 : c >= 97 && c <= 102 ? c - 87 : NaN, by = p => nib(src[p]) << 4 | nib(src[p + 1]), out = [];
  let hi = 0;
  for (let p = 0, line = 1; p < src.length; line++) {
    let e = src.indexOf(10, p); if (e < 0) e = src.length;
    if (src[p] === 0x3A) {
      const n = by(p + 1), type = by(p + 7); let sum = 0;
      if (p + 11 + 2 * n > e) throw Error('line ' + line + ' is cut short');
      for (let i = 0; i < n + 5; i++) { const c = p + 1 + 2 * i; if (Number.isNaN(nib(src[c])) || Number.isNaN(nib(src[c + 1]))) throw Error('line ' + line + ' is not HEX'); sum += by(c); }
      if (sum & 255) throw Error('line ' + line + ' has a wrong checksum');
      if (type === 4) hi = (by(p + 9) << 8 | by(p + 11)) * 65536; else if (type === 2) hi = (by(p + 9) << 8 | by(p + 11)) * 16;
      else if (type === 0) out.push({at: p + 9, a: hi + (by(p + 3) << 8 | by(p + 5)), n});
    }
    p = e + 1;
  }
  return out;
}
function hexRead(src) { // flash image; bytes the file does not hold are FF. Records above 16 MB (option bytes) are kept in the text but not shown.
  const l = hexRecs(src).filter(r => r.a + r.n <= 1 << 24), size = l.reduce((m, r) => Math.max(m, r.a + r.n), 0), d = new Uint8Array(size).fill(255);
  for (const r of l) for (let i = 0; i < r.n; i++) d[r.a + i] = parseInt(String.fromCharCode(src[r.at + 2 * i], src[r.at + 2 * i + 1]), 16);
  return d;
}
function hexWrite(src, d) { // the same file with changed bytes replaced; every other character stays as it was
  const out = src.slice(), was = hexRead(src), held = new Uint8Array(d.length), H = '0123456789ABCDEF', h = '0123456789abcdef';
  const put = (p, v, s) => { out[p] = s.charCodeAt(v >> 4); out[p + 1] = s.charCodeAt(v & 15); };
  for (const r of hexRecs(src)) {
    if (r.a + r.n > d.length) continue;
    held.fill(1, r.a, r.a + r.n); let dl = 0;
    const low = src.slice(r.at, r.at + 2 * r.n + 2).some(c => c >= 97);
    for (let i = 0; i < r.n; i++) if (d[r.a + i] !== was[r.a + i]) { put(r.at + 2 * i, d[r.a + i], low ? h : H); dl += d[r.a + i] - was[r.a + i]; }
    if (dl) { const c = r.at + 2 * r.n; put(c, parseInt(String.fromCharCode(src[c], src[c + 1]), 16) - dl & 255, low ? h : H); }
  }
  for (let i = 0; i < d.length; i++) if (d[i] !== was[i] && !held[i]) throw Error('the original HEX file has no data at ' + hex(i));
  return out;
}

/* ---------- build detection ---------- */
function findAscii(d, s, lo = 0, hi = d.length) {
  outer: for (let i = lo; i < Math.min(hi, d.length) - s.length; i++) { for (let k = 0; k < s.length; k++) if (d[i + k] !== s.charCodeAt(k)) continue outer; return i; }
  return -1;
}
