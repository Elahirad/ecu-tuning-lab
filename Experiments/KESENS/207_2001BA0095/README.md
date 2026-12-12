# KESENS: Peugeot 207 TU5JP4, software 2001BA0095

| Folder | What is in it |
|---|---|
| [docs/](docs/) | Everything found, by topic. Start with [docs/README.md](docs/README.md). |
| [re tools and setup/](re%20tools%20and%20setup/) | The scripts, how to run them, their output, and the TriCore manual |
| [bins/](bins/) | The dumps and the mappack. Keep these as read; save edits elsewhere. |

| Bin | What it is | Calibration CRC (checked only when a tester asks) |
|---|---|---|
| `KESENS_207_2001BA0095.bin` | **Reference file**, the newer build. Every address in the docs is from here. | Wrong as read; every check made at start is right |
| `KESENS_207_2001B30083.bin` | Older build. Code, calibration and RAM addresses are all shifted. | Wrong as read; every check made at start is right |
| `NO_O2_KESENS_207_2001BA0095.bin` | BA0095 with 15 fault classes set to 0 ([docs/NO_O2.md](docs/NO_O2.md)) | Wrong, as in the original |
