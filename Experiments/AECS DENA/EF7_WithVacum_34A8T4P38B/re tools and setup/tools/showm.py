import paths,show,engine as E,re,io,sys,contextlib
show.b=open(paths.MANUAL,'rb').read()
A=E.b
skip=re.compile(r' (e_stwu|se_mtlr|se_mflr|e_lmw|e_stmw|se_mr|se_extzh|se_extsh|se_stw|e_lis) ')
def go(*fs):
    done=set()
    for a in fs:
        f=E.fof(a)
        if f in done or f is None: continue
        done.add(f); s=io.StringIO()
        with contextlib.redirect_stdout(s): show.S(f)
        for l in s.getvalue().splitlines():
            if not skip.search(' '+l+' ') or ('se_mr' in l): print(l[:68])
if __name__=='__main__': go(*[int(x,16) for x in sys.argv[1:]])
