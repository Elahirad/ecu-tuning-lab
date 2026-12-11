import paths
import dump,struct
from dump import *
A=open(paths.AUTO,'rb').read(); B=open(paths.MANUAL,'rb').read()
def both(t,o,k,f=1,step=1,add=0):
    for nm,x in (('AUTO',A),('MANUAL',B)):
        dump.b=x; show(t+' '+nm,o,k,f,step,add)
def v16(o,n,x): return list(struct.unpack_from('>%dH'%n,x,o))
def vs(o,n,x): return list(struct.unpack_from('>%dh'%n,x,o))
