"""Turn the traced lookups into tables with axes."""
import pickle,struct,collections,sys,os,subprocess
from paths import image,state,TOOLS
def build(n):
    if not os.path.exists(state(n)): subprocess.run([sys.executable,os.path.join(TOOLS,'trace.py'),n],check=True,stdout=subprocess.DEVNULL)
    d=open(image(n),'rb').read()
    lib,tabs,reads,ramdef=pickle.load(open(state(n),'rb'))
    CAL=(0x108000,0x126000)
    def rd(a,k,c):
        f={'u8':'B','s8':'b','u16':'H','s16':'h'}[k]; return list(struct.unpack_from('>%d%s'%(c,f),d,a))
    SZ={'u8':1,'s8':1,'u16':2,'s16':2}
    mono=lambda x:all(p<q for p,q in zip(x,x[1:])) 
    monoe=lambda x:all(p<=q for p,q in zip(x,x[1:])) 
    def num(v):
        if isinstance(v,tuple) and v[0]=='cal': return int.from_bytes(d[v[1]:v[1]+v[2]],'big')
        return v if isinstance(v,int) else None
    def base(v):
        if isinstance(v,int) and CAL[0]<=v<CAL[1]: return v,False
        if isinstance(v,tuple) and v[0]=='ix': return v[1],True
        return None,False
    def var(v,depth=0):
        if isinstance(v,tuple):
            if v[0]=='ram': return 'ram_%04x'%(v[1]&0xffff) if v[1]>=0xfff80000 else None
            if v[0]=='lk': return 'table'
            if v[0] in('cal','cali'): return 'cal_%06x'%v[1]
        return None
    def axis_of(pos,seen=()):
        """-> list of (axisaddr,kind,count,input)"""
        if isinstance(pos,tuple):
            if pos[0]=='lk' and pos[1].startswith('ax'):
                a,ix=base(pos[2][0])
                if a is None: return []
                k=pos[1][3:]; c=rd(a,'u8' if k=='u8' else 'u16',1)[0]
                return [(a+SZ[k],k,c,var(pos[2][1]))]
            if pos[0]=='ram' and pos[1] not in seen:
                r=[]
                for x in ramdef.get(pos[1],()): r+=axis_of(x,seen+(pos[1],))
                return r
        return []
    out={}; rej=collections.Counter()
    def add(a,**k):
        key=(a,k['kind'])
        e=out.setdefault(key,dict(k,addr=a,sites=set(),ins=set()))
        e['sites']|=k['s']; e['ins'].add(k.get('inp'))
    for (k,a),s in tabs.items():
        fam,_,t=k.partition('_')
        if fam=='ax': continue
        if fam=='c':
            if t=='step':t='u16'
            p,ix=base(a[1])
            if p is None: rej[k]+=1; continue
            c=rd(p,'u8' if t=='u8' else 'u16',1)[0]; z=SZ[t]
            if not 1<=c<=40: rej[k+' n']+=1; continue
            x=rd(p+z,t,c);
            if not monoe(x): rej[k+' mono']+=1; continue
            add(p,kind='curve',vt=t,xt=t,x=x,y=None,data=p+z+z*c,xa=p+z,ya=None,size=z+2*z*c,s=s,inp=(var(a[0]),),ix=ix)
        elif fam=='m2':
            if t=='u8': p,ix=base(a[2]); iv=(var(a[0]),var(a[1]))
            else: p,ix=base(a[0]); iv=(var(a[1]),var(a[2]))
            if p is None: rej[k]+=1; continue
            z=SZ[t]; h='u8' if z==1 else 'u16'
            n1,n2=rd(p,h,2)
            if not(1<=n1<=40 and 1<=n2<=40): rej[k+' n']+=1; continue
            xt='u8' if t=='u8' else 'u16'
            y=rd(p+2*z,xt,n1); x=rd(p+2*z+z*n1,xt,n2)
            add(p,kind='map',vt=t,xt=xt,x=x,y=y,ya=p+2*z,xa=p+2*z+z*n1,data=p+2*z+z*(n1+n2),size=2*z+z*(n1+n2+n1*n2),s=s,inp=iv,ix=ix)
        elif fam=='cx':
            xt,vt=t.split('_'); p,ix=base(a[2]); xa,_x=base(a[1]); c=num(a[0])
            if p is None or xa is None or not c or not 1<=c<=40: rej[k]+=1; continue
            add(p,kind='curve',vt=vt,xt=xt,x=rd(xa,xt,c),y=None,xa=xa,ya=None,data=p,size=c*SZ[vt],s=s,inp=(var(a[3]),),ix=ix)
        elif fam=='mx':
            xt,vt=t.split('_'); p,ix=base(a[4]); ya,_=base(a[1]); xa,_=base(a[3]); c1,c2=num(a[0]),num(a[2])
            if None in(p,ya,xa) or not c1 or not c2 or c1>40 or c2>40: rej[k]+=1; continue
            yt,xt=xt[:-3] if xt.endswith('u16') else xt[:3],xt[-3:] if xt.endswith('u16') else 'u8'
            add(p,kind='map',vt=vt,xt=xt,yt=yt,x=rd(xa,xt,c2),y=rd(ya,yt,c1),xa=xa,ya=ya,data=p,size=c1*c2*SZ[vt],s=s,inp=(var(a[5]),var(a[6])),ix=ix)
        elif fam=='cp':
            p,ix=base(a[0])
            if p is None: rej[k]+=1; continue
            ax={x[:3]:x for x in axis_of(a[1])}
            if len(ax)!=1: rej[k+' axis%d'%len(ax)]+=1; out.setdefault((p,'noaxis'),dict(addr=p,kind='noaxis',vt=t,sites=set(),ins=set()))['sites'].update(s); continue
            xa,xt,c,iv=list(ax.values())[0]
            if not 1<=c<=64: rej[k+' n']+=1;continue
            add(p,kind='curve',vt=t,xt=xt,x=rd(xa,xt,c),y=None,xa=xa,ya=None,data=p,size=c*SZ[t],s=s,inp=(iv,),ix=ix)
        elif fam=='map':
            p,ix=base(a[0])
            if p is None: rej[k]+=1; continue
            ya_={x[:3]:x for x in axis_of(a[2])}; xa_={x[:3]:x for x in axis_of(a[3])}
            if len(ya_)!=1 or len(xa_)!=1: rej[k+' axis%d%d'%(len(ya_),len(xa_))]+=1; out.setdefault((p,'noaxis'),dict(addr=p,kind='noaxis',vt=t,sites=set(),ins=set(),ncol=num(a[1])))['sites'].update(s); continue
            (ya,yt,c1,iv1),(xa,xt,c2,iv2)=list(ya_.values())[0],list(xa_.values())[0]
            add(p,kind='map',vt=t,xt=xt,yt=yt,x=rd(xa,xt,c2),y=rd(ya,yt,c1),xa=xa,ya=ya,data=p,size=c1*c2*SZ[t],s=s,inp=(iv1,iv2),ix=ix,ncolarg=num(a[1]))
    # drop noaxis duplicates
    good={k[0] for k in out if k[1]!='noaxis'}
    for k in list(out):
        if k[1]=='noaxis' and k[0] in good: del out[k]
    return d,out,rej,reads,ramdef,rd
if __name__=='__main__':
    for n in('IK01301780','IK02121580'):
        d,out,rej,reads,ramdef,rd=build(n)
        c=collections.Counter(k[1] for k in out); print(n,c,rej)
        print('ncol mismatch',sum(1 for e in out.values() if e['kind']=='map' and e.get('ncolarg') and e['ncolarg']!=len(e['x'])))
        iv=collections.defaultdict(list)
        for e in out.values():
            if e['kind']=='noaxis': continue
            for i in e['ins']:
                axes=(e['x'],) if e['kind']=='curve' else (e['y'],e['x'])
                for v,x in zip(i,axes): iv[v].append((x[0],x[-1]))
        if n[3]=='2':
            for v,l in sorted(iv.items(),key=lambda t:-len(t[1]))[:70]: print(v,len(l),collections.Counter(l).most_common(5))
