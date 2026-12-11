# How tables are stored

Tables were found by following every call to the ECU's interpolation functions, so size and position come from the code. Cells are stored row by row: `data[row * columns + column]`.

## Lookup functions

| Function | Reads | Header | Data starts at |
|---|---|---|---|
| 0x1658A8 / 0x1659E8 | axis, u16 / s16 | u16 count | +2 |
| 0x165710 / 0x1656AC | evenly spaced axis, u16 / s16 | count, first, last | no points stored |
| 0x163DC4 / 0x163D58 | curve, u16 / s16 | u16 count | +2 |
| 0x1642CC / 0x164250 | curve, u8 / s8 | u8 count, u8 shift | +2 |
| 0x163EA4 / 0x163E2C | curve, u32 | count | +4 |
| 0x164018 / 0x163F1C | **map, u16 / s16** | u16 columns, u16 rows | **+4** |
| 0x164444 / 0x164344 | **map, u8 / s8** | u8 columns, u8 rows, u8 shift | **+3** |
| 0x101E54 / 0x101E6C | curve, u16 / s16 | none | 0 |

Arguments: r3 = table, r4 = column index (or the only index), r5 = row index. An index comes from an axis lookup and is often kept in RAM and shared by many tables. 67 small wrapper functions do one axis lookup each; 0xD0840 and 0xD135C return the coolant index held at 400051AE.

Some tables are headerless and indexed by gear: 0x376CC, 0x377C2, 0x37CA4, 0x37D9A (10 gears × 11 rpm), 0x330C2 and 0x330D8 (per gear).

## Scales

| Quantity | Raw → real | Sure? |
|---|---|---|
| Engine speed | ÷ 8 rpm | traced |
| Temperature | ÷ 128 °C | traced |
| Pressure | ÷ 256 kPa | traced |
| Boost target | ÷ 128 kPa | traced |
| Boost error | ÷ 16 kPa | probable |
| Load | ÷ 256 % | traced |
| Vehicle speed | ÷ 128 km/h | traced |
| Multipliers and fractions | ÷ 32768 | traced |
| AFR, 16-bit / 8-bit | ÷ 2048 / ÷ 8 | traced |
| Lambda, 8-bit | ÷ 128 | traced |
| Pedal axis | ÷ 512 % | traced |
| **Spark, 8-bit** | × 0.5 + 10 ° | **inferred, check against a log** |
| **Torque** | ÷ 16 Nm | **inferred, check against a log** |

## RAM variables worth logging

| RAM | Meaning | | RAM | Meaning |
|---|---|---|---|---|
| 40005420 | Engine speed | | 40005346 | Manifold pressure |
| 40004B40 | Load | | 40003402 | Barometric pressure |
| 40005192 | Coolant temperature | | 400049F0 | Pedal |
| 400054F4 | Vehicle speed | | 40004847 | Gear: 0 = 1st … 5 = 6th, 9 = neutral |
| 40004528 | Knock learning (blends spark A and B) | | 40001AF2 | Modelled exhaust temperature (÷ 8, inferred) |
| 40003C82 | Hard fuel cut active | | 4000485E | Sport flag |

The full list is at the end of [TABLES.md](TABLES.md).
