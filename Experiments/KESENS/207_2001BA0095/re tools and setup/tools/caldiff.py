"""Semantic calibration diff between builds 2001B30083 (old) and 2001BA0095 (new).

Calibration addresses are paired through code: for every pair of matched
functions, the k-th calibration reference in the new function corresponds to
the k-th reference in the old one. Values are then compared.
Writes out/cal_diff.txt and out/cal_addrmap.json
"""
import os, pickle, json, collections, struct, difflib, re

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths; HERE = paths.ROOT
NEW = pickle.load(open(os.path.join(HERE, 'out', 'state.pkl'), 'rb'))
OLD = pickle.load(open(os.path.join(HERE, 'out_B30083', 'state.pkl'), 'rb'))
dn = open(paths.NEW_BIN, 'rb').read()
do = open(paths.OLD_BIN, 'rb').read()
fmap = {int(k, 16): int(v, 16) for k, v in json.load(open(os.path.join(HERE, 'out', 'func_map.json'))).items()}
cat = json.load(open(os.path.join(HERE, 'out', 'calibration_catalog.json')))
B = 0x80000000


def is_cal(a): return 0x80020000 <= a < 0x80040000


def cal_refs_by_pc(S):
    r = collections.defaultdict(list)
    for ea, sites in S['data_refs'].items():
        if isinstance(ea, int) and is_cal(ea):
            for pc, k in sites:
                r[pc].append((ea, k))
    return r


RN, RO = cal_refs_by_pc(NEW), cal_refs_by_pc(OLD)


def bodies(S):
    by = collections.defaultdict(list)
    for pc, f in S['owner'].items():
        by[f].append(pc)
    return {f: sorted(p) for f, p in by.items()}


BN, BO = bodies(NEW), bodies(OLD)
NUM = re.compile(r'#?-?0x[0-9a-f]+|#?-?\b\d+\b')


def nk(S, pc):
    s, mn, ops = S['insns'][pc]
    return mn + ' ' + NUM.sub('N', ops)


# access width per new address (from load mnemonics)
WIDTH = {'ld.b': 1, 'ld.bu': 1, 'ld.h': 2, 'ld.hu': 2, 'ld.w': 4, 'ld.a': 4, 'ld.d': 8}
width = {}
votes = collections.Counter()
for f, g in fmap.items():
    if f not in BN or g not in BO:
        continue
    a, b = BN[f], BO[g]
    sm = difflib.SequenceMatcher(None, [nk(NEW, p) for p in a], [nk(OLD, p) for p in b], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal':
            continue
        for k in range(i2 - i1):
            pn, po = a[i1 + k], b[j1 + k]
            ln = sorted(e for e, kk in RN.get(pn, []) if kk != 'ptr')
            lo = sorted(e for e, kk in RO.get(po, []) if kk != 'ptr')
            if len(ln) == len(lo):
                mn = NEW['insns'][pn][1]
                for x, y in zip(ln, lo):
                    votes[(x, y)] += 1
                    if mn in WIDTH:
                        width[x] = max(width.get(x, 0), WIDTH[mn])

# resolve: each new address -> most voted old address
best = {}
for (x, y), c in votes.items():
    if x not in best or c > best[x][1]:
        best[x] = (y, c)
amap = {x: y for x, (y, c) in best.items()}

# object sizes from the catalogue (maps/curves/axes); otherwise access width
size = {}
for o in cat:
    size[o['addr']] = max(1, o['end'] - o['addr'])
for x in amap:
    if x not in size:
        size[x] = width.get(x, 2)

kp = json.load(open(os.path.join(HERE, 'out', 'maps.json')))
kpn = collections.defaultdict(list)
for m in kp:
    kpn[B + m['data']].append(m['name'])
catn = {o['addr']: o for o in cat}

rows = []
for x, y in sorted(amap.items()):
    n = size[x]
    vn = dn[x - B:x - B + n]
    vo = do[y - B:y - B + n]
    if vn != vo:
        rows.append((x, y, n, vn, vo))


def fmt(b, w):
    if w == 2 and len(b) % 2 == 0:
        return ' '.join(str(v) for v in struct.unpack('<%dH' % (len(b) // 2), b))
    if w == 4 and len(b) % 4 == 0:
        return ' '.join('%08X' % v for v in struct.unpack('<%dI' % (len(b) // 4), b))
    return ' '.join(str(v) for v in b)


users = collections.defaultdict(set)
for ea, sites in NEW['data_refs'].items():
    if isinstance(ea, int):
        for pc, k in sites:
            users[ea].add(NEW['owner'].get(pc))

with open(os.path.join(HERE, 'out', 'cal_diff.txt'), 'w') as fo:
    fo.write('Changed calibration values (paired via code).  new_addr(file) old_addr(file) size  users\n')
    for x, y, n, vn, vo in rows:
        o = catn.get(x)
        w = o['width'] if o and o.get('width') else width.get(x, 1)
        desc = ''
        if o:
            desc = '%s %s %sx%s %s' % (o['kind'], o['lib'], o.get('nx'), o.get('ny'), '; '.join(o['kp_names']))
        fo.write('\nNEW %05X  OLD %05X  %4d B  users=%s  %s\n' % (
            x - B, y - B, n, ','.join('%X' % u for u in sorted(filter(None, users.get(x, ()))))[:60], desc))
        if n <= 64:
            fo.write('   old: %s\n   new: %s\n' % (fmt(vo, w), fmt(vn, w)))
json.dump({'%X' % x: '%X' % y for x, y in amap.items()}, open(os.path.join(HERE, 'out', 'cal_addrmap.json'), 'w'))
print('paired cal addresses', len(amap), 'changed', len(rows))
