# The boot-block flash loader

The boot block (file 0x00000–0x0BFFF, code at 0x80000078–0x8000C000, ~175
functions) carries its own flash loader: the erase/program routines that a
tester drives to reflash the ECU, and its own SecurityAccess gate in front of
them. This is a separate world from the application's UDS stack and its XTEA
seed/key ([SECURITY_ACCESS.md](SECURITY_ACCESS.md)) — different code, a
different unlock algorithm, and the only path that can actually erase and
rewrite flash.

**None of this has been run on a car or a bench.** It is read out of the code.

## The three primitives

The loader is three routines plus a status poll. All of them talk to the flash
through the TC1728 command-cycle interface: the sector address is OR'd with
`0xA0000000` (uncached segment) and command bytes are written to fixed offsets
`+0x5554` and `+0xAAA8` from the bank base. Page data goes to `+0x55F0`.

### Erase — `sub_80002204`

Reads the sector address from the request struct (`[a4+8]`/`[a4+4]`),
bounds-checks it against the programmable region (the `0x8FE0FFFF` /
`0x8FE1FFFF` clamps), then runs the unlock-and-erase command cycle:

```
[base+0x5554] = 0xF5      ; clear status
[base+0x5554] = 0xAA      ; unlock 1
[base+0xAAA8] = 0x55      ; unlock 2
[base+0x5554] = 0x80      ; erase setup
[base+0x5554] = 0xAA      ; unlock 1
[base+0xAAA8] = 0x55      ; unlock 2
[sector]      = 0x30      ; sector-erase confirm   (if [a4+1]==1)
[sector]      = 0x40      ; (the other erase variant otherwise)
```

Then calls the status poll. On error it writes `0xF5` to reset the state
machine.

### Program — `sub_800022F0`

Page-program routine. `[a4+1]` selects the geometry:

| `[a4+1]` | page assembly words (d10) | page size (d9) | enter-page cmd |
|---|---|---|---|
| 1 | 0x20 | 0x100 (256 B) | 0x50 |
| other | 0x10 | 0x80 (128 B) | 0x5D |

Same `0x8FE1`/`0x8FE2` bounds clamp and `0xA0000000` OR as erase. It first
scans the source buffer at `[a12+0x1C]` (up to 0xFF bytes) to decide whether
the page is all-zero / skippable, writes the enter-page-mode command
(`0x50` program-flash, `0x5D` data-flash) to `+0x5554`, then streams the page
into the assembly buffer at `+0x55F0`/`+0x55F4` in word pairs, and commits.

### Status poll — `sub_8000247C`

Reads the flash status registers in the `0xF8001000` PMU region
(`[a15]#0x1010` → 0xF8001010, `[a15]#0x2010` → 0xF8002010 — the two flash
banks' FSR), masks the busy/error bits (0x200, 0x4, 0x8) and returns a status
code in d2. This is what confirms TC1728: two program-flash banks with status
at 0xF8001010 / 0xF8002010.

### The dispatcher — `sub_800021BA`

Reads an op byte `[a4]#1`, decrements, and if it is in range jumps through a
table at `0x8000507C` indexed by a sub-selector (d4). The table entries are the
thin wrappers `sub_800021DA/E0/E6/EC`, which call
`sub_800021FC` / `sub_80002200` / `sub_80002204` (erase) / `sub_800022F0`
(program). So one request structure carries both the op and the sub-op that
pick erase vs. program vs. the setup calls.

## The boot loader's own SecurityAccess

The erase/program dispatcher is gated by a SecurityAccess that lives entirely
in the boot block and is **not** the application's XTEA. The tell is three UDS
negative-response codes that only appear in boot code:

- `0x35` invalidKey — `0x800083DE`
- `0x36` exceedNumberOfAttempts — `0x80001340`
- `0x37` requiredTimeDelayNotExpired — `0x800007D0`

### Inputs

Three 32-bit values go into the key calc:

- **`D0001740`** — the per-session seed value the ECU holds in RAM. Its full
  value seeds the stage-2 accumulator, and all four of its bytes seed the
  stage-1 CRC.
- **`W0` = `D0001738`** and **`W1` = `D000173C`** — two key words built in
  `sub_80008220` from eight seed bytes at `D000046C + 0xA8..0xAF`, assembled
  with `0x100`-radix `madd`s. `W0` is the little-endian u32 of seed bytes 0–3,
  `W1` of bytes 4–7.

The key the tester sends is parsed from `[a2+1..4]` as a **big-endian** 32-bit
value and compared against the computed key at `0x80008298`
(`jne d15, d2 → 0x800083DA`, which sets NRC 0x35).

### Key algorithm — two stages (validated byte-exact)

**Stage 1, `sub_8000847E`: a custom CRC-16.** Init `0xFFEE` (not the usual
0xFFFF), poly `0xA001`, MSB-tested, 8 shifts per byte, run over all four bytes
of `D0001740` (the loop's end pointer is *inclusive*, so the high byte is
included). Only the low nibble of the result is used: it sets the round count
**`N = (crc & 0xF) + 1`**, 1–16.

**Stage 2, `sub_800083F8`: a nibble-controlled diffusion.** Start with
`acc = D0001740`. For `it = 0 .. N-1`, with `pos = it & 0xF`, read two bits of
the current `acc` to form a 2-bit selector
`sel = (acc[31-pos] << 1) | acc[pos]`, then:

| `sel` | update |
|---|---|
| 0 | `acc = ~(W0 ^ (acc << 1))` |
| 1 | `acc = acc + W0` |
| 2 | `acc = ((acc << 1) | 1) ^ W1` |
| 3 | `acc = acc + ~W1` |

(all 32-bit). The final `acc` is the expected key.

This is deliberately *not* the XTEA the application uses — it is a lighter,
bootloader-local scheme. It is implemented in
[`tools/boot_seedkey.py`](../re%20tools%20and%20setup/tools/boot_seedkey.py)
and **validated byte-exact against the real firmware** (a TriCore interpreter
executing the actual bytes of `sub_800083F8` → `sub_8000847E`) over 40,000
random cases by
[`tools/verify_boot_seedkey.py`](../re%20tools%20and%20setup/tools/verify_boot_seedkey.py)
— the same method used for the application key in
[SECURITY_ACCESS.md](SECURITY_ACCESS.md).

## What this means for reflashing

- A full reflash goes through **this** gate, not the application's level-A/B
  XTEA unlock. Unlocking the app (WriteMemoryByAddress etc.) does not unlock
  the loader, and vice versa.
- The primitives are a stock TC1728 command-cycle erase + page program, page
  size 128 or 256 bytes, two banks. There is nothing exotic in the flash
  protocol itself — the protection is the seed/key in front of it plus the
  start-up checks (headers, pairing key) described in
  [ARCHITECTURE.md](ARCHITECTURE.md).

## Seed on the wire and how `D0001740` is seeded (inferred from disassembly)

The seed-response builder is **`sub_80008080`**. It does, in order:

```
80008080: ld.w  d1, [a0]#-0x68c0   ; d1 = D0001750
80008090: st.w  [a0]#-0x68d0, d1   ; D0001740 = D0001750
80008094: st.b  [resp]#1, d1>>24   ; seed byte 1
800080A0: st.b  [resp]#2, (D1740>>16)&FF
800080AC: st.b  [resp]#3, (D1740>>8)&FF
800080B6: st.b  [resp]#4, D1740&FF  ; seed byte 4
```

So the boot seed on the wire = **big-endian `D0001740`**, and `D0001740` is
simply **copied from `D0001750`** at the moment the seed is requested.

But **no boot-block code ever writes `D0001750`** (or `D0001740`). The only
writers of `D0001750` in the image are in the *application* (`0x8007BAA2`,
`0x8007BAF2`), where they store a sensor/monitor byte produced by the
interpolation library — an unrelated reuse of the same RAM. Likewise the eight
`W0`/`W1` seed bytes at `D000046C+0xA8` (`D0000514..D000051B`) are written only
by application code at `0x80061xxx`. And critically, **`sub_80008080` and
`sub_8000820C` have no reachable caller**: no `call` targets them, and no
aligned pointer in the boot block (`0x0–0xBFFF`) points at them (the only byte
matches are segment-descriptor / geometry data such as `0x8000bf74` and the
flash-size table near `0x80004f00`).

Conclusion: as built in this image, the `sub_80008080`/`sub_8000820C` boot SA is
**vestigial** — its seed source is never initialized by boot code and nothing
dispatches to it. This matches the live result in
[SECURITY_ACCESS.md](SECURITY_ACCESS.md) that the boot-block key was computed
byte-exact yet **rejected** on the car, and that the real programming-session
gate is a *distinct application-side* 4-byte seed (latched at startup). So the
boot seed is neither a boot-side timer/RNG/counter nor a boot-side constant —
it is an uninitialized/stale RAM cell on a dead path. The *computation*
(`boot_key`) remains validated byte-exact (40004/40004,
`python verify_boot_seedkey.py`); only its wiring is dead.

## The transport that drives the dispatcher (inferred from disassembly)

The flash-loader service entry is **`sub_80001F54`**. It reads an op byte at
`[a4]#0`, bounds-checks `< 8`, and jumps through a table at **`0x8000505C`**
(8 entries):

| op `[a4]#0` | handler | meaning |
|---|---|---|
| 0 | `sub_80001FA2` | return stored status |
| 1 | `sub_80001F70`→`sub_80002030` | RequestDownload: validate addr/sector vs. region table (RAM `0xD001CE80`, 6×0xC) |
| 2 | `sub_80001F7C`→`sub_80001DA4` | dispatcher `d4=2` → **erase** |
| 3 | `sub_80001F82` | dispatcher `d4=1` (no-op `sub_80002200`) |
| 4 | `sub_80001F70`→`sub_80002030` | region check (program variant) |
| 5 | `sub_80001F8C`→`sub_80001DDE` | **TransferData**: accumulate bytes into page buffer `[ctx+0x28]`, dispatcher `d4=4` → **program** |
| 6 | `sub_80001F92`→`sub_80001EF6` | RequestTransferExit / fill remainder, program + `d4=1` |
| 7 | `sub_80001F98` | read status `[ctx+0x27]` |

The dispatcher **`sub_800021BA`** then: reads `[a4]#1` (must be 1 or 2, else
NRC 0xB), requires `d4 < 5`, and jumps through table **`0x8000507C`**:
`d4=0→sub_800021FC`(nop), `1→sub_80002200`(nop), `2→sub_80002204`(erase),
`3→sub_800021F6`(NRC 0xB), `4→sub_800022F0`(program). (`0x8000505C` and
`0x8000507C` are contiguous — the service table's 8 words end exactly where the
primitive table begins.)

Request-struct layout (built e.g. by `sub_80003DC8`, which runs op 4→5→6 to
program-and-verify a block):

| offset | field |
|---|---|
| `+0x00` | op byte (service selector, 0–7) |
| `+0x01` | sub-op (1/2; set by the region check `sub_80002030` → `[ctx+1]`) |
| `+0x04` | address / sector base |
| `+0x08` | end address |
| `+0x0C` | source data pointer |
| `+0x10` | length / count |
| `+0x14` | pointer to the hardware **context struct** (becomes `a12`/`a15` in erase/program; its `+0x1C` is the page source buffer, `+0x18` remaining, `+0x24` page-fill count, `+0x27` status) |

The erase/program handlers read their flash address from the **context struct**
(`[ctx+4]`/`[ctx+8]`/`[ctx+0x10]`), which `sub_80002030` populated from the
matched region-table entry — not directly from the on-wire message. The top of
the chain (who parses the actual CAN/UDS message into `[a4]`) is the set of
callers of `sub_80003DC8`/`sub_80001F54` in `0x80003Dxx–0x80004xxx`; those were
read but not transcribed here.

## The `0x8FE00000` erase/program window (inferred; needs TC1728 UM to name sectors)

Both `sub_80002204` (erase) and `sub_800022F0` (program) clamp the flash address
to the window **`0x8FE00000 – 0x8FE1FFFF`** and then OR it with `0xA0000000`
before issuing the command cycle (`+0x5554`/`+0xAAA8`/`+0x55F0`):

```
movh d0,#0x8fe1; addi d0,d0,#-1   → d0 = 0x8FE0FFFF
... if end <= 0x8FE0FFFF: keep; else clamp sector base to 0x8FE10000
... unless end > 0x8FE1FFFF (then keep)   → per-bank base clamp
or   d15, #0xA0000000              → non-cached alias 0xAFE0xxxx
```

This is a **two-bank, 64 KB-per-bank** layout (bank 0 `0x8FE00000`, bank 1
`0x8FE10000`), accessed through the segment-A non-cached alias `0xAFE00000`.
The status poll `sub_8000247C` reads two flash-controller status registers at
`0xF8001010` and `0xF8002010`. On the Infineon **AUDO** family (TC1796 / TC1728)
the `0x8FE00000` region is the **Data Flash** (`DFLASH0`/`DFLASH1`); PFlash is at
`0x80000000`. Naming the exact physical sectors needs the **TC1728 User's
Manual** — the on-repo PDF is only the generic *TriCore Architecture Overview
Handbook V1.3.3*, which gives the 16-segment model (segment 8 cached / segment A
non-cached) but **no flash sector map**, so this identification rests on
AUDO-family convention plus the firmware evidence above, not on the PDF.

## Still open

- Who parses the raw CAN/UDS programming message into the op/sub-op request
  struct (`[a4]`) at the very top of the transport — the callers of
  `sub_80003DC8` were located (`0x80003Dxx–0x80004xxx`) but not transcribed.
- The reachable programming/write gate is now **found and validated** — it does
  **not** re-use this boot `sub_800083F8`/`847E` computation at all. It is a
  separate app-side 4-byte **standard-XTEA** handler (`sub_800C8D1C`, key
  `QUILEESIYEKDOGLA`), which is why the live car rejected the `sub_8000820C`
  key. See "The write gate, SOLVED in firmware" in
  [SECURITY_ACCESS.md](SECURITY_ACCESS.md).
- Physical TC1728 sector IDs for the `0x8FE00000–0x8FE1FFFF` window (needs the
  TC1728 User's Manual, not the generic arch-overview PDF in the repo).
