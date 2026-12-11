# Hardware, memory map and checksum

## Chip

**NXP/Freescale MPC5634M, also sold as ST SPC563M64.** The dump cannot tell the two brands apart; the marking on the chip can.

| Evidence | Finding |
|---|---|
| Instruction stream | Decodes as PowerPC **VLE** (e200z3 core), big-endian. Ordinary PowerPC decoding gives garbage. |
| Flash size | 1.5 MB (0x180000) |
| Boot word at 0x4000 | `015A`, the MPC55xx/56xx boot marker |
| Peripherals used | Three flash controllers, eTPU, eMIOS, eQADC and SIU at this family's addresses |

Application small-data base: `r13 = 0x40007FF0`. RAM variables are written here as `40005420`; the code reaches them as offsets from r13.

## Memory map (file offset = CPU address)

| Range | Content |
|---|---|
| 0x04000–0x0FFFF | Bootloader with UDS-style diagnostics; reset entry 0x4008 |
| 0x10000–0x176BA | Application code |
| 0x18000–0x1FFFF | Emulated EEPROM |
| **0x20000–0x3FFFF, 0x60000–0x7FFFF** | **Calibration** |
| 0x41400–0x53F50, 0x80000–0x167D4E | Main application |

Useful code addresses: `app_start` 0x41500, flash checksum 0xAC0C2, range table reader 0xC505C, DTC lookup 0x140B80, OBD services 0x142FD8.

## Identification

| | Automatic | Manual |
|---|---|---|
| Part number at 0x7FFB0 | IK01301180 | IK01412680 |
| Calibration id at 0x2000C | D032012150F240120B | D032013070F240123A |
| Gearbox byte 0x2F6ED | 1 | 0 |
| Software id at 0x64FC6 | TD4P38B_IKCO | TD4P38B_IKCO |

The editor recognises a file by the software id, then the gearbox byte.

## Checksum

Read all 16-bit big-endian words of a group and add them. The total must be **0x0000**.

| Group | Ranges | Stored at |
|---|---|---|
| Calibration | 0x20000–0x3FFFF, 0x60000–0x7FFFF | table at 0xC4F88 |
| Application | 0x41400–0x53F50, 0x10000–0x176BA, 0x80000–0x167D4E | table at 0xC4F68 |

To repair it after an edit, subtract the total from the word at **0x7FF10**. Editing calibration never disturbs the application group.

The calibration rule also holds on versions P36E and P36J; the application ranges differ there.

```
python "../re tools and setup/tools/checksum_verify.py" file.bin
```
That script only checks. The editor fixes.
