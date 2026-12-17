"""B4 relief r3 VARIANT gate (2026-12-17): the r2b rules PLUS "not weaker than the control": every case fix TT3 >= 0.98 x control TT3,
fix corner zone u <= max(1.0, 1.03 x control corner u) (was <= 1.0 absolute). Last line "B4 RELIEF R3 <VARIANT> FEA PASS|FAIL".
r2b rules: B4 relief r2b gate. usage: python summarise.py <out dir>; exit 0 = PASS, 1 = FAIL. Needs: both runs rc 0 (steps.txt), both json + logs, SY 159,
the SAME case set (>= 14), finite zone values (a 4 mm / 3 mm ring may be empty only if its 10 mm ring has samples), per case:
  fix fea_b verdict PASS where the control's is PASS; fix TT3 >= 1.0, or (control TT3 < 1.0: the accepted PKA4 residual) fix TT3 >= control TT3 - 0.01;
  fix corner zones u <= 1.0; fix j5 zone u <= max(1.0, 1.03 x control)."""
import json, os, sys, re, math
O = sys.argv[1]; why = []; V = os.environ.get('VARIANT', '?'); L = [f'# B4 relief r3 {V} vs released control: RESULT', '']
st = open(os.path.join(O, 'steps.txt')).read() if os.path.isfile(os.path.join(O, 'steps.txt')) else ''
for t in ('_rel_ctl', '_rel_fix'):
    m = re.search(r'== B4%s .* rc (\d+)' % t, st)
    if not m or m.group(1) != '0': why.append(f'run B4{t} rc {m.group(1) if m else "missing"}')
def tt3(f):
    d, prev = {}, None
    if not os.path.isfile(f): return d
    for l in open(f).read().splitlines():
        m = re.match(r'\s+TT3 ([\d.]+)', l)
        if m: prev = float(m.group(1)); continue
        m = re.match(r'\s+(\S+)\s+need ([\d.]+) \|', l)
        if m: d[m.group(1)] = prev; prev = None
    return d
J = {}
for t in ('ctl', 'fix'):
    p = os.path.join(O, f'v2b_B4_rel_{t}.json')
    if not os.path.isfile(p): why.append(f'missing {p}'); continue
    J[t] = json.load(open(p))
    if abs(J[t].get('sy', 0) - 159) > 0.01: why.append(f'{t} SY {J[t].get("sy")} != 159')
T = {t: tt3(os.path.join(O, f'B4_rel_{t}.log')) for t in ('ctl', 'fix')}
if len(J) == 2:
    kc, kf = set(J['ctl']['cases']), set(J['fix']['cases'])
    if kc != kf or len(kf) < 14: why.append(f'case sets differ or < 14: ctl {sorted(kc)} fix {sorted(kf)}')
    L.append('| case | need | fix TT3 / ctl | fix fea_b / ctl | fix cA4 cA10 cA15 | fix cB4 cB10 cB15 | fix j5 3/6/10 | ctl j5 3/6/10 | fix global vm at |'); L.append('|---|---|---|---|---|---|---|---|---|')
    f_ = lambda v: 'None' if v is None else f'{v:.3f}'
    for k in sorted(kf & kc):
        F, C = J['fix']['cases'][k], J['ctl']['cases'][k]; zf, zc = F['zones'], C['zones']
        for z in ('cA', 'cB', 'j5'):
            rr = (3, 6, 10) if z == 'j5' else (4, 10, 15)
            for r in rr:
                v = zf[f'{z}_{r}']['u_max']
                if v is not None and not math.isfinite(v): why.append(f'{k} {z}_{r} not finite')
            if zf[f'{z}_{rr[1]}']['u_max'] is None: why.append(f'{k} {z} zone empty at {rr[1]} mm')
        cu = max(zf[f'{z}_{r}']['u_max'] or 0 for z in ('cA', 'cB') for r in (4, 10, 15))
        cuc = max(zc[f'{z}_{r}']['u_max'] or 0 for z in ('cA', 'cB') for r in (4, 10, 15))
        if cu > max(1.0, 1.03 * cuc): why.append(f'{k} corner u {cu:.3f} > max(1, 1.03 x ctl {cuc:.3f})')
        ju, jc = max(zf[f'j5_{r}']['u_max'] or 0 for r in (3, 6, 10)), max(zc[f'j5_{r}']['u_max'] or 0 for r in (3, 6, 10))
        if ju > max(1.0, 1.03 * jc): why.append(f'{k} j5 u {ju:.3f} > max(1, 1.03 x ctl {jc:.3f})')
        if C['fea_b']['verdict'] == 'PASS' and F['fea_b']['verdict'] != 'PASS': why.append(f'{k} fea_b {F["fea_b"]["verdict"]} (ctl PASS)')
        tf, tc = T['fix'].get(k), T['ctl'].get(k)
        if tf is None: why.append(f'{k} no fix TT3')
        elif tc is not None and tf < 0.98 * tc: why.append(f'{k} TT3 {tf} < 0.98 x ctl {tc}')
        elif tf < 1.0 and not (tc is not None and tc < 1.0 and tf >= tc - 0.01): why.append(f'{k} TT3 {tf} (ctl {tc})')
        L.append(f"| {k} | {F['need']} | {tf} / {tc} | {F['fea_b']['verdict']} / {C['fea_b']['verdict']} | {' '.join(f_(zf[f'cA_{r}']['u_max']) for r in (4, 10, 15))} | {' '.join(f_(zf[f'cB_{r}']['u_max']) for r in (4, 10, 15))} | {' '.join(f_(zf[f'j5_{r}']['u_max']) for r in (3, 6, 10))} | {' '.join(f_(zc[f'j5_{r}']['u_max']) for r in (3, 6, 10))} | {F['global']['vm']:.1f} at {F['global']['at']} |")
L += ['', 'reasons: ' + ('; '.join(why) if why else 'none'), '', f'B4 RELIEF R3 {V} FEA ' + ('FAIL' if why else 'PASS')]
print('\n'.join(L)); sys.exit(1 if why else 0)
