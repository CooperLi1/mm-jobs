"""Astra r4e follow-up (2026-12-12): amp-base ledge + d9 cup tunnels. Targeted rows only; the full ci4_chk5 run covers the rest."""
import os, sys, json, time
import numpy as np, cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ci_r4 as M
sh = M.sh; t0 = time.time(); out = dict(rows=[])
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); p = d.PointOnShape1(1); return round(d.Value(), 3), [round(v, 2) for v in (p.X(), p.Y(), p.Z())]
def ivol(a, b):
    try: return round(float(sh(a).intersect(sh(b)).Volume()), 3)
    except Exception: return float('nan')
def comp(lst): return cq.Compound.makeCompound([sh(o) for o in lst])
def row(a, v): out['rows'].append([a, v]); print(a, v, flush=True)
def driver(p, d, Sx=M.M3, tip_l=8.0, shank_l=72.0, hd=25.0, hl=100.0):
    o = tuple(p[i] - d[i] * Sx['head_h'] for i in range(3)); n_ = tuple(-v for v in d)
    pl = lambda q: cq.Plane(origin=q, xDir=(1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0), normal=n_)
    q1 = tuple(o[i] + n_[i] * tip_l for i in range(3)); q2 = tuple(q1[i] + n_[i] * shank_l for i in range(3))
    return (cq.Workplane(pl(o)).circle(1.15).extrude(tip_l).union(cq.Workplane(pl(q1)).circle(3.0).extrude(shank_l)).union(cq.Workplane(pl(q2)).circle(hd / 2).extrude(hl)))
P, S = M.parts(); car = sh(P["carrier"])
cq.exporters.export(cq.Workplane().add(car), os.path.join(HERE, 'out', 'carrier_r4e.step')); print('wrote out/carrier_r4e.step', flush=True)
row('carrier valid / solids / cm3', (car.isValid(), len(car.Solids()), round(car.Volume() / 1000, 3)))
C4P = next(f for f in [os.path.join(HERE, '..', '..', '..', 'lift', 'c4', k, 'C4_mY.step') for k in ('out', 'out_cloud_c4')] if os.path.exists(f))   # lift/c4/out first (r4e taps)
print('C4 file', os.path.relpath(C4P, HERE), flush=True)
c4 = cq.importers.importStep(C4P).val()
L = M.AMP_LEDGE
ledge = car.intersect(sh(M.box((58.5, 66.3), (-131.0, -115.0), (1277.0, 1282.0))))
row('amp base vs carrier ivol (must be 0)', ivol(P['amp_base'], car))
row('amp base vs carrier min (ledge contact, need 0)', dist(P['amp_base'], car))
row('amp base bottom z / ledge top z', (round(sh(P['amp_base']).BoundingBox().zmin, 2), L['z'][1]))
row('ledge vs amp cap (need 0.3)', dist(ledge, P['amp_cap']))
row('ledge vs amp screws (need 0.3)', dist(ledge, comp(P['screws_amp'])))
row('ledge vs -Y LED rail (need 1.5)', dist(ledge, P['lr_mY']))
row('ledge vs -Y LED strip (need 0.3)', dist(ledge, P['strip_mY']))
row('ledge vs real C4 -Y (need 0.3)', dist(ledge, c4))
for i, (p, d, Ln) in enumerate(S['amp_pad']):
    row(f'driver amp_pad {i + 1} vs carrier incl. ledge (need 0.3)', dist(driver(p, d), car))
for i, (p, d, Ln) in enumerate(S['cup']):
    tv = driver(p, d); row(f'driver cup {i + 1} vs carrier, d9 tunnel (need 0.3)', dist(tv, car))
    row(f'driver cup {i + 1} vs amp base + cap (service, need 0.3)', dist(tv, comp([P['amp_base'], P['amp_cap']])))
w = sh(M.box((51.0, 60.0), (-117.0, -116.35), (1292.5, 1331.5)))
for x, z in M.TUN_PTS:
    row(f'tunnel ({x}, {z}) washer float radial (d9 - d7)/2', (M.TUN['d'] - 7.0) / 2)
    row(f'tunnel ({x}, {z}) wall to pad edges x 49 / 62', (round(x - M.TUN['d'] / 2 - 49.0, 2), round(62.0 - x - M.TUN['d'] / 2, 2)))
for x, z in M.TUN_PTS:   # tunnel-to-tap alignment on the tapped C4 (axis must be open, metal 2.0 off axis = tap pilot d2.5 wall)
    row(f'C4 tap at tunnel axis ({x}, {z}): axis open / metal at r 2.0 (4 dirs)', (not sh(c4).isInside(cq.Vector(x, -108.0, z), 0.001), [sh(c4).isInside(cq.Vector(x + dx, -108.0, z + dz), 0.001) for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2))]))
for x, z in ((24.0, 1284.0), (46.0, 1284.0)): row(f'old cup hole ({x}, {z}) gone (metal at axis)', sh(c4).isInside(cq.Vector(x, -108.0, z), 0.001))
H = M.W62_HOLE; hx, hz, hr = H['x'], H['z'], H['d'] / 2   # W62 exit d4.5 (Codex M31)
bore = sh(M.cyl_y(hx, hz, hr - 0.05, -116.5, -111.5))
row('W62 exit d4.5: carrier inside the bore y -116.5..-111.5 (must be 0 mm3)', ivol(bore, car))
env = sh(M.cyl_y(hx, hz, hr, -116.5, -100.0))
row('W62 exit envelope (d4.5, out to y -100) vs real C4 (static need 0.5)', dist(env, c4))
row('W62 exit bore edge to bridge / post (x -34 / -33)', (round(-34.0 - (hx + hr), 2), round(-33.0 - (hx + hr), 2)))
row('W62 exit wall left to cup floor (z0 + wall)', round(hz - hr - (M.A.CUP['z'][0] + M.A.CUP['wall']), 2))
row('W62 exit envelope vs -Y LED rail (need 0.5)', dist(env, P['lr_mY']))
def mvv(o, v): return sh(o).translate(cq.Vector(*v))
for dy in (-0.3, -0.8, -1.3):
    path = [(-55.0, dy, 3.0), (0.0, dy, 3.0), (0.0, dy, 0.0)]; best = (1e9, None)
    obs = comp([c4, P['lr_mY'], P['strip_mY']])
    for a, b_ in zip(path[:-1], path[1:]):
        a = np.array(a); b_ = np.array(b_); Lp = float(np.linalg.norm(b_ - a))
        for s_ in np.arange(0.0, Lp + 1e-9, 0.5):
            pos = tuple(a + (b_ - a) * (s_ / max(Lp, 1e-9))); d_, p_ = dist(mvv(ledge, pos), obs)
            if d_ < best[0]: best = (d_, [round(v, 2) for v in pos], p_)
    row(f'ledge slide dy {dy:+.1f} vs C4 + -Y rail + strip (need 0.25)', best)
row('seconds', round(time.time() - t0))
json.dump(out, open(os.path.join(HERE, 'out', 'ledge_r4e.json'), 'w'), indent=1, default=str)
