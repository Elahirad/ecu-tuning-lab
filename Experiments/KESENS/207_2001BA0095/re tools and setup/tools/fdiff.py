"""Match functions between two analyzed builds and report logic changes.

Usage: python fdiff.py   (needs out/state.pkl and out_B30083/state.pkl)
Writes out/func_diff.txt
"""
import os, pickle, re, difflib, collections, json

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths; HERE = paths.ROOT
NEW = pickle.load(open(os.path.join(HERE, 'out', 'state.pkl'), 'rb'))
OLD = pickle.load(open(os.path.join(HERE, 'out_B30083', 'state.pkl'), 'rb'))

NUM = re.compile(r'-?0x[0-9a-f]+|-?\b\d+\b')


def bodies(S):
    by = collections.defaultdict(list)
    for pc, f in S['owner'].items():
        by[f].append(pc)
    out = {}
    for f, pcs in by.items():
        pcs.sort()
        out[f] = [(pc, S['insns'][pc][1], S['insns'][pc][2]) for pc in pcs]
    return out


def norm(ins, strict):
    mn, ops = ins[1], ins[2]
    if mn in ('call', 'j', 'jl', 'ja', 'calla') or mn.startswith('j') or mn == 'loop':
        ops = NUM.sub('N', ops)          # branch targets move between builds
    elif not strict:
        ops = NUM.sub('N', ops)
    else:
        # keep small immediates (logic constants), mask addresses/offsets
        ops = re.sub(r'0x[0-9a-f]{4,}', 'A', ops)
        ops = re.sub(r'\]#-?0x[0-9a-f]+', ']#O', ops)
    return mn + ' ' + ops


BN, BO = bodies(NEW), bodies(OLD)


def key(b, strict):
    return tuple(norm(i, strict) for i in b)


# 1) exact matches on loose normalization (unique hashes)
def index(B, strict):
    d = collections.defaultdict(list)
    for f, b in B.items():
        d[key(b, strict)].append(f)
    return d


iN, iO = index(BN, False), index(BO, False)
match = {}
for k, fs in iN.items():
    gs = iO.get(k, [])
    if len(fs) == len(gs) and fs:          # identical bodies: pair in address order
        for f, g in zip(sorted(fs), sorted(gs)):
            match[f] = g

# 2) fuzzy match the rest using order (builds keep function order) + similarity
unN = sorted(f for f in BN if f not in match)
usedO = set(match.values())
unO = sorted(f for f in BO if f not in usedO)
seqO = sorted(BO)
fuzzy = {}
usedF = set()
for f in sorted(unN, key=lambda f: -len(BN[f])):
    # estimate position in old build from nearest matched neighbours
    prev = max((m for m in match if m < f), default=None)
    guess = match[prev] + (f - prev) if prev else f
    best, bs = None, 0
    kn = key(BN[f], False)
    for g in unO:
        if abs(g - guess) > 0x3000 or g in usedF:
            continue
        r = difflib.SequenceMatcher(None, kn, key(BO[g], False), autojunk=False).ratio()
        if r > bs:
            best, bs = g, r
    if best is not None and bs >= 0.5:
        fuzzy[f] = (best, bs)
        usedF.add(best)

# 3) for matched pairs, detect changes in small constants (strict normalization)
const_changed = []
for f, g in match.items():
    if key(BN[f], True) != key(BO[g], True):
        const_changed.append((f, g))

with open(os.path.join(HERE, 'out', 'func_diff.txt'), 'w') as fo:
    fo.write('new_func  old_func  similarity  insns(new/old)\n')
    fo.write('== functions with changed logic (fuzzy matched) ==\n')
    for f, (g, r) in sorted(fuzzy.items()):
        fo.write('%08X  %08X  %.3f  %d/%d\n' % (f, g, r, len(BN[f]), len(BO[g])))
    fo.write('\n== new functions (no counterpart) ==\n')
    for f in unN:
        if f not in fuzzy:
            fo.write('%08X  %d insns\n' % (f, len(BN[f])))
    fo.write('\n== removed functions ==\n')
    gone = set(unO) - {g for g, r in fuzzy.values()}
    for g in sorted(gone):
        fo.write('%08X  %d insns\n' % (g, len(BO[g])))
    fo.write('\n== same structure, changed small constants ==\n')
    for f, g in sorted(const_changed):
        fo.write('%08X  %08X\n' % (f, g))

pairs = {f: g for f, g in match.items()}
pairs.update({f: g for f, (g, r) in fuzzy.items()})
json.dump({'%X' % f: '%X' % g for f, g in pairs.items()}, open(os.path.join(HERE, 'out', 'func_map.json'), 'w'))
print('exact', len(match), 'fuzzy', len(fuzzy), 'new-only', len(unN) - len(fuzzy),
      'removed', len(set(unO) - {g for g, r in fuzzy.values()}), 'const-changed', len(const_changed))
