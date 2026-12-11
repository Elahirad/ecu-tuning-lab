# Vehicle-speed limiter (Vmax): KESENS_207_2001BA0095

Cruise control is separate: see [CRUISE_CONTROL.md](CRUISE_CONTROL.md).


## Vehicle speed

- The vehicle-speed variable is **D0000C88**. Its scale is 1/128 km/h per bit.
  - Derivation: the gear-detection band thresholds at 0x22AD8 (code 0x800554E8, ratio = nmot·4096 / v) give 3rd/4th ≈ 122 counts per km/h. This matches the Bosch standard of 128 counts per km/h.
- 0x230A8 = 41940 (327.7 km/h) is only a signal clamp.

## Vmax controller: 0x800A6C3E (cal block 0x2DB2E), output torque cap D0000FA2

- D0000FA2 is min'ed into both torque coordinators: 0x8009C4E6 and 0x8009DC6A (the latter gated by 0x2BBF0 bit0).
- Predicted speed: `FA0 = v + (dv/dt from D00001C2) · 0x2DB42`, with 0x2DB42 = 26 (lead term).
- Control error: `F9E = 0x2DB48 − FA0`.

| Address | Raw | km/h | Role |
|---------|-----|------|------|
| 0x2DB48 | 26240 | **205.0** | Vmax setpoint |
| 0x2DB4C | 25856 | 202.0 | Activate (D0001407 bit0) |
| 0x2DB44 | 24960 | 195.0 | Deactivate |
| 0x2DB46 | 25600 | 200.0 | PI integration enabled above this |
| 0x2DB4A | 128 | | P gain |
| 0x2DB4F | 26 | | I gain (×0x290) |
| 0x2DB2F | | | Integrator preset map (load × acceleration) |
| **0x2DB35** | **255** | | **Gate:** acts only if engine speed D00017DF (rpm/40) ≥ this, i.e. ≥ 10200 rpm |

- Output: `FA2 = E7E/2 + I + P`. When inactive, FA2 = 0x2D258 << 8, i.e. no limit.
- **Because of 0x2DB35 = 255, the controller is effectively disabled.** D00017DF is engine speed in 40 rpm steps, so 255 means at least 10200 rpm, which this engine never reaches. To arm the limiter, set 0x2DB35 to a low rpm/40 value, e.g. 25 (1000 rpm).
- The block is identical in B30083 and BA0095.

## Not found

- No driver-set speed limiter (LVV).
  - D0000C88 is read by about 20 functions. Apart from the Vmax controller, they are cruise control, gear detection, diagnostics enable conditions, fan / AC, idle and standstill logic.
  - The mappack's "Cruise Control" map 0x26014 sits in 0x80068858 on rpm / load axes. It is mislabelled: the real cruise block is 0x28A02.
- 0x8005C8A6 is another CAN torque interface: limit D00003A2, raise D00003A6.
  - It is active with D00022F1 bit7 / D00022ED bit3 / D00022BB bit0. It looks like a gearbox / other-ECU interface, not a speed limiter.

## Editing

- To arm a top speed: set 0x2DB35 to 0.
  - Set 0x2DB48 to the target, and 0x2DB4C / 0x2DB44 / 0x2DB46 to about −3 / −10 / −5 km/h below it, all × 128.
- To leave it disabled: nothing to do. It already is.
