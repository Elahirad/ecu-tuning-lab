# Rev limiter, launch and top speed

Two separate systems: a **soft limit that reduces torque** first, and a **hard fuel cut** behind it. The soft one works on *predicted* rpm, so it acts a little before the number below.

## Stock values (u16, raw = rpm × 8)

| Address | What it does | Automatic | Manual |
|---|---|---|---|
| **36F14** | Soft limit, torque | 5600 | **5550** |
| **371EC** | Soft limit, sustained | 5600 | 5600 |
| 36F16 / 36F1E | Neutral soft limit, start / long term | 5000 | 5400 |
| **22E98** | **Hard fuel cut** | 5800 | 5800 |
| **22E9A** | Fuel returns | 5650 | 5650 |
| 22EA6 / 22EA4 | Standstill fuel cut / returns (below ~2 km/h) | 5300 / 5250 | 5800 / 5450 |
| 22EA0 | Fuel cut after a fault | 4000 | 4000 |
| 371EE | Torque limit when a temperature passes 140 °C (clears at 130) | 4000 | 4000 |
| 371F0 | Torque limit after a sensor fault | 3000 | 3000 |
| 647B6 | External limit, probably the gearbox | 6300 | 6300 |
| 371EA | Soft limit hysteresis | 300 | 300 |
| 36F24 | Speed above which the in-gear limit applies | 15 km/h | 15 km/h |

Leave 22EA0, 371EE and 371F0 alone: they are the protection for faults and overheating. Spark map rows end at 6200 rpm, so the ECU has no spark data above that.

Code: hard cut 0xB3272, standstill cut 0xB2C94, soft governor 0xF9Cxx–0xFA3xx.

## Recipes

**Raise the limit:** move 36F14, 371EC, 22E98 and 22E9A together, with the hard cut about 200 rpm above the soft limit.

**Harsh fuel cut:** get the soft limit out of the way and widen the gap.

| Address | Set to |
|---|---|
| 36F14, 371EC, 36F16, 36F1E | 6500 (`CB20`) |
| 22E98 | 5800 (unchanged) |
| 22E9A | 5500 (`ABE0`) for a big slow bounce, 5750 (`B3B0`) for a fast stutter |

With the soft limits raised, only the fuel cut protects the engine.

**Flat-foot shift:** 22E98 = 5800, 22E9A = 5700, 36F14 and 371EC = 6000. The fuel cut now comes first, so the throttle stays open and air keeps moving through the turbo. It is *not* a clutch-triggered cut: that would need a code patch.

**Launch:** 22EA6 = 3500 (`6D60`), 22EA4 = 3300 (`6720`). Works only below about 2 km/h. It also limits revving in neutral while parked, and **if the speed sensor fails and reads zero it caps the engine while driving.** Little boost builds at a standstill.

All four are one-click in the editor under Quick changes.

## Spark cut

**There is no spark-cut limiter.** The ECU can switch ignition off (0xEE6D8) for faults and sync problems, but none of those checks uses rpm, so no calibration value turns it into one. A patch could hook 0x137C44, an empty check that always returns 0 and is called only by the ignition routine. Not bench-tested; what happens to a coil that is switched off while charging is unknown.

Fuel cut is also **kinder to the turbo**. During a fuel cut the exhaust is mostly cool air. During a spark cut unburnt fuel burns in the manifold and turbine. Spark cut holds boost better, at the cost of heat and the catalyst.

## Top speed

> **Correction.** Earlier answers said no working vehicle-speed limiter was found. There is one; it is switched off.

The hard-cut routine 0xB3272 also compares vehicle speed (400054F4) and sets the same fuel-cut flag (40003C82).

| Address | What it does | Stock (both builds) |
|---|---|---|
| **22E9C** | Fuel cut above this speed | 65535 = 512 km/h, i.e. **off** |
| 22E9E | Fuel returns below this speed | 32000 = 250 km/h |

To use it, set 22E9C to the limit and 22E9E a few km/h lower, both raw = km/h × 128. It is a fuel cut, so it will be abrupt. In the editor both are under Cruise & vehicle speed.

The mappack's "Speed Limiter 1/2" (2C0DA, 2C1FC) are something else, probably cam-timing gains.
