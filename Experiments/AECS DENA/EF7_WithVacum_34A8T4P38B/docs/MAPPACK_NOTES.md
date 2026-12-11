# Mappack: what to trust

The mappack has 73 maps. 64 are read directly by the code, 5 more through a pointer table, 4 not at all. That confirms **addresses, not names**. Full list: `re tools and setup/out/mappack_xref.csv`.

| Mappack name | Address | What it really is |
|---|---|---|
| Wastegate Duty Cycle 1–6 | 29DDC, 2C324… | Probably volumetric efficiency: the first is read by the air model and all six share its layout. 2–6 are picked from a pointer list at 0x10626C. |
| Boost Limiter (Linear) | 36286 | Wastegate base duty |
| Boost 1 / Boost 2 (Wastegate) | 3608E / 361CE | Boost target / maximum pressure ratio |
| Spark Advance (Minimum) | 359B5 | Spark level that reduces boost |
| Spark Advance (Minimum) | 3C3EB, 3D746 | The two *base* spark maps |
| Spark Advance (Optimum) | 3C67E | Torque-model reference; does not move the spark |
| Speed Limiter 1, 2 | 2C0DC, 2C1FE | Gains, probably cam timing. The real speed cut is 22E9C. |
| Pedal 1, Pedal 2 | 3B600, 3B6AE | Cranking AFR |
| AFR @ Open Loop | 3BF5F | High-load lambda, **the** full-load fuel map |
| AFR @ PE, Open Loop, normal driving | 3EBC8, 3EE0E, 3E97A | **Never read. Do not tune.** |
| Full Load 2 | 24681 | Never read |
| Base Boost Limiter 1, 2 | 30870, 30894 | Maximum torque by rpm |
| DTC Code | 6500C | Shifted by 4 bytes; the table starts at 65008. See [FAULT_CODES.md](FAULT_CODES.md). |

The "Engine Speed Governor" entries (36F18–36F4A) carry long descriptions and match the code well.
