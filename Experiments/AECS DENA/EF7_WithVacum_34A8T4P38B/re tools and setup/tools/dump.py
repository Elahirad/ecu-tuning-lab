import paths
import struct,sys
b=open(paths.AUTO,'rb').read()
u=lambda o:struct.unpack_from('>H',b,o)[0]; s=lambda o:struct.unpack_from('>h',b,o)[0]
def ax(o,sc=1,sg=False):
    n=u(o); return [round((s if sg else u)(o+2+2*i)/sc,2) for i in range(n)]
def m(o,k):
    if k[1:]=='8': c,r,d=b[o],b[o+1],o+3; f=lambda i:struct.unpack_from('b' if k[0]=='s' else 'B',b,d+i)[0]
    else: c,r,d=u(o),u(o+2),o+4; f=lambda i:(s if k[0]=='s' else u)(d+2*i)
    return c,r,[[f(j*c+i) for i in range(c)] for j in range(r)]
def show(t,o,k,f=1,step=1,add=0):
    c,r,v=m(o,k); print('\n==',t,'%05X'%o,k,c,'x',r, 'hdr',b[o:o+4].hex(),'min',min(map(min,v)),'max',max(map(max,v)))
    for l in v[::step]: print(' '.join('%6.1f'%(x/f+add) if f!=1 or add else '%5d'%x for x in l))
if __name__=='__main__':
    print('load',ax(0x3cf56,256)); print('rpm',ax(0x3cf80,8))
    for t,o in(('A',0x3c3e8),('B',0x3d743),('MBT',0x3c67b),('wot',0x3cbf0),('bst',0x359b2)): show(t,o,'s8',1,2)
    for t,o in(('clt',0x3ca40),('iat',0x3c8d9),('crank',0x3c567)): show(t,o,'s8',1,3)
    show('knk',0x2bb00,'s8',1,3); show('knk2',0x2bdf4,'s8',1,3)
    for t,o in(('lam',0x3b75c),('b5f',0x3bde0),('b5fc',0x3bf5c),('3b958',0x3b958),('246b9',0x246b9),('2464e',0x2464e),('20b48',0x20b48)): show(t,o,'u8',1,2)
    for t,o in(('tgt',0x361ca),('3608a',0x3608a),('wg',0x36282),('min',0x36486),('20c86',0x20c86),('egt',0x20cdc),('2484c',0x2484c),('VE',0x28c46),('28ef4',0x28ef4),('23240',0x23240),('3c1a2',0x3c1a2),('3c0e2',0x3c0e2),('29dd8',0x29dd8),('22ae0',0x22ae0),('24246',0x24246),('22174',0x22174),('2400c',0x2400c),('dwell',0x3d8e6)): show(t,o,'u16',1,2)
    for t,o in(('pid',0x357a0),('35ff0',0x35ff0),('35f38',0x35f38),('3bd6e',0x3bd6e)): show(t,o,'s16',1,2)
    print('axes: 35BCE',ax(0x35bce,256),'35674',ax(0x35674,8),'35694',ax(0x35694,256),'35B52',ax(0x35b52),'35B74',ax(0x35b74),'35788',ax(0x35788,1,True),'35770',ax(0x35770,1,True),'35BDC',ax(0x35bdc,128,True),'3BF10',ax(0x3bf10,8),'3BF30',ax(0x3bf30,256),'2463A',ax(0x2463a,8),'F116C',ax(0xf116c),'F133C',ax(0xf133c,256),'28C22',ax(0x28c22,256),'28ED0',ax(0x28ed0,256),'35B96',ax(0x35b96,8),'20CC2',ax(0x20cc2,128,True),'20CCE',ax(0x20cce,8),'F10D0',[u(0xf10d0+2*i) for i in range(3)],'F10D6',[u(0xf10d6+2*i) for i in range(3)])
