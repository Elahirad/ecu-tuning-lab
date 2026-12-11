"""Print every named table with its axis ranges and values, to spot a wrong address or scale."""
import json,struct,sys,os
H=os.path.dirname(os.path.abspath(__file__)); M=os.path.normpath(os.path.join(H,*['..']*5))
D=json.load(open(os.path.join(H,'..','defs.json'),encoding='utf-8')); B=open(sys.argv[1] if len(sys.argv)>1 else os.path.join(M,'Experiments','AECS DENA','EF7_WithVacum_34A8T4P38B','bins','AECS_Turbo_MT6_IK01412680.bin'),'rb').read()
FM=dict(u8='B',s8='b',u16='H',s16='h',u32='I')
def rd(a,t,n): return struct.unpack_from('>%d%s'%(n,FM[t]),B,a)
def ax(x):
    if not x: return '-'
    v=D['vars'].get(x.get('v')) ; s=x.get('s') or v
    nm=s[0] if s else x.get('v') or '?'
    if x.get('a'): r=rd(x['a'],x['t'],x['n']); bad='' if all(p<q for p,q in zip(r,r[1:])) else '!!NONMONO'
    elif x.get('L'): q=rd(x['L'][0]+2,x['L'][1],2); r=q; bad='' if rd(x['L'][0],'u16',1)[0]==x['n'] and q[0]<q[1] else '!!LIN'
    else: r=(0,x['n']-1); bad='(no axis)'
    f=s[2] if s else 1
    return '%s[%g..%g]%s'%(nm,r[0]*f,r[-1]*f,bad)
for t in D['tabs']:
    r=rd(t['a'],t['t'],t['nx']*t['ny']); z=t.get('z') or [1,0,'',0]
    l='%X %-40s %dx%d %s | %s | %g..%g %s'%(t['a'],t.get('n','')[:40],t['nx'],t['ny'],ax(t['x']),ax(t['y']),min(r)*z[0]+z[1],max(r)*z[0]+z[1],z[2])
    if 'n' in t or '!!' in l: print(l)
