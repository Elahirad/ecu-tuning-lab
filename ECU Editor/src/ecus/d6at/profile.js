// order: 30
// D6AT (Dena automatic) gearbox computer: checksums, version detection, safety check, findings and quick changes.
const D6_CAL = [0x108000, 0x13FE60, 0x100244], D6_PROG = [0x20180, 0xFFC70, 0x20144], D6_BOOT = [0x10054, 0x1FF00, 0x10044];
const be32 = (d, a) => (d[a] << 24 | d[a + 1] << 16 | d[a + 2] << 8 | d[a + 3]) >>> 0;
const crc32 = (d, s, e) => ~crcReg(d, s, e, 0xFFFFFFFF) >>> 0;
const D6_SHIFT = 0x10B4CE, D6_LIMIT = 0x10BDB2; // 5 downshift maps (2>1 … 6>5) then 5 upshift maps, 7 modes × 16 pedal points, km/h × 128
const d6name = g => [`${g + 2}>${g + 1}`, `${g + 1}>${g + 2}`];
// shift speeds of one mode, in km/h: d6row(file, data, 0..9, mode)
const d6row = (f, d, s, m) => { const t = ALLDEFS.d6at.tabs.find(t => t.a === D6_SHIFT + 0xE0 * s), b = base(t, f); return Array.from({length: 16}, (_, c) => (d[b + 32 * m + 2 * c] << 8 | d[b + 32 * m + 2 * c + 1]) / 128); };
function d6check(f) { // only rows that were edited are judged
  const out = [], lp = base(ALLDEFS.d6at.par.find(p => p.a === D6_LIMIT), f);
  for (let m = 0; m < 7; m++) for (let g = 0; g < 5; g++) {
    const row = [g, g + 5].map(s => d6row(f, f.data, s, m)), ed = [g, g + 5].map((s, k) => d6row(f, f.orig, s, m).some((v, c) => v !== row[k][c]));
    if (!ed[0] && !ed[1]) continue;
    const max = (f.data[lp + 2 * g] << 8 | f.data[lp + 2 * g + 1]) / 128, nm = d6name(g);
    for (const k of [0, 1]) if (ed[k]) {
      if (row[k].some((v, c) => c && v < row[k][c - 1])) out.push(`${nm[k]}, mode ${m}: the speed falls as the pedal goes down further.`);
      if (Math.max(...row[k]) > max) out.push(`${nm[k]}, mode ${m}: ${Math.max(...row[k]).toFixed(1)} km/h is above the overspeed limit of ${max.toFixed(1)}.`);
    }
    const gap = Math.min(...row[1].map((v, c) => v - row[0][c])); if (gap < 2) out.push(`${nm[1]} and ${nm[0]}, mode ${m}: only ${gap.toFixed(1)} km/h apart. The gearbox would hunt.`);
  }
  return out;
}
function d6sport(pct) { // later part-throttle upshifts in mode 0; the first two pedal points and full throttle stay stock
  const f = F(), k = pct / 100, out = [], even = x => { const i = Math.floor(x), r = x - i; return r > .5 || r === .5 && i % 2 ? i + 1 : i; }; // rounds like tools/tcu_shift.py
  for (let g = 0; g < 5; g++) {
    const up = d6row(f, f.orig, g + 5, 0), dn = d6row(f, f.orig, g, 0), top = up[15];
    for (let c = 2; c < 15; c++) { const u = Math.min(even(up[c] * (1 + k) * 2) / 2, top); dn[c] = even((dn[c] + Math.max(0, u - up[c]) / 2) * 2) / 2; up[c] = Math.max(u, up[c]); }
    for (const [s, r] of [[g, dn], [g + 5, up]]) { const b = base(tabBy.get(D6_SHIFT + 0xE0 * s), f); r.forEach((v, c) => out.push({a: b + 2 * c, t: 'u16', v: v * 128})); }
  }
  return out;
}
ECU({
  id: 'd6at', name: 'D6AT gearbox', be: true, sameAddr: false, builds: {old: ['o', 2]},
  detect: (d, o) => {
    if (findAscii(o, 'D6AT', 0xE000, 0xE005) !== 0xE000 && findAscii(o, 'TCU2.9.1', 0x23900, 0x23A00) < 0) return null;
    return findAscii(o, '0537A03', 0x108000, 0x108010) === 0x108000 ? {build: 'new'} : findAscii(o, '0536A04', 0x108000, 0x108010) === 0x108000 ? {build: 'old'} : {build: 'new', known: false};
  },
  bname: f => !f.known ? 'D6AT, unsupported version' : f.build === 'new' ? 'D6AT IK02121580' : 'D6AT IK01301780',
  unknownNote: f => `<div class="note bad"><p><b>${esc(f.name)} is a D6AT gearbox file, but a different software version.</b> The table addresses in this editor would be wrong here, so tables and quick changes are switched off. Hex and Checksum still work.</p></div>`,
  blocks: d => d.length < 0x140000 ? [] : [['Calibration', D6_CAL, true], ['Program', D6_PROG], ['Boot', D6_BOOT]].map(([n, [s, e, at], fix]) => ({n, r: [[s, e]], checked: true, fix, ok: crc32(d, s, e) === be32(d, at)})),
  fix: d => { const w = crc32(d, D6_CAL[0], D6_CAL[1]), at = D6_CAL[2]; if (d.length < 0x140000 || w === be32(d, at)) return []; for (let i = 0; i < 4; i++) d[at + i] = w >>> 24 - 8 * i; return [{at, t: 'u32'}]; },
  check: d6check, row: d6row, // row: for the tests
  cal: 'Tables are at 0x108000–0x125FFF; everything below 0x100000 is program code.',
  home: 'for the D6AT automatic gearbox computer, versions IK02121580 and IK01301780.',
  ckText: 'Three areas each have a standard CRC-32. The calibration one is stored at 0x100244, and fixing recalculates it.\n\nThe program and boot areas are only checked here; they stay correct as long as you edit tables and not code.\n\n**The file also has room for a digital signature, which is empty in both dumps.** Whether the gearbox computer checks for one is not known.',
  ckNote: 'Turn the fix off if your flashing tool corrects checksums itself. The rule matches both stock files, but it has not been tested on a car.',
  findings: [
    ['Shift points', 'Ten maps hold the road speed of every upshift and downshift, by drive mode and pedal. Between the two versions only the 2>3 upshift differs.', 'group:shift', 'Open shift points'],
    ['Shift points are not the whole story', 'The TCU adds offset maps to the shift speeds while driving. Some add 50 to 200 km/h, which blocks an upshift. What triggers them is not known.', 'group:offs', 'Open the offsets'],
    ['Converter lockup', 'Twenty maps set when the torque converter locks and releases in gears 2–6. Locking earlier feels more direct and runs cooler, but can shudder.', 'group:lockup', 'Open lockup'],
    ['Later upshifts in one click', 'Raises the part-throttle shift points in mode 0. The safety check runs before you save.', 'quick', 'Open quick changes'],
    ['Leave the pressures alone', 'Pressure and ramp tables are grouped by their inputs only and their units are not known. A wrong value slips and burns the clutches.', 'group:line', 'See line pressure'],
    ['Lockup offset copies that do nothing', 'One set of five lockup offsets in each condition is calculated but never read. Edit the ones called "lockup speed" instead.', 'group:offs', 'Open the offsets'],
    ['Which tables to trust', 'Shift points, lockup and most offsets were traced in the code. Everything else is grouped by its axes and is unnamed. Every table really is read by the code.', 'group:misc', 'See unidentified'],
  ],
  quick: [
    ['Shift points'],
    {id: 't_sport', n: 'Later upshifts in mode 0', d: 'Raises part-throttle upshifts by the percentage you choose, and the downshifts by half as much. Light throttle and full throttle stay stock. Starts from the stock values each time.', w: 'Mode 0 is probably normal driving, but that is not confirmed.', inp: ['%', 10, 1, 20], f: d6sport},
    {id: 't_stock', n: 'Stock shift points', d: 'Puts all ten shift maps, in every mode, back to how this file was opened.', f: () => { const f = F(); return Array.from({length: 10}, (_, s) => D6_SHIFT + 0xE0 * s).flatMap(a => tab(a, (_, i, t) => rawAt(t, f, i, f.orig))); }},
  ],
  help: `<h3>About the gearbox side</h3><p>Addresses fit IK02121580 and IK01301780 only. The two versions keep their tables in different places; 1,226 of the 1,401 tables were matched between them, and the rest say they are not in IK01301780.</p>
    <p>The gearbox dumps come as Intel HEX. Open the .hex directly and it is saved as .hex again. Give the saved file a name ending in .bin to get a binary instead.</p>
    <p>Before saving, shift points you edited are checked for hunting, overspeed, and speeds that fall as the pedal goes down. Nothing else is checked. Temperatures, torque and engine speeds on the axes are inferred; km/h on the shift and lockup maps is traced.</p>`,
});
