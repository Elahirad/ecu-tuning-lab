"""Write TABLES.md (named tables, settings, inputs) and all_tables.csv (everything) into each ECU's docs.   python table_list.py"""
import os, json, csv
H = os.path.dirname(os.path.abspath(__file__)); EXP = os.path.join(H, '..', '..', 'Experiments')
DOCS = {'aecs': ('AECS DENA', 'EF7_WithVacum_34A8T4P38B'), 'kesens': ('KESENS', '207_2001BA0095'), 'd6at': ('D6AT DENA', 'IK02121580')}
CONF = {'v': 'traced', 'p': 'probable', 'u': 'unknown'}
cell = lambda s: ' '.join(str(s or '').split()).replace('|', '\\|').replace('**', '')
for id, p in DOCS.items():
    D = json.load(open(os.path.join(H, 'ecus', id, 'defs.json'), encoding='utf-8')); out = os.path.join(EXP, *p, 'docs')
    old = any(t.get('o') for t in D['tabs']); hx = lambda a: '' if a is None else '0x%05X' % a
    def ax(x):
        if not x: return ''
        s = x.get('s') or D['vars'].get(x.get('v')); return s[0] if s else 'RAM ' + x['v'] if x.get('v') else '?'
    def unit(z): return 'raw' if not z or tuple(z[:2]) == (1, 0) and not z[2] else '%s%s%s' % ('×%.6g' % z[0], ' %+g' % z[1] if z[1] else '', ' ' + z[2] if z[2] else '')
    L = ['# Named tables and settings', '', 'Generated from the editor\'s `defs.json` by `ECU Editor/src/table_list.py`; do not edit by hand. Addresses are file offsets of the first data cell. "Traced" means the code was followed; "probable" means inferred. The unnamed tables are in [all_tables.csv](all_tables.csv).', '']
    for g, name, *_ in D['groups']:
        ps = [x for x in D['par'] if x['g'] == g]; ts = [t for t in D['tabs'] if t['g'] == g and t.get('n')]
        if not ps and not ts: continue
        L += ['## ' + name, '']; oh = ' Old build |' if old else ''
        if ps: L += ['| Setting | Address |%s Type | Scale | Sure? | Note |' % oh, '|---|---|%s---|---|---|---|' % ('---|' if old else '')] + ['| %s | %s |%s %s | %s | %s | %s |' % (cell(x['n']), hx(x['a']), ' %s |' % hx(x.get('o')) if old else '', x['t'], unit(x['z']), CONF[x.get('c') or 'u'], cell(x['note'])) for x in ps] + ['']
        if ts: L += ['| Table | Address |%s Type | Size | Axes | Scale | Sure? | Note |' % oh, '|---|---|%s---|---|---|---|---|---|' % ('---|' if old else '')] + ['| %s | %s |%s %s | %s | %s | %s | %s | %s |' % (cell(t['n']), hx(t['a']), ' %s |' % hx(t.get('o')) if old else '', t['t'], t['nx'] if t['ny'] == 1 else '%d×%d' % (t['nx'], t['ny']), ' × '.join(filter(None, (ax(t['x']), ax(t['y'])))), unit(t.get('z')), CONF[t.get('c') or 'u'], cell(t.get('note'))) for t in ts] + ['']
    L += ['## Inputs (RAM variables)', '', '| RAM | Meaning | Scale | Sure? | Note |', '|---|---|---|---|---|'] + ['| %s | %s | %s | %s | %s |' % (k, cell(v[0]), unit([v[2], v[3], v[1], 0]), CONF[v[4]], cell(v[5])) for k, v in sorted(D['vars'].items())]
    open(os.path.join(out, 'TABLES.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
    with open(os.path.join(out, 'all_tables.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['address', 'old_build_address', 'type', 'nx', 'ny', 'x_input', 'y_input', 'x_axis_address', 'y_axis_address', 'area', 'name', 'scale', 'confidence', 'size_uncertain', 'layout_guessed', 'read_by'])
        for t in D['tabs']: w.writerow([hx(t['a']), hx(t.get('o')), t['t'], t['nx'], t['ny'], ax(t['x']), ax(t['y']), hx((t['x'] or {}).get('a')), hx((t['y'] or {}).get('a')), t['g'], t.get('n', ''), unit(t.get('z')), CONF[t.get('c') or 'u'], t.get('unc', ''), t.get('auto', ''), ' '.join(t.get('u', []))])
    print(id, sum(1 for t in D['tabs'] if t.get('n')), 'named of', len(D['tabs']))
