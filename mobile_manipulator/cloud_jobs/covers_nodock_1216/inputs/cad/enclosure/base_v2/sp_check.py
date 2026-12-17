"""2026-12-03 self-plug inlet check: every exported base_v2 part (out/frozen/*.step) x the robot-mounted self-plug parts (cad/self_plug/out
SP1 / SP2 / VND_C003_17 socket), exact OCC common volume (pass <= 0.5 mm3); and the material removed from BF-L vs the pre-cut STEP
(out/frozen_pre_selfplug/BF_L_band_front_corner.step), per hole, as a check that only the 3 wall holes were cut. -> out/sp_check.json"""
import os, glob, json, math
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, '..', '..', 'self_plug', 'out')
import enc_params as EP
def ld(f): return cq.importers.importStep(f).val()
sp = {n: ld(os.path.join(SP, n + '.step')) for n in ('SP1_inlet_funnel', 'SP2_socket_carrier', 'VND_C003_17_socket')}
res = dict(pairs=[], fail=0)
for f in sorted(glob.glob(os.path.join(HERE, 'out', 'frozen', '*.step'))):
    if 'assembly' in f or 'hardware' in f: continue
    a = ld(f); ba = a.BoundingBox()
    for n, b in sp.items():
        bb = b.BoundingBox()
        if ba.xmin > bb.xmax or bb.xmin > ba.xmax or ba.ymin > bb.ymax or bb.ymin > ba.ymax or ba.zmin > bb.zmax or bb.zmin > ba.zmax: continue
        v = a.intersect(b).Volume(); bad = v > 0.5; res['fail'] += bad
        res['pairs'].append(dict(base=os.path.basename(f), sp=n, vol=round(v, 3), fail=bad)); print('FAIL' if bad else 'ok  ', os.path.basename(f), n, round(v, 3), flush=True)
old = ld(os.path.join(HERE, 'out', 'frozen_pre_selfplug', 'BF_L_band_front_corner.step')); new = ld(os.path.join(HERE, 'out', 'frozen', 'BF_L_band_front_corner.step'))
rem = old.cut(new); res['removed_total'] = round(rem.Volume(), 1); res['added'] = round(new.cut(old).Volume(), 3)
n = cq.Vector(1, 1, 0).normalized()
for name, c, d in EP.SELF_PLUG['holes']:
    c = cq.Vector(*c); cyl = cq.Solid.makeCylinder(d / 2 + 0.05, 40, c - n * 20, n)
    v = rem.intersect(cyl).Volume(); res[f'removed_{name}'] = round(v, 1); res[f'wall_equiv_{name}'] = round(v / (math.pi * d * d / 4), 2)
res['removed_outside_holes'] = round(res['removed_total'] - sum(res[f'removed_{h[0]}'] for h in EP.SELF_PLUG['holes']), 2)
print({k: v for k, v in res.items() if k != 'pairs'})
print('SP_CHECK', 'PASS' if res['fail'] == 0 and abs(res['removed_outside_holes']) < 1 and res['added'] < 0.5 else 'FAIL')
json.dump(res, open(os.path.join(HERE, 'out', 'sp_check.json'), 'w'), indent=1)
