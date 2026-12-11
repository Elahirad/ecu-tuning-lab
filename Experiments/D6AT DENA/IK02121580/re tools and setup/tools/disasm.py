"""SH-2A disassembler.   python disasm.py IK02121580 6B3E0 6B460   (hex addresses; needs: pip install capstone)"""
import sys,struct
from paths import image
from capstone import *
n,lo,hi=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16)
d=open(image(n),'rb').read()
md=Cs(CS_ARCH_SH,CS_MODE_SH2A|CS_MODE_SHFPU|CS_MODE_BIG_ENDIAN)
o=lo
def sx(v,b): return v-(1<<b) if v>>(b-1)&1 else v
while o<hi:
    w,w2=struct.unpack_from('>HH',d,o);t=None;l=2
    if w&0xf00f==0: t='movi20 #0x%x,r%d'%(sx((w>>4&15)<<16|w2,20)&0xffffffff,w>>8&15);l=4
    elif w&0xf00f==1: t='movi20s #0x%x,r%d'%(sx((w>>4&15)<<16|w2,20)*256&0xffffffff,w>>8&15);l=4
    elif w&0xf000==0xd000:
        a=(o&~3)+4+(w&255)*4;t='mov.l 0x%x,r%d'%(struct.unpack_from('>I',d,a)[0],w>>8&15)
    elif w&0xf000==0x9000:
        a=o+4+(w&255)*2;t='mov.w #%d,r%d'%(struct.unpack_from('>h',d,a)[0],w>>8&15)
    elif w&0xf00f==0x3001:
        k=w2>>12;m,r=w>>4&15,w>>8&15;dd=w2&0xfff;l=4
        sz='bwlfbwlfBW'[k] if k<10 else '?'
        s={'b':1,'w':2,'l':4,'f':4,'B':1,'W':2}.get(sz,1)
        if k<4:t='mov.%s r%d,@(%d,r%d)'%(sz,m,dd*s,r)
        elif k<8:t='mov.%s @(%d,r%d),r%d'%(sz,dd*s,m,r)
        elif k<10:t='movu.%s @(%d,r%d),r%d'%(sz.lower(),dd*s,m,r)
    elif w&0xf00f==0x3009: t='bitop12 %04x %04x'%(w,w2);l=4
    if t is None:
        i=next(md.disasm(d[o:o+4],o),None)
        if i: t=i.mnemonic+' '+i.op_str;l=i.size
        else: t='.word %04x'%w
    print('%06x %s'%(o,t));o+=l
