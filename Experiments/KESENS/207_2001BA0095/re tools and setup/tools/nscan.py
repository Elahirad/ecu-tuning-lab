"""Find code that compares engine speed against calibration values.
usage: python nscan.py out|out_B30083 NMOT_ADDR"""
import sys, os, pickle, re, collections
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths; HERE = paths.ROOT
S = pickle.load(open(os.path.join(HERE, sys.argv[1], 'state.pkl'), 'rb'))
NM = int(sys.argv[2], 16)
refs = collections.defaultdict(list)
for ea, sites in S['data_refs'].items():
    if isinstance(ea, int):
        for pc, k in sites:
            refs[pc].append((ea, k))
pcs = sorted(S['insns'])
idx = {pc: i for i, pc in enumerate(pcs)}
CMP = re.compile(r'^(jlt|jge|lt|ge|min|max|jeq|jne|eq|ne|sub|subs)')
for pc in pcs:
    if not any(ea == NM and k == 'ld' for ea, k in refs.get(pc, [])):
        continue
    reg = S['insns'][pc][2].split(',')[0].strip()
    i = idx[pc]
    win = pcs[max(0, i - 6):i + 10]
    f = S['owner'][pc]
    calregs = {}
    hits = []
    for q in win:
        if S['owner'].get(q) != f:
            continue
        mn, ops = S['insns'][q][1], S['insns'][q][2]
        for ea, k in refs.get(q, []):
            if 0x80020000 <= ea < 0x80040000 and k == 'ld':
                calregs[ops.split(',')[0].strip()] = ea
        if CMP.match(mn) and reg in ops:
            others = [r for r in re.findall(r'd\d+', ops) if r != reg and r in calregs]
            if others:
                hits.append((q, mn, ops, calregs[others[0]]))
    for q, mn, ops, ea in hits:
        print('%08X func %08X: %-8s %-28s cal=%05X' % (q, f, mn, ops, ea - 0x80000000))
