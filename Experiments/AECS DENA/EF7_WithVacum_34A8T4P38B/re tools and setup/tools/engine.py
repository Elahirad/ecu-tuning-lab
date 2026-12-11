import os,paths,vle,sys,collections,struct
PATH=os.environ.get('AECS_BIN') or paths.AUTO   # set AECS_BIN to analyse another file
b=open(PATH,'rb').read()
CODE=[(0x4000,0x18000),(0x40000,0x54000),(0x80000,0x168000)]
incode=lambda a:any(s<=a<e for s,e in CODE) and not a&1
ins={}; funcs=set(); calls=collections.defaultdict(set)
def follow(start):
    st=[start]
    while st:
        a=st.pop()
        while incode(a) and a not in ins:
            i=vle.dec(b,a)
            if i is None or i.k=='bad': break
            ins[a]=i
            if i.t is not None and incode(i.t):
                if i.k=='call': newf.append(i.t); calls[i.t].add(a)
                else: st.append(i.t)
            if i.k in('ret','jmp','ijmp'): break
            a+=i.n
newf=[0x4008]
for s,e in CODE:
    for o in range(s,e,2):
        if b[o:o+3]==b'\x18\x21\x06' and b[o+3]&0x8f==0x80: newf.append(o)
def drain():
    while newf:
        f=newf.pop()
        if f in funcs: continue
        funcs.add(f); follow(f)
drain()
print('functions',len(funcs),'instructions',len(ins),'bytes',sum(i.n for i in ins.values()))
fl=sorted(funcs)
def base13(a): return 0x40014040 if a<0x7000 else 0x40014550 if a<0x18000 else 0x40007ff0
xr=collections.defaultdict(list) # addr -> [(insn,kind)]
def xref():
    regs={}; prev=None
    for a in sorted(ins):
        i=ins[a]
        if a in funcs or (prev is not None and prev.a+prev.n!=a): regs={}
        regs[13]=base13(a); regs.pop(1,None)
        v=None
        if i.base is not None and i.base in regs and i.imm is not None:
            t=(regs[i.base]+i.imm)&0xffffffff; xr[t].append((a,i.k))
        if i.k=='li': v=i.imm&0xffffffff
        elif i.k=='addi' and i.s in regs:
            v=(regs[i.s]+i.imm)&0xffffffff
            if i.s!=13 or 1: xr[v].append((a,'addr'))
        elif i.k=='ori' and i.s in regs:
            v=(regs[i.s]|i.imm)&0xffffffff; xr[v].append((a,'addr'))
        elif i.k=='mr' and i.s in regs: v=regs[i.s]
        if i.k=="li" and i.m=="e_li" and 0x4000<=v<0x74000: xr[v].append((a,'addr'))
        if i.k in('call','icall'):
            for r in (0,3,4,5,6,7,8,9,10,11,12): regs.pop(r,None)
        elif i.d is not None:
            if v is not None: regs[i.d]=v
            else: regs.pop(i.d,None)
        if i.k in('ret','jmp','ijmp'): pass
        prev=i
xref()
import bisect
def fof(a): k=bisect.bisect_right(fl,a)-1; return fl[k] if k>=0 else None
def dis(a,n=60,stop=True):
    while n:
        i=ins.get(a) or vle.dec(b,a)
        if i is None: print('%06x  .hword %s'%(a,b[a:a+2].hex())); a+=2; n-=1; continue
        e=[ '%#x'%t for t,v in xr.items() if any(q[0]==a for q in v)] if stop else []
        print('%06x  %-10s %s %s'%(a,i.m,i.ops,'; '+e[0] if e else '')); a+=i.n; n-=1
