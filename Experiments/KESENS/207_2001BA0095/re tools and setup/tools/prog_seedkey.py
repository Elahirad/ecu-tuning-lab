"""KESENS 207 PROGRAMMING / write-flash SecurityAccess (UDS 0x27) seed -> key.

This is the SECOND application-side 0x27 gate, distinct from the application XTEA
in seedkey.py and from the boot-loader gate in boot_seedkey.py.

  service table entry   file 0x43180  (sid 0x27, mask FFFFFF27) -> handler 0x800C8D1C
  handler               sub_800C8D1C  (subfn 1 = requestSeed, subfn 2 = sendKey)
  seed/key engine       sub_800AB4E8  (d4=1 generate 4-byte seed, d4=2 check key)
  the cipher            standard XTEA, 2 rounds, delta 0x9E3779B9
  128-bit key           file 0x42180  = ASCII "QUILEESIYEKDOGLA"
                        (identical in BA0095, B30083, NO_O2)
  latched seed cell     RAM 0xD000537C  (a0 + 0x27D4)
  seed generator        sub_800AD5DA    (accumulator RAM 0xD0004564 mixed with
                                         the STM free-running timer 0xF0000210)

Seed and key are 4 bytes (32-bit), taken/sent BIG-ENDIAN on the wire.
  0x27 0x01            -> 0x67 0x01 <4 seed bytes>     request seed
  0x27 0x02 <4 key>                                    send key
  key = XTEA(v0=seed, v1=~seed, 2 rounds).  Access granted when key matches.

Algorithm (v0 is the 32-bit key returned):
  v0 = seed; v1 = ~seed; sum = 0
  for 2 rounds:
      v0 += (((v1<<4) ^ (v1>>5)) + v1) ^ (sum + k[sum & 3])
      sum += 0x9E3779B9
      v1 += (((v0<<4) ^ (v0>>5)) + v0) ^ (sum + k[(sum>>11) & 3])
  key = v0

STATUS: transcription VALIDATED BYTE-EXACT against the real firmware bytes of
sub_800AB4E8 (see verify_prog_seedkey.py, 20000/20000 random seeds). NOT yet
confirmed on a live car.
"""
import struct, sys

KEY_OFF = 0x42180
DELTA = 0x9E3779B9
ROUNDS = 2
M = 0xFFFFFFFF


def load_key(bin_path):
    d = open(bin_path, 'rb').read()
    return list(struct.unpack_from('<4I', d, KEY_OFF))    # k[0..3], little-endian words


def seed_to_key(seed32, k):
    v0 = seed32 & M
    v1 = (~seed32) & M
    s = 0
    for _ in range(ROUNDS):
        v0 = (v0 + (((((v1 << 4) & M) ^ (v1 >> 5)) + v1) ^ (s + k[s & 3]))) & M
        s = (s + DELTA) & M
        v1 = (v1 + (((((v0 << 4) & M) ^ (v0 >> 5)) + v0) ^ (s + k[(s >> 11) & 3]))) & M
    return v0


if __name__ == '__main__':
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    if len(sys.argv) != 2:
        sys.exit('usage: python prog_seedkey.py <seed32>   (hex ok, e.g. 0x91013ED4)')
    seed = int(sys.argv[1], 0) & M
    k = load_key(__import__('paths').NEW_BIN)
    key = seed_to_key(seed, k)
    print('seed = %08X  (wire BE: %s)' % (seed, seed.to_bytes(4, 'big').hex().upper()))
    print('key  = %08X  (wire BE: %s)' % (key,  key.to_bytes(4, 'big').hex().upper()))
