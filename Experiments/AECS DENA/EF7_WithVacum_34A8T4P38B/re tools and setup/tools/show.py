import sys,engine as E,struct
from sym import fmt
b=E.b; xa={}
for t,v in E.xr.items():
    for q in v: xa.setdefault(q[0],(t,q[1]))
def note(a):
    if a not in xa: return ''
    t,k=xa[a]; s=' ; %X'%t
    if 0x20000<=t<0x74000:
        if k in('lhz','lha'): v=struct.unpack_from('>h' if k=='lha' else '>H',b,t)[0]; s+=' = %d (/8=%.1f)'%(v,v/8)
        elif k=='lbz': s+=' = %d'%b[t]
        elif k=='lwz': s+=' = %d'%struct.unpack_from('>I',b,t)[0]
    return s
def S(f,n=None):
    i0=E.fl.index(f); end=E.fl[i0+1]
    print('#### fn %X callers %s'%(f,[hex(x) for x in sorted(E.calls.get(f,[]))][:6])); a=f
    while a<end:
        i=E.ins.get(a)
        if i is None:a+=2;continue
        print('%06X %s %s%s'%(a,i.m,i.ops,note(a)));a+=i.n
if __name__=='__main__':
    for x in sys.argv[1:]: S(E.fof(int(x,16)))   # any address inside the function
