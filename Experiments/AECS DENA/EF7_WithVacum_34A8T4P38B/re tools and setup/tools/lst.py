from gl import *
V={'5420':'rpm','4854':'rpm','4B40':'load','4B3E':'load','5346':'MAP','3402':'baro','5192':'cool','5196':'cool2','54F4':'kmh','556E':'kmh2','530E':'batt','4847':'gear','3584':'thr','49F0':'ped','49F8':'ped','4A16':'ped','4528':'fuelQ','1A70':'tstart','52B8':'IAT','43D6':'idleTgt','513E':'ct','3540':'ct','5366':'PR'}
def sh(x):
    o,k,v=x
    if isinstance(v,tuple) and v[0]=='m': s=V.get('%04X'%(v[1]&0xffff),'%04X'%(v[1]&0xffff) if v[1]>=0x40000000 and v[1]<0x40010000 else '%X'%v[1])
    else: s='?' 
    return s
def best(s,n):
    c=[x for x in s if isinstance(x[0],int)]
    r=[x for x in c if (axvals(x) and len(axvals(x))==n)]
    return (sorted(r,key=lambda x:(not isinstance(x[2],tuple) or x[2][0]!='m',str(x))) or [None])[0]
if __name__=='__main__':
    for k in sorted(T):
        v=T[k]; n,m,o=dims(*k)
        s='%05X %s %s%s '%(k[0],k[2],n,'x%d'%m if k[1]==2 else '')
        X=best(v['x'],n); Y=best(v['y'],m) if k[1]==2 else None
        s+=(sh(X) if X else '!') + (','+(sh(Y) if Y else '!') if k[1]==2 else '')
        d=rdv=struct.unpack_from('>'+{'u16':'H','s16':'h','u8':'B','s8':'b','?':'I','u32':'I'}[k[2][:3] if k[2][-1]=='h' else k[2]]*((n or 10)*m),A,o)
        s+=' %s..%s'%(min(d),max(d)) if min(d)!=max(d) else ' =%s'%d[0]
        s+=' f%X'%min(v['fn'])+(' >'+','.join('%04X'%(x&0xffff) for x in sorted(v['out'])[:2]) if v['out'] else '')
        print(s)
