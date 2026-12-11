"""defs_raw.pkl + content.py -> defs.json (run gen_defs.py first)."""
import os, sys, json, struct, pickle, collections
HERE = os.path.dirname(os.path.abspath(__file__)); RE = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..', 'Experiments', 'KESENS', '207_2001BA0095', 're tools and setup')); BINS = os.path.join(RE, '..', 'bins'); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(RE, 'tools'))
from content import *
N = open(os.path.join(BINS, 'KESENS_207_2001BA0095.bin'), 'rb').read()
O = open(os.path.join(BINS, 'KESENS_207_2001B30083.bin'), 'rb').read()
ok, axin, axt = pickle.load(open(os.path.join(HERE, 'defs_raw.pkl'), 'rb'))
S = pickle.load(open(os.path.join(RE, 'out', 'state_ext.pkl'), 'rb'))
SZ = dict(u8=1, s8=1, u16=2, s16=2, u32=4)
def rd(b, a, t, n): return list(struct.unpack_from('<%d%s' % (n, {'u8':'B','s8':'b','u16':'H','s16':'h','u32':'I'}[t]), b, a))
B = 0x80000000
# --- old-build shift: windowed mode of the code-paired addresses
am = {int(k, 16) - B: int(v, 16) - B for k, v in json.load(open(os.path.join(RE, 'out', 'cal_addrmap.json'))).items()}
ks = sorted(am); sh = [k - am[k] for k in ks]; seg = []
for i, k in enumerate(ks):
    m = collections.Counter(sh[max(0, i-12):i+13]).most_common(1)[0][0]
    if not seg or seg[-1][1] != m: seg.append([k, m])
def segsh(a):
    r = 0
    for k, s in seg:
        if k <= a: r = s
    return r
print('segments', [(hex(a), hex(s)) for a, s in seg])
SECLO, SECHI = 0x26370, 0x26A90      # region where the pairing is ambiguous
def oldaxis(ax):
    h = ax['a'] - SZ[ax['t']]
    return ax['a'] - ((h - am[h]) if h in am and not SECLO <= h < SECHI else segsh(ax['a']))
def hdr_ok(o, old):
    d = o['a'] - old
    for ax in (o['x'], o['y']):
        if ax and ax.get('a'):
            oa = ax['a'] - d if o['start'] <= ax['a'] <= o['a'] else oldaxis(ax)
            p = rd(O, oa, ax['t'], ax['n'])
            if any(q < r for q, r in zip(p[1:], p)) or p[0] == p[-1]: return False
    if o['start'] < o['a'] and o['x'] and o['x'].get('a'):
        h = o['x']['a'] - o['start']
        if h > 0 and O[o['start']-d:o['start']-d+h] != N[o['start']:o['start']+h]: return False
    return True
defs = []
def mk(o):
    a = o['a']; cand = [k - am[k] for k in (o['start'], a) if k in am] + [segsh(a) + q for q in (0, 2, -2)]
    old = next((a - s for s in cand if hdr_ok(o, a - s)), None)
    t = TAB.get(a, {})
    def axd(ax):
        if not ax: return None
        r = dict(n=ax['n'], v=ax.get('v'))
        if ax.get('a'):
            inside = o['start'] <= ax['a'] < a
            r.update(a=ax['a'], t=ax['t'], o=None if old is None else (ax['a'] - (a - old) if inside else oldaxis(ax)))
            if not inside: r['sh'] = 1
        return r
    g = t.get('g') or next((g for lo, hi, g in RANGES if lo <= a < hi), 'unk')
    x, y = axd(o['x']), axd(o['y'])
    if t.get('yv') and y: y['s'] = list(t['yv'])
    d = dict(a=a, o=old, t=o['zt'], nx=o['nx'], ny=o['ny'], x=x, y=y, g=g, u=['%X' % u for u in sorted(o['users'])][:4])
    if o['unc']: d['unc'] = 1
    if o.get('step'): d['st'] = 1
    for k in ('n', 'c', 'note', 'risk'):
        if t.get(k): d[k] = t[k]
    if t.get('z'): d['z'] = list(t['z'])
    defs.append(d)
def ax(a, t, n, v): return dict(a=a, n=n, t=t, v=v)
have = {o['a'] for o in ok}; gear = dict(a=None, n=8, t=None, v='D000149E')
man = [(z, 'u16', 16, 12, ax(0x2C82E, 'u16', 16, 'D0000C62'), ax(0x2C814, 'u16', 12, 'D0000B1E'), z, 0x8009E488) for z in (0x2BF12, 0x2C092, 0x2C212, 0x2C392, 0x2C512)]
man += [(0x2D270, 'u16', 8, 1, dict(gear), None, 0x2D270, 0x800A03D2), (0x2D250, 'u8', 8, 1, dict(gear), None, 0x2D250, 0x800A03D2), (0x2D1EA, 'u16', 8, 1, dict(gear), None, 0x2D1EA, 0x800A03D2),
        (0x26014, 'u16', 16, 12, ax(155612, 'u16', 16, None), ax(155644, 'u16', 12, None), 155608, 0x80068858)]
for z, zt, nx, ny, x, y, st, us in man:
    if z not in have: ok.append(dict(a=z, zt=zt, nx=nx, ny=ny, x=x, y=y, start=st, users={us}, unc=False))
ok.sort(key=lambda o: o['a']); cl = {}
for o in ok:
    for q in range(o['a'], o['a'] + o['nx']*o['ny']*SZ[o['zt']]): cl.setdefault(q, []).append(o)
for l in cl.values():
    if len(l) > 1:
        for o in l: o['unc'] = True
for o in ok: mk(o)
print('tables', len(defs), 'no old address', [hex(d['a']) for d in defs if d['o'] is None])
print('named but missing', [hex(a) for a in TAB if a not in {d['a'] for d in defs}])
def oldof(a):
    if SECLO <= a < SECHI and not (a in am and am[a] == a - segsh(a)): return None
    return a - segsh(a)
par = [dict(a=a, o=oldof(a), t=t, n=n, g=g, z=list(z), c=c, note=note) for a, t, n, g, z, c, note in PAR]
for p in par: print('  par %05X %-45s new=%s old=%s' % (p['a'], p['n'], rd(N, p['a'], p['t'], 1)[0], rd(O, p['o'], p['t'], 1)[0] if p['o'] else None))
chk = {0x2D1E8:(200,800),0x2D20C:(255,116),0x22602:(200,1200),0x2D85C:(0,1),0x29D32:(50176,44032),0x29D34:(0,150),0x28A2E:(20480,19200),0x28A32:(19200,19200),0x28B46:(19200,19201),0x28B48:(5120,4864),0x2D095:(120,255)}
for p in par:
    if p['a'] in chk: assert (rd(O, p['o'], p['t'], 1)[0], rd(N, p['a'], p['t'], 1)[0]) == chk[p['a']], hex(p['a'])
td = {d['a']: d for d in defs}
for a in (0x2BD92, 0x2BF12, 0x2E018, 0x2CAC0, 0x2AFE8, 0x2B2EC):
    d = td[a]; k = d['nx']*d['ny']*SZ[d['t']]; assert O[d['o']:d['o']+k] == N[a:a+k], hex(a)
used = set()
for d in defs:
    used.update(range(d['a'], d['a'] + d['nx']*d['ny']*SZ[d['t']]))
    for q in ('x', 'y'):
        if d[q] and d[q].get('a'): used.update(range(d[q]['a'] - SZ[d[q]['t']], d[q]['a'] + d[q]['n']*SZ[d[q]['t']]))
TY = {'ld.b':'s8','ld.bu':'u8','ld.h':'s16','ld.hu':'u16','ld.w':'u32'}; raw = {}
for ea, sites in S['data_refs'].items():
    if not isinstance(ea, int) or not B + 0x20000 <= ea < B + 0x3FF00: continue
    a = ea - B
    if a in used: continue
    for pc, k in sorted(sites):
        mn = S['insns'][pc][1]
        if k == 'ld' and mn in TY:
            e = raw.setdefault(a, [TY[mn], set()]); e[1].add(S['owner'].get(pc) or 0)
            if SZ[TY[mn]] > SZ[e[0]]: e[0] = TY[mn]
scal = [[a, t, oldof(a), '%X' % max(us)] for a, (t, us) in sorted(raw.items())]
print('params', len(par), 'raw scalars', len(scal), 'no old', sum(s[2] is None for s in scal))
t = td[0x29C46]
data = dict(groups=[list(g) for g in GROUPS], vars={k: list(v) for k, v in VARS.items()}, tabs=defs, par=par, raw=scal, seg=seg, sec=[SECLO, SECHI],
            pc={str(k): v for k, v in PCODES.items()}, dtc=dict(cls=0x20B8C, code=0x21D14, n=269), o29C46=list(O[t['o']:t['o']+192]), o29B3A=rd(O, 0x29B06, 'u16', 9))
json.dump(data, open(os.path.join(HERE, '..', 'defs.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(os.path.getsize(os.path.join(HERE, '..', 'defs.json')), collections.Counter(d['g'] for d in defs))
# how much does the diff explain
diff = [d for d in defs if d['o'] is not None and N[d['a']:d['a']+d['nx']*d['ny']*SZ[d['t']]] != O[d['o']:d['o']+d['nx']*d['ny']*SZ[d['t']]]]
print('tables differing', [('%X' % d['a'], d.get('n', '')) for d in diff])
