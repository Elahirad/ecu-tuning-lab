# Things we first got wrong

The other documents already say the right thing. This list is for anyone who remembers the older version.

| We said | Actually |
|---|---|
| 0x2B1A8 is the spark map, so BA0095 has 1–4° more spark | It only feeds the torque model. The real map 0x2E018 did not change. |
| Maps are stored `Z[ny][nx]` | `Z[ix*ny + iy]`: the second axis runs fastest |
| 1st gear is not capped | 1st and 2nd are capped at 62.5 % ([GEAR_TORQUE_CAP.md](GEAR_TORQUE_CAP.md)) |
| There is no cruise control | Block 0x28A02 is cruise control |
| Exhaust-protection fuelling was off in B30083 | It was on, but started later |
| D00017DF is a temperature | It is engine speed ÷ 40 |
| D0001537 bit 0 relates to ESP, then to "engine running" | Another unit asking for the engine warning lamp |
| The rear O2 sensor trims the mixture | It never does; it only feeds diagnostics and short tests |
