"""Minimal PowerPC VLE (e200z3) disassembler + xref engine.  usage: import vle"""
import struct,collections
try:
    import capstone; _cs=capstone.Cs(capstone.CS_ARCH_PPC,capstone.CS_MODE_32|capstone.CS_MODE_BIG_ENDIAN)
except Exception: _cs=None
def sx(v,b): return v-(1<<b) if v>>(b-1)&1 else v
R=lambda n: n if n<8 else n+16          # 4-bit register field -> r0-7,r24-31
AR=lambda n:n+8
CC={0:('ge','lt'),1:('le','gt'),2:('ne','eq'),3:('ns','so')}
class I:
    __slots__='a n m ops t k d s imm base'.split()   # addr,len,mnem,ops,target,kind,dst,src,imm,base
    def __init__(s,a,n,m,ops='',t=None,k='',d=None,src=None,imm=None,base=None):
        s.a,s.n,s.m,s.ops,s.t,s.k,s.d,s.s,s.imm,s.base=a,n,m,ops,t,k,d,src,imm,base
def dec(b,a):
    h=b[a]<<8|b[a+1]; x=h&15; y=h>>4&15; rx,ry=R(x),R(y); p=h>>12
    if not (p in(1,3,5,7)):
        f=lambda m,ops='',**k:I(a,2,m,ops,**k)
        if h<0x10:
            m={0:'se_illegal',1:'se_isync',2:'se_sc',4:'se_blr',5:'se_blrl',6:'se_bctr',7:'se_bctrl',8:'se_rfi',9:'se_rfci',10:'se_rfdi'}.get(h)
            if not m: return None
            return f(m,k={'se_blr':'ret','se_bctr':'ijmp','se_blrl':'icall','se_bctrl':'icall','se_illegal':'bad','se_rfi':'ret','se_rfci':'ret'}.get(m,''))
        if h<0x100:
            m={2:'se_not',3:'se_neg',8:'se_mflr',9:'se_mtlr',10:'se_mfctr',11:'se_mtctr',12:'se_extzb',13:'se_extsb',14:'se_extzh',15:'se_extsh'}.get(y)
            return f(m,'r%d'%rx,d=None if y in(9,11) else rx,k={11:'mtctr'}.get(y,''),src=rx) if m else None
        hi=h>>8
        if hi==1: return f('se_mr','r%d,r%d'%(rx,ry),d=rx,src=ry,k='mr')
        if hi==2: return f('se_mtar','r%d,r%d'%(AR(x),ry),d=AR(x),src=ry,k='mr')
        if hi==3: return f('se_mfar','r%d,r%d'%(rx,AR(y)),d=rx,src=AR(y),k='mr')
        m={4:'add',5:'mullw',6:'sub',7:'subf',0x40:'srw',0x41:'sraw',0x42:'slw',0x44:'or',0x45:'andc',0x46:'and',0x47:'and.'}.get(hi)
        if m: return f('se_'+m,'r%d,r%d'%(rx,ry),d=rx)
        m={0xc:'cmp',0xd:'cmpl',0xe:'cmph',0xf:'cmphl'}.get(hi)
        if m: return f('se_'+m,'r%d,r%d'%(rx,ry))
        u=h>>4&31
        s=hi&0xfe
        if s==0x20: return f('se_addi','r%d,%d'%(rx,u+1),d=rx,src=rx,imm=u+1,k='addi')
        if s==0x22: return f('se_cmpli','r%d,%d'%(rx,u+1))
        if s in(0x24,0x26): return f('se_subi','r%d,%d'%(rx,u+1),d=rx,src=rx,imm=-(u+1),k='addi')
        if s==0x2a: return f('se_cmpi','r%d,%d'%(rx,u))
        m={0x2c:'bmaski',0x2e:'andi',0x60:'bclri',0x62:'bgeni',0x64:'bseti',0x66:'btsti',0x68:'srwi',0x6a:'srawi',0x6c:'slwi'}.get(s)
        if m:
            if m=='btsti': return f('se_btsti','r%d,%d'%(rx,u))
            return f('se_'+m,'r%d,%d'%(rx,u),d=rx)
        if h>>11==9: return f('se_li','r%d,%#x'%(rx,h>>4&0x7f),d=rx,imm=h>>4&0x7f,k='li')
        if 8<=p<=13:
            m=['lbz','stb','lhz','sth','lwz','stw'][p-8]; sc=[1,1,2,2,4,4][p-8]; o=(h>>8&15)*sc
            ld=m[0]=='l'
            return f('se_'+m,'r%d,%#x(r%d)'%(ry,o,rx),d=ry if ld else None,k=m,imm=o,base=rx,src=ry)
        if h>>11==0x1c:
            bo=h>>10&1; bi=h>>8&3; t=a+sx(h&255,8)*2
            return f('se_b'+CC[bi][bo],'%#x'%t,t=t,k='bc')
        if h>>9==0x74:
            t=a+sx(h&255,8)*2; l=h>>8&1
            return f('se_bl' if l else 'se_b','%#x'%t,t=t,k='call' if l else 'jmp')
        return None
    if a+4>len(b): return None
    w=struct.unpack_from('>I',b,a)[0]; op=w>>26; rt=w>>21&31; ra=w>>16&31; lo=w&0xffff; si=sx(lo,16)
    f=lambda m,ops='',**k:I(a,4,m,ops,**k)
    if op==7: return f('e_add16i','r%d,r%d,%d'%(rt,ra,si),d=rt,src=ra,imm=si,k='addi')
    if op in(12,13,14,20,21,22,23):
        m={12:'lbz',13:'stb',14:'lha',20:'lwz',21:'stw',22:'lhz',23:'sth'}[op]
        return f('e_'+m,'r%d,%d(r%d)'%(rt,si,ra),d=rt if m[0]=='l' else None,src=rt,imm=si,base=ra,k=m)
    if op==6:
        xo=w>>8&255
        if xo<16:
            m={0:'lbzu',1:'lhzu',2:'lwzu',3:'lhau',4:'stbu',5:'sthu',6:'stwu',8:'lmw',9:'stmw'}.get(xo)
            if not m:return None
            o=sx(w&255,8); return f('e_'+m,'r%d,%d(r%d)'%(rt,o,ra),k=m,imm=o,base=ra,src=rt,d=rt if m[0]=='l' else None)
        x4=xo>>4; rc=xo>>3&1; F=xo>>2&1; scl=xo&3; v=(w&255)<<(8*scl)
        if F: v|=0xffffffff&~(255<<(8*scl))
        sv=sx(v,32)
        if x4==10 and rc:
            if rt>>2==0: return f('e_cmpi','cr%d,r%d,%d'%(rt&3,ra,sv))
            if rt>>2==1: return f('e_cmpli','cr%d,r%d,%#x'%(rt&3,ra,v))
            return None
        m={8:'addi',9:'addic',10:'mulli',11:'subfic'}.get(x4)
        if m: return f('e_'+m+'.'*rc,'r%d,r%d,%d'%(rt,ra,sv),d=rt,src=ra,imm=sv,k='addi' if m=='addi' else '')
        m={12:'andi',13:'ori',14:'xori'}.get(x4)
        if m: return f('e_'+m+'.'*rc,'r%d,r%d,%#x'%(ra,rt,v),d=ra,src=rt,imm=v,k='ori' if m=='ori' else '')
        return None
    if op==28:
        if not w>>15&1:
            v=sx((w>>11&15)<<16|ra<<11|w&0x7ff,20); return f('e_li','r%d,%#x'%(rt,v&0xffffffff),d=rt,imm=v,k='li')
        xo=w>>11&31; l=w&0x7ff
        m={17:'add2i.',18:'add2is',19:'cmp16i',20:'mull2i',21:'cmpl16i',22:'cmph16i',23:'cmphl16i'}.get(xo)
        if m:
            v=sx(rt<<11|l,16)
            if 'cmp' in m: return f('e_'+m,'r%d,%d'%(ra,v))
            return f('e_'+m,'r%d,%d'%(ra,v),d=ra,src=ra,imm=v<<16 if m=='add2is' else v,k='addi' if m!='mull2i' else '')
        m={24:'or2i',25:'and2i.',26:'or2is',28:'lis',29:'and2is.'}.get(xo)
        if m:
            v=ra<<11|l
            if m=='lis': return f('e_lis','r%d,%#x'%(rt,v),d=rt,imm=sx(v<<16,32),k='li')
            return f('e_'+m,'r%d,%#x'%(rt,v),d=rt,src=rt,imm=v<<16 if m=='or2is' else v,k='ori' if m[:2]=='or' else '')
        return None
    if op==29:
        return f('e_rlwinm' if w&1 else 'e_rlwimi','r%d,r%d,%d,%d,%d'%(ra,rt,w>>11&31,w>>6&31,w>>1&31),d=ra)
    if op==30:
        if not w>>25&1:
            t=(a+sx(w&0x1fffffe,25))&0xffffffff; l=w&1
            return f('e_bl' if l else 'e_b','%#x'%t,t=t,k='call' if l else 'jmp')
        if w>>22&15==8>>0 and (w>>22)==0x1e8:
            bo=w>>20&3; bi=w>>16&15; t=a+sx(w&0xfffe,16)
            m={2:'e_bdnz',3:'e_bdz'}.get(bo) or 'e_b'+CC[bi&3][bo]
            return f(m,('cr%d,'%(bi>>2) if bi>>2 and bo<2 else '')+'%#x'%t,t=t,k='call' if w&1 else 'bc')
        return None
    if op==31:
        xo=w>>1&0x3ff; rb=w>>11&31
        m={14:'e_cmph',46:'e_cmphl'}.get(xo)
        if m: return f(m,'cr%d,r%d,r%d'%(rt>>2,ra,rb))
        m={56:'e_slwi',568:'e_srwi',280:'e_rlw',312:'e_rlwi'}.get(xo)
        if m: return f(m,'r%d,r%d,%d'%(ra,rt,rb),d=ra)
        m={16:'e_mcrf',33:'e_crnor',129:'e_crandc',193:'e_crxor',225:'e_crnand',257:'e_crand',289:'e_creqv',417:'e_crorc',449:'e_cror'}.get(xo)
        if m: return f(m,'%d,%d,%d'%(rt,ra,rb))
        if xo==444 and rt==rb: return f('mr','r%d,r%d'%(ra,rt),d=ra,src=rt,k='mr')
        if xo in(467,339):
            spr=ra|rb<<5; return f('mtspr' if xo==467 else 'mfspr','%d,r%d'%(spr,rt),d=rt if xo==339 else None,src=rt,imm=spr,k='mtspr' if xo==467 else 'mfspr')
    if op==31 and (w>>1&31)==15:
        return f('isel','r%d,r%d,r%d,%d'%(rt,ra,rb,w>>6&31),d=rt)
    if op in(4,31):
        d=rt
        if op==31:
            xo=w>>1&0x3ff
            d=ra if xo in(24,26,28,60,124,284,316,412,444,476,536,792,824,822,922,954,27,58,539,794) else (None if xo in(0,32,144,598,86,54,470,146,150,407,151,183,215,247,438,439,662,918,978,1014,982) else rt)
        if _cs:
            for i in _cs.disasm(b[a:a+4],a): return f(i.mnemonic,i.op_str,d=d)
        return f('.spe' if op==4 else '.op31','%08x'%w,d=d)
    return None
