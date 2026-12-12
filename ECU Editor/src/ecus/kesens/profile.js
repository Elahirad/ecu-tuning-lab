// order: 10
// KESENS 207, Bosch ME17.8.8: build detection, checksum, fault codes, findings and quick changes.
function detectBuild(d) {
  const n = findAscii(d, '2001BA0095', 0x20000, 0x40000), o = findAscii(d, '2001B30083', 0x20000, 0x40000);
  if (n >= 0x292C0 && n < 0x29340) return 'new';
  if (o >= 0x29290 && o < 0x29310) return 'old';
  return null;
}
// Checksum as the code really uses it. Same model as checksum.py in the tools, which names the routines.
// when: 'start' = boot, every power-up; 'run' = application, while running; 'ask' = only when a tester
// asks for a memory check (stock dumps fail the calibration CRC here); 'off' = switched off by a flag.
const SEGN = {0: 'Boot', 0x20000: 'Calibration', 0x40000: 'Program'}, WHEN = {start: ', every start', run: ', while running', ask: ', only when a tester asks'};
const sumBlk = (d, s, e) => { let v = SEED; for (let i = s; i < e - 4; i += 2) v += d[i] | d[i + 1] << 8; return (v + rd(d, e - 4, 'u32')) >>> 0; };
function ckList(d) {
  const out = [], big = [], u = a => rd(d, a, 'u32');
  for (const seg of [0x00000, 0x20000, 0x40000]) {
    if (seg + 0x100 > d.length) continue;
    const ds = []; let o = seg + 0x30;
    for (; o + 0x24 <= d.length && u(o + 16) === SEED && u(o + 20) === MAGIC; o += 0x20) ds.push({type: u(o + 4), s: u(o + 8) - BASE, e: u(o + 12) - BASE + 1, m: d[o + 32], own: d[o + 33]});
    if (!ds.length) continue;
    const nm = SEGN[seg], tb = o + 4, end = u(seg + 12) - BASE;
    out.push({n: nm + ' header' + WHEN.start, r: [[seg, seg + 0x34]], when: 'start', s: seg, at: seg + 0x30, m: 0});
    out.push({n: nm + ' header and block list' + WHEN.start, r: [[seg, tb + 4]], when: 'start', s: seg, at: tb, m: 0});
    out.push({n: nm + ' end marker' + WHEN.start, r: [[end, end + 4]], when: 'start', ok: end >= 0 && end + 4 <= d.length && u(end) === 0xDEADBEEF});
    for (const x of ds) {
      if (!(x.s >= 0 && x.e > x.s + 8 && x.e <= d.length) || !x.own || (x.m !== 0 && x.m !== 16)) continue;
      const when = x.type & 0x100000 ? 'start' : x.type & 0x40000 ? (d[seg === 0x20000 ? 0x2024B : 0x2024A] === 0x55 ? 'off' : 'run') : 'ask';
      (x.e - x.s > 0x10000 ? big : out).push({n: `${nm} ${x.m ? 'sum' : 'CRC'}${WHEN[when] || ''}`, r: [[x.s, x.e]], when, s: x.s, at: x.e - 4, m: x.m,
        st: when === 'off' ? `Switched off in this file (${hex(seg === 0x20000 ? 0x2024B : 0x2024A)} = 0x55)` : ''});
    }
  }
  out.push(...big);
  for (const b of out) if (b.at != null) b.ok = (b.m ? sumBlk(d, b.s, b.at + 4) : crcBlk(d, b.s, b.at + 4)) === MAGIC;
  if (d.length >= 0x100000) out.push({n: 'Program and calibration belong together' + WHEN.start, r: [[0x3FE74, 0x3FE78], [0xFFE78, 0xFFE7C]], when: 'start', ok: u(0x3FE74) === u(0xFFE78)});
  for (const a of [0x20204, 0x20214]) if (d.length > 0x40000) {
    const s = u(a) - BASE, e = u(a + 4) - BASE + 1;
    if (s >= 0x20000 && e > s && e <= 0x40000) out.push({n: 'Sum list in the calibration', r: [[s, e], [a + 8, a + 16]], when: 'none', st: 'Not checked by any code found' + (s === 0x20034 ? '; already wrong in the stock dumps' : '')});
  }
  return out.map(b => ({...b, checked: b.when !== 'off' && b.when !== 'none', soft: b.when === 'ask', fix: b.at != null}));
}
// Inner blocks come first in the list, so fixing in order leaves the outer CRCs right.
function ckFix(d) {
  const done = [];
  for (let i = 0; ; i++) {
    const l = ckList(d); if (i >= l.length) break;
    const b = l[i]; if (!b.checked || b.ok || !b.fix) continue;
    let w;
    if (b.m) { wr(d, b.at, 'u32', 0); w = (MAGIC - sumBlk(d, b.s, b.at + 4)) >>> 0; } else w = forceWord(crcReg(d, b.s, b.at), MAGIC);
    wr(d, b.at, 'u32', w); done.push({at: b.at, t: 'u32', w});
  }
  return done;
}
ECU({
  id: 'kesens', name: 'KESENS 207', be: false, notes: 'kn:', cal: 'Calibration is 0x20000–0x3FFFF; everything else is program code.',
  fallback: 'new', lockUnknown: false, sameAddr: false, plainLabels: true, // unrecognised files open here, with a warning
  detect: d => { const b = detectBuild(d); return b && {build: b}; },
  builds: {old: ['o', 2]}, // in the old build, take addresses from field "o" of a table and slot 2 of a single value
  blocks: d => ckList(d), fix: d => ckFix(d),
  bname: f => !f.known ? 'Unknown build' : f.build === 'new' ? 'KESENS BA0095' : 'KESENS B30083',
  unknownNote: f => `<div class="note bad"><p><b>${esc(f.name)} is not a build this editor knows.</b> Addresses for 2001BA0095 are used and may be wrong. Check values make sense before editing.</p></div>`,
  home: 'of the Bosch ME17 calibration, for builds 2001BA0095 and 2001B30083.',
  dtcN: ALLDEFS.kesens.dtc.n, dtcExtra: [ALLDEFS.kesens.dtc.code, ALLDEFS.kesens.dtc.n * 2, 'Fault code numbers'], dtcCell: i => ({a: ALLDEFS.kesens.dtc.cls + i, t: 'u8'}), dtcCode: (f, i) => rd(f.data, ALLDEFS.kesens.dtc.code + 2 * i, 'u16'),
  dtcIntro: 'Each fault path has a class. **Class 0 means the fault is never stored and never lights the lamp.** Other classes set how it is confirmed and shown. Known values are 1, 2, 3, 5, 6, 9, 11 and 13; their exact differences are not decoded, so reuse the original number when restoring.\n\nA class of 0 hides the code. It does not fix the fault, and any fallback the ECU uses for it may still run. The same code can appear on several paths. The NO_O2 file set 15 classes to 0.',
  dtcWarn: `<div class="note warn"><p>The NO_O2 file also silenced P0171, P0172, P2187, P2188 and P2178 (real mixture faults from the front sensor) and U0140. A lean engine would give no warning. Restore those under <button class="lnk" data-go="quick">Quick changes</button>.</p></div>`,
  ckText: 'This ECU checks itself at three times. **At every start** the boot block checks the three headers and their block lists, the end markers, one small calibration block, and that the program and calibration belong to the same build. **While running**, the program adds up its own checksum code, so a patch there is caught. **Only when a tester asks** for a memory check are the whole boot, calibration and program checked.\n\nMap edits only affect the last group. **Both stock dumps already fail the whole-calibration CRC**: the car maker changed the calibration after Bosch built the file, and the ECU runs anyway. Fixing still makes that block correct, which costs nothing. Each block has one spare word that is set so it comes out at 0xCAFEAFFE.',
  ckNote: 'Turn the fix off if your flashing tool corrects checksums itself. A wrong "only when a tester asks" block does not count as wrong on the badge. Not tested on a car.',
  findings: [
  ['1st and 2nd gear are limited', 'Both are capped at 62.5 % of indicated torque, in both builds. All other gears get 100 %. No earlier report mentioned this.', 'table:' + 0x2B2EC, 'Open the gear limit'],
  ['Why the pedal feels like rubber', 'The load-shock filter delays torque by 0.4 to 0.9 s in gears 1–3. A cable throttle takes 30–50 ms. Each gear also has its own pedal map, and 1st is very lazy above 4000 rpm.', 'group:pedal', 'Open pedal settings'],
  ['Hard and soft rev limiter', 'The code is the same in both builds. B30083 bounces because of three numbers: start window, gain and hard-cut margin.', 'group:rev', 'Open the limiter'],
  ['What BA0095 took away', 'Fuelling that protects the exhaust starts earlier and goes richer, down to about λ 0.69. 1st gear got slower pedal filters and neutral got 100 rpm less. The spark map did not change.', 'diff', 'See all differences'],
  ['Where the spark map is', 'The mappack labels 0x2B1A8 "Spark Advance", but that is only the torque model\'s reference. The map that moves the spark is 0x2E018.', 'table:' + 0x2E018, 'Open the real map'],
  ['ESP torque cuts', 'BA0095 obeys torque-cut requests from the ESP; B30083 does not. Turning this off weakens stability control too, not only traction control.', 'group:esp', 'Open ESP'],
  ['Catalyst and rear O2', 'The rear sensor never trims fuel and never limits power. The NO_O2 file only silenced fault codes, including real lean and rich mixture warnings.', 'dtc', 'Open fault codes'],
  ['Top speed and launch', 'The 205 km/h limiter is in the file but switched off. There is no launch control or anti-lag, but the neutral rev limit works as a simple launch limiter.', 'quick', 'Open quick changes'],
  ['Which tables to trust', 'Every table was found by following the code, so its size and position are solid. Names marked "Traced in code" are proven; "Probable" are inferred. Unnamed tables are in Unidentified.', 'group:unk', 'See unidentified'],
],
  quick: [
  ['Gears and pedal'],
  {id: 'gear', n: 'Remove the 1st and 2nd gear torque cap', d: 'Raises 0x2B2EC from 62.5 % to 100 % in both gears.', w: 'Expect wheelspin and more load on the gearbox and driveshafts.', f: () => tab(0x2B2EC, () => 65535)},
  {id: 'ped1', n: 'Faster pedal, moderate', d: 'Raises every slow cell of the load-shock filters to 6118, about 0.1 s.', w: 'Some driveline shunt in 1st and 2nd.', f: () => [...tab(0x2B868, v => Math.max(v, 6118)), ...tab(0x2B8C8, v => Math.max(v, 6118))]},
  {id: 'ped2', n: 'Faster pedal, like a cable', d: 'Raises every slow cell to 16384, about 35 ms.', w: 'Clear jerks on and off throttle in low gears.', f: () => [...tab(0x2B868, v => Math.max(v, 16384)), ...tab(0x2B8C8, v => Math.max(v, 16384))]},
  {id: 'pmap', n: 'Use the neutral pedal map in every gear', d: 'Copies the sharpest pedal map to 1st, 2nd, 3rd and 4th–6th.', w: 'The car pulls away harder at small pedal. More throttle than expected in the wet.', f: () => { const s = tabBy.get(0x2BD92); return [0x2BF12, 0x2C092, 0x2C212, 0x2C392].flatMap(a => tab(a, (v, i) => rawAt(s, F(), i))); }},
  ['Rev limiter'],
  {id: 'hard', n: 'Hard limiter, like B30083', d: 'Window 50 rpm, gain 255, hard cut 50 rpm above the limit.', f: () => [par(0x2D1E8, 200), par(0x2D20C, 255), par(0x22602, 200)]},
  {id: 'soft', n: 'Soft limiter, like BA0095', d: 'Window 200 rpm, gain 116, hard cut 300 rpm above the limit.', f: () => [par(0x2D1E8, 800), par(0x2D20C, 116), par(0x22602, 1200)]},
  {id: 'launch', n: 'Standstill limiter for launches', d: 'Sets the limit that applies below 2 km/h. It releases when the car moves. The hard limiter makes it crisper.', w: 'Also limits revving in neutral while parked.', inp: ['rpm', 3500, 2000, 6400], f: v => [{a: base(tabBy.get(0x2D270), F()), t: 'u16', v: v * 4}]},
  ['Power and speed'],
  {id: 'prot', n: 'Exhaust protection fuelling, like B30083', d: 'Restores the older lambda map, the later threshold, no delay, and no extra 1.2 enrichment.', w: 'Hotter exhaust valves at sustained full load. The newer fuelling may exist because of valve or piston failures. Use a wideband and an exhaust-temperature reading.', f: () => [...tab(0x29C46, (v, i) => DEFS.o29C46[i]), ...DEFS.o29B3A.map((v, i) => ({a: base(tabBy.get(0x29B44), F()) - 10 + 2 * i, t: 'u16', v})), par(0x29D32, 50176), par(0x29D34, 0)]},
  {id: 'cruise', n: 'Raise the cruise control maximum', d: 'Sets all three cruise speed limits: 0x28A2E, 0x28A32 and 0x28B46. Stock is 150 km/h. The cruise tables run to 180, so stay at or below that.', inp: ['km/h', 180, 60, 180], f: v => [0x28A2E, 0x28A32, 0x28B46].map(a => par(a, v * 128))},
  {id: 'vmax', n: 'Turn on the top-speed limiter', d: 'Arms the built-in limiter at the speed you choose.', inp: ['km/h', 180, 60, 250], f: v => [par(0x2DB35, 0), par(0x2DB48, v * 128), par(0x2DB4C, (v - 3) * 128), par(0x2DB46, (v - 5) * 128), par(0x2DB44, (v - 10) * 128)]},
  {id: 'novmax', n: 'Turn off the top-speed limiter', d: 'Back to stock: 205 km/h, not armed.', f: () => [par(0x2DB35, 255), par(0x2DB48, 26240), par(0x2DB4C, 25856), par(0x2DB46, 25600), par(0x2DB44, 24960)]},
  ['Safety and faults'],
  {id: 'codes', n: 'Bring back the mixture fault codes', d: 'Restores P0171, P0172, P2187, P2188, P2178 and U0140, which the NO_O2 file hides. The catalyst and rear-sensor codes stay as they are.', f: () => [[181, 11], [182, 11], [189, 11], [190, 11], [80, 11], [10, 3]].map(([i, v]) => ({a: DEFS.dtc.cls + i, t: 'u8', v}))},
  {id: 'esp', n: 'Ignore ESP torque requests', d: 'Clears 0x2D85C. The ESP keeps its brakes but cannot cut engine power.', w: 'This weakens stability control as well as traction control. Closed course only. The ESP may log a fault; untested.', f: () => lim(0x2D85C, 0)},
  {id: 'espon', n: 'Obey ESP torque requests', d: 'Sets 0x2D85C, as in BA0095.', f: () => lim(0x2D85C, 1)},
],
  help: `<h3>Corrections to the earlier reports</h3><p>0x2B1A8 is not the spark map, so the "1–4° more spark" reported for BA0095 is not real. Component protection was not off in B30083; it started later. Maps are stored with the second axis running first, the opposite of the first README. The block at 0x28A02 is cruise control.</p>`,
});
