from gl import *
from lst import best
own=set(); axs_=set()
for k,v in T.items():
    n,m,o=dims(*k); sz=1 if k[2][1:2]=='8' else 4 if k[2] in('?','u32') else 2
    own.update(range(k[0],o+(n or 10)*m*sz))
    for q in 'xy':
        for x in v[q]:
            if isinstance(x[0],int) and axvals(x): axs_.add(x[0]); own.update(range(x[0],x[0]+(6 if AXES[x[1]] in('lin','slin') else 2+2*len(axvals(x)))))
for f,(a,k,i) in M.WR.items():
    x=(a,{q:p for p,q in AXES.items()}[k],i)
    if axvals(x): own.update(range(a,a+2+2*len(axvals(x))))
if __name__=='__main__':
    P=collections.Counter()
    for t,l in sorted(E.xr.items()):
        if (0x20000<=t<0x40000 or 0x60000<=t<0x80000) and t not in own and any(k=='addr' for _,k in l):
            x=[(a) for a,k in l if k=='addr'][0]
            print('%05X'%t,b[t:t+10].hex(),'@%X f%X'%(x,E.fof(x)),len(l))
    print('PTR')
    prev=None
    for o in range(0x80000,0x170000,2):
        w=struct.unpack_from('>I',b,o)[0]
        if (0x20000<=w<0x40000 or 0x60000<=w<0x71400) and w&0xfff and o%4==0 or False:
            pass
