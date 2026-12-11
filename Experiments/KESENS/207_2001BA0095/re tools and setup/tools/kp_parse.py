"""Parse the WinOLS mappack (.kp) into maps.json."""
import re, struct, zlib, json, os
import paths; KP = paths.MAPPACK
d = open(KP, 'rb').read()
i = d.find(b'PK\x03\x04')
csz, usz, nl, el = struct.unpack('<IIHH', d[i + 18:i + 30])
raw = zlib.decompressobj(-15).decompress(d[i + 30 + nl + el:i + 30 + nl + el + csz])
ms = [m for m in re.finditer(rb'([\x01-\xff])\x00\x00\x00([\x20-\x7e]{3,})', raw)
      if m.group(1)[0] == len(m.group(2))]
maps = []
for k, m in enumerate(ms):
    r = raw[m.end():m.end() + 609]
    rows, cols = struct.unpack_from('<2I', r, 0x9d)
    a, b = struct.unpack_from('<2I', r, 0xc9)
    xa = struct.unpack_from('<I', r, 0x119)[0]
    ya = struct.unpack_from('<I', r, 0x17c)[0]
    width = {1: 1, 3: 2, 5: 4}.get(r[0x14], 0)
    maps.append(dict(idx=k, name=m.group(2).decode(), type=r[0x14], width=width,
                     cols=cols, rows=rows, data=a, end=b,
                     xaxis=xa if 0x1000 < xa < 0x180000 else None,
                     yaxis=ya if 0x1000 < ya < 0x180000 else None))
json.dump(maps, open(os.path.join(paths.ROOT, 'out', 'maps.json'), 'w'), indent=1)
for mp in maps:
    print(mp['idx'], mp['name'], f"{mp['cols']}x{mp['rows']}", 'w%d' % mp['width'], hex(mp['data']),
          mp['xaxis'] and hex(mp['xaxis']), mp['yaxis'] and hex(mp['yaxis']))
