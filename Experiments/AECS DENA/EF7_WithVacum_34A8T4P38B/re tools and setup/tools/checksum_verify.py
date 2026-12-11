"""Read-only checksum verifier. usage: python checksum_verify.py file.bin [...]
Rule: 16-bit big-endian word sum over each group must be 0 mod 65536 (range table in flash at 0xC4F68 / 0xC4F88)."""
import sys,struct
G={'CAL':[(0x20000,0x40000),(0x60000,0x80000)],'APP':[(0x41400,0x53F50),(0x10000,0x176BA),(0x80000,0x167D4E)]}
for n in sys.argv[1:]:
    d=open(n,'rb').read(); print(n)
    for g,rs in G.items():
        s=sum(sum(struct.unpack('>%dH'%((e-a)//2),d[a:e])) for a,e in rs)&0xffff
        print('  %s sum=0x%04X %s'%(g,s,'OK' if s==0 else 'BAD'))
