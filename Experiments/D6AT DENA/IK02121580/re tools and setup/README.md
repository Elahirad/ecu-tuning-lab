# Reverse-engineering tools: D6AT IK02121580

## Setup

Python 3.10 or newer. Only the disassembler needs a package: `pip install capstone`. Paths are in `tools/paths.py`.

**Ghidra (optional):** import the `.bin` as Raw Binary, language `SuperH:BE:32:SH-2A`, base 0. Add RAM at 0xFFF80000, size 0x10000.

## Everyday use

Run from any folder. Addresses are hex, without `0x`.

| Command | Does |
|---|---|
| `python tools/tcu_shift.py info FILE.hex` | Checks the CRCs and prints the shift points |
| `python tools/tcu_shift.py export FILE.hex maps.csv` / `import FILE.hex maps.csv OUT.hex` | Shift points to a spreadsheet and back, with safety checks and CRC |
| `python tools/tcu_shift.py sport FILE.hex OUT.hex 10` | Part-throttle upshifts 10 % later in mode 0 |
| `python tools/tcu_bin.py tobin FILE.hex OUT.bin` / `tohex FILE.hex EDITED.bin OUT.hex` | For TunerPro: HEX to binary and back, CRC fixed, edits outside the tables refused |
| `python tools/disasm.py IK02121580 6E1E6 6E5B0` | Disassembles a range, with calibration literals shown |
| `python tools/tables.py` | Rewrites everything in `out/` (about 5 s) |

None of them changes its input. They refuse to overwrite an existing file.

## How the tools stack up

```
disasm.py    SH-2A disassembler on top of capstone, adds movi20 and the 12-bit displacement forms
trace.py     follows register values through all code to every lookup call and calibration read -> out/state_*.pkl
catalog.py   turns those calls into tables with axes
tables.py    names them, matches the two versions, writes out/
tcu_shift.py the shift-point editor; tcu_bin.py the HEX <-> BIN converter (uses tcu_shift.py)
```

The editor's table list is built on `tables.py` by `ECU Editor/src/ecus/d6at/generator/gen_d6at.py`.

## out/

| File | What |
|---|---|
| `tables_*.csv` | Every table: address, size, axes and inputs, range, code that reads it, its twin in the other version |
| `values_*.txt` | The contents of every table, by area |
| `single_values_*.csv` | Calibration values read one at a time |
| `unidentified_areas_*.csv` | Calibration that no code was seen to read. Look here for more tables. |
| `*.xdf` | TunerPro definitions, for the `.bin` files in `bins/`. Not yet tried in TunerPro. |
| `state_*.pkl` | The trace, rebuilt when missing (not kept in git) |
