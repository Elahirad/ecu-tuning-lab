import sys
a,b=int(sys.argv[1],16),int(sys.argv[2],16)
for l in open(__import__('os').path.join(__import__('paths').ROOT,'out','disasm.txt')):
    if l.startswith('  ') and len(l)>11 and l[10]==':':
        try: x=int(l[2:10],16)
        except: continue
        if a<=x<b: print(l.rstrip())
