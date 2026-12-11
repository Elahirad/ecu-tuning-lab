# Boost control and boost cut

## Control tables (identical in both builds)

| Address | Table | Size | Scale and stock |
|---|---|---|---|
| **3608E** | **Maximum boost target** | 10 × 15 | ÷ 128 kPa absolute; peak **183 kPa at 2800 rpm** |
| **361CE** | **Maximum pressure ratio** | 6 × 15 | ÷ 8192; up to 3.0, then capped at 2.95 by 35974 and 3599A |
| 355B3 | Altitude reduction | 6 × 17 | ÷ 2 kPa |
| **36286** | **Wastegate base duty** | 16 × 16 | 4096 = 100 %. The mappack calls it "Boost Limiter (Linear)". |
| 3561C | Maximum duty | 1 value | 4055 = 99 % |
| 357A4 | Wastegate feedback | | All zero: a learned correction does the trimming instead |

The target falls with charge temperature: at 2800 rpm, 183 kPa at 40 °C but 141 kPa at 90 °C. By 6000 rpm it is 147 kPa even when cool.

## Boost cut 1: overboost (hard, fault P0234)

**All of these must be true:**
- rpm above 2000;
- manifold pressure above **1.4 × barometric** (arming);
- pressure more than **20 kPa over the limit** for about 80 of 160 checks (a second check with the boost sensor uses 60 of 120).

The limit is the higher of the boost target and a built-in map at 66F46. So at 2800 rpm the cut comes at about **203 kPa, roughly 1.0 bar gauge**. Result: wastegate duty 0 %, spring pressure only. A stored P0299, P0245 or P0246 does the same.

> **Correction.** The first answer said it needed a load or throttle signal above 70 %. It arms on 1.4 × barometric.

**To raise the margin from 20 to 30 kPa**, change `1400` to `1E00` at 67378 (9 values), 6738C (9 values) and 67212. Raising 3608E moves the limit up with it, so the margin may not need changing. Stay at or under 30 kPa and keep the cut working: it is what saves the engine if the wastegate sticks. If the MAP sensor tops out below the new limit, the cut can never trigger.

## Boost cut 2: soft reduction (no fault code)

While high-load enrichment is active, boost falls gradually to as low as **70 %** of target and recovers slowly, if either:
- spark drops below the map at **359B5**, or
- requested AFR is richer than 10.2 (20CE0).

Stock spark is already below 359B5 near 175 % load from 3500 rpm up, so a tuned car can trigger it **without knocking**. To soften it, change **359B0** from `2CCC` (70 %) to `3333` (80 %). Leave 359B5 and the 10.2 limit alone.

## Which one do you have?

| Symptom | Cause |
|---|---|
| Sudden loss of boost and a code | Cut 1 |
| Boost fades, no code | Cut 2, or just the target falling with heat or rpm |
| Boost lost between gears on the manual | Neither. See [PEDAL_AND_SPOOL.md](PEDAL_AND_SPOOL.md). |
