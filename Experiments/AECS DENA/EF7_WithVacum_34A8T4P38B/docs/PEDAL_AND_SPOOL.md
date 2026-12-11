# Why the manual is lazy and loses boost between gears

**The cause is calibration.** Both files have identical code and identical boost maps. The manual asks for little torque, raises it slowly, and drops it quickly on lift.

## 1. Lazy pedal: driver demand 30344

Share of maximum torque requested at 2500 rpm:

| Pedal | 10 % | 20 % | 30 % | 40 % | 50 % | 60 % |
|---|---|---|---|---|---|---|
| Automatic | 10 | 25 | 49 | 76 | 87 | 92 |
| **Manual** | **4** | **14** | **28** | **48** | **74** | **89** |

The sport map 30B88 is identical to it in the manual, so sport mode does not help.

## 2. Slow torque rise: filters 32FBE and 33030

Time to 90 % of the request, at 30 % pedal and about 2600 rpm:

| Gear | Automatic | Manual | Slower by |
|---|---|---|---|
| 1st | 0.32 s | **1.46 s** | 4.5 × |
| 2nd | 0.35 s | **1.28 s** | 3.6 × |
| 3rd | 0.42 s | **1.18 s** | 2.7 × |
| 5th | 0.39 s | **0.97 s** | 2.5 × |

Seconds assume a 10 ms task, which is not confirmed. The ratios do not depend on it. 33030 is used instead of 32FBE when flag 4000421A is set. Gear factors are at 330C2 and 330D8. 32FB8 = 1 selects this filter (manual); 0 selects the automatic's.

## 3. Torque dumped on lift and clutch

- **37E9D** is 1 in the manual, 0 in the automatic. At 1, pressing the clutch drops torque at once instead of fading it.
- **376CC** (and 377C2) cap the torque kept after a lift. At 2800 rpm: about 79 Nm in 5th, 58 Nm in 6th. The automatic's cap is 270 Nm everywhere, so it never acts.

## 4. How that loses the turbo

1. Lift and clutch: torque falls at once and airflow with it.
2. The boost target drops to within 5 kPa of atmospheric, and boost control switches off with zero wastegate duty.
3. Back on the pedal, the slow filter delays the torque request, so boost control comes back late.

Some drop is normal on any manual turbo. The slow recovery is the part to fix.

## What to change, in order

| Step | Change | Expect |
|---|---|---|
| 1 | Torque rise filters × 3 (32FBE–3302B, 33030–3309D) | 90 % in about 0.3–0.5 s, near the automatic. More clunk and wheelspin in 1st and 2nd. |
| 2 | Pedal map halfway to the automatic | Pulls harder at small pedal |
| 3 | 376CC and 377C2, 5th and 6th, +50 % | Holds more air on lift |

**Do not copy the automatic's pedal map straight across.** The two files use different pedal points, so the values would land in the wrong places. The editor's quick change corrects for that. Watch for limp mode: the torque safety monitor has not been decoded.

## Leave 37E9D at 1, with one exception

| Shift | Does 0 help? |
|---|---|
| Normal | No. It risks revs flaring when the clutch goes down. |
| Fast, with a quick lift | Slightly: the throttle closes later, so more air is kept |
| Powershift, foot flat | No difference: the request never falls, so the byte never acts |

So it is worth trying only on a drag tune that lifts between gears. For powershifting the rev-limiter order matters more; see [REV_AND_SPEED_LIMITER.md](REV_AND_SPEED_LIMITER.md).
