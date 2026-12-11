# Not known, guessed, or untested

**Nothing in this folder has been tested on a car.**

## Inferred: check against a log first
- Spark degrees (raw × 0.5 + 10) and torque (raw ÷ 16 Nm).
- Every time in seconds: they assume a 10 ms task.
- Exhaust temperature scales (40001AF2, 3C0D6, 3C0DC, 38058).
- Injector flow, dead time and dwell units.

## Not decoded
- **The torque safety monitor.** Pedal or torque changes could trigger limp mode.
- Fault record flags, and bytes 4–5 of each record.
- Whether the fuel cut drops all cylinders at once. It uses a single flag, but was not followed to the injector drivers.
- A coil switched off while charging, which any spark-cut patch depends on.
- Functions that use the clutch switch were not all read, so a hidden launch feature is unlikely but not excluded.

## Areas identified by their axes only
Code at 0xE6xxx (oil-temperature model), 0x102xxx–0x105xxx (cam timing), 0xDBxxx–0xDCxxx (knock), 0x151E42 / 0x15181C (exhaust temperature), 0x125xx–0x15xxx (cruise), 0x92xxx (perhaps the CNG system), 0x8D826 (fan).

About 1,100 of the 1,221 tables are unnamed. About 150 of those have a guessed layout and are marked so in the editor.

## Coverage
8,473 functions and 329,000 instructions, about 86 % of the code area. Code reached only through run-time pointers can be missed.

## Other versions
P36E, P36J and the DENA 20220074 file use **different addresses**. The DENA WinOLS project holds map names with addresses about 0x9A bytes after each name, little-endian; they could help name tables here if matched through the code, which has not been done.
