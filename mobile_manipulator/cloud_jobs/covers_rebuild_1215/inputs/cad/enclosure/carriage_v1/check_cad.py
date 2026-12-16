"""CAD clearance checks for the sleeve (sampled-surface distances, ~1.5 mm resolution) + exact interference volumes vs the carriage proxy.
Writes out/check_cad.json and prints a table. Moving-to-fixed gaps must be <= 4 or >= 25 (cad/enclosure/BRIEF.md)."""
import os, json
import numpy as np
from scipy.spatial import cKDTree
import geom as G, scene as SC, enclosure as EN

def pts(P, T, step=1.5): return SC.samples(np.asarray(P, float), np.asarray(T), step)
def dmin(A, Bt):
    d, i = Bt.query(A, k=1); j = int(np.argmin(d)); return float(d[j]), A[j]
def rule(d): return 'OK (<= 4)' if d <= 4.0 else ('OK (>= 25)' if d >= 25.0 else 'TRAP RANGE')

if __name__ == '__main__':
    S = SC.build(); R = dict(rows=[])
    SP = [pts(p['P'], p['T'], 2.0) for p in S['parts']]
    sleeve = np.vstack(SP); sl_names = np.repeat(np.array([p['name'] for p in S['parts']]), [len(a) for a in SP])
    print('sleeve samples', len(sleeve), flush=True)
    # 1. exact interference vs the carriage proxy
    import cadquery as cq
    car = [w.val() for w in EN.carriage()]
    def ovl(a, b):
        A, B_ = a.BoundingBox(), b.BoundingBox()
        return A.xmin < B_.xmax and B_.xmin < A.xmax and A.ymin < B_.ymax and B_.ymin < A.ymax and A.zmin < B_.zmax and B_.zmin < A.zmax
    def ivol(a, lst): return sum(a.intersect(b).Volume() for b in lst if ovl(a, b))
    inter = {}
    for name, key, mat, w, ex in EN.sleeve_parts():
        inter[name] = round(ivol(w.val(), car), 2)
    print('interference', inter, flush=True)
    rl = [w.val() for w in EN.rollers()]
    R['interference_mm3'] = inter
    R['rollers_vs_sleeve_mm3'] = {name: round(ivol(w.val(), rl), 2) for name, key, mat, w, ex in EN.sleeve_parts()}
    pl = [w.val() for w in EN.payload()]
    R['payload_vs_sleeve_mm3'] = {name: round(ivol(w.val(), pl), 2) for name, key, mat, w, ex in EN.sleeve_parts()}
    R['payload_vs_carriage_mm3'] = round(sum(ivol(r, car) for r in pl), 2)
    fl = os.path.join(G.CAD, 'lift', 'out'); src = 'placeholder (lens pair y +-30, 35 deg down, 90 x 70, 1.5 m)'
    if all(os.path.exists(os.path.join(fl, f'fov_stereo_{k}.step')) for k in 'LR'):
        import cadquery as cq_
        fr = [cq_.importers.importStep(os.path.join(fl, f'fov_stereo_{k}.step')).val().translate((0, 0, -G.B_LOW)) for k in 'LR']; src = 'cad/lift/out/fov_stereo_L/R.step (shifted to carriage coords from bar z %.2f)' % G.B_LOW
    else:
        fr = [w.val() for w in EN.frustums()]
    R['stereo_fov'] = dict(source=src, vs_sleeve_mm3={name: round(ivol(w.val(), fr), 3) for name, key, mat, w, ex in EN.sleeve_parts()})
    print('stereo fov', R['stereo_fov'], flush=True)
    R['rollers_vs_carriage_mm3'] = round(sum(ivol(r, car) for r in rl), 2)
    # 2. co-moving distances (carriage frame)
    CP = cKDTree(pts(*S['carriage'], step=2.0))
    for p in S['parts']:
        d, at = dmin(SP[S['parts'].index(p)], CP); R['rows'].append(dict(pair=p['name'] + ' - carriage', d=round(d, 1), kind='co-moving (contact allowed)', at=[round(v) for v in at]))
    ST = cKDTree(sleeve)
    for which in ('parked', 'forward'):
        try:
            Pa, Ta = SC.arm(which)
        except FileNotFoundError:
            continue
        A = pts(Pa, Ta, 2.0); d, i = ST.query(A, k=1); j = int(np.argmin(d))
        R['rows'].append(dict(pair='sleeve - arm ' + which + ' (STEP)', d=round(float(d[j]), 1), kind='co-moving', at=[round(v) for v in A[j]], part=str(sl_names[i[j]])))
    # 3. moving vs fixed, robot frame
    def sleeve_at(bar): return sleeve + [0, 0, bar]
    for bar, tag in ((G.B_LOW - G.OVERTRAVEL, 'bottom stop (-4.8 over-travel)'), (G.B_HIGH + 8.0, 'top stop (+8 over-travel)')):
        Ssl = sleeve_at(bar); St = cKDTree(Ssl)
        for nm in ('wrap', 'glow', 'crown', 'tub'):
            B_ = pts(*S[nm], step=3.0); d, i = St.query(B_, k=1); j = int(np.argmin(d))
            R['rows'].append(dict(pair=f'sleeve - column {nm} @ {tag}', d=round(float(d[j]), 1), kind='moving-fixed', rule=rule(float(d[j])),
                                  at=[round(v) for v in B_[j]], part=str(sl_names[i[j]])))
    E, Mx = SC.base_v1()
    Ssl = sleeve_at(G.B_LOW - G.OVERTRAVEL); St = cKDTree(Ssl)
    BE = np.vstack([pts(e['P'], e['T'], 3.0) for e in E if not e['name'].startswith('HW')])
    d, i = St.query(BE, k=1); j = int(np.argmin(d))
    R['rows'].append(dict(pair='sleeve - base enclosure (base_v1) @ bottom stop', d=round(float(d[j]), 1), kind='moving-fixed', rule=rule(float(d[j])), at=[round(v) for v in BE[j]], part=str(sl_names[i[j]])))
    fn = os.path.join(G.HERE, 'cache', 'lift.npz'); tagL = 'STEP 20:34 via base_v1'
    if os.path.exists(fn):                                  # fresh lift STEP (cache_lift.py): fixed solids = everything outside the carriage z band
        z_ = np.load(fn); P_, T_, S_, B_ = z_['P'].astype(float), z_['T'], z_['S'], z_['B']
        up = [b for b in B_ if b[5] - b[4] > 1000]; P_ = P_ + [0, 0, G.PLATE_TOP - min(b[4] for b in up)]
        bar = [b for b in B_ if 600 < b[3] - b[2] < 660 and 35 < b[5] - b[4] < 45][0]; TS = bar[5]
        mov = np.array([b[4] >= TS - 230 and b[5] <= TS + 120 for b in B_])
        T_ = T_[~mov[S_]]; tagL = 'fresh STEP ' + open(os.path.join(G.HERE, 'cache', 'lift.log')).read().strip()[-12:]
    else:
        P_, T_ = Mx['lift_fixed']
    LF = pts(P_, T_, 3.0)
    for bar, tag in ((G.B_LOW - G.OVERTRAVEL, 'bottom'), (G.B_HIGH + 8.0, 'top')):
        St = cKDTree(sleeve_at(bar)); d, i = St.query(LF, k=1); j = int(np.argmin(d))
        R['rows'].append(dict(pair=f'sleeve - fixed lift ({tagL}) @ {tag} stop', d=round(float(d[j]), 1), kind='moving-fixed (inside the column wrap)', at=[round(v) for v in LF[j]], part=str(sl_names[i[j]])))
    # 4. envelope
    allP = np.vstack([p['P'] for p in S['parts']])
    R['envelope'] = dict(x=[round(allP[:, 0].min(), 1), round(allP[:, 0].max(), 1)], y_max=round(np.abs(allP[:, 1]).max(), 1), dz=[round(allP[:, 2].min(), 1), round(allP[:, 2].max(), 1)],
                         z_low_at_bottom_stop=round(allP[:, 2].min() + G.B_LOW - G.OVERTRAVEL, 1), z_top_at_top=round(allP[:, 2].max() + G.B_HIGH, 1))
    # 5. front edge vs the base band rub lip / dip rim (base agent 2026-11-27: lip 4.5 proud, z 279..293 at the deck, follows the dip to z 224 at the
    #    well mouth; band inner face x 399.5). Lowest sleeve points near the front at the bottom stop, closest corner to corner:
    zb = G.B_LOW - G.OVERTRAVEL; band_in = G.BASE_BAND_IN_X
    f_low = zb + EN.LIP; pod_low = zb + G.POD['dz_front'] - 0.0; tray_low = zb - 130.4
    R['front_edge'] = dict(tray_front_x_params=G.L.TOF_PAN['x'][1], sleeve_front_x=G.FRONT_X,
        F_band_bottom_vs_rub_lip_top_293=round(float(np.hypot(band_in - G.FRONT_X, f_low - 293.0)), 1), F_bottom_z=round(f_low, 2),
        pod_front_bottom_vs_dip_rim_224=round(float(np.hypot(band_in - G.FRONT_X, pod_low - G.BASE_DIP)), 1), pod_bottom_z=round(pod_low, 2),
        tray_bottom_vs_dip_rim=round(tray_low - G.BASE_DIP, 1), note='front x 390 stays 9.5 behind the band inner face (399.5): moving parts never pass over the lip')
    R['turret_gap'] = dict(tc_top=G.DZ_DECK_TOP, turret_low=G.TURRET_LOW, gap=G.TURRET_LOW - G.DZ_DECK_TOP, stator_gap=G.HOLE_R - G.RS04['r'])
    R['arm_sweep'] = json.load(open(os.path.join(G.HERE, 'out', 'check.json')))['grid']
    json.dump(R, open(os.path.join(G.HERE, 'out', 'check_cad.json'), 'w'), indent=1, default=str)
    print('interference mm3:', inter); print('rollers:', R['rollers_vs_sleeve_mm3'], R['rollers_vs_carriage_mm3'])
    for r in R['rows']: print(f"{r['pair']:<62} {r['d']:>7}  {r.get('rule', r['kind'])}  at {r['at']} {r.get('part', '')}")
    print('front', R['front_edge']); print('envelope', R['envelope']); print('turret', R['turret_gap'])
