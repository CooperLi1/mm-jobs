"""B4 relief: per case corner-zone utilisation (2/4/10 mm from C, web only) fix vs control, global peak, verdicts. Rule: fix OK if corner u <= 1.0 in every case and fea_b verdict PASS."""
import json, os, sys, glob
O = sys.argv[1]; L = ['# B4 corner relief stress check: RESULT', '']
J = {os.path.basename(f): json.load(open(f))['cases'] for f in glob.glob(os.path.join(O, '*.json'))}
print('json files', sorted(J))
fx = next((v for k, v in J.items() if 'fix' in k), None); ct = next((v for k, v in J.items() if 'ctl' in k), None)
if not fx or not ct: print('MISSING json'); sys.exit(1)
L.append('| case | need | fix u 2/4/10 mm | control u 2/4/10 mm | fix global vm (u) at | ctl global vm (u) | fix verdict | ctl verdict |'); L.append('|---|---|---|---|---|---|---|---|')
ok = True
for k, v in fx.items():
    c = ct.get(k, {}); u = [v[f'cor_{r}mm']['u_max'] for r in (2, 4, 10)]; uc = [c.get(f'cor_{r}mm', {}).get('u_max') for r in (2, 4, 10)]
    ok = ok and max(x or 0 for x in u) <= 1.0 and v['fea_b']['verdict'] == 'PASS'
    L.append(f"| {k} | {v['need']} | {u} | {uc} | {v['global']['vm']} ({v['global']['u']}) at {v['global']['at']} | {c.get('global', {}).get('vm')} ({c.get('global', {}).get('u')}) | {v['fea_b']['verdict']} | {c.get('fea_b', {}).get('verdict')} |")
L.append(''); L.append('B4 RELIEF FEA ' + ('PASS' if ok else 'FAIL'))
print('\n'.join(L))
