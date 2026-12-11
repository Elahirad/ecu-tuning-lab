# D6AT gearbox computer (DENA automatic), IK02121580

| Folder | What is in it |
|---|---|
| [docs/](docs/) | Everything found, by topic. Start with [docs/README.md](docs/README.md). |
| [re tools and setup/](re%20tools%20and%20setup/) | The scripts, how to run them, and their output |
| [bins/](bins/) | The dumps as read (`.hex`) and the same as flat images (`.bin`). Keep these as read; save edits elsewhere. |

| File | What it is | Calibration CRC |
|---|---|---|
| `DAE_D6AT_DENA_IK02121580.hex` / `.bin` | **Reference file**, the newer version. Every address in the docs is from here. | OK |
| `DAE_D6AT_DENA_IK01301780.hex` / `.bin` | Older version. Same layout, but the tables sit at other addresses; the editor and [all_tables.csv](docs/all_tables.csv) give both. | OK |

The `.bin` files are the `.hex` files unpacked, 0x140000 bytes, with FF where the HEX file has no data. The HEX files also hold one byte at 0x70007FFF; it is kept when saving as HEX.
