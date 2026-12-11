import sys, capstone
BIN = __import__("os").environ.get("KBIN") or __import__("paths").NEW_BIN
BASE = 0x80000000
data = open(BIN, 'rb').read()
md = capstone.Cs(capstone.CS_ARCH_TRICORE, capstone.CS_MODE_TRICORE_131)
md.detail = False

def dis(addr, n=40):
    off = addr - BASE if addr >= BASE else addr
    va = BASE + off
    cnt = 0
    while cnt < n:
        got = False
        for i in md.disasm(data[off:off + 64], va, 1):
            ops = i.op_str
            if i.mnemonic == "st.t" and i.size == 4:
                ops = ops[:-1] + str((int.from_bytes(i.bytes, "little") >> 11) & 1)
            print(f"{i.address:08x}: {i.bytes.hex():<10} {i.mnemonic:<10} {ops}")
            off += i.size; va += i.size; got = True
        if not got:
            print(f"{va:08x}: {data[off:off+2].hex():<10} .half"); off += 2; va += 2
        cnt += 1

if __name__ == '__main__':
    dis(int(sys.argv[1], 16), int(sys.argv[2]) if len(sys.argv) > 2 else 40)
