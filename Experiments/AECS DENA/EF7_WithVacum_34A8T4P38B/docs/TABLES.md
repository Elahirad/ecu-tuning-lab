# Named tables and settings

Generated from the editor's `defs.json` by `ECU Editor/src/table_list.py`; do not edit by hand. Addresses are file offsets of the first data cell. "Traced" means the code was followed; "probable" means inferred. The unnamed tables are in [all_tables.csv](all_tables.csv).

## Rev limiter

| Setting | Address | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|
| Hard fuel cut | 0x22E98 | u16 | ×0.125 rpm | traced | Fuel is cut above this speed. |
| Fuel cut resumes | 0x22E9A | u16 | ×0.125 rpm | traced | Fuel returns below this. A bigger gap gives a harsher, slower bounce. |
| Soft limit | 0x36F14 | u16 | ×0.125 rpm | traced | Torque is reduced from here, before the fuel cut. Put it about 700 rpm above the fuel cut to feel only the cut. |
| Soft limit (sustained) | 0x371EC | u16 | ×0.125 rpm | traced | Set it the same as the soft limit. |
| Neutral soft limit, start | 0x36F16 | u16 | ×0.125 rpm | traced |  |
| Neutral soft limit, long term | 0x36F1E | u16 | ×0.125 rpm | traced |  |
| Standstill fuel cut (launch) | 0x22EA6 | u16 | ×0.125 rpm | traced | Only works below about 2 km/h, so it can act as a launch limiter. If the speed signal fails it also caps the engine while driving. |
| Standstill fuel cut resumes | 0x22EA4 | u16 | ×0.125 rpm | traced |  |
| Fault fuel cut | 0x22EA0 | u16 | ×0.125 rpm | traced | Used after certain faults. Leave it alone. |
| Overheat torque limit | 0x371EE | u16 | ×0.125 rpm | traced | Applies when a temperature passes 140 °C. Leave it alone. |
| Sensor fault torque limit | 0x371F0 | u16 | ×0.125 rpm | traced | Leave it alone. |
| External limit | 0x647B6 | u16 | ×0.125 rpm | probable | Probably requested by the gearbox. |
| Speed for the in-gear limit | 0x36F24 | u16 | ×0.0078125 km/h | probable | Above this speed the in-gear limit applies instead of the neutral one. |
| Neutral limit delay | 0x36F18 | u16 | raw | probable | Time before the neutral limit ramps down. Description from the mappack. |
| Neutral governor offset | 0x36F20 | u16 | ×0.125 rpm | probable | Description from the mappack. |
| Neutral ramp step | 0x36F22 | u16 | ×0.125 rpm | probable | Taken off the limit at each step. Description from the mappack. |
| Limiter gain | 0x36F40 | u16 | raw | probable | Description from the mappack. |
| Limiter minimum gain | 0x36F42 | u16 | raw | probable |  |
| Limiter I gain | 0x36F44 | u16 | raw | probable |  |
| Limiter P gain | 0x36F46 | u16 | raw | probable | Larger makes the soft limiter sharper. |

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Rev limiter gain by gear 1 | 0x36FA6 | s16 | 8×18 | Gear × ? | raw | probable |  |
| Rev limiter gain by gear 2 | 0x370CA | s16 | 8×18 | Gear × ? | raw | probable |  |
| Rev limiter throttle factor | 0x3720E | u16 | 5 | Pedal or throttle | ×0.00152588 % | probable |  |

## Pedal & throttle feel

| Setting | Address | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|
| Clutch skips lift-off decay | 0x37E9D | u8 | raw | traced | 1 drops torque at once when the clutch is pressed; 0 lets it decay. 0 holds slightly more air on a quick shift but risks the revs flaring. |
| Rise filter type | 0x32FB8 | u8 | raw | traced | 1 uses the rpm × pedal filter (manual); 0 uses the gear filter (automatic). |

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Driver demand (pedal map) | 0x30344 | u16 | 17×21 | Engine speed × Pedal | ×0.00305176 % | traced | The pedal map. Share of the available torque requested for each pedal and rpm. Below 40 % pedal the manual asks for roughly half what the automatic does. |
| Pedal shape | 0x307AC | u16 | 4×22 | ? × ? | ×0.00195312 % | probable | Four modes, one per row. The same in both files. |
| Driver demand (special mode) | 0x308BA | u16 | 17×21 | Engine speed × Pedal | ×0.00305176 % | traced |  |
| Driver demand (sport flag) | 0x30B88 | u16 | 17×21 | Engine speed × Pedal | ×0.00305176 % | traced | Used when flag 4000485E is set. Identical to the normal map in the manual file. |
| Driver demand 5 (mappack: sport) | 0x30E62 | u16 | 17×21 | Engine speed × Pedal | ×0.00305176 % | probable |  |
| Torque rise filter (automatic) | 0x32BA6 | u16 | 11×5 | Gear row (0 = 1st) × Pedal | ×0.00152588 % | traced | Only used when 0x32FB8 is 0. |
| Torque rise filter 2 (automatic) | 0x32E16 | u16 | 11×5 | Gear row (0 = 1st) × Pedal | ×0.00152588 % | probable |  |
| Torque rise filter | 0x32FBE | u16 | 11×5 | Pedal × Engine speed | ×0.00152588 % | traced | The main cause of lag getting back on the pedal. The share of the remaining torque gap closed on each step, so bigger is faster. Used when 0x32FB8 is 1, as in the manual. |
| Torque rise filter (flag set) | 0x33030 | u16 | 11×5 | Pedal × Engine speed | ×0.00152588 % | traced | Same job as 0x32FBE, used when flag 4000421A is set. Change both. |
| Rise filter gear factor 1 | 0x330C2 | u16 | 11 | Gear row (0 = 1st) | ×3.05176e-05 × | traced |  |
| Rise filter gear factor 2 | 0x330D8 | u16 | 11 | Gear row (0 = 1st) | ×3.05176e-05 × | traced |  |
| Torque kept after lift-off 1 | 0x376CC | s16 | 10×11 | Gear row (0 = 1st) × Engine speed | ×0.0625 Nm | traced | Caps the torque held when you lift. Higher keeps more air moving, and so more spool. The Nm scale is inferred. |
| Torque kept after lift-off 2 | 0x377C2 | s16 | 10×11 | Gear row (0 = 1st) × Engine speed | ×0.0625 Nm | traced | Second set with the same layout as 0x376CC. |
| Torque decay filter 1 | 0x378FA | u16 | 8×11 | Gear row (0 = 1st) × Engine speed | ×0.00152588 % | traced | How fast torque falls when you lift. Bigger is faster. |
| Torque decay filter 2 | 0x379AE | u16 | 8×11 | Gear row (0 = 1st) × Engine speed | ×0.00152588 % | traced | How fast torque falls when you lift. Bigger is faster. |
| Torque decay step | 0x37B6E | u16 | 11×11 | Gear row (0 = 1st) × Engine speed | raw | traced |  |
| Lift-off torque step 1 | 0x37CA4 | s16 | 10×11 | Gear row (0 = 1st) × Engine speed | raw | probable |  |
| Lift-off torque step 2 | 0x37D9A | s16 | 10×11 | Gear row (0 = 1st) × Engine speed | raw | probable |  |
| Torque hold time after lift | 0x37EA2 | u16 | 11×11 | Gear row (0 = 1st) × Engine speed | raw | traced | In control steps. |

## Torque model & limits

| Setting | Address | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|
| Gearbox type | 0x2F6ED | u8 | raw | probable | 0 manual, 1 automatic. Do not change it. |

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Driver demand 4 | 0x27498 | u16 | 17×21 | Engine speed × Pedal | ×0.00305176 % | probable |  |
| Torque losses | 0x2FF6C | u16 | 8×8 | RAM 4000514E × Engine speed | ×0.0625 Nm | probable |  |
| Maximum torque against rpm | 0x30870 | u16 | 17 | Engine speed | ×0.0625 Nm | traced | The mappack calls this "Base Boost Limiter 1". The Nm scale is inferred. |
| Maximum torque against rpm 2 | 0x30894 | u16 | 17 | Engine speed | ×0.0625 Nm | probable | The mappack calls this "Base Boost Limiter 2". |
| Drag torque 1 (automatic) | 0x34380 | s16 | 11×15 | Engine speed × Gearbox or oil temp | ×0.0625 Nm | probable | All zero in the manual file. |
| Drag torque 2 (automatic) | 0x344CE | s16 | 11×15 | Engine speed × Gearbox or oil temp | ×0.0625 Nm | probable | All zero in the manual file. |
| Drag torque 3 (automatic) | 0x3461C | s16 | 11×15 | Engine speed × Gearbox or oil temp | ×0.0625 Nm | probable | All zero in the manual file. |

## Ignition

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Base spark A (good fuel) | 0x3C3EB | s8 | 19×20 | Engine speed × Load | ×0.5 +10 ° | traced | The main spark map. Used until the ECU learns knock, when it blends toward 0x3D746. Edit both together. |
| Cranking spark 1 | 0x3C56A | s8 | 15×9 | ? × ? | ×0.5 ° | traced | Scale inferred; the offset is not confirmed. |
| Cranking spark 2 | 0x3C5F4 | s8 | 15×9 | ? × ? | ×0.5 ° | traced | Scale inferred; the offset is not confirmed. |
| Optimum spark (torque model) | 0x3C67E | s8 | 19×20 | Engine speed × Load | ×0.5 +10 ° | traced | Reference angle for the torque calculation. Editing it does not move the spark; it changes how much torque the ECU thinks it makes. |
| Charge-temperature spark correction (idle flag) | 0x3C7FD | s8 | 11×20 | Charge temp × Load | ×0.5 ° | traced |  |
| Charge-temperature spark correction | 0x3C8DC | s8 | 11×20 | Charge temp × Load | ×0.5 ° | traced | Takes spark out when the intake air is hot. It protects the engine from knock. |
| Coolant spark correction | 0x3CA43 | s8 | 15×20 | Coolant temp × Load | ×0.5 ° | traced |  |
| Spark added in power enrichment | 0x3CBF3 | s8 | 19×20 | Engine speed × Load | ×0.5 ° | traced | All zero in stock form, and power enrichment is never reached, so it does nothing. |
| Dwell correction | 0x3D148 | u16 | 17×17 | Battery voltage × Coolant temp | ×3.05176e-05 × | probable |  |
| Charge-temperature correction weight | 0x3D3AE | u16 | 19×20 | Engine speed × Load | ×3.05176e-05 × | probable |  |
| Base spark B (after knock) | 0x3D746 | s8 | 19×20 | Engine speed × Load | ×0.5 +10 ° | traced | Takes over as the knock learning value rises. Keep it at or below 0x3C3EB, because it is the safety net. |
| Coil dwell | 0x3D8EA | u16 | 17×20 | Battery voltage × Engine speed | raw | traced | How long the coil charges. Too much overheats the coils. Units are not confirmed. |
| Spark efficiency against retard | 0x3E565 | u8 | 6×11 | Engine speed × Spark retard | ×0.0078125 × | traced |  |

## Fuel & lambda

| Setting | Address | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|
| Enrichment exhaust threshold A | 0x3C0D6 | s16 | ×0.0625 °C | probable | High-load enrichment starts when the modelled exhaust temperature passes this. The scale is inferred. Raising it removes protection. |
| Enrichment exhaust threshold B | 0x3C0DC | s16 | ×0.0625 °C | probable | Second condition for the same enrichment. |

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Altitude fuel factor | 0x2092D | u8 | 7×9 | Barometric pressure × Coolant temp | ×0.0078125 × | probable |  |
| Power enrichment pedal offset (mappack) | 0x20A66 | u16 | 17 | Coolant temp 2 | raw | probable |  |
| Hot-engine AFR | 0x20A92 | u16 | 17 | Engine speed | ×0.000488281 AFR | traced | Used above about 124 °C coolant. |
| After-start AFR | 0x20B4B | u8 | 17×17 | RAM 40003FDC × Coolant temp | ×0.125 AFR | traced |  |
| Alternate AFR cap | 0x20C8A | u16 | 5×5 | Engine speed × Load | ×0.000488281 AFR | traced |  |
| Richest AFR allowed | 0x20CE0 | u16 | 6×5 | Engine speed × Coolant temp | ×0.000488281 AFR | traced | If the request is richer than this, the ECU also reduces boost. |
| Overrun speed threshold A | 0x23024 | u16 | 7 | Coolant temp | ×0.125 rpm | probable | An engine speed by coolant, next to the overrun fuel cut. Not traced further. |
| Overrun speed threshold B | 0x23034 | u16 | 7 | ? | ×0.125 rpm | probable | An engine speed by coolant, next to the overrun fuel cut. Not traced further. |
| Injection timing offset 1 | 0x23244 | u16 | 15×25 | Engine speed × ? | raw | probable |  |
| Injection timing offset 2 | 0x23536 | u16 | 15×25 | Engine speed × ? | raw | probable |  |
| Injection timing | 0x23828 | u16 | 15×25 | Engine speed × ? | raw | traced | When in the cycle the injector fires. Scale not confirmed. |
| Injection timing (alternate) | 0x23B1A | u16 | 15×25 | Engine speed × ? | raw | traced |  |
| Injector dead time | 0x24010 | u16 | 17×11 | Battery voltage × ? | raw | traced | Pressure difference × battery voltage. Units are not confirmed. |
| Injector flow against pressure | 0x241AC | u16 | 17 | ? | raw | traced | Change this for different injectors. Units are not confirmed. |
| Power enrichment threshold | 0x24651 | u8 | 9×5 | Engine speed × Coolant temp | raw | traced | 240 everywhere in stock form, which is never reached. Lowering it turns power enrichment on. |
| Power enrichment AFR | 0x246BC | u8 | 9×9 | Engine speed × Pedal or throttle | ×0.125 AFR | traced | Flat 14.6 in stock form, and the threshold at 0x24651 is never reached. |
| Cranking AFR | 0x3B600 | u16 | 5×17 | Engine speed × Coolant temp | ×0.000488281 AFR | traced |  |
| Cranking AFR (alternate) | 0x3B6AE | u16 | 5×17 | Engine speed × Coolant temp | ×0.000488281 AFR | traced |  |
| Base open-loop AFR | 0x3B75F | u8 | 17×24 | Engine speed × RAM 40003016 | ×0.125 AFR | traced | Flat in stock form. |
| Injection correction 3 (mappack) | 0x3B95B | u8 | 17×19 | RAM 400041E2 × Engine speed | ×0.0078125 × | probable |  |
| Lambda change for spark retard | 0x3BD72 | s16 | 5×8 | Engine speed × Spark efficiency loss | ×3.05176e-05 λ | traced |  |
| Weight of retard enrichment | 0x3BDE3 | u8 | 20×15 | Load × Engine speed | ×0.0078125 × | traced |  |
| High-load lambda | 0x3BF5F | u8 | 20×15 | Load × Engine speed | ×0.0078125 λ | traced | The full-load fuel map. 1.00 is stoichiometric and lower is richer; stock goes down to 0.66. It starts once the modelled exhaust temperature is high enough. Leaner values raise exhaust temperature and knock. |

## Boost & turbo

| Setting | Address | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|
| Lowest boost after a soft cut | 0x359B0 | u16 | ×0.00610352 % | traced | How far boost may fall when spark is retarded or fuel is very rich. Stock 70 %. |
| Maximum wastegate duty | 0x3561C | u16 | ×0.0244141 % | traced |  |
| Overboost margin (third value) | 0x67212 | u16 | ×0.00390625 kPa | traced | Change it together with both margin tables. |

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Maximum load against rpm | 0x251DA | u16 | 19 | Engine speed | ×0.00390625 % | probable | The mappack calls this "Boost Limiter". Its exact effect was not traced. |
| Altitude boost reduction | 0x355B3 | u8 | 17×6 | Engine speed × Barometric pressure | ×0.5 kPa | traced |  |
| Wastegate feedback | 0x357A4 | s16 | 11×11 | RAM 4000309E × Boost error | raw | traced | All zero in stock form. |
| Pressure ratio ceiling 1 | 0x35974 | u16 | 10 | RAM 400030DE | ×0.00012207 ratio | traced |  |
| Pressure ratio ceiling 2 | 0x3599A | u16 | 7 | Charge temp | ×0.00012207 ratio | traced |  |
| Spark level that reduces boost | 0x359B5 | s8 | 19×20 | Engine speed × Load | ×0.5 +10 ° | traced | If the spark falls below this during high-load enrichment, the ECU lowers boost. This is knock protection. Leave it alone. |
| Pressure ratio temperature correction | 0x35FF4 | s16 | 15×5 | Engine speed × Intake air temp | raw | traced |  |
| Maximum boost target | 0x3608E | u16 | 15×10 | Engine speed × Charge temp | ×0.0078125 kPa | traced | The main boost map, in absolute kPa. Stock peaks at 183 kPa at 2800 rpm. A small pressure offset is added after it. Raise it only while watching fuel, knock and exhaust temperature. |
| Maximum compressor pressure ratio | 0x361CE | u16 | 15×6 | Engine speed × Barometric pressure | ×0.00012207 ratio | traced | Caps boost by pressure ratio. Two ceilings, 0x35974 and 0x3599A, cap it again at 2.95. |
| Wastegate base duty | 0x36286 | u16 | 16×16 | Boost over ambient × Boost demand | ×0.0244141 % | traced | Where the wastegate duty starts; a learned correction trims it. The mappack calls this "Boost Limiter (Linear)". |
| Minimum boost estimate | 0x3648A | u16 | 15×6 | Engine speed × Barometric pressure | raw | traced | Boost expected with the wastegate open. Units not confirmed. |
| Overboost limit | 0x66F46 | u16 | 19×9 | Engine speed × Barometric pressure | ×0.00390625 kPa | traced | Absolute pressure. The overboost check uses this or the boost target, whichever is higher, plus the margin. |
| Overboost limit (second check) | 0x670A0 | u16 | 19×9 | Engine speed × Barometric pressure | ×0.00390625 kPa | probable |  |
| Overboost margin 1 | 0x67378 | u16 | 9 | RAM 40005618 | ×0.00390625 kPa | traced | How far above the limit the fault trips. Stock 20 kPa. |
| Overboost margin 2 | 0x6738C | u16 | 9 | RAM 40005618 | ×0.00390625 kPa | traced | How far above the limit the fault trips. Stock 20 kPa. |

## Idle speed

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Idle target 1 | 0x390D2 | u16 | 7×17 | Barometric pressure × Coolant temp | ×0.125 rpm | probable |  |
| Idle target 2 | 0x391C4 | u16 | 7×17 | Barometric pressure × Coolant temp | ×0.125 rpm | probable |  |
| Idle target 3 | 0x392B6 | u16 | 7×17 | Barometric pressure × Coolant temp | ×0.125 rpm | probable |  |
| Idle speed adder 1 | 0x393A6 | u16 | 17 | Coolant temp | ×0.125 rpm | probable |  |
| Idle speed adder 2 | 0x3AEBE | u16 | 17 | Coolant temp | ×0.125 rpm | probable |  |
| Idle speed against altitude | 0x3AF0E | u16 | 7 | Barometric pressure | ×0.125 rpm | probable |  |
| Idle speed against intake temp | 0x3AF54 | u16 | 4×5 | Knock learning × Intake air temp | ×0.125 rpm | probable |  |

## Air model

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Volumetric efficiency 1 (mappack) | 0x288A4 | s16 | 12×20 | Engine speed × Load | ×3.05176e-05 × | probable |  |
| Air model correction | 0x28C4A | u16 | 17×19 | Pressure 3436 × Engine speed | ×3.05176e-05 × | traced |  |
| Volumetric efficiency (rpm × load) | 0x28EF8 | u16 | 17×19 | Load × Engine speed | ×3.05176e-05 × | traced | A VE-type map used in the air model. The scale is inferred. |
| Throttle flow by pressure ratio | 0x295A6 | u16 | 14×12 | RAM 400033E2 × RAM 400033E4 | ×1.52588e-05 × | probable |  |
| Volumetric efficiency, set 1 | 0x29DDC | u16 | 19×20 | Engine speed × ? | ×3.05176e-05 × | probable | The mappack calls this "Wastegate Duty Cycle 1", but the code uses the first of these in the air model and all six share its layout. |
| Injection correction 1 (mappack) | 0x2A47E | u16 | 19×21 | Engine speed × Pedal | ×3.05176e-05 × | probable |  |
| Volumetric efficiency, set 2 | 0x2C324 | u16 | 19×20 | Engine speed × ? | ×3.05176e-05 × | probable | The mappack calls this "Wastegate Duty Cycle 2", but the code uses the first of these in the air model and all six share its layout. |
| Volumetric efficiency, set 3 | 0x2C620 | u16 | 19×20 | Engine speed × ? | ×3.05176e-05 × | probable | The mappack calls this "Wastegate Duty Cycle 3", but the code uses the first of these in the air model and all six share its layout. |
| Volumetric efficiency, set 4 | 0x2C91C | u16 | 19×20 | Engine speed × ? | ×3.05176e-05 × | probable | The mappack calls this "Wastegate Duty Cycle 4", but the code uses the first of these in the air model and all six share its layout. |
| Volumetric efficiency, set 5 | 0x2CC18 | u16 | 19×20 | Engine speed × ? | ×3.05176e-05 × | probable | The mappack calls this "Wastegate Duty Cycle 5", but the code uses the first of these in the air model and all six share its layout. |
| Volumetric efficiency, set 6 | 0x2CF14 | u16 | 19×20 | Engine speed × ? | ×3.05176e-05 × | probable | The mappack calls this "Wastegate Duty Cycle 6", but the code uses the first of these in the air model and all six share its layout. |
| Air flow map (23 × 14) | 0x34BF8 | u16 | 14×23 | RAM 40002F44 × ? | raw | probable |  |
| Air flow map (23 × 21) | 0x34E80 | u16 | 21×23 | RAM 40002F0C × ? | raw | probable |  |

## Exhaust temperature & catalyst

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Exhaust temperature base | 0x3805C | s16 | 33×17 | Load × Engine speed | raw | probable | Probably the modelled exhaust temperature by rpm and load. It decides when high-load enrichment starts, so lowering it removes protection. |

## Cooling & fan

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Fan request 1 | 0x24A10 | u16 | 10 | RAM 400032F8 | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 2 | 0x24A3C | u16 | 10 | RAM 4000330C | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 3 | 0x24A52 | u16 | 10 | ? | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 4 | 0x24A68 | u16 | 10 | RAM 40003300 | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 5 | 0x24A7E | u16 | 10 | RAM 40003306 | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 6 | 0x24A94 | u16 | 10 | RAM 4000330A | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 7 | 0x24AAA | u16 | 10 | RAM 400032FE | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 8 | 0x24AC0 | u16 | 10 | RAM 40003304 | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 9 | 0x24AD6 | u16 | 10 | RAM 40003308 | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 10 | 0x24AEC | u16 | 10 | RAM 40003302 | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan request 11 | 0x24B0C | u16 | 10 | RAM 400032FA | ×0.00305176 % | probable | Fan duty against a temperature, inferred from its range. |
| Fan temperature threshold 1 | 0x3EFEE | s16 | 5 | RAM 40003318 | ×0.0078125 °C | probable |  |
| Fan temperature threshold 2 | 0x3EFFA | s16 | 5 | RAM 40003318 | ×0.0078125 °C | probable |  |
| Fan temperature threshold 3 | 0x3F006 | s16 | 5 | RAM 40003318 | ×0.0078125 °C | probable |  |

## Cruise & vehicle speed

| Setting | Address | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|
| Top-speed fuel cut | 0x22E9C | u16 | ×0.0078125 km/h | traced | Fuel is cut above this speed, abruptly. Stock is 512 km/h, the highest value it can hold, which means off. |
| Top-speed fuel returns | 0x22E9E | u16 | ×0.0078125 km/h | traced | Fuel returns below this speed. Stock 250 km/h. If you turn the cut on, set this a few km/h below it. |
| Moving threshold | 0x2031E | u16 | ×0.0078125 km/h | probable | Above this the car counts as moving. It ends the standstill limiter. |

## Sensors

| Table | Address | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|
| Coolant sensor curve | 0x200BE | s16 | 27 | RAM 4000D786 | ×0.0078125 °C | probable |  |
| Coolant sensor curve 2 | 0x200F6 | s16 | 27 | ? | ×0.0078125 °C | probable |  |
| Intake air sensor curve | 0x201AA | s16 | 21 | ? | ×0.0078125 °C | probable |  |
| Temperature sensor curve 1 | 0x20200 | s16 | 21 | ? | ×0.0078125 °C | probable |  |
| Temperature sensor curve 2 | 0x20274 | s16 | 21 | ? | ×0.0078125 °C | probable |  |
| Temperature sensor curve 4 | 0x20676 | s16 | 21 | RAM 40005202 | ×0.0078125 °C | probable |  |
| Temperature sensor curve 3 | 0x206C4 | s16 | 17 | ? | ×0.0078125 °C | probable |  |

## Inputs (RAM variables)

| RAM | Meaning | Scale | Sure? | Note |
|---|---|---|---|---|
| 40001A70 | Time since start | ×1 s | probable |  |
| 40001AAA | Coolant temp | ×0.0078125 °C | probable | Copy of coolant temperature. |
| 40001AF2 | Modelled exhaust temp | ×0.125 °C | probable | Scale inferred from its points (200 to 1200). |
| 40001CB8 | Time 1CB8 | ×1 s | unknown |  |
| 400030A0 | Boost error | ×0.0625 kPa | probable |  |
| 400030CE | Boost over ambient | ×0.0625 kPa | probable |  |
| 400030D0 | Boost demand | ×0.0625 kPa | probable |  |
| 4000310A | Coolant temp | ×0.0078125 °C | probable | Copy of coolant temperature. |
| 400031E0 | Charge temp | ×0.0078125 °C | probable |  |
| 400031EC | Charge temp | ×0.0078125 °C | probable |  |
| 40003248 | Cruise speed error | ×0.0078125 km/h | probable |  |
| 40003270 | Coolant temp | ×0.0078125 °C | probable | Copy of coolant temperature. |
| 40003276 | Coolant temp | ×0.0078125 °C | probable | Copy of coolant temperature. |
| 40003396 | Temperature 3396 | ×0.0078125 °C | probable | A temperature; source not identified. |
| 400033A6 | Temperature 33A6 | ×0.0078125 °C | probable | A temperature; source not identified. |
| 40003402 | Barometric pressure | ×0.00390625 kPa | traced |  |
| 40003428 | Pressure 3428 | ×0.00390625 kPa | probable | A pressure near the manifold; not identified further. |
| 4000342A | Pressure 342A | ×0.00390625 kPa | probable | A pressure near the manifold; not identified further. |
| 4000342C | Pressure 342C | ×0.00390625 kPa | probable | A pressure near the manifold; not identified further. |
| 40003436 | Pressure 3436 | ×0.00390625 kPa | probable | A pressure near the manifold; not identified further. |
| 40003530 | Temperature 3530 | ×0.0078125 °C | probable | A temperature; source not identified. |
| 40003540 | Charge temp | ×0.0078125 °C | probable |  |
| 40003544 | Charge temp | ×0.0078125 °C | probable |  |
| 40003584 | Pedal or throttle | ×0.00305176 % | probable |  |
| 400041EA | Spark efficiency loss | ×0.00305176 % | probable |  |
| 400041EE | Spark retard | ×0.0078125 ° | probable |  |
| 400043D6 | Idle target | ×0.125 rpm | probable |  |
| 400043E2 | Speed error | ×0.125 rpm | probable |  |
| 40004528 | Knock learning | ×0.00305176 % | probable | Blends the two spark maps. |
| 400045E2 | Coolant temp | ×0.0078125 °C | traced |  |
| 400045E4 | Engine speed | ×0.125 rpm | probable |  |
| 40004740 | Battery voltage | ×0.00152588 % | probable | Ratiometric; not scaled to volts. |
| 40004847 | Gear | raw | traced | 0 = 1st … 5 = 6th, 9 = neutral. |
| 40004854 | Engine speed | ×0.125 rpm | traced | Raw / 8. |
| 4000488C | Load | ×0.00390625 % | probable | Relative load, raw / 256. |
| 400048AC | Temperature 48AC | ×0.0078125 °C | probable | A temperature; source not identified. |
| 400048B2 | Load | ×0.00390625 % | probable | Relative load, raw / 256. |
| 400048E4 | Coolant temp | ×0.0078125 °C | probable | Copy of coolant temperature. |
| 400049BE | Pedal or throttle | ×0.00305176 % | probable |  |
| 400049F0 | Pedal | ×0.00305176 % | traced |  |
| 40004A42 | Driver request | ×0.00305176 % | probable |  |
| 40004A52 | Speed threshold | ×0.125 rpm | probable |  |
| 40004A56 | Speed error | ×0.125 rpm | probable |  |
| 40004A66 | Load | ×0.00390625 % | probable | Relative load, raw / 256. |
| 40004B3E | Load | ×0.00390625 % | traced | Relative load, raw / 256. Goes to 200 %. |
| 40004B40 | Load | ×0.00390625 % | traced | Relative load, raw / 256. Goes to 200 %. |
| 40004BFC | Torque fraction | ×0.00305176 % | probable |  |
| 40004C64 | Engine speed | ×0.125 rpm | probable |  |
| 40004C72 | Speed error | ×0.125 rpm | probable |  |
| 40004D14 | Engine speed | ×0.125 rpm | probable |  |
| 40004D24 | Speed error | ×0.125 rpm | probable |  |
| 40004E54 | Gearbox or oil temp | ×0.0078125 °C | probable | Used by the gearbox drag tables. |
| 40004EB4 | Cam position | ×0.0078125 ° | probable |  |
| 40004EEA | Load | ×0.00390625 % | probable | Relative load, raw / 256. |
| 4000513E | Charge temp | ×0.0078125 °C | probable |  |
| 40005158 | Temperature 5158 | ×0.0078125 °C | probable | A temperature; source not identified. |
| 40005192 | Coolant temp | ×0.0078125 °C | traced |  |
| 40005196 | Coolant temp 2 | ×0.0078125 °C | probable | Copy of coolant temperature, possibly captured at start. |
| 400052B8 | Intake air temp | ×0.0078125 °C | probable |  |
| 400052BC | Temperature 52BC | ×0.0078125 °C | probable | A temperature; source not identified. |
| 4000530E | Battery voltage | ×0.00152588 % | probable | Ratiometric; not scaled to volts. |
| 40005310 | Battery voltage | ×0.00152588 % | probable | Ratiometric; not scaled to volts. |
| 40005346 | Manifold pressure | ×0.00390625 kPa | traced |  |
| 40005420 | Engine speed | ×0.125 rpm | traced | Raw / 8. |
| 400054BC | Pedal or throttle | ×0.00305176 % | probable |  |
| 400054C2 | Pedal or throttle | ×0.00305176 % | probable |  |
| 400054DA | Pedal or throttle | ×0.00305176 % | probable |  |
| 400054F4 | Vehicle speed | ×0.0078125 km/h | traced |  |
| 400054FA | Pedal or throttle | ×0.00305176 % | probable |  |
| 4000556E | Vehicle speed | ×0.0078125 km/h | traced |  |
| 4000617E | Engine speed | ×0.125 rpm | probable |  |
