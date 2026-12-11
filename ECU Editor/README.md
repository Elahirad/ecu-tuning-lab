# ECU Editor

Open **[ECU_Editor.html](ECU_Editor.html)** in Chrome or Edge and drop your `.bin` or `.hex` files in. It is one file, works offline, and never changes the file you opened: saving downloads a copy.

| ECU | Files it edits | Tables | Named settings |
|---|---|---|---|
| KESENS 207 (Bosch ME17.8.8) | 2001BA0095, 2001B30083 | 611 | 52 |
| AECS EF7 turbo | 34A8T4P38B automatic, its DeCAT versions, manual IK01412680 | 1221 | 31 |
| D6AT gearbox (DENA automatic) | IK02121580, IK01301780 | 1401 | 27 |

An Intel HEX file is saved as HEX again, changing only the bytes you edited; name the copy `.bin` to get a binary. Before saving, the gearbox profile checks edited shift points and warns if they look unsafe.

Any other file from these ECUs opens with a warning, or locked to Hex and Checksum.

## Changing the editor

```
src/
  core.js        ECU registry, reading and writing values, Bosch checksum helpers
  ui1.js ui2.js  the pages; nothing in here knows about a particular ECU
  app.css
  ecus/
    kesens/      profile.js, defs.json, generator/
    aecs/        profile.js, defs.json, generator/
    d6at/        profile.js, defs.json, generator/
    _template/   start here for a new ECU
  build.py       src -> ECU_Editor.html
  test.mjs       opens every page and table of every ECU in headless Chrome
```

- Build: `python src/build.py`
- Test: `node src/test.mjs` (set `CHROME` if Chrome is not in the usual place)
- Add an ECU: [ADDING_AN_ECU.md](ADDING_AN_ECU.md)

## Changing tables or names

Names, notes and scales live in `generator/content*.py`, **not** in `defs.json`, which is generated:

| ECU | Edit | Then run |
|---|---|---|
| AECS | `src/ecus/aecs/generator/content_aecs.py` | `gen_aecs.py`, then `src/build.py` |
| KESENS | `src/ecus/kesens/generator/content.py` | `gen2.py`, then `src/build.py` |
| D6AT | `NAME`, `CAT` in `Experiments/D6AT DENA/IK02121580/re tools and setup/tools/tables.py`; groups and notes in `src/ecus/d6at/generator/gen_d6at.py` | `gen_d6at.py`, then `src/build.py` |

Regenerating KESENS can flip about 30 *unnamed* single values between signed and unsigned: the code reads them both ways. Nothing named is affected.

`gen_aecs.py` runs the analysis in `Experiments`, so keep the module's folders together. The editor itself needs none of them.
