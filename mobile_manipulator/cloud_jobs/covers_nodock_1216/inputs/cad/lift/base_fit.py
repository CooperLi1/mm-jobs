# NOTE (lift rev 5): not re-run for layout G; the base (X layout) is mid-change. checks.py tests the lift against the base ENVELOPES in assembly.reference_base().
"""Lift vs the REAL base model (cad/base/model.py assembly(), read only), at every carriage height, plus the base's side-module rule:
nothing of the lift at |y| > 177 for x > FB_SIDE_X_MAX (-66) below z 160 ("+" base) / outside x +-137 at |y| > 135 below z 160 (rev 5 X base). Target gap >= 3 mm to every base solid except the plate the lift
stands on and the stiffener-angle feet the link plates clamp (contact by design). Writes out/base_fit.json."""
import importlib.util
import json
import os
import sys

import params_lift as P
import assembly as A
from lib import box

BASE = os.path.normpath(os.path.join(P.HERE, '..', 'base'))
CONTACT_OK = ('base_plate', 'stiffener_')                 # lift sits on the plate; link plates + shared M8 sit on the stiffener feet
ZS = {'hard stop low': P.Z_MIN - P.END_CLEAR, 'mid': P.Z_MIN + P.STROKE / 2, 'hard stop high': P.Z_MAX + P.END_CLEAR}
SKIP = ('hw_fixed_shanks', 'hw_carriage_shanks', 'hw_fixed_tnuts', 'hw_carriage_tnuts')


def base_solids():
    spec = importlib.util.spec_from_file_location('base_model', os.path.join(BASE, 'model.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return {k: v[0] for k, v in m.assembly(zones=True, real_rs02=True).items()}


def main():
    bs = base_solids()
    if P.FB_SIDE_X_MAX < 399.0:      # "+" base: side-module rule
        rule = [box(P.FB_SIDE_X_MAX + 0.01, 400.0, 177.01, 400.0, 0.0, 160.0), box(P.FB_SIDE_X_MAX + 0.01, 400.0, -400.0, -177.01, 0.0, 160.0)]   # strict: touching the boundary planes is allowed
    else:                            # rev 5 X base (reach study): the base keeps x -137..+137 at |y| 135..230 free; the lift stays inside it below z 160 there
        rule = [box(*sorted((sx * 137.01, sx * 400.0)), *sorted((sy * 135.01, sy * 400.0)), 0.0, 160.0)
                for sx in (-1, 1) for sy in (-1, 1)]
    rows, rule_rows = {}, {}
    for lab, zc in ZS.items():
        for p in A.build(zc, chain_links=False):
            if p.name in SKIP or (lab != 'mid' and not p.moving):
                continue
            pb = p.shape.BoundingBox()
            for bn, s in bs.items():
                sb = s.BoundingBox()
                if max(sb.xmin - pb.xmax, pb.xmin - sb.xmax, sb.ymin - pb.ymax, pb.ymin - sb.ymax, sb.zmin - pb.zmax, pb.zmin - sb.zmax) > 20.0:
                    continue
                d = p.shape.distance(s)
                k = f'{p.name} | {bn}'
                if k not in rows or d < rows[k][0]:
                    rows[k] = (round(d, 2), lab, bn.startswith(CONTACT_OK))
            d = min(p.shape.distance(r) for r in rule)
            if p.name not in rule_rows or d < rule_rows[p.name][0]:
                rule_rows[p.name] = (round(d, 2), lab)
    near = sorted(((v[0], k, v[1], v[2]) for k, v in rows.items() if v[0] < 10.0))
    bad = [r for r in near if r[0] < 3.0 and not r[3]]
    rule_near = sorted((v[0], k, v[1]) for k, v in rule_rows.items() if v[0] < 10.0)
    res = dict(column_x=P.COLUMN_X, near_base=near, below_3mm=bad, rule_zone=dict(x_min=P.FB_SIDE_X_MAX, abs_y_min=177.0, z_max=160.0, nearest=rule_near),
               ok=not bad and all(r[0] > 0.0 for r in rule_near))
    json.dump(res, open(os.path.join(P.HERE, 'out', 'base_fit.json'), 'w'), indent=1)
    for r in near:
        print(('   BAD ' if r in bad else '       ') + f'{r[0]:7.2f}  {r[1]}  ({r[2]}){"  contact by design" if r[3] else ""}')
    print('side-module rule zone:', rule_near)
    print('OK' if res['ok'] else 'NOT OK')


if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    main()
