"""AECS code analysis + content_aecs.py -> ../defs.json. Uses the tools in Experiments/AECS DENA/.../re tools and setup.
The P-code texts come from the KESENS defs.json."""
import sys, os, json, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ECU = os.path.dirname(HERE); MODULE = os.path.normpath(os.path.join(ECU, '..', '..', '..', '..'))
AN = os.path.join(MODULE, 'Experiments', 'AECS DENA', 'EF7_WithVacum_34A8T4P38B', 're tools and setup', 'tools')
sys.path[:0] = [HERE, AN]
from gl import *            # b (auto bin), B (manual bin), T, dims, axvals, AXES, E
from content_aecs import *
SZ = dict(u8=1, s8=1, u16=2, s16=2, u32=4); FM = dict(u8='B', s8='b', u16='H', s16='h', u32='I')
rd = lambda f, a, t, n: list(struct.unpack_from('>%d%s' % (n, FM[t]), f, a))
cal = lambda a: 0x20000 <= a < 0x40000 or 0x60000 <= a < 0x7FF00
var = lambda q: '%08X' % q[1] if isinstance(q, tuple) and q[0] == 'm' and 0x40000000 <= q[1] < 0x40010000 else None

def axis(s, n):
    """Best lookup axis with n points out of a set of (address, kind, input)."""
    c = [x for x in s if isinstance(x[0], int) and axvals(x) and len(axvals(x)) == n]
    c = [x for x in c if axvals(x)[0] < axvals(x)[-1] and all(p <= q for p, q in zip(axvals(x), axvals(x)[1:])) and axvals(x)[1] > axvals(x)[0] and not any(p == q for p, q in zip(axvals(x), axvals(x)[1:]))]
    if not c: return dict(n=n)
    o, k, q = sorted(c, key=lambda x: (var(x[2]) is None, str(x)))[0]; k = AXES[k]; r = dict(n=n)
    if var(q): r['v'] = var(q)
    if k in ('lin', 'slin'): r.update(L=[o, 's16' if k == 'slin' else 'u16'])
    else:
        r.update(a=o + 2, t=k, sh=1)
        if not cal(o): r['ro'] = 1
    return r
def ax(a, t, n, v): return dict(a=a, t=t, n=n, v='4000' + v if v else None, sh=1, **({} if cal(a) else {'ro': 1}))
GEAR = lambda n: dict(n=n, s=['Gear row (0 = 1st)', '', 1, 0])
PED = ax(0x3030A, 'u16', 21, '49F0'); RPM17 = ax(0x250A6, 'u16', 17, '4854'); SL = ax(0x3CF58, 'u16', 20, '4B40'); G11 = ax(0x37F96, 'u16', 11, '4854'); COOL = ax(0x20712, 's16', 17, '5192')
PED['s'] = ['Pedal', '%', 1/512, 0]
R309 = ax(0x330A0, 'u16', 5, '5420'); P11 = ax(0x330AC, 'u16', 11, '49F0'); P11['s'] = ['Pedal', '%', 1/512, 0]
_z = T[(0x3B6AA, 2, 'u16')]; R1076 = axis(_z['y'], 5); _z = T[(0x391C0, 2, 'u16')]; BARO7 = axis(_z['y'], 7); COOL17 = axis(_z['x'], 17)
# header -> (x = row axis, y = column axis)
FIX = {a: (RPM17, PED) for a in (0x30340, 0x308B6, 0x30B84, 0x27494, 0x30E5E)}
FIX.update({a: (G11_, G11) for a, G11_ in ((0x37B6A, GEAR(11)), (0x37E9E, GEAR(11)), (0x378F6, GEAR(8)), (0x379AA, GEAR(8)))})
FIX.update({0x32FBA: (P11, R309), 0x3302C: (P11, R309), 0x20B48: (None, COOL), 0x3B5FC: (dict(R1076), COOL), 0x3B6AA: (None, COOL), 0x390CE: (dict(BARO7), dict(COOL17)),
            0x3C8D9: (ax(0x3CF14, 's16', 11, '3544'), SL), 0x2464E: (None, ax(0x24726, 's16', 5, '5192'))})
tabs = {}; own = {}
def claim(a, n, d):
    for q in range(a, a + n): own.setdefault(q, []).append(d)
def add(head, a, t, rows, cols, x, y, users, unc=False, conf=None):
    """rows == 1: a 1-D table of `cols` cells."""
    if a in tabs or not cal(a): return
    nx, ny = (rows, cols) if rows > 1 else (cols, 1)
    d = dict(a=a, h=head, t=t, nx=nx, ny=ny, x=x, y=y if ny > 1 else None, u=['%X' % u for u in sorted(users)][:4])
    if unc: d['unc'] = 1
    tabs[a] = d; claim(a, nx * ny * SZ[t], d)
for k, e in sorted(T.items()):
    head, dim, t = k; n, m, a = dims(*k)
    if head == 0x30308: continue                        # the pedal axis itself
    if t[-1] == 'h': t = t[:-1]; n = {0x39900: 17, 0x3998C: 17, 0x67F22: 16}.get(head, 10)
    t = 'u32' if t == '?' else t
    if dim == 1: add(head, a, t, 1, n, axis(e['x'], n), None, e['fn'])
    elif m == 1: add(head, a, t, 1, n, axis(e['x'], n), None, e['fn'])
    else:
        x, y = axis(e['y'], m), axis(e['x'], n)
        if head in FIX: fx, fy = FIX[head]; x = fx or x; y = fy or y
        add(head, a, t, m, n, x, y, e['fn'])
# header-less per-gear tables, found by hand
for a in (0x376CC, 0x377C2): add(a, a, 's16', 10, 11, GEAR(10), G11, [0xF8D48])
for a in (0x37CA4, 0x37D9A): add(a, a, 's16', 10, 11, GEAR(10), G11, [0xF8D48])
for a in (0x32BA6, 0x32E16): add(a, a, 'u16', 11, 5, GEAR(11), ax(0x31138, 'u16', 5, '49F0'), [0xFD028])
for a in (0x330C2, 0x330D8): add(a, a, 'u16', 1, 11, GEAR(11), None, [0xFD028])
add(0x307AC, 0x307AC, 'u16', 4, 22, dict(n=4), dict(n=22), [0xF454C])
add(0x30892, 0x30894, 'u16', 1, 17, RPM17, None, [0xF4644])
# chained tables with equal headers
for k in range(1, 6): add(0x2C320 + 0x2FC*(k-1), 0x2C324 + 0x2FC*(k-1), 'u16', 19, 20, ax(0x29740, 'u16', 19, '5420'), dict(tabs[0x29DDC]['y']), [0x94AA8])
A31136 = ax(0x31138, 'u16', 5, '49F0'); A31142 = ax(0x31144, 'u16', 7, '5420')
for k in range(18): add(0x31192 + 74*k, 0x31196 + 74*k, 's16', 7, 5, A31142, A31136, [0xFCB8C])
y32 = tabs[0x32D24]
for k in range(18): add(0x31732 + 246*k, 0x31736 + 246*k, 's16', 11, 11, dict(y32['x']), dict(y32['y']), [0xFCE4A])
for a in (0x3287E, 0x32974): add(a, a + 4, 's16', 11, 11, dict(y32['x']), dict(y32['y']), [0xFCE4A])
n_main = len(tabs)

# ---- axes claim their space
for d in list(tabs.values()):
    for q in 'xy':
        z = d[q]
        if z and z.get('a') and cal(z['a']): claim(z['a'] - 2, 2 + z['n'] * SZ[z['t']], 'ax')
        if z and z.get('L'): claim(z['L'][0], 6, 'ax')
AX = set()
for e in T.values():
    for q in 'xy':
        for z in e[q]:
            if isinstance(z[0], int) and cal(z[0]) and axvals(z): AX.add(z[0]); claim(z[0], 6 if 'lin' in AXES[z[1]] else 2 + 2*len(axvals(z)), 'ax')
for f, (a, k, i) in M.WR.items():
    z = (a, {q: p for p, q in AXES.items()}[k], i)
    if cal(a) and axvals(z): claim(a, 2 + 2*len(axvals(z)), 'ax')
for a, c, g in [(x[0], x[2], x[3]) for x in calls]:
    if c in AXES and isinstance(g[3], int) and cal(g[3]):
        z = (g[3], c, None); v = axvals(z)
        if v and v[0] < v[-1]: claim(g[3], 6 if 'lin' in AXES[c] else 2 + 2*len(v), 'ax')

# ---- references left over: accept a header only where it fits the gap to the next known address
refs = {t: l for t, l in E.xr.items() if cal(t)}
marks = sorted(set(refs) | set(own))
import bisect
def gap(a): k = bisect.bisect_right(marks, a); return (marks[k] if k < len(marks) else a + 4000) - a
def mono(v): return all(p < q for p, q in zip(v, v[1:]))
found = []
def probe(a, users):
    g = gap(a); c, r = rd(b, a, 'u16', 2); n8, m8, s8 = b[a], b[a+1], b[a+2]
    sgn = lambda v, hi: any(q >= hi for q in v) and not any(hi // 3 < q < hi for q in v)
    if 2 <= c <= 40 and 2 <= r <= 40 and c*r >= 6:
        size = 4 + 2*c*r
        if size <= g <= size + 6: v = rd(b, a+4, 'u16', c*r); return a, a+4, 's16' if sgn(v, 0xC000) else 'u16', r, c, {}, {}
    if 2 <= n8 <= 40 and 2 <= m8 <= 40 and s8 <= 8 and n8*m8 >= 6:
        size = 3 + n8*m8
        if size <= g <= size + 4: v = rd(b, a+3, 'u8', n8*m8); return a, a+3, 's8' if sgn(v, 0xC0) else 'u8', m8, n8, {}, {}
    if 4 <= c <= 40 and 2 + 2*c <= g <= 2 + 2*c + 4:
        v = rd(b, a+2, 'u16', c); w = rd(b, a+2, 's16', c)
        if mono(v) or mono(w): return None                # an axis
        return a, a+2, 's16' if sgn(v, 0xC000) else 'u16', 1, c, {}, None
for a, l in sorted(refs.items()):
    if a in own or not any(k == 'addr' for _, k in l) or a % 2 and b[a] > 40: continue
    us = {E.fof(q) for q, k in l if k == 'addr'}
    o = probe(a, us)
    if o:
        h, da, t, rows, cols, x, y = o
        if h in FIX: fx, fy = FIX[h]; add(h, da, t, rows, cols, fx, fy, us); claim(h, da - h, 'ax'); found.append(da); continue
        add(h, da, t, rows, cols, dict(n=rows if rows > 1 else cols), dict(n=cols) if rows > 1 else None, us, unc=True); claim(h, da - h, 'ax'); found.append(da)
# ---- borrow: an unresolved axis of n points directly in front of the table
def shape_ok(z, n): return z and z.get('n') == n
out = []
for d in sorted(tabs.values(), key=lambda d: d['a']):
    i = TAB.get(d['h'], {}); d['g'] = i.get('g') or group_of(d['h'])
    for k in ('n', 'c', 'note', 'risk'):
        if i.get(k): d[k] = i[k]
    if i.get('z'): d['z'] = list(i['z'])
    if not d['y']: d['y'] = None
    out.append(d)
for d in out:                                            # real overlaps only
    if any(isinstance(e, dict) and e is not d for q in range(d['a'], d['a'] + d['nx']*d['ny']*SZ[d['t']]) for e in own.get(q, [])): d['unc'] = 1
    elif d['a'] in found: d.pop('unc', None); d['auto'] = 1
print('tables', len(out), 'main', n_main, 'from references', len(found), 'named', sum('n' in d for d in out), 'overlapping', ['%X' % d['a'] for d in out if d.get('unc')])
print('named but missing', ['%X' % a for a in TAB if a not in {d['h'] for d in out}])

# ---- single values
TY = {'lbz': 'u8', 'lhz': 'u16', 'lha': 's16', 'lwz': 'u32'}; parset = {q for p in PAR for q in range(p[0], p[0] + SZ[p[1]])}
raw = {}
for a, l in refs.items():
    if a in own: continue
    for q, k in l:
        if k in TY:
            e = raw.setdefault(a, [TY[k], set()]); e[1].add(E.fof(q))
            if SZ[TY[k]] > SZ[e[0]]: e[0] = TY[k]
scal = [[a, t, None, '%X' % max(us)] for a, (t, us) in sorted(raw.items())]
par = [dict(a=a, t=t, n=n, g=g, z=list(z), c=c, note=note) for a, t, n, g, z, c, note in PAR]
for p in par: print('  %05X %-34s auto %8.1f manual %8.1f %s  %s' % (p['a'], p['n'], rd(b, p['a'], p['t'], 1)[0]*p['z'][0], rd(B, p['a'], p['t'], 1)[0]*p['z'][0], p['z'][2], [k for _, k in E.xr.get(p['a'], [])][:2]))

# ---- half-way pedal map for the manual build: automatic values interpolated at the manual's own pedal points
pa, pm = rd(b, 0x3030A, 'u16', 21), rd(B, 0x3030A, 'u16', 21); assert rd(b, 0x250A4, 'u16', 18) == rd(B, 0x250A4, 'u16', 18)
def at(row, p):
    for i in range(20):
        if pa[i] <= p <= pa[i+1]: f = (p - pa[i]) / (pa[i+1] - pa[i]); return row[i] + (row[i+1] - row[i]) * f
q = {}
for a in (0x30344, 0x30B88):
    A_, M_ = rd(b, a, 'u16', 357), rd(B, a, 'u16', 357)
    q['%X' % a] = dict(at=[round(at(A_[r*21:r*21+21], pm[c])) for r in range(17) for c in range(21)], man=M_)
dtc = [rd(b, 0x65008 + 6*i, 'u16', 2) for i in range(534)]
K = json.load(open(os.path.join(ECU, '..', 'kesens', 'defs.json'), encoding='utf-8'))
data = dict(groups=[list(g) for g in GROUPS], vars={k: list(v) for k, v in VARS.items()}, tabs=out, par=par, raw=scal, pc=K['pc'], dtc=dict(at=0x65008, n=534, stock=dtc), ped=q, pedaxis=pm)
json.dump(data, open(os.path.join(ECU, 'defs.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('settings', len(par), 'single values', len(scal), 'size', os.path.getsize(os.path.join(ECU, 'defs.json')))
print(collections.Counter(d['g'] for d in out)); print('axes resolved', sum(bool(d[k] and (d[k].get('v') or d[k].get('s'))) for d in out for k in 'xy'), 'of', sum(bool(d[k]) for d in out for k in 'xy'))
