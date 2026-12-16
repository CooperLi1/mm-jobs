"""Collect the 4 runs into RESULT.md: per case W5-zone utilisation (2/4/10 mm) for W5 vs control, the ratio, the global peak, and the decision rule."""
import json, sys, os
O = sys.argv[1]; L = []
for m in ('loc', 'h16'):
    try: w = json.load(open(os.path.join(O, f'v2b_B4_w5{m}.json')))['cases']; c = json.load(open(os.path.join(O, f'v2b_B4_ctl{m}.json')))['cases']
    except Exception as e: L.append(f'## {m}: MISSING ({e})'); continue
    L.append(f'## mesh {m} (SH5 support r 15..25)\n\n| case | need | W5 u 2mm | 4mm | 10mm | ctl u 2mm | 4mm | 10mm | 2mm ratio | global vm MPa (u) at / dist to W5 edge | W5 run verdict |\n|---|---|---|---|---|---|---|---|---|---|---|')
    for k, v in w.items():
        cv = c.get(k, {}); g = v['global']; u = [v[f'w5_{r}mm']['u_max'] for r in (2, 4, 10)]; uc = [cv.get(f'w5_{r}mm', {}).get('u_max') for r in (2, 4, 10)]
        ra = round(u[0] / uc[0], 3) if u[0] and uc[0] else None
        L.append(f"| {k} | {v['need']} | {u[0]} | {u[1]} | {u[2]} | {uc[0]} | {uc[1]} | {uc[2]} | {ra} | {g['vm']} ({g['u']}) at {g['at']} / {g['dist_to_W5_edge']} | {v['fea_b']['verdict']} |")
    um = max((v['w5_4mm']['u_max'] or 0) for v in w.values()); rm = max(((v['w5_4mm']['u_max'] or 0) / (c[k]['w5_4mm']['u_max'] or 1e-9)) for k, v in w.items() if k in c)
    L.append(f'\n**{m}: max W5 utilisation within 4 mm = {um:.3f}; max ratio W5 / control (4 mm) = {rm:.3f}. Rule: KEEP if <= 1.0 in every case AND ratio <= 1.05.** -> {"KEEP" if um <= 1.0 and rm <= 1.05 else "DROP"}\n')
print('# B4 W5 stress check: RESULT\n'); print('\n'.join(L))
