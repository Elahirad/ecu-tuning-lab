#!/usr/bin/env python3
"""Shift-map editor for the D6AT / DENA TCU (Renesas SH72531, Intel HEX dumps).

  python tcu_shift.py info   FILE.hex                     check CRCs, print tables
  python tcu_shift.py export FILE.hex maps.csv            shift points -> CSV (km/h)
  python tcu_shift.py import FILE.hex maps.csv OUT.hex    CSV -> new HEX, CRC fixed
  python tcu_shift.py sport  FILE.hex OUT.hex [percent]   mild example (default 10)

The input file is never modified. 'import' and 'sport' refuse unsafe tables.
"""
import csv, os, struct, sys, zlib

SIZE = 0x140000
CRCS = [("boot2", 0x10054, 0x1FF00, 0x10044),
        ("program", 0x20180, 0xFFC70, 0x20144),
        ("calibration", 0x108000, 0x13FE60, 0x100244)]
CAL_LO, CAL_HI, CAL_CRC = CRCS[2][1:]
SHIFTS = ["2>1", "3>2", "4>3", "5>4", "6>5", "1>2", "2>3", "3>4", "4>5", "5>6"]
MODES, COLS = 7, 16
# mode-axis (7 entries) + pedal-axis (16 entries) that follow the shift tables
SIGNATURE = bytes.fromhex("070001020304050610000d2633404d5966737f8c99a6b3bfff")
# the same axes occur once more on an unrelated map; these bytes tell them apart
TAIL = bytes.fromhex("03040105010602060203")
MIN_GAP = 2.0  # km/h between an upshift line and the matching downshift line


class Dump:
    def __init__(self, path):
        with open(path, "rb") as f:
            raw = f.read()
        self.lines = raw.split(b"\n")
        self.image = bytearray(b"\xff" * SIZE)
        self.where = []                      # (line index, address, length)
        base = 0
        for i, line in enumerate(self.lines):
            s = line.strip()
            if not s.startswith(b":"):
                continue
            rec = bytes.fromhex(s[1:].decode())
            if sum(rec) & 255:
                sys.exit(f"line {i+1}: bad HEX checksum")
            n, off, typ, data = rec[0], rec[1] << 8 | rec[2], rec[3], rec[4:-1]
            if typ == 4:
                base = int.from_bytes(data, "big") << 16
            elif typ == 0 and base + off + n <= SIZE:
                self.image[base + off:base + off + n] = data
                self.where.append((i, base + off, n))
        self.original = bytes(self.image)
        hits = [p for p in range(CAL_LO, CAL_HI) if self.image.startswith(SIGNATURE, p)
                and self.image.startswith(TAIL, p + 26)]
        if len(hits) != 1:
            sys.exit("shift tables not recognised: this is not a supported dump")
        self.axes = hits[0]
        self.struct = self.axes - 0x8C2
        self.pedal = [round(b * 100 / 255) for b in self.image[self.axes + 9:self.axes + 25]]
        self.limits = [v / 128 for v in struct.unpack_from(">5H", self.image, self.struct + 0x8E6)]

    def row(self, shift, mode):
        return self.struct + 2 + shift * 0xE0 + mode * 0x20

    def get(self):
        return {(s, m): [v / 128 for v in struct.unpack_from(">16H", self.image, self.row(s, m))]
                for s in range(10) for m in range(MODES)}

    def put(self, maps):
        for (s, m), vals in maps.items():
            struct.pack_into(">16H", self.image, self.row(s, m), *[round(v * 128) for v in vals])
        struct.pack_into(">I", self.image, CAL_CRC, zlib.crc32(self.image[CAL_LO:CAL_HI]))

    def crc_report(self):
        return [(n, zlib.crc32(self.image[a:b]) == struct.unpack_from(">I", self.image, v)[0])
                for n, a, b, v in CRCS]

    def save(self, path):
        if os.path.exists(path):
            sys.exit(f"{path} already exists, not overwriting")
        out = list(self.lines)
        for i, a, n in self.where:
            if self.image[a:a + n] != self.original[a:a + n]:
                rec = bytes([n, a >> 8 & 255, a & 255, 0]) + self.image[a:a + n]
                rec += bytes([-sum(rec) & 255])
                cr = b"\r" if out[i].endswith(b"\r") else b""
                out[i] = b":" + rec.hex().upper().encode() + cr
        with open(path, "wb") as f:
            f.write(b"\n".join(out))


def validate(new, old, limits):
    """Only rows that differ from the original file are judged."""
    errs = []
    for m in range(MODES):
        for g in range(5):
            dn, up = new[g, m], new[g + 5, m]
            for s, vals in ((g, dn), (g + 5, up)):
                if vals == old[s, m]:
                    continue
                tag = f"{SHIFTS[s]} mode {m}"
                if any(not 0 <= v <= 255 for v in vals):
                    errs.append(f"{tag}: value outside 0-255 km/h")
                if any(b < a for a, b in zip(vals, vals[1:])):
                    errs.append(f"{tag}: speed falls as pedal rises")
                if s >= 5 and max(vals) > limits[g]:
                    errs.append(f"{tag}: {max(vals)} above the TCU overspeed limit {limits[g]:.1f}")
                if s < 5 and max(vals) > limits[g]:
                    errs.append(f"{tag}: downshift would overspeed (limit {limits[g]:.1f})")
            if dn != old[g, m] or up != old[g + 5, m]:
                for c in range(COLS):
                    if up[c] - dn[c] < MIN_GAP:
                        errs.append(f"{SHIFTS[g+5]}/{SHIFTS[g]} mode {m} column {c+1}: "
                                    f"gap {up[c]-dn[c]:.1f} km/h, gearbox would hunt")
    return errs


def write_checked(d, old, new, out):
    errs = validate(new, old, d.limits)
    if errs:
        sys.exit("REFUSED, nothing written:\n  " + "\n  ".join(errs))
    changed = {k: v for k, v in new.items()
               if [round(x * 128) for x in v] != [round(x * 128) for x in old[k]]}
    if not changed:
        sys.exit("no changes, nothing written")
    d.put(changed)
    d.save(out)
    chk = Dump(out)                          # read back what was really written
    allowed = set(range(CAL_CRC, CAL_CRC + 4))
    for k in changed:
        allowed |= set(range(d.row(*k), d.row(*k) + 32))
    stray = [i for i in range(SIZE) if chk.image[i] != d.original[i] and i not in allowed]
    if stray or chk.image != d.image or not all(ok for _, ok in chk.crc_report()):
        os.remove(out)
        sys.exit("verification failed, output removed")
    print(f"{out}: {len(changed)} rows changed, all CRCs valid, nothing else touched")


def main(a):
    if len(a) < 2 or (a[0], len(a)) not in {("info", 2), ("export", 3), ("import", 4), ("sport", 3), ("sport", 4)}:
        sys.exit(__doc__)
    d = Dump(a[1])
    old = d.get()
    if a[0] == "info":
        print(f"tables at 0x{d.row(0,0):06X}; pedal % {d.pedal}")
        for n, ok in d.crc_report():
            print(f"  CRC {n}: {'OK' if ok else 'BAD'}")
        print("  overspeed limits km/h:", [round(x, 1) for x in d.limits])
        for m in (0, 3):
            print(f"mode {m}")
            for s in range(10):
                print("  " + SHIFTS[s], " ".join(f"{v:6.1f}" for v in old[s, m]))
    elif a[0] == "export":
        if os.path.exists(a[2]):
            sys.exit(f"{a[2]} already exists, not overwriting")
        with open(a[2], "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["shift", "mode"] + [f"{p}%" for p in d.pedal])
            for (s, m), v in sorted(old.items()):
                w.writerow([SHIFTS[s], m] + v)
    elif a[0] == "import":
        new = dict(old)
        with open(a[2], newline="", encoding="utf-8-sig") as f:
            for r in list(csv.reader(f))[1:]:
                if r:
                    if len(r) != 2 + COLS:
                        sys.exit(f"CSV row {r[:2]}: expected {COLS} values")
                    vals = [float(x) for x in r[2:]]
                    key = SHIFTS.index(r[0]), int(r[1])
                    if key not in old:
                        sys.exit(f"CSV row {r[:2]}: unknown mode")
                    new[key] = vals
        write_checked(d, old, new, a[3])
    else:
        k = float(a[3]) / 100 if len(a) > 3 else 0.10
        new = dict(old)
        for g in range(5):                   # mode 0; first 2 columns and full throttle stay stock
            up, dn = list(old[g + 5, 0]), list(old[g, 0])
            for c in range(2, COLS - 1):
                u = min(round(up[c] * (1 + k) * 2) / 2, up[-1])
                dn[c] = round((dn[c] + max(0, u - up[c]) / 2) * 2) / 2
                up[c] = max(u, up[c])
            new[g + 5, 0], new[g, 0] = up, dn
        write_checked(d, old, new, a[2])


if __name__ == "__main__":
    main(sys.argv[1:])
