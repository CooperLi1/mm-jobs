"""How much room is there UNDER the front keel floor (x 215..395, |y| <= 165) at the lift bottom stop (incl. 4.75 over-travel)?
Highest base / column / wheel point under that footprint vs the keel floor (dz -134.5) and the gusset bottom edge (dz -150). Robot frame."""
import os, sys, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import g2 as G
BV2 = os.path.join(G.ENC, 'base_v2'); sys.path.insert(0, BV2)
import mesh as M
OT = 4.75
bar = G.B_LOW - OT
enc = pickle.load(open(os.path.join(BV2, 'cache', 'enc.pkl'), 'rb'))
groups = [(e['name'], e['P'].astype(float), e['T']) for e in enc]
mech = M.mech()
for g in ('base', 'wheels', 'column', 'lift_fixed'):
    if g in mech: groups.append((g, *mech[g]))
rows = []
for nm, P, T in groups:
    S = M.samples(P, T, 2.0, box=([215, -165, 0], [395, 165, bar - 100]))
    if len(S) == 0: continue
    k = int(S[:, 2].argmax()); rows.append((float(S[k, 2]), nm, S[k].round(1).tolist()))
rows.sort(reverse=True)
print(f'bar top at bottom over-travel z {bar:.2f}; keel floor z {bar - 134.5:.2f}; gusset edge z {bar - 150:.2f}')
for z, nm, p in rows[:15]:
    print(f'  {nm:50s} top z {z:8.2f} at {p}   room under keel floor {bar - 134.5 - z:7.2f}  under gusset edge {bar - 150 - z:7.2f}')
for xs in ((215, 260), (260, 320), (320, 395)):
    for ys in ((0, 110), (110, 135), (135, 165)):
        best = None
        for nm, P, T in groups:
            S = M.samples(P, T, 2.0, box=([xs[0], -ys[1], 0], [xs[1], ys[1], bar - 100]))
            if len(S) == 0: continue
            S = S[np.abs(S[:, 1]) >= ys[0]]
            if len(S) == 0: continue
            z = float(S[:, 2].max())
            if best is None or z > best[0]: best = (z, nm)
        print(f'  zone x {xs} |y| {ys}: highest {best}  room under keel floor {bar - 134.5 - best[0] if best else None}')
print('UNDER_KEEL DONE')
