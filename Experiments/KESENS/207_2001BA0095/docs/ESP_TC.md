# ESP / traction control (ASR, MSR): KESENS_207_2001BA0095

## Summary

- The ECU has **no traction-control logic of its own**: no wheel-slip computation was found.
  - Slip detection runs in the ESP module, which sends torque-intervention requests over CAN.
  - The ECU obeys those requests in its torque coordinators.
- **New in BA0095:** the ESP-intervention enable flag **0x2D85C changed from 0 (B30083) to 1**.
  - In the old build the ESP could only brake wheels; its engine-torque requests were ignored.
  - In BA0095 the ESP can also pull engine torque.

## Chain

```
CAN Rx driver → raw signals D00008C0/08C2/0946/094C …
  → 0x8005A294 signal decode (factor/offset from cal 0x240A2 block, per-variant enable bytes 0x262xx–0x266xx)
       D0001537 bit2 = ASR fast active   (raw D00008C2, enable 0x26311 = 1)
       D0001537 bit1 = ASR slow active   (raw D00008C0, enable 0x2630B = 1)
       D0001537 bit0 = external WARNING-LAMP REQUEST from another ECU over CAN (raw D00008FE, enable 0x2643E = 1).
                       Diagnostic 0x80080DEE latches it into D000209E, but only while the engine is running
                       (D00022BB bit2, debounced 0x2786C = 3) and the fault-path status for 0x800B allows it.
                       It then sets bit2 of the lamp-request mask D0002C28 (via 0x800B909E).
                       0x800B9110: any bit in D0002C28 sets lamp state D000126C = 0xFF (steady on);
                       D0002C29 means blink (0x0A); none means off (0). This is most likely the MIL / engine warning light.
                       bit0 = 0 → this request is cleared and the ECU's own faults decide the lamp. No effect on torque.
       D000155A      = ASR fast torque  (raw D000094C, enable 0x26617; + loss torque EB8)
       D0001558      = ASR slow torque  (raw D0000946, enable 0x26605)
       D0001561      = MSR torque raise (enables 0x26693 / 0x26699 = 0 → MSR NOT USED)
       D0001538 bit0 = MSR active       (all enable bytes 0 → never set)
  → 0x8005C600 ESP interface (cal block 0x2317A), active only if D00022BE bit7 = (0x2D85C ≠ 0)
       D000038C = ASR fast limit = 155A·65535/255   else 0x2317E (= 0xFFFF, no limit)
       D000038A = ASR slow limit = 1558·65535/255   else 0x2317E
       D000038E = MSR raise (0 here)
       On request end, CAN timeout or invalid (D000152B bit6): limits ramp back to 0xFFFF
       with step 0x23180 = 6 (0x80051CDE); debounce timers 0x23182 = 50, 0x23184, 0x23186.
  → torque coordinators
       0x8009C4E6: E16/E14 = max(MSR, min(driver E62, 038C, rev-limiter EEC, FA2, FC2, 11F6))
       0x8009DC6A: E7C (fast / ignition path) = min(03A2, 038C[, 02CC]);
                   air-path chain uses 038A, max with 038E/03A6
```

- The fast ASR request acts on the ignition / injection path (instant, harsh).
- The slow ASR request acts on the throttle / air path.

## Calibration

| Address | Value | Meaning |
|---------|-------|---------|
| 0x2D85C | 1 (old 0) | Master enable: obey ESP torque requests (→ D00022BE bit7, read only by 0x8005C600) |
| 0x2317A | 0x01 | Interface option bits (bit0 timeout-fault debounce; bits1–3 off) |
| 0x2317E | 0xFFFF | "No intervention" value |
| 0x23180 | 6 | Ramp-out step after intervention |
| 0x23182 / 84 / 86 | 50 / 1 / … | Debounce timers |
| 0x26311, 0x2630B, 0x2643E, 0x26605, 0x26617 | ≠ 0 | CAN signal variant enables (used ASR signals) |
| 0x26693, 0x26699 | 0 | MSR signals disabled |

No other ESP-related calibration or code changed between the builds. 0x8005C600 differs only by RAM relocation.

## Options

- **Return to the old behaviour** (ESP brakes only, no engine cut): set 0x2D85C = 0, then fix the checksum.
  - This is what B30083 shipped with, so it is known to run.
  - Trade-off: traction and stability control lose their most effective tool on a FWD car on low grip. The ESP has to brake the spinning wheel alone.
  - It is untested whether the ESP module logs a fault when the engine ignores its requests. B30083 implies probably not.
- **Partial:** keep the slow (air) path and drop only the fast (ignition) cut. This needs a code patch, or clearing enable 0x26311 (fast-active flag).
  - Clearing 0x26311 is a variant byte. Verify on the car before relying on it.
- The driver's ESP-OFF button acts inside the ESP module, by stopping its requests. The ECU only follows them.

## Tooling note

- Capstone mis-decodes `st.t` and always shows the bit value as #1.
- annotate.py and tcdis.py now take the value from instruction bit 11.
- The earlier rev-limiter conclusions did not depend on `st.t` values.
