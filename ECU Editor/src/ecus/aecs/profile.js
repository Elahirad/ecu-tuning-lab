// order: 20
// AECS EF7: checksum, build detection, fault codes, findings and quick changes.
const AECS_CAL = [[0x20000, 0x40000], [0x60000, 0x80000]], AECS_APP = [[0x41400, 0x53F50], [0x10000, 0x176BA], [0x80000, 0x167D4E]], AECS_CK = 0x7FF10;
const sum16 = (d, rs) => { let s = 0; for (const [a, e] of rs) for (let i = a; i < e; i += 2) s += d[i] << 8 | d[i + 1]; return s & 0xFFFF; };
function aecsBlocks(d) {
  if (d.length < 0x180000) return [];
  const l = [{n: 'Calibration', r: AECS_CAL, checked: true, fix: true}];
  if (aecsBuild(d)) l.push({n: 'Program', r: AECS_APP, checked: true});
  return l.map(b => ({...b, ok: sum16(d, b.r) === 0}));
}
function aecsFix(d) {
  const s = sum16(d, AECS_CAL); if (!s) return [];
  const w = ((d[AECS_CK] << 8 | d[AECS_CK + 1]) - s) & 0xFFFF; d[AECS_CK] = w >> 8; d[AECS_CK + 1] = w & 255;
  return [{at: AECS_CK, t: 'u16'}];
}
function aecsBuild(d) { // the software these addresses belong to
  if (d.length < 0x180000 || findAscii(d, 'TD4P38B', 0x64F00, 0x65100) < 0) return null;
  return d[0x2F6ED] === 0 ? 'manual' : 'auto';
}
const isAecs = d => d.length >= 0x180000 && (findAscii(d, '_IKCO', 0x64E00, 0x65100) >= 0 || findAscii(d, 'IK01', 0x7FFB0, 0x7FFC0) === 0x7FFB0 && d[0x20000] === 0xAA);

const aecsStock = i => ALLDEFS.aecs.dtc.stock[i];
ECU({
  id: 'aecs', name: 'AECS EF7', be: true, notes: 'kn:aecs:', cal: 'Calibration is 0x20000–0x3FFFF and 0x60000–0x7FFFF; everything else is program code.',
  detect: (d, o) => { if (!isAecs(d) && !isAecs(o)) return null; const b = aecsBuild(o); return {build: b || 'auto', known: !!b}; },
  blocks: aecsBlocks, fix: aecsFix,
  bname: f => !f.known ? 'AECS, unsupported version' : f.build === 'manual' ? 'AECS manual' : 'AECS automatic',
  unknownNote: f => `<div class="note bad"><p><b>${esc(f.name)} is an AECS file, but a different software version.</b> The table addresses in this editor belong to 34A8T4P38B and would be wrong here, so tables and quick changes are switched off. Hex and Checksum still work.</p></div>`,
  home: 'for the AECS EF7 turbo ECU, software 34A8T4P38B, automatic and manual (IK01412680).',
  // ---- fault codes: 6-byte records, flags then code
  dtcN: 534, dtcSize: 4,
  dtcCell: i => ({a: 0x65008 + 6 * i, t: 'u16'}),
  dtcCode: (f, i) => rd(f.data, 0x6500A + 6 * i, 'u16') || rd(f.orig, 0x6500A + 6 * i, 'u16') || aecsStock(i)[1],
  dtcItems: (f, i, on) => { const a = 0x65008 + 6 * i; let w = [0, 0]; if (on) { w = [rd(f.orig, a, 'u16'), rd(f.orig, a + 2, 'u16')]; if (!w[1]) w = aecsStock(i); } return w.map((v, k) => ({a: a + 2 * k, t: 'u16', v})); },
  dtcIntro: 'Each record holds flags and a fault code. **Switching one off clears both, which is exactly what the DeCAT files do.** Switching it on restores the original record.\n\nThis hides the code. It does not fix the fault, and any fallback the ECU uses for it may still run. The flag bits are not decoded; records with no flags are probably switched off at the factory.',
  ckText: 'All 16-bit words of the calibration must add up to zero. One spare word at 0x7FF10 is set to make that true, and fixing recalculates it.\n\nThe program area has its own checksum. This editor only checks that one; it stays correct as long as you edit tables and not code.',
  ckNote: 'Turn the fix off if your flashing tool corrects checksums itself. The rule matches every stock AECS file checked, but it has not been tested on a car.',
  findings: [
    ['Why the manual car has a lazy pedal', 'Its pedal map asks for about half the torque of the automatic below 40 % pedal, and the torque rise filter then adds 2.5 to 4.5 times more delay.', 'group:pedal', 'Open pedal settings'],
    ['Why the turbo drops out on gear changes', 'On lift and clutch the ECU dumps torque at once, and boost control switches off. Boost targets are the same in both files, so the target is not the problem.', 'table:' + 0x376CC, 'Open the lift-off limit'],
    ['Soft and hard rev limiter', 'Torque is cut first, at 5550 or 5600 rpm; fuel is cut at 5800. To feel a hard cut, the soft limits have to move out of the way.', 'group:rev', 'Open the limiter'],
    ['Launch limiter', 'A fuel cut that only works below 2 km/h can act as one. There is no real launch mode and no spark-cut limiter.', 'quick', 'Open quick changes'],
    ['Boost cut', 'Wastegate duty drops to zero when pressure passes the limit by 20 kPa. A softer cut lowers boost to 70 % when spark is retarded or fuel is very rich.', 'group:turbo', 'Open boost settings'],
    ['Where the spark maps are', 'Two base maps are blended by knock learning, so edit both. The optimum map only feeds the torque calculation.', 'table:' + 0x3C3EB, 'Open base spark A'],
    ['Full-load fuel', 'The high-load lambda map is the one that matters. The base AFR and power-enrichment maps are flat in stock form.', 'table:' + 0x3BF5F, 'Open high-load lambda'],
    ['Wrong labels in the mappack', '"Wastegate Duty Cycle 1–6" look like volumetric efficiency, "Boost Limiter (Linear)" is wastegate duty, and the three "AFR @ …" maps are never read.', 'group:air', 'Open the air model'],
    ['Which tables to trust', 'Names marked "Traced in code" are proven and "Probable" ones are inferred. About 150 tables have a guessed layout and say so. Unnamed tables show their axes instead.', 'group:unk', 'See unidentified'],
  ],
  quick: [
    ['Pedal and spool (manual car)'],
    {id: 'a_rise', only: 'manual', n: 'Faster torque build-up', d: 'Multiplies both torque rise filters (0x32FBE, 0x33030). At 3 the manual gets close to the automatic.', w: 'More clunk and wheelspin in 1st and 2nd.', inp: ['×', 3, 1, 5], f: v => [0x32FBE, 0x33030].flatMap(a => tab(a, (_, i, t) => rawAt(t, F(), i, F().orig) * v))},
    {id: 'a_ped', only: 'manual', n: 'Pedal map halfway to the automatic', d: 'Sets 0x30344 and 0x30B88 midway between the two stock files, corrected for their different pedal points.', w: 'Pulls harder at small pedal. Watch for limp mode: the torque monitor is not decoded.', f: () => DEFS.pedaxis.some((p, i) => rd(F().data, 0x3030A + 2 * i, 'u16') !== p) ? [] : [0x30344, 0x30B88].flatMap(a => { const q = DEFS.ped[a.toString(16).toUpperCase()]; return tab(a, (_, i) => Math.round((q.man[i] + q.at[i]) / 2)); })},
    {id: 'a_kept', only: 'manual', n: 'Hold more air on lift, 5th and 6th', d: 'Raises the torque kept after lift-off by half in 5th and 6th (0x376CC and 0x377C2).', w: 'Slightly less engine braking.', f: () => [0x376CC, 0x377C2].flatMap(a => tab(a, (_, i, t) => { const o = rawAt(t, F(), i, F().orig), r = Math.floor(i / 11); return r === 4 || r === 5 ? Math.round(o * 1.5) : o; }))},
    ['Rev limiter and launch'],
    {id: 'a_hard', n: 'Harsh fuel-cut limiter', d: 'Fuel cuts at the speed you choose and returns 300 rpm lower. The soft limits move 700 rpm above so they do not act first.', w: 'Hard on the drivetrain. With the soft limits raised, only the fuel cut protects the engine. Stock cut is 5800.', inp: ['rpm', 5800, 4000, 6200], f: v => [par(0x22E98, v * 8), par(0x22E9A, (v - 300) * 8), ...[0x36F14, 0x371EC, 0x36F16, 0x36F1E].map(a => par(a, (v + 700) * 8))]},
    {id: 'a_shift', n: 'Limiter for flat-foot shifts', d: 'A quick stutter: fuel cuts at the speed you choose and returns 100 rpm lower, with the in-gear soft limits 200 rpm above.', w: 'Hard on the clutch and gearbox.', inp: ['rpm', 5800, 4000, 6200], f: v => [par(0x22E98, v * 8), par(0x22E9A, (v - 100) * 8), par(0x36F14, (v + 200) * 8), par(0x371EC, (v + 200) * 8)]},
    {id: 'a_launch', n: 'Standstill limiter for launches', d: 'Fuel cut that only works below about 2 km/h.', w: 'Also limits revving in neutral while parked. If the speed sensor fails, it limits the engine while driving.', inp: ['rpm', 3500, 2000, 5800], f: v => [par(0x22EA6, v * 8), par(0x22EA4, (v - 200) * 8)]},
    {id: 'a_stock', n: 'Stock rev limits', d: 'Puts every limiter speed above back to the stock values for this file.', f: () => { const m = F().build === 'manual', s = m ? [5550, 5600, 5400, 5400, 5800, 5450] : [5600, 5600, 5000, 5000, 5300, 5250]; return [par(0x22E98, 46400), par(0x22E9A, 45200), ...[0x36F14, 0x371EC, 0x36F16, 0x36F1E, 0x22EA6, 0x22EA4].map((a, i) => par(a, s[i] * 8))]; }},
    ['Boost cut'],
    {id: 'a_ob', n: 'Overboost margin', d: 'How far pressure may pass the limit before boost is cut. Sets both margin tables and the third value. Stock is 20 kPa.', w: 'This cut is your protection if the wastegate sticks.', inp: ['kPa', 30, 10, 30], f: v => [...tab(0x67378, () => v * 256), ...tab(0x6738C, () => v * 256), par(0x67212, v * 256)]},
    {id: 'a_soft', n: 'Lowest boost after a soft cut', d: 'Sets 0x359B0. Stock is 70 %; 80 % softens it.', w: 'The soft cut reacts to knock retard and heat, so leave some of it in place.', inp: ['%', 80, 70, 90], f: v => [par(0x359B0, v / 100 * 16384)]},
    ['Faults'],
    {id: 'a_cat', n: 'Hide catalyst and rear O2 codes', d: 'Clears P0420 and the rear O2 sensor and heater codes, the same eight records the DeCAT files clear.', w: 'For off-road use. It will fail an emissions check in most places.', f: () => [48, 219, 220, 299, 343, 451, 452, 453].flatMap(i => PROF.dtcItems(F(), i, false))},
    {id: 'a_cats', n: 'Bring those codes back', d: 'Restores the same eight records to stock.', f: () => [48, 219, 220, 299, 343, 451, 452, 453].flatMap(i => [0, 1].map(k => ({a: 0x65008 + 6 * i + 2 * k, t: 'u16', v: aecsStock(i)[k]})))},
  ],
  help: `<h3>About the AECS side</h3><p>Addresses fit software 34A8T4P38B only: the automatic file, its DeCAT versions, and the manual IK01412680. Both use the same code, so tables sit at the same addresses and can be compared or copied between them. The pedal axis differs, so compare pedal maps with care.</p>
    <p>A spark of raw × 0.5 + 10 degrees and torque in raw ÷ 16 Nm are inferred. Check them against a log before relying on them. Axes that live in program code cannot be edited.</p>`,
});
