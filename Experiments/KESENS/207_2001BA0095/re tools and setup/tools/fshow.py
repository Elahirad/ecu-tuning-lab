"""Show unified diff of one function between builds.
usage: python fshow.py NEWADDR [OLDADDR]"""
import sys, os, pickle, json, re, difflib, collections
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths; HERE = paths.ROOT
NEW = pickle.load(open(os.path.join(HERE, 'out', 'state.pkl'), 'rb'))
OLD = pickle.load(open(os.path.join(HERE, 'out_B30083', 'state.pkl'), 'rb'))
fm = json.load(open(os.path.join(HERE, 'out', 'func_map.json')))
f = int(sys.argv[1], 16)
g = int(sys.argv[2], 16) if len(sys.argv) > 2 else int(fm['%X' % f], 16)
NUM = re.compile(r'#?-?0x[0-9a-f]+')

def body(S, fn):
    refs = collections.defaultdict(list)
    pcs = sorted(pc for pc, o in S['owner'].items() if o == fn)
    out = []
    for pc in pcs:
        mn, ops = S['insns'][pc][1], S['insns'][pc][2]
        out.append((pc, mn, ops))
    return out

def norm(i):
    mn, ops = i[1], i[2]
    if mn.startswith('j') or mn in ('call', 'loop'):
        ops = NUM.sub('L', ops)
    return mn + ' ' + ops

bn, bo = body(NEW, f), body(OLD, g)
sm = difflib.SequenceMatcher(None, [norm(i) for i in bo], [norm(i) for i in bn], autojunk=False)
print('old %08X  ->  new %08X' % (g, f))
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        if i2 - i1 > 6:
            for k in range(i1, i1 + 2):
                print('   %08X %08X  %-8s %s' % (bo[k][0], bn[j1 + k - i1][0], bo[k][1], bo[k][2]))
            print('   ... %d equal ...' % (i2 - i1 - 4))
            for k in range(i2 - 2, i2):
                print('   %08X %08X  %-8s %s' % (bo[k][0], bn[j1 + k - i1][0], bo[k][1], bo[k][2]))
        else:
            for k in range(i1, i2):
                print('   %08X %08X  %-8s %s' % (bo[k][0], bn[j1 + k - i1][0], bo[k][1], bo[k][2]))
        continue
    for k in range(i1, i2):
        print(' - %08X           %-8s %s' % (bo[k][0], bo[k][1], bo[k][2]))
    for k in range(j1, j2):
        print(' +          %08X  %-8s %s' % (bn[k][0], bn[k][1], bn[k][2]))
