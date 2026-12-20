"""Validate the boot-loader SecurityAccess key against the REAL firmware bytes.

The boot block has its own seed/key, separate from the application XTEA
(see docs/SECURITY_ACCESS.md). The expected key is computed by:

  sub_800083F8   stage-2 diffusion, which internally calls
  sub_8000847E   stage-1 custom CRC-16

See docs/BOOTLOADER.md. There is no TriCore build of Unicorn/QEMU here, so this
is a tiny TriCore interpreter that executes the ACTUAL bytes of both functions
(decoded with capstone) and compares the result to a clean Python
reimplementation (boot_key_py) over many random inputs.

Inputs to the key calc (all 32-bit):
  D1740   RAM D0001740 -- the per-session value; all 4 bytes seed the CRC
          (the end pointer is inclusive) and its full value seeds the
          stage-2 accumulator.
  W0      RAM D0001738 -- first  seed-derived word (LE u32 of seed bytes 0..3)
  W1      RAM D000173C -- second seed-derived word (LE u32 of seed bytes 4..7)

Run:
  python verify_boot_seedkey.py            # 40000 random cases
  python verify_boot_seedkey.py 2000       # fewer, faster
"""
import sys, os, random, capstone

BASE = 0x80000000
M = 0xFFFFFFFF
A0 = 0xD0008010          # a0 base: a0 - 0x7ba4 == D000046C
D1738, D173C, D1740, D176C = 0xD0001738, 0xD000173C, 0xD0001740, 0xD000176C
STAGE2 = 0x800083F8      # sub_800083F8
STAGE1 = 0x8000847E      # sub_8000847E (called by stage 2)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BIN = __import__('paths').NEW_BIN
IMG = open(BIN, 'rb').read()
md = capstone.Cs(capstone.CS_ARCH_TRICORE, capstone.CS_MODE_TRICORE_131)

_dcache = {}
def _decode(addr):
    if addr in _dcache: return _dcache[addr]
    off = addr - BASE
    for ins in md.disasm(IMG[off:off + 8], addr, 1):
        _dcache[addr] = ins
        return ins
    raise RuntimeError('decode fail @%08x' % addr)


# Python reference implementation under test (single source of truth):
from boot_seedkey import boot_key as boot_key_py


# ---------------------------------------------------------------------------
# Tiny TriCore interpreter that runs the real bytes of sub_800083F8 / 847E
# ---------------------------------------------------------------------------
def boot_key_emu(D1740_v, W0, W1):
    D = [0] * 16; A = [0] * 16
    mem = {}
    def mld(a, n):
        v = 0
        for i in range(n): v |= mem.get(a + i, 0) << (8 * i)
        return v
    def mst(a, n, v):
        for i in range(n): mem[a + i] = (v >> (8 * i)) & 0xFF
    # set up RAM the firmware reads
    A[0] = A0
    mst(D1738, 4, W0); mst(D173C, 4, W1); mst(D1740, 4, D1740_v)
    SP = 0x70000000
    D[4] = D1740_v                       # arg d4 (the handler loads D0001740 into d4)

    def rv(t):
        t = t.strip()
        if t == 'sp': return SP
        if t[0] == 'd': return D[int(t[1:])]
        if t[0] == 'a': return A[int(t[1:])]
        if t[0] == '#':
            iv = int(t[1:], 0)
            return iv & M if iv >= 0 else iv & M
        raise RuntimeError('rv? ' + t)

    def wd(t, v):
        D[int(t[1:])] = v & M
    def wa(t, v):
        if t == 'sp':
            nonlocal SP; SP = v & M
        else: A[int(t[1:])] = v & M

    def sext(v, bits):
        v &= (1 << bits) - 1
        return v - (1 << bits) if v & (1 << (bits - 1)) else v

    def mem_operand(ops, size):
        inside = ops[ops.index('[') + 1:ops.index(']')]
        tail = ops[ops.index(']') + 1:].split(',')[0].strip()
        disp = 0
        if tail.startswith('#'):
            disp = int(tail[1:], 0)          # capstone already renders sign, e.g. #-4
        pre = inside.startswith('+')
        post = inside.endswith('+')
        areg = inside.strip('+')
        base = SP if areg == 'sp' else A[int(areg[1:])]
        if pre:                      # [+a]#disp : a += disp, then access a
            return areg, base + disp, base + disp, True
        if post:                     # [a+]      : access a, then a += (disp or size)
            step = disp if disp else size
            return areg, base, base + step, True
        return areg, base + disp, None, False

    pc = STAGE2; stack = []; steps = 0
    while True:
        steps += 1
        if steps > 200000: raise RuntimeError('runaway')
        ins = _decode(pc); m = ins.mnemonic; ops = ins.op_str
        o = [x.strip() for x in ops.split(',')] if ops else []
        nxt = pc + ins.size

        if m == 'sub.a': wa(o[0], rv(o[0]) - rv(o[1]))
        elif m == 'lea':
            _, addr, _, _ = mem_operand(ops, 0); wa(o[0], addr)
        elif m in ('mov', 'mov.d', 'mov.u'): wd(o[0], rv(o[1]))
        elif m in ('mov.a', 'mov.aa'): wa(o[0], rv(o[1]))
        elif m == 'movh': wd(o[0], (rv(o[1]) << 16) & M)
        elif m == 'addi': wd(o[0], rv(o[1]) + int(o[2][1:], 0))
        elif m == 'add':
            if len(o) == 2: wd(o[0], rv(o[0]) + rv(o[1]))
            else: wd(o[0], rv(o[1]) + rv(o[2]))
        elif m == 'rsub':
            wd(o[0], int(o[2][1:], 0) - rv(o[1]) if len(o) == 3 else -rv(o[0]))
        elif m == 'and':
            if len(o) == 2: wd(o[0], rv(o[0]) & rv(o[1]))
            else: wd(o[0], rv(o[1]) & rv(o[2]))
        elif m == 'or':
            if len(o) == 2: wd(o[0], rv(o[0]) | rv(o[1]))
            else: wd(o[0], rv(o[1]) | rv(o[2]))
        elif m == 'xor':
            if len(o) == 2: wd(o[0], rv(o[0]) ^ rv(o[1]))
            else: wd(o[0], rv(o[1]) ^ rv(o[2]))
        elif m == 'xnor':
            if len(o) == 2: wd(o[0], ~(rv(o[0]) ^ rv(o[1])))
            else: wd(o[0], ~(rv(o[1]) ^ rv(o[2])))
        elif m == 'nor':
            if len(o) == 2: wd(o[0], ~(rv(o[0]) | rv(o[1])))
            else: wd(o[0], ~(rv(o[1]) | rv(o[2])))
        elif m == 'sha':
            if len(o) == 2:                      # sha dX, #n  (in place)
                n = int(o[1][1:], 0); src = rv(o[0])
            else:
                n = int(o[2][1:], 0); src = rv(o[1])
            if n >= 0: wd(o[0], (src << n) & M)
            else: wd(o[0], (sext(src, 32) >> (-n)) & M)
        elif m == 'extr':                        # signed extract
            pos = rv(o[2]) if not o[2].startswith('#') else int(o[2][1:], 0)
            w = int(o[3][1:], 0)
            wd(o[0], sext((rv(o[1]) >> pos) & ((1 << w) - 1), w) & M)
        elif m == 'extr.u':
            pos = rv(o[2]) if not o[2].startswith('#') else int(o[2][1:], 0)
            w = int(o[3][1:], 0)
            wd(o[0], (rv(o[1]) >> pos) & ((1 << w) - 1))
        elif m in ('ld.w', 'ld.bu', 'ld.hu', 'ld.a'):
            n = {'ld.w': 4, 'ld.bu': 1, 'ld.hu': 2, 'ld.a': 4}[m]
            areg, addr, after, inc = mem_operand(ops, n)
            (wa if m == 'ld.a' else wd)(o[0], mld(addr, n))
            if inc: wa(areg, after)
        elif m in ('st.w', 'st.b', 'st.h', 'st.a'):
            n = {'st.w': 4, 'st.b': 1, 'st.h': 2, 'st.a': 4}[m]
            areg, addr, after, inc = mem_operand(ops, n)
            mst(addr, n, rv(o[-1]))
            if inc: wa(areg, after)
        elif m == 'j': nxt = int(o[0].lstrip('#'), 0)
        elif m == 'jlt.u':
            if (rv(o[0]) & M) < (rv(o[1]) & M): nxt = int(o[2].lstrip('#'), 0)
        elif m == 'jge.u':
            if (rv(o[0]) & M) >= (rv(o[1]) & M): nxt = int(o[2].lstrip('#'), 0)
        elif m == 'jeq':
            if (rv(o[0]) & M) == (rv(o[1]) & M): nxt = int(o[2].lstrip('#'), 0)
        elif m == 'jne':
            if (rv(o[0]) & M) != (rv(o[1]) & M): nxt = int(o[2].lstrip('#'), 0)
        elif m == 'jltz':
            if sext(rv(o[0]), 32) < 0: nxt = int(o[1].lstrip('#'), 0)
        elif m == 'call':
            stack.append(nxt); nxt = int(o[0].lstrip('#'), 0)
        elif m == 'ret':
            if stack: nxt = stack.pop()
            else: break
        elif m == 'nop': pass
        else: raise RuntimeError('unhandled %s | %s @%08x' % (m, ops, pc))
        pc = nxt
    return D[2] & M                              # expected key returned in d2


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40000
    rnd = random.Random(0xB007)
    bad = 0
    # a few fixed edge cases first
    cases = [(0, 0, 0), (M, M, M), (1, 0, 0), (0x00ABCDEF, 0x12345678, 0x9ABCDEF0)]
    cases += [(rnd.getrandbits(32), rnd.getrandbits(32), rnd.getrandbits(32))
              for _ in range(n)]
    for d1740, w0, w1 in cases:
        ref = boot_key_py(d1740, w0, w1)
        emu = boot_key_emu(d1740, w0, w1)
        if ref != emu:
            bad += 1
            if bad <= 5:
                print('MISMATCH D1740=%08x W0=%08x W1=%08x  py=%08x  emu=%08x'
                      % (d1740, w0, w1, ref, emu))
    total = len(cases)
    print('%d/%d match (boot_key_py vs real firmware bytes)' % (total - bad, total))
    sys.exit(1 if bad else 0)
