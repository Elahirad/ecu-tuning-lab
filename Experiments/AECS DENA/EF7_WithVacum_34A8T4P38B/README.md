# AECS DENA: EF7 TC, software 34A8T4P38B

| Folder | What is in it |
|---|---|
| [docs/](docs/) | Everything found, by topic. Start with [docs/README.md](docs/README.md). |
| [re tools and setup/](re%20tools%20and%20setup/) | The scripts, how to run them, and their output |
| [bins/](bins/) | The dumps and the mappack. Keep these as read; save edits elsewhere. |

| Bin | What it is | Calibration checksum |
|---|---|---|
| `AECS_EF7_WithVacum_34A8T4P38B.bin` | **Reference file**, automatic (IK01301180). Every address in the docs is from here. | OK |
| `…_DeCAT_CS.bin` | The same with catalyst fault codes removed | OK |
| `…_DeCAT_NO_CS.bin` | The same, checksum not redone | **Wrong** (sum 0xD41B) |
| `AECS_Turbo_MT6_IK01412680.bin` | 6-speed manual. Same code and addresses, different calibration. | OK |
| `other versions/` P36E, P36J | Other software. **The addresses here do not fit them.** | |
