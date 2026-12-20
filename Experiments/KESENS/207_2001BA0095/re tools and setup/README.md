# Reverse-engineering tools: KESENS 207

## Setup

Python 3.10 or newer, and one package:

```
pip install -r requirements.txt
```

Paths are in `tools/paths.py`. `tc1-3-archoverview-1.pdf` is the CPU core manual.

**Ghidra (optional):** import the `.bin` as Raw Binary, language TriCore (tc172x), base `0x80000000`. Add RAM at `0xD0000000` and `0xD4000000`, then run `out/ghidra_apply_symbols.py` to name about 3,600 addresses.

## Everyday use

| Command | Does |
|---|---|
| `python tools/checksum.py in.bin` | Checks the checksums |
| `python tools/checksum.py in.bin out.bin --fix` | Writes a corrected copy. Never overwrites the input. |
| `python tools/seedkey.py 11 22 33 44 55 66 77 88` | SecurityAccess (0x27) key for a seed. See [docs/SECURITY_ACCESS.md](../docs/SECURITY_ACCESS.md). |
| `python tools/verify_seedkey.py` | Checks `seedkey.py` by running the ECU's real cipher bytes in a TriCore interpreter. |
| `python tools/tcdis.py 0x8009E488 40` | Disassembles 40 instructions |
| `python tools/rng.py 800A03D2 800A0500` | Prints that range of the annotated listing |
| `python tools/flow.py D0000C62 2` | Who reads a RAM variable and what they write, 2 levels deep |
| `python tools/nscan.py out D0000B1E` | Code that compares a variable with a calibration value |
| `python tools/map_xref.py` | Code that reads each mappack map |
| `python tools/fshow.py 800A03D2` | One function, old build against new |

## Rebuilding everything

Takes under a minute. Run from this folder, in this order:

```
python tools/kp_parse.py        mappack -> out/maps.json
python tools/run_all.py         disassemble -> out/state.pkl
python tools/catalog.py         tables and axes
python tools/annotate.py        disasm.txt, functions.txt, symbols.csv, Ghidra script
python tools/run_ext.py         out/state_ext.pkl, used by the editor
```

To compare with the old build (PowerShell):

```
$env:KBIN = (Resolve-Path ..\bins\KESENS_207_2001B30083.bin)
python tools/run_all.py; Remove-Item Env:KBIN
python tools/fdiff.py           match functions
python tools/caldiff.py         compare calibration -> out/cal_diff.txt
```

Then the editor's tables: `gen_defs.py`, `gen2.py` in `ECU Editor/src/ecus/kesens/generator/`.

## Known trap

Capstone always shows the `st.t` instruction as setting the bit to 1. `annotate.py` and `tcdis.py` take the real value from instruction bit 11.

## out/

`disasm.txt` (annotated listing, 160,000 instructions), `functions.txt`, `calibration_catalog.txt`, `cal_diff.txt`, `mappack_xrefs.txt`, `symbols.csv`, plus `.json` and `.pkl` files the scripts pass to each other. `out_B30083/` holds the same for the old build.
