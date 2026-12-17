"""T3G gate (2026-12-17; Astra review/b1_relief_1217/r3/astra.md s5.5). usage: python t3g_gates.py <out dir>; last line 'T3G FEA GATE PASS|FAIL', exit 0 / 1.
Reads THIS run only: steps.txt (every step rc 0), the B1 logs, and the full-precision v2b_B1_s17c<L><tag>_tt3.json.
Per run: exact 18 B1 cases; 'yield basis 159'; SPRING_J2 11.1; 6808 radial-only; real pin; 'J1SUP real' with selected area 80..230 mm2;
tt3 json thicknesses == 4.75 / 6.35 / 11.1 / 12.7 and the 10 named sections present. GATED runs (r3 c + m, tag _t3g): every case margin
(SY / max masked TT3 stress, unrounded) is a finite number >= 1.0, and every named section is resolved with SY / stress >= 1.0.
The released run (_t3grel) is reported for comparison only, as are the T3D reference logs (nominal annulus support)."""
import sys, os, re, json, math
O = sys.argv[1]; why = []; out = []
B1N = sorted(("S4", "CR'", 'G1o+', 'G1l+', 'G2o+', 'E1o+', 'E1l+', 'PK2+', 'PKA2+', 'G1o-', 'G1l-', 'G2o-', 'E1o-', 'E1l-', 'PK2-', 'PKA2-', 'PK1', 'PKA1'))
SECT = ['relief_in_+x', 'relief_in_-x', 'relief_out_+x', 'relief_out_-x', 'tabroot_+x', 'tabroot_-x', 'tap_+x', 'tap_-x', 'j1edge_+y', 'j1edge_+x']
RUNS = [('c', '_t3g', True), ('m', '_t3g', True), ('c', '_t3grel', False)]
SY = 159.0
st = open(os.path.join(O, 'steps.txt')).read() if os.path.isfile(os.path.join(O, 'steps.txt')) else ''
bad = [l for l in st.splitlines() if l.startswith('== ') and ' rc ' in l and not re.search(r' rc 0 ', l + ' ') and 'gates' not in l]
if bad: why.append('steps with rc != 0: ' + ' | '.join(bad))
for L, X in [(l, x) for l, x, _ in RUNS]:
    if not re.search(r'^== FEA B1 %s %s .* rc 0 ' % (L, X), st, re.M): why.append(f'FEA B1 {L} {X}: no rc 0 step line')
R = {}
for L, X, gated in RUNS:
    tag = f'{L}{X}'; lg = os.path.join(O, f'B1_s17c{tag}.log'); js = os.path.join(O, f'v2b_B1_s17c{tag}_tt3.json'); w = []
    if not os.path.isfile(lg): w.append('log missing'); txt = ''
    else: txt = open(lg).read()
    for pat, nm in ((r'yield basis 159\b', '159 basis'), (r'^SPRING_J2 override 11\.1 ', 'SPRING_J2 11.1'), (r'^6808 B1 pin comps \(0, 2\) RADIAL-ONLY', '6808 radial'),
                    (r'^real pin: master .* -> \[\s*0\.\s+15\.65\s+162\.2\s*\]', 'real pin')):
        if not re.search(pat, txt, re.M): w.append(f'{nm} line missing')
    m = re.search(r'^J1SUP real: facets (\d+) of (\d+), area ([\d.]+) mm2', txt, re.M)
    if not m: w.append('J1SUP real line missing')
    elif not (80 <= float(m.group(3)) <= 230): w.append(f'J1SUP area {m.group(3)} outside 80..230')
    if not os.path.isfile(js): w.append('tt3 json missing'); d = None
    else:
        d = json.load(open(js))
        if sorted(d.get('cases', {})) != B1N: w.append(f"cases {sorted(d.get('cases', {}))} != the 18 B1 cases")
        if sorted(d.get('thicknesses', [])) != [4.75, 6.35, 11.1, 12.7]: w.append(f"thicknesses {d.get('thicknesses')}")
        if sorted(s['name'] for s in d.get('section_specs', [])) != sorted(SECT): w.append('section specs differ')
    mins = None; smin = None
    if d:
        ms = []; ss = []
        for k, c in d['cases'].items():
            mg = c.get('margin')
            if mg is None or not math.isfinite(mg): w.append(f'{k} margin {mg}')
            else: ms.append((mg, k))
            for nm in SECT:
                q = c.get('sections', {}).get(nm)
                if not q or q.get('stress') is None:
                    if gated: w.append(f'{k} section {nm} unresolved')
                else: ss.append((SY / q['stress'], k, nm))
            for q in c.get('unresolved', []): out.append(f'  note {tag} {k} unresolved peak {round(q["peak"], 1)} at {[round(v, 1) for v in q["at"]]}')
        mins = min(ms) if ms else None; smin = min(ss) if ss else None
        if gated:
            low = sorted(x for x in ms if x[0] < 1.0)
            if low: w.append(f'margin < 1.0: {[(round(a, 4), b) for a, b in low]}')
            lows = sorted(x for x in ss if x[0] < 1.0)
            if lows: w.append(f'section margin < 1.0: {[(round(a, 4), b, c) for a, b, c in lows]}')
            if not ms: w.append('no margins')
    R[tag] = d
    if gated: why += [f'{tag}: {x}' for x in w]
    out.append(f"{tag}: {'GATED' if gated else 'COMPARE'} min margin {None if not mins else (round(mins[0], 4), mins[1])}, min section {None if not smin else (round(smin[0], 4), smin[1], smin[2])}, J1SUP {m.group(3) if m else None} mm2, {'OK' if not w else 'ISSUES: ' + '; '.join(w)}")
out.append('\n# per case margin (unrounded): r3 c / r3 m / released c (all J1SUP real)')
for k in B1N:
    v = [R.get(t) and R[t]['cases'].get(k, {}).get('margin') for t in ('c_t3g', 'm_t3g', 'c_t3grel')]
    out.append(f"  {k:6s} " + ' / '.join('None' if x is None else f'{x:.4f}' for x in v) + ('  (r3 c / rel c = %.3f)' % (v[0] / v[2]) if v[0] and v[2] else ''))
out.append('\n# named sections, r3 m: SY / stress per case (min)')
if R.get('m_t3g'):
    for nm in SECT:
        vals = [(SY / c['sections'][nm]['stress'], k) for k, c in R['m_t3g']['cases'].items() if c.get('sections', {}).get(nm, {}).get('stress')]
        out.append(f'  {nm:14s} ' + (f'{min(vals)[0]:.3f} ({min(vals)[1]})' if vals else 'unresolved'))
out += ['', 'reasons: ' + ('; '.join(why) if why else 'none'), 'T3G FEA GATE ' + ('FAIL' if why else 'PASS')]
print('\n'.join(out)); sys.exit(1 if why else 0)
