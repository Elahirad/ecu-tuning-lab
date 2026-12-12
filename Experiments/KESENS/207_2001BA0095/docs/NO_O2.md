# NO_O2_KESENS_207_2001BA0095.bin compared with KESENS_207_2001BA0095.bin

## What was changed

Only 15 bytes differ. All of them are in the **fault-class table 0x20B8C**: one byte per fault path, where 0 means "no class".

The calibration CRC was not recomputed. The 0x20000–0x3FEFF range checks as BAD, as it does in the original BA0095 dump. The ECU checks that range only when a tester asks, not at start ([ARCHITECTURE.md](ARCHITECTURE.md#checksum-three-layers-and-only-the-first-runs-at-every-start)).

The P-code for each path comes from table 0x21D14 (u16 per path).

| Path | DTC | Meaning | Class old → new |
|-----:|-----|---------|-----------------|
| 23 | P0420 | Catalyst efficiency below threshold | 03 → 00 |
| 150–153 | P0138 / P0137 / P0140 / P0136 | Downstream O2 sensor high / low / no activity / circuit | 03 → 00 |
| 99–102 | P0038 / P0037 / P0036 / P0054 | Downstream O2 heater | 03 → 00 |
| 181, 182 | P0171 / P0172 | Fuel trim too lean / too rich | 0B → 00 |
| 189, 190 | P2187 / P2188 | Fuel trim lean / rich at idle | 0B → 00 |
| 80 | P2178 | Fuel trim too rich off idle | 0B → 00 |
| 10 | U0140 | Lost communication with body control module (BSI) | 03 → 00 |

## What class 0 does

- **0x800C4F5E (fault-memory entry) returns immediately for class 0.**
  - The fault is never stored.
  - No freeze frame and no warning lamp.
  - Scan tools do not see it.
  - The other class users (0x800BADCE lamp attributes, readout service 0x800B3346...) also skip class 0.
- **0x800BBD0A, the central report routine (387 callers), does not look at the class.**
  - Every monitor still runs, debounces and writes the live fault status D000316A[path].
  - Functions that read the status through 0x800BBF52 still react.
- **Where those status reads are:** all of them sit inside the lambda / O2 subsystem.
  - 0x80077698: catalyst-monitor enable reads the P0420 status.
  - 0x8007809A: downstream sensor / rear trim reads the P0136/38 and P0036/38 statuses.
  - 0x8008FF50: heater control reads P0036/38.
  - 0x8009846C: fuel-trim adaptation reads P2178 / P0171 / P0172 / P2187 / P2188.
- **No power limitation:** a forward data-flow search from these functions to the torque limits finds nothing.
  - Targets searched: rev limiter EEC, Vmax FA2, caps FC2 / 11F6 / 038C / 03A2.
  - The only link is D0001104 → D0001200 (max of minimum-torque requests, 0x8009E930). That is a torque floor during the sensor test, not a limit.

## Downstream O2 sensor

- The downstream O2 sensor is still read, heated and monitored by the catalyst monitor and the sensor diagnostics. Nothing switches it off.
- Correction after the deeper trace below: there is **no rear trim**, so the rear sensor cannot bias the mixture or the fuel trims.
- Silencing the fuel-trim DTCs was therefore unnecessary for a catalyst delete. It only hides real mixture faults (vacuum leaks, injectors, front sensor).

## How the rear O2 sensor is really used (bypass analysis)

- Signals: rear voltage **D0000C26**, from 0x8008D8EA (PT1-filtered). Front voltage **D0000C28** is converted to lambda by curve 0x2A796 in the lambda controller.
- **There is no continuous rear trim.** The rear voltage only reaches diagnostics:
  - catalyst monitor 0x800745A6 family (P0420);
  - rear-sensor monitor 0x8007809A;
  - electrical monitors 0x80079A7C / 0x80079EE2 (P0136–P0140);
  - heater diagnosis 0x80073448 / 0x8007375C (P0036–P0038, P0054).
- Effects on running are limited to intrusive tests. Lambda target override D0000D20 (0x80095914) uses:
  - D00009C4 while the catalyst monitor is active (D0001707 bit4);
  - D0001106 during the rear-sensor test (D000172C bit1);
  - a minimum-torque request D0001104;
  - otherwise λ = 1.0.
- Variant switches (block 0x2D85C, read by 0x800A4502 / 0x800A4E44 / 0x800A5442):

| Address | Value | Bit | Gates |
|---------|-------|-----|-------|
| 0x2D868 | 3 | bit0 | D0002304 bit6 = catalyst monitor (also D00022BE bit6) |
| 0x2D86A | 1 | bit0 | D00022AD bit5 = rear-sensor monitor / test 0x8007809A |
| 0x2D883 | 3 | bit1 | D00022E5 bit6 = **lambda sensing as a whole**: with it cleared the FRONT voltage is forced to 0xCD (open loop). **Do not touch.** |

### Recommended "cat delete" calibration

1. 0x2D868: 3 → 2. The catalyst monitor no longer runs: no lambda modulation, no P0420 evaluation.
2. 0x2D86A: 1 → 0. The rear-sensor monitor / intrusive test no longer runs.
3. Keep class 0 for P0420, P0136–P0140 and P0036–P0038 / P0054. The heater and electrical monitors still run if the sensor is unplugged.
4. Restore the fuel-trim classes (P0171 / P0172 / P2178 / P2187 / P2188 → 0x0B) and U0140 (→ 0x03).
   - With no rear trim, removing the catalyst cannot affect the fuel trims.
5. Recompute the checksum.
   - Side effect: catalyst readiness stays "not complete".
