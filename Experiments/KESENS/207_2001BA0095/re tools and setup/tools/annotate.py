"""Produce annotated disassembly + symbol exports from the analysis state.

Outputs (in out/):
  disasm.txt        full annotated listing of all discovered code
  functions.txt     function list with names, sizes, caller counts
  symbols.csv       address,type,name,comment  (for any tool)
  ghidra_apply_symbols.py  Ghidra (Jython) script that creates the labels
"""
import os, sys, pickle, json, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import OUT, BASE, LIB, data, fold, decode, PSPR_BASE, PSPR_FLASH, PSPR_SIZE

S = pickle.load(open(os.path.join(OUT, 'state.pkl'), 'rb'))
cat = json.load(open(os.path.join(OUT, 'calibration_catalog.json')))
axes = json.load(open(os.path.join(OUT, 'axes.json')))
maps_kp = json.load(open(os.path.join(OUT, 'maps.json')))

sym = {}        # addr -> (name, type, comment)


def add(a, name, typ, comment=''):
    if a not in sym:
        sym[a] = (name, typ, comment)


# ---- fixed / reverse-engineered names ---------------------------------------
KNOWN_FUNCS = {
    0x80000078: ('boot_reset_entry', 'Boot block reset entry: PC-relative relocation, CSA init, BTV'),
    0x800000F0: ('boot_main_init', 'Boot block init after relocation'),
    0x800016BE: ('boot_crc32_words', 'Bitwise reflected CRC32 (0xEDB88320) over words, seed in d4'),
    0x8000471C: ('boot_check_segment_header', 'Parses 0x10/0x40/0x60 headers, verifies CRC==0xCAFEAFFE'),
    0x8000469A: ('boot_check_segment_end', 'Checks segment end marker 0xDEADBEEF'),
    0x8009AD24: ('app_start', 'Application C startup: sets A0/A1/A8/A9, CSA, BIV, copies .data'),
    0x800C7D38: ('crc32_update', 'Table CRC32 update(a4=buf,d4=len,d5=crc); table @0x80041974'),
    0x800C7B90: ('crc_background_monitor', 'Cyclic flash CRC monitor (init -1, final NOT)'),
    0x8009E488: ('pedal_characteristic_select', 'Selects 1 of 7 pedal maps by D000149E, map_dist_u16'),
}
for a, (n, c) in KNOWN_FUNCS.items():
    add(a, n, 'func', c)
for a, (n, role) in LIB.items():
    add(a, 'lib_' + n, 'func', 'interpolation/math library (%s)' % role)

# PSPR trampolines (stubs that jump into scratch-pad RAM copy)
for a in sorted(S['funcs']):
    if 0x800B81C4 <= a < 0x800B82A0:
        d0, d1 = decode(a), decode(a + 4)
        if d0 and d0[1] == 'movh.a' and '0xd400' in d0[2] and d1:
            off = int(d1[2].split('#')[1], 16)
            tgt = PSPR_FLASH + off
            nm = sym.get(a, ('stub_%X' % a,))[0]
            add(tgt, nm.replace('lib_', 'pspr_'), 'func',
                'PSPR code @%08X (flash image %08X)' % (PSPR_BASE + off, tgt))

# ISRs
for slot in range(1, 256):
    a = 0x80050000 + slot * 32
    d0 = decode(a)
    if d0 and d0[1] == 'bisr':
        add(a, 'IVT_prio%02d' % slot, 'func', 'interrupt vector, priority %d' % slot)
        pc = a + d0[0]
        for _ in range(4):
            dd = decode(pc)
            if not dd:
                break
            if dd[1] in ('j', 'call'):
                t = int(dd[2].split('#')[1], 16)
                add(t, 'isr_prio%02d' % slot, 'func', 'ISR body for priority %d' % slot)
                break
            pc += dd[0]

# RAM variables (inferred from axis breakpoints)
RAM_VARS = {
    0xD0000B1E: ('nmot_raw', 'engine speed, 0.25 rpm/bit (axes 2400..24000 = 600..6000 rpm)'),
    0xD0000F44: ('load_raw', 'engine load / rel. air charge (axes up to 8533; ~42.67/bit = 1%)'),
    0xD0000C62: ('pedal_raw', 'accelerator pedal position 0..65535 = 0..100%'),
    0xD00017DF: ('nmot_40rpm', 'engine speed byte = nmot_raw/160 = rpm/40 (0x80086346)'),
    0xD0001874: ('ubatt_raw', 'battery voltage? 0.1 V/bit (dwell-time axis 6..21 V)'),
    0xD000149E: ('pedal_map_selector', 'selects 1 of 7 pedal maps (gear / mode?)'),
    0xD0000688: ('throttle_in_x', 'X input of Throttle map'),
    0xD00006A0: ('throttle_in_y', 'Y input of Throttle / Fuel-at-pedal maps'),
}
for a, (n, c) in RAM_VARS.items():
    add(a, n, 'ram', c)

# calibration objects
kp_names = collections.defaultdict(list)
for mp in maps_kp:
    kp_names[BASE + mp['data']].append(mp['name'])
for o in cat:
    a = o['addr']
    base = (o['kp_names'][0] if o['kp_names'] else '')
    base = re.sub(r'[^A-Za-z0-9]+', '_', base).strip('_')
    nm = '%s_%s_%X' % (o['kind'], base, a - BASE) if base else '%s_%X' % (o['kind'], a - BASE)
    cm = '%s %sx%s w%s X=%s Y=%s' % (o['lib'], o.get('nx'), o.get('ny'), o.get('width'),
                                     o.get('xin') or '-', o.get('yin') or '-')
    add(a, nm, 'cal', cm)
    for u in o['users']:
        if base and u not in sym:
            add(u, 'fn_uses_%s_%X' % (base, u), 'func', 'uses calibration %s' % nm)
for k, v in axes.items():
    a = int(k, 16)
    add(a, 'axis_%X' % (a - BASE), 'cal', 'axis n=%d w=%d input=%s pts=%s' % (
        v['n'], v['width'], ','.join(v['inputs']) or '-', v['pts'][:16]))
for mp in maps_kp:
    a = BASE + mp['data']
    add(a, 'kp_' + re.sub(r'[^A-Za-z0-9]+', '_', mp['name']).strip('_') + '_%X' % mp['data'], 'cal',
        'WinOLS mappack: %s %dx%d' % (mp['name'], mp['cols'], mp['rows']))

for f in S['funcs']:
    add(f, 'sub_%08X' % f, 'func', '')


def name_of(a):
    a2 = fold(a) if isinstance(a, int) else a
    if a2 in sym:
        return sym[a2][0]
    return None


# ---- function extents --------------------------------------------------------
owner_insns = collections.defaultdict(list)
for pc, f in S['owner'].items():
    owner_insns[f].append(pc)

with open(os.path.join(OUT, 'functions.txt'), 'w') as fo:
    fo.write('address   insns callers name / comment\n')
    for f in sorted(S['funcs']):
        n, _, c = sym.get(f, ('sub_%08X' % f, 'func', ''))
        fo.write('%08X %6d %7d %s  %s\n' % (f, len(owner_insns.get(f, [])),
                                          len(S['func_xrefs'].get(f, ())), n, c))

# reverse map pc -> referenced eas
refs_by_pc = collections.defaultdict(list)
for ea, sites in S['data_refs'].items():
    if isinstance(ea, int):
        for pc, k in sites:
            refs_by_pc[pc].append((ea, k))

IMG = open(os.environ.get('KBIN', __import__('paths').NEW_BIN), 'rb').read()
with open(os.path.join(OUT, 'disasm.txt'), 'w') as fo:
    fo.write('; KESENS_207_2001BA0095.bin  -  TriCore TC1.3.1 (TC1728), loaded at 0x80000000\n')
    fo.write('; Globals (app): A0=0xD0002BA8 A1=0x8004F100 A8=0 A9=0x800C9EA0 (cal pointer table)\n\n')
    last = None
    for pc in sorted(S['insns']):
        size, mn, ops = S['insns'][pc]
        if mn == 'st.t' and size == 4:   # capstone always prints the bit value as #1
            w = int.from_bytes(IMG[pc - 0x80000000:pc - 0x80000000 + 4], 'little')
            ops = re.sub(r'#[01]$', '#%d' % ((w >> 11) & 1), ops)
        if pc in S['funcs']:
            n, _, c = sym.get(pc, ('sub_%08X' % pc, '', ''))
            callers = sorted(S['func_xrefs'].get(pc, ()))
            fo.write('\n;' + '-' * 78 + '\n')
            fo.write('; %s  %s\n' % (n, c))
            if callers:
                fo.write('; callers: %s%s\n' % (', '.join('%08X' % x for x in callers[:8]),
                                                ' ...' if len(callers) > 8 else ''))
            fo.write('%s:\n' % n)
        elif last is not None and pc != last:
            fo.write('        ; ---\n')
        cmt = []
        m = re.search(r'#(0x[0-9a-f]+)$', ops)
        if mn in ('call', 'j', 'jl', 'ja', 'calla', 'jla') and m:
            nm = name_of(int(m.group(1), 16))
            if nm:
                cmt.append(nm)
        for ea, k in refs_by_pc.get(pc, []):
            nm = name_of(ea)
            if nm:
                cmt.append('%s %s' % (k, nm))
            elif 0xD0000000 <= ea < 0xD0010000 and k in ('ld', 'st', 'lea'):
                cmt.append('%s ram_%08X' % (k, ea))
            elif 0x80020000 <= fold(ea) < 0x80040000:
                cmt.append('%s cal+%05X' % (k, fold(ea) - BASE))
        if pc in S['ptr_loads']:
            slot, v = S['ptr_loads'][pc]
            if 0x800C9EA0 <= slot < 0x800CA320:
                cmt.append('calptr[%d]' % ((slot - 0x800C9EA0) // 4))
        line = '  %08X: %-10s %-32s' % (pc, mn, ops)
        if cmt:
            line += ' ; ' + ' | '.join(dict.fromkeys(cmt))
        fo.write(line + '\n')
        last = pc + size

with open(os.path.join(OUT, 'symbols.csv'), 'w') as fo:
    fo.write('address,type,name,comment\n')
    for a in sorted(sym):
        n, t, c = sym[a]
        fo.write('0x%08X,%s,%s,"%s"\n' % (a, t, n, c.replace('"', "'")))

# Ghidra script
with open(os.path.join(OUT, 'ghidra_apply_symbols.py'), 'w') as fo:
    fo.write('''# Ghidra (Jython) script: apply symbols from the KESENS_207 analysis.
# Load the .bin as raw binary, language TriCore (tc172x / TC1.3.x), base address 0x80000000.
# Then run this script from the Script Manager.
# @category KESENS
from ghidra.program.model.symbol import SourceType
af = currentProgram.getAddressFactory()
listing = currentProgram.getListing()
SYMS = [
''')
    for a in sorted(sym):
        n, t, c = sym[a]
        if t == 'ram':
            continue  # RAM lives outside the loaded image unless you add a block
        fo.write('    (0x%08X, %r, %r, %r),\n' % (a, t, n, c))
    fo.write(''']
for addr, typ, name, cmt in SYMS:
    a = af.getDefaultAddressSpace().getAddress(addr)
    try:
        createLabel(a, name, True, SourceType.USER_DEFINED)
        if typ == 'func':
            disassemble(a)
            if getFunctionAt(a) is None:
                createFunction(a, name)
        if cmt:
            setPlateComment(a, cmt)
    except Exception as e:
        print('failed %08X %s: %s' % (addr, name, e))
print('applied %d symbols' % len(SYMS))
''')

print('symbols', len(sym), 'functions', len(S['funcs']))
