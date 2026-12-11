import pickle, json, os, collections, sys
sys.path.insert(0, os.path.dirname(__file__))
from analyze import OUT, BASE, fold
S = pickle.load(open(os.path.join(OUT, 'state.pkl'), 'rb'))
maps = json.load(open(os.path.join(OUT, 'maps.json')))
refs = collections.defaultdict(set)
for tgt, sites in S['data_refs'].items():
    if isinstance(tgt, int):
        t = fold(tgt)
        if 0x80020000 <= t < 0x80040000:
            refs[t - BASE] |= {pc for pc, kind in sites}
keys = sorted(refs)
import bisect
for mp in maps:
    lo = min(x for x in (mp['data'], mp['xaxis'], mp['yaxis']) if x) - 8
    hi = mp['end']
    i = bisect.bisect_left(keys, lo)
    hits = []
    while i < len(keys) and keys[i] < hi:
        for s in refs[keys[i]]:
            hits.append((keys[i], s, S['owner'].get(s)))
        i += 1
    print(f"[{mp['idx']:2}] {mp['name'][:24]:24} data={mp['data']:#x}")
    for k, s, f in sorted(hits):
        print(f"      ref {k:#x} from {s:#x} in func {f:#x}" if f else f"      ref {k:#x} from {s:#x}")
