"""Validate seedkey.py against the REAL firmware bytes.

There is no TriCore build of Unicorn or QEMU here, so this is a tiny TriCore
interpreter that executes the actual bytes of the cipher sub_800B2BD8 (decoded
with capstone) and compares the result to seedkey.py over many random seeds,
for both the plain path (levels 3/4) and the chained path (levels 5/6).

Run:
  python verify_seedkey.py            # 20000 seeds each path
  python verify_seedkey.py 2000       # fewer, faster

Result on KESENS_207_2001BA0095.bin: 20000/20000 match on both paths.
"""
import sys, os, struct, random, capstone

BASE = 0x80000000
M = 0xFFFFFFFF
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BIN = __import__('paths').NEW_BIN
IMG = open(BIN, 'rb').read()
md = capstone.Cs(capstone.CS_ARCH_TRICORE, capstone.CS_MODE_TRICORE_131)


class Mem:
    def __init__(self): self.m = {}
    def ld(self, a, n):
        v = 0
        for i in range(n): v |= self.m.get(a + i, 0) << (8 * i)
        return v
    def st(self, a, n, v):
        for i in range(n): self.m[a + i] = (v >> (8 * i)) & 0xFF
    def load_img(self, addr, nbytes):
        off = addr - BASE
        for i in range(nbytes): self.m[addr + i] = IMG[off + i]


def _decode(addr):
    off = addr - BASE if addr >= BASE else addr
    for ins in md.disasm(IMG[off:off + 8], addr, 1):
        return ins
    raise RuntimeError('decode fail @%08x' % addr)


def run_cipher(func, a4, a5):
    """Execute sub_800B2BD8 on the block at a4 (a5=0 plain, else chain pointer)."""
    D = [0] * 16; A = [0] * 16; SP = [0x70000000]
    A[4] = a4; A[5] = a5
    mem = Mem(); mem.load_img(0x80043B60, 0x20)
    pc = func; steps = 0
    while True:
        steps += 1
        if steps > 200000: raise RuntimeError('runaway')
        ins = _decode(pc); m = ins.mnemonic; ops = ins.op_str; nxt = pc + ins.size
        o = [x.strip() for x in ops.split(',')] if ops else []

        def rv(t):
            t = t.strip()
            if t == 'sp': return SP[0]
            if t[0] == 'd': return D[int(t[1:])]
            if t[0] == 'e': i = int(t[1:]); return (D[i + 1] << 32) | D[i]
            if t[0] == 'a': return A[int(t[1:])]
            if t[0] == '#': return int(t[1:], 0)
            return int(t, 0)

        def wd(t, v):
            t = t.strip(); v &= 0xFFFFFFFFFFFFFFFF
            if t[0] == 'd': D[int(t[1:])] = v & M
            elif t[0] == 'e': i = int(t[1:]); D[i] = v & M; D[i + 1] = (v >> 32) & M

        def wa(t, v):
            t = t.strip(); v &= M
            if t == 'sp': SP[0] = v
            else: A[int(t[1:])] = v

        def mem_operand():
            inside = ops[ops.index('[') + 1:ops.index(']')]
            tail = ops[ops.index(']') + 1:].split(',')[0].strip()
            disp = 0
            if tail.startswith('#'):
                iv = int(tail[1:], 0); disp = iv - 0x100000000 if iv & 0x80000000 else iv
            inc = inside.endswith('+'); areg = inside.rstrip('+')
            base = SP[0] if areg == 'sp' else A[int(areg[1:])]
            return areg, base, disp, inc

        if m == 'sub.a': wa(o[0], rv(o[0]) - rv(o[1]))
        elif m == 'mov': wd(o[0], rv(o[1]))
        elif m in ('mov.aa', 'mov.a'): wa(o[0], rv(o[1]))
        elif m == 'mov.d': wd(o[0], rv(o[1]))
        elif m == 'movh': wd(o[0], (rv(o[1]) << 16) & M)
        elif m == 'movh.a': wa(o[0], (rv(o[1]) << 16) & M)
        elif m == 'lea':
            if '[' in ops: _, base, disp, _ = mem_operand(); wa(o[0], base + disp)
            else: wa(o[0], rv(o[1]))
        elif m == 'addi': wd(o[0], rv(o[1]) + int(o[2][1:], 0))
        elif m == 'addih': wd(o[0], rv(o[1]) + (int(o[2][1:], 0) << 16))
        elif m == 'add': wd(o[0], (rv(o[0]) + rv(o[1])) if len(o) == 2 else (rv(o[1]) + rv(o[2])))
        elif m == 'xor': wd(o[0], (rv(o[0]) ^ rv(o[1])) if len(o) == 2 else (rv(o[1]) ^ rv(o[2])))
        elif m == 'sh':
            n = int(o[2][1:], 0) if o[2].startswith('#') else (lambda x: x - 0x100000000 if x & 0x80000000 else x)(rv(o[2]) & M)
            v = rv(o[1]) & M; wd(o[0], (v << n) & M if n >= 0 else (v >> (-n)) & M)
        elif m == 'sha':
            n = int(o[2][1:], 0)
            if n >= 0: wd(o[0], (rv(o[1]) << n) & M)
            else:
                sv = rv(o[1]) & M; sv = sv - 0x100000000 if sv & 0x80000000 else sv; wd(o[0], (sv >> (-n)) & M)
        elif m == 'extr.u':
            wd(o[0], (rv(o[1]) >> int(o[2][1:], 0)) & ((1 << int(o[3][1:], 0)) - 1))
        elif m == 'addsc.a':
            wa(o[0], rv(o[1]) + ((rv(o[2]) & M) << int(o[3][1:], 0)))
        elif m in ('ld.w', 'ld.d', 'ld.bu', 'ld.hu', 'ld.a'):
            areg, base, disp, inc = mem_operand(); n = {'ld.w': 4, 'ld.d': 8, 'ld.bu': 1, 'ld.hu': 2, 'ld.a': 4}[m]
            addr = base if inc else base + disp            # post-inc: use base, #disp is the step
            val = mem.ld(addr, n)
            (wa if m == 'ld.a' else wd)(o[0], val)
            if inc: wa(areg, base + disp)
        elif m in ('st.w', 'st.d', 'st.b', 'st.h', 'st.a'):
            areg, base, disp, inc = mem_operand(); n = {'st.w': 4, 'st.d': 8, 'st.b': 1, 'st.h': 2, 'st.a': 4}[m]
            addr = base if inc else base + disp
            mem.st(addr, n, rv(o[-1]))
            if inc: wa(areg, base + disp)
        elif m == 'jz.a':
            if rv(o[0]) == 0: nxt = int(o[1].lstrip('#'), 0)
        elif m == 'loop':
            if rv(o[0]) != 0: wa(o[0], rv(o[0]) - 1); nxt = int(o[1].lstrip('#'), 0)
        elif m == 'ret': break
        elif m == 'nop': pass
        else: raise RuntimeError('unhandled %s %s @%08x' % (m, ops, pc))
        pc = nxt
    return mem


def emu_seed_to_key(seed8, chain=None):
    block = 0x60000000
    mem = None
    A5 = 0
    if chain is not None:
        A5 = 0x50000000
    # set up a run with the block and optional chain preloaded
    D = [0] * 16; A = [0] * 16
    base_mem = Mem(); base_mem.load_img(0x80043B60, 0x20)
    base_mem.st(block, 4, int.from_bytes(seed8[0:4], 'big'))
    base_mem.st(block + 4, 4, int.from_bytes(seed8[4:8], 'big'))
    if chain is not None:
        base_mem.st(A5, 4, chain & M)
    _run_prepared(block, A5, base_mem)
    return base_mem.ld(block, 4).to_bytes(4, 'big') + base_mem.ld(block + 4, 4).to_bytes(4, 'big')


def _run_prepared(a4, a5, mem):
    """run_cipher but on a caller-supplied Mem (so we can preload the block)."""
    D = [0] * 16; A = [0] * 16; SP = [0x70000000]; A[4] = a4; A[5] = a5
    pc = 0x800B2BD8; steps = 0
    while True:
        steps += 1
        if steps > 200000: raise RuntimeError('runaway')
        ins = _decode(pc); m = ins.mnemonic; ops = ins.op_str; nxt = pc + ins.size
        o = [x.strip() for x in ops.split(',')] if ops else []

        def rv(t):
            t = t.strip()
            if t == 'sp': return SP[0]
            if t[0] == 'd': return D[int(t[1:])]
            if t[0] == 'e': i = int(t[1:]); return (D[i + 1] << 32) | D[i]
            if t[0] == 'a': return A[int(t[1:])]
            if t[0] == '#': return int(t[1:], 0)
            return int(t, 0)

        def wd(t, v):
            t = t.strip(); v &= 0xFFFFFFFFFFFFFFFF
            if t[0] == 'd': D[int(t[1:])] = v & M
            elif t[0] == 'e': i = int(t[1:]); D[i] = v & M; D[i + 1] = (v >> 32) & M

        def wa(t, v):
            t = t.strip(); v &= M
            if t == 'sp': SP[0] = v
            else: A[int(t[1:])] = v

        def mem_operand():
            inside = ops[ops.index('[') + 1:ops.index(']')]
            tail = ops[ops.index(']') + 1:].split(',')[0].strip()
            disp = 0
            if tail.startswith('#'):
                iv = int(tail[1:], 0); disp = iv - 0x100000000 if iv & 0x80000000 else iv
            inc = inside.endswith('+'); areg = inside.rstrip('+')
            base = SP[0] if areg == 'sp' else A[int(areg[1:])]
            return areg, base, disp, inc

        if m == 'sub.a': wa(o[0], rv(o[0]) - rv(o[1]))
        elif m == 'mov': wd(o[0], rv(o[1]))
        elif m in ('mov.aa', 'mov.a'): wa(o[0], rv(o[1]))
        elif m == 'mov.d': wd(o[0], rv(o[1]))
        elif m == 'movh': wd(o[0], (rv(o[1]) << 16) & M)
        elif m == 'movh.a': wa(o[0], (rv(o[1]) << 16) & M)
        elif m == 'lea':
            if '[' in ops: _, base, disp, _ = mem_operand(); wa(o[0], base + disp)
            else: wa(o[0], rv(o[1]))
        elif m == 'addi': wd(o[0], rv(o[1]) + int(o[2][1:], 0))
        elif m == 'addih': wd(o[0], rv(o[1]) + (int(o[2][1:], 0) << 16))
        elif m == 'add': wd(o[0], (rv(o[0]) + rv(o[1])) if len(o) == 2 else (rv(o[1]) + rv(o[2])))
        elif m == 'xor': wd(o[0], (rv(o[0]) ^ rv(o[1])) if len(o) == 2 else (rv(o[1]) ^ rv(o[2])))
        elif m == 'sh':
            n = int(o[2][1:], 0) if o[2].startswith('#') else (lambda x: x - 0x100000000 if x & 0x80000000 else x)(rv(o[2]) & M)
            v = rv(o[1]) & M; wd(o[0], (v << n) & M if n >= 0 else (v >> (-n)) & M)
        elif m == 'sha':
            n = int(o[2][1:], 0)
            if n >= 0: wd(o[0], (rv(o[1]) << n) & M)
            else:
                sv = rv(o[1]) & M; sv = sv - 0x100000000 if sv & 0x80000000 else sv; wd(o[0], (sv >> (-n)) & M)
        elif m == 'extr.u':
            wd(o[0], (rv(o[1]) >> int(o[2][1:], 0)) & ((1 << int(o[3][1:], 0)) - 1))
        elif m == 'addsc.a':
            wa(o[0], rv(o[1]) + ((rv(o[2]) & M) << int(o[3][1:], 0)))
        elif m in ('ld.w', 'ld.d', 'ld.bu', 'ld.hu', 'ld.a'):
            areg, base, disp, inc = mem_operand(); n = {'ld.w': 4, 'ld.d': 8, 'ld.bu': 1, 'ld.hu': 2, 'ld.a': 4}[m]
            addr = base if inc else base + disp
            val = mem.ld(addr, n)
            (wa if m == 'ld.a' else wd)(o[0], val)
            if inc: wa(areg, base + disp)
        elif m in ('st.w', 'st.d', 'st.b', 'st.h', 'st.a'):
            areg, base, disp, inc = mem_operand(); n = {'st.w': 4, 'st.d': 8, 'st.b': 1, 'st.h': 2, 'st.a': 4}[m]
            addr = base if inc else base + disp
            mem.st(addr, n, rv(o[-1]))
            if inc: wa(areg, base + disp)
        elif m == 'jz.a':
            if rv(o[0]) == 0: nxt = int(o[1].lstrip('#'), 0)
        elif m == 'loop':
            if rv(o[0]) != 0: wa(o[0], rv(o[0]) - 1); nxt = int(o[1].lstrip('#'), 0)
        elif m == 'ret': break
        elif m == 'nop': pass
        else: raise RuntimeError('unhandled %s %s @%08x' % (m, ops, pc))
        pc = nxt


if __name__ == '__main__':
    import seedkey as S
    K = list(struct.unpack_from('<4I', IMG, 0x43B60))
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    random.seed(1234); fa = 0
    for _ in range(N):
        seed = random.getrandbits(64).to_bytes(8, 'big')
        if emu_seed_to_key(seed) != S.seed_to_key(seed, K): fa += 1
    print('plain  (levels 3/4): %d/%d match, %d mismatch' % (N - fa, N, fa))
    random.seed(99); fb = 0
    for _ in range(N):
        seed = random.getrandbits(64).to_bytes(8, 'big'); w = random.getrandbits(32)
        if emu_seed_to_key(seed, chain=w) != S.seed_to_key(seed, K, chain=w): fb += 1
    print('chained (levels 5/6): %d/%d match, %d mismatch' % (N - fb, N, fb))
    sys.exit(0 if fa == 0 and fb == 0 else 1)
