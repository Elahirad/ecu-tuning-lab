import glob,re,struct,sys
def mfc(b,lo=0,hi=None):
    """length-prefixed (u32) printable strings"""
    out=[];hi=hi or len(b);i=lo
    while i<hi-4:
        n=struct.unpack_from('<I',b,i)[0]
        if 2<=n<200 and i+4+n<=hi and all(32<=c<127 or c in(0xb0,0xb5,0xd8,0xb2,0xb3) for c in b[i+4:i+4+n]): out.append((i,b[i+4:i+4+n].decode('latin1'))); i+=4+n
        else: i+=1
    return out
