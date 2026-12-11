"""Symbolic pass: resolves map/axis lookups -> (table, axes, input RAM vars, output RAM var)."""
import engine as E, collections
b=E.b
VOL=(0,3,4,5,6,7,8,9,10,11,12)
EXT={'se_extzh','se_extsh','se_extzb','se_extsb'}
def calv(v): return isinstance(v,int) and 0x20000<=v<0x74000
def iscal(v): return isinstance(v,tuple) and v[0]=='c'
calls=[]   # (addr,fn,callee,args{3..6})
stores=collections.defaultdict(list) # ram -> [(addr,value)]
loads=collections.defaultdict(list)
def run():
    r={};prev=None
    for a in sorted(E.ins):
        i=E.ins[a]
        if a in E.funcs or (prev is not None and prev.a+prev.n!=a): r={}
        prev=i; r[13]=0x40007ff0 if a>=0x18000 or a>=0x10000 else E.base13(a)
        k=i.k; d=i.d; v=None
        def addr():
            if i.base is not None:
                x=r.get(i.base)
                if isinstance(x,int): return (x+i.imm)&0xffffffff
        if k in('lbz','lhz','lha','lwz'):
            t=addr()
            if t is not None:
                v=('m',t,k); loads[t].append(a)
        elif k in('stb','sth','stw'):
            t=addr()
            if t is not None: stores[t].append((a,r.get(i.s)))
            continue
        elif k=='li': v=i.imm&0xffffffff
        elif k=='addi' and isinstance(r.get(i.s),int): v=(r[i.s]+i.imm)&0xffffffff
        elif k=='ori' and isinstance(r.get(i.s),int): v=r[i.s]|i.imm
        elif k=='mr': v=r.get(i.s)
        elif i.m in('se_mfar','se_mtar'):
            p=[int(x.strip()[1:]) for x in i.ops.split(',')]; v=r.get(p[1]); d=p[0]
        elif i.m in EXT: v=r.get(i.d)
        elif i.m in('extsh','extsb','mr') :
            p=[x.strip() for x in i.ops.split(',')]
            v=r.get(int(p[1][1:])) if len(p)>1 else None
        elif i.m=='e_rlwinm':
            p=i.ops.split(',')
            if p[2]=='0': v=r.get(int(p[1][1:]))
        if k in('call','icall'):
            args={x:r.get(x) for x in(3,4,5,6,7,8)}
            if k=='call': calls.append((a,E.fof(a),i.t,args))
            for x in VOL: r.pop(x,None)
            if k=='call': r[3]=('ret',a,i.t,tuple(args.get(x) for x in(3,4,5,6)))
            continue
        if d is not None:
            if v is None: r.pop(d,None)
            else: r[d]=v
run()
AX=(0x1658a8,0x1659e8)
def fmt(v,depth=0):
    if v is None: return '?'
    if isinstance(v,int): return '%#x'%v
    if v[0]=='m': return '[%08X]'%v[1] if v[1]>=0x40000000 else 'cal[%05X]'%v[1]
    if v[0]=='ret':
        if depth>2: return 'ret'
        return '%X(%s)'%(v[2],','.join(fmt(x,depth+1) for x in v[3] if x is not None))
if __name__=='__main__':
    c=collections.Counter(x[2] for x in calls if calv(x[3][3]))
    print(c.most_common(40) and [(hex(k),n) for k,n in c.most_common(45)])
    print(len(calls))
