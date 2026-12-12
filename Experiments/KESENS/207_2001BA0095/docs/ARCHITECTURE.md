# KESENS 207 2001BA0095: hardware, memory map and lookup library


## 1. Architecture: confirmed TriCore

| Evidence | Finding |
|---|---|
| Instruction stream | Decodes cleanly as **TriCore TC1.3.1** (capstone `CS_MODE_TRICORE_131`): `MFCR/MTCR`, `ISYNC`, `BISR`, `CALL`, `LOOP`, `DVSTEP`, 16/32-bit mixed encoding |
| Boot ID string @ `0xBE50` | `ME1788 SB_V00.12.01    /1728`: Bosch **ME17.8.8** start-up block for an Infineon **TC1728** |
| Flash size | 1.5 MB (0x180000), which matches the TC1728's 1.5 MB PFlash |
| SFR accesses | `0xF00005F0/F4` = WDT_CON0/1 (ENDINIT sequence), `0xF0000210` = STM, i.e. AUDO-family SCU/STM |
| Memories used | DSPR (data RAM) `0xD000xxxx`, PSPR (code RAM) `0xD400xxxx`, PFlash `0x8000xxxx` (cached) / `0xA000xxxx` (uncached) |
| OS string @ `0x450A1` | `ERCOSEK V4.3.7 TriCore_g (c)ETAS Sep 2 2005`, the ETAS ERCOSek OSEK RTOS used in Bosch EDC/ME17 |
| Vehicle ID @ `0x292D8` | `TU5JP4IK010250802001BA0095`: PSA **TU5JP4** 1.6 16V engine, IK part no. `IK01025080`, SW `2001BA0095` (Peugeot 207, Iran Khodro) |

The attached TC1.3 architecture overview is the correct core manual. The TC1728 uses
TC1.3.1, a minor revision of the TC1.3 core. For peripheral addresses, use the
**TC1728 / TC1724 User's Manual (AUDO Future family)**.

## 2. Flash memory map (file offset = address - 0x80000000)

| File range | Address | Content |
|---|---|---|
| `0x00000-0x0BFFF` | `0x80000000` | **Boot block** (Bosch "SB" = start-up block): reset code, CAN/flash loader, CRC check of the other segments. Code for flashing runs from PSPR at `0xD4000000`. |
| `0x0C000-0x1FFFF` | | erased (0xFF) |
| `0x20000-0x3FFFF` | `0x80020000` | **Calibration (data) segment**. All maps live here, mainly `0x22000-0x2F000`. |
| `0x40000-0xFFFFF` | `0x80040000` | **Application software** (ASW + BSW + ERCOSek) |
| `0x100000-0x17FFFF` | | all 0x00 (not used / not read) |

### Segment header (at the start of each segment)
```
+0x00  header size (0x10 boot / 0x60 cal / 0x40 app)
+0x0C  address of the segment end marker 0xDEADBEEF
+0x10  boot: pointer to the check-method table 0x80004FB8; app: pointer to the entry 0x800435A0
+0x18  boot: number of check methods (0x13)
+0x2C  number of descriptors (u16)
+0x30  CRC compensation word of the header (CRC of +0x00..+0x33 = 0xCAFEAFFE)
+0x34  descriptors, 0x20 bytes each:
       +0x00 type   bit 0x100000 = checked at every start, bit 0x40000 = additive sum checked while running
       +0x04 start  +0x08 end (inclusive)
       +0x0C seed 0xFADECAFE  +0x10 expected 0xCAFEAFFE
       +0x14, +0x18 pointers (cal: app key 0x800FFE78, cal key 0x8003FE74)
       +0x1C byte: check method (index into the boot's table), +0x1D byte: 0x10 = table is in the boot block
after the last descriptor: its method word, then the compensation word of the CRC over header + descriptors
```
The application header at `0x80040010` holds a pointer to `0x800435A0`, and the word stored
there is the **application entry `0x8009AD24`**.

### Checksum: three layers, and only the first runs at every start
Two check methods are used, taken from the boot's table at `0x80004FB8`:

| Method | Routine | What it computes |
|---|---|---|
| 0 | `0x800016BE` | reflected CRC-32 (poly `0xEDB88320`) seeded with `0xFADECAFE`, inverted: `zlib.crc32(block, ~0xFADECAFE & 0xFFFFFFFF)` |
| 16 | `0x800005EE` | `0xFADECAFE` + every 16-bit halfword, with the last 32-bit word added whole |

A block is right when the result is `0xCAFEAFFE`. Each block ends in a spare word chosen to make that so.

**1. Every start** (boot, `sub_8000462C` with mode 3, `boot_check_segment_header` `0x8000471C`), per segment:
* CRC of the header `+0x00..+0x33`, and CRC of the header plus all descriptors (`0x20000-0x20097` for the calibration)
* the `0xDEADBEEF` end marker
* every descriptor with type bit `0x100000`. Only one has it: calibration `0x20100-0x20203` (CRC).
* the **pairing key** (`sub_80004A6E`): the word at cal `0x3FE74` must equal the word at app `0xFFE78`.
  B30083 has `9F5884EE` in both, BA0095 `4FEE9DE6`. A calibration from one build will not start with the other's program.

The whole boot, calibration and program ranges are **not** checked at start.

**2. Only when a tester asks** (boot routine `0x80002846`, mode 7, normally after programming): every
descriptor range is checked with its method, and the result goes back in the diagnostic response.

**3. While running** (application `sub_8004CA7E` / `sub_8004CAD6`, 1000 bytes per call, method-16 sum in `sub_800489C0`):
* program `0x48998-0x4D243`. This range holds the checksum monitor itself, so **patching that code is caught**.
  Switched off if byte `0x2024A` = `0x55` (stock: `0x00`, on).
* calibration `0x20238-0x20623`. Switched off if byte `0x2024B` = `0x55` (stock: `0x55`, **off**).
* If byte `0x20625` = `0x33`, one is added to the sum, which forces a failure (a test switch).
* A failure sets bit 0x04 in `D0005FCC`.

Not checked by any code found:
* a sum list at `0x20204`: (start, end, sum of 16-bit halfwords, its complement) for `0x20034-0x2FFFF` and `0x30000-0x3FE73`
* the CVN: `crc_background_monitor` `0x800C7B90` runs a plain CRC-32 over `0x20000-0x3FF03` and only stores it, for OBD mode 09.

Result for the stock dumps (both builds, and NO_O2):

| Check | When | Status |
|---|---|---|
| headers, header + descriptor lists, end markers | every start | OK |
| calibration `0x20100-0x20203` | every start | OK |
| pairing key | every start | OK |
| program sum `0x48998-0x4D243` | while running | OK |
| calibration sum `0x20238-0x20623` | switched off | wrong |
| boot, boot info, program CRCs | when a tester asks | OK |
| **calibration CRC `0x20000-0x3FEFF`** | when a tester asks | **wrong** |
| sum list `0x20034-0x2FFFF` | not checked | wrong |
| sum list `0x30000-0x3FE73` | not checked | OK |

**Why stock fails.** The two builds are byte-identical in `0x30000-0x3FE73`, where the sum list still
matches, and differ by 37,326 bytes in `0x20624-0x2FFFF`, where it does not. The car maker changed its
part of the calibration after Bosch set the checksums, and since the ECU does not check that range at
start, it runs. The spare word at `0x3FEFC` (`677319B4`) is the same in both builds, so it is filler,
not a real compensation. The program's end word `F6A56AB6` is also the same in both builds, and its
real compensation is the pairing-key word at `0xFFE78`. By the same pattern `0x3FE78` is probably the
calibration's real compensation word.

**What this means for edits.** Map edits in `0x20624-0x2FFFF` only change the CRC a tester asks for,
the unchecked sum list and the CVN. `python checksum.py in.bin out.bin --fix` still makes every
enforced block right (for a map edit it changes `0x3FEFC` only). It never overwrites the input.
Code patches inside `0x48998-0x4D243` need the program sum fixed too (word `0x4D240`), which `--fix` does.

## 3. Start-up and run-time structure

* **Boot reset code** at `0x80000078`: reads the PC, relocates, builds the CSA list (FCX/LCX),
  sets BTV=`0x80000200`. It later moves BIV/BTV to PSPR (`0xD4000000` / `0xD4005B00`) for the
  flash loader.
* **Application `_start`** at `0x8009AD24` sets the global address registers:

  | Register | Value | Use |
  |---|---|---|
  | A0 | `0xD0002BA8` | small-data RAM base |
  | A1 | `0x8004F100` | small constant data |
  | A8 | `0` | |
  | A9 | `0x800C9EA0` | **calibration pointer table** (288 pointers into `0x8002xxxx`). Code reads calibrations as `ld.a aX,[a9]#n*4` and then offsets from that pointer. |

  It then builds the CSA, sets **BIV = `0x80050000`**, copies `.data`, and copies the
  interpolation library to PSPR.
* **Interrupt vector table** at `0x80050000`: 32-byte slots, `bisr #prio; j isr_body`,
  priorities 1..63.
* **PSPR code image**: flash `0x80047AA0` (0xEF4 bytes) is copied to `0xD4000000`. Stubs at
  `0x800B81C4..` jump into it (`movh.a a2,#0xd400; lea; ji a2`).
* **OS**: ERCOSek. About 1,600 of the ~2,900 functions found have no direct caller. They
  are processes/tasks started through OS configuration tables.

## 4. Interpolation / map library (Bosch-style "shared axes")

| Address | Name | Arguments |
|---|---|---|
| `0x800B8A0E` / `0x800B8A88` | axis search u8 / u16 | a4=`[n][pts]`, d4=input, d5=last result → d2=`idx<<16 \| frac` |
| `0x800B8C18/C36/C58/C7A` | curve from axis result (u8/u16/s8/s16) | a4=values, d4=axis result |
| `0x800B8C98/CE8/D48/DA0` | map from 2 axis results (u8/u16/s8/s16) | a4=values, d4=nX, d5=X result, d6=Y result |
| `0x800B81F4/81E8/823C/826C` | full curve (KL) u8/u16/s16/s8 | a4=`[n][axis][values]`, d4=input |
| `0x800B8200`, `0x800B8260`, `0x800B886A` | full map (KF) u8 / s16 / u16 | a4=`[nx][ny][xaxis][yaxis][values]`, d4,d5 = inputs |
| `0x800B848C..84E0` | division helpers | |
| `0x800B8574/85C4` | PT1 low-pass filter | |

Map data layout for u16 maps: `u16 nx, u16 ny, u16 X[nx], u16 Y[ny], Z[nx*ny]`, with cell (ix, iy) at `Z[ix*ny + iy]`: the Y axis runs fastest.
Example: **Throttle** at `0x24D92` = `16, 8, X@0x24D96, Y@0x24DB6, Z@0x24DC6`.

## 5. Calibration catalogue (`../re tools and setup/out/calibration_catalog.txt`)

Following every library call site found **496 calibration objects** and **101 shared axes**,
each with its element type, dimensions, axes, RAM input variables and the functions that use it.
All 31 mappack entries are referenced by code. Fourteen mappack map names are matched
directly to a library call. The rest are read by custom code; see `map_xref.py` for exact
reference sites.

| Mappack map | Data (file) | Used in | Inputs |
|---|---|---|---|
| Pedal Characteristic ×7 | `0x2BD92..0x2C692` | `0x8009E488` | X = pedal `D0000C62`, Y = rpm `D0000B1E`, selector `D000149E` |
| Throttle | `0x24DC6` | `0x80063C18`, `0x80066C60` | |
| Torque | `0x2AFE8` | `0x8009C6A2`, `0x8009E2E2` | rpm, `D0000820` |
| Spark Advance | `0x2E018` (the real spark map) | `0x800A7298` | rpm × load |
| Spark Advance | `0x2B1A8` (torque model's optimum angle; does not move the spark) | `0x8009C6A2` | rpm × load |
| Minimum Angle ×4 | `0x2E180..0x2E3F0` | `0x800A72C8` | rpm × load |
| Lambda (component protection) | `0x29C46` | `0x80094EE2` | load × rpm/40 |
| Dwell Time | `0x2DD1A` | `0x800A6F8C` | ubatt × rpm/40 |
| Engine Load | `0x2BA6E` | `0x8009DB88` | rpm |
| Drag Torque | `0x2CAC0` | `0x8009E9C2` | rpm × load |

### RAM variables identified from axis breakpoints (scales are inferred)

| Address | Meaning | Scale |
|---|---|---|
| `0xD0000B1E` | engine speed | 0.25 rpm/bit |
| `0xD0000F44` | load / relative air charge | ≈ 42.67 bits per % |
| `0xD0000C62` | pedal position | 0..65535 = 0..100 % |
| `0xD00017DF` | engine speed byte, rpm/40 (= nmot_raw/160, 0x80086346) | verified |
| `0xD0001874` | battery voltage (probable) | 0.1 V/bit |

## 6. Files and tools

See [../re tools and setup/README.md](../re%20tools%20and%20setup/README.md).

## 7. Limits / open points

* Function discovery uses recursive descent plus a pointer-table scan, so a few false
  positives or missed functions are possible.
* RAM variable names and scales come from axis breakpoints. Confirm them with a live data log.
* The ERCOSek task table (task IDs, periods 1/10/100 ms etc.) has not been decoded yet.
* The boot reset entry assumes `0x80000078`. The exact TC1728 BootROM start-address header was not checked.

## 8. Version comparison (old build 2001B30083)
See [REV_LIMITER.md](REV_LIMITER.md). Tools: `KBIN=..\KESENS_207_2001B30083.bin python run_all.py`,
`fdiff.py` (function matching), `caldiff.py` (semantic calibration diff → `../re tools and setup/out/cal_diff.txt`),
`fshow.py` (diff one function), `nscan.py` (engine-speed vs calibration compares).
