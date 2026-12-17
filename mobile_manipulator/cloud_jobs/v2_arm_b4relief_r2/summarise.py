"""B4 relief: per case corner-zone utilisation (4/10/15 mm from C, web only) fix vs control, global peak, verdicts. Rule: fix OK if corner u <= 1.0 in every case and fea_b verdict PASS."""
import json, os, sys, glob
O = sys.argv[1]; L = ['# B4 corner relief stress check: RESULT', '']
J = {os.path.basename(f): json.load(open(f))['cases'] for f in glob.glob(os.path.join(O, '*.json'))}
print('json files', sorted(J))
fx = next((v for k, v in J.items() if 'fix' in k), None); ct = next((v for k, v in J.items() if 'ctl' in k), None)
if not fx or not ct: print('MISSING json'); sys.exit(1)
L.append('| case | need | fix u 4/10/15 mm | control u 4/10/15 mm | fix global vm (u) at | ctl global vm (u) | fix verdict | ctl verdict |'); L.append('|---|---|---|---|---|---|---|---|')
ok = True
for k, v in fx.items():
    c = ct.get(k, {}); u = [v[f'cor_{r}mm']['u_max'] for r in (4, 10, 15)]; uc = [c.get(f'cor_{r}mm', {}).get('u_max') for r in (4, 10, 15)]
    ok = ok and all(x is not None for x in u) and max(u) <= 1.0 and v['fea_b']['verdict'] == 'PASS'   # r2: a missing zone sample FAILS (Astra 12-17)
    L.append(f"| {k} | {v['need']} | {u} | {uc} | {v['global']['vm']} ({v['global']['u']}) at {v['global']['at']} | {c.get('global', {}).get('vm')} ({c.get('global', {}).get('u')}) | {v['fea_b']['verdict']} | {c.get('fea_b', {}).get('verdict')} |")
L.append(''); L.append('B4 RELIEF FEA ' + ('PASS' if ok else 'FAIL'))
print('\n'.join(L))
