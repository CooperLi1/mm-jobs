"""T3D explicit gates (2026-12-15). usage: python t3d_gates.py <out dir>   -> prints per-log verdicts, base comparison, last line 'T3F FEA GATE PASS|FAIL'.
Every expected log must exist and be complete; gated logs need min TT3 >= 1.0 over EVERY case, no FAIL, the 159 basis, the right load / support lines.
Base logs (old fully held 6808, same mesh / loads) must be complete; they are compared case by case, not gated on TT3."""
import sys, re, os
O = sys.argv[1]; ok = True
B1N = ("S4", "CR'", 'G1o+', 'G1l+', 'G2o+', 'E1o+', 'E1l+', 'PK2+', 'PKA2+', 'G1o-', 'G1l-', 'G2o-', 'E1o-', 'E1l-', 'PK2-', 'PKA2-', 'PK1', 'PKA1')   # 18 B1 cases
B2N = ('G2o', 'G2o-', 'G1o', 'G1o-', 'PK2', 'PKA2', 'PK3', 'PKA3', 'SPR1')                                                                    # must-have of 25 B2 cases
# log: (part, gated, base log to compare with, spring-1 mode, radial 6808)
EXP = {'B1_s17cc_t3f.log': ('B1', True, 'B1_s17cc_t3d_ref.log', None, True), 'B1_s17cm_t3f.log': ('B1', True, 'B1_s17cm_t3d_ref.log', None, True),
       'B1_s17cc_t3d_ref.log': ('B1', True, None, None, True), 'B1_s17cm_t3d_ref.log': ('B1', True, None, None, True)}   # T3F 12-17: refs = the 12-15 T3D B1 logs (released relief), copied in
def parse(f):
    L = open(f).read().splitlines(); tt = []; fails = []; prev = None
    for l in L:
        m = re.match(r'\s+TT3 ([\d.]+)', l)
        if m: prev = float(m.group(1)); continue
        m = re.match(r'\s+(\S+)\s+need ([\d.]+) \|.*?(PASS|FAIL|PEAK-ONLY)', l)
        if m:
            tt.append((prev, m.group(1), l.strip()[:160])); prev = None
            if m.group(3) == 'FAIL': fails.append(m.group(1))
    return '\n'.join(L), tt, fails
R = {}
for fn, (part, gated, base, mode, rad) in EXP.items():
    f = os.path.join(O, fn); why = []
    if not os.path.isfile(f):
        print(f'{fn}: MISSING -> FAIL'); ok = False; continue
    txt, tt, fails = parse(f); names = [x[1] for x in tt]; v = [x for x in tt if x[0] is not None]; R[fn] = {x[1]: x[0] for x in tt}
    if 'yield basis 159' not in txt: why.append('no 159 basis')
    nrad = len(re.findall(r'radial-only support (\d+) facets', txt)); zr = [n for n in re.findall(r'radial-only support (\d+) facets', txt) if int(n) == 0]
    if part == 'B1':
        if len(tt) != 18 or sorted(names) != sorted(B1N): why.append('cases %d %s != the 18 B1 cases' % (len(tt), names))
        if not re.search(r'^SPRING_J2 override 11\.1 ', txt, re.M): why.append('SPRING_J2 11.1 line missing')
        if not re.search(r'^6808 B1 pin comps \(0, 2\) RADIAL-ONLY' if rad else r'^6808 B1 pin comps \(0, 1, 2\) FULL', txt, re.M): why.append('6808 B1 pin line wrong / missing')
        if not re.search(r'^real pin: master .* -> \[\s*0\.\s+15\.65\s+162\.2\s*\]', txt, re.M): why.append('real pin line (master -> 6808 centre y 15.65) missing')
    else:
        if len(tt) != 25: why.append('cases %d != 25' % len(tt))
        miss = [n for n in B2N if n not in names]
        if miss: why.append('missing cases %s' % miss)
        if not re.search(r'^6808 BRP support RADIAL-ONLY' if rad else r'^6808 BRP support FULL', txt, re.M): why.append('6808 BRP support line wrong / missing')
        if rad and (nrad < 4 or zr): why.append('radial-only BRP spiders %d (need >= 4, none empty)' % nrad)
        if not rad and nrad: why.append('base has %d radial-only supports' % nrad)
        m = re.search(r'^SPR2 %s post-B-only group F \[([-\d. e]+)\]' % mode, txt, re.M)
        if not m: why.append('SPR2 %s load line missing' % mode)
        else:
            Fv = [float(x) for x in m.group(1).split()]; Fm = sum(x * x for x in Fv) ** 0.5
            if abs(Fm - 377.4) > 0.6: why.append('spring-1 |F| %.1f != 377.4' % Fm)
        m = re.search(r'tie2 facets \[([\d, ]+)\]', txt); c = [int(x) for x in m.group(1).split(',')] if m else []
        if not c or c[0] == 0 or sum(1 for x in c[1:] if x > 0) < 2: why.append('tie2 facets %s (need head > 0 and >= 2 plate patches)' % c)
    if len(v) != len(tt): why.append('%d cases without a TT3 line' % (len(tt) - len(v)))
    mn = min(v) if v else (None, None)
    if gated:
        if fails: why.append('FAIL %s' % fails)
        if not v or mn[0] < 1.0: why.append('min TT3 %s (%s) < 1.0' % mn[:2])
    ok = ok and not why
    print(f"{fn}: {'GATED' if gated else 'BASE '} min TT3 {mn[0]} ({mn[1]}), cases {len(tt)}, radial spiders {nrad}, FAIL {fails}, {'PASS' if not why else 'FAIL ' + '; '.join(why)}")
print('\n# radial-only 6808 vs base (old fully held 6808), TT3 per case; ratio < 0.85 marked <<')
for fn, (part, gated, base, mode, rad) in EXP.items():
    if not base or fn not in R or base not in R: continue
    print(f'{fn} vs {base}:')
    for k, a in R[fn].items():
        b = R[base].get(k)
        if a is None or b is None: print(f'   {k:6s} {a} / {b}'); continue
        print(f"   {k:6s} {a:6.2f} / {b:6.2f}  x{a / b:.2f}{'  <<' if a / b < 0.85 else ''}")
    va = [(x, k) for k, x in R[fn].items() if x is not None]; vb = [(x, k) for k, x in R[base].items() if x is not None]
    if not va or not vb: print('   no TT3 values to compare -> FAIL'); ok = False; continue
    print(f'   min {min(va)} vs base {min(vb)}')
print('T3F FEA GATE', 'PASS' if ok else 'FAIL')
