import sym,struct
import engine as E
b=E.b
RPM={0x40005420,0x40004854}
# find funcs loading rpm and cal hw in range; report compares
import re
regs={}
prev=None
def val(x): return x
for f in E.fl: pass
r={};prev=None;hits=[]
for a in sorted(E.ins):
    i=E.ins[a]
    if a in E.funcs or (prev is not None and prev.a+prev.n!=a): r={}
    prev=i;k=i.k;d=i.d;v=None
    if i.m in('se_cmp','se_cmpl') or i.m in('cmpw','cmplw','se_cmph','se_cmphl','e_cmph','e_cmphl'):
        p=re.findall(r'r(\d+)',i.ops); 
        if len(p)>=2: hits.append((a,r.get(int(p[-2])),r.get(int(p[-1]))))
    r13=0x40007ff0
    if i.base is not None and k in('lhz','lha'):
        base=r13 if i.base==13 else r.get(i.base)
        if isinstance(base,int): v=(k,(base+i.imm)&0xffffffff)
    elif k=='li': v=i.imm&0xffffffff
    elif k=='addi' and (i.s==13 or isinstance(r.get(i.s),int)): v=((r13 if i.s==13 else r[i.s])+i.imm)&0xffffffff
    elif k=='mr': v=r.get(i.s)
    elif i.m in('se_extzh','se_extsh'): v=r.get(i.d)
    if k in('call','icall'):
        for x in(0,3,4,5,6,7,8,9,10,11,12): r.pop(x,None)
    elif d is not None: r[d]=v
def fx(v):
    if not isinstance(v,tuple): return str(v)
    t=v[1]
    if t<0x80000: return 'cal %05X=%g rpm'%(t,struct.unpack_from('>H',b,t)[0]/8)
    return '%X'%t
for a,x,y in hits:
    z=[q for q in(x,y) if isinstance(q,tuple)]
    if len(z)==2 and any(q[1] in RPM for q in z) and any(q[1]<0x80000 and struct.unpack_from('>H',b,q[1])[0]>=32000 for q in z): print('%X fn%X'%(a,E.fof(a)),fx(x),'|',fx(y))
