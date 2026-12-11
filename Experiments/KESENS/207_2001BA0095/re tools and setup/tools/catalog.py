"""Build a catalogue of calibration objects (axes, curves, maps) from the
library call sites found by analyze.py, and join it with the WinOLS mappack."""
import os, sys, pickle, json, struct, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import OUT, BASE, LIB, data, fold

S = pickle.load(open(os.path.join(OUT, 'state.pkl'), 'rb'))
maps_kp = json.load(open(os.path.join(OUT, 'maps.json')))


def u8(a): return data[fold(a) - BASE]
def u16(a): return struct.unpack_from('<H', data, fold(a) - BASE)[0]
def s16(a): return struct.unpack_from('<h', data, fold(a) - BASE)[0]
def isint(v): return isinstance(v, int)
def is_cal(a): return isint(a) and 0x80020000 <= fold(a) < 0x80040000


def axis_info(addr, width):
    if not is_cal(addr):
        return None
    if width == 1:
        n = u8(addr); pts = [u8(addr + 1 + i) for i in range(min(n, 64))]
    else:
        n = u16(addr); pts = [u16(addr + 2 + 2 * i) for i in range(min(n, 64))]
    if not 1 <= n <= 64:
        return None
    return dict(addr=fold(addr), n=n, width=width, pts=pts)


def resolve_dist(v):
    """Return (axis_addr, input) for a distribution argument."""
    if isinstance(v, tuple) and v[0] == 'dist':
        return v[1], v[2]
    if isinstance(v, tuple) and v[0] == 'mem':
        s = S['dist_stores'].get(v[1])
        if s:
            ax, inp = sorted(s, key=str)[0]
            return ax, inp
    return None, None


def var(v):
    if isinstance(v, tuple) and v[0] == 'mem':
        return '0x%08X' % v[1]
    if isinstance(v, tuple) and v[0] == 'dist':
        return 'dist(%s)' % (('0x%X' % v[1]) if isint(v[1]) else '?')
    if isint(v):
        return '#0x%X' % v
    return None


axes = {}
objs = {}   # data addr -> object


def add_obj(addr, **kw):
    addr = fold(addr)
    o = objs.setdefault(addr, dict(addr=addr, users=set(), sites=set()))
    for k, v in kw.items():
        if v is not None and o.get(k) is None:
            o[k] = v
    return o


for pc, func, tgt, args in S['lib_calls']:
    name, role = LIB[tgt]
    a4 = args.get('a4')
    if role == 'search':
        w = 1 if name.endswith('u8') else 2
        ax = axis_info(a4, w)
        if ax:
            a = axes.setdefault(ax['addr'], dict(ax, inputs=set(), users=set()))
            if var(args.get('d4')):
                a['inputs'].add(var(args.get('d4')))
            a['users'].add(func)
    elif role == 'curve' and is_cal(a4):
        ax, inp = resolve_dist(args.get('d4'))
        o = add_obj(a4, kind='curve', lib=name, xaxis=fold(ax) if isint(ax) else None,
                    xin=var(inp) if inp is not None else None)
        o['users'].add(func); o['sites'].add(pc)
    elif role == 'map' and is_cal(a4):
        axx, inx = resolve_dist(args.get('d5'))
        axy, iny = resolve_dist(args.get('d6'))
        o = add_obj(a4, kind='map', lib=name,
                    xaxis=fold(axx) if isint(axx) else None, yaxis=fold(axy) if isint(axy) else None,
                    xin=var(inx) if inx is not None else None, yin=var(iny) if iny is not None else None)
        o['users'].add(func); o['sites'].add(pc)
    elif role in ('kl', 'kf') and is_cal(a4):
        o = add_obj(a4, kind=role.upper() + '_inline', lib=name,
                    xin=var(args.get('d4')), yin=var(args.get('d5')) if role == 'kf' else None)
        o['users'].add(func); o['sites'].add(pc)

# --- dimensions / element width
WID = {'u8': 1, 's8': 1, 'u16': 2, 's16': 2}
for o in objs.values():
    lib = o['lib']
    if o['kind'] in ('map', 'curve'):
        w = WID[lib.rsplit('_', 1)[1]]
        o['width'] = w
        o['signed'] = lib.rsplit('_', 1)[1].startswith('s')
        nx = axes.get(o.get('xaxis'), {}).get('n') if o.get('xaxis') else None
        ny = axes.get(o.get('yaxis'), {}).get('n') if o.get('yaxis') else None
        o['nx'], o['ny'] = nx, (ny if o['kind'] == 'map' else 1)
    elif lib.startswith('KL_u8'):
        n = u8(o['addr']); o.update(nx=n, ny=1, width=1, signed=lib.endswith('s8'))
        o['xaxis_inline'] = o['addr'] + 1
    elif lib in ('KL_u16u16', 'KL_s16s16', 'KL_step_u16'):
        n = u16(o['addr']); o.update(nx=n, ny=1, width=2, signed=lib.startswith('KL_s'))
    elif lib == 'KL_step_u8u16':
        n = u8(o['addr']); o.update(nx=n, ny=1, width=2, signed=False)
    elif lib == 'KF_u8u8u8':
        o.update(nx=u8(o['addr']), ny=u8(o['addr'] + 1), width=1, signed=False)
    elif lib in ('KF_s16', 'KF_u16_inline'):
        o.update(nx=u16(o['addr']), ny=u16(o['addr'] + 2), width=2, signed=lib == 'KF_s16')


# sanity: drop objects with implausible dimensions
for k in [k for k, o in objs.items() if not (1 <= (o.get('nx') or 1) <= 64 and 1 <= (o.get('ny') or 1) <= 64)]:
    objs.pop(k)

# maps/curves whose distribution args were not resolved on this path:
# inherit axes from a sibling object used by the same function with the same routine
for o in objs.values():
    if o['kind'] in ('map', 'curve') and o.get('nx') is None:
        for p in objs.values():
            if p is not o and p['lib'] == o['lib'] and p.get('nx') and set(p['users']) & set(o['users']):
                for k in ('xaxis', 'yaxis', 'xin', 'yin', 'nx', 'ny'):
                    o[k] = p.get(k)
                o['inferred'] = True
                break


def obj_span(o):
    """Byte range [lo, hi) covering header, axes and data (best effort)."""
    nx, ny, w = o.get('nx') or 1, o.get('ny') or 1, o.get('width') or 1
    a = o['addr']
    if o['kind'] in ('map', 'curve'):
        return a, a + nx * ny * w
    if o['lib'] == 'KF_u8u8u8':
        return a, a + 2 + nx + ny + nx * ny
    if o['lib'] in ('KF_s16', 'KF_u16_inline'):
        return a, a + 4 + 2 * (nx + ny + nx * ny)
    if o['lib'] == 'KL_step_u8u16':
        return a, a + 2 + 4 * nx
    if w == 1:
        return a, a + 1 + 2 * nx
    return a, a + 2 + 4 * nx


# --- join with mappack
kp_by_addr = {}
for mp in maps_kp:
    kp_by_addr.setdefault(0x80000000 + mp['data'], []).append(mp)

rows = []
for o in sorted(objs.values(), key=lambda o: o['addr']):
    lo, hi = obj_span(o)
    names = []
    for mp in maps_kp:
        d = 0x80000000 + mp['data']
        if lo <= d < max(hi, lo + 1):
            names.append(mp['name'])
    o['kp_names'] = sorted(set(names))
    o['end'] = hi
    rows.append(o)

# KP maps not matched by any lib-call object
matched = {n for o in rows for n in o['kp_names']}

with open(os.path.join(OUT, 'calibration_catalog.txt'), 'w') as f:
    f.write('Calibration objects discovered from interpolation-library call sites\n')
    f.write('addr(file)  kind        lib              dims    w  X-axis(file)  X-input      Y-axis(file)  Y-input      users  mappack-name\n')
    for o in rows:
        dims = '%sx%s' % (o.get('nx'), o.get('ny'))
        def fa(x): return ('0x%05X' % (x - BASE)) if isint(x) else '-'
        f.write('%-11s %-11s %-16s %-7s %-2s %-13s %-12s %-13s %-12s %-6s %s\n' % (
            fa(o['addr']), o['kind'], o['lib'], dims, o.get('width'),
            fa(o.get('xaxis')), o.get('xin') or '-', fa(o.get('yaxis')), o.get('yin') or '-',
            ','.join('%X' % u for u in sorted(o['users']))[:40], '; '.join(o['kp_names'])))
    f.write('\nAxes (shared breakpoint vectors)\n')
    for a in sorted(axes.values(), key=lambda a: a['addr']):
        f.write('0x%05X n=%-2d w=%d inputs=%s pts=%s\n' % (a['addr'] - BASE, a['n'], a['width'],
                                                        ','.join(sorted(a['inputs'])) or '-', a['pts']))

json.dump([{k: (sorted(v) if isinstance(v, set) else v) for k, v in o.items()} for o in rows],
          open(os.path.join(OUT, 'calibration_catalog.json'), 'w'), indent=1)
json.dump({('0x%X' % k): dict(v, inputs=sorted(v['inputs']), users=sorted(v['users']))
           for k, v in axes.items()}, open(os.path.join(OUT, 'axes.json'), 'w'), indent=1)

kinds = collections.Counter(o['kind'] for o in rows)
print('objects', len(rows), dict(kinds), 'axes', len(axes))
print('mappack maps matched', len(matched), 'of', len({m['name'] for m in maps_kp}), 'names')
print('unmatched mappack entries:', [(m['name'], hex(m['data'])) for m in maps_kp if m['name'] not in matched])
