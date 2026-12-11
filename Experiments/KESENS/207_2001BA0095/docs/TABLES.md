# Named tables and settings

Generated from the editor's `defs.json` by `ECU Editor/src/table_list.py`; do not edit by hand. Addresses are file offsets of the first data cell. "Traced" means the code was followed; "probable" means inferred. The unnamed tables are in [all_tables.csv](all_tables.csv).

## Rev limiter

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Limiter start window | 0x2D1E8 | 0x2D1B4 | s16 | ×0.25 rpm | traced | The governor starts pulling torque this far below the limit. Old 50 rpm (hard), new 200 rpm (soft). |
| Limiter gain | 0x2D20C | 0x2D1D8 | u8 | raw | traced | Higher is harder. Old 255, new 116. |
| Hard fuel-cut margin | 0x22602 | 0x22602 | u16 | ×0.25 rpm | traced | Full cut this far above the limit. Old 50 rpm, new 300 rpm. |
| Limit change rate | 0x2D1E6 | 0x2D1B2 | u16 | ×0.25 rpm | traced | How fast the limit moves after a gear change, per cycle. Unchanged. |
| Absolute rev limit | 0x2D25A | 0x2D226 | u16 | ×0.25 rpm | traced | A second ceiling. Raising the per-gear limit beyond this has no effect. |
| Torque ceiling when not limiting | 0x2D258 | 0x2D224 | u8 | raw | traced | Shared: also the general maximum torque request. Leave at 254. |
| Limp-home fixed rev limit | 0x22612 | 0x22612 | u16 | ×0.25 rpm | traced | Second fault class: 1680 rpm. |
| Limiter option bits | 0x2D1E4 | 0x2D1B0 | u8 | ×1 bits | traced |  |

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Limp-home rev limit over pedal | 0x2260B | 0x2260B | u8 | 6 | Pedal | ×32 rpm | traced | Only in limp-home mode. |
| Limiter error threshold per gear | 0x2D1EA | 0x2D1B6 | u16 | 8 | Gear | ×0.25 rpm | traced | Unchanged between the builds. |
| Limiter controller gain 1 | 0x2D210 | 0x2D1DC | u8 | 4×8 | Rev limit × Gear | raw | traced | Rev limit × gear (0x800A0680). |
| Limiter controller gain 2 | 0x2D230 | 0x2D1FC | u8 | 4×8 | Rev limit × Gear | raw | traced | Rev limit × gear (0x800A0680). |
| Limiter rpm look-ahead per gear | 0x2D250 | 0x2D21C | u8 | 8 | Gear | raw | traced | How far the limiter predicts ahead from the rpm gradient (0x800A047C). |
| Rev limit per gear | 0x2D270 | 0x2D23C | u16 | 8 | Gear | ×0.25 rpm | traced | Gear 0 applies below 2 km/h, so it doubles as the standstill limit: set it to a launch rpm for a simple launch limiter that releases once the car moves. It also limits free revving. BA0095 lowered gear 0 from 6400 to 6300 rpm. The absolute limit 0x2D25A also applies. Raising limits is a mechanical risk: valve float and rod-bolt load. |
| Rev limit at high temperature | 0x2D29E | 0x2D26A | u16 | 4 | Temperature (mappack: oil) | ×0.25 rpm | probable | Mappack "Cutoff at high oil temperature". 6400 rpm everywhere, so it does nothing as shipped. |

## Pedal & throttle feel

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Anti-jerk engage threshold | 0x2B39C | 0x2B368 | u16 | raw | probable |  |

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Load-shock factor over coolant | 0x2B403 | 0x2B3CF | u8 | 6 | Coolant temp | ×0.0078125 × | traced | 1.00 everywhere as shipped. |
| Anti-jerk initial step | 0x2B40A | 0x2B3D6 | u16 | 8×6 | Gear × Engine speed | raw | probable | gear × rpm. Best left stock. |
| Load-shock filter, pull | 0x2B868 | 0x2B834 | u16 | 8×6 | Gear × Engine speed | ×1 K | traced | gear × rpm. Filter speed for torque changes: higher is faster. Time constant ≈ 10 ms × 65536 / K. · 728 ≈ 0.9 s · 1638 ≈ 0.4 s · 6118 ≈ 0.1 s (like stock 6th) · 16384 ≈ 35 ms (cable-like) · 65535 = off BA0095 slowed 1st gear. Faster brings back driveline shunt in 1st and 2nd. |
| Load-shock filter, lash zone | 0x2B8C8 | 0x2B894 | u16 | 8×6 | Gear × Engine speed | ×1 K | traced | gear × rpm. Same units as 0x2B868; used while the drivetrain crosses from overrun to pull. |
| Anti-jerk gain | 0x2B928 | 0x2B8F4 | u16 | 8×6 | Gear × Engine speed | ×1 K | traced | gear × rpm. Driveline-oscillation shaper. Neutral is 65535 (fastest); gears 1–5 are 1600–4400. Higher is snappier and more prone to bucking. |
| Lash threshold, falling | 0x2B994 | 0x2B960 | s8 | 6 | Engine speed | raw | probable |  |
| Pedal-map blend over speed | 0x2BD8F | 0x2BD5B | u8 | 2 | Vehicle speed | ×0.0078125 × | traced | 1.00 = only the per-gear map counts. As shipped the common map 0x2C512 gets zero weight. |
| Pedal map, neutral / below 2 km/h | 0x2BD92 | 0x2BD5E | u16 | 16×12 | Pedal × Engine speed | ×0.00305176 % | traced | pedal × rpm → share of the available torque. The sharpest map at low pedal; copy it to other gears for an even response. |
| Pedal map, 1st gear | 0x2BF12 | 0x2BEDE | u16 | 16×12 | Pedal × Engine speed | ×0.00305176 % | traced | Very lazy above 4000 rpm: 8–30 % pedal gives only 1–25 % torque. 1st is also capped by the per-gear torque limit 0x2B2EC. |
| Lash threshold, rising | 0x2BFB0 | 0x2BF7C | s8 | 6 | Engine speed | raw | probable |  |
| Pedal map, 2nd gear | 0x2C092 | 0x2C05E | u16 | 16×12 | Pedal × Engine speed | ×0.00305176 % | traced | 2nd is also capped by the per-gear torque limit 0x2B2EC. |
| Pedal map, 3rd gear | 0x2C212 | 0x2C1DE | u16 | 16×12 | Pedal × Engine speed | ×0.00305176 % | traced |  |
| Pedal map, 4th to 6th gear | 0x2C392 | 0x2C35E | u16 | 16×12 | Pedal × Engine speed | ×0.00305176 % | traced | Shared by gears 4, 5 and 6. |
| Pedal map, common (inactive) | 0x2C512 | 0x2C4DE | u16 | 16×12 | Pedal × Engine speed | ×0.00305176 % | traced | Has no effect. The blend at 0x2BD8F gives it zero weight. The mappack lists it as a pedal map, which is why edits to it seem to do nothing. |
| Pedal map, selector 7 | 0x2C692 | 0x2C65E | u16 | 16×12 | Pedal × Engine speed | ×0.00305176 % | traced | Only used when the gear variable is 7. |

## Torque model & limits

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Torque-limit option bits | 0x2B28E | 0x2B25A | u8 | ×1 bits | traced | Bit 1 applies the per-gear limit 0x2B2EC to the fast path as well. 2 as shipped. |
| Gear limit: minimum coolant | 0x2B36B | 0x2B337 | u8 | raw | traced | The per-gear limit works above this. 0 = always. |
| Gear limit: minimum speed | 0x2B370 | 0x2B33C | u8 | ×1.25 km/h | traced | The per-gear limit works above this speed. 0 = always. |
| Torque model option bits | 0x2AF0E | 0x2AEDA | u8 | ×1 bits | traced |  |
| Torque coordinator option bits | 0x2BBF0 | 0x2BBBC | u8 | ×1 bits | probable |  |

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Torque efficiency over lambda | 0x2AF94 | 0x2AF60 | u16 | 10 | Lambda target | ×0.5 % | traced | 200 = 100 %. How much torque the model expects at each mixture. Best at about λ 0.88. |
| Indicated torque from load | 0x2AFE8 | 0x2AFB4 | u16 | 16×14 | Engine speed × Load | ×0.0015259 % | traced | Torque model: rpm × load → indicated torque at optimum spark (D0000E1A). The inverse is 0x2BA6E. Keep the two consistent: if you change one alone, the ECU computes the wrong load for a requested torque. |
| Torque limit multiplier, rpm × gear | 0x2B2A1 | 0x2B26D | u8 | 6×8 | Engine speed × Gear | ×0.0078125 × | probable | Multiplies the temperature-based limit at 0x2B324. Only used when that limit is armed. |
| Torque limit per gear | 0x2B2EC | 0x2B2B8 | u16 | 4×7 | Engine speed × Gear | ×0.0015259 % | traced | This is what holds back 1st and 2nd gear. Both are capped at 40960 = 62.5 % of indicated torque, plus friction torque, at every rpm. All other gears are at 100 %. The same in B30083 and BA0095. Code 0x8009CA96 → D00011F0 → min() in the torque coordinators. Its gates (coolant 0x2B36B, speed 0x2B370) are both 0, so it is always active. Raise the 62.5 cells to 100 to remove the cap. It probably protects the gearbox and driveshafts, so expect wheelspin and more driveline load. |
| Torque limit curve (fault reaction) | 0x2B33C | 0x2B308 | u16 | 6 | Engine speed | ×0.0015259 % | probable | 100 % everywhere, so it does nothing as shipped. |
| Torque limit over pedal (special mode) | 0x2B35A | 0x2B326 | u16 | 8 | Pedal | ×0.0015259 % | probable | 100 % everywhere, so it does nothing as shipped. |
| Load from torque request | 0x2BA6E | 0x2BA3A | u16 | 16×12 | Engine speed × Torque request | ×0.0234357 % load | traced | Turns the torque request into a target load, i.e. throttle opening. Inverse of 0x2AFE8. The last torque column is the full-torque load target: 100 % at most speeds, higher below 2000 rpm. |
| Friction after start 1 | 0x2CA8E | 0x2CA5A | u8 | 8×6 | Coolant temp × RAM D000085A | raw | traced | coolant × time since start. BA0095 raised some cells by 1–6. |
| Friction torque | 0x2CAC0 | 0x2CA8C | u16 | 16×11 | Engine speed × Load | ×0.0015259 % | traced | rpm × load (mappack "Drag Torque"). Added to the driver's request to overcome engine drag. It changes pedal feel, not maximum torque. Identical in both builds. |
| Friction over altitude | 0x2CC27 | 0x2CBF3 | s8 | 6 | Altitude factor | raw | traced |  |
| Friction torque over coolant | 0x2CC30 | 0x2CBFC | u16 | 10 | Coolant temp | ×0.0015259 % | traced | BA0095 raised it above about 10 °C, so the model asks for slightly more torque at the same pedal. Not a power limit. |
| Friction, altitude × time | 0x2CC58 | 0x2CC24 | u8 | 6×6 | Altitude factor × RAM D000085A | raw | probable |  |
| Friction after start 2 | 0x2CCA8 | 0x2CC74 | u16 | 8×6 | Coolant temp × RAM D000085A | raw | traced | BA0095 lowered many cells. |

## Ignition

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Minimum-angle option bits | 0x2E108 | 0x2E0D4 | u8 | ×1 bits | traced | Bit 0 selects map B, bit 3 selects map C. 4 as shipped. |
| Starting dwell | 0x2DD18 | 0x2DCE4 | u16 | ×1 µs | probable |  |

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Optimum angle shift over lambda | 0x2AF26 | 0x2AEF2 | s8 | 10 | Lambda target | ×0.75 ° | traced | Added to 0x2B1A8 in the torque model. |
| Optimum angle shift over coolant | 0x2AF36 | 0x2AF02 | s8 | 5 | Coolant temp | ×0.75 ° | traced | Added to 0x2B1A8; only if 0x2AF0E bit 0 is set. |
| Optimum ignition angle (torque model) | 0x2B1A8 | 0x2B174 | s8 | 16×11 | Engine speed × Load | ×0.75 ° | traced | The mappack calls this "Spark Advance". It is not the ignition map. Its output (D0001C94 → D0001C9C) is the torque model's reference for how much torque the actual angle costs. The real base map is 0x2E018. BA0095 raised 10 cells slightly. That changes the torque estimate, not the spark. |
| Dwell factor | 0x2DB86 | 0x2DB52 | u8 | 16×16 | Battery voltage × Coolant temp | ×0.0078125 × | traced | Battery voltage × coolant. Multiplies the dwell map. |
| Coil dwell time | 0x2DD1A | 0x2DCE6 | u16 | 16×16 | Battery voltage × Engine speed | ×1 µs | traced | Battery voltage × rpm (µs inferred). Setting a column to 0 would give a true ignition cut at that rpm, but unburnt fuel then burns in the exhaust. The fuel-side limiter is safer. Too much dwell overheats the coil. |
| Spark correction over lambda | 0x2DF58 | 0x2DF24 | s16 | 8×12 | Engine speed × Lambda target | ×0.75 ° | probable | rpm × lambda target (0x800A727E). |
| Base ignition map | 0x2E018 | 0x2DFE4 | s8 | 16×15 | Engine speed × Load | ×0.75 ° | traced | This is the real spark map (0x800A7298 → D0001DB4). rpm × load. Identical in B30083 and BA0095. Advance only with knock monitoring. |
| Ignition curve over coolant 1 | 0x2E128 | 0x2E0F4 | s8 | 8 | Coolant temp | ×0.75 ° | probable |  |
| Ignition curve over coolant 2 | 0x2E130 | 0x2E0FC | s8 | 8 | Coolant temp | ×0.75 ° | probable | BA0095 changed one cell, 4 → 2 raw. |
| Minimum-angle shift over start temp | 0x2E150 | 0x2E11C | s16 | 4×6 | Engine speed × Start temp | ×0.75 ° | probable | All zero as shipped. |
| Minimum ignition angle A | 0x2E180 | 0x2E14C | s8 | 16×15 | Engine speed × Load | ×0.75 ° | traced | The latest spark the ECU may use when it cuts torque by retarding. BA0095 raised 50 cells, so retard-based torque cuts are weaker there. Not a power limit. |
| Minimum ignition angle B (inactive) | 0x2E270 | 0x2E23C | s8 | 16×12 | Engine speed × Load | ×0.75 ° | traced | Needs 0x2E108 bit 0, which is clear as shipped. |
| Minimum ignition angle C (inactive) | 0x2E330 | 0x2E2FC | s8 | 16×12 | Engine speed × Load | ×0.75 ° | traced | Needs 0x2E108 bit 3, which is clear as shipped. |
| Minimum ignition angle D | 0x2E3F0 | 0x2E3BC | s8 | 16×15 | Engine speed × Load | ×0.75 ° | traced | Evaluated every cycle (D0001DC1). |
| Ignition correction, rpm | 0x2E5F2 | 0x2E5BE | s8 | 10×10 | Engine speed × RAM D0001DE7 | ×0.75 ° | probable |  |
| Ignition correction, coolant × load | 0x2E66C | 0x2E638 | s8 | 10×10 | Coolant temp × Load | ×0.75 ° | probable |  |

## Fuel & lambda

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Protection threshold (modelled exhaust temp) | 0x29D32 | 0x29CFE | u16 | raw | traced | Enrichment arms above this. Old 50176, new 44032, so it starts earlier. With the likely scale that is about 930 → 810 °C. |
| Protection threshold 2 | 0x29D36 | 0x29D02 | u16 | raw | traced |  |
| Protection threshold 3 | 0x29D38 | 0x29D04 | u16 | raw | traced |  |
| Protection delay | 0x29D34 | 0x29D00 | u16 | ×1 cycles | traced | Loaded at start-up and counted down while the threshold is exceeded. Old 0, new 150. |
| Protection retard filter | 0x29D3C | 0x29D08 | u16 | raw | traced |  |
| Protection option bits | 0x29B29 | 0x29AF5 | u8 | ×1 bits | traced |  |
| Protection hysteresis | 0x29B38 | 0x29B04 | u16 | raw | traced |  |
| Extra lambda target | 0x29E3E | 0x29E0A | u8 | ×0.0078125 λ | probable | 1.00 as shipped, so inactive. |

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Enrichment gain over exhaust temp | 0x29B44 | 0x29B10 | u16 | 4 | Modelled exhaust temp | ×3.05176e-05 × | traced | Multiplies the component-protection enrichment. B30083: 1.0 everywhere. BA0095: 1.2 at the hot end. |
| Enrichment for retarded spark | 0x29B86 | 0x29B52 | u8 | 12×16 | Load × Engine speed | raw | traced | load × rpm weighting. Retarded spark makes the exhaust hotter; this adds enrichment in proportion. |
| Component-protection lambda | 0x29C46 | 0x29C12 | u8 | 12×16 | Load × Engine speed | ×0.0078125 λ | traced | load × rpm. Used once the modelled exhaust temperature passes 0x29D32, to cool the valves and exhaust. BA0095 made 134 of 192 cells richer and lowered that threshold from 50176 to 44032, so it starts earlier and at lower load. B30083 already had it, but only near full load and at higher temperature. Above about the same temperature BA0095 also multiplies the enrichment by 1.2 (0x29B44), so a 0.74 cell acts like λ 0.69. Best power is near 0.87, so the top end gives some torque away. Leaner here means hotter exhaust valves. Use a wideband and an exhaust-temperature reading. |
| Lambda offset, coolant × load | 0x29D4E | 0x29D1A | s8 | 8×6 | Coolant temp × Load | raw | probable | All zero as shipped. |
| Lambda map, rpm × load | 0x29D7E | 0x29D4A | u8 | 6×6 | Engine speed × Load | ×0.0078125 λ | probable | 1.00 everywhere as shipped. |
| Lambda map 2 | 0x29DA2 | 0x29D6E | u8 | 6×6 | RAM D0001ECF × Load | ×0.0078125 λ | probable | 1.00 everywhere as shipped. |
| Lambda, coolant × start temp | 0x2A00A | 0x29FD6 | u8 | 12×12 | Coolant temp × Start temp | ×0.0078125 λ | probable | 1.00 everywhere as shipped. |
| Injection correction | 0x2D2E4 | 0x2D2B0 | u16 | 16×16 | Engine speed × RAM D0000EFA | ×3.05176e-05 × | probable | Mappack name. rpm × D0000EFA. 1.000 = no correction. Changes fuelling directly. |

## Vehicle speed & cruise

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Top-speed setpoint | 0x2DB48 | 0x2DB14 | u16 | ×0.0078125 km/h | traced | 205 km/h, but inactive while the gate below is 255. |
| Top-speed limiter rpm gate | 0x2DB35 | 0x2DB01 | u8 | ×40 rpm | traced | The limiter only works above this rpm. 10200 rpm = disabled. |
| Top-speed: activate above | 0x2DB4C | 0x2DB18 | u16 | ×0.0078125 km/h | traced |  |
| Top-speed: release below | 0x2DB44 | 0x2DB10 | u16 | ×0.0078125 km/h | traced |  |
| Top-speed: integrator above | 0x2DB46 | 0x2DB12 | u16 | ×0.0078125 km/h | traced |  |
| Top-speed: look-ahead | 0x2DB42 | 0x2DB0E | u8 | raw | traced |  |
| Top-speed: I gain | 0x2DB4F | 0x2DB1B | u8 | raw | traced |  |
| Standstill threshold | 0x29260 | 0x2922C | u16 | ×0.0078125 km/h | traced | Below this the gear is forced to 0, which selects the neutral pedal map and the gear-0 rev limit. |
| Cruise: highest speed to switch on | 0x28A2E | 0x289FA | u16 | ×0.0078125 km/h | traced | Cruise will not engage above this (code 0x80088BBE). Old 160, new 150 km/h. Raise it together with the two limits below. |
| Cruise: maximum set speed | 0x28A32 | 0x289FE | u16 | ×0.0078125 km/h | traced | Caps the set speed (0x8008905C, 0x800897EC). Cruise also switches off above this plus 0x28A34 (10 km/h). 150 km/h in both builds. |
| Cruise: maximum set speed 2 | 0x28B46 | 0x28B12 | u16 | ×0.0078125 km/h | traced | Second cap on the set speed (0x80089050). The lower of the two wins. |
| Cruise: overspeed tolerance | 0x28A34 | 0x28A00 | u16 | ×0.0078125 km/h | traced | Cruise switches off this far above the maximum set speed. |
| Cruise: minimum set speed | 0x28A36 | 0x28A02 | u16 | ×0.0078125 km/h | traced | Old 40, new 38 km/h. |
| Cruise: minimum set speed 2 | 0x28B48 | 0x28B14 | u16 | ×0.0078125 km/h | traced | Second minimum. The higher of the two wins. |
| Speed flag threshold 1 | 0x2D095 | 0x2D061 | u8 | ×1.25 km/h | probable | Old 150 km/h, new 255 raw = never. Purpose not identified. |
| Speed flag threshold 2 | 0x2D096 | 0x2D062 | u8 | ×1.25 km/h | probable | Old 150 km/h, new 255 raw = never. |
| Speed flag threshold 3 | 0x2D097 | 0x2D063 | u8 | ×1.25 km/h | probable | Old 160 km/h, new 255 raw = never. |
| Speed flag threshold 4 | 0x2D098 | 0x2D064 | u8 | ×1.25 km/h | probable | Old 160 km/h, new 255 raw = never. |

## ESP / traction

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Obey ESP torque requests | 0x2D85C | 0x2D828 | u8 | ×1 on/off | traced | Old 0, new 1. At 0 the ESP can still brake wheels but cannot cut engine torque. This weakens stability control, not only traction control. Whether the ESP module then logs a fault is untested. |
| Torque return ramp | 0x23180 | 0x2317C | u16 | ×1 per cycle | traced | How fast torque comes back after an intervention. Higher is quicker. |
| "No request" value | 0x2317E | 0x2317A | u16 | ×0.0015259 % | traced | 100 %. Leave it. |
| ESP interface option bits | 0x2317A | 0x23176 | u8 | ×1 bits | traced |  |
| CAN signal enable: fast request | 0x26311 | 0x262F1 | u8 | raw | probable | Instant ignition/fuel cut request. 1 in BA0095, 0 in B30083. |
| CAN signal enable: slow request | 0x2630B | 0x262EB | u8 | raw | probable | Throttle-path request. 1 in BA0095, 0 in B30083. |
| CAN signal enable: warning lamp | 0x2643E | 0x26418 | u8 | raw | probable | Another ECU asking for the engine lamp (D0001537 bit 0). 1 in BA0095, 0 in B30083. |

## O2 sensors & catalyst

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Catalyst monitor switch | 0x2D868 | 0x2D834 | u8 | ×1 bits | traced | Bit 0 runs the catalyst monitor (P0420). 3 as shipped. |
| Rear O2 monitor switch | 0x2D86A | 0x2D836 | u8 | ×1 bits | traced | Bit 0 runs the rear-sensor test. 1 as shipped. |
| Lambda sensing master switch | 0x2D883 | 0x2D84F | u8 | ×1 bits | traced | Never clear bit 1. It turns off ALL lambda sensing, the front sensor included, and the engine runs open loop. |

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Front O2 voltage → lambda | 0x2A7AC | 0x2A778 | u16 | 10 | Front O2 voltage | ×0.000244141 λ | traced | Front sensor characteristic. Only change it for a different sensor. |

## Exhaust temperature model

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Exhaust temp model, rpm × load | 0x228F5 | 0x228F3 | u8 | 8×8 | Engine speed × Load | raw | probable | Mappack "EGT". Feeds the component-protection switch. |

## Air charge & throttle

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Throttle map | 0x24DC6 | 0x24DA6 | u16 | 16×8 | RAM D0000688 × RAM D00006A0 | raw | probable | Mappack "Throttle". |
| "Fuel at Pedal" (mappack name) | 0x25306 | 0x252E6 | u16 | 16×8 | ? × RAM D00006A0 | raw | unknown | The code around it handles throttle and air, so treat the mappack name with suspicion. |
| Air-charge curve over rpm | 0x25B38 | 0x25B18 | u16 | 12 | Engine speed | raw | probable | BA0095 raised the last three points. |

## Start & warm-up

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Coolant × rpm map | 0x286E1 | 0x286AD | u8 | 9×7 | Coolant temp × Engine speed | raw | probable | BA0095 changed one cell, 32 → 3. |

## Canister purge

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Canister purge map | 0x25CB0 | 0x25C90 | u8 | 10×10 | Engine speed × RAM D000182C | raw | probable | Mappack "Canister". |

## Throttle position controller

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Emergency throttle over pedal | 0x28D08 | 0x28CD4 | u16 | 16 | Pedal | ×0.0015259 % | traced | Mappack "Throttle = F(Pedal)". Emergency mode only, not the normal drive path. |

## Unidentified

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| "Cruise Control" (mappack name) | 0x26014 | 0x25FF4 | u16 | 16×12 | ? × ? | raw | unknown | Mappack "Cruise Control", but the code (0x80068858) uses rpm and load axes, so the name is probably wrong. |
| Sensor characteristic (replaced in BA0095) | 0x28F8C | 0x28F58 | u16 | 33 | RAM D0001178 | raw | probable | A 33-point sensor curve. BA0095 replaced the whole curve, axis included, which suggests a different sensor part. Not a power limit. If you copy calibration between builds, do not copy this. |

## Inputs (RAM variables)

| RAM | Meaning | Scale | Sure? | Note |
|---|---|---|---|---|
| D0000820 | Load | ×0.0234357 % | probable | Load, same scale as D0000F44. |
| D0000B16 | Rpm gradient | ×1 raw | probable |  |
| D0000B1E | Engine speed | ×0.25 rpm | traced | nmot, 0.25 rpm per bit. The old build keeps it at D0000B18. |
| D0000B68 | Cruise set speed | ×0.0078125 km/h | probable | Inferred from its axis (30 to 150 km/h). |
| D0000C26 | Rear O2 voltage | ×1 raw | traced | Rear sensor. Diagnostics only; there is no continuous rear trim. |
| D0000C28 | Front O2 voltage | ×1 raw | traced | Front (control) lambda sensor. |
| D0000C62 | Pedal | ×0.0015259 % | traced | Pedal position after plausibility checks, unfiltered. |
| D0000C80 | Vehicle speed | ×0.0078125 km/h | probable |  |
| D0000C86 | Vehicle speed | ×0.0078125 km/h | probable | Copy of vehicle speed with a hold-off; used by the cruise-control block. |
| D0000C88 | Vehicle speed | ×0.0078125 km/h | traced | 1/128 km/h per bit. |
| D0000D1E | Lambda target | ×0.000244141 λ | traced | 4096 = λ 1.000. |
| D0000D22 | Lambda | ×0.000244141 λ | probable | 4096 = λ 1.000. |
| D0000E60 | Torque request | ×0.0015259 % | traced | 65535 = 100 % indicated torque. |
| D0000E62 | Driver torque request | ×0.0015259 % | traced | 65535 = 100 % indicated torque, before the limits. |
| D0000E68 | Pedal-map output | ×0.00305176 % | traced | 32768 = 100 % of the torque available at this rpm. |
| D0000EEF | Rev limit | ×64 rpm | traced | High byte of the active rpm limit. |
| D0000F34 | Air mass flow | ×0.1 kg/h | probable | Scale inferred. |
| D0000F44 | Load | ×0.0234357 % | traced | Relative air charge. 4267 raw = 100 %. |
| D0001072 | Temperature (mappack: oil) | ×1 raw | unknown |  |
| D00011BA | Modelled exhaust temp | ×1 raw | probable | Byte × 256. Likely 5 °C per bit, offset -50; not confirmed. |
| D000149E | Gear | raw | traced | Detected gear. Forced to 0 below 2 km/h (0x29260). |
| D00015D7 | Coolant temp | ×0.75 -48 °C | probable | 0.75 °C per bit, offset -48 (inferred from round breakpoints -30/0/20/40/80/90 °C). |
| D00015DB | Start temp | ×0.75 -48 °C | probable | Coolant temperature captured at start. |
| D00015ED | Temperature ED | ×0.75 -48 °C | unknown | Possibly a temperature; source not identified. |
| D00016C0 | Temperature C0 | ×0.75 -48 °C | probable | A temperature; source not identified. |
| D00017DF | Engine speed | ×40 rpm | traced | Engine speed byte = nmot/160, so 40 rpm per bit (code 0x80086346). An early note called this "temperature"; that was wrong. |
| D0001869 | Pedal | ×0.390625 % | traced | Pedal byte (high byte of D0000C58). |
| D0001874 | Battery voltage | ×0.1 V | probable |  |
| D0001D4F | Air mass flow | ×4 kg/h | probable | Byte = D0000F34 / 40. |
| D0001D51 | Load | ×0.749941 % | traced | Load byte = D0000F44 >> 5 (code 0x800A391C). |
| D0001EAF | Vehicle speed | ×1.25 km/h | traced | Speed byte = speed/160, so 1.25 km/h per bit (code 0x8008FD72). |
| D00024AC | Altitude factor | ×6.10352e-05 × std | probable | Ambient pressure ratio, 16384 = sea level. |
| D0002B17 | Altitude factor | ×0.015625 × std | probable | High byte of D00024AC. 1.0 = sea-level pressure. |
| D0002B1D | Temperature 1D | ×0.75 -48 °C | probable | A temperature; source not identified. |
