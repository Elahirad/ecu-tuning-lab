import paths
import struct
A=open(paths.AUTO,'rb').read()
B=open(paths.MANUAL,'rb').read()
u=lambda X,o,n:list(struct.unpack('>%dH'%n,X[o:o+2*n])); s=lambda X,o,n:list(struct.unpack('>%dh'%n,X[o:o+2*n]))
def two(t,o,n,f=u):
    a,b=f(A,o,n),f(B,o,n); print('%-22s %X'%(t,o),'SAME' if a==b else '','\n   A',a); 
    if a!=b: print('   M',b)
if __name__=='__main__':
    print([f for f in __import__('os').listdir(paths.BINS)])
    two('pedal shape mode',0x307AC,110)
    two('31136 ped axis',0x31136,6);two('31142 rpm',0x31142,8);two('31152',0x31152,12,s);two('32C96',0x32C96,8);two('32CA6',0x32CA6,8,s);
    print('32CB6',A[0x32CB6:0x32CF2].hex(),'\n',B[0x32CB6:0x32CF2].hex())
    two('32CF2',0x32CF2,12); print('32D02..0A',A[0x32D02:0x32D0A].hex(),B[0x32D02:0x32D0A].hex())
    two('32D0A gear factor',0x32D0A,11); two('32D20',0x32D20,80,s)
    two('32E84',0x32E84,77,s);two('32F1E',0x32F1E,77,s)
    two('32BA6 per gear5',0x32BA6,55);two('32C14',0x32C14,6);two('32C20',0x32C20,36);two('32E16',0x32E16,55)
    two('3309E',0x3309E,6);two('330AA',0x330AA,12);two('32FBA',0x32FBA,57);two('3302C',0x3302C,57);two('330C2',0x330C2,11);two('330D8',0x330D8,11)
    two('32974',0x32974,125,s);two('32A6E',0x32A6E,13);two('32A88',0x32A88,117)
    two('32B58',0x32B58,40);two('32B70',0x32B70,27);two('31186',0x31186,6)
    two('316C6',0x316C6,38,s);two('31710',0x31710,17)
    two('32788',0x32788,2); two('30E52',0x30E52,6)
