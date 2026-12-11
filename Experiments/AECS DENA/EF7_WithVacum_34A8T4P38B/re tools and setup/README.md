# Reverse-engineering tools: AECS 34A8T4P38B

## Setup

Python 3.10 or newer. **No packages needed**: the VLE disassembler is our own (`vle.py`). Paths are in `tools/paths.py`.

**Ghidra (optional):** import the `.bin` as Raw Binary, language `PowerPC:BE:64:VLE-32addr`, base 0. Add RAM at 0x40000000, size 0x18000. Set r13 = 0x40007FF0 for the application.

## Everyday use

Run from any folder. Addresses are hex, without `0x`.

| Command | Does |
|---|---|
| `python tools/checksum_verify.py file.bin …` | Checks the checksums. Never changes a file. |
| `python tools/show.py B3272` | Prints the function containing that address, with calibration values. The best way to see what reads a value. |
| `python tools/showm.py B3272` | The same with the **manual** file's values and less noise |
| `python tools/lst.py` | One line per table found: address, type, size, axes, range |
| `python tools/diffcal.py` | Calibration differences between automatic and manual, by table |
| `python tools/c1.py`, `dump.py`, `dump2.py` | Print chosen tables; edit the list at the bottom |

Set `AECS_BIN` to analyse another file. Its table addresses will be its own.

## How the tools stack up

```
vle.py       PowerPC VLE instruction decoder
engine.py    finds functions by following the code, and every read or write of a fixed address
sym.py       follows register values to the interpolation calls
maps.py      turns those calls into tables with axes
gl.py        collects them for both builds  ->  lst.py, left.py, diffcal.py
mklist.py    writes disassembly.asm, functions.csv and mappack_xref.csv into out/
cmp.py       finds code comparing engine speed with a constant (how the limiters were found)
ols.py       pulls readable strings out of a WinOLS project
```

The editor's table list is built on these by `ECU Editor/src/ecus/aecs/generator/gen_aecs.py`.

## out/

| File | What |
|---|---|
| `disassembly.asm` | The whole program, 14.6 MB |
| `functions.csv` | 8,473 functions and how often each is called |
| `lst.txt`, `m2.txt` | Tables found, short and detailed |
| `left.txt` | Calibration addresses the code uses that no table explains. Look here for more tables. |
| `diff_mt6.txt` | Automatic against manual |
| `mappack_xref.csv` | Which mappack maps the code really reads |
| `tables.csv` | The 47 tables verified by hand |
| `ols_strings.txt` | Names from the DENA WinOLS project |

All but the last two can be regenerated.
