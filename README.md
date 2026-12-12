# ECU tuning

Reverse engineering of two engine ECUs and a gearbox computer, and the editor built from it.

```
ecu tuning/
  ECU Editor/                 the editor: open ECU_Editor.html and drop a .bin in
  Experiments/
    AECS DENA/
      EF7_WithVacum_34A8T4P38B/
        bins/                 dumps as read, and the mappack
        docs/                 findings, by topic
        re tools and setup/   scripts, setup guide, disassembly
    KESENS/
      207_2001BA0095/         same layout
    D6AT DENA/
      IK02121580/             same layout: the automatic gearbox
```

| I want to… | Go to |
|---|---|
| Edit a bin | [ECU Editor/ECU_Editor.html](ECU%20Editor/ECU_Editor.html) |
| Read what was found on the AECS (EF7 turbo) | [AECS docs](Experiments/AECS%20DENA/EF7_WithVacum_34A8T4P38B/docs/README.md) |
| Read what was found on the KESENS (207) | [KESENS docs](Experiments/KESENS/207_2001BA0095/docs/README.md) |
| Read what was found on the D6AT gearbox | [D6AT docs](Experiments/D6AT%20DENA/IK02121580/docs/README.md) |
| Dig further into the code | AECS [tools](Experiments/AECS%20DENA/EF7_WithVacum_34A8T4P38B/re%20tools%20and%20setup/README.md), KESENS [tools](Experiments/KESENS/207_2001BA0095/re%20tools%20and%20setup/README.md), D6AT [tools](Experiments/D6AT%20DENA/IK02121580/re%20tools%20and%20setup/README.md) |
| Add another ECU | [ECU Editor/ADDING_AN_ECU.md](ECU%20Editor/ADDING_AN_ECU.md) |

## The ECUs

| | AECS EF7 | KESENS 207 | D6AT gearbox |
|---|---|---|---|
| Car | EF7 TC (DENA), automatic and 6-speed manual | Peugeot 207, TU5JP4 1.6 16V | DENA automatic (probably with the AECS automatic) |
| Software | 34A8T4P38B | 2001BA0095, 2001B30083 | IK02121580, IK01301780 |
| Chip | MPC5634M / SPC563M64, PowerPC VLE | Infineon TC1728, TriCore (Bosch ME17.8.8) | Renesas SH-2A, probably SH72531 |
| Byte order | Big-endian | Little-endian | Big-endian |
| Checksum | 16-bit word sum = 0 | CRC-32 and 16-bit sums = 0xCAFEAFFE, in three layers; at start only headers and a pairing key | CRC-32 stored at 0x100244 |
| Tables found / named | 1,221 / 122 | 611 / 69 | 1,401 / 134 |
| File format | .bin | .bin | Intel HEX (.bin also opens) |

## Rules

- **Never edit the files in `bins/`.** The editor saves copies.
- **Fix the checksum** before flashing. The editor offers it on every save.
- **Nothing here has been tested on a car.** Keep a full read of the original, change one thing at a time, and use a wideband and knock monitoring for anything touching fuel, spark, boost or rpm.

Keep the folders together: the scripts find each other by relative path. The editor's HTML file works on its own anywhere.
