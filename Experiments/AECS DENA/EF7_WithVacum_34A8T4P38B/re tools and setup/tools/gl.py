import paths
import maps as M,collections,engine as E
from maps import *
A=b; B=open(paths.MANUAL,'rb').read()
T=collections.OrderedDict()
for e in M.L:
    k=(e[0],e[1],e[2]); d=T.setdefault(k,dict(x=set(),y=set(),fn=set(),sites=[],out=set()))
    d['x']|=e[6]; 
    if e[7]: d['y']|=e[7]
    d['fn'].add(e[5]); d['sites'].append(e[4]); d['out']|=e[8]
def dims(a,d,t):
    if d==2:
        return (u16(a),u16(a+2),a+4) if t[1:]!='8' else (b[a],b[a+1],a+3)
    if t[-1]=='h': return None,1,a
    if t in('u8','s8'): return b[a],1,a+2
    return u16(a),1,a+(4 if t in('?','u32') else 2)
