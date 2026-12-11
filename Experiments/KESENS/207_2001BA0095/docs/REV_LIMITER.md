# Rev limiter: 2001B30083 (old) vs 2001BA0095 (new)

## How the two builds were compared
The application was rebuilt between the two versions. Code moved by up to about 0x340 bytes,
calibration objects moved by about 0x34, and **RAM variables moved too**: engine speed is
`0xD0000B18` in the old build and `0xD0000B1E` in the new one. A plain byte diff is therefore useless.

1. `run_all.py` is run on both builds (`KBIN=..\KESENS_207_2001B30083.bin python run_all.py` → `out_B30083/`).
2. `fdiff.py` matches functions: 2,780 are identical and 27 changed.
3. `caldiff.py` pairs calibration addresses through the matched code and compares values:
   6,038 addresses paired, 397 changed (`../re tools and setup/out/cal_diff.txt`).
4. `fshow.py NEW [OLD]` shows a side-by-side diff of one function.

**The rev-limiter code is identical in both builds.** Only RAM relocations differ.
The change from a hard to a soft limiter is made **only in calibration**.

## The limiter: `0x800A03D2` (new) / `0x800A00A6` (old)
Init routine: `0x800A03AC`. Calibration block pointer: `[a9]#0x3F4` → `0x8002D1E4`.

```
n_max_target (EE6) = TAB_NMAX[selector]        selector = 0xD000149E (same byte that picks the pedal map)
n_max (EEE)  = ramp toward target, step  C_RAMP (2D1E6)  and  min(..., other limits, Cutoff[0] 2D25A)
err  (EE2)   = n_max - nmot          (nmot = 0xD0000B1E, 0.25 rpm/bit)

if err > C_WINDOW (2D1E8):           far below limit -> limiter off, output = 0xFE00 (no limitation)
else:                                 inside window   -> PI governor (lib 0x800B89BC),
                                                         gain C_GAIN (2D20C) -> output EEA/EEC
hard cut: if nmot > n_max + C_HARD (22602)  -> flag 0xD00022C7.5 -> EEC = 0
```

`0xD0000EEC` is applied as a `min()` cap on the torque/air-charge request chain
(`0x8009C4E6`, `0x8009DC6A`). **0 means a complete torque (fuel) cut; 0xFE00 means no
intervention.**

## Calibration changes

| Item | New addr | Old addr | Old | New | Meaning |
|---|---|---|---|---|---|
| **C_HARD** hard-cut margin above n_max | `0x22602` | `0x22602` | 200 (=50 rpm) | **1200 (=300 rpm)** | hard cut now only a backup |
| **C_WINDOW** governor activation window | `0x2D1E8` | `0x2D1B4` | 200 (=50 rpm) | **800 (=200 rpm)** | soft regulation starts 200 rpm before the limit |
| **C_GAIN** governor gain (byte, ×32) | `0x2D20C` | `0x2D1D8` | 255 | **116** | gentler, smoother regulation |
| TAB_NMAX[0] | `0x2D270` | `0x2D23C` | 25600 (6400 rpm) | **25200 (6300 rpm)** | limit for selector 0 |
| TAB_NMAX[1..] | `0x2D272..` | | 25600 ×7, 24800, 4800 | unchanged | 6400 rpm, 6200 rpm, 1200 rpm |
| C_RAMP | `0x2D1E6` | `0x2D1B2` | 60 | 60 | |
| per-selector err threshold | `0x2D1EA` (8×u16) | `0x2D1B6` | 1000,800,600,400,400,200,200,800 | unchanged | |
| torque-factor ceiling | `0x2D258` (byte <<8) | `0x2D224` | 254 | unchanged | |

### Interpretation
* **Old (hard limiter):** the PI governor engaged only 50 rpm below n_max with maximum gain, and
  the hard cut fired just 50 rpm above n_max. In practice that gives an on/off fuel cut
  ("bouncing" limiter).
* **New (soft limiter):** the governor engages 200 rpm early with about 45% of the gain and
  reduces torque smoothly. The hard torque cut stays only as a safety net 300 rpm above
  n_max. The limit for selector 0 was also lowered by 100 rpm.

### To reproduce a hard limiter in the new file
Restore `0x22602=200`, `0x2D1E8=200`, `0x2D20C=255`. Then recompute the checksum with
`checksum.py --fix`.

## Other changes found (see `../re tools and setup/out/cal_diff.txt`)
* **Lambda (component protection) `0x29C46`** (new) / `0x29C12` (old): many cells were richened
  from 128 (λ≈1.0, 1/128 scaling assumed) to 95–107 (λ≈0.74–0.84). Related changes:
  the curve at `0x29B3A` (4 points, values 6144/8704 → 43776/44032), `0x29D32` 50176→44032 (arms the
  enrichment at a lower modelled exhaust temperature; B30083 had it too, only later), and `0x29D34` 0→150 (used by `0x80094E7A`).
  The map's Y input `0xD00017DF` is engine speed (rpm/40), not a temperature (corrected; see 0x80086346).
* Large blocks of diagnostic (DTC) settings: `0x8006AB8A` (207 values), `0x8005D0E6`,
  `0x8005A294`, `0x80068DA8`.
* Torque-model optimum angle `0x2B1A8` (the mappack calls it Spark Advance, but it does not move the spark), Minimum Angle `0x2E180`, and the loss-torque block near `0x2C9F2`: single changes.

## Launch control / anti-lag (search result)

- There is no launch control and no anti-lag in the code. The TU5JP4 is naturally aspirated, so it has no boost path and no anti-lag logic at all.
- **Standstill rpm limit**:
  - Gear detection 0x800554E8 forces gear 0 when v < 0x29260 = 2.0 km/h (D00022F7 bit4, set by 0x8008FD72).
  - The nmax table 0x2D270 is indexed by gear: [6300, 6400×7, 6200, 1200] rpm.
  - So at standstill the limit is 6300 rpm; once moving it is 6400.
  - Setting nmax[0] (0x2D270, raw = rpm×4) to a launch rpm gives a calibration-only launch limiter. It releases as soon as the car passes 2 km/h. It also applies when revving at standstill.
- **Limp-home rpm cap** (not launch): 0x800A7BB2 → D0000FB8.
  - Pedal-dependent curve 0x22604: 0/10/40/50+ % pedal → 1216/1216/2816/3328 rpm. A second fault class uses a fixed 1680 rpm (0x22612).
  - Armed by fault-reaction flags (D000230F bit7 / D00022C4 bit6, set in 0x800A3612..36C0 from monitoring and fault states).
