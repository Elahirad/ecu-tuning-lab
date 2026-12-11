import paths,zlib,engine as E,bisect,csv,os,struct
b=E.b; xa={}
for t,v in E.xr.items():
    for q in v: xa.setdefault(q[0],t)
NAME={0x1658a8:'axis_lookup_u16',0x1659e8:'axis_lookup_s16',0x163dc4:'map1d_u16',0x164018:'map2d_u16',0x163f1c:'map2d_s16_q',0x164344:'map2d_s8',0x164960:'mul_shr_sat_u16',0xf329c:'bitfield_clear',0xf32c0:'bitfield_set',0x163c98:'inc_sat_u16',0x165b54:'satsub_u16',0x160c40:'add_sat_u16',0xac0c2:'flash_sum16_ranges',0xc505c:'get_cal_ranges',0xc5050:'get_app_ranges',0x140b80:'dtc_find_by_code',0x142fd8:'uds_did_handler_q',0x11a04c:'set_ivpr_ivor',0x41500:'app_start',0x4008:'reset_entry',0xae30:'boot_uds_dispatch'}
with open(paths.out('disassembly.asm'),'w') as f:
    f.write('; MPC5634M/SPC563M64, PowerPC VLE. Function names are inferred; _q = guess\n')
    p=None
    for a in sorted(E.ins):
        i=E.ins[a]
        if p is not None and p!=a: f.write('\n; ---- gap %06x-%06x (data / not reached)\n'%(p,a))
        if a in E.funcs: f.write('\n%s:   ; callers: %s\n'%(NAME.get(a,'sub_%06X'%a),', '.join('%06X'%c for c in sorted(E.calls.get(a,[]))[:8])))
        t=xa.get(a); c=''
        if t is not None: c=' ; ->%08X'%t
        if i.k=='call': c=' ; '+NAME.get(i.t,'sub_%06X'%i.t)
        f.write('%06X  %-8s %-11s %s%s\n'%(a,b[a:a+i.n].hex(),i.m,i.ops,c)); p=a+i.n
with open(paths.out('functions.csv'),'w',newline='') as f:
    w=csv.writer(f);w.writerow(['address','name','direct_callers'])
    for x in E.fl:
        if x in E.ins: w.writerow([hex(x),NAME.get(x,''),len(E.calls.get(x,[]))])
kp=open(paths.MAPPACK,'rb').read(); k=kp.find(b'PK\x03\x04'); cs,_,nl,el=struct.unpack('<IIHH',kp[k+18:k+30])   # the .kp wraps a zip
src=zlib.decompressobj(-15).decompress(kp[k+30+nl+el:] if not cs else kp[k+30+nl+el:k+30+nl+el+cs]); rows=[]; o=0
while o<len(src)-4:
    n=struct.unpack_from('<I',src,o)[0]
    if 3<n<800 and o+4+n<=len(src):
        s=src[o+4:o+4+n]; p=o+4+n
        if all(c in(10,13) or 32<=c<127 or c>=0xa0 for c in s) and sum(32<=c<127 for c in s)>.9*n:
            if p+0xd1<len(src):
                st,en=struct.unpack_from('<II',src,p+0xc9)
                if 0x20000<=st<en<0x74000:
                    c,r=struct.unpack_from('<II',src,p+0x9d)
                    own={}
                    hdr=4 if struct.unpack_from('<I',src,p+12)[0]>=4 else 2
                    eight=struct.unpack_from('<I',src,p+20)[0]==1
                    cand=[st,st-3 if eight else st-hdr]
                    if st==0x36f14 or en-st<=4 : cand=[st,st+2] if en-st==4 else [st]
                    ptr=[x for x in range(0x4000,0x168000,4) if struct.unpack_from('>I',b,x)[0]==st-4]
                    refs=[hex(q[0]) for t in cand for q in E.xr.get(t,[])]
                    rows.append([s.decode('latin1').strip().split('\n')[0][:90],hex(st),hex(en),c,r,' '.join(refs),' '.join(hex(x) for x in ptr),'code' if refs else 'pointer table' if ptr else 'NONE'])
            o=p;continue
    o+=1
with open(paths.out('mappack_xref.csv'),'w',newline='') as f:
    w=csv.writer(f);w.writerow(['label','start','end','cols','rows','code_refs','pointer_refs','status']);w.writerows(rows)
import collections
print(len(rows),collections.Counter(r[-1] for r in rows)); print([r[:3] for r in rows if r[-1]=='NONE'])
