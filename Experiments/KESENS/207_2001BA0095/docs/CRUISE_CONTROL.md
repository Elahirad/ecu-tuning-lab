# Cruise control maximum

Block 0x28A02, code 0x80088A16–0x80089CF6. The car's 150 km/h maximum matches the file.

| Address | What it does | Stock | 180 km/h |
|---|---|---|---|
| 0x28A2E | Highest speed at which cruise will switch on | 150 km/h (19200) | 23040 |
| 0x28A32 | Maximum set speed | 150 (19200) | 23040 |
| 0x28B46 | Second cap on the set speed | 150 (19201) | 23040 |

Raw = km/h × 128. **Change all three**: the lower of the two set-speed caps wins. Then fix the checksum. In B30083 only 0x28A2E differs: it was 160.

- **Stay at or below 180.** The cruise tables run to 180 km/h where it matters.
- Cruise cancels 10 km/h above the maximum set speed, so that moves from 160 to 190.
- If it still stops at 150 after flashing, the instrument cluster or the cruise buttons may have their own limit.

The block at 0x26014 that the mappack calls "Cruise Control" is something else.
