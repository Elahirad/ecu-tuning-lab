# 1st and 2nd gear torque cap

Both builds cap gears 1 and 2 at **62.5 % of indicated torque at every rpm**. All other gears get 100 %. It is probably there to protect the gearbox and driveshafts.

| | |
|---|---|
| Table | **0x2B2EC**, u16, 65535 = 100 % |
| Code | 0x8009CA96 |
| To remove | Set both gears to 65535 (editor: Quick changes → Remove the 1st and 2nd gear torque cap) |

Expect wheelspin and more load on the gearbox and driveshafts.

An earlier answer said 1st gear was "not capped". That was before this table was found. What 1st gear *also* has is a lazy pedal map and a slow torque filter; see [PEDAL_RESPONSE.md](PEDAL_RESPONSE.md).
