"""Assemble the single-file editor.   python build.py [output.html]

Every folder in ecus/ with a profile.js and a defs.json becomes an ECU in the editor. Folders starting
with "_" are skipped. The "// order: N" line at the top of profile.js sets the order on the start page."""
import os, sys, re, json
H = os.path.dirname(os.path.abspath(__file__)); R = lambda *n: open(os.path.join(H, *n), encoding='utf-8').read()
TYPES = ('u8', 's8', 'u16', 's16', 'u32')

def check(id, d):
    """Catch the mistakes that would otherwise show up as a blank page."""
    bad = []; say = lambda *a: bad.append(' '.join(map(str, a)))
    groups = {g[0] for g in d.get('groups', [])}; seen = set()
    for k in ('tabs', 'par'):
        for t in d.get(k, []):
            w = '%s 0x%X' % (k, t['a']) if isinstance(t.get('a'), int) else '%s %r' % (k, t)
            for q in ('a', 't', 'g') + (('nx', 'ny') if k == 'tabs' else ('n', 'z')):
                if t.get(q) is None: say(w, 'has no', q)
            if t.get('t') not in TYPES: say(w, 'has unknown type', t.get('t'))
            if t.get('g') not in groups: say(w, 'is in unknown group', t.get('g'))
            if (k, t.get('a')) in seen: say(w, 'is listed twice')
            seen.add((k, t.get('a')))
            for q in 'xy':
                ax = t.get(q)
                if ax and ax.get('n') != t.get('nx' if q == 'x' else 'ny'): say(w, 'axis', q, 'has the wrong number of points')
    if bad: sys.exit('%s/defs.json:\n  ' % id + '\n  '.join(bad[:20]) + ('\n  … %d in all' % len(bad) if len(bad) > 20 else ''))

ecus = []
for id in os.listdir(os.path.join(H, 'ecus')):
    if id.startswith('_') or not os.path.isfile(os.path.join(H, 'ecus', id, 'profile.js')): continue
    js, defs = R('ecus', id, 'profile.js'), R('ecus', id, 'defs.json'); d = json.loads(defs)
    if not re.search(r"\bid:\s*'%s'" % re.escape(id), js): sys.exit("%s/profile.js: its id must be '%s', the folder name" % (id, id))
    check(id, d); m = re.search(r'//\s*order:\s*(\d+)', js)
    ecus.append((int(m[1]) if m else 999, id, js, defs, d))
ecus.sort(key=lambda e: e[:2])
alldefs = '{' + ','.join('%s:%s' % (json.dumps(e[1]), e[3].replace('</', '<\\/')) for e in ecus) + '}'
# each profile runs in its own scope, so two ECUs can use the same helper names
profiles = '\n'.join('(() => {\n%s\n})();' % e[2] for e in ecus)
code = '\n'.join([R('core.js'), profiles, R('ui1.js'), R('ui2.js')])
html = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ECU editor</title>
<style>%s</style></head><body>
<header id="top"></header>
<aside><div class="sf"><input id="q" type="search" placeholder="Search tables and notes" aria-label="Search tables and notes"><select id="filt" aria-label="Which tables to show"><option value="all">All tables</option><option value="named">Only identified ones</option><option value="edit">Only edited</option><option value="diff">Only different from comparison</option></select></div><nav id="nav"></nav></aside>
<main tabindex="-1"></main><dialog id="dlg"></dialog><div id="toast" role="status"></div><input type="file" id="fi" multiple accept=".bin,.ori,.mod,.hex" hidden>
<script>const ALLDEFS=%s;</script>
<script>%s</script>
</body></html>''' % (R('app.css'), alldefs, code)
out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', 'ECU_Editor.html'))
open(out, 'w', encoding='utf-8', newline='\n').write(html)
for e in ecus: print('%-10s %5d tables %4d settings %6d single values' % (e[1], len(e[4]['tabs']), len(e[4]['par']), len(e[4].get('raw', []))))
print(out, len(html) // 1024, 'KB')
