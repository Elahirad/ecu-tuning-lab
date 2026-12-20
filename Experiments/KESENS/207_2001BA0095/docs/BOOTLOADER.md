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

## Still open

- The seed/key is validated as a *computation*, but which value the ECU
  actually sends as the seed on the wire (and how `D0001740` is seeded per
  session) is inferred, not traced end to end.
- The transport that delivers a request to the dispatcher (CAN/UDS routine,
  block-transfer / RequestDownload sequencing, the op/sub-op encoding of the
  request struct) is not fully traced.
- The exact meaning of the `0x8FE0FFFF`/`0x8FE1FFFF` bounds (which physical
  sectors they admit) is not confirmed against the TC1728 sector map.
