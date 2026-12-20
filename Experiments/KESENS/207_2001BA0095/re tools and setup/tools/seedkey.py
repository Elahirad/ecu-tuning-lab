"""KESENS 207 SecurityAccess (UDS service 0x27) seed -> key.

Reverse-engineered from the application diagnostic handler:
  state machine  sub_800B2E54
  key compare    sub_800B2D84 (levels 3/4)  and  sub_800B2C90 (levels 5/6)
  the cipher     sub_800B2BD8   (TEA family, delta 0x9E3779B9, 58 rounds)
  128-bit key    file offset 0x43B60 (0x80043B60), identical in BA0095 and B30083

Protocol (both builds):
  0x27 0x03            request seed, level A          -> 0x67 0x03 <8 seed bytes>
  0x27 0x04 <8 key>    send key,     level A
  0x27 0x05            request seed, level B          -> 0x67 0x05 <8 seed bytes>
  0x27 0x06 <...>      send key,     level B (adds a chaining word, see below)
  Access is granted when the 8 key bytes equal XTEA_encrypt(seed).
  A seed of all zeros means "already unlocked" and is accepted as-is.
  Wrong key: NRC 0x35 (invalidKey); after 3 tries NRC 0x36 (exceedNumberOfAttempts),
  and a time delay (NRC 0x37) is enforced before the first seed. Counters/flags:
  attempts at D0001E03 (level A) / D0001E04 (level B), "seed issued" at D0001E05/06.

The seed is taken big-endian as two 32-bit words v0=seed[0:4], v1=seed[4:8];
the key is the encrypted (v0, v1) written back big-endian.

Levels 3/4 pass no chaining word. Levels 5/6 (sub_800B2C90) XOR an extra received
32-bit word into key word 0 before encrypting, so that level's key also depends on
that word. Pass it via `chain=` to reproduce it.

STATUS: from static analysis only. It has NOT been checked against a real seed/key
exchange on a car. Capture one 0x27 03 / 0x27 04 pair and confirm before relying on it.

usage:
  python seedkey.py 11 22 33 44 55 66 77 88      # seed bytes (hex) -> key
  python seedkey.py 1122334455667788             # same, one hex string
"""
import sys, struct

KEY_OFF = 0x43B60          # file offset of the 128-bit key
DELTA = 0x9E3779B9
ROUNDS = 58                # loop register = 0x39, so 0x39+1 iterations
M = 0xFFFFFFFF


def load_key(bin_path):
    d = open(bin_path, 'rb').read()
    return list(struct.unpack_from('<4I', d, KEY_OFF))   # k[0..3], little-endian words


def encrypt(v0, v1, k, chain=None):
    """Faithful emulation of sub_800B2BD8. k is 4 words; chain XORs into k[0]."""
    k = list(k)
    if chain is not None:
        k[0] ^= chain & M
    s = 0                                      # sum (d5)
    for _ in range(ROUNDS):
        s = (s + DELTA) & M                    # 2c28: sum += delta  (once per round)
        i = (s >> 2) & 3                        # 2c34: key index
        # first half: update v0 from v1  (y == v1 here)
        a = (((v1 >> 5) & M) ^ ((v1 << 2) & M)) & M
        b = (((v1 >> 3) & M) ^ ((v1 << 4) & M)) & M
        p = (((v1 ^ s) & M) + ((k[i] ^ v1) & M)) & M
        v0 = (v0 + (((a + b) & M) ^ p)) & M
        # second half: update v1 from the new v0, key index i^1
        a = (((v0 >> 5) & M) ^ ((v0 << 2) & M)) & M
        b = (((v0 >> 3) & M) ^ ((v0 << 4) & M)) & M
        p = (((s ^ v0) & M) + ((k[i ^ 1] ^ v0) & M)) & M
        v1 = (v1 + (((a + b) & M) ^ p)) & M
    return v0, v1


def seed_to_key(seed, k, chain=None):
    v0 = int.from_bytes(seed[0:4], 'big')
    v1 = int.from_bytes(seed[4:8], 'big')
    v0, v1 = encrypt(v0, v1, k, chain)
    return v0.to_bytes(4, 'big') + v1.to_bytes(4, 'big')


if __name__ == '__main__':
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) == 1 and len(args[0]) == 16:
        seed = bytes.fromhex(args[0])
    elif len(args) == 8:
        seed = bytes(int(x, 16) for x in args)
    else:
        sys.exit('give 8 seed bytes, e.g.  python seedkey.py 11 22 33 44 55 66 77 88')
    k = load_key(__import__('paths').NEW_BIN)
    key = seed_to_key(seed, k)
    print('key  =', key.hex().upper())
    print('(level 5/6 with a chaining word W: pass it in code as chain=W)')
