import sys, os, pickle, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_ext import *

t = time.time()
A = Analyzer()
A.run([0x80000078, 0x800000f0, APP_ENTRY] + ivt_seeds())
core = set(A.funcs)
ps = pointer_seeds(A.insns)
good = [a for a in ps if plausible_func(a)]
A.run(good)
print('functions', len(A.funcs), '(core %d)' % len(core), 'insns', len(A.insns),
      'lib calls', len(A.lib_calls), 'time %.1fs' % (time.time() - t))
state = dict(funcs=A.funcs, core=core, insns=A.insns, func_xrefs=dict(A.func_xrefs),
             data_refs=dict(A.data_refs), owner=A.owner, ptr_loads=A.ptr_loads,
             csfr=A.csfr_writes, ind=A.ind_sites, lib_calls=A.lib_calls,
             dist_stores=dict(A.dist_stores))
pickle.dump(state, open(os.path.join(OUT, 'state_ext.pkl'), 'wb'))
