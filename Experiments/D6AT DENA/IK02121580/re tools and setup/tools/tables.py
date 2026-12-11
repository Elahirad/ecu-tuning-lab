"""Name the tables, match the two versions against each other, and write the lists and TunerPro files into out/.
   python tables.py"""
import catalog as cat,csv,struct,bisect,difflib,os,sys
from xml.sax.saxutils import escape,quoteattr
say=print if __name__=='__main__' else lambda *a,**k:None
from paths import OUT as _O
OUT=_O+os.sep
A,B='IK01301780','IK02121580'
VAR={'305c':('Oil temp','u8','°C','{v}*0.75-48',lambda v:v*.75-48),'2cd2':('Temp (2nd sensor?)','u8','°C','{v}*0.75-48',lambda v:v*.75-48),'2cd1':('Temp (2nd sensor?)','u8','°C','{v}*0.75-48',lambda v:v*.75-48),
'12a4':('Torque A','s16','Nm?','{v}/10',lambda v:v/10),'12a8':('Torque B','s16','Nm?','{v}/10',lambda v:v/10),
'2d2f':('Pedal','u8','%','{v}*100/255',lambda v:v/2.55),'2010':('Pedal/throttle','u16','%','{v}*100/65535',lambda v:v/655.35),
'2ee5':('Drive mode','u8','','{v}',lambda v:v),'2100':('Vehicle speed','u16','km/h','{v}/128',lambda v:v/128)}
for r,n in dict(zip('11e8 20fe 120e 2006 1998 1fbc 19a6 190c 190e'.split(),['Turbine speed?','Output speed?']+['Speed']*7)).items():
    VAR[r]=(n,'u16','rpm?','{v}/4',lambda v:v/4)
# struct start (IK0212) -> category, confidence
CAT=[(0x108000,'12 Misc driver/speed',''),(0x10b4cc,'01 Shift schedule','C'),(0x10be0c,'05 Shift control: misc',''),(0x10bf50,'05 Shift control: misc','I'),(0x10d184,'06 Per-shift 2D maps','I'),(0x10e598,'07 Per-shift ramps/pressure (main)','I'),(0x111a20,'08 Clutch speed/torque curves','I'),
(0x112130,'08 Clutch speed/torque curves','I'),(0x112280,'09 Garage/lever engagement','I'),(0x11244c,'08 Clutch speed/torque curves','I'),(0x11253c,'10 Lockup slip control','I'),(0x1128fc,'11 Line pressure','I'),(0x112da8,'12 Misc driver/speed',''),(0x113170,'13 11x11 function maps',''),(0x1137b0,'12 Misc driver/speed',''),
(0x113b60,'03 Shift/lockup speed offsets','C'),(0x115520,'14 Adaptive / closed-loop','I'),(0x11695c,'12 Misc driver/speed',''),(0x116b74,'04 Gear permission and gear tables','I'),(0x116be0,'12 Misc driver/speed',''),(0x116d0a,'02 Converter lockup schedule','C'),(0x117ea4,'10 Lockup slip control','I'),(0x117ed8,'05 Shift control: misc','I'),(0x118292,'06 Per-shift 2D maps','I'),
(0x11b3f4,'07 Per-shift ramps/pressure (main)','I'),(0x11d5ee,'08 Clutch speed/torque curves','I'),(0x12023e,'15 Torque to clutch pressure','I'),(0x1206de,'09 Garage/lever engagement','I'),(0x120936,'10 Lockup slip control','I'),(0x120d1e,'12 Misc driver/speed',''),(0x120d6a,'04 Gear permission and gear tables','I'),(0x120f10,'16 Pedal x speed maps','I'),(0x122be6,'12 Misc driver/speed',''),
(0x122d52,'03 Shift/lockup speed offsets','C'),(0x124d9c,'14 Adaptive / closed-loop','I')]
NAME={};CONF={}
S=["2>1","3>2","4>3","5>4","6>5","1>2","2>3","3>4","4>5","5>6"]
for i,s in enumerate(S): NAME[0x10b4ce+0xe0*i]=('%s '%s)+('downshift' if i<5 else 'upshift')+' speed'
for g in range(5):
    for k,t in enumerate(['full lock: release below','open: engage above','slip: go to full lock above','slip: release below']):
        a=0x116d24+0xe0*(4*g+k); NAME[a]='Lockup gear %d - %s'%(g+2,t)
for a,s in {0x113b60:0,0x113bc0:1,0x113c20:2,0x113c80:3,0x113ce0:4,0x114040:5,0x1140a0:6,0x114100:7,0x122e14:8,0x122e74:9}.items(): NAME[a]='Offset cond.1: %s shift speed'%S[s]
for i,a in enumerate([0x113d40,0x113da0,0x113e00,0x113e60,0x113ec0]): NAME[a]='Offset cond.1: lockup, unused copy, gear  %d'%(i+2)
for i,a in enumerate([0x113f20,0x113f80,0x113fe0,0x122d54,0x122db4]): NAME[a]='Offset cond.1: lockup speed, gear %d'%(i+2)
W=[0,1,2,3,4,'A2','A3','A4','A5','A6',5,6,7,8,9,'B2','B3','B4','B5','B6']
def wl(x): return S[x]+' shift speed' if isinstance(x,int) else '%s, gear %s'%('lockup, unused copy' if x[0]=='A' else 'lockup speed',x[1])
for i,x in enumerate(W): NAME[0x114160+10*i]='Weight curve cond.1 (%d)'%(i+1)
hi={5:0xb42,6:0xc02,7:0xcc2,8:0xd82,9:0xe42,0:0xf02,1:0xfc2,2:0x1082,3:0x1142,4:0x1202,'A2':0x782,'A3':0x842,'A4':0x902,'A5':0x9c2,'A6':0xa82,'B2':0x1a42,'B3':0x1b02,'B4':0x1bc2,'B5':0x1c82,'B6':0x1d42}
lo={5:0x3c2,6:0x482,7:0x542,8:0x602,9:0x6c2,0:0x12c2,1:0x1382,2:0x1442,3:0x1502,4:0x15c2,'A2':2,'A3':0xc2,'A4':0x182,'A5':0x242,'A6':0x302,'B2':0x1682,'B3':0x1742,'B4':0x1802,'B5':0x18c2,'B6':0x1982}
for t in(hi,lo):
    for x,o in t.items(): NAME[0x122ed4+o]='Offset cond.2 %s: %s'%(t is hi and 'high' or 'low',wl(x))
NAME.update({0x116b76:'Gear permission matrix 6x6',0x120314:'Torque to clutch pressure map',0x112974:'Line pressure map 1 (torque x state)',0x112adc:'Line pressure map 2 (torque x state)'})
cd=[c[0] for c in CAT]
def info(a):
    c=CAT[bisect.bisect_right(cd,a)-1]; return c[1],c[2]
def load(n):
    r=cat.build(n); L=sorted((e for e in r[1].values() if not e.get('ix')),key=lambda e:e['addr'])
    # one row per address+kind
    return r[0],L,r[3],r[5]
def key(e): return(e['kind'],e['vt'],len(e['x']),len(e['y'] or []))
dB,LB,rB,rd=load(B); dA,LA,rA,_=load(A)
for i,e in enumerate(LB):
    e['cat'],e['conf']=info(e['addr']); e['nm']=NAME.get(e['data'],NAME.get(e['addr']))
    if not e['nm']: e['conf']=e['conf'] if e['conf']!='C' else 'I'
    elif not e['conf']: e['conf']='I'
miss=[hex(a) for a in NAME if a not in {x for e in LB for x in(e['addr'],e['data'])}]
if miss: say('names without table',miss)
SZ={'u8':1,'s8':1,'u16':2,'s16':2}
def vals(d,e,):
    n=len(e['x'])*len(e['y'] or [0]); f={'u8':'B','s8':'b','u16':'H','s16':'h'}[e['vt']]
    return list(struct.unpack_from('>%d%s'%(n,f),d,e['data']))
def site(e): return min([q for q in e['sites'] if isinstance(q,int)] or [0])
def full(e): return key(e)+(tuple(e['x']),tuple(e['y'] or []))
def pair(a,b): a['m'],b['m']=b,a
def sm(X,Y,f,ok=lambda a,b:True):
    X=[e for e in X if 'm' not in e];Y=[e for e in Y if 'm' not in e]; c=0
    for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[f(e) for e in X],[f(e) for e in Y],False).get_opcodes():
        if t=='equal':
            for k in range(i2-i1):
                if ok(X[i1+k],Y[j1+k]): pair(X[i1+k],Y[j1+k]); c+=1
    return c
SA,SB=sorted(LA,key=site),sorted(LB,key=site)
import collections
def nw(X,Y):
    # global alignment in code order: equal contents >> equal axes >> equal shape
    fx=[(key(e),full(e),vals(dA,e)) for e in X];fy=[(key(e),full(e),vals(dB,e)) for e in Y]
    n,m=len(X),len(Y); P=[0]*(m+1); T=[]
    for i in range(n):
        Q=[0]*(m+1); t=bytearray(m+1); kx,ax,vx=fx[i]
        for j in range(m):
            ky,ay,vy=fy[j]; b=P[j+1];w=1
            if Q[j]>b: b=Q[j];w=2
            if kx==ky:
                sc=1+(2 if ax==ay else 0)
                if vx==vy: sc+=8 if len(set(vx))>1 else 2
                elif ax==ay: sc+=4*sum(p==q for p,q in zip(vx,vy))/len(vx)
                if P[j]+sc>b: b=P[j]+sc;w=3
            Q[j+1]=b;t[j+1]=w
        T.append(t);P=Q
    i,j=n,m;c=0
    while i and j:
        w=T[i-1][j]
        if w==3: pair(X[i-1],Y[j-1]);i-=1;j-=1;c+=1
        elif w==1:i-=1
        else:j-=1
    return c
nm=nw(SA,SB); say('aligned',nm)
# leftovers: same contents, then same axes, in address order
for f in(lambda e:(full(e),tuple(vals(dA if any(e is q for q in LA) else dB,e))),full):
    c=sm(LA,LB,f); nm+=c; say('extra',c)
for a in LA:
    if 'm' in a: b=a['m']; a['cat'],a['conf'],a['nm'],a['lab']=b['cat'],b['conf'],b['nm'],b
known=[(site(e),e['cat']) for e in SA if 'm' in e]
for e in LA:
    if 'm' not in e: e['cat'],e['conf'],e['nm']=min(known,key=lambda k:abs(k[0]-site(e)))[1],'',None
tA=[e['m']['addr'] for e in LA if 'm' in e]; say('address-order inversions',sum(1 for p,q in zip(tA,tA[1:]) if q<p))
for n,X in(('A',LA),('B',LB)): say('unmatched',n,collections.Counter((e['cat'],)+key(e) for e in X if 'm' not in e).most_common(8))
say('matched',nm,'of',len(LA),len(LB),'same axes',sum(1 for e in LA if 'm' in e and e['x']==e['m']['x'] and e['y']==e['m']['y']))
def axinfo(e,ax):
    s=e.get('lab',e) ; own='lab' in e or e in LB
    i=1 if(e['kind']=='map' and ax=='x') else 0
    t=e['xt'] if ax=='x' else e.get('yt',e['xt'])
    src=s if(e in LB or 'm' in e) else None
    if src:
        for ii in sorted(src['ins'],key=str):
            if ii and ii[i]:
                v=ii[i].replace('ram_',''); w=VAR.get(v)
                if w and w[1]==t: return w[0],w[2],w[3],w[4],v
                return ('RAM '+v if len(v)==4 else v),'','{v}',lambda q:q,v
        return 'unknown','','{v}',lambda q:q,''
    for ii in e['ins']:
        if ii and ii[i]: return ii[i].replace('ram_','RAM '),'','{v}',lambda q:q,''
    return 'unknown','','{v}',lambda q:q,''
def vinfo(e): 
    if e['cat'][:2] in('01','02','03') and e['vt'][1:]=='16': return 'km/h',128
    return '',1
CF={'C':'confirmed in code','I':'inferred','':'purpose unknown'}
from functools import cache
def title(e):
    x=axinfo(e,'x')[0]; y=axinfo(e,'y')[0] if e['y'] else ''
    base=e['nm'] or (e['cat'][3:] if e['cat'][0] in '01' else e['cat'])+': '+(y+' x ' if y else '')+x
    return '%s [%06X]'%(base,e['addr'])
def fmt(v): return ('%.2f'%v).rstrip('0').rstrip('.')
def write(n,d,L,reads):
    cats=sorted({e['cat'] for e in L}); 
    with open(OUT+'tables_%s.csv'%n,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow('table_addr data_addr category name certainty kind rows cols value_type value_unit min max row_axis row_axis_addr col_axis col_axis_addr used_by_code_at twin_in_other_dump same_values_as_twin'.split())
        o=dB if d is dA else dA
        for e in L:
            v=vals(d,e);u,k=vinfo(e);m=e.get('m'); x=axinfo(e,'x');y=axinfo(e,'y') if e['y'] else ('','','',None,'')
            w.writerow(['0x%06X'%e['addr'],'0x%06X'%e['data'],e['cat'],title(e)[:-9],CF[e['conf']],e['kind'],len(e['y'] or [0]),len(e['x']),e['vt'],u or 'raw',fmt(min(v)/k),fmt(max(v)/k),(y[0]+' '+y[1]).strip(),'0x%06X'%e['ya'] if e['ya'] else '',(x[0]+' '+x[1]).strip(),'0x%06X'%e['xa'],' '.join('0x%06X'%s if isinstance(s,int) else str(s) for s in sorted(e['sites'])),'0x%06X'%m['addr'] if m else '', ('yes' if vals(o,m)==v else 'NO') if m else ''])
    with open(OUT+'values_%s.txt'%n,'w',encoding='utf-8') as f:
        for c in cats:
            f.write('\n'+'='*70+'\n'+c+'\n'+'='*70+'\n')
            for e in L:
                if e['cat']!=c: continue
                v=vals(d,e);u,k=vinfo(e);x=axinfo(e,'x'); y=axinfo(e,'y') if e['y'] else None; nx=len(e['x'])
                f.write('\n%s  (%s, %s%s)\n'%(title(e),CF[e['conf']],e['vt'],', '+u if u else ', raw'))
                f.write('  columns: %s %s%s\n'%(x[0],x[1],'   rows: %s %s'%y[:2] if y else ''))
                f.write(' '*9+'|'+''.join('%8s'%fmt(x[3](q)) for q in e['x'])+'\n')
                for r in range(len(v)//nx):
                    f.write('%9s|'%(fmt(y[3](e['y'][r])) if y else '')+''.join('%8s'%fmt(q/k) for q in v[r*nx:r*nx+nx])+'\n')
    with open(OUT+'single_values_%s.csv'%n,'w',newline='') as f:
        w=csv.writer(f); w.writerow('addr bytes value_unsigned used_by_code_at'.split()); cov=bytearray(0x140000)
        for e in L:
            for a,z in((e['addr'],e['size']),(e['data'],len(vals(d,e))*SZ[e['vt']]),(e['xa'],len(e['x'])*SZ[e['xt']]),(e['ya'] or 0,len(e['y'] or [])*SZ[e.get('yt',e['xt'])])):
                for q in range(a,a+z): cov[q]=1
        ns=0
        for a in sorted(reads):
            if not 0x108000<=a<0x126000: continue
            z=max((r[1] for r in reads[a] if r[0]=='v'),default=0)
            if cov[a]or not z: continue
            for q in range(a,a+z): cov[q]=1
            w.writerow(['0x%06X'%a,z,int.from_bytes(d[a:a+z],'big'),' '.join('0x%06X'%r[2] for r in sorted(reads[a]))]); ns+=1
    gaps=[];a=0x108000
    while a<0x126000:
        if cov[a]: a+=1;continue
        b=a
        while b<0x126000 and not cov[b]: b+=1
        if b-a>=64 and len(set(d[a:b]))>1: gaps.append((a,b))
        a=b
    with open(OUT+'unidentified_areas_%s.csv'%n,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['start','end','bytes','first_16_bytes'])
        for a,b in gaps: w.writerow(['0x%06X'%a,'0x%06X'%(b-1),b-a,d[a:a+16].hex()])
    # TunerPro
    uid=[0x100]
    def ed(a,t,r,c): return '<EMBEDDEDDATA mmedtypeflags="0x%02X" mmedaddress="0x%X" mmedelementsizebits="%d" mmedrowcount="%d" mmedcolcount="%d" mmedmajorstridebits="0" mmedminorstridebits="0"/>'%(t[0]=='s',a,SZ[t]*8,r,c)
    def axis(i,e,ax):
        seq=e['x'] if ax=='x' else e['y']
        if not seq:
            return '<XDFAXIS id="%s" uniqueid="0x0"><EMBEDDEDDATA mmedelementsizebits="16" mmedmajorstridebits="0" mmedminorstridebits="0"/><indexcount>1</indexcount><outputtype>4</outputtype><LABEL index="0" value="value"/><MATH equation="X"><VAR id="X"/></MATH></XDFAXIS>'%i
        nm,un,eq,_,_=axinfo(e,ax); t=e['xt'] if ax=='x' else e.get('yt',e['xt'])
        return '<XDFAXIS id="%s" uniqueid="0x0"><EMBEDDEDDATA mmedtypeflags="0x%02X" mmedaddress="0x%X" mmedelementsizebits="%d" mmedcolcount="%d" mmedmajorstridebits="0" mmedminorstridebits="0"/><units>%s</units><indexcount>%d</indexcount><decimalpl>1</decimalpl><MATH equation="%s"><VAR id="X"/></MATH></XDFAXIS>'%(i,t[0]=='s',e['xa'] if ax=='x' else e['ya'],SZ[t]*8,len(seq),escape((nm+' '+un).strip()),len(seq),eq.format(v='X'))
    o=['<?xml version="1.0" encoding="UTF-8"?>','<XDFFORMAT version="1.60">','<XDFHEADER><flags>0x1</flags><deftitle>D6AT TCU %s</deftitle><description>Use with %s.bin. Convert back with tools/tcu_bin.py.</description><BASEOFFSET offset="0" subtract="0"/><DEFAULTS datasizeinbits="16" sigdigits="2" outputtype="1" signed="0" lsbfirst="0" float="0"/><REGION type="0xFFFFFFFF" startaddress="0x0" size="0x140000" regionflags="0x0" name="Flash" desc=""/>'%(n,n)]
    for i,c in enumerate(cats): o.append('<CATEGORY index="0x%X" name=%s/>'%(i,quoteattr(c)))
    o.append('</XDFHEADER>')
    for e in L:
        uid[0]+=1; u,k=vinfo(e)
        o.append('<XDFTABLE uniqueid="0x%X" flags="0x0"><title>%s</title><description>%s; data 0x%06X %s</description><CATEGORYMEM index="0" category="%d"/>'%(uid[0],escape(title(e)),CF[e['conf']],e['data'],e['vt'],cats.index(e['cat'])+1))
        o.append(axis('x',e,'x')+axis('y',e,'y'))
        o.append('<XDFAXIS id="z">%s<units>%s</units><decimalpl>%d</decimalpl><outputtype>1</outputtype><MATH equation="%s"><VAR id="X"/></MATH></XDFAXIS></XDFTABLE>'%(ed(e['data'],e['vt'],len(e['y'] or [0]),len(e['x'])),u,1 if k>1 else 0,'X/%d'%k if k>1 else 'X'))
    o.append('</XDFFORMAT>')
    open(OUT+n+'.xdf','w',encoding='utf-8').write('\n'.join(o))
    import xml.dom.minidom; xml.dom.minidom.parse(OUT+n+'.xdf')
    print(n,len(L),'tables',sum(e['kind']=='map' for e in L),'maps; cells',sum(len(vals(d,e)) for e in L),'scalars',ns,'gaps',len(gaps),sum(b-a for a,b in gaps))
    import collections
    print(collections.Counter(e['cat'] for e in L).most_common()); print(collections.Counter(CF[e['conf']] for e in L))
    print('differ from twin',sum(1 for e in L if 'm' in e and vals(d,e)!=vals(dB if d is dA else dA,e['m'])),'range bad',sum(1 for e in L if e['data']+len(vals(d,e))*SZ[e['vt']]>0x126000))
if __name__=='__main__':
    write(B,dB,LB,rB); write(A,dA,LA,rA)
