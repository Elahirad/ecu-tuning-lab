# Adding an ECU to the editor

An ECU is one folder in [src/ecus/](src/ecus/). Nothing else in the editor has to change.

```
src/ecus/<id>/
  profile.js     how to recognise the file, its checksum, fault codes, findings and one-click changes
  defs.json      its tables, settings and single values
  generator/     optional: the scripts that produced defs.json
```

## Steps

1. **Reverse-engineer it** under `Experiments/<ECU family>/<software version>/`, in the same layout as the two that are there.
2. **Copy** `src/ecus/_template` to `src/ecus/<id>`. The folder name is the ECU's id.
3. **Edit `profile.js`.** Only `id`, `name`, `be` and `detect` are essential. Everything left out gets a safe default: no checksum, no fault-code page, no quick changes.
4. **Fill `defs.json`.** Start with five tables you are sure of. You can add hundreds later.
5. **Build:** `python src/build.py`. It checks `defs.json` and names the line that is wrong.
6. **Try it:** open `ECU_Editor.html` and drop the bin in.
7. **Test:** `node src/test.mjs` confirms the existing ECUs still work (needs Chrome and the bins in `Experiments`).

A new software version of an ECU that is already there is usually *not* a new ECU: if its tables have the same layout at different addresses, use `builds` (below).

## profile.js fields

| Field | Meaning | Default |
|---|---|---|
| `id` | Folder name. | required |
| `name` | Shown in the header and on the start page. | required |
| `be` | `true` for big-endian. | `false` |
| `detect(data, orig)` | `null`, or `{build, known}`. First ECU to answer wins, in `// order:` order. `known: false` means "this ECU, but a version whose addresses I don't have". | never matches |
| `lockUnknown` | For a file with `known: false`, allow only Hex and Checksum. Set `false` to open it anyway with a warning. | `true` |
| `fallback` | A build name. Files no ECU recognises open here. Only one ECU should set it (KESENS does). | off |
| `builds` | `{buildName: [tableField, rawSlot]}` for builds with shifted addresses. `{old: ['o', 2]}` reads a table's address from field `o` and a single value's from slot 2. | all builds share addresses |
| `sameAddr` | Every build keeps its tables at the same address. Set `false` when you use `builds`. | `true` |
| `plainLabels` | Call unnamed tables "Table 0x…" instead of using their axis names. | `false` |
| `blocks(d)`, `fix(d)` | Checksum. Return shapes are in the template. | none |
| `dtcN`, `dtcCell(i)`, `dtcCode(f, i)` | Number of fault entries; `{a, t}` of the on/off cell; the code as a 16-bit OBD number. | no fault page |
| `dtcItems(f, i, on)` | If given, the fault page shows on/off switches and writes these cells. Otherwise it shows a number to edit. | number |
| `dtcSize`, `dtcExtra` | Bytes one fault entry owns; another `[address, bytes, label]` to mark in Hex. | 1, none |
| `findings`, `quick`, `help` | Front-page cards, one-click changes, text for the help page. | empty |
| `check(f)` | A list of warnings shown in the Save dialog, such as unsafe edits. | none |
| `bname(f)`, `unknownNote(f)` | Label and warning for a file. | from `name` |

A quick change with `only: 'manual'` appears only for that build. `f(v)` returns a list of `{a, t, v}` with absolute addresses and raw values; use `par(address, raw)` for a named setting and `tab(address, (raw, i) => newRaw)` for a whole table.

## defs.json fields

All addresses are **file offsets in decimal**.

**`groups`**: `[id, name, text]`, in the order of the side bar.

**`tabs`**, one entry per table:

| Field | Meaning |
|---|---|
| `a`, `t` | Address of the first *data* cell (not the header) and type: `u8 s8 u16 s16 u32` |
| `nx`, `ny` | Size. A 1-D table has `ny: 1` and `y: null`. |
| `x`, `y` | Axes. **Cell (ix, iy) is at index `ix * ny + iy`**: the y axis runs fastest in memory. If the ECU stores rows of columns, the row axis is `x`. |
| `g` | Group id |
| `n`, `note` | Name and note. `**bold**` works, and `0x2E018` becomes a link to that table. |
| `z` | Scale `[factor, offset, unit, decimals]` |
| `c` | Confidence: `v` traced in code, `p` probable, `u` unknown |
| `risk` | `2` shows "can damage the engine" |
| `unc`, `auto` | `1` marks an uncertain size / a guessed layout |
| `u` | Functions that read it, as hex text |

**Axis:** `{n, v, a, t, s, sh, ro, L}`: number of points; RAM variable (a key of `vars`); address and type of the points; own name and scale `[name, unit, factor, offset]`; `sh: 1` shared with other tables; `ro: 1` stored in program code; `L: [address, type]` evenly spaced, stored as count, first, last. An axis with only `n` is numbered 0, 1, 2…

**`par`**: single named settings, `{a, t, n, g, z, c, note}`.
**`raw`**: unnamed single values, `[address, type, oldAddressOrNull, "function"]`.
**`vars`**: `{"RAM address": [name, unit, factor, offset, confidence, note]}`.
**`pc`**: fault texts, `{"1056": "Catalyst efficiency below threshold"}`; the key is the 16-bit code in decimal (P0420 = 0x0420 = 1056).

## How to find tables in a new ECU

This worked for both ECUs here:

1. Identify the CPU and byte order, then find the calibration area: the part that differs between two versions while the code does not.
2. Find the **interpolation library**. It is a handful of small functions called from hundreds of places with a calibration address in one register. Their code tells you the header layout and which axis runs fastest.
3. Follow every call to it and record the table address, axis address and the RAM variable being looked up. That finds nearly every table with the right size.
4. Name the RAM variables from their axis points: 800–6200 is rpm, −40–140 is a temperature.
5. Solve the checksum *before* anyone flashes anything.

The scripts in `Experiments/*/*/re tools and setup/tools` do steps 2–4 and can be adapted.
