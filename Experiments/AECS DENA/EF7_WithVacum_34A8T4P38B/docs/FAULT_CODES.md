# Fault codes

Table at **0x65008**: 534 records of 6 bytes.

| Bytes | Content |
|---|---|
| 0–1 | Flags (not decoded). 0 usually means switched off at the factory. |
| 2–3 | Code as a number: P0420 = `0420` |
| 4–5 | Not decoded |

Switching a fault off means zeroing flags and code. That hides it; the ECU's own fallback for that fault may still run.

## What the DeCAT files changed

Records 48 (P0420), 219 (P0037), 220 (P0038), 299 and 343 (both P0139), 451–453 (P0136, P0137, P0138).

**Probable mistake in both DeCAT files:** they also zero **0x65C8C and 0x65C8E**. These are not fault codes but two thresholds used at 0x88A20, probably temperatures. The mappack's "DTC Code" table is shifted 4 bytes and runs past the end, so they were likely wiped by accident. Restore them to `2300` and `1E00`, then fix the checksum.

`DeCAT_CS` has a corrected checksum (word `2BE4` at 0x7FF10). `DeCAT_NO_CS` does not.

The editor's "Hide catalyst and rear O2 codes" clears only the eight records, not the two thresholds.
