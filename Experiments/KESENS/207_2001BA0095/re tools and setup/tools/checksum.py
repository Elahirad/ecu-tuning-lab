"""Checksum verifier / corrector for KESENS_207 (Bosch ME17.8.8-style, TC1728).

Algorithm (reverse-engineered from the boot block, routine 0x800016BE):
  * reflected CRC-32, polynomial 0xEDB88320, processed over 32-bit LE words
  * register seeded with 0xFADECAFE, result inverted
    (== zlib.crc32(data, ~0xFADECAFE))
  * a block is valid when the CRC over it equals 0xCAFEAFFE.
    Each block carries a 32-bit *compensation word* that is chosen to force
    this result:
       - segment header: word at header+0x30, CRC over header[0x00..0x33]
       - data range:     last word of the range (just before 0xDEADBEEF)

Descriptor layout (header+0x30, 0x20 bytes each, terminated by markers):
  +0x00 value (compensation word for the header, or flags)
  +0x04 type/id   (bit 0x40000 set = range is NOT CRC-checked)
  +0x08 start address, +0x0C end address (inclusive)
  +0x10 0xFADECAFE, +0x14 0xCAFEAFFE

usage:
  python checksum.py                       verify the original dump
  python checksum.py in.bin                verify a file
  python checksum.py in.bin out.bin --fix  write a corrected copy (never in place)
"""
import sys, struct, zlib, os

BASE = 0x80000000
SEED = (~0xFADECAFE) & 0xFFFFFFFF
TARGET = 0xCAFEAFFE
SEGMENTS = [0x00000, 0x20000, 0x40000]   # file offsets of segment headers


def crc(buf, state=SEED):
    return zlib.crc32(buf, state)


def descriptors(d, seg):
    """Yield (desc_offset, value, type, start_off, end_off) for a segment header."""
    off = seg + 0x30
    while off + 0x18 <= len(d):
        v, t, s, e, m1, m2 = struct.unpack_from('<6I', d, off)
        if (m1, m2) != (0xFADECAFE, 0xCAFEAFFE):
            break
        yield off, v, t, s - BASE, e - BASE
        off += 0x20


def force_word(prefix_state, target):
    """Return 4 bytes X such that zlib.crc32(X, prefix_state) == target."""
    c0 = zlib.crc32(b'\0\0\0\0', prefix_state)
    cols = [zlib.crc32(struct.pack('<I', 1 << i), prefix_state) ^ c0 for i in range(32)]
    rhs = target ^ c0
    # Gaussian elimination over GF(2): solve sum(x_i * cols[i]) = rhs
    rows = []  # each row: (mask_of_x_bits, value_bit) per output bit
    for bit in range(32):
        m = 0
        for i in range(32):
            if (cols[i] >> bit) & 1:
                m |= 1 << i
        rows.append([m, (rhs >> bit) & 1])
    piv = {}
    r = 0
    for col in range(32):
        sel = next((k for k in range(r, 32) if (rows[k][0] >> col) & 1), None)
        if sel is None:
            continue
        rows[r], rows[sel] = rows[sel], rows[r]
        for k in range(32):
            if k != r and (rows[k][0] >> col) & 1:
                rows[k][0] ^= rows[r][0]; rows[k][1] ^= rows[r][1]
        piv[col] = r
        r += 1
    x = 0
    for col, rr in piv.items():
        if rows[rr][1]:
            x |= 1 << col
    out = struct.pack('<I', x)
    assert zlib.crc32(out, prefix_state) == target
    return out


def check(d, fix=False):
    d = bytearray(d)
    ok_all = True
    for seg in SEGMENTS:
        hdr_ok = crc(bytes(d[seg:seg + 0x34])) == TARGET
        for off, v, t, s, e in descriptors(d, seg):
            checked = not (t & 0x40000)
            if not checked:
                print(f'  range {s:#07x}-{e:#07x} type {t:#07x}: not CRC protected')
                continue
            good = crc(bytes(d[s:e + 1])) == TARGET
            print(f'  range {s:#07x}-{e:#07x} type {t:#07x}: {"OK" if good else "BAD"}')
            if not good:
                ok_all = False
                if fix:
                    st = crc(bytes(d[s:e - 3]))
                    d[e - 3:e + 1] = force_word(st, TARGET)
                    print(f'      -> compensation word at {e-3:#07x} set to {d[e-3:e+1].hex()}')
        # header must be re-checked after any data fix (it does not cover data)
        if crc(bytes(d[seg:seg + 0x34])) != TARGET:
            print(f'  header @ {seg:#07x}: BAD')
            ok_all = False
            if fix:
                d[seg + 0x30:seg + 0x34] = force_word(crc(bytes(d[seg:seg + 0x30])), TARGET)
                print(f'      -> header compensation word set to {d[seg+0x30:seg+0x34].hex()}')
        else:
            print(f'  header @ {seg:#07x}: OK')
    return ok_all, bytes(d)


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    src = sys.argv[1] if len(sys.argv) > 1 else __import__('paths').NEW_BIN
    fix = '--fix' in sys.argv
    d = open(src, 'rb').read()
    print('verifying', src)
    ok, out = check(d, fix=fix)
    print('ALL OK' if ok else 'checksum errors found')
    if fix:
        dst = sys.argv[2]
        if os.path.abspath(dst) == os.path.abspath(src):
            sys.exit('refusing to overwrite the input file')
        open(dst, 'wb').write(out)
        print('corrected copy written to', dst)
        ok2, _ = check(out)
        print('re-verify:', 'ALL OK' if ok2 else 'still bad')
