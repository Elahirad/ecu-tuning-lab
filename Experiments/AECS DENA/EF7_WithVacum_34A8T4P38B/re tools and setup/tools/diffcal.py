import paths
import struct,sys
A=open(paths.AUTO,'rb').read(); B=open(paths.MANUAL,'rb').read()
import maps,engine as E
# known objects: lookups (2D/1D/axes) -> header,size
obj={}
u=lambda o:struct.unpack_from('>H',A,o)[0]
for e in maps.L:
    o,d,k,f,a,fn=e[:6]
    if d==2:
        if k[1:]=='8': n=3+A[o]*A[o+1]
        else: n=4+2*u(o)*u(o+2)
    else: n=(2+A[o]) if k in('u8','s8') else 2+2*u(o)
    if 0<n<4000: obj[o]=(n,'%dD %s'%(d,k),fn)
for a,f,c,g in maps.calls:
    if c in maps.AXES and maps.calv(g[3]):
        o=g[3]; n=6 if maps.AXES[c]=='lin' else 2+2*u(o)
        if n<300: obj.setdefault(o,(n,'axis',f))
ks=sorted(obj); import bisect
xr={}
for t,v in E.xr.items():
    if 0x20000<=t<0x80000: xr[t]=sorted({E.fof(q[0]) for q in v if E.fof(q[0])})
res={}
for i in list(range(0x20000,0x40000))+list(range(0x60000,0x80000)):
    if A[i]==B[i]: continue
    j=bisect.bisect_right(ks,i)-1
    if j>=0 and i<ks[j]+obj[ks[j]][0]: key=ks[j]
    else:
        key=i&~1
    res.setdefault(key,0); res[key]+=1
if __name__=='__main__':
    for k in sorted(res):
        if k in obj: print('%05X %-7s len%4d diff%4d fn%X'%(k,obj[k][1],obj[k][0],res[k],obj[k][2]))
        else:
            x=[t for t in range(k-2,k+2) if t in xr]
            print('%05X        %5d -> %5d  %s'%(k,u(k),struct.unpack_from('>H',B,k)[0],','.join('%X'%f for t in x for f in xr[t][:4])))
