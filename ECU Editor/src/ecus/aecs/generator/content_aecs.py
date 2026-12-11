"""Curated AECS names, scales and notes. Table keys are HEADER addresses (the data starts a few bytes later).
Confidence: v = traced in code, p = probable, u = unknown."""
RPM = (1/8, 0, 'rpm', 0); T128 = (1/128, 0, '°C', 1); KPA = (1/256, 0, 'kPa', 1); KPA7 = (1/128, 0, 'kPa', 1)
PC15 = (100/32768, 0, '%', 1); X15 = (1/32768, 0, '×', 3); PC16 = (100/65536, 0, '%', 2); NM = (1/16, 0, 'Nm', 1)
AFR = (1/2048, 0, 'AFR', 2); AFR8 = (1/8, 0, 'AFR', 2); LAM = (1/128, 0, 'λ', 3); SPK = (.5, 10, '°', 1); DSPK = (.5, 0, '°', 1)
KMH = (1/128, 0, 'km/h', 1); LOAD = (1/256, 0, '%', 1); RATIO = (1/8192, 0, 'ratio', 2); RAW = (1, 0, '', 0)
VARS = {}
def v(name, unit, f, c, note, *ids):
    for i in ids: VARS['4000' + i] = (name, unit, f, 0, c, note)
v('Engine speed', 'rpm', 1/8, 'v', 'Raw / 8.', '5420', '4854')
v('Engine speed', 'rpm', 1/8, 'p', '', '4C64', '4D14', '45E4', '617E')
v('Load', '%', 1/256, 'v', 'Relative load, raw / 256. Goes to 200 %.', '4B40', '4B3E')
v('Load', '%', 1/256, 'p', 'Relative load, raw / 256.', '488C', '48B2', '4A66', '4EEA')
v('Manifold pressure', 'kPa', 1/256, 'v', '', '5346')
v('Barometric pressure', 'kPa', 1/256, 'v', '', '3402')
for i in ('342A', '342C', '3428'): v('Pressure ' + i, 'kPa', 1/256, 'p', 'A pressure near the manifold; not identified further.', i)
v('Coolant temp', '°C', 1/128, 'v', '', '5192', '45E2')
v('Coolant temp 2', '°C', 1/128, 'p', 'Copy of coolant temperature, possibly captured at start.', '5196')
v('Coolant temp', '°C', 1/128, 'p', 'Copy of coolant temperature.', '3276', '3270', '48E4', '1AAA', '310A')
v('Intake air temp', '°C', 1/128, 'p', '', '52B8')
v('Charge temp', '°C', 1/128, 'p', '', '513E', '3540', '3544', '31EC', '31E0')
for i in ('52BC', '5158', '3530', '48AC', '3396', '33A6'): v('Temperature ' + i, '°C', 1/128, 'p', 'A temperature; source not identified.', i)
v('Gearbox or oil temp', '°C', 1/128, 'p', 'Used by the gearbox drag tables.', '4E54')
v('Modelled exhaust temp', '°C', 1/8, 'p', 'Scale inferred from its points (200 to 1200).', '1AF2')
v('Vehicle speed', 'km/h', 1/128, 'v', '', '54F4', '556E')
v('Cruise speed error', 'km/h', 1/128, 'p', '', '3248')
v('Battery voltage', '%', 100/65536, 'p', 'Ratiometric; not scaled to volts.', '530E', '5310', '4740')
v('Gear', '', 1, 'v', '0 = 1st … 5 = 6th, 9 = neutral.', '4847')
v('Pedal', '%', 100/32768, 'v', '', '49F0')
v('Pedal or throttle', '%', 100/32768, 'p', '', '3584', '54BC', '54DA', '54C2', '54FA', '49BE')
v('Driver request', '%', 100/32768, 'p', '', '4A42')
v('Torque fraction', '%', 100/32768, 'p', '', '4BFC')
v('Knock learning', '%', 100/32768, 'p', 'Blends the two spark maps.', '4528')
v('Time since start', 's', 1, 'p', '', '1A70')
v('Time 1CB8', 's', 1, 'u', '', '1CB8')
v('Idle target', 'rpm', 1/8, 'p', '', '43D6')
v('Speed error', 'rpm', 1/8, 'p', '', '43E2', '4C72', '4D24', '4A56')
v('Speed threshold', 'rpm', 1/8, 'p', '', '4A52')
v('Boost demand', 'kPa', 1/16, 'p', '', '30D0')
v('Boost over ambient', 'kPa', 1/16, 'p', '', '30CE')
v('Boost error', 'kPa', 1/16, 'p', '', '30A0')
v('Pressure 3436', 'kPa', 1/256, 'p', 'A pressure near the manifold; not identified further.', '3436')
v('Spark efficiency loss', '%', 100/32768, 'p', '', '41EA')
v('Spark retard', '°', 1/128, 'p', '', '41EE')
v('Cam position', '°', 1/128, 'p', '', '4EB4')

GROUPS = [
('rev', 'Rev limiter', 'Two stages. The soft limit cuts torque first, so the car eases off; the hard limit cuts fuel. The soft limit acts on predicted rpm, so to feel the fuel cut it must sit well above it. The standstill cut only works below about 2 km/h, which makes it usable as a launch limiter.'),
('pedal', 'Pedal & throttle feel', 'The manual car is lazy for three reasons: a soft pedal map, a slow torque rise filter, and torque being dumped on lift-off. Change one at a time. Boost targets are the same in both files, so the turbo is not the cause.'),
('torque', 'Torque model & limits', 'Torque limits, friction and losses. The ECU has a torque safety monitor that has not been decoded, so watch for limp mode after changes here.'),
('spark', 'Ignition', 'Base maps A and B are blended by a learned knock value: A with good fuel, B after knock. Edit both. Degrees are shown as raw × 0.5 + 10, which is inferred; confirm it against a log.'),
('knock', 'Knock control', 'Tables read by the knock code, identified by area rather than one by one. Raising thresholds here can hide real knock.'),
('fuel', 'Fuel & lambda', 'Full-load fuelling is the high-load lambda map at 0x3BF5F. The base and power-enrichment maps are flat in stock form.'),
('trans', 'Start & transient fuel', 'Cranking, after-start and acceleration fuel. Identified by area and axes.'),
('turbo', 'Boost & turbo', 'Boost follows a target map and a wastegate base map. Raising the target also moves the overboost limit, because that is the higher of the target and a built-in map.'),
('idle', 'Idle speed', 'Idle target speeds and the idle controller.'),
('air', 'Air model', 'How the ECU estimates the air in the cylinders. Wrong values make fuel and torque wrong everywhere. Leave alone unless the hardware changed.'),
('etc', 'Electronic throttle', 'Throttle plate control and its sensors. Identified by area.'),
('cam', 'Cam timing', 'Variable valve timing controller. Identified by area.'),
('egt', 'Exhaust temperature & catalyst', 'Exhaust and catalyst temperature models, and probably the O2 heaters. Identified by area.'),
('cool', 'Cooling & fan', 'Radiator fan and coolant control. Inferred from the axes.'),
('oil', 'Oil temperature model', 'Probably an estimate of oil temperature from coolant, rpm, load and speed. Inferred from the axes.'),
('cruise', 'Cruise & vehicle speed', 'Speed-error controller and vehicle-speed filtering. The tables are inferred from the axes. There is a top-speed limiter, a fuel cut, but it is switched off in stock form.'),
('sens', 'Sensors', 'Curves that turn sensor voltages into temperatures and pressures.'),
('diag', 'Diagnostics', 'Thresholds used to set faults, probably including misfire detection. Identified by area.'),
('unk', 'Unidentified', 'Real tables with no known purpose. The ones near 0x6C000 may belong to the gas (CNG) fuel system, which is not confirmed.'),
]
# upper bound of header address -> group
_R = [(0x20700, 'sens'), (0x21A20, 'fuel'), (0x22980, 'trans'), (0x24900, 'fuel'), (0x24DC0, 'cool'), (0x24F00, 'etc'), (0x28270, 'torque'), (0x2AA20, 'air'), (0x2AAC0, 'spark'), (0x2C300, 'cam'), (0x2D500, 'air'),
      (0x2F3F0, 'cam'), (0x302D0, 'torque'), (0x33170, 'pedal'), (0x34B00, 'torque'), (0x35470, 'air'), (0x36560, 'turbo'), (0x36F00, 'oil'), (0x37220, 'rev'), (0x38004, 'pedal'), (0x38B00, 'egt'), (0x3B0C0, 'idle'),
      (0x3B400, 'torque'), (0x3C230, 'fuel'), (0x3E700, 'spark'), (0x3EFE0, 'unk'), (0x3F020, 'cool'), (0x3F0B0, 'air'), (0x3F0D0, 'torque'), (0x40000, 'turbo'), (0x66E00, 'unk'), (0x67400, 'diag'), (0x68500, 'unk'),
      (0x6A340, 'diag'), (0x6AA00, 'torque'), (0x6AD00, 'unk'), (0x6B000, 'etc'), (0x6BEE0, 'egt'), (0x6CEE0, 'unk'), (0x6D250, 'cruise'), (0x6D320, 'unk'), (0x6D34C, 'air'), (0x6D600, 'cool'), (0x6E100, 'etc'),
      (0x6ED80, 'diag'), (0x6EEB0, 'torque'), (0x6F1D0, 'etc'), (0x6FA00, 'unk'), (0x71400, 'knock'), (0x80000, 'unk')]
def group_of(a): return next(g for hi, g in _R if a < hi)

TAB = {}
def t(a, n, c='v', z=None, note=None, g=None, risk=None): TAB[a] = dict(n=n, c=c, z=z, note=note, g=g, risk=risk)
# ---- spark
t(0x3C3E8, 'Base spark A (good fuel)', 'v', SPK, '**The main spark map.** Used until the ECU learns knock, when it blends toward 0x3D746. Edit both together.', risk=2)
t(0x3D743, 'Base spark B (after knock)', 'v', SPK, 'Takes over as the knock learning value rises. Keep it at or below 0x3C3EB, because it is the safety net.', risk=2)
t(0x3C67B, 'Optimum spark (torque model)', 'v', SPK, 'Reference angle for the torque calculation. **Editing it does not move the spark**; it changes how much torque the ECU thinks it makes.', risk=1)
t(0x3CA40, 'Coolant spark correction', 'v', DSPK, risk=1)
t(0x3C8D9, 'Charge-temperature spark correction', 'v', DSPK, 'Takes spark out when the intake air is hot. It protects the engine from knock.', risk=2)
t(0x3C7FA, 'Charge-temperature spark correction (idle flag)', 'v', DSPK)
t(0x3CBF0, 'Spark added in power enrichment', 'v', DSPK, 'All zero in stock form, and power enrichment is never reached, so it does nothing.', risk=1)
t(0x3C567, 'Cranking spark 1', 'v', DSPK, 'Scale inferred; the offset is not confirmed.')
t(0x3C5F1, 'Cranking spark 2', 'v', DSPK, 'Scale inferred; the offset is not confirmed.')
t(0x3E562, 'Spark efficiency against retard', 'v', (1/128, 0, '×', 3))
t(0x3D8E6, 'Coil dwell', 'v', None, 'How long the coil charges. Too much overheats the coils. Units are not confirmed.', risk=1)
t(0x3D144, 'Dwell correction', 'p', X15)
t(0x3D3AA, 'Charge-temperature correction weight', 'p', X15)
t(0x359B2, 'Spark level that reduces boost', 'v', SPK, 'If the spark falls below this during high-load enrichment, the ECU lowers boost. **This is knock protection.** Leave it alone.', g='turbo', risk=2)
# ---- fuel
t(0x3BF5C, 'High-load lambda', 'v', LAM, '**The full-load fuel map.** 1.00 is stoichiometric and lower is richer; stock goes down to 0.66. It starts once the modelled exhaust temperature is high enough. Leaner values raise exhaust temperature and knock.', risk=2)
t(0x3BDE0, 'Weight of retard enrichment', 'v', (1/128, 0, '×', 3), risk=1)
t(0x3BD6E, 'Lambda change for spark retard', 'v', (1/32768, 0, 'λ', 3), risk=1)
t(0x3B75C, 'Base open-loop AFR', 'v', AFR8, 'Flat in stock form.', risk=2)
t(0x20B48, 'After-start AFR', 'v', AFR8)
t(0x246B9, 'Power enrichment AFR', 'v', AFR8, 'Flat 14.6 in stock form, and the threshold at 0x24651 is never reached.', risk=2)
t(0x2464E, 'Power enrichment threshold', 'v', None, '240 everywhere in stock form, which is never reached. Lowering it turns power enrichment on.', risk=1)
t(0x3B5FC, 'Cranking AFR', 'v', AFR)
t(0x3B6AA, 'Cranking AFR (alternate)', 'v', AFR)
t(0x20CDC, 'Richest AFR allowed', 'v', AFR, 'If the request is richer than this, the ECU also reduces boost.', risk=2)
t(0x20C86, 'Alternate AFR cap', 'v', AFR)
t(0x20A90, 'Hot-engine AFR', 'v', AFR, 'Used above about 124 °C coolant.', risk=2)
t(0x20A64, 'Power enrichment pedal offset (mappack)', 'p')
t(0x241AA, 'Injector flow against pressure', 'v', None, 'Change this for different injectors. Units are not confirmed.', risk=2)
t(0x2400C, 'Injector dead time', 'v', None, 'Pressure difference × battery voltage. Units are not confirmed.', risk=2)
t(0x23824, 'Injection timing', 'v', None, 'When in the cycle the injector fires. Scale not confirmed.')
t(0x23B16, 'Injection timing (alternate)', 'v')
t(0x23240, 'Injection timing offset 1', 'p')
t(0x23532, 'Injection timing offset 2', 'p')
t(0x3B958, 'Injection correction 3 (mappack)', 'p', (1/128, 0, '×', 3))
t(0x2092A, 'Altitude fuel factor', 'p', (1/128, 0, '×', 3))
t(0x23022, 'Overrun speed threshold A', 'p', RPM, 'An engine speed by coolant, next to the overrun fuel cut. Not traced further.')
t(0x23032, 'Overrun speed threshold B', 'p', RPM, 'An engine speed by coolant, next to the overrun fuel cut. Not traced further.')
# ---- turbo
t(0x3608A, 'Maximum boost target', 'v', KPA7, '**The main boost map**, in absolute kPa. Stock peaks at 183 kPa at 2800 rpm. A small pressure offset is added after it. Raise it only while watching fuel, knock and exhaust temperature.', risk=2)
t(0x361CA, 'Maximum compressor pressure ratio', 'v', RATIO, 'Caps boost by pressure ratio. Two ceilings, 0x35974 and 0x3599A, cap it again at 2.95.', risk=2)
t(0x35972, 'Pressure ratio ceiling 1', 'v', RATIO, risk=2)
t(0x35998, 'Pressure ratio ceiling 2', 'v', RATIO, risk=2)
t(0x355B0, 'Altitude boost reduction', 'v', (.5, 0, 'kPa', 1))
t(0x36282, 'Wastegate base duty', 'v', (100/4096, 0, '%', 1), 'Where the wastegate duty starts; a learned correction trims it. The mappack calls this "Boost Limiter (Linear)".', risk=2)
t(0x36486, 'Minimum boost estimate', 'v', None, 'Boost expected with the wastegate open. Units not confirmed.')
t(0x357A0, 'Wastegate feedback', 'v', None, 'All zero in stock form.')
t(0x35FF0, 'Pressure ratio temperature correction', 'v')
t(0x66F42, 'Overboost limit', 'v', KPA, 'Absolute pressure. The overboost check uses this or the boost target, whichever is higher, plus the margin.', 'turbo', 2)
t(0x6709C, 'Overboost limit (second check)', 'p', KPA, None, 'turbo', 2)
t(0x67376, 'Overboost margin 1', 'v', KPA, 'How far above the limit the fault trips. Stock 20 kPa.', 'turbo', 2)
t(0x6738A, 'Overboost margin 2', 'v', KPA, 'How far above the limit the fault trips. Stock 20 kPa.', 'turbo', 2)
t(0x251D8, 'Maximum load against rpm', 'p', LOAD, 'The mappack calls this "Boost Limiter". Its exact effect was not traced.', 'turbo', 2)
# ---- pedal
t(0x30340, 'Driver demand (pedal map)', 'v', PC15, '**The pedal map.** Share of the available torque requested for each pedal and rpm. Below 40 % pedal the manual asks for roughly half what the automatic does.', risk=1)
t(0x30B84, 'Driver demand (sport flag)', 'v', PC15, 'Used when flag 4000485E is set. Identical to the normal map in the manual file.', risk=1)
t(0x308B6, 'Driver demand (special mode)', 'v', PC15)
t(0x27494, 'Driver demand 4', 'p', PC15)
t(0x30E5E, 'Driver demand 5 (mappack: sport)', 'p', PC15)
t(0x307AC, 'Pedal shape', 'p', (1/512, 0, '%', 1), 'Four modes, one per row. The same in both files.')
t(0x32FBA, 'Torque rise filter', 'v', PC16, '**The main cause of lag getting back on the pedal.** The share of the remaining torque gap closed on each step, so bigger is faster. Used when 0x32FB8 is 1, as in the manual.', risk=1)
t(0x3302C, 'Torque rise filter (flag set)', 'v', PC16, 'Same job as 0x32FBE, used when flag 4000421A is set. Change both.', risk=1)
t(0x330C2, 'Rise filter gear factor 1', 'v', X15)
t(0x330D8, 'Rise filter gear factor 2', 'v', X15)
t(0x32BA6, 'Torque rise filter (automatic)', 'v', PC16, 'Only used when 0x32FB8 is 0.')
t(0x32E16, 'Torque rise filter 2 (automatic)', 'p', PC16)
t(0x378F6, 'Torque decay filter 1', 'v', PC16, 'How fast torque falls when you lift. Bigger is faster.')
t(0x379AA, 'Torque decay filter 2', 'v', PC16, 'How fast torque falls when you lift. Bigger is faster.')
t(0x37B6A, 'Torque decay step', 'v')
t(0x37E9E, 'Torque hold time after lift', 'v', None, 'In control steps.')
t(0x376CC, 'Torque kept after lift-off 1', 'v', NM, 'Caps the torque held when you lift. Higher keeps more air moving, and so more spool. The Nm scale is inferred.', risk=1)
t(0x377C2, 'Torque kept after lift-off 2', 'v', NM, 'Second set with the same layout as 0x376CC.', risk=1)
t(0x37CA4, 'Lift-off torque step 1', 'p')
t(0x37D9A, 'Lift-off torque step 2', 'p')
# ---- torque
t(0x3086E, 'Maximum torque against rpm', 'v', NM, 'The mappack calls this "Base Boost Limiter 1". The Nm scale is inferred.', 'torque', 2)
t(0x30892, 'Maximum torque against rpm 2', 'p', NM, 'The mappack calls this "Base Boost Limiter 2".', 'torque', 2)
t(0x2FF68, 'Torque losses', 'p', NM)
t(0x3437C, 'Drag torque 1 (automatic)', 'p', NM, 'All zero in the manual file.')
t(0x344CA, 'Drag torque 2 (automatic)', 'p', NM, 'All zero in the manual file.')
t(0x34618, 'Drag torque 3 (automatic)', 'p', NM, 'All zero in the manual file.')
# ---- idle
t(0x390CE, 'Idle target 1', 'p', RPM)
t(0x391C0, 'Idle target 2', 'p', RPM)
t(0x392B2, 'Idle target 3', 'p', RPM)
t(0x393A4, 'Idle speed adder 1', 'p', RPM)
t(0x3AEBC, 'Idle speed adder 2', 'p', RPM)
t(0x3AF0C, 'Idle speed against altitude', 'p', RPM)
t(0x3AF50, 'Idle speed against intake temp', 'p', RPM)
# ---- air
t(0x28EF4, 'Volumetric efficiency (rpm × load)', 'v', X15, 'A VE-type map used in the air model. The scale is inferred.', risk=2)
t(0x28C46, 'Air model correction', 'v', X15, risk=2)
t(0x288A0, 'Volumetric efficiency 1 (mappack)', 'p', X15, risk=2)
t(0x295A2, 'Throttle flow by pressure ratio', 'p', (1/65536, 0, '×', 3), risk=2)
t(0x2A47A, 'Injection correction 1 (mappack)', 'p', X15)
t(0x34E7C, 'Air flow map (23 × 21)', 'p', None, None, None, 2)
t(0x34BF4, 'Air flow map (23 × 14)', 'p', None, None, None, 2)
for k in range(6):
    t(0x29DD8 if not k else 0x2C320 + 0x2FC*(k-1), 'Volumetric efficiency, set %d' % (k+1), 'p', X15, 'The mappack calls this "Wastegate Duty Cycle %d", but the code uses the first of these in the air model and all six share its layout.' % (k+1), 'air', 2)
# ---- sensors, fan, egt, rev
for a, n in ((0x200BC, 'Coolant sensor curve'), (0x200F4, 'Coolant sensor curve 2'), (0x201A8, 'Intake air sensor curve'), (0x201FE, 'Temperature sensor curve 1'), (0x20272, 'Temperature sensor curve 2'), (0x206C2, 'Temperature sensor curve 3'), (0x20674, 'Temperature sensor curve 4')): t(a, n, 'p', T128)
for k, a in enumerate((0x24A0E, 0x24A3A, 0x24A50, 0x24A66, 0x24A7C, 0x24A92, 0x24AA8, 0x24ABE, 0x24AD4, 0x24AEA, 0x24B0A)): t(a, 'Fan request %d' % (k+1), 'p', PC15, 'Fan duty against a temperature, inferred from its range.')
for k, a in enumerate((0x3EFEC, 0x3EFF8, 0x3F004)): t(a, 'Fan temperature threshold %d' % (k+1), 'p', T128)
t(0x36FA2, 'Rev limiter gain by gear 1', 'p')
t(0x370C6, 'Rev limiter gain by gear 2', 'p')
t(0x3720C, 'Rev limiter throttle factor', 'p', PC16)
t(0x38058, 'Exhaust temperature base', 'p', None, 'Probably the modelled exhaust temperature by rpm and load. It decides when high-load enrichment starts, so lowering it removes protection.', risk=2)

PAR = []
def p(a, ty, n, g, z=RAW, c='v', note=''): PAR.append((a, ty, n, g, z, c, note))
p(0x22E98, 'u16', 'Hard fuel cut', 'rev', RPM, 'v', 'Fuel is cut above this speed.')
p(0x22E9A, 'u16', 'Fuel cut resumes', 'rev', RPM, 'v', 'Fuel returns below this. A bigger gap gives a harsher, slower bounce.')
p(0x36F14, 'u16', 'Soft limit', 'rev', RPM, 'v', 'Torque is reduced from here, before the fuel cut. Put it about 700 rpm above the fuel cut to feel only the cut.')
p(0x371EC, 'u16', 'Soft limit (sustained)', 'rev', RPM, 'v', 'Set it the same as the soft limit.')
p(0x36F16, 'u16', 'Neutral soft limit, start', 'rev', RPM)
p(0x36F1E, 'u16', 'Neutral soft limit, long term', 'rev', RPM)
p(0x22EA6, 'u16', 'Standstill fuel cut (launch)', 'rev', RPM, 'v', 'Only works below about 2 km/h, so it can act as a launch limiter. If the speed signal fails it also caps the engine while driving.')
p(0x22EA4, 'u16', 'Standstill fuel cut resumes', 'rev', RPM)
p(0x22EA0, 'u16', 'Fault fuel cut', 'rev', RPM, 'v', 'Used after certain faults. Leave it alone.')
p(0x371EE, 'u16', 'Overheat torque limit', 'rev', RPM, 'v', 'Applies when a temperature passes 140 °C. Leave it alone.')
p(0x371F0, 'u16', 'Sensor fault torque limit', 'rev', RPM, 'v', 'Leave it alone.')
p(0x647B6, 'u16', 'External limit', 'rev', RPM, 'p', 'Probably requested by the gearbox.')
p(0x36F24, 'u16', 'Speed for the in-gear limit', 'rev', KMH, 'p', 'Above this speed the in-gear limit applies instead of the neutral one.')
p(0x36F18, 'u16', 'Neutral limit delay', 'rev', RAW, 'p', 'Time before the neutral limit ramps down. Description from the mappack.')
p(0x36F20, 'u16', 'Neutral governor offset', 'rev', RPM, 'p', 'Description from the mappack.')
p(0x36F22, 'u16', 'Neutral ramp step', 'rev', RPM, 'p', 'Taken off the limit at each step. Description from the mappack.')
p(0x36F40, 'u16', 'Limiter gain', 'rev', RAW, 'p', 'Description from the mappack.')
p(0x36F42, 'u16', 'Limiter minimum gain', 'rev', RAW, 'p')
p(0x36F44, 'u16', 'Limiter I gain', 'rev', RAW, 'p')
p(0x36F46, 'u16', 'Limiter P gain', 'rev', RAW, 'p', 'Larger makes the soft limiter sharper.')
p(0x37E9D, 'u8', 'Clutch skips lift-off decay', 'pedal', RAW, 'v', '1 drops torque at once when the clutch is pressed; 0 lets it decay. 0 holds slightly more air on a quick shift but risks the revs flaring.')
p(0x32FB8, 'u8', 'Rise filter type', 'pedal', RAW, 'v', '1 uses the rpm × pedal filter (manual); 0 uses the gear filter (automatic).')
p(0x2F6ED, 'u8', 'Gearbox type', 'torque', RAW, 'p', '0 manual, 1 automatic. Do not change it.')
p(0x359B0, 'u16', 'Lowest boost after a soft cut', 'turbo', (100/16384, 0, '%', 0), 'v', 'How far boost may fall when spark is retarded or fuel is very rich. Stock 70 %.')
p(0x3561C, 'u16', 'Maximum wastegate duty', 'turbo', (100/4096, 0, '%', 1))
p(0x67212, 'u16', 'Overboost margin (third value)', 'turbo', KPA, 'v', 'Change it together with both margin tables.')
p(0x22E9C, 'u16', 'Top-speed fuel cut', 'cruise', KMH, 'v', 'Fuel is cut above this speed, abruptly. Stock is 512 km/h, the highest value it can hold, which means off.')
p(0x22E9E, 'u16', 'Top-speed fuel returns', 'cruise', KMH, 'v', 'Fuel returns below this speed. Stock 250 km/h. If you turn the cut on, set this a few km/h below it.')
p(0x2031E, 'u16', 'Moving threshold', 'cruise', KMH, 'p', 'Above this the car counts as moving. It ends the standstill limiter.')
p(0x3C0D6, 's16', 'Enrichment exhaust threshold A', 'fuel', (1/16, 0, '°C', 0), 'p', 'High-load enrichment starts when the modelled exhaust temperature passes this. The scale is inferred. Raising it removes protection.')
p(0x3C0DC, 's16', 'Enrichment exhaust threshold B', 'fuel', (1/16, 0, '°C', 0), 'p', 'Second condition for the same enrichment.')
