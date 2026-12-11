# Ignition and coil dwell

## Which table moves the spark

| Address | Table |
|---|---|
| **0x2E018** | **The spark map.** Identical in both builds. |
| 0x2B1A8 | Torque model's optimum angle. The mappack calls it "Spark Advance", but **editing it does not move the spark**. |
| 0x2E180–0x2E3F0 | Minimum angle: how far a torque cut may retard |

Angles are shown at 0.75° per bit, the usual Bosch scale, not confirmed on this ECU.

## Dwell

| Address | What |
|---|---|
| 0x2DD1A | Dwell map, 16 × 16, roughly µs |
| 0x2DD07 | Battery voltage axis, 6–21 V |
| 0x2DCDC | Engine speed axis, 400–6400 rpm, stored as rpm ÷ 40 |
| 0x2DB86 | Correction factor, ÷ 128 |
| 0x2DD18 | Cranking dwell, 1000 |

At 12 V the dwell is 4.5 ms up to 3200 rpm and 3.3 ms by 6000. Spark is scheduled at 0x80090B02 → 0x800912CE. No minimum-dwell clamp was found in the application; the coil driver may have one.

## Can it make a spark cut?

There is **no rpm-triggered spark cut** in the calibration. But since one dwell axis is rpm, zero dwell means no spark:

1. Set the 6400 rpm column to 0 at every voltage.
2. Move the axis point before it from 150 (6000 rpm) to 159 (6360). Otherwise dwell fades out over 400 rpm and causes weak sparks first.
3. Raise the rev limit table 0x2D270 above 6400, or move the cut lower, so dwell acts before the soft limiter.
4. Fix the checksum.

**Not recommended.** Fuel keeps flowing and burns in the exhaust. Misfire detection will see it, and the coil driver may log a fault. The hard torque cut at 0x22602 is harsh without dumping fuel: see [REV_LIMITER.md](REV_LIMITER.md).
