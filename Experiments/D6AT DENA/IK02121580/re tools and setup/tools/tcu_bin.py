#!/usr/bin/env python3
"""HEX <-> BIN for editing the TCU dumps in TunerPro (XDFs are in tables/).

  python tcu_bin.py tobin ORIGINAL.hex OUT.bin
  python tcu_bin.py tohex ORIGINAL.hex EDITED.bin OUT.hex    CRC fixed, verified

tohex refuses edits outside the calibration and unsafe shift schedules.
Existing files are never overwritten.
"""
import os, struct, sys, zlib
from tcu_shift import Dump, SIZE, CAL_LO, CAL_CRC, validate

TABLES_END = 0x126000   # tables and constants live in CAL_LO..TABLES_END


def main(a):
    if not a or (a[0], len(a)) not in {("tobin", 3), ("tohex", 4)}:
        sys.exit(__doc__)
    if os.path.exists(a[-1]):
        sys.exit(f"{a[-1]} already exists, not overwriting")
    d = Dump(a[1])
    if a[0] == "tobin":
        with open(a[2], "wb") as f:
            f.write(d.image)
        return print(f"{a[2]}: {SIZE} bytes")
    with open(a[2], "rb") as f:
        new = f.read()
    if len(new) != SIZE:
        sys.exit(f"{a[2]}: expected {SIZE} bytes, got {len(new)}")
    crc = range(CAL_CRC, CAL_CRC + 4)
    mapped = bytearray(SIZE)
    for _, adr, n in d.where:
        mapped[adr:adr + n] = b"\1" * n
    diff = [i for i in range(SIZE) if new[i] != d.original[i] and i not in crc]
    bad = [i for i in diff if not CAL_LO <= i < TABLES_END or not mapped[i]]
    if bad:
        sys.exit(f"REFUSED: {len(bad)} bytes changed outside the tables, first at 0x{bad[0]:06X}. "
                 "Wrong original file, or wrong XDF?")
    if not diff:
        sys.exit("no changes, nothing written")
    fixed = range(d.axes, d.axes + 25)      # shift-table axes: shared by the other mode x pedal maps
    if any(i in fixed for i in diff):
        sys.exit("REFUSED: the drive-mode/pedal axes of the shift schedule were changed")
    old = d.get()
    d.image[:] = new
    d.image[CAL_CRC:CAL_CRC + 4] = d.original[CAL_CRC:CAL_CRC + 4]
    errs = validate(d.get(), old, d.limits)
    if errs:
        sys.exit("REFUSED, unsafe shift schedule:\n  " + "\n  ".join(errs))
    d.put({})                                # recalculates the calibration CRC
    d.save(a[3])
    chk = Dump(a[3])
    if chk.image != d.image or not all(ok for _, ok in chk.crc_report()):
        os.remove(a[3])
        sys.exit("verification failed, output removed")
    print(f"{a[3]}: {len(diff)} bytes changed, all CRCs valid")
    print("Only the shift schedule was sanity-checked; every other table is written as you edited it.")


if __name__ == "__main__":
    main(sys.argv[1:])
