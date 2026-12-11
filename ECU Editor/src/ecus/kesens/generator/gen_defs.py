"""Extract every table / axis / scalar of KESENS_207 2001BA0095 for the editor.
Input: out/state_ext.pkl in Experiments/KESENS/.../re tools and setup (made by run_ext.py).  Output: defs_raw.pkl.
Storage rule (from the lookup code 0x800B8C98/CE8): Z[ix*ny + iy] - second axis contiguous."""
import sys, os, json, struct, pickle, collections
HERE = os.path.dirname(os.path.abspath(__file__)); RE = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..', 'Experiments', 'KESENS', '207_2001BA0095', 're tools and setup')); BINS = os.path.join(RE, '..', 'bins')
sys.path.insert(0, os.path.join(RE, 'tools')); sys.argv = ['x']
from analyze_ext import LIB, fold
B = 0x80000000
d = open(os.path.join(BINS, 'KESENS_207_2001BA0095.bin'), 'rb').read()
S = pickle.load(open(os.path.join(RE, 'out', 'state_ext.pkl'), 'rb'))
SZ = dict(u8=1, s8=1, u16=2, s16=2)
def u8(a): return d[a]
def u16(a): return struct.unpack_from('<H', d, a)[0]
def rd(a, t, n): return list(struct.unpack_from('<%d%s' % (n, {'u8':'B','s8':'b','u16':'H','s16':'h'}[t]), d, a))
def cal(v):
    if isinstance(v, int):
        v = fold(v)
        if B + 0x20000 <= v < B + 0x40000: return v - B
def mem(v): return v[1] if isinstance(v, tuple) and v[0] == 'mem' else None
def ram(v):
    m = mem(v)
    return '%X' % m if m and (m >> 28) == 0xD else None
def calmem(v):
    m = mem(v); return cal(m) if m else None

# distributions stored in RAM -> possible axes
dist = collections.defaultdict(set); axin = collections.defaultdict(collections.Counter); axt = {}
for pc, f, t, a in S['lib_calls']:
    n, role = LIB[t]
    if role == 'search' and cal(a['a4']) is not None:
        ad = cal(a['a4']); axt[ad] = 'u8' if n == 'axis_u8' else 'u16'
        v = ram(a['d4'])
        if v: axin[ad][v] += 1
for ea, s in S['dist_stores'].items():
    for ax, inp in s:
        if cal(ax) is not None: dist[ea].add(cal(ax))
def axis(ad, t=None, n=None, hdr=True, var=None):
    """hdr: ad points at [n][pts]"""
    t = t or axt.get(ad)
    if hdr:
        n = u8(ad) if SZ[t] == 1 else u16(ad); pa = ad + SZ[t]
    else: pa = ad
    if not var and ad in axin: var = axin[ad].most_common(1)[0][0]
    return dict(a=pa, n=n, t=t, v=var)
GEAR = 0xD00043BC
T = {}; bad = []
def add(za, zt, nx, ny, x, y, f, pc, kind, span, unc=False, step=False):
    if nx is None or ny is None or not (1 <= nx <= 33) or not (1 <= ny <= 33): bad.append((hex(za), kind, nx, ny, '%X' % f)); return
    if nx * ny > 1 and any(ax and ax.get('a') and any(p >= q for p, q in zip(rd(ax['a'], ax['t'], ax['n']), rd(ax['a'], ax['t'], ax['n'])[1:])) and not step and kind not in ('x',) and len(set(rd(ax['a'], ax['t'], ax['n']))) < 2 for ax in (x, y)):
        bad.append((hex(za), kind + ' const axis', nx, ny, '%X' % f)); return
    o = T.setdefault((za, nx, ny), dict(a=za, zt=zt, nx=nx, ny=ny, x=x, y=y, kind=kind, start=span, users=set(), unc=unc, step=step))
    for k in ('x', 'y'):
        ax = dict(x=x, y=y)[k]
        if o[k] and ax and not o[k].get('v'): o[k]['v'] = ax.get('v')
        if not o[k]: o[k] = ax
    o['users'].add(f)
def pick(dv, need_n=None):
    """axis from a distribution argument"""
    if isinstance(dv, tuple) and dv[0] == 'dist': return axis(cal(dv[1]), var=ram(dv[2])) if cal(dv[1]) is not None else None, False
    m = mem(dv)
    if m == GEAR: return dict(a=None, n=8, t=None, v='D000149E', idx=1), False
    c = sorted(dist.get(m, ())) if m else []
    if need_n: c = [q for q in c if (u8(q) if axt[q] == 'u8' else u16(q)) == need_n] or c
    if not c: return None, True
    return axis(c[0]), len(c) > 1
for pc, f, t, a in S['lib_calls']:
    n, role = LIB[t]
    z = cal(a['a4'])
    if role == 'curve' and z is not None:
        x, unc = pick(a['d4'])
        if not x: bad.append((hex(z), n, 'noaxis', '%X' % f, str(a['d4']))); continue
        add(z, n.rsplit('_', 1)[1], x['n'], 1, x, None, f, pc, 'curve', z, unc)
    elif role == 'map' and z is not None:
        ya = calmem(a['d4']); need = None; y = None
        if ya is not None:
            if ya in axt: need = axis(ya)['n']; y = axis(ya)
            else: need = u8(ya) if ya != 0x2D565 else 8
        elif isinstance(a['d4'], int): need = a['d4']
        if y is None: y, u2 = pick(a['d6'], need)
        if y is None and need: y = dict(a=None, n=need, t=None, v=None, idx=1)
        x, unc = pick(a['d5'])
        if not x or not y: bad.append((hex(z), n, 'noaxis', '%X' % f, str(a['d4']), str(a['d5']), str(a['d6']))); continue
        add(z, n.rsplit('_', 1)[1], x['n'], y['n'], x, y, f, pc, 'map', z, unc)
    elif role == 'kl' and z is not None and n.startswith('KL'):
        v = ram(a['d4'])
        if n in ('KL_u8u8', 'KL_u8s8', 'KL_step_u8u16'):
            k = u8(z); zt = 's8' if n.endswith('s8') else 'u8'
            add(z + 1 + k, zt, k, 1, axis(z + 1, 's8' if n == 'KL_u8s8' else 'u8', k, False, v), None, f, pc, 'curve', z, step='step' in n)
        else:
            k = u16(z); tt = 's16' if n == 'KL_s16s16' else 'u16'
            add(z + 2 + 2 * k, tt, k, 1, axis(z + 2, tt, k, False, v), None, f, pc, 'curve', z, step='step' in n)
    elif role == 'kf' and z is not None:
        vx, vy = ram(a['d4']), ram(a['d5'])
        if n in ('KF_u8u8u8', 'KF_step_u8'):
            nx, ny = u8(z), u8(z + 1); add(z + 2 + nx + ny, 'u8', nx, ny, axis(z + 2, 'u8', nx, False, vx), axis(z + 2 + nx, 'u8', ny, False, vy), f, pc, 'map', z, step='step' in n)
        else:
            nx, ny = u16(z), u16(z + 2); at = 's16' if n == 'KF_s16' else 'u16'; zt = 's16' if n != 'KF_u16_inline' else 'u16'
            add(z + 4 + 2 * nx + 2 * ny, zt, nx, ny, axis(z + 4, at, nx, False, vx), axis(z + 4 + 2 * nx, at, ny, False, vy), f, pc, 'map', z)
    elif role == 'cx' and z is not None and cal(a['a5']) is not None:
        _, xt, zt = n.split(':'); na = calmem(a['d4'])
        k = u8(na) if na is not None else (u8(z - 1) or u8(z - 2)); unc = na is None
        if na is None: k = (cal(a['a5']) - z) // SZ[xt]
        add(cal(a['a5']), zt, k, 1, axis(z, xt, k, False, ram(a['d5'])), None, f, pc, 'curve', na if na is not None else z, unc)
    elif role == 'mx' and z is not None and cal(a['a5']) is not None and cal(a['a6']) is not None:
        _, xt, yt, zt = n.split(':'); na, nb = calmem(a['d4']), calmem(a['d5'])
        nx = u8(na) if na else (cal(a['a5']) - z) // SZ[xt]; ny = u8(nb) if nb else (cal(a['a6']) - cal(a['a5'])) // SZ[yt]
        add(cal(a['a6']), zt, nx, ny, axis(z, xt, nx, False, ram(a['d6'])), axis(cal(a['a5']), yt, ny, False, ram(a['d7'])), f, pc, 'map', na or z)
tabs = sorted(T.values(), key=lambda o: o['a'])
for o in tabs: o['end'] = o['a'] + o['nx'] * o['ny'] * SZ[o['zt']]
# cleaning: monotonic axes, overlaps
def mono(ax):
    if not ax or not ax.get('a'): return True
    p = rd(ax['a'], ax['t'], ax['n']); return all(q >= r for q, r in zip(p[1:], p)) and (len(p) < 2 or p[-1] > p[0])
ok = [o for o in tabs if mono(o['x']) and mono(o['y'])]
print('tables', len(tabs), 'monotone', len(ok)); 
for o in tabs:
    if o not in ok: print('  nonmono %X %sx%s users %s' % (o['a'], o['nx'], o['ny'], ['%X' % u for u in o['users']]))
print('bad', len(bad))
for b in sorted(set(map(str, bad))): print('  ', b)
claim = {}
for o in ok:
    for q in range(o['a'], o['end']): claim.setdefault(q, []).append(o)
ov = set()
for q, l in claim.items():
    if len(l) > 1: ov.add(tuple(sorted((p['a'], p['nx'], p['ny'], p['unc']) for p in l)))
print('overlaps'); [print('  ', [('%X' % a, n, m, u) for a, n, m, u in x]) for x in sorted(ov)]
pickle.dump((ok, {k: dict(v) for k, v in axin.items()}, axt), open(os.path.join(HERE, 'defs_raw.pkl'), 'wb'))
