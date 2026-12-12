"""Checksum verifier / corrector for KESENS_207 (Bosch ME17.8.8, TC1728).

The protection has three layers. Only the first runs at every power-up.
See docs/ARCHITECTURE.md section 2 for the addresses in the code.

1. START-UP (boot block, sub_8000462C with mode 3)
   For each segment header (0x00000 boot, 0x20000 cal, 0x40000 app):
     * CRC over header[0x00..0x33]                       compensation word at +0x30
     * CRC over header + descriptor table (0x38+n*0x20)  compensation word right after the table
     * end marker 0xDEADBEEF at the address in header+0x0C
     * every descriptor whose type has bit 0x100000 (only cal 0x20100-0x20203)
   Plus the pairing key: word at cal 0x3FE74 must equal word at app 0xFFE78.
   The big ranges (whole boot, whole cal, whole app) are NOT checked here.

2. ON TESTER REQUEST (boot routine 0x80002846, mode 7, e.g. after programming)
   Every descriptor range is checked with its method and the result goes back
   in the diagnostic response. Both stock dumps FAIL the whole-cal CRC here,
   because the car maker changed 0x20034-0x2FFFF after Bosch built the file.

3. RUN TIME (application, sub_8004CAD6, 1000 bytes per call)
   Additive sum over the descriptors with type bit 0x40000:
     cal 0x20238-0x20623  skipped when byte 0x2024B == 0x55 (stock: skipped)
     app 0x48998-0x4D243  skipped when byte 0x2024A == 0x55 (stock: checked)
   The app range holds the checksum monitor itself: patching it breaks the sum.
   If byte 0x20625 == 0x33 one is added to the sum, which forces a failure (test switch).

Descriptor (0x20 bytes, first at header+0x30):
  +0x00 compensation word (first one) / method bytes of the previous descriptor
  +0x04 type   +0x08 start   +0x0C end (inclusive)   +0x10 seed 0xFADECAFE   +0x14 expected 0xCAFEAFFE
  +0x18, +0x1C pointers (cal: app key 0x800FFE78, cal key 0x8003FE74)
  +0x20 byte = method index in the boot's table at 0x80004FB8, +0x21 = 0x10 (table owner: boot)
Methods used: 0 = reflected CRC-32 (0xEDB88320) seeded with `seed`, inverted
                  == zlib.crc32(block, ~seed)
              16 = seed + sum of 16-bit LE halfwords, the last 32-bit word added whole

Not checked by any code found:
  * sum16 table at 0x20204: (start, end, sum, ~sum) for 0x20034-0x2FFFF and 0x30000-0x3FE73.
    The first entry is wrong in both stock dumps, the second is right.
  * CVN: plain CRC-32 of 0x20000-0x3FF03, computed in the background and only reported (OBD mode 09).

usage:
  python checksum.py                       verify the reference dump
  python checksum.py in.bin                verify a file
  python checksum.py in.bin out.bin --fix  write a corrected copy (never in place)
"""
import sys, struct, zlib, os

BASE = 0x80000000
SEGMENTS = [0x00000, 0x20000, 0x40000]   # file offsets of segment headers
KEY_CAL, KEY_APP = 0x3FE74, 0xFFE78
FLAG_CAL_SUM_OFF, FLAG_APP_SUM_OFF, FLAG_SUM_TEST = 0x2024B, 0x2024A, 0x20625
M32 = 0xFFFFFFFF

u32 = lambda d, o: struct.unpack_from('<I', d, o)[0]


def crc(d, s, e, seed):
    """Boot method 0 over d[s:e] (e exclusive)."""
    return zlib.crc32(bytes(d[s:e]), ~seed & M32)


def sum16(d, s, e, seed):
    """Boot method 16 / app monitor over d[s:e] (e exclusive, length a multiple of 4):
    seed + every 16-bit halfword except the last word, which is added as one 32-bit value."""
    return (seed + sum(struct.unpack_from('<%dH' % ((e - 4 - s) // 2), d, s)) + u32(d, e - 4)) & M32


def force_crc(d, at, s, seed, target):
    """Set the word at `at` (last word of d[s:at+4]) so the CRC hits `target`."""
    st = crc(d, s, at, seed)
    c0 = zlib.crc32(b'\0\0\0\0', st)
    cols = [zlib.crc32(struct.pack('<I', 1 << i), st) ^ c0 for i in range(32)]
    rhs = target ^ c0
    rows = [[sum(1 << i for i in range(32) if cols[i] >> b & 1), rhs >> b & 1] for b in range(32)]
    piv, r = {}, 0
    for col in range(32):
        sel = next((k for k in range(r, 32) if rows[k][0] >> col & 1), None)
        if sel is None:
            continue
        rows[r], rows[sel] = rows[sel], rows[r]
        for k in range(32):
            if k != r and rows[k][0] >> col & 1:
                rows[k][0] ^= rows[r][0]; rows[k][1] ^= rows[r][1]
        piv[col] = r; r += 1
    x = sum(1 << c for c, rr in piv.items() if rows[rr][1])
    struct.pack_into('<I', d, at, x)
    assert crc(d, s, at + 4, seed) == target


def force_sum(d, at, s, seed, target):
    struct.pack_into('<I', d, at, 0)
    struct.pack_into('<I', d, at, (target - sum16(d, s, at + 4, seed)) & M32)
    assert sum16(d, s, at + 4, seed) == target


def checks(d):
    """List every check: dict(name, when, ok, fix) where fix(d) repairs it in place.
    when: 'start-up', 'run time', 'on request', 'switched off', 'not checked'.
    Ordered so that inner blocks come before the blocks that contain them."""
    out, big = [], []
    for seg in SEGMENTS:
        descs, off = [], seg + 0x30
        while off + 0x18 <= len(d):
            t, s, e, seed, exp = struct.unpack_from('<5I', d, off + 4)
            if (seed, exp) != (0xFADECAFE, 0xCAFEAFFE):
                break
            descs.append(dict(off=off, type=t, s=s - BASE, e=e - BASE, seed=seed, exp=exp,
                              method=d[off + 0x20], owner=d[off + 0x21]))
            off += 0x20
        if not descs:
            continue
        tbl = off + 4   # compensation word of the header + table CRC (after the terminating method word)
        seed, exp = 0xFADECAFE, 0xCAFEAFFE
        out.append(dict(name='header %05X-%05X' % (seg, seg + 0x33), when='start-up',
                        ok=crc(d, seg, seg + 0x34, seed) == exp,
                        fix=lambda d, seg=seg: force_crc(d, seg + 0x30, seg, 0xFADECAFE, 0xCAFEAFFE)))
        out.append(dict(name='header+table %05X-%05X' % (seg, tbl + 3), when='start-up',
                        ok=crc(d, seg, tbl + 4, seed) == exp,
                        fix=lambda d, seg=seg, tbl=tbl: force_crc(d, tbl, seg, 0xFADECAFE, 0xCAFEAFFE)))
        end = u32(d, seg + 0x0C) - BASE
        out.append(dict(name='end marker at %05X' % end, when='start-up',
                        ok=0 <= end < len(d) - 3 and u32(d, end) == 0xDEADBEEF, fix=None))
        for x in descs:
            s, e = x['s'], x['e'] + 1
            if not (0 <= s < e <= len(d)) or x['owner'] == 0:
                continue
            m = x['method']
            if m == 0:
                ok = crc(d, s, e, x['seed']) == x['exp']
                fix = lambda d, s=s, e=e, x=x: force_crc(d, e - 4, s, x['seed'], x['exp'])
            elif m == 16:
                ok = sum16(d, s, e, x['seed']) == x['exp']
                fix = lambda d, s=s, e=e, x=x: force_sum(d, e - 4, s, x['seed'], x['exp'])
            else:
                ok, fix = None, None
            kind = 'CRC' if m == 0 else 'sum' if m == 16 else 'method %d' % m
            name = '%s %05X-%05X (type %06X)' % (kind, s, e - 1, x['type'])
            if x['type'] & 0x100000:
                when = 'start-up'
            elif x['type'] & 0x40000:
                flag = FLAG_CAL_SUM_OFF if seg == 0x20000 else FLAG_APP_SUM_OFF
                when = 'switched off' if d[flag] == 0x55 else 'run time'
                if when == 'run time' and d[FLAG_SUM_TEST] == 0x33:
                    name += ' [test switch 0x20625=0x33 forces a failure]'
            else:
                when = 'on request'
            (big if e - s > 0x10000 else out).append(dict(name=name, when=when, ok=ok, fix=fix))
    out += big
    if len(d) < 0x100000:
        return out   # not a full flash image (an EEPROM dump, or a partial read)
    out.append(dict(name='pairing key cal %05X = app %05X' % (KEY_CAL, KEY_APP), when='start-up',
                    ok=len(d) > KEY_APP + 3 and u32(d, KEY_CAL) == u32(d, KEY_APP), fix=None))
    for a in (0x20204, 0x20214):
        s, e, v, nv = struct.unpack_from('<4I', d, a)
        if s >= BASE and e > s and (v ^ nv) == M32:
            got = sum(struct.unpack_from('<%dH' % ((e - s + 1) // 2), d, s - BASE)) & M32
            out.append(dict(name='sum16 table %05X-%05X (stored at %05X)' % (s - BASE, e - BASE, a + 8),
                            when='not checked', ok=got == v, fix=None))
    return out


ENFORCED = ('start-up', 'run time', 'on request')


def check(d, fix=False):
    d = bytearray(d)
    if fix:
        for c in checks(d):
            if c['when'] in ENFORCED and c['ok'] is False and c['fix']:
                c['fix'](d)
    all_ok = True
    for c in checks(d):
        st = '--' if c['ok'] is None else 'OK' if c['ok'] else 'BAD'
        print('  %-14s %-4s %s' % (c['when'], st, c['name']))
        if c['when'] in ENFORCED and c['ok'] is False:
            all_ok = False
    return all_ok, bytes(d)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    src = sys.argv[1] if len(sys.argv) > 1 else __import__('paths').NEW_BIN
    fix = '--fix' in sys.argv
    d = open(src, 'rb').read()
    print('verifying', src)
    if not checks(d):
        sys.exit('no Bosch segment headers found: this is not a KESENS flash image '
                 '(%d bytes; a full read is 0x180000). An EEPROM dump has no checksum here.' % len(d))
    ok, out = check(d)
    bad = {c['when'] for c in checks(d) if c['when'] in ENFORCED and c['ok'] is False}
    if ok:
        print('ALL OK')
    elif bad == {'on request'}:
        print('Start-up and run-time checks OK. Only blocks checked on tester request are wrong '
              '(the stock dumps are like this too). --fix makes them right.')
    else:
        print('checksum errors found in: ' + ', '.join(sorted(bad)) +
              ' ("switched off" and "not checked" lines do not count)')
    if fix:
        dst = sys.argv[2]
        if os.path.abspath(dst) == os.path.abspath(src):
            sys.exit('refusing to overwrite the input file')
        _, out = check(d, fix=True)
        open(dst, 'wb').write(out)
        changed = [i for i in range(0, len(d), 4) if d[i:i + 4] != out[i:i + 4]]
        print('corrected copy written to', dst, '- words changed at', ', '.join('%05X' % i for i in changed) or 'none')
