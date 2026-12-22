"""Validate the PROGRAMMING/write-gate 0x27 key algorithm (handler 800C8D1C ->
engine sub_800AB4E8, key-check path at 800AB5A0) against the REAL firmware bytes.

Tiny TriCore interpreter (same technique as tools/verify_seedkey.py) executes the
actual bytes of sub_800AB4E8. We capture d2 (= computed key v0) at PC 800AB61C,
right after the 2-round XTEA loop and before the byte comparison, and compare it
to a clean Python reimplementation over many random seeds.
"""
import sys, os, struct, random, capstone

BASE = 0x80000000
M = 0xFFFFFFFF
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BIN = __import__('paths').NEW_BIN
IMG = open(BIN, 'rb').read()
md = capstone.Cs(capstone.CS_ARCH_TRICORE, capstone.CS_MODE_TRICORE_131)

A0 = 0xD0002BA8               # app small-data base (a0); a0+0x27D4 = 0xD000537C seed cell
SEED_CELL = A0 + 0x27D4
KEY_OFF = 0x42180
K = list(struct.unpack_from('<4I', IMG, KEY_OFF))
DELTA = 0x9E3779B9

_dc = {}
def _decode(addr):
    if addr in _dc: return _dc[addr]
    off = addr - BASE
    for ins in md.disasm(IMG[off:off+8], addr, 1):
        _dc[addr] = ins; return ins
    raise RuntimeError('decode fail @%08x' % addr)


def firmware_key(seed32):
    """Run real bytes of sub_800AB4E8 (d4=2 key-check path) and capture v0=d2."""
    D=[0]*16; A=[0]*16; SP=0x70000000
    mem={}
    def mld(a,n):
        v=0
        for i in range(n): v|=mem.get(a+i,0)<<(8*i)
        return v
    def mst(a,n,v):
        for i in range(n): mem[a+i]=(v>>(8*i))&0xFF
    # preload RAM seed (big-endian 4 bytes at SEED_CELL)
    mst(SEED_CELL,1,(seed32>>24)&0xFF); mst(SEED_CELL+1,1,(seed32>>16)&0xFF)
    mst(SEED_CELL+2,1,(seed32>>8)&0xFF); mst(SEED_CELL+3,1,seed32&0xFF)
    # preload the 16-byte key at 0x80042180 (firmware copies it to stack)
    for i in range(16): mem[0x80042180+i]=IMG[KEY_OFF+i]
    A[0]=A0; A[4]=0x60000000   # a4 = received-key buffer (irrelevant until compare)
    D[4]=2                     # d4 = 2 -> key-check path
    pc=0x800AB4E8; steps=0
    def sext(v,b):
        v&=(1<<b)-1
        return v-(1<<b) if v&(1<<(b-1)) else v
    while True:
        steps+=1
        if steps>200000: raise RuntimeError('runaway @%08x'%pc)
        if pc==0x800AB61C:        # loop done; d2 holds the final key
            return D[2]&M
        ins=_decode(pc); m=ins.mnemonic; ops=ins.op_str; nxt=pc+ins.size
        o=[x.strip() for x in ops.split(',')] if ops else []
        def rv(t):
            t=t.strip()
            if t=='sp': return SP
            if t[0]=='d': return D[int(t[1:])]
            if t[0]=='e': i=int(t[1:]); return (D[i+1]<<32)|D[i]
            if t[0]=='a': return A[int(t[1:])]
            if t[0]=='#': return int(t[1:],0)
            return int(t,0)
        def wd(t,v):
            t=t.strip(); v&=0xFFFFFFFFFFFFFFFF
            if t[0]=='d': D[int(t[1:])]=v&M
            elif t[0]=='e': i=int(t[1:]); D[i]=v&M; D[i+1]=(v>>32)&M
        def wa(t,v):
            nonlocal SP; v&=M
            if t=='sp': SP=v
            else: A[int(t[1:])]=v
        def memop():
            inside=ops[ops.index('[')+1:ops.index(']')]
            tail=ops[ops.index(']')+1:].split(',')[0].strip()
            disp=0
            if tail.startswith('#'):
                disp=int(tail[1:],0)   # capstone already renders the sign (e.g. #-0x10)
            inc=inside.endswith('+'); areg=inside.rstrip('+')
            base=SP if areg=='sp' else A[int(areg[1:])]
            return areg,base,disp,inc
        if m=='sub.a': wa(o[0], rv(o[0])-rv(o[1]))
        elif m=='mov': wd(o[0], rv(o[1]))
        elif m in ('mov.aa','mov.a'): wa(o[0], rv(o[1]))
        elif m=='mov.d': wd(o[0], rv(o[1]))
        elif m=='movh': wd(o[0], (rv(o[1])<<16)&M)
        elif m=='movh.a': wa(o[0], (rv(o[1])<<16)&M)
        elif m=='lea':
            if '[' in ops: _,base,disp,_=memop(); wa(o[0], base+disp)
            else: wa(o[0], rv(o[1]))
        elif m=='addi': wd(o[0], rv(o[1])+int(o[2][1:],0))
        elif m=='addih': wd(o[0], rv(o[1])+(int(o[2][1:],0)<<16))
        elif m=='add': wd(o[0], (rv(o[0])+rv(o[1])) if len(o)==2 else (rv(o[1])+rv(o[2])))
        elif m=='xor': wd(o[0], (rv(o[0])^rv(o[1])) if len(o)==2 else (rv(o[1])^rv(o[2])))
        elif m=='or': wd(o[0], (rv(o[0])|rv(o[1])) if len(o)==2 else (rv(o[1])|rv(o[2])))
        elif m=='and': wd(o[0], (rv(o[0])&rv(o[1])) if len(o)==2 else (rv(o[1])&rv(o[2])))
        elif m=='nor': wd(o[0], (~(rv(o[0])|rv(o[1]))) if len(o)==2 else (~(rv(o[1])|rv(o[2]))))
        elif m=='insert':
            # insert d_c, d_a, d_b, #pos, #width
            a=rv(o[1]); b=rv(o[2]); pos=int(o[3][1:],0); w=int(o[4][1:],0)
            mask=((1<<w)-1)
            wd(o[0], (a & ~(mask<<pos)) | ((b&mask)<<pos))
        elif m=='sh':
            n=int(o[2][1:],0) if o[2].startswith('#') else (lambda x:x-0x100000000 if x&0x80000000 else x)(rv(o[2])&M)
            v=rv(o[1])&M; wd(o[0], (v<<n)&M if n>=0 else (v>>(-n))&M)
        elif m=='sha':
            n=int(o[2][1:],0)
            if n>=0: wd(o[0], (rv(o[1])<<n)&M)
            else:
                sv=rv(o[1])&M; sv=sv-0x100000000 if sv&0x80000000 else sv; wd(o[0], (sv>>(-n))&M)
        elif m=='extr.u':
            wd(o[0], (rv(o[1])>>int(o[2][1:],0)) & ((1<<int(o[3][1:],0))-1))
        elif m=='addsc.a':
            wa(o[0], rv(o[1]) + ((rv(o[2])&M)<<int(o[3][1:],0)))
        elif m in ('ld.w','ld.d','ld.bu','ld.hu','ld.a'):
            areg,base,disp,inc=memop(); n={'ld.w':4,'ld.d':8,'ld.bu':1,'ld.hu':2,'ld.a':4}[m]
            addr=base if inc else base+disp
            val=mld(addr,n)
            (wa if m=='ld.a' else wd)(o[0], val)
            if inc: wa(areg, base+disp)
        elif m in ('st.w','st.d','st.b','st.h','st.a'):
            areg,base,disp,inc=memop(); n={'st.w':4,'st.d':8,'st.b':1,'st.h':2,'st.a':4}[m]
            addr=base if inc else base+disp
            mst(addr,n,rv(o[-1]))
            if inc: wa(areg, base+disp)
        elif m=='jne':
            if rv(o[0])!=rv(o[1]): nxt=int(o[2].lstrip('#'),0)
        elif m=='jeq':
            if rv(o[0])==rv(o[1]): nxt=int(o[2].lstrip('#'),0)
        elif m=='jlt.u':
            if (rv(o[0])&M)<(rv(o[1])&M): nxt=int(o[2].lstrip('#'),0)
        elif m=='jnz':
            if rv(o[0])!=0: nxt=int(o[1].lstrip('#'),0)
        elif m=='jz':
            if rv(o[0])==0: nxt=int(o[1].lstrip('#'),0)
        elif m=='j': nxt=int(o[0].lstrip('#'),0)
        elif m=='ret': return D[2]&M
        elif m=='nop': pass
        else: raise RuntimeError('unhandled %s | %s @%08x'%(m,ops,pc))
        pc=nxt


import prog_seedkey as P                     # the reimplementation under test (single source of truth)
def python_key(seed32, k=K):
    return P.seed_to_key(seed32, k)


if __name__=='__main__':
    N=int(sys.argv[1]) if len(sys.argv)>1 else 20000
    print('key words @0x42180 (LE):', ['%08X'%x for x in K], '=', repr(IMG[KEY_OFF:KEY_OFF+16]))
    random.seed(2024); bad=0
    for _ in range(N):
        s=random.getrandbits(32)
        fw=firmware_key(s); py=python_key(s)
        if fw!=py:
            bad+=1
            if bad<=5: print('MISMATCH seed=%08X fw=%08X py=%08X'%(s,fw,py))
    # edge cases
    for s in (0,1,0xFFFFFFFF,0x91013ED4,0x0BFB7D0E):
        fw=firmware_key(s); py=python_key(s)
        tag='OK' if fw==py else 'MISMATCH'
        if fw!=py: bad+=1
        print('seed=%08X  firmware_key=%08X  python_key=%08X  %s'%(s,fw,py,tag))
    print('%d/%d random match (python vs real firmware bytes)'%(N-bad,N))
    sys.exit(1 if bad else 0)