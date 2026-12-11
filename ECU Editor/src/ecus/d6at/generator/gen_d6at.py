"""Build defs.json for the D6AT gearbox computer from the analysis in Experiments.   python gen_d6at.py"""
import os, sys, json, struct, difflib, collections
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.normpath(os.path.join(H, *['..'] * 5))
sys.path.insert(0, os.path.join(M, 'Experiments', 'D6AT DENA', 'IK02121580', 're tools and setup', 'tools'))
import tables as t
KMH = [1 / 128, 0, 'km/h', 1]
G = {'01': ('shift', 'Shift points', 'Road speed at which each shift happens, by drive mode and pedal. Keep every upshift at least 2 km/h above its matching downshift or the gearbox will hunt. **The TCU adds the speed offsets to these while driving.** The overspeed limits cap the fastest downshift.'),
 '02': ('lockup', 'Converter lockup', 'When the torque converter clutch engages and releases, in gears 2–6. Each gear has four maps: engage from open, go from slip to full lock, and the two release speeds. 255 km/h means never. Keep release speeds below engage speeds.'),
 '03': ('offs', 'Speed offsets', 'Added to the shift and lockup speeds at run time, after a weight from 0 to 255. Where two conditions are active the larger one is used. **What triggers each condition is not known.** Some raise an upshift by 50 to 200 km/h, which blocks it.'),
 '04': ('gears', 'Gear permission', 'Which gear changes are allowed. Identified by shape and by the code around it; the cells are not decoded.'),
 '11': ('line', 'Line pressure', 'Main pressure against torque and gear state, inferred from the axes. Units are not known. Too little pressure slips and burns the clutches.'),
 '15': ('clutch', 'Torque to clutch pressure', 'Characteristic curves of the clutches, inferred from the axes. Units are not known. Wrong values slip and burn the clutches.'),
 '07': ('ramp', 'Shift pressure and ramps', 'Fill, pressure and ramp tables for each kind of shift, inferred from their inputs. Not decoded one by one. Wrong values slip and burn the clutches.'),
 '06': ('pershift', 'Per-shift 2D maps', 'Maps by torque and rpm, one set per kind of shift. Probably times and ramps.'),
 '08': ('cspeed', 'Clutch speed curves', 'Curves over output speed or clutch speed, inferred from their inputs.'),
 '10': ('slip', 'Lockup slip control', 'Pressure control while the converter clutch is slipping, inferred from the axes.'),
 '05': ('sctl', 'Shift control, other', 'Shift-control tables, mostly over oil temperature.'),
 '09': ('garage', 'Lever engagement', 'Engaging D or R from standstill, inferred from the code around it.'),
 '14': ('adapt', 'Adaptation', 'Adaptive and closed-loop correction curves, inferred from their shape.'),
 '16': ('pedal', 'Pedal × speed maps', 'Small maps over pedal and speed. Purpose not known; perhaps driver-style detection.'),
 '13': ('func', '11×11 function maps', 'Small 11 by 11 maps. Purpose not known.'),
 '12': ('misc', 'Other', 'Tables whose job is not known.')}
RISK = {'line', 'clutch', 'ramp', 'slip', 'cspeed', 'pershift', 'garage'}
gid = lambda e: G[e['cat'][:2]][0]
VARS = {'FFF8' + k.upper(): [v[0].rstrip('?').strip('( '), v[2].rstrip('?'), round(v[4](1) - v[4](0), 9), v[4](0), 'p', 'Inferred from its points, not traced.'] for k, v in t.VAR.items()}
VARS['FFF82CD1'][0] = VARS['FFF82CD2'][0] = 'Temperature 2'
VARS['FFF82D2F'][4:] = VARS['FFF82EE5'][4:] = ['v', '']
VARS['FFF82EE5'][5] = 'Seen in the code: 0, 2, 3, 4 and 5. Mode 0 is probably normal driving; the others are not identified.'
VARS['FFF82010'][0] = 'Pedal or throttle'; VARS['FFF811E8'][0] = 'Turbine speed'; VARS['FFF820FE'][0] = 'Output speed'
for k, v in VARS.items():
    if v[0] == 'Speed': v[0] = 'Speed ' + k[4:]
used = collections.Counter()
def axis(e, ax):
    seq = e['x'] if ax == 'x' else e['y']
    if not seq: return None
    ty = e['xt'] if ax == 'x' else e.get('yt', e['xt']); i = 1 if e['y'] and ax == 'x' else 0; d = {'n': len(seq), 'a': e['xa' if ax == 'x' else 'ya'], 't': ty}
    if 'm' in e: d['o'] = e['m']['xa' if ax == 'x' else 'ya']
    used[d['a']] += 1
    for q in sorted((q[i] for q in e['ins'] if q and q[i] and q[i].startswith('ram_')), key=str):
        v = q[4:]; d['v'] = 'FFF8' + v.upper()
        if v in t.VAR and t.VAR[v][1] != ty: d['v'] += ' (other scale)'
        break
    return d
def note(nm):
    if nm.startswith('Offset cond.') and 'unused' in nm: return 'Calculated by the TCU but never read, so it does nothing.'
    if nm.startswith('Offset cond.1'): return 'Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known.'
    if nm.startswith('Offset cond.2'): return 'Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known.'
    if nm.startswith('Weight'): return 'Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none.'
    if nm.startswith('Lockup'): return '255 km/h means never.'
    return ''
tabs = []
for e in t.LB:
    g = gid(e); u, k = t.vinfo(e); nm = ' '.join((e['nm'] or '').split())
    zero = g == 'offs' and 0x114254 <= e['addr'] < 0x115434
    # our maps are stored row by row: the row axis is the editor's x, the column axis its y
    d = {'a': e['data'], 't': e['vt'], 'g': g, 'nx': len(e['y'] or e['x']), 'ny': len(e['x']) if e['y'] else 1,
         'x': axis(e, 'y') if e['y'] else axis(e, 'x'), 'y': axis(e, 'x') if e['y'] else None, 'u': ['%X' % s for s in sorted(s for s in e['sites'] if isinstance(s, int))[:4]]}
    if 'm' in e: d['o'] = e['m']['data']
    if u: d['z'] = KMH
    if zero: d['n'] = 'Offset cond.3: map at 0x%X' % e['data']; d['c'] = 'p'; d['note'] = 'All zero in both stock files, so it does nothing as delivered.'
    if nm:
        d['n'] = nm; d['c'] = 'v' if e['conf'] == 'C' else 'p'; n = note(nm)
        if n: d['note'] = n
    if g in RISK: d['risk'] = 2
    tabs.append(d)
for d in tabs:
    for k in 'xy':
        if d[k] and used[d[k]['a']] > 1: d[k]['sh'] = 1
# ---- named single values
par = [{'a': 0x10BDB2 + 2 * i, 'o': 0x10BDB2 + 2 * i - 0x114, 't': 'u16', 'n': 'Overspeed limit %d>%d' % (i + 2, i + 1), 'g': 'shift', 'z': KMH, 'c': 'p', 'note': 'Top speed allowed for this downshift. It protects the engine and gearbox; leave it alone.'} for i in range(5)]
par.append({'a': 0x122ED4, 't': 'u16', 'n': 'Condition 2 threshold', 'g': 'offs', 'z': [1, 0, '', 0], 'c': 'v', 'note': 'Above this the "high" offset maps are used, otherwise the "low" ones. What it is compared with is not known.'})
a = 0x116BAE
for s, n in enumerate((5, 5, 6, 5)):
    for i in range(n): par.append({'a': a, 't': 'u16', 'n': 'Speed set %d, value %d' % (s + 1, i + 1), 'g': 'gears', 'z': KMH, 'c': 'u', 'note': 'Read one by one in the gear-selection code; probably for manual mode.' if not i else ''}); a += 2
# ---- every other single value, paired between the two versions in the order the code reads them
def scal(d, L, reads):
    cov = bytearray(0x140000); 
    for e in L:
        for p, z in ((e['addr'], e['size']), (e['data'], len(t.vals(d, e)) * t.SZ[e['vt']]), (e['xa'], len(e['x']) * t.SZ[e['xt']]), (e['ya'] or 0, len(e['y'] or []) * t.SZ[e.get('yt', e['xt'])])):
            cov[p:p + z] = b'\1' * z
    o = []
    for p in sorted(reads):
        if not 0x108000 <= p < 0x126000 or cov[p]: continue
        z = max((r[1] for r in reads[p] if r[0] == 'v'), default=0)
        if z not in (1, 2, 4): continue
        cov[p:p + z] = b'\1' * z; o.append((min(r[2] for r in reads[p]), p, z, int.from_bytes(d[p:p + z], 'big')))
    return sorted(o)
SB, SA = scal(t.dB, t.LB, t.rB), scal(t.dA, t.LA, t.rA); pair = []
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [x[2:] for x in SA], [x[2:] for x in SB], False).get_opcodes():
    if i2 - i1 == j2 - j1 and op != 'delete':
        pair += [(SA[i1 + k], SB[j1 + k]) for k in range(i2 - i1) if SA[i1 + k][2] == SB[j1 + k][2]]
shift = collections.Counter(b[1] - x[1] for x, b in pair)          # a struct moves as one piece, so a true pair shares its shift with others
old = {b[1]: x[1] for x, b in pair if shift[b[1] - x[1]] >= 4}
named = {p['a'] for p in par}
for p in par:
    if p['a'] in old: p['o'] = old[p['a']]
raw = [[p, {1: 'u8', 2: 'u16', 4: 'u32'}[z], old.get(p), '%X' % s] for s, p, z, _ in sorted(SB, key=lambda x: x[1]) if p not in named]
# a wrong old address must never be written to: check what can be checked
bad = [hex(p['a']) for p in par if 'o' in p and p['g'] == 'shift' and t.dA[p['o']:p['o'] + 2] != t.dB[p['a']:p['a'] + 2]]
if bad: sys.exit('old addresses do not match: %s' % bad)
D = {'groups': [list(g) for g in G.values()], 'vars': VARS, 'tabs': tabs, 'par': par, 'raw': raw, 'pc': {}}
json.dump(D, open(os.path.join(H, '..', 'defs.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
print(len(tabs), 'tables,', sum('o' in d for d in tabs), 'in both versions;', sum('n' in d for d in tabs), 'named;', len(par), 'settings,', sum('o' in p for p in par), 'in both;', len(raw), 'single values,', sum(r[2] is not None for r in raw), 'in both')
print('old addresses doubled', len(old) - len(set(old.values())), [(hex(p['a']), hex(p.get('o', 0))) for p in par if p['g'] != 'shift'])
print(VARS)
