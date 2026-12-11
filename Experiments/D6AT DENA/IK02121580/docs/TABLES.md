# Named tables and settings

Generated from the editor's `defs.json` by `ECU Editor/src/table_list.py`; do not edit by hand. Addresses are file offsets of the first data cell. "Traced" means the code was followed; "probable" means inferred. The unnamed tables are in [all_tables.csv](all_tables.csv).

## Shift points

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Overspeed limit 2>1 | 0x10BDB2 | 0x10BC9E | u16 | ×0.0078125 km/h | probable | Top speed allowed for this downshift. It protects the engine and gearbox; leave it alone. |
| Overspeed limit 3>2 | 0x10BDB4 | 0x10BCA0 | u16 | ×0.0078125 km/h | probable | Top speed allowed for this downshift. It protects the engine and gearbox; leave it alone. |
| Overspeed limit 4>3 | 0x10BDB6 | 0x10BCA2 | u16 | ×0.0078125 km/h | probable | Top speed allowed for this downshift. It protects the engine and gearbox; leave it alone. |
| Overspeed limit 5>4 | 0x10BDB8 | 0x10BCA4 | u16 | ×0.0078125 km/h | probable | Top speed allowed for this downshift. It protects the engine and gearbox; leave it alone. |
| Overspeed limit 6>5 | 0x10BDBA | 0x10BCA6 | u16 | ×0.0078125 km/h | probable | Top speed allowed for this downshift. It protects the engine and gearbox; leave it alone. |

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| 2>1 downshift speed | 0x10B4CE | 0x10B3BA | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |
| 3>2 downshift speed | 0x10B5AE | 0x10B49A | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |
| 4>3 downshift speed | 0x10B68E | 0x10B57A | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |
| 5>4 downshift speed | 0x10B76E | 0x10B65A | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |
| 6>5 downshift speed | 0x10B84E | 0x10B73A | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |
| 1>2 upshift speed | 0x10B92E | 0x10B81A | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |
| 2>3 upshift speed | 0x10BA0E | 0x10B8FA | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |
| 3>4 upshift speed | 0x10BAEE | 0x10B9DA | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |
| 4>5 upshift speed | 0x10BBCE | 0x10BABA | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |
| 5>6 upshift speed | 0x10BCAE | 0x10BB9A | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced |  |

## Converter lockup

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Lockup gear 2 - full lock: release below | 0x116D24 | 0x114F84 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 2 - open: engage above | 0x116E04 | 0x115064 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 2 - slip: go to full lock above | 0x116EE4 | 0x115144 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 2 - slip: release below | 0x116FC4 | 0x115224 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 3 - full lock: release below | 0x1170A4 | 0x115304 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 3 - open: engage above | 0x117184 | 0x1153E4 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 3 - slip: go to full lock above | 0x117264 | 0x1154C4 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 3 - slip: release below | 0x117344 | 0x1155A4 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 4 - full lock: release below | 0x117424 | 0x115684 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 4 - open: engage above | 0x117504 | 0x115764 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 4 - slip: go to full lock above | 0x1175E4 | 0x115844 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 4 - slip: release below | 0x1176C4 | 0x115924 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 5 - full lock: release below | 0x1177A4 | 0x115A04 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 5 - open: engage above | 0x117884 | 0x115AE4 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 5 - slip: go to full lock above | 0x117964 | 0x115BC4 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 5 - slip: release below | 0x117A44 | 0x115CA4 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 6 - full lock: release below | 0x117B24 | 0x115D84 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 6 - open: engage above | 0x117C04 | 0x115E64 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 6 - slip: go to full lock above | 0x117CE4 | 0x115F44 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |
| Lockup gear 6 - slip: release below | 0x117DC4 | 0x116024 | u16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | 255 km/h means never. |

## Speed offsets

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Condition 2 threshold | 0x122ED4 | 0x1214B0 | u16 | raw | traced | Above this the "high" offset maps are used, otherwise the "low" ones. What it is compared with is not known. |

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Offset cond.1: 2>1 shift speed | 0x113B60 | 0x111FE4 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: 3>2 shift speed | 0x113BC0 | 0x112044 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: 4>3 shift speed | 0x113C20 | 0x1120A4 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: 5>4 shift speed | 0x113C80 | 0x112104 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: 6>5 shift speed | 0x113CE0 | 0x112164 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: lockup, unused copy, gear 2 | 0x113D40 | 0x1121C4 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.1: lockup, unused copy, gear 3 | 0x113DA0 | 0x112224 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.1: lockup, unused copy, gear 4 | 0x113E00 | 0x112284 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.1: lockup, unused copy, gear 5 | 0x113E60 | 0x1122E4 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.1: lockup, unused copy, gear 6 | 0x113EC0 | 0x112344 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.1: lockup speed, gear 2 | 0x113F20 | 0x1123A4 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: lockup speed, gear 3 | 0x113F80 | 0x112404 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: lockup speed, gear 4 | 0x113FE0 | 0x112464 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: 1>2 shift speed | 0x114040 | 0x1124C4 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: 2>3 shift speed | 0x1140A0 | 0x112524 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: 3>4 shift speed | 0x114100 | 0x112584 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Weight curve cond.1 (1) | 0x114160 | 0x1125E4 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (2) | 0x11416A | 0x1125EE | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (3) | 0x114174 | 0x1125F8 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (4) | 0x11417E | 0x112602 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (5) | 0x114188 | 0x11260C | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (6) | 0x114192 | 0x112616 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (7) | 0x11419C | 0x112620 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (8) | 0x1141A6 | 0x11262A | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (9) | 0x1141B0 | 0x112634 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (10) | 0x1141BA | 0x11263E | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (11) | 0x1141C4 | 0x112648 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (12) | 0x1141CE | 0x112652 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (13) | 0x1141D8 | 0x11265C | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (14) | 0x1141E2 | 0x112666 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (15) | 0x1141EC | 0x112670 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (16) | 0x1141F6 | 0x11267A | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (17) | 0x114200 | 0x112684 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (18) | 0x11420A | 0x11268E | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (19) | 0x114214 | 0x112698 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Weight curve cond.1 (20) | 0x11421E | 0x1126A2 | u8 | 10 | RAM FFF81204 | raw | traced | Scales one of the condition 1 offsets: 255 is nearly all of it, 0 none. |
| Offset cond.3: map at 0x114254 | 0x114254 | 0x1126D8 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114334 | 0x114334 | 0x1127B8 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114414 | 0x114414 | 0x112898 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x1144F4 | 0x1144F4 | 0x112978 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x1145D4 | 0x1145D4 | 0x112A58 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x1146B4 | 0x1146B4 | 0x112B38 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114794 | 0x114794 | 0x112C18 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114874 | 0x114874 | 0x112CF8 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114954 | 0x114954 | 0x112DD8 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114A34 | 0x114A34 | 0x112EB8 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114B14 | 0x114B14 | 0x112F98 | s16 | 10×16 | Temperature 2 × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114C54 | 0x114C54 | 0x1130D8 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114D34 | 0x114D34 | 0x1131B8 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114E14 | 0x114E14 | 0x113298 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114EF4 | 0x114EF4 | 0x113378 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x114FD4 | 0x114FD4 | 0x113458 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x1150B4 | 0x1150B4 | 0x113538 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x115194 | 0x115194 | 0x113618 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x115274 | 0x115274 | 0x1136F8 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.3: map at 0x115354 | 0x115354 | 0x1137D8 | s16 | 7×16 | Drive mode × Pedal | ×0.0078125 km/h | probable | All zero in both stock files, so it does nothing as delivered. |
| Offset cond.1: lockup speed, gear 5 | 0x122D54 | 0x121330 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: lockup speed, gear 6 | 0x122DB4 | 0x121390 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: 4>5 shift speed | 0x122E14 | 0x1213F0 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.1: 5>6 shift speed | 0x122E74 | 0x121450 | s16 | 3×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 1 is active, scaled by its weight curve at 0x114160 onward. The trigger is not known. |
| Offset cond.2 low: lockup, unused copy, gear 2 | 0x122ED6 | 0x1214B2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 low: lockup, unused copy, gear 3 | 0x122F96 | 0x121572 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 low: lockup, unused copy, gear 4 | 0x123056 | 0x121632 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 low: lockup, unused copy, gear 5 | 0x123116 | 0x1216F2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 low: lockup, unused copy, gear 6 | 0x1231D6 | 0x1217B2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 low: 1>2 shift speed | 0x123296 |  | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: 2>3 shift speed | 0x123356 | 0x121872 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: 3>4 shift speed | 0x123416 | 0x121932 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: 4>5 shift speed | 0x1234D6 | 0x1219F2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: 5>6 shift speed | 0x123596 | 0x121AB2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: lockup, unused copy, gear 2 | 0x123656 | 0x121B72 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 high: lockup, unused copy, gear 3 | 0x123716 | 0x121C32 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 high: lockup, unused copy, gear 4 | 0x1237D6 | 0x121CF2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 high: lockup, unused copy, gear 5 | 0x123896 | 0x121DB2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 high: lockup, unused copy, gear 6 | 0x123956 | 0x121E72 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Calculated by the TCU but never read, so it does nothing. |
| Offset cond.2 high: 1>2 shift speed | 0x123A16 |  | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: 2>3 shift speed | 0x123AD6 | 0x121F32 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: 3>4 shift speed | 0x123B96 | 0x121FF2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: 4>5 shift speed | 0x123C56 | 0x1220B2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: 5>6 shift speed | 0x123D16 | 0x122172 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: 2>1 shift speed | 0x123DD6 |  | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: 3>2 shift speed | 0x123E96 | 0x122232 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: 4>3 shift speed | 0x123F56 | 0x1222F2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: 5>4 shift speed | 0x124016 | 0x1223B2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: 6>5 shift speed | 0x1240D6 | 0x122472 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: 2>1 shift speed | 0x124196 |  | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: 3>2 shift speed | 0x124256 | 0x122532 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: 4>3 shift speed | 0x124316 | 0x1225F2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: 5>4 shift speed | 0x1243D6 | 0x1226B2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: 6>5 shift speed | 0x124496 | 0x122772 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: lockup speed, gear 2 | 0x124556 | 0x122832 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: lockup speed, gear 3 | 0x124616 | 0x1228F2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: lockup speed, gear 4 | 0x1246D6 | 0x1229B2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: lockup speed, gear 5 | 0x124796 | 0x122A72 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 low: lockup speed, gear 6 | 0x124856 | 0x122B32 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: lockup speed, gear 2 | 0x124916 | 0x122BF2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: lockup speed, gear 3 | 0x1249D6 | 0x122CB2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: lockup speed, gear 4 | 0x124A96 | 0x122D72 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: lockup speed, gear 5 | 0x124B56 | 0x122E32 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |
| Offset cond.2 high: lockup speed, gear 6 | 0x124C16 | 0x122EF2 | s16 | 6×16 | Drive mode × Pedal | ×0.0078125 km/h | traced | Added while condition 2 is active: the "high" map when the measured value is above the threshold at 0x122ED4, otherwise "low". The trigger is not known. |

## Gear permission

| Setting | Address | Old build | Type | Scale | Sure? | Note |
|---|---|---|---|---|---|---|
| Speed set 1, value 1 | 0x116BAE | 0x114E0E | u16 | ×0.0078125 km/h | unknown | Read one by one in the gear-selection code; probably for manual mode. |
| Speed set 1, value 2 | 0x116BB0 | 0x114E10 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 1, value 3 | 0x116BB2 | 0x114E12 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 1, value 4 | 0x116BB4 | 0x114E14 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 1, value 5 | 0x116BB6 | 0x114E16 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 2, value 1 | 0x116BB8 | 0x114E18 | u16 | ×0.0078125 km/h | unknown | Read one by one in the gear-selection code; probably for manual mode. |
| Speed set 2, value 2 | 0x116BBA | 0x114E1A | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 2, value 3 | 0x116BBC | 0x114E1C | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 2, value 4 | 0x116BBE | 0x114E1E | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 2, value 5 | 0x116BC0 | 0x114E20 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 3, value 1 | 0x116BC2 | 0x114E22 | u16 | ×0.0078125 km/h | unknown | Read one by one in the gear-selection code; probably for manual mode. |
| Speed set 3, value 2 | 0x116BC4 | 0x114E24 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 3, value 3 | 0x116BC6 | 0x114E26 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 3, value 4 | 0x116BC8 | 0x114E28 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 3, value 5 | 0x116BCA | 0x114E2A | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 3, value 6 | 0x116BCC | 0x114E2C | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 4, value 1 | 0x116BCE | 0x114E2E | u16 | ×0.0078125 km/h | unknown | Read one by one in the gear-selection code; probably for manual mode. |
| Speed set 4, value 2 | 0x116BD0 | 0x114E30 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 4, value 3 | 0x116BD2 | 0x114E32 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 4, value 4 | 0x116BD4 | 0x114E34 | u16 | ×0.0078125 km/h | unknown |  |
| Speed set 4, value 5 | 0x116BD6 | 0x114E36 | u16 | ×0.0078125 km/h | unknown |  |

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Gear permission matrix 6x6 | 0x116B84 | 0x114DE4 | u8 | 6×6 | RAM FFF83337 × RAM FFF82D0A | raw | probable |  |

## Line pressure

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Line pressure map 1 (torque x state) | 0x112974 | 0x110D44 | u16 | 15×12 | Torque B × RAM FFF82FCA | raw | probable |  |
| Line pressure map 2 (torque x state) | 0x112ADC | 0x110EAC | u16 | 15×10 | Torque B × RAM FFF82FCA | raw | probable |  |

## Torque to clutch pressure

| Table | Address | Old build | Type | Size | Axes | Scale | Sure? | Note |
|---|---|---|---|---|---|---|---|---|
| Torque to clutch pressure map | 0x120342 | 0x11E640 | u16 | 15×6 | ? × Turbine speed | raw | probable |  |

## Inputs (RAM variables)

| RAM | Meaning | Scale | Sure? | Note |
|---|---|---|---|---|
| FFF811E8 | Turbine speed | ×0.25 rpm | probable | Inferred from its points, not traced. |
| FFF8120E | Speed 120E | ×0.25 rpm | probable | Inferred from its points, not traced. |
| FFF812A4 | Torque A | ×0.1 Nm | probable | Inferred from its points, not traced. |
| FFF812A8 | Torque B | ×0.1 Nm | probable | Inferred from its points, not traced. |
| FFF8190C | Speed 190C | ×0.25 rpm | probable | Inferred from its points, not traced. |
| FFF8190E | Speed 190E | ×0.25 rpm | probable | Inferred from its points, not traced. |
| FFF81998 | Speed 1998 | ×0.25 rpm | probable | Inferred from its points, not traced. |
| FFF819A6 | Speed 19A6 | ×0.25 rpm | probable | Inferred from its points, not traced. |
| FFF81FBC | Speed 1FBC | ×0.25 rpm | probable | Inferred from its points, not traced. |
| FFF82006 | Speed 2006 | ×0.25 rpm | probable | Inferred from its points, not traced. |
| FFF82010 | Pedal or throttle | ×0.0015259 % | probable | Inferred from its points, not traced. |
| FFF820FE | Output speed | ×0.25 rpm | probable | Inferred from its points, not traced. |
| FFF82100 | Vehicle speed | ×0.0078125 km/h | probable | Inferred from its points, not traced. |
| FFF82CD1 | Temperature 2 | ×0.75 -48 °C | probable | Inferred from its points, not traced. |
| FFF82CD2 | Temperature 2 | ×0.75 -48 °C | probable | Inferred from its points, not traced. |
| FFF82D2F | Pedal | ×0.392157 % | traced |  |
| FFF82EE5 | Drive mode | raw | traced | Seen in the code: 0, 2, 3, 4 and 5. Mode 0 is probably normal driving; the others are not identified. |
| FFF8305C | Oil temp | ×0.75 -48 °C | probable | Inferred from its points, not traced. |
