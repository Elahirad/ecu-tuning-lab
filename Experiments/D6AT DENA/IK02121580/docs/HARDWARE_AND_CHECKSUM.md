# Hardware, memory map and checksum

## Chip

**Renesas SH-2A (SH72531 family), big-endian.** The exact part is inferred from the 1.25 MB flash size; the marking on the chip settles it.

| Evidence | Finding |
|---|---|
| Instruction stream | Decodes as SH-2A, including its 32-bit `movi20` and `mov.x @(disp12)` forms. RAM is reached at 0xFFF8xxxx. |
| Flash size | 0x140000 (1.25 MB) of data in the HEX file |
| Strings | `TPROT_TC_G2_V05.04.00` at 0x600, `TCU2.9.1` at 0x2392C, `D6AT      IK02121580` at 0xE000 |

## Memory map (file offset = CPU address)

| Range | Content |
|---|---|
| 0x00000–0x0FFFF | Boot code and identification |
| 0x10054–0x1FEFF | Second boot stage, own CRC |
| 0x20180–0xFFC6F | Program, own CRC. Lookup functions at 0xC5200–0xC5C10. |
| **0x108000–0x13FE5F** | **Calibration**, own CRC. Tables at 0x108000–0x125FFF, the rest is FF. |

The code finds a calibration block through a pointer table at 0x60E74–0x612E8 (285 pointers) and adds the value at RAM FFF89C48, which is zero. So every table address is simply a flash address.

## Identification

| | IK02121580 | IK01301780 |
|---|---|---|
| Software id at 0xE000 | `D6AT      IK02121580` | `D6AT IK01301780` (with zero bytes) |
| Calibration id at 0x108000 | `0537A03` | `0536A04` |
| At 0xFFD00 / 0xFFD1A | `D73R0ADG9M` / `DE4R010102` | `D43R0ADG9M` / `DE1R010202` |

The editor recognises the gearbox by the software id, then the version by the calibration id.

## Checksums

Standard CRC-32 (the zlib one), stored big-endian:

| Block | Range | Stored at |
|---|---|---|
| Boot | 0x10054–0x1FEFF | 0x10044 |
| Program | 0x20180–0xFFC6F | 0x20144 |
| **Calibration** | **0x108000–0x13FE5F** | **0x100244** |

All three are correct in both dumps. Editing tables only changes the calibration CRC.

## Signature

Both files have fields at 0xFFE00 and 0x100000 that look made for a signature, and both are all zero. Whether the TCU or its flashing tool checks for one is **not known**. If a correctly checksummed file is refused, this is the first suspect.
