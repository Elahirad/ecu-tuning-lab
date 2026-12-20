# KESENS 207: SecurityAccess (UDS service 0x27) seed and key

Found by reverse engineering. `re tools and setup/tools/seedkey.py` implements it, and
`verify_seedkey.py` checks that implementation by executing the ECU's **real cipher
bytes** (`sub_800B2BD8`) in a small TriCore interpreter: 20,000 random seeds on each
path match exactly, both the plain path (levels 3/4) and the chained path (levels 5/6).

So the Python matches the firmware. **Confirmed on the live car (2026-12-13):** an
Arduino + MCP2515 ran the full level-A exchange — `0x27 03` requestSeed, compute key,
`0x27 04` sendKey — and the ECU answered `0x67 04` (key accepted, unlocked). The seed
is 8 bytes, subfunctions 03/04 as below, seed taken big-endian, over physical
addressing (request `0x7E0`, response `0x7E8`) in the extended session (`0x10 03`).
No flash was written; the level re-locks on session timeout / ignition cycle. Tools
for this are in the separate OBD2 repo (`obd_secaccess/`, `secaccess.py`).

## Where it lives

| Part | Address | Note |
|---|---|---|
| Service state machine | `sub_800B2E54` | handles subfunctions 3/4 and 5/6 |
| Key check, level A | `sub_800B2D84` | stores seed, compares key |
| Key check, level B | `sub_800B2C90` | same, plus a chaining word |
| **The cipher** | `sub_800B2BD8` | TEA family, delta `0x9E3779B9`, 58 rounds |
| **128-bit key** | file `0x43B60` (`0x80043B60`) | `5C5A35BE BE2B95D6 D65C5A35 4E782B95` |

The key is **identical in BA0095 and B30083** (and unchanged across the other dumps
checked). As four little-endian 32-bit words: `k = [0xBE355A5C, 0xD6952BBE, 0x355A5CD6, 0x952B784E]`.

This is the *application* SecurityAccess. A second, standard XTEA routine exists near
`0x800AB5xx` (it indexes `k[(sum>>11)&3]`), but it is not wired to service 0x27.

## The protocol

Two independent levels, each a seed/key pair:

```
0x27 0x03            -> 0x67 0x03 <8 seed bytes>     request seed, level A
0x27 0x04 <8 key>                                    send key,    level A
0x27 0x05            -> 0x67 0x05 <8 seed bytes>     request seed, level B
0x27 0x06 <key...>                                   send key,    level B
```

* Seed and key are **8 bytes** each.
* Access is granted when the key equals `encrypt(seed)` (below).
* A seed of all zeros means "already unlocked" and is accepted as-is.
* Wrong key -> NRC `0x35` (invalidKey). After **3** wrong tries -> NRC `0x36`
  (exceedNumberOfAttempts). A time delay before the first seed gives NRC `0x37`.
* State in RAM: attempt counters `D0001E03` (A) / `D0001E04` (B); "seed issued"
  flags `D0001E05` / `D0001E06`.

Level B (5/6) additionally XORs one received 32-bit word into key word 0 before
encrypting, so its key also depends on that word (`chain=` in the tool). Level A
(3/4) uses no chaining and is the straightforward one.

## The cipher (sub_800B2BD8)

A TEA/XTEA-family Feistel on two 32-bit words. The seed is taken **big-endian**:
`v0 = seed[0:4]`, `v1 = seed[4:8]`; the key response is the encrypted `(v0, v1)`
written back big-endian. `delta = 0x9E3779B9`, 58 rounds, `sum` starts at 0.

Per round (`&` is mod 2^32, `i = (sum>>2)&3`):

```
sum += delta
v0  += ( ((v1>>>5)^(v1<<2)) + ((v1>>>3)^(v1<<4)) ) ^ ( (v1^sum) + (k[i]   ^ v1) )
v1  += ( ((v0>>>5)^(v0<<2)) + ((v0>>>3)^(v0<<4)) ) ^ ( (sum^v0) + (k[i^1] ^ v0) )
```

Note the non-standard key index `(sum>>2)&3` (standard XTEA uses `sum&3` and
`(sum>>11)&3`), and that both shift pairs `<<2/>>5` and `<<4/>>3` are summed. This is
why it is transcribed instruction-for-instruction in `seedkey.py` rather than reusing
a stock XTEA.

## Using it

```
python "re tools and setup/tools/seedkey.py" 11 22 33 44 55 66 77 88
# -> key = BB6C82A57D0DF662   (example input, not a real seed)
```

## Still open

* Level A (3/4) confirmed live; **level B (5/6) is not** — its key also depends on a
  chaining word (`chain=`), which was not captured or confirmed on the car.
* The seed **generator** (what the ECU returns for `0x27 03`) was not traced; it is
  not needed to answer a seed, only to predict one.
* Which level unlocks what (routine control, write-by-identifier, flashing) is not
  mapped. Reflashing itself is gated separately in the boot block by a magic pair
  (`0xED78`/`0x1287`, `sub_80001254`), not by this seed/key.

---

# Programming-session SecurityAccess (the OBD write/flash gate)

This is a **separate** SA from the application one above. It is the gate the TNM
programmer passes to write/read the 0095 build. Status: **architecture mapped, exact
seed→key not yet confirmed live.**

## What the live car told us (2026-12-13)

* `0x10 02` (programming session) succeeds only with the engine running / ignition on
  (`NRC 0x22` when off; `50 02` when running).
* In the programming session, `0x27 03` and `0x27 07` each return a **4-byte** seed
  (32-bit), the *same* value for the whole power cycle (latched at startup), e.g.
  `91013ED4`, `0BFB7D0E`. Subfunctions `01`/`05` return `NRC 0x12`.
* The application (extended) unlock does **not** carry into the programming session —
  a fresh non-zero seed is issued there.
* The boot-block key (CRC-16 handler `sub_8000820C`) was computed byte-exact and
  **rejected** live (`NRC 0x35`): that routine has zero real callers and is not the
  live gate. So the write gate is a *distinct application-side* 4-byte seed→key.

## The TNM programmer (how the tool does it) — fully reversed

The EcuKit/TNM installer was unpacked **without installing** and its 0095 engine
reverse-engineered statically:

```
EcuKitSetup (InstallShield CAB v5) → data2.cab
  → F00095.bid   (TNC-compressed)                     [per-ECU plugin, build 0095]
      → UPX-packed MFC8 DLL, loaded as DSCK0095.dll, exports _DefDLLProc@12
```

The `.bid` is TNC-compressed (RLE + static Huffman) around a UPX-packed PE. UPX details
needed to unpack it in pure Python (no binary execution):

* compression `NRV2B_LE32`; decompresses `c_len=9243 → u_len=43102`, exact.
* call-trick filter is the **bswap LE→BE** 32-bit variant (`u_ct32_e8e9_bswap_le`),
  `addvalue = 0x05000020`. After unfiltering, 475/524 `E8/E9` operands resolve
  in-module — clean disassembly.

`DefDLLProc` is a 32-command dispatcher (command codes `0x64`–`0x83`) wrapping a
singleton ECU-driver object (`[0x00500000]`); the real per-command implementations
live at `0x10003000+`.

**Key finding:** DSCK0095 contains **no seed→key crypto**. No XTEA/TEA delta, no
SHA/MD5 constants, no `rol`/`ror`/`shld`/`shrd` instructions, no "seed"/"key"/"security"
strings. What it *does* contain is the ECU-specific **flash layout / read-write
mechanics**: a region magic `0x01234567` and region sizes `0x80000` / `0x200000` /
`0x280000`, plus the three-layer checksum. So the per-ECU plugin only knows *where and
how* to read/write; it does **not** hold the unlock secret.

Therefore the programming-session seed→key is **generic**, done by the host (`mup.exe`)
via `mask.dll` / `Mask1.dll`, which were reversed byte-exact in
`TNC Crack/tnm_seedkey.py`:

* `generateKeyLevel1` — 32-bit, table `T1`           (algorithm A)
* `FindKeyFromSeed`   — 32-bit, table = SHA-256 K[]   (algorithm A)
* `generateKeyLevel3` — 64-bit, multi-stage           (algorithm B)

## Candidate matrix (to test live when the car is available)

Two combinations are already **rejected** live: `level1(91013ED4)=59089850` and
`findkey(0BFB7D0E)=53204EF7`, both big-endian seed → big-endian key, subfunction 3.
Everything else is **untested**. Full table in `scratchpad/keymatrix.py`; highlights:

| seed (on wire) | algo | variant | key |
|---|---|---|---|
| 91013ED4 | level1 | seed reversed | `64326565` / rev `65653264` |
| 91013ED4 | findkey | as-is | `1F50AFF9` / rev `F9AF501F` |
| 0BFB7D0E | level1 | as-is | `10966CEC` / rev `EC6C9610` |
| 0BFB7D0E | findkey | seed reversed | `B6E30D90` / rev `900DE3B6` |

Also to try: subfunction **7** (may key differently from 3), little-endian seed/key
throughout, and — if a programming seed ever comes back **8 bytes** — `generateKeyLevel3`.

Because `level1`/`findkey` are only 32-bit and both failed as-is, the next live session
should sweep byte-order and the key-reversed output before concluding the generic
algorithm is wrong. The Arduino `M <seedsub> <table>` command performs the full
`0x10 02 → 0x27 seedsub → key → 0x27 seedsub+1` handshake and **writes no flash**.
