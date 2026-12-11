# ECU tuning

Reverse engineering of two engine ECUs, and the editor built from it.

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
```

| I want to… | Go to |
|---|---|
| Edit a bin | [ECU Editor/ECU_Editor.html](ECU%20Editor/ECU_Editor.html) |
| Read what was found on the AECS (EF7 turbo) | [AECS docs](Experiments/AECS%20DENA/EF7_WithVacum_34A8T4P38B/docs/README.md) |
| Read what was found on the KESENS (207) | [KESENS docs](Experiments/KESENS/207_2001BA0095/docs/README.md) |
| Dig further into the code | AECS [tools](Experiments/AECS%20DENA/EF7_WithVacum_34A8T4P38B/re%20tools%20and%20setup/README.md), KESENS [tools](Experiments/KESENS/207_2001BA0095/re%20tools%20and%20setup/README.md) |
| Add another ECU | [ECU Editor/ADDING_AN_ECU.md](ECU%20Editor/ADDING_AN_ECU.md) |

## The two ECUs

| | AECS EF7 | KESENS 207 |
|---|---|---|
| Car | EF7 TC (DENA), automatic and 6-speed manual | Peugeot 207, TU5JP4 1.6 16V |
| Software | 34A8T4P38B | 2001BA0095, 2001B30083 |
| Chip | MPC5634M / SPC563M64, PowerPC VLE | Infineon TC1728, TriCore (Bosch ME17.8.8) |
| Byte order | Big-endian | Little-endian |
| Checksum | 16-bit word sum = 0 | CRC-32 = 0xCAFEAFFE |
| Tables found / named | 1,221 / 122 | 611 / 69 |

## Rules

- **Never edit the files in `bins/`.** The editor saves copies.
- **Fix the checksum** before flashing. The editor offers it on every save.
- **Nothing here has been tested on a car.** Keep a full read of the original, change one thing at a time, and use a wideband and knock monitoring for anything touching fuel, spark, boost or rpm.

Keep the folders together: the scripts find each other by relative path. The editor's HTML file works on its own anywhere.
