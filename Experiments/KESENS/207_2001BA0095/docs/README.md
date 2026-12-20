# KESENS 207: what we know

| Document | Answers |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Which chip, memory map, checksum, how tables are stored |
| [BOOTLOADER.md](BOOTLOADER.md) | The boot-block flash loader: erase/program primitives and its own seed/key |
| [SECURITY_ACCESS.md](SECURITY_ACCESS.md) | The UDS 0x27 seed/key: TEA-family cipher, the 128-bit key, how to use it |
| [REV_LIMITER.md](REV_LIMITER.md) | Hard and soft rev limiter, launch limiter, limp-home cap |
| [PEDAL_RESPONSE.md](PEDAL_RESPONSE.md) | Why the pedal feels like rubber, and how to sharpen it |
| [GEAR_TORQUE_CAP.md](GEAR_TORQUE_CAP.md) | 1st and 2nd gear are capped at 62.5 % torque |
| [IGNITION_AND_DWELL.md](IGNITION_AND_DWELL.md) | The real spark map, coil dwell, spark cut |
| [SPEED_LIMITER.md](SPEED_LIMITER.md) | The 205 km/h limiter, which is switched off |
| [CRUISE_CONTROL.md](CRUISE_CONTROL.md) | Raising the 150 km/h cruise maximum |
| [ESP_TC.md](ESP_TC.md) | What the ESP can ask of the engine, and the one switch for it |
| [NO_O2.md](NO_O2.md) | What the NO_O2 file changed; the rear sensor and catalyst |
| [VERSION_POWER_DIFF.md](VERSION_POWER_DIFF.md) | What 2001BA0095 took away compared with 2001B30083 |
| [CORRECTIONS.md](CORRECTIONS.md) | Things we first got wrong |
| [TABLES.md](TABLES.md) / [all_tables.csv](all_tables.csv) | Every named table and setting / all 611 tables, with both builds' addresses |

Addresses are file offsets in **2001BA0095** unless it says otherwise. Code addresses are 0x80000000 + offset. 16-bit values are little-endian. **Nothing has been tested on a car**, except that the car confirms the 150 km/h cruise maximum.

## The short version

- Bosch ME17.8.8 on an Infineon TC1728 (TriCore), for the Peugeot 207 1.6 16V (TU5JP4).
- **The checksum is not a single CRC.** At every start the ECU checks only the headers, one small calibration block and a program/calibration pairing key. The whole-calibration CRC is checked only when a tester asks, which is why both stock dumps fail it and still run. While running, the program checks its own checksum code. See [ARCHITECTURE.md](ARCHITECTURE.md#checksum-three-layers-and-only-the-first-runs-at-every-start).
- BA0095 is softer, not a peak-power detune: soft rev limiter, richer and earlier exhaust-protection fuelling, slower 1st–3rd gear pedal, ESP torque cuts obeyed.
- 1st and 2nd gear get only 62.5 % torque, in both builds.
- No launch control, no anti-lag. Below 2 km/h the gear-0 rev limit can stand in as a launch limiter.
- The rear O2 sensor never trims fuel and never limits power.

## Still open

- The ERCOSek task table is not decoded, so every time in ms assumes a 10 ms task.
- The hard fuel cut was traced to "torque 0", not all the way to the injector drivers.
- Most of the 611 tables have no name. Fault classes other than 0 are not decoded.
