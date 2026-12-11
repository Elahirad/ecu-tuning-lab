# Shift points, lockup and speed offsets

All speeds are stored as km/h × 128, unsigned 16-bit. Maps are 7 rows × 16 columns, stored row by row.

| Axis | Where | Points |
|---|---|---|
| Drive mode (RAM FFF82EE5) | 0x10BD8F, 7 bytes | 0–6. The code produces 0, 2, 3, 4 and 5. Mode 0 is probably normal driving; the others are not identified. |
| Pedal (RAM FFF82D2F) | 0x10BD97, 16 bytes | 0, 5, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 100 % |

These axes are shared with the lockup and offset maps. Do not change them.

## Shift points (traced)

| Shift | Map | Stock range | | Shift | Map | Stock range |
|---|---|---|---|---|---|---|
| 2>1 | 0x10B4CE | 1–27 km/h | | 1>2 | 0x10B92E | 10–29 km/h |
| 3>2 | 0x10B5AE | 14–57 | | 2>3 | 0x10BA0E | 21–63 |
| 4>3 | 0x10B68E | 21.6–94 | | 3>4 | 0x10BAEE | 32–106 |
| 5>4 | 0x10B76E | 30.2–131 | | 4>5 | 0x10BBCE | 45–143 |
| 6>5 | 0x10B84E | 55–185 | | 5>6 | 0x10BCAE | 68–198 |

Overspeed limits for the five downshifts are at 0x10BDB2: 42.5, 72.5, 110.5, 148.3 and 201.7 km/h. They stop a downshift that would over-rev the engine.

**Rules for editing**, which the editor checks before saving and `tcu_shift.py` refuses to break:
- each upshift at least **2 km/h** above its downshift in every cell, or the gearbox hunts between gears;
- speeds must not fall as the pedal goes down further;
- no value above the overspeed limit of that gear pair.

`tools/tcu_shift.py sport FILE.hex OUT.hex 10` and the editor's quick change "Later upshifts in mode 0" make the same change: part-throttle upshifts 10 % later, downshifts half as much, first two pedal points and full throttle stock. The editor's output is byte for byte the same file.

## Converter lockup (traced)

Twenty maps from 0x116D24, stride 0xE0, four per gear for gears 2 to 6. A value of 255 km/h means "never".

| Map | Used when the converter is | Meaning |
|---|---|---|
| +0x000 | locked | release below this speed |
| +0x0E0 | open | engage (start slipping) above this speed |
| +0x1C0 | slipping | lock fully above this speed |
| +0x2A0 | slipping | release below this speed |

Gear 2 starts at 0x116D24, gear 3 at 0x1170A4, and so on every 0x380. The state is in RAM FFF82D54: 0, 1 and 2 pick the maps as above; the names open, slipping and locked are inferred from that, and the code at 0x708FE compares road speed with these maps plus the lockup offset of the gear. Locking earlier feels more direct and keeps the oil cooler, but can shudder or lug the engine at low speed. Keep each release speed below its engage speed.

> **Correction.** An earlier note called the second copy of the mode and pedal axes (0x116D0A) "an unrelated map of small constants". It is the lockup schedule.

## Speed offsets (traced as far as the trigger)

Code at 0x6E1E6 builds a speed offset for every shift and every lockup and adds it to the map value. Each offset is

```
offset = max(condition 1, condition 2) + condition 3
```

where each condition is a map over drive mode and pedal, scaled by a weight from 0 to 255 that the TCU computes elsewhere.

| Condition | Maps | Weight | Stock |
|---|---|---|---|
| 1 | 0x113B60–0x114100 and 0x122D54–0x122E74: 20 maps, 3 modes (0, 3, 5) × 16 pedal | 20 curves at 0x114160 over RAM FFF81204 | Up to 125 km/h, falling with pedal |
| 2 | 0x122ED6 onward: 40 maps, 6 modes × 16 pedal, in high and low pairs | A weight per map; the high or the low map is used depending on a value compared with 0x122ED4 | Up to 240 km/h |
| 3 | 0x114254–0x115354: 20 maps | 20 curves at 0x115434 over a temperature | **All zero**: does nothing |

So the shift points in a stock car can be raised a lot when a condition is active. What sets the weights is the main open question: a warm-up, altitude or hill strategy are all plausible. Per condition, the shift offsets are named by shift, the lockup ones by gear. **One set of five lockup offsets in each condition ("unused copy") is computed but never read.**
