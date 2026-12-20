"""Boot-loader SecurityAccess seed -> key for the KESENS 207 (TC1728 / ME17.8.8).

This is the flash-loader's OWN unlock, separate from the application XTEA in
seedkey.py. It gates erase/program (a full reflash). See docs/BOOTLOADER.md.

Validated byte-exact against the real firmware (sub_800083F8 calling
sub_8000847E) over 40000 random cases -- see verify_boot_seedkey.py.

Inputs (all 32-bit):
  d1740   the per-session seed value the ECU holds in RAM D0001740
  w0, w1  the two seed-derived key words (RAM D0001738 / D000173C), each a
          little-endian u32 of 4 of the 8 seed bytes at D000046C+0xA8:
            w0 = seedbytes[0..3] LE,  w1 = seedbytes[4..7] LE

The expected key is a 32-bit value; on the wire the tester sends it big-endian.
"""
M = 0xFFFFFFFF


def crc16(d1740):
    """Stage 1: custom CRC-16 over the 4 bytes of d1740 (little-endian)."""
    R = 0xFFEE                                  # unusual init (not 0xFFFF)
    for i in range(4):
        d0 = ((d1740 >> (8 * i)) & 0xFF) << 8
        for _ in range(8):
            msb = (R ^ d0) & 0x8000
            d0 = (d0 << 1) & 0xFFFF
            R = ((R << 1) ^ 0xA001) & 0xFFFF if msb else (R << 1) & 0xFFFF
    return R


def boot_key(d1740, w0, w1):
    """Full seed -> key: stage-1 CRC picks the round count, stage-2 diffuses."""
    rounds = (crc16(d1740) & 0xF) + 1           # 1..16
    acc = d1740 & M
    for it in range(rounds):
        pos = it & 0xF
        sel = (((acc >> (0x1F - pos)) & 1) << 1) | ((acc >> pos) & 1)
        if sel == 0:   acc = (~(w0 ^ ((acc << 1) & M))) & M        # XNOR(w0, acc<<1)
        elif sel == 1: acc = (acc + w0) & M                        # + w0
        elif sel == 2: acc = ((((acc << 1) & M) | 1) ^ w1) & M     # (acc<<1 | 1) ^ w1
        else:          acc = (acc + (~w1 & M)) & M                 # + ~w1
    return acc


if __name__ == '__main__':
    import sys
    a = [int(x, 0) for x in sys.argv[1:4]]
    if len(a) != 3:
        print('usage: python boot_seedkey.py <d1740> <w0> <w1>   (hex ok, e.g. 0x..)')
        sys.exit(2)
    print('key = 0x%08X' % boot_key(*a))
