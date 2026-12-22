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
* The seed **generator** (what the ECU returns for `0x27 03`) is now traced
  (inferred from disassembly, not byte-exact validated — its STM-timer input is
  non-deterministic). The `0x27 03/05` handler `sub_800B2E54` first tests whether
  the level is already unlocked (`sub_800BD198`: `(8 & D0003EF8) != 0` for level A,
  `0x10` for level B) and, if so, answers an all-zero seed. Otherwise it issues a
  fresh seed and latches it into RAM for the later key compare:
  `sub_800B2D84(d4=1)` calls **`sub_800AD5DA`** — the generator — to fill the 8
  response bytes, then stores them big-endian into `D0004630`/`D0004634`
  (level A; `D0004638`/`D000463C` for level B). `sub_800AD5DA` is a PRNG: a 32-bit
  state in RAM **`D0004564`**, re-mixed every 4 output bytes by XOR with the free-
  running **STM system timer at `0xF0000210`** (byte counter `D000141F`), emitted
  low-byte-first. So the application seed **varies per request** (timer-seeded),
  unlike the programming-session seed below (latched at power-up).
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

## The write gate, SOLVED in firmware (validated byte-exact, 2026-12-23)

The 4-byte seed→key gate was found in the firmware by static RE and its algorithm
**validated byte-exact** against the real ECU bytes. It is **standard XTEA**, and it
is **not** any of the host `tnm_seedkey.py` algorithms — which is exactly why both
live attempts were rejected.

Two UDS service-dispatch tables share one table-pair (header `0x80043050`, referenced
by all three session descriptors at `0x80042F84/FA8/FCC`). That pair holds **two**
service-`0x27` entries, the only two in the whole image:

| Table entry | mask | handler | seed | cipher |
|---|---|---|---|---|
| file `0x433D8` | `FE07FF27` | `sub_800B2E54` | 8 bytes | application XTEA (above), subfn 3/4/5/6 — live-confirmed |
| file `0x43180` | `FFFFFF27` | **`sub_800C8D1C`** | **4 bytes** | **the write gate**, subfn 1/2 |

Since `sub_800B2E54` (same table-pair) is the live-confirmed application gate, this
pair is the live diagnostic config; the write handler beside it is equally live. (The
earlier note that the `0x800AB5xx` XTEA "is not wired to `0x27`" predated finding this
second service table — it **is** wired, via `sub_800C8D1C`.)

| Part | Address | Note |
|---|---|---|
| Write-gate `0x27` handler | `sub_800C8D1C` | subfn **1** = requestSeed, subfn **2** = sendKey; other subfns → NRC `0x12` |
| Seed/key engine | `sub_800AB4E8` | `d4=1` generate 4-byte seed, `d4=2` check key |
| The cipher | inside `sub_800AB4E8` (`0x800AB5A0`+) | **standard XTEA, 2 rounds**, delta `0x9E3779B9`, key index `sum&3` / `(sum>>11)&3` |
| 128-bit XTEA key | file `0x42180` | ASCII **`QUILEESIYEKDOGLA`** = LE words `[0x4C495551,0x49534545,0x444B4559,0x414C474F]`; identical in BA0095 / B30083 / NO_O2 |
| Latched seed (RAM) | `0xD000537C` (`a0`+`0x27D4`) | the cell the key-check reads, big-endian |
| Seed generator | `sub_800AD5DA` | builds the seed from an accumulator at RAM `0xD0004564` (`a0`+`0x19BC`) mixed every 4th byte with the STM free-running timer `0xF0000210` |

**Protocol** (seed and key 4 bytes, taken/sent **big-endian**):
```
0x27 0x01            -> 0x67 0x01 <4 seed bytes>     request seed
0x27 0x02 <4 key>                                    send key
```
Attempt counter RAM `0xD00012FF` (3 tries → NRC `0x36`), seed-issued flag `0xD00012FC`.

**Algorithm** (`v0` is the 32-bit key returned):
```
v0 = seed; v1 = ~seed; sum = 0
for 2 rounds:
    v0 += (((v1<<4) ^ (v1>>5)) + v1) ^ (sum + k[sum & 3])
    sum += 0x9E3779B9
    v1 += (((v0<<4) ^ (v0>>5)) + v0) ^ (sum + k[(sum>>11) & 3])
key = v0
```

Implemented in `../re tools and setup/tools/prog_seedkey.py`; **validated byte-exact**
by `verify_prog_seedkey.py`, which executes the real bytes of `sub_800AB4E8` in a
TriCore interpreter and captures `d2` at `0x800AB61C`:
```
python verify_prog_seedkey.py            # -> 20000/20000 random match
```

**Predicted keys for the two live-captured seeds** (big-endian on the wire):

| seed (on wire) | key (on wire) |
|---|---|
| `91013ED4` | `4E1C1A54` |
| `0BFB7D0E` | `56C5BD8E` |

None of `level1` / `findkey` (nor their byte-order variants) produce these, confirming
the host generic algorithm is the wrong family for this ECU.

**One point still inferred, not validated:** the *subfunction numbering*. The firmware
handler `sub_800C8D1C` uses requestSeed = subfn `01` and sendKey = subfn `02` (subfn
`03/05/07` → NRC `0x12`). The earlier live note recorded the programming-session seed
on subfn `03/07` with `01/05` → NRC `0x12`. Only two `0x27` handlers exist in the whole
image and only this one is 4-byte, so this **is** the write gate regardless; the
earlier note's subfunction labels are the likely error. The next live session should
request the seed on **`0x27 01`** and answer on **`0x27 02`** with the key above.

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

## Candidate matrix (SUPERSEDED — kept for history)

> **Superseded by "The write gate, SOLVED in firmware" above.** The gate is standard
> XTEA with the key `QUILEESIYEKDOGLA`, not any host `tnm_seedkey.py` algorithm, so this
> sweep of host-algorithm candidates is moot. Use `prog_seedkey.py` instead. The rows
> below are left only to document what was already ruled out live.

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
