"""Wrist option A gates (2026-12-16 late, cloud job v2_arm_1216_late).
1) KP_J5 in arm_v2b (KP5REV=A, default) == out/kp_j5_A/KP_J5A_L.step (symmetric difference < 0.5 mm3).
2) Cable loops of wrist stage A (J4a / J4b / J4u, link-3 frame per q4) under covers' closed bay flat (x 469.6..486, y -41..+4.5): top of every cable
   (centre z + d/2) <= 331.6 (lid underside 334.6 - 3) at every saved q4. usage: python wrist_A_gates.py <loop dir> [<loop dir> ...]  (exit 0 all pass)."""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = {}; ok = True
if os.environ.get('PARITY', '1') == '1':
    os.environ['LIB'] = '1'; g = {'__file__': os.path.join(HERE, 'arm_v2b.py'), '__name__': 'arm_lib'}
    try: exec(compile(open(g['__file__']).read(), g['__file__'], 'exec'), g)
    except SystemExit: pass
    cq = g['cq']; k = g['KPARTS']['KP_J5'][0]; ref = cq.importers.importStep(os.path.join(HERE, 'out', 'kp_j5_A', 'KP_J5A_L.step')).val()
    R['parity_mm3'] = [round(k.cut(ref).Volume(), 3), round(ref.cut(k).Volume(), 3)]; R['kp_vol'] = round(k.Volume(), 1)
    R['parity_ok'] = max(R['parity_mm3']) < 0.5; ok &= R['parity_ok']
for d in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(d, 'J4*.npz'))):
        z = np.load(f); dd = float(z['d']); worst = (-99.0, None)
        for q, x in zip(z['q'], z['pts']):
            m = (x[:, 0] >= 469.6) & (x[:, 0] <= 486.0) & (x[:, 1] >= -41.0) & (x[:, 1] <= 4.5)
            if m.any():
                t = float(x[m, 2].max()) + dd / 2
                if t > worst[0]: worst = (round(t, 2), float(q))
        R[f] = dict(top_under_flat=worst[0], at_q4=worst[1], ok=worst[0] <= 331.6); ok &= R[f]['ok']
R['pass'] = bool(ok); print(json.dumps(R, indent=1)); json.dump(R, open(os.environ.get('OUTG', 'wrist_A_gates.json'), 'w'), indent=1)
sys.exit(0 if ok else 1)
