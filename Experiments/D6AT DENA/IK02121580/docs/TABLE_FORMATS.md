# How tables are stored

Tables were found by following every call to the TCU's lookup functions (`tools/trace.py`), so size and position come from the code. Cells are stored row by row: `data[row * columns + column]`. All values are big-endian.

## Lookup functions (IK02121580)

| Function | Reads | Layout |
|---|---|---|
| 0xC593E / 0xC5A72 / 0xC5AD8 | curve, s16 / u16 / u8 | count, axis, values, all in one block. r4 = input, r5 = table |
| 0xC5C10 | curve, u16, nearest step | as above, no blending |
| 0xC55B4 / 0xC55EC | **map, u16 / s16** | rows, columns, row axis, column axis, values. r4 = table |
| 0xC5BD4 | map, u8 | as above. r6 = table |
| 0xC567C–0xC56DC | curve | count, axis and values passed separately |
| 0xC5558–0xC5650 | map | counts, axes and values passed separately |
| 0xC5348 / 0xC53CC / 0xC5468 | axis search, s16 / u16 / u8 | returns a position that is kept in RAM and shared |
| 0xC5200 / 0xC5270 / 0xC52E0 | map from shared positions, s16 / u16 / u8 | values only |
| 0xC550E / 0xC5532 / 0xC5554 | curve from a shared position | values only |

In IK01301780 the same functions sit 0xE5D4 lower (up to 0xC56DC) or are found by matching their bytes.

## What was found

| | IK02121580 | IK01301780 |
|---|---|---|
| Tables | 1,401 (1,110 curves, 291 maps) | 1,230 |
| Matched with the other version | 1,226 | 1,226 |
| Single values read by the code | 2,777 | about 2,480 |
| Calibration covered by tables | about 79 % | |
| Not explained (47 areas over 64 bytes) | 18.5 KB | |

No axis is out of order, and no two tables overlap. About 80 lookups could not be resolved because the table pointer is computed at run time.

## Scales

| Quantity | Raw → real | Sure? |
|---|---|---|
| Road speed (shift, lockup, offsets) | ÷ 128 km/h | traced |
| Pedal, 8-bit | × 100 / 255 % | traced |
| Drive mode | 0–6 | traced |
| Oil temperature, 8-bit | × 0.75 − 48 °C | inferred from its points |
| Torque | ÷ 10 Nm, −25 to 325 | inferred |
| Speeds in rpm | ÷ 4 | inferred |
| Pressures, times, ramps | **unknown** | |

## RAM variables

| RAM | Meaning | Sure? |
|---|---|---|
| FFF82EE5 | Drive mode | traced |
| FFF82D2F | Pedal, 8-bit | traced |
| FFF82010 | Pedal or throttle, 16-bit (65535 = 100 %) | probable |
| FFF82100 | Road speed, km/h × 128 | probable |
| FFF8305C | Oil temperature | probable |
| FFF82CD1, FFF82CD2 | A second temperature | probable |
| FFF812A4, FFF812A8 | Engine torque (two signals) | probable |
| FFF811E8 | Turbine speed, rpm × 4 | probable |
| FFF820FE | Output speed, rpm × 4 | probable |
| FFF82D54 | Lockup state: 0 open, 1 slipping, 2 locked (names inferred) | traced |
| FFF812D6–FFF812FC | Speed offsets added to shift and lockup speeds | traced |
| FFF81204 | Input of the condition 1 weights, 8192–15565; not identified | |
