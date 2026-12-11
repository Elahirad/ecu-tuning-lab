import sym,struct,collections,engine as E
from sym import *
AXES={0x1658a8:'u16',0x1659e8:'s16',0x165710:'lin',0x1656ac:'slin'}
SMALL=E_small={}
M2={0x164018:'u16',0x163f1c:'s16',0x164344:'s8',0x164444:'u8'}
M1={0x101e54:'u16h',0x101e6c:'s16h',0x163dc4:'u16',0x163d58:'s16',0x1642cc:'u8',0x164250:'s8',0x163ea4:'?',0x163e2c:'u32'}
WR={} # wrapper fn -> (axis,kind,input)
for a,f,c,g in calls:
    if c in AXES and calvx(g[3]) if False else c in AXES and isinstance(g[3],int):
        import itertools
        if sum(1 for x in E.ins if f<=x<a)<=9:
            q=[x for x in E.ins if a<x<a+22 and E.ins[x].k=='ret']
            n=[x for x in calls if x[1]==f]
            if q and len(n)==1: WR[f]=(g[3],AXES[c],g[4])
def isax(v): return isinstance(v,tuple) and v[0]=='ret' and v[2] in AXES
axvar=collections.defaultdict(set) # ram idx -> set of (axis addr,kind, invar)
for t,l in stores.items():
    for a,v in l:
        if isinstance(v,tuple) and v[0]=='ret' and v[2] in WR: w=WR[v[2]]; axvar[t].add((w[0],{q:p for p,q in AXES.items()}[w[1]],w[2] if w[2] is not None else v[3][0]))
        if isax(v): axvar[t].add((v[3][0],v[2],v[3][1]))
def axes(v):
    if isinstance(v,tuple) and v[0]=='ret' and v[2] in(0xd0840,0xd135c): v=('m',0x400051ae,'lhz')
    if isinstance(v,tuple) and v[0]=='ret' and v[2] in WR:
        w=WR[v[2]]; return {(w[0],{q:p for p,q in AXES.items()}[w[1]],w[2] if w[2] is not None else v[3][0])}
    if isax(v): return {(v[3][0],v[2],v[3][1])}
    if isinstance(v,tuple) and v[0]=='m': return axvar.get(v[1],set()) or {('ram',v[1],None)}
    return {(None,None,None)}
out=collections.defaultdict(set)
for t,l in stores.items():
    for a,v in l:
        if isinstance(v,tuple) and v[0]=='ret': out[v[1]].add(t)
def u16(o): return struct.unpack_from('>H',b,o)[0]
def s16(o): return struct.unpack_from('>h',b,o)[0]
def axvals(ax):
    if not ax or not isinstance(ax[0],int): return None
    o,k,_=ax
    if o>0x17fff0: return None
    if AXES[k]in('lin','slin'): n=u16(o);lo,hi=[(s16 if AXES[k]=='slin' else u16)(o+q) for q in(2,4)]; return [round(lo+(hi-lo)*i/max(1,n-1)) for i in range(n)] if 1<n<64 else None
    n=u16(o)
    if not 1<n<64: return None
    return [(s16 if AXES[k]=='s16' else u16)(o+2+2*i) for i in range(n)]
L=[]
for a,f,c,g in calls:
    if c in M2 and calv(g[3]): L.append((g[3],2,M2[c],c,a,f,axes(g[4]),axes(g[5]),out.get(a,set())))
    elif c in M1 and calv(g[3]): L.append((g[3],1,M1[c],c,a,f,axes(g[4]),None,out.get(a,set())))
def axs(s):
    return ' | '.join(('%s<-%s'%('%05X'%x[0] if isinstance(x[0],int) else 'idx%08X'%x[1] if x[0]=='ram' else '?',fmt(x[2]) if x[2] else '-')) for x in sorted(s,key=str)[:3])
if __name__=='__main__':
    inv=collections.Counter()
    for a,f,c,g in calls:
        if c in AXES and g[4] is not None: inv[fmt(g[4])]+=1
    print('axis inputs',inv.most_common(40))
    for e in sorted(L,key=lambda e:(e[1]==1,e[0])):
        if e[1]==2: 
            o=e[0]; h=(b[o],b[o+1],b[o+2]) if e[2][1:]=='8' else (u16(o),u16(o+2))
            print('%05X %s dim%s @%X fn%X X[%s] Y[%s] -> %s'%(o,e[2],h,e[4],e[5],axs(e[6]),axs(e[7]),','.join('%08X'%x for x in e[8])))
