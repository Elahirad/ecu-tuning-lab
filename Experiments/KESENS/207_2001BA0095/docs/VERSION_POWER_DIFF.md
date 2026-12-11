# B30083 → BA0095: power-relevant calibration changes

Both builds also cap gears 1 and 2 at 62.5 % torque (0x2B2EC). That is not a version change, so it is not listed here; see [GEAR_TORQUE_CAP.md](GEAR_TORQUE_CAP.md).


The diff contains 397 calibration objects (../re tools and setup/out/cal_diff.txt). About 330 of them are diagnostics: DTC tables, CAN, and monitoring.
Each remaining object was traced from its user function to its output RAM variable.

Rating: **−** costs power or response, **+** gives power, **0** neutral (model or diagnostic).

## 1. Clear limitations

| Item | Address (new) | Old → New | Effect | Rating |
|---|---|---|---|---|
| Rev limiter: start window | 0x2D1E8 | 200 → 800 (50 → 200 rpm) | The governor starts pulling torque 200 rpm before n_max | − |
| Rev limiter: gain | 0x2D20C | 255 → 116 | Soft limiter, which loses the top ~200 rpm of full torque | − |
| Rev limiter: hard-cut margin | 0x22602 | 200 → 1200 | The hard fuel cut now sits 300 rpm above n_max | 0 (safety net) |
| n_max gear 0 (v < 2 km/h) | 0x2D270[0] | 6400 → 6300 rpm | 100 rpm less at standstill | − (small) |
| Component-protection lambda | 0x29C46 | 134 cells, all richer: 128 → 95…126 (λ 1.0 → 0.74…0.98, and × 1.2 enrichment at the hot end, down to about λ 0.69) | High load/rpm goes much richer than best-power λ (~0.86). Costs a few % of torque and fuel. | − |
| … its enable curve | 0x29B3A | 6144/8704 → 43776/44032 | Enrichment multiplier at the hot end | − |
| … extra values | 0x29D32, 0x29D34 | 50176 → 44032, 0 → 150 | Arms at a lower modelled exhaust temperature, after a delay (0x80094E7A). B30083 had the protection too, but later. | − |
| ESP torque intervention | 0x2D85C | 0 → 1 | The ECU now obeys ESP/ASR torque-cut requests over CAN (see ESP_TC.md) | − (only while TC is active) |
| Load-shock (tip-in) filter | 0x2B868 / 0x2B8C8 | Gears 1–3 slower | Softer, delayed pedal response in low gears (see PEDAL_RESPONSE.md) | − (response, not peak power) |

## 2. Changes that do NOT limit power

| Item | Address | Change | Meaning | Rating |
|---|---|---|---|---|
| Optimum angle, torque model | 0x2B1A8 | 10 cells raised | **Not the spark map**: the real one, 0x2E018, is identical in both builds, so BA0095 has no extra advance | 0 |
| Minimum ignition angle | 0x2E180 | 50 cells raised (e.g. −24 → 0, −6 → 20) | Torque cuts by ignition retard cannot go as far. Less retard means more air/fuel intervention and less heat. | 0 / + |
| Curve 0x2E130 | 0x2E130 | One cell 4 → 2 | Small ignition-path curve (0x800A7830) | 0 |
| Friction/loss torque | 0x2CC30, KF 0x2CA78 data, KF 0x2CC92 data | Losses higher in the warm-up range of 0x2CC30. KF 0x2CA78 has a few cells 13 → 15. KF 0x2CC92 is lower (1638 → 936…). | Loss model (D0000190 → D0000EB0). It is added to the driver's request, so it changes pedal feel, not the max torque. | 0 |
| KL 0x25B1E | 0x25B1E | Tail 512 → 576, 555/597 → 683 | rpm-dependent curve (0x80066B98), not in the torque path | 0 |
| Temperature-sensor characteristic | 0x28F48 (+0x28F46 10240 → 10650) | Completely different curve shape | New sensor linearization (hardware part change). It feeds an intake-temperature model (0x8008C5B0). | 0 |
| Cruise-control speed window | 0x28A2E, 0x28A36, 0x28B46/48 | 20480 → 19200, 5120 → 4864 (scaled 1/128 km/h: 160 → 150, 40 → 38 km/h) | 0x80088A16 cruise state machine | 0 |
| Fault-reaction speed flags | 0x2D095–0x2D098 | 120/128 → 255 | Speed thresholds on D0001EAF are never reached, so these reaction flags (D00001A2 bits 4–7) are disabled | + (fewer reactions) |
| Adaptation enable window | 0x2A5EA, 0x2A5F9, 0x2A60F | 59 → 200, 720 → 1360 rpm, 17 → 28 | Enable window for a fuel adaptation/check (0x8009886E) is narrower | 0 |
| Gear-indexed table | 0x2271A | 133/251 → 184/246 | Index-0 slot of a gear table (0x80053C44); not reachable for gear ≥ 2 | 0 |
| Others | 0x22F29, 0x23xxx, 0x24Axx–0x24Dxx, 0x26xxx, 0x277xx, 0x27Bxx, 0x20278 | — | Monitoring and diagnostic modules (0x80057C72, 0x8006xxxx, 0x8007F06A, 0x80083D5C, 0x80048E9A) | 0 |

## 3. Unchanged

- Pedal maps 0x2BD92…0x2C392.
- Main torque limits D0000FA2 (Vmax, 205 km/h, effectively disabled) and FC2.
- Dwell 0x2DD1A.
- The spark map 0x2E018 and the rest of the ignition base.

## Summary

BA0095 is a **drivability / protection update**, not a detune of peak power. What costs power:

1. **Soft rev limiter**: torque starts dropping ~200 rpm before n_max.
2. **Component-protection enrichment** at high load/rpm starts earlier and goes richer (λ down to about 0.69).
3. **ESP torque intervention** is enabled.
4. **Slower tip-in** in gears 1–3.
5. n_max at standstill is 100 rpm lower.

Small gain: the higher minimum angle.

## Restoring B30083 behaviour on BA0095

| Address | Restore to |
|---|---|
| 0x2D1E8 | 200 |
| 0x2D20C | 255 |
| 0x22602 | 200 |
| 0x2D270[0] | 25600 |
| 0x29C46 | old map (block 0x29C12 of B30083) |
| 0x29B3A | 6144/…/8704 |
| 0x29D32 | 50176 |
| 0x29D34 | 0 |
| 0x2D85C | 0 (optional) |
| 0x2B868 / 0x2B8C8 | gears 1–3 from B30083 |

Keep the new minimum-angle values. Then run `checksum.py --fix`.

**Warning:** removing the enrichment brings back the risk of overheating the exhaust valves and catalyst (or manifold) under sustained full load.
