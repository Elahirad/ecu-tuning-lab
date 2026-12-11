# Pedal → torque response chain (KESENS_207_2001BA0095)

Every stage below runs in the same OS task as the rev limiter, in call order (list at 0x80051216…0x8005125E).
The task rate is assumed to be 10 ms. Each PT1 time constant is computed as τ = −10 ms / ln(1 − K/65536).

```
APP sensors ─► 0x8008E13A ─► pedal 0xD0000C62 ─► 0x8009E488 pedal map ─► 0xD0000EA8
                (no lag)        0..65535            (per gear)          torque request
   ─► 0x8009CB10 torque-request shaping:
        (a) "load-shock" PT1           coefficient 0xD0000E58 ← maps 0x2B868 / 0x2B8C8
        (b) anti-jerk 2nd-order shaper gains 0xD0000E5C / 0xD0000E20 ← maps 0x2B928 / 0x2B40A
   ─► 0x8009C4E6 / 0x8009DC6A torque coordination (rev-limiter min-cap) ─► 0x8009DB88 air/load ─► ETC
```

## 1. Pedal sensor stage: 0x8008E13A (cal block 0x29160)

- Adds no filtering in the drive path:
  - a ±2-count hysteresis (0x29166 = 2);
  - idle-stop / full-scale normalisation (0x2919D, 0x291A0..A2);
  - plausibility checks.
- One rising-only PT1 does exist here: C5E → C54, K = 0x29186 = 1638, τ ≈ 0.4 s.
  - It feeds only the learned pedal-zero / "pedal pressed" reference (D0002AE8 + offset 0x29162).
  - It is not in the torque path. **Leave it alone.**

## 2. Pedal characteristic: 0x8009E488

- Request = map(pedal axis 0x2C82C, 16 points × rpm axis 0x2C812, 12 points).
- Units: 32768 = 100 % of maximum torque. The 90–100 % pedal rows go to 110–120 %, which is headroom.
- Blend:

  `EA8 = 0x2C512·(256 − 2k)/256 + perGear·2k/256`, where `k = KL 0x2BD8C(D0001EAF)`.

  KL 0x2BD8C = {x: 0, 24 ; y: 128, 128}, so k is always 128. As a result:
  - **Map 0x2C512, which the mappack calls "Pedal Characteristic", gets 0 % weight and has no effect** for gears 0–6.
  - Gear 7 uses 0x2C692 directly. That map is identical to 0x2C512.
- Maps actually in use (indexed by the selector D000149E, which is the gear):

| Gear | Map | Character |
|------|-----|-----------|
| 0 (N) | 0x2BD92 | most aggressive at low pedal |
| 1 | 0x2BF12 | very lazy above 4000 rpm (8–30 % pedal → 1–25 % torque) |
| 2 | 0x2C092 | — |
| 3 | 0x2C212 | — |
| 4, 5, 6 | 0x2C392 | shared |

These maps are unchanged between B30083 and BA0095.

## 3. Load-shock PT1 (Lastschlag-style damping) in 0x8009CB10

- The filter is applied to the request E62 whenever the request moves away from the current torque:
  - E3E = PT1(E62);
  - E433E = PT1(E64).
- Coefficient:

  `E58 = (E66 ≥ E4E ? E54 : E56) · KL0x2B3FC(D00015D7) / 128`

  - KL 0x2B3FC is 128 everywhere, so the factor is 1.0.
  - E4E is a threshold from curve 0x2B994 or 0x2BFB0 (chosen by the sign of D00018BE).
  - So E54 is the traction-side slope and E56 is the slope near / below the threshold (lash zone).
- E54 = map **0x2B868**, E56 = map **0x2B8C8**: 8 gears × 6 rpm (800/1000/2200/3500/4500/6000 rpm), u16, K/65536 per 10 ms.

### Map 0x2B868 (E54)

| Gear | Values | τ |
|------|--------|---|
| N | 16384 | 35 ms |
| 1 | 936 … 1638 | 0.7 … 0.4 s ← BA0095 made this *softer* (was 1638 … 3277) |
| 2 | 728 … 2185 | ~0.9 … 0.3 s |
| 3 | 728 … 2521 | ~0.9 … 0.25 s |
| 4 | 1928 … 3277 | 0.34 … 0.2 s |
| 5 | 3277 … 4369 | 0.2 … 0.15 s |
| 6, 7 | 4283 … 6864 | ~0.1 s |

### Map 0x2B8C8 (E56)

| Gear | Values | Change in BA0095 |
|------|--------|------------------|
| N | 1514 … 2151 | — |
| 1 | 936 … 1638 | was 655 / 504 at the high-rpm end |
| 2 | 771 … 2185 | 3633 → 2048 |
| 3 | 728 … 2849 | 5294 → 2621 |
| 4 … 7 | 4283 … 6864 | — |

**This stage is the main source of the "rubber band" feel.** A 0.4–0.9 s lag in gears 1–3 is huge compared with a cable throttle, which responds in about 30–50 ms of manifold fill.

## 4. Anti-jerk 2nd-order shaper (also in 0x8009CB10)

- Structure:
  - two cascaded integrators (`sub_800B8984`: state += K·input) with feedback;
  - gain E5C ← map **0x2B928** (8 × 6). Gear N = 65535, which is fastest; gears 1–5 are about 1600–4400.
    It is reduced depending on pedal and rpm (D0001869 × D00017DF = rpm/40) through KF 0x2B84E and the per-gear factor at 0x2B3F4 (= 128).
  - Feedback / initial-step term E20 ← map **0x2B40A** (8 × 6). The integrator is pre-loaded with `req·E20 >> 17` when it engages.
  - Engage threshold: 0x2B39C = 1311.
- Its exact role is not fully decoded. It behaves like a driveline-oscillation (bucking) suppressor, so it is tuned per gear.

## 5. Other paths (not the normal drive path)

- 0x8008A5B0 PT1 (coefficient D0000EDC, "Throttle = F(Pedal)" block 0x28CE0): only active with the D0001CD3 bit-1 mode (emergency / limp). Ignore it.
- ETC position controller and air-path model: leave them as they are. They are safety-relevant and already fast.

## How to get a "mechanical throttle" feel

In order of effect:

1. **Load-shock PT1 maps 0x2B868 and 0x2B8C8.**
   - Moderate: set gears 1–3 to ≥ 6118 (τ ≈ 0.1 s), the same as stock gear 6.
   - Cable-like: set every cell to 16384 (τ 35 ms, the same as stock neutral).
   - Brutal: 32768 (14 ms) or 65535 (filter off).
2. **Anti-jerk gain map 0x2B928.**
   - Raise gears 1–7 toward 65535 (the neutral value).
   - Leave 0x2B40A as stock unless you test on the car.
3. **Pedal maps 0x2BF12 / 0x2C092 / 0x2C212 / 0x2C392.**
   - For a linear, cable-like response, copy the gear-0 map (0x2BD92) into all of them. The gear-0 map is already rpm-progressive the way a throttle plate is.
   - Or raise the 8–40 % pedal rows. Gear 1 above 4000 rpm is the laziest area.
   - **Do not edit 0x2C512.** It has no effect unless you also change the blend KL 0x2BD8C.
4. Fix the checksum afterwards: `python checksum.py in.bin out.bin --fix`.

**Trade-offs:**
- Removing the damping brings back driveline shunt ("kangaroo") on tip-in and tip-out, mostly in 1st and 2nd gear and on worn engine mounts.
- It also brings jerky low-speed traffic driving and more clutch and mount stress.
- Bosch made 1st gear *softer* in BA0095, probably for that reason.
- Change one stage at a time, starting with step 1 at the moderate level.
