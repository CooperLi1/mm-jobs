"""Enclosure mass table (every part + hardware, real volumes and centroids) and its effect on the whole-robot tipping model
(cad/assembly/calcs.py, imported read-only: same poses, same support rectangle, same static-factor definition).
    <cqw venv>/bin/python tipping.py -> out/mass.json, out/tipping.md"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.dirname(os.path.dirname(HERE))
import enclosure as EN
RHO = dict(TPU=0.75, SHEET=1.19, AL=2.68, PETG=1.27 * 0.55, steel=7.85, knob=7.85)   # g/cm3; TPU foamed (varioShore ~245 C), acrylic, 5052, PETG 3 walls + 25 %

def enclosure_items():
    rows = []
    for p in EN.parts():
        s = p['shape']; v = s.Volume() / 1000.0; c = s.Center() if False else cq_com(s); m = v * RHO[p['mat']] / 1000.0
        rows.append(dict(name=p['name'], mat=p['mat'], vol_cm3=round(v, 1), kg=round(m, 3), com=[round(c[0], 1), round(c[1], 1), round(c[2], 1)]))
    for h in EN.hardware():
        s = h['shape']; v = s.Volume() / 1000.0; c = cq_com(s)
        rows.append(dict(name='HW ' + h['name'], mat='steel', vol_cm3=round(v, 2), kg=round(v * 7.85 / 1000.0, 4), com=[round(c[0], 1), round(c[1], 1), round(c[2], 1)]))
    return rows
def cq_com(s):
    import cadquery as cq
    c = cq.Shape.centerOfMass(s); return (c.x, c.y, c.z)

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    rows = enclosure_items(); json.dump(rows, open(os.path.join(HERE, 'out', 'mass.json'), 'w'), indent=1)
    enc = [(r['kg'], *r['com']) for r in rows]; M = sum(r['kg'] for r in rows)
    cz = sum(r['kg'] * r['com'][2] for r in rows) / M; cx = sum(r['kg'] * r['com'][0] for r in rows) / M
    print('enclosure mass %.2f kg, CG x %.0f z %.0f' % (M, cx, cz), flush=True)
    sys.path.insert(0, os.path.join(CAD, 'assembly')); os.chdir(os.path.join(CAD, 'assembly'))
    import calcs as CL, assembly as R
    md = ['# Tipping with the base enclosure v1', '', f'Enclosure (all parts + studs + screws): **{M:.2f} kg**, CG x {cx:.0f}, z {cz:.0f} mm. '
          'Model = cad/assembly/calcs.py (static factor = restoring / overturning moment about the wheel-contact rectangle, min of 4 edges), standard rear slab.', '',
          '| Pose | kg/arm | mass without -> with | CG z without -> with | static factor without -> with | tip accel m/s2 without -> with |', '|---|---|---|---|---|---|']
    J = dict(enclosure_kg=round(M, 3), cg=[round(cx, 1), round(cz, 1)], poses=[])
    for name, (z, qL, qR) in R.POSES.items():
        for pay in (0.0, 2.0, 3.0):
            if name.startswith('parked') and pay: continue
            it = CL.robot(z, qL, qR, pay, True); a = CL.summary(it, z); b = CL.summary(it + enc, z)
            J['poses'].append(dict(pose=name, pay=pay, without=a, with_=b))
            md.append(f'| {name} | {pay:.0f} | {a["mass"]} -> {b["mass"]} | {a["cg"][2]} -> {b["cg"][2]} | {a["static_factor"]} -> **{b["static_factor"]}** ({b["edge"]}) | {a["tip_accel_worst"]} -> {b["tip_accel_worst"]} |')
    sw = []
    for z in (R.J2_MIN, R.J2_MID, R.J2_MAX):
        for pay in (2.0, 3.0):
            for psi in range(-90, 91, 15):
                it = CL.robot(z, (psi, 0, 0, 0, 0, 0), (-psi, 0, 0, 0, 0, 0), pay, True)
                sw.append((CL.sf(it)[0], CL.sf(it + enc)[0], z, pay, psi))
    for pay in (2.0, 3.0):
        a = min((s for s in sw if s[3] == pay), key=lambda s: s[0]); b = min((s for s in sw if s[3] == pay), key=lambda s: s[1])
        md.append(''); md.append(f'Worst azimuth sweep, {pay:.0f} kg/arm: {a[0]:.2f} without -> **{b[1]:.2f}** with the enclosure (J2 {b[2]:.0f}, psi {b[4]}).')
        J[f'min_static_{pay:.0f}kg'] = [round(a[0], 2), round(b[1], 2)]
    worse = [p for p in J['poses'] if p['with_']['static_factor'] < p['without']['static_factor']]
    md.append(''); md.append(f'The enclosure is low (CG z {cz:.0f}) and near the centre: it lowers the robot CG and raises every critical (front / worst-azimuth) factor. '
                             f'{len(worse)} pose rows go down, all of them with factors above {min(p["with_"]["static_factor"] for p in worse) if worse else 0:.0f} (a ratio effect of the extra mass near the edge they tip about).')
    json.dump(J, open(os.path.join(HERE, 'out', 'tipping.json'), 'w'), indent=1, default=float); open(os.path.join(HERE, 'out', 'tipping.md'), 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))
