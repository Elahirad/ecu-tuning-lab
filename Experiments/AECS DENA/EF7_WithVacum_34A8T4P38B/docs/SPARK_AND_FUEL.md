# Spark and fuel

## Spark (s8; degrees = raw × 0.5 + 10, inferred)

| Address | Table | Size | Notes |
|---|---|---|---|
| **3C3EB** | **Base A** | 20 × 19, load × rpm | Main map, good fuel |
| **3D746** | **Base B** | 20 × 19 | More retarded. Blended in by knock learning (40004528). |
| 3C67E | Optimum | 20 × 19 | Torque model only. **Editing it does not move the spark**; it changes the torque the ECU thinks it makes. |
| 3CA43 | Coolant correction | 20 × 15 | |
| 3C8DC / 3C7FD | Charge-temperature correction / idle | 20 × 11 | Knock protection |
| 3C56A, 3C5F4 | Cranking | 9 × 15 | |
| 3CBF3 | Added in power enrichment | 20 × 19 | All zero |
| 3D8EA | Coil dwell | 20 × 17 | Units not confirmed |
| 359B5 | Spark level that reduces boost | 20 × 19 | See [BOOST.md](BOOST.md). The mappack calls it "Spark Advance (Minimum)". |

**Edit A and B together**, and keep B at or below A: it is the safety net.

## Fuel

| Address | Table | Size | Scale and stock |
|---|---|---|---|
| **3BF5F** | **High-load lambda** | 15 × 20 | ÷ 128; 1.00 down to 0.66. **This is the full-load fuel map.** |
| 3BDE3 | Weight for spark-retard enrichment | 15 × 20 | ÷ 128 |
| 3B75F | Base open-loop AFR | 24 × 17 | ÷ 8; flat 14.6 |
| 246BC | Power enrichment AFR | 9 × 9 | Flat 14.6, and its threshold (24651 = 240) is never reached |
| 20CE0 | Richest AFR allowed | 5 × 6 | ÷ 2048; 10.2 |
| 3B600, 3B6AE | Cranking AFR | 17 × 5 | ÷ 2048 |
| 20A92 | Hot engine, above 124 °C | 17 | ÷ 2048; 14.6 to 11.1 |
| 28EF8, 28C4A | VE-type air model | 19 × 17 | probably ÷ 32768 |
| 241AC | Injector flow by pressure | 17 | Change for other injectors |
| 24010 | Injector dead time | 11 × 17 | Pressure × battery voltage |

High-load enrichment starts when the **modelled** exhaust temperature passes a threshold, and can be delayed:

| Address | Automatic | Manual |
|---|---|---|
| 3C0D6 | 740 °C | 740 °C |
| 3C0DC | 652 °C | 632 °C |

(raw ÷ 16; scale inferred.) Raising these removes protection.

## Limits to respect

More boost, more spark or leaner fuel all raise exhaust temperature and knock. Use a wideband and knock monitoring, and change one thing at a time.
