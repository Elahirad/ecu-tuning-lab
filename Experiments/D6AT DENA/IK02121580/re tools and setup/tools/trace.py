"""Follow register values through the code to every table lookup and calibration read.
   python trace.py IK02121580   -> out/state_IK02121580.pkl. catalog.py runs it when needed."""
import struct,sys,collections,pickle
from paths import image,state,NEW
n=sys.argv[1]
d=open(image(n),'rb').read()
ref=open(image(NEW),'rb').read()
H=lambda o:d[o]<<8|d[o+1]
W=lambda o:struct.unpack_from('>I',d,o)[0]
sx=lambda v,b:v-(1<<b) if v>>(b-1)&1 else v
M=0xffffffff
CAL=(0x108000,0x13fe60)
# library (IK0212 addresses)
LIB={0xc5270:'map_u16',0xc52e0:'map_u8',0xc5200:'map_s16',0xc5348:'ax_s16',0xc53cc:'ax_u16',0xc5468:'ax_u8',
0xc550e:'cp_s16',0xc5532:'cp_u16',0xc5554:'cp_u8',0xc5558:'mx_s16u16_u16',0xc5584:'mx_s16u8_s16',0xc55b4:'m2_u16',0xc55ec:'m2_s16',
0xc5624:'mx_u8u16_u16',0xc5650:'mx_u8u16_u8',0xc567c:'cx_s16_u16',0xc5694:'cx_s8_u8',0xc56ac:'cx_u16_s16',0xc56c4:'cx_u16_u8',0xc56dc:'cx_u8_u16',
0xc593e:'c_s16',0xc5a72:'c_u16',0xc5ad8:'c_u8',0xc5bd4:'m2_u8',0xc5c10:'c_step'}
lib={}
for a,k in LIB.items():
    for L in (12,):
        s=ref[a:a+L]; i=d.find(s,0xb0000); 
        if i>=0 and d.find(s,i+2)<0: lib[i]=k
        elif i>=0:
            c=[];j=i
            while j>=0: c.append(j); j=d.find(s,j+2)
            s2=ref[a:a+40]; c2=[x for x in c if sum(x==y for x,y in zip(d[x:x+40],s2))>=34]
            print('ambig',hex(a),k,[hex(x) for x in c],[hex(x) for x in c2])
            if a in c: lib[a]=k
            elif c2: lib[c2[0]]=k
        else: print('nolib',hex(a),k)
if n=='IK01301780':
    for a,k in LIB.items():
        if a<=0xc56dc:
            lib={x:y for x,y in lib.items() if y!=k}; 
    for a,k in LIB.items():
        if a<=0xc56dc:
            t=a-0xe5d4; lib[t]=k
            same=sum(x==y for x,y in zip(d[t:t+20],ref[a:a+20])); 
            if same<17: print('CHECK',hex(t),k,same)
print(len(lib))
reads=collections.defaultdict(set)   # addr -> {(kind,size)}
tabs={}                              # (addr) -> list of (kind,args,site)
ramdef=collections.defaultdict(set)
calls=set(); callsites=collections.Counter()
def incal(v): return isinstance(v,int) and CAL[0]<=v<CAL[1]
def load(addr,size,site):
    if isinstance(addr,int):
        addr&=M
        if addr==0xfff89c48: return 0
        if addr+size<=0x140000:
            if CAL[0]<=addr<CAL[1]: reads[addr].add(('v',size,site)); return ('cal',addr,size)
            v=int.from_bytes(d[addr:addr+size],'big')
            return sx(v,8*size)&M if size<4 else v
        if addr>=0xfff80000: return ('ram',addr)
    return None
def callfx(st,t,site):
    r=st['r']; k=lib.get(t)
    res=None
    if k:
        sk=st['s']; sp=r[15][1] if isinstance(r[15],tuple) and r[15][0]=='sp' else None
        sa=[sk.get(sp+4*i) if sp is not None else None for i in range(3)]
        args=tuple(r[4:8])+tuple(sa)
        tabs.setdefault((k,args),set()).add(site)
        res=('lk',k,args)
    elif isinstance(t,int):
        calls.add(t)
    for i in range(8): r[i]=None
    r[0]=res
def step(o,st):
    """execute instr at o; returns (len, flow) flow: None | ('br',t,cond,delay) | ('call',tval,delay) | ('ret',delay)"""
    w=H(o); r=st['r']; hi=w>>12; n_=w>>8&15; m=w>>4&15; lo=w&15
    def store(a,v,size):
        if isinstance(a,tuple) and a[0]=='sp': st['s'][a[1]]=v
        elif isinstance(a,int) and (a&M)>=0xfff80000 and isinstance(v,tuple) and v[0] in('lk','ram','cal'): ramdef[a&M].add(v)
    def ea(b,off):
        if isinstance(b,int): return (b+off)&M
        if isinstance(b,tuple) and b[0]=='sp': return ('sp',b[1]+off)
        return None
    def ld(a,size):
        if isinstance(a,tuple): return st['s'].get(a[1])
        return load(a,size,o)
    if hi==0:
        if lo==0: r[n_]=sx(m<<16|H(o+2),20)&M; return 4,None
        if lo==1: r[n_]=(sx(m<<16|H(o+2),20)<<8)&M; return 4,None
        if lo in(4,5,6):
            store(None,None,0); return 2,None
        if lo in(0xc,0xd,0xe):
            sz={0xc:1,0xd:2,0xe:4}[lo]; b,i=r[m],r[0]
            if incal(b): reads[b].add(('i',sz,o)); r[n_]=('cali',b,sz)
            elif isinstance(b,int) and isinstance(i,int): r[n_]=ld((b+i)&M,sz)
            elif incal(i): reads[i].add(('i',sz,o)); r[n_]=('cali',i,sz)
            else: r[n_]=None
            return 2,None
        if w==0x000b: return 2,('ret',1)
        if w==0x006b: return 2,('ret',0)
        if w&0xf0ff==0x007b: return 2,('ret',0)
        if w==0x002b: return 2,('ret',1)
        if w&0xf0ff==0x0003: return 2,('callu',1)
        if w&0xf0ff==0x0023: return 2,('ret',1)
        if w&0xff0f in(0x0007,) or lo==7: return 2,None
        if lo in(2,0xa) or w&0xff==0x29 or w&0xff==0x39: r[n_]=None
        return 2,None
    if hi==1: store(ea(r[n_],lo*4),r[m],4); return 2,None
    if hi==2:
        if lo in(0,1,2): store(r[n_],r[m],1<<lo)
        elif lo in(4,5,6):
            r[n_]=ea(r[n_],-(1<<(lo-4))); store(r[n_],r[m],4)
        elif lo in(9,10,11,13): r[n_]=None
        return 2,None
    if hi==3:
        if lo==1:
            w2=H(o+2);k=w2>>12;dd=w2&0xfff
            if k<3: store(ea(r[n_],dd<<k),r[m],1<<k)
            elif 4<=k<7: r[n_]=ld(ea(r[m],dd<<(k-4)),1<<(k-4))
            elif k in(8,9):
                v=ld(ea(r[m],dd<<(k-8)),1<<(k-8))
                r[n_]=(v&(0xff if k==8 else 0xffff)) if isinstance(v,int) else v
            return 4,None
        if lo==9 : return (4,None)
        if lo==0xc:
            a,b=r[n_],r[m]
            if isinstance(a,int) and isinstance(b,int): r[n_]=(a+b)&M
            elif isinstance(a,int) and incal(a): r[n_]=('ix',a)
            elif isinstance(b,int) and incal(b): r[n_]=('ix',b)
            elif isinstance(a,tuple) and a[0]=='sp' and isinstance(b,int): r[n_]=('sp',a[1]+sx(b,32))
            else: r[n_]=None
            return 2,None
        if lo==8:
            a,b=r[n_],r[m]
            r[n_]=(a-b)&M if isinstance(a,int) and isinstance(b,int) else None
            return 2,None
        if lo in(4,10,11,14,15): r[n_]=None
        return 2,None
    if hi==4:
        s=w&0xff
        if s==0x0b: return 2,('call',r[n_],1)
        if s==0x4b: return 2,('call',r[n_],0)
        if s==0x2b: return 2,('jmp',r[n_],1)
        if s in(0xf0,0xf1):
            k=15-n_+ (0 if s==0xf0 else 0)
            return (2,None) if False else _mm(o,w,st)
        if s in(0xf4,0xf5): 
            return _mm(o,w,st)
        if s in(0x22,0x02,0x12,0x03,0x13,0x23,0x33,0x43,0x62,0x52): # sts.l @-Rn
            r[n_]=ea(r[n_],-4); return 2,None
        if s in(0x26,0x06,0x16,0x07,0x17,0x27,0x37,0x47,0x66,0x56):
            r[n_]=ea(r[n_],4); return 2,None
        if s in(0x15,0x11,0x10,0x0e,0x1e,0x2e,0x0a,0x1a,0x2a,0x6a,0x5a,0x1b):
            if s==0x10: r[n_]=None
            return 2,None
        v=r[n_]
        sh={0x08:2,0x18:8,0x28:16,0x00:1,0x20:1}
        if s in sh: r[n_]=(v<<sh[s])&M if isinstance(v,int) else (None if not(isinstance(v,tuple)) else None); return 2,None
        sh={0x09:2,0x19:8,0x29:16,0x01:1}
        if s in sh:
            r[n_]=v>>sh[s] if isinstance(v,int) else None; return 2,None
        if s in(0x8b,0xcb,0x9b,0xdb,0xab,0xeb): # sh2a mov.x r0<->@rn+/-
            r[0 if s&0x40 else n_]=None; r[n_]=None; return 2,None
        r[n_]=None
        return 2,None
    if hi==5: r[n_]=ld(ea(r[m],lo*4),4); return 2,None
    if hi==6:
        if lo<3:
            b=r[m]
            if isinstance(b,tuple) and b[0]=='ix': reads[b[1]].add(('i',1<<lo,o)); r[n_]=('cali',b[1],1<<lo)
            else: r[n_]=ld(b,1<<lo)
            return 2,None
        if lo==3: r[n_]=r[m]; return 2,None
        if lo in(4,5,6):
            b=r[m]; v=ld(b,1<<(lo-4)); r[m]=ea(b,1<<(lo-4)); r[n_]=v; return 2,None
        if lo in(0xc,0xd,0xe,0xf):
            v=r[m]
            if isinstance(v,int):
                v={0xc:v&0xff,0xd:v&0xffff,0xe:sx(v&0xff,8)&M,0xf:sx(v&0xffff,16)&M}[lo]
            r[n_]=v; return 2,None
        r[n_]=None; return 2,None
    if hi==7: r[n_]=ea(r[n_],sx(w&255,8)) if not(isinstance(r[n_],tuple) and r[n_][0]=='ix') else r[n_]; return 2,None
    if hi==8:
        k=w>>8&15
        if k in(0,1): store(ea(r[m],lo<<k),r[0],1<<k); return 2,None
        if k in(4,5): r[0]=ld(ea(r[m],lo<<(k-4)),1<<(k-4)); return 2,None
        if k in(9,0xb,0xd,0xf): return 2,('br',o+4+sx(w&255,8)*2,True,1 if k>=0xd else 0)
        return 2,None
    if hi==9: r[n_]=sx(H(o+4+(w&255)*2),16)&M; return 2,None
    if hi==0xd: r[n_]=W((o&~3)+4+(w&255)*4); return 2,None
    if hi==0xa: return 2,('br',o+4+sx(w&0xfff,12)*2,False,1)
    if hi==0xb: return 2,('call',o+4+sx(w&0xfff,12)*2,1)
    if hi==0xc:
        k=w>>8&15
        if k==7: r[0]=(o&~3)+4+(w&255)*4
        elif k==9: r[0]=r[0]&(w&255) if isinstance(r[0],int) else None
        elif k in(4,5,6,10,11): r[0]=None
        return 2,None
    if hi==0xe: r[n_]=sx(w&255,8)&M; return 2,None
    return 2,None
def _mm(o,w,st):
    r=st['r'];k=w>>8&15;s=w&255;sp=r[15]
    # movmu.l Rm,@-r15 (f0): push pr.. Rm ; movml f1; pop f4/f5
    if s==0xf0:
        if isinstance(sp,tuple) and sp[0]=='sp':
            cnt=16-k; sp2=sp[1]-4*cnt
            regs=list(range(k,15))+[None]
            for i,x in enumerate(regs): st['s'][sp2+4*i]=r[x] if x is not None else None
            r[15]=('sp',sp2)
        return 2,None
    if s==0xf4:
        if isinstance(sp,tuple) and sp[0]=='sp':
            regs=list(range(k,15))
            for i,x in enumerate(regs): r[x]=st['s'].get(sp[1]+4*i)
            r[15]=('sp',sp[1]+4*(16-k))
        return 2,None
    if s==0xf1:
        if isinstance(sp,tuple): r[15]=('sp',sp[1]-4*(k+1))
        return 2,None
    if s==0xf5:
        for i in range(k+1): r[i]=None
        if isinstance(sp,tuple): r[15]=('sp',sp[1]+4*(k+1))
        return 2,None
    return 2,None
LO,HI=0x20200,0xca000
def merge(a,b):
    ch=False
    for i in range(16):
        if a['r'][i]!=b['r'][i] and a['r'][i] is not None: a['r'][i]=None; ch=True
    for k in list(a['s']):
        if k not in b['s'] or a['s'][k]!=b['s'][k]: del a['s'][k]; ch=True
    return ch
cp=lambda s:{'r':list(s['r']),'s':dict(s['s'])}
visited=set()
def run(entry):
    st0={'r':[None]*16,'s':{}}; st0['r'][15]=('sp',0)
    IN={entry:st0}; wl=[entry]; it=0
    while wl:
        it+=1
        if it>60000: print('limit',hex(entry));break
        o=wl.pop(); st=cp(IN[o])
        def go(t,s):
            if not LO<=t<HI: return
            if t not in IN: IN[t]=cp(s); wl.append(t)
            elif merge(IN[t],s): wl.append(t)
        visited.add(o)
        L,f=step(o,st)
        if f is None: go(o+L,st); continue
        if f[0]=='br':
            if f[3]:
                visited.add(o+L); l2,_=step(o+L,st)
                go(f[1],st)
                if f[2]: go(o+L+l2,st)
            else:
                go(f[1],st)
                if f[2]: go(o+L,st)
        elif f[0] in('call','jmp'):
            t=f[1]; nx=o+L
            if f[2]: visited.add(nx); l2,_=step(nx,st); nx+=l2
            callfx(st,t,o)
            if f[0]=='call': go(nx,st)
        elif f[0]=='callu':
            l2,_=step(o+L,st); callfx(st,None,o); go(o+L+l2,st)
        else:
            if f[1]: visited.add(o+L); step(o+L,st)
seeds=set()
for k in range(0x10000,HI,4):
    v=W(k)
    if 0x26000<=v<HI and v%2==0: seeds.add(v)
# movi20 code addresses & pc-rel literals reached through calls; also linear restart after function ends
done=set()
work=sorted(seeds)
def drain():
    while True:
        q=[x for x in calls|set(work) if x not in done and LO<=x<HI and x%2==0]
        if not q: break
        for x in sorted(q):
            done.add(x)
            if x in visited and x not in calls: continue
            run(x)
        work.clear()
drain()
# fallback: function starts after rts in unvisited code (movmu.l push prologues)
for o in range(0x26400,HI,2):
    if o not in visited and H(o)&0xf0ff==0x40f0 and H(o)>>8&15>=8: run(o)
drain()
print(n,'visited bytes',len(visited)*2,'lookups',len(tabs),'read addrs',len(reads),'sites',sum(map(len,tabs.values())))
pickle.dump((lib,dict(tabs),dict(reads),dict(ramdef)),open(state(n),'wb'))
c=collections.Counter(); bad=collections.Counter()
for (k,a),s in tabs.items():
    c[k]+=1
    ta={'c_':1,'m2':0,'ma':0,'ax':0,'cp':0}.get(k[:2])
    if k.startswith('mx'): t=a[4]
    elif k.startswith('cx'): t=a[2]
    elif k=='m2_u8': t=a[2]
    else: t=a[ta]
    if not(incal(t) or isinstance(t,tuple) and t[0]=='ix'): bad[(k,str(t)[:30])]+=1
print(c);print(bad.most_common(30))
