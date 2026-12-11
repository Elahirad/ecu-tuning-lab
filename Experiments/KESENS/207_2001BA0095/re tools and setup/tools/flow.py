"""RAM dataflow helper: python flow.py VAR [depth]  -> forward chain of readers/writes."""
import sys, os, pickle, collections
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths; HERE = paths.ROOT
S = pickle.load(open(os.path.join(HERE, 'out', 'state.pkl'), 'rb'))
R = collections.defaultdict(set); W = collections.defaultdict(set)
for ea, sites in S['data_refs'].items():
    if isinstance(ea, int) and 0xD0000000 <= ea < 0xD0010000:
        for pc, k in sites:
            f = S['owner'].get(pc)
            if k == 'ld': R[ea].add(f)
            elif k == 'st': W[f].add(ea)
LIB = {0x800B8574: 'PT1', 0x800B85C4: 'PT1s', 0x800B8594: 'RAMP'}
filt = collections.defaultdict(list)
for pc, f, t, a in S['lib_calls']:
    if t in LIB: filt[f].append(LIB[t])
def show(v, depth, seen, ind=0):
    for f in sorted(R.get(v, ())):
        if f in seen: continue
        seen.add(f)
        outs = sorted(W.get(f, ()))
        print('  ' * ind + '%08X reads %08X -> writes %d vars %s %s' % (f, v, len(outs),
              ' '.join('%X' % o for o in outs[:8]), ('[' + ','.join(filt[f]) + ']') if f in filt else ''))
        if depth > 1:
            for o in outs[:12]:
                show(o, depth - 1, seen, ind + 1)
show(int(sys.argv[1], 16), int(sys.argv[2]) if len(sys.argv) > 2 else 1, set())
