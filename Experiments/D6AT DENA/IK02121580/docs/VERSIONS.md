# IK01301780 against IK02121580

The program was rebuilt too: the lookup functions moved by 0xE5D4 and the program CRC differs. The code was not compared function by function. The calibration was rebuilt, so table addresses differ, by 0x114 for the shift maps and 0x1DA0 for lockup.

Tables were matched by aligning them in the order the code reads them, using shape, axes and contents. 1,226 tables match. IK02121580 has 175 more, mostly per-shift pressure curves (130) and adaptation curves (20), plus four condition 2 offset maps for 1>2 and 2>1 that are all zero.

**111 matched tables hold different values:**

| Area | Tables changed |
|---|---|
| Shift pressure and ramps | 40 |
| Shift control, mostly over oil temperature | 18 |
| Pedal × speed maps | 12 |
| Per-shift 2D maps | 10 |
| Clutch speed curves | 9 |
| Adaptation | 9 |
| 11 × 11 maps | 5 |
| Other | 4 |
| **2>3 upshift** | 1: up to 66 km/h in the old file, 63 in the new |
| Line pressure, lever engagement, one offset weight | 1 each |

So the newer software mainly changed how shifts are carried out, not when they happen. The lockup schedule is identical.

Per-table differences are in `re tools and setup/out/tables_IK02121580.csv`, column `same_values_as_twin`.
