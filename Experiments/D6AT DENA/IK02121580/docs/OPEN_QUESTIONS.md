# Not known, guessed, or untested

**Nothing in this folder has been tested on a car.**

## Not known
- **What switches on the speed offsets** (conditions 1 and 2), and what the condition 2 threshold at 0x122ED4 is compared with.
- **Whether a signature is checked.** The fields for one are empty; see [HARDWARE_AND_CHECKSUM.md](HARDWARE_AND_CHECKSUM.md).
- Drive modes 2 to 6. Mode 0 is probably normal; sport, winter or manual are likely among the others.
- Units of every pressure, ramp, time and adaptation table. They are grouped by their inputs only.
- The 6 × 6 gear permission matrix at 0x116B84 and the speed sets at 0x116BAE: read by the gear-selection code, probably manual mode.
- RAM FFF81204, the input of the condition 1 weights.

## Inferred: check against a log first
- Oil temperature (raw × 0.75 − 48 °C), torque (÷ 10 Nm) and every rpm (÷ 4).
- Which RAM speed is turbine and which is output.
- The meaning of every group except shift points, lockup and offsets.

## Not covered
- About 80 lookups whose table pointer is computed at run time.
- 47 areas of 64 bytes or more that no code was seen to read, 18.5 KB in all (`out/unidentified_areas_*.csv`).
- Fault codes: not looked for.

## Risks
- Pressure and ramp tables: a wrong value slips the clutches and burns them, possibly within minutes.
- Shift points: too small a gap between an up- and downshift makes the gearbox hunt; a downshift above the overspeed limit can over-rev the engine.
