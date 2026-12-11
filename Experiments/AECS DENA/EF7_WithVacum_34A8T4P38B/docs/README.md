# AECS EF7: what we know

| Document | Answers |
|---|---|
| [HARDWARE_AND_CHECKSUM.md](HARDWARE_AND_CHECKSUM.md) | Which chip, what is where in the file, how the checksum works |
| [TABLE_FORMATS.md](TABLE_FORMATS.md) | How tables and axes are stored, scales, RAM variables |
| [REV_AND_SPEED_LIMITER.md](REV_AND_SPEED_LIMITER.md) | Rev limiter, harsh cut, flat-foot shift, launch, spark cut, top speed |
| [SPARK_AND_FUEL.md](SPARK_AND_FUEL.md) | Which spark and fuel tables matter |
| [BOOST.md](BOOST.md) | Boost target, wastegate, the two boost cuts |
| [PEDAL_AND_SPOOL.md](PEDAL_AND_SPOOL.md) | Why the manual is lazy and drops out of boost between gears |
| [FAULT_CODES.md](FAULT_CODES.md) | The fault table, and what the DeCAT files changed |
| [MAPPACK_NOTES.md](MAPPACK_NOTES.md) | Which mappack names are wrong |
| [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) | What is not known, guessed, or untested |
| [TABLES.md](TABLES.md) / [all_tables.csv](all_tables.csv) | Every named table and setting / all 1,221 tables |

**How sure is this?** "Traced" means the code that uses the value was followed. "Probable" and "inferred" mean it was worked out from axes, neighbours or the mappack. **Nothing has been tested on a car.**

## The short version

- The chip is an MPC5634M / SPC563M64: big-endian PowerPC VLE. File offset = address.
- After any calibration edit, the 16-bit word sum of 0x20000–0x3FFFF plus 0x60000–0x7FFFF must be zero. The word at 0x7FF10 is there to make it so. The editor does this for you.
- The automatic and manual files run identical code. Every difference in how they drive is calibration.
- Torque is limited first, at 5600 rpm (manual 5550). Fuel is cut at 5800.
- Boost peaks at a 183 kPa absolute target at 2800 rpm. It is cut when pressure passes the limit by 20 kPa.
- The manual feels lazy because of its pedal map and torque rise filter, not its boost maps.

## Address convention

Addresses are file offsets in hex. For tables they point at the **first data cell**; the header starts a few bytes earlier (see [TABLE_FORMATS.md](TABLE_FORMATS.md)). 16-bit values are big-endian: 5800 rpm = 46400 = `B5 40`.
