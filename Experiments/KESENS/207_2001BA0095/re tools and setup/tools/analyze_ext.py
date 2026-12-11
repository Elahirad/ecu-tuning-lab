"""Extended copy of analyze.py (adds split-axis lookup wrappers); used by editor/gen_defs.py.
Recursive-descent TriCore (TC1.3.1) analyzer for KESENS_207_2001BA0095.bin.

Register values are tracked along each path:
  int                 -> known constant (address or immediate)
  ('mem', ea)         -> value loaded from memory address ea (e.g. a RAM variable)
  ('dist', axis, inp) -> result of an axis-search ("distribution") call
"""
import capstone, re, struct, collections, os

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths; HERE = paths.ROOT
BIN = os.environ.get("KBIN") or paths.NEW_BIN
# per-build configuration
VERSIONS = {
    '2001BA0095': dict(entry=0x8009AD24, a9=0x800C9EA0, lib_shift=0, out='out'),
    '2001B30083': dict(entry=0x8009A9F8, a9=0x800C9B60, lib_shift=-0x340, out='out_B30083'),
}
VER = next((k for k in VERSIONS if k in os.path.basename(BIN)), '2001BA0095')
CFG = VERSIONS[VER]
APP_ENTRY = CFG['entry']
OUT = os.path.join(HERE, CFG['out'])
os.makedirs(OUT, exist_ok=True)
BASE = 0x80000000
data = open(BIN, 'rb').read()
SIZE = len(data)

md = capstone.Cs(capstone.CS_ARCH_TRICORE, capstone.CS_MODE_TRICORE_131)

CODE_RANGES = [(0x80000000, 0x8000C000), (0x80040000, 0x80100000)]

# PSPR (scratch-pad RAM) code image: copied from flash at startup
PSPR_BASE, PSPR_SIZE, PSPR_FLASH = 0xD4000000, 0xEF4, 0x80047AA0

APP_GLOBALS = {'a0': 0xD0002BA8, 'a1': 0x8004F100, 'a8': 0x0, 'a9': CFG['a9']}
BOOT_GLOBALS = {'a0': 0xD0008010, 'a1': 0x8000CD26}

# Interpolation / lookup service library (see README for details)
LIB = {
    # axis search -> distribution (index<<16 | frac)
    0x800B8A0E: ('axis_u8', 'search'), 0x800B8A88: ('axis_u16', 'search'),
    # curve from distribution (a4 = values, d4 = dist)
    0x800B8C18: ('curve_dist_u8', 'curve'), 0x800B8C36: ('curve_dist_u16', 'curve'),
    0x800B8C58: ('curve_dist_s8', 'curve'), 0x800B8C7A: ('curve_dist_s16', 'curve'),
    # map from two distributions (a4 = values, d4 = nx, d5 = distX, d6 = distY)
    0x800B8C98: ('map_dist_u8', 'map'), 0x800B8CE8: ('map_dist_u16', 'map'),
    0x800B8D48: ('map_dist_s8', 'map'), 0x800B8DA0: ('map_dist_s16', 'map'),
    # self-contained lookups (a4 = struct with inline axes)
    0x800B81F4: ('KL_u8u8', 'kl'), 0x800B81E8: ('KL_u16u16', 'kl'),
    0x800B823C: ('KL_s16s16', 'kl'), 0x800B826C: ('KL_u8s8', 'kl'),
    0x800B8200: ('KF_u8u8u8', 'kf'), 0x800B8260: ('KF_s16', 'kf'),
    0x800B886A: ('KF_u16_inline', 'kf'),
    0x800B820C: ('KL_step_u8u16', 'kl'), 0x800B81DC: ('KL_step_u16', 'kl'),
    # wrappers: n in d4, X=a4, Z=a5  ('cx', xtype, ztype)
    0x800B8706: ('cx:u8:u16', 'cx'), 0x800B8714: ('cx:u8:s8', 'cx'), 0x800B8722: ('cx:u16:u8', 'cx'),
    0x800B8730: ('cx:u16:s8', 'cx'), 0x800B873E: ('cx:u16:s16', 'cx'), 0x800B874C: ('cx:s8:u8', 'cx'),
    0x800B875A: ('cx:s16:u16', 'cx'), 0x800B8768: ('KF_step_u8', 'kf'), 0x800B8836: ('KF_s16b', 'kf'),
    # wrappers: nx d4, ny d5, X=a4, Y=a5, Z=a6, inputs d6,d7
    0x800B879E: ('mx:u8:u8:s8', 'mx'), 0x800B87C4: ('mx:u8:u16:u8', 'mx'), 0x800B87EA: ('mx:u8:u16:u16', 'mx'),
    0x800B8810: ('mx:u16:u8:u8', 'mx'), 0x800B889E: ('mx:s8:u8:u8', 'mx'), 0x800B88C4: ('mx:s16:u8:u16', 'mx'),
    0x800B88EA: ('mx:s16:u8:s16', 'mx'), 0x800B8910: ('mx:s16:u16:u16', 'mx'),
    0x800B8218: ('p8218', 'kl'), 0x800B8224: ('p8224', 'kl'), 0x800B8230: ('p8230', 'kl'), 0x800B8248: ('p8248', 'kl'), 0x800B8254: ('p8254', 'kl'),
    # arithmetic helpers
    0x800B848C: ('udiv32', 'math'), 0x800B84A2: ('udiv_sat_u16', 'math'),
    0x800B84C0: ('udiv_sat_u8', 'math'), 0x800B84E0: ('sdiv_sat_u16', 'math'),
    0x800B8574: ('pt1_filter_u', 'filter'), 0x800B85C4: ('pt1_filter_s', 'filter'),
    0x800B8594: ('ramp_u', 'filter'),
}
LIB = {k + CFG['lib_shift']: v for k, v in LIB.items()}


def in_code(a):
    if not isinstance(a, int):
        return False
    a = fold(a)
    return any(lo <= a < hi for lo, hi in CODE_RANGES)


def fold(a):
    if 0xA0000000 <= a < 0xA0200000:
        return a - 0x20000000
    if PSPR_BASE <= a < PSPR_BASE + PSPR_SIZE:
        return a - PSPR_BASE + PSPR_FLASH
    return a


def globals_for(entry):
    return BOOT_GLOBALS if entry < 0x8000C000 else APP_GLOBALS


def is_const(ea):
    ea = fold(ea)
    return 0x80000000 <= ea < 0x80000000 + SIZE


def rd32(ea):
    return struct.unpack_from('<I', data, fold(ea) - BASE)[0]


_cache = {}


def decode(addr):
    if addr in _cache:
        return _cache[addr]
    off = addr - BASE
    r = None
    if 0 <= off < SIZE:
        for i in md.disasm(data[off:off + 8], addr, 1):
            r = (i.size, i.mnemonic, i.op_str, data[off:off + i.size])
    _cache[addr] = r
    return r


IMM = re.compile(r'#(-?0x[0-9a-f]+|-?\d+)')
TERM = {'j', 'ja', 'ji', 'ret', 'rfe', 'rfm', 'loopu'}
CALLS = {'call', 'calla', 'jl', 'jla', 'fcall', 'fcalla'}
IND_CALLS = {'calli', 'jli', 'fcalli'}
COND = {'jeq', 'jne', 'jge', 'jge.u', 'jlt', 'jlt.u', 'jgez', 'jgtz', 'jlez',
        'jltz', 'jnz', 'jz', 'jz.a', 'jnz.a', 'jeq.a', 'jne.a', 'jz.t',
        'jnz.t', 'jned', 'jnei', 'loop'}
CLOBBER = ('d0', 'd1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7',
           'a2', 'a3', 'a4', 'a5', 'a6', 'a7', 'a11')
REG = re.compile(r'[ad]\d+|sp')


def branch_target(mn, ops):
    if mn == 'loop':
        m = re.search(r'(0x[0-9a-f]+)$', ops)
        return int(m.group(1), 16) if m else None
    m = re.search(r'#(0x[0-9a-f]+)$', ops)
    return int(m.group(1), 16) if m else None


def isint(v):
    return isinstance(v, int)


class Analyzer:
    def __init__(self):
        self.insns = {}
        self.funcs = set()
        self.func_xrefs = collections.defaultdict(set)
        self.data_refs = collections.defaultdict(set)   # ea -> {(pc, kind)}
        self.ind_sites = []
        self.bad = set()
        self.owner = {}
        self.csfr_writes = []
        self.ptr_loads = {}
        self.lib_calls = []          # (pc, func, target, {a4,d4,d5,d6})
        self.dist_stores = collections.defaultdict(set)  # RAM ea -> {(axis, inp)}

    def add_func(self, a, caller=None):
        if not isint(a):
            return
        a = fold(a)
        if not in_code(a) or a & 1:
            return
        if caller is not None:
            self.func_xrefs[a].add(caller)
        self.funcs.add(a)

    def ref(self, pc, ea, kind):
        if isint(ea):
            self.data_refs[ea & 0xffffffff].add((pc, kind))

    def explore_func(self, entry):
        work = [(entry, dict(globals_for(entry)))]
        seen = set()
        visits = collections.defaultdict(set)   # pc -> signatures of states seen
        while work:
            pc, regs = work.pop()
            regs = dict(regs)
            while True:
                if not in_code(pc):
                    break
                if pc in seen:
                    # re-walk a join point if the argument registers differ (max 6 variants)
                    sig = tuple(str(regs.get(r)) for r in ('a4', 'a5', 'a6', 'd4', 'd5', 'd6', 'd7'))
                    if sig in visits[pc] or len(visits[pc]) >= 6:
                        break
                    visits[pc].add(sig)
                else:
                    visits[pc].add(tuple(str(regs.get(r)) for r in ('a4', 'a5', 'a6', 'd4', 'd5', 'd6', 'd7')))
                dec = decode(pc)
                if dec is None:
                    self.bad.add(pc)
                    break
                size, mn, ops, raw = dec
                seen.add(pc)
                self.insns[pc] = (size, mn, ops)
                self.owner.setdefault(pc, entry)
                self.track(pc, mn, ops, regs)
                nxt = pc + size
                if mn in CALLS:
                    t = branch_target(mn, ops)
                    if t is not None:
                        self.add_func(t, pc)
                        t = fold(t)
                        if t in LIB:
                            args = {r: regs.get(r) for r in ('a4', 'a5', 'a6', 'd4', 'd5', 'd6', 'd7')}
                            self.lib_calls.append((pc, entry, t, args))
                    for r in CLOBBER:
                        regs.pop(r, None)
                    if t is not None and LIB.get(t, ('', ''))[1] == 'search':
                        regs['d2'] = ('dist', args['a4'], args['d4'])
                    pc = nxt
                    continue
                if mn in IND_CALLS:
                    m = re.match(r'(a\d+)', ops)
                    if m and isint(regs.get(m.group(1))):
                        self.add_func(regs[m.group(1)], pc)
                    self.ind_sites.append(pc)
                    for r in CLOBBER:
                        regs.pop(r, None)
                    pc = nxt
                    continue
                if mn in COND:
                    t = branch_target(mn, ops)
                    if t is not None and in_code(t) and len(work) < 2000:
                        work.append((t, regs))
                    pc = nxt
                    continue
                if mn in ('j', 'ja', 'loopu'):
                    t = branch_target(mn, ops)
                    if t is not None:
                        t = fold(t)
                        if t in LIB or (abs(t - entry) > 0x4000 and t in self.funcs):
                            self.func_xrefs[t].add(pc)   # tail call
                            if t in LIB:
                                args = {r: regs.get(r) for r in ('a4', 'a5', 'a6', 'd4', 'd5', 'd6', 'd7')}
                                self.lib_calls.append((pc, entry, t, args))
                        else:
                            work.append((t, regs))
                    break
                if mn == 'ji':
                    m = re.match(r'(a\d+)', ops)
                    if m and m.group(1) == 'a11':
                        break
                    v = regs.get(m.group(1)) if m else None
                    if in_code(v):
                        work.append((fold(v), regs))
                        break
                    self.ind_sites.append(pc)
                    break
                if mn in TERM:
                    break
                pc = nxt

    def kill(self, regs, dst):
        regs.pop(dst, None)
        if dst.startswith('e'):
            n = int(dst[1:]); regs.pop(f'd{n}', None); regs.pop(f'd{n+1}', None)
        if dst.startswith('p'):
            n = int(dst[1:]); regs.pop(f'a{n}', None); regs.pop(f'a{n+1}', None)

    def track(self, pc, mn, ops, regs):
        parts = [p.strip() for p in ops.split(',')]
        dst = parts[0] if parts else ''
        g = regs.get
        try:
            if mn in ('movh', 'movh.a') and len(parts) == 2:
                regs[dst] = (int(IMM.search(parts[1]).group(1), 0) << 16) & 0xffffffff
                return
            if mn in ('mov', 'mov.u', 'mov.a') and len(parts) == 2 and parts[1].startswith('#'):
                v = int(parts[1][1:], 0)
                regs[dst] = v & (0xffff if mn == 'mov.u' else 0xffffffff)
                return
            if mn in ('mov', 'mov.a', 'mov.d', 'mov.aa') and len(parts) == 2 and REG.fullmatch(parts[1]):
                if parts[1] in regs:
                    regs[dst] = regs[parts[1]]
                else:
                    regs.pop(dst, None)
                return
            if mn in ('extr.u', 'extr') and len(parts) == 4 and parts[1] in regs and not isint(g(parts[1])):
                regs[dst] = regs[parts[1]]   # keep provenance through zero/sign-extension
                return
            if mn in ('addi', 'addih', 'addih.a') and len(parts) == 3 and isint(g(parts[1])):
                v = int(parts[2][1:], 0)
                if mn != 'addi':
                    v <<= 16
                regs[dst] = (regs[parts[1]] + v) & 0xffffffff
                self.ref(pc, regs[dst], 'imm')
                return
            if mn in ('add.a', 'add') and len(parts) == 2 and parts[1].startswith('#') and isint(g(dst)):
                regs[dst] = (regs[dst] + int(parts[1][1:], 0)) & 0xffffffff
                return
            if mn == 'or' and len(parts) == 3 and isint(g(parts[1])) and parts[2].startswith('#'):
                regs[dst] = regs[parts[1]] | int(parts[2][1:], 0)
                self.ref(pc, regs[dst], 'imm')
                return
        except (AttributeError, ValueError):
            pass
        if mn == 'mtcr':
            m = re.match(r'#(-?0x[0-9a-f]+|-?\d+),\s*(d\d+)', ops)
            if m:
                self.csfr_writes.append((pc, int(m.group(1), 0) & 0xffff, g(m.group(2))))
        # --- memory operands ---
        ea = None
        m = re.search(r'\[(a\d+|sp)\](?:#(-?0x[0-9a-f]+|-?\d+))?', ops)
        if m:
            base = m.group(1)
            off = int(m.group(2), 0) if m.group(2) else 0
            if isint(g(base)):
                ea = (regs[base] + off) & 0xffffffff
        elif not re.search(r'\[', ops):
            m2 = re.search(r'#(0x[0-9a-f]{6,8})$', ops) or re.search(r'#(0x[0-9a-f]{6,8}),', ops)
            if m2 and (mn.startswith('ld') or mn.startswith('st') or mn == 'lea'):
                ea = int(m2.group(1), 16)
        is_ld = mn.startswith('ld')
        is_st = mn.startswith('st')
        if ea is not None:
            kind = 'lea' if mn == 'lea' else ('ld' if is_ld else ('st' if is_st else mn))
            self.ref(pc, ea, kind)
            if mn == 'lea':
                regs[dst] = ea
                return
            if is_st:
                src = parts[-1]
                v = g(src)
                if isinstance(v, tuple) and v[0] == 'dist':
                    self.dist_stores[ea].add((v[1], v[2]))
                return
            if is_ld and REG.fullmatch(dst):
                if mn in ('ld.a', 'ld.w') and is_const(ea):
                    v = rd32(ea)
                    regs[dst] = v
                    self.ptr_loads[pc] = (ea, v)
                    self.ref(pc, v, 'ptr')
                else:
                    regs[dst] = ('mem', ea)
                return
        if dst and re.fullmatch(r'[ad]\d+|e\d+|p\d+|sp', dst) and not is_st \
                and not mn.startswith('j') and mn != 'loop':
            self.kill(regs, dst)

    def run(self, seeds):
        for s in seeds:
            self.add_func(s)
        done = set()
        while True:
            todo = sorted(self.funcs - done)
            if not todo:
                break
            for f in todo:
                done.add(f)
                self.explore_func(f)


def ivt_seeds(biv=0x80050000, n=256):
    out = []
    for slot in range(1, n):
        a = biv + slot * 32
        d0 = decode(a)
        if d0 and d0[1] == 'bisr':
            out.append(a)
    return out


def plausible_func(a, maxn=400):
    if not in_code(a) or a & 1:
        return False
    pc, n = a, 0
    while n < maxn:
        dec = decode(pc)
        if dec is None:
            return False
        size, mn, ops, raw = dec
        if n == 0 and raw == b'\x00\x00\x00\x00':
            return False
        if mn in ('ret', 'rfe', 'j', 'ja', 'ji'):
            return n >= 1
        pc += size
        n += 1
    return False


def pointer_seeds(known_code):
    out = collections.Counter()
    for off in range(0, SIZE - 3, 4):
        v = fold(struct.unpack_from('<I', data, off)[0])
        if in_code(v) and not v & 1 and (BASE + off) not in known_code:
            out[v] += 1
    return out
