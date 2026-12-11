# D6AT gearbox: what we know

| Document | Answers |
|---|---|
| [HARDWARE_AND_CHECKSUM.md](HARDWARE_AND_CHECKSUM.md) | Which chip, what is where in the file, the three CRCs, the empty signature |
| [SHIFT_AND_LOCKUP.md](SHIFT_AND_LOCKUP.md) | Shift points, converter lockup, the run-time speed offsets, and how to change them safely |
| [TABLE_FORMATS.md](TABLE_FORMATS.md) | How tables are stored and found, lookup functions, RAM variables |
| [VERSIONS.md](VERSIONS.md) | What changed between IK01301780 and IK02121580 |
| [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) | What is not known, guessed, or untested |
| [TABLES.md](TABLES.md) / [all_tables.csv](all_tables.csv) | Every named table and setting / all 1,401 tables |

**How sure is this?** "Traced" means the code that uses the value was followed. "Probable" and "inferred" mean it was worked out from axes, neighbours or shape. **Nothing has been tested on a car.**

## The short version

- The chip is a Renesas SH-2A, big-endian, probably an SH72531 (1.25 MB flash). File offset = address.
- The dumps are Intel HEX. The editor opens and saves them as HEX directly.
- Tables live at 0x108000–0x125FFF. A CRC-32 of 0x108000–0x13FE5F is stored at 0x100244 and must be redone after any edit. The editor and `tools/tcu_bin.py` do this.
- **Shift points** are ten 7 × 16 maps at 0x10B4CE: road speed in km/h × 128 by drive mode and pedal.
- **Converter lockup** is twenty maps of the same shape at 0x116D24, four per gear for gears 2–6.
- **The TCU adds offsets to both while driving.** Some add 50–200 km/h, which blocks an upshift. What switches them on is not known.
- 1,401 tables were found by following every call to the lookup functions: 134 are named, the rest are grouped by their inputs. Pressure and ramp tables have no known units: leave them alone.

## Address convention

Addresses are file offsets in hex, in IK02121580 unless said otherwise. For tables they point at the **first data cell**. 16-bit values are big-endian: 29 km/h = 29 × 128 = 3712 = `0E 80`.

## Which car

The software id at 0xE000 is `D6AT      IK02121580`; the file names say DAE D6AT DENA. The engine computer in [AECS DENA](../../../AECS%20DENA/EF7_WithVacum_34A8T4P38B/docs/README.md) is the automatic IK01301180, so this is probably the gearbox it works with. That pairing is inferred from the names only.
