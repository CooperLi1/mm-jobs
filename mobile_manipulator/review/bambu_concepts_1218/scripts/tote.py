"""12-18 (main relaying user): "a little box on the front of the carriage so the robot could carry small things (detachable with a few screws)".
Two open-top totes hung on the silver carriage front, S0 baseline, park pose (= lowest lift height). Checks: base / arm clearance in every pose,
gripper reach (joint-chain distance, not IK), share of the stereo + head camera images the tote covers.
usage: python tote.py [T1,T2] -> out4/<k>_{front,eye,close,stereo,head}.png, <k>_sheet.png, tote_sheet.png, checks.json"""
import os, sys, json, numpy as np, vtk
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concepts import rbox, U, SUB, mesh, R
import handles as Hd          # S0 scheme + colours
Hd.COL['flr'] = ('#3A3B3E', 'm', 'tote floor (shown dark grey so it reads)')
from vtk.util.numpy_support import vtk_to_numpy
OUT = '@@ROOT@@/review/bambu_concepts_1218/out4/'; os.makedirs(OUT, exist_ok=True)
XF = 391.0      # carriage front shell face (CS max x 390); base front face x 403 up to z 294

def tote(w, d, z_rim, z_bot, back=(300, None)):
    """open tote: back plate against the carriage (bottom >= z300 where x < 405 to clear the base at the low stop), bin in front of the base"""
    zb_back = back[0]; x0 = XF; xb = 410.0; x1 = xb + d
    plate = rbox((x0, -w / 2 - 10, zb_back), (xb + 4, w / 2 + 10, z_rim + 6), 8, 3)
    outer = rbox((xb, -w / 2, z_bot), (x1, w / 2, z_rim), 14, 6)
    inner = rbox((xb + 3, -w / 2 + 3, z_bot + 3), (x1 - 3, w / 2 - 3, z_rim + 40), 11, 5)
    lip = SUB(rbox((xb - 1, -w / 2 - 2, z_rim - 4), (x1 + 2, w / 2 + 2, z_rim + 1), 16, 2), rbox((xb + 3, -w / 2 + 3, z_rim - 20), (x1 - 3, w / 2 - 3, z_rim + 20), 11, 1))
    body = SUB(U(plate, outer), inner)
    heads = U(*[rbox((xb + 1, y - 6, z - 6), (xb + 4, y + 6, z + 6), 6, 1) for y in (-w / 2 + 12, w / 2 - 12) for z in (zb_back + 18, z_rim - 14)])
    floor = rbox((xb + 4, -w / 2 + 4, z_bot + 3), (x1 - 4, w / 2 - 4, z_bot + 6.5), 10, 1.0)
    return dict(body=('slv', body), lip=('blk', lip), screws=('dk', heads), floor=('flr', floor)), inner, (xb + 3, x1 - 3, -w / 2 + 3, w / 2 - 3, z_bot + 3, z_rim)

V = dict(
 T1=('T1  Small tote (phone / cup)', dict(w=150, d=110, z_rim=398, z_bot=300)),
 T2=('T2  Medium tote (shoebox)', dict(w=320, d=200, z_rim=398, z_bot=240)),
)

def cam_close(ren):
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOff(); tgt = np.array([470.0, 0.0, 360.0]); d = np.array([1.0, -0.9, 0.8]); d /= np.linalg.norm(d)
    cam.SetFocalPoint(*tgt); cam.SetPosition(*(tgt + 1500 * d)); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(30); cam.SetWindowCenter(0, 0); ren.ResetCameraClippingRange()
def cam_pov(ren, pos, d, vfov):
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOff(); d = np.asarray(d, float); d /= np.linalg.norm(d)
    cam.SetPosition(*pos); cam.SetFocalPoint(*(np.asarray(pos) + 500 * d)); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(vfov); cam.SetWindowCenter(0, 0); cam.SetClippingRange(20, 8000)

def share(ren, win, acts, mine):
    """fraction of the image the tote covers (z-buffered): flat white tote on black everything"""
    keep = []
    for a, g, n, oc in acts:
        p = a.GetProperty(); keep.append((p.GetColor(), p.GetLighting())); p.LightingOff(); p.SetColor(*((1, 1, 1) if g in mine else (0, 0, 0)))
    bg = ren.GetBackground(); ren.SetBackground(0, 0, 0); ren.GradientBackgroundOff() if hasattr(ren, 'GradientBackgroundOff') else None
    win.Render(); w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(win); w2i.ReadFrontBufferOff(); w2i.Update()
    im = vtk_to_numpy(w2i.GetOutput().GetPointData().GetScalars()); f = float((im[:, :3].mean(1) > 128).mean())
    for (a, g, n, oc), (c, l) in zip(acts, keep):
        p = a.GetProperty(); p.SetColor(*c); (p.LightingOn() if l else p.LightingOff())
    ren.SetBackground(*bg); return round(100 * f, 1)

def pca_normal(v):
    c = v.mean(0); w, U_ = np.linalg.eigh(np.cov((v - c).T)); return c, U_[:, 0]
def model_cams(items):
    """camera position + aim from the mounted parts (CAMERAS.md lenses): stereo AR0144 65 H x 43 V; ELP 2.8 mm on 1/2.7 in ~88 H x 57 V (inferred)"""
    C = {}
    st = np.concatenate([V_[np.unique(F)] for n, g, V_, F, oc in items if n.startswith('KIT_mask')])
    c, nrm = pca_normal(st); nrm = nrm if nrm[0] > 0 else -nrm; C['stereo'] = (c + 12 * nrm, nrm, (65, 43))
    # front column-top camera: the vendor board inside the front camera shroud (C2f, x 70..123, z 1236..1332)
    for n, g, V_, F, oc in items:
        v = V_[np.unique(F)]; c = v.mean(0)
        if g in ('vendor', 'bare', 'metal') and 60 < c[0] < 130 and 1230 < c[2] < 1340 and abs(c[1]) < 60:
            print('crown-front candidate', n[:40], g, c.round(0).tolist(), np.ptp(v, 0).round(0).tolist(), flush=True)
            if n.startswith('ELP') or 'ELP' in n:
                c, nrm = pca_normal(v); nrm = nrm if nrm[0] > 0 else -nrm; C['crown_front'] = (c + 15 * nrm, nrm, (88, 57))
    if 'crown_front' not in C:     # board not in the model: DESIGN_NOTES 12-01 (user): lens front at (110.5, 0, 1300), tilt 30 deg down
        t = np.radians(30); C['crown_front'] = (np.array([110.5, 0.0, 1300.0]), np.array([np.cos(t), 0.0, -np.sin(t)]), (88, 57))
    return C
def cam_model(ren, cam_def):
    pos, d, (hf, vf) = cam_def; cam = ren.GetActiveCamera(); cam.ParallelProjectionOff(); up = np.array([0, 0, 1.0]); up = up - d * (up @ d)
    cam.SetPosition(*pos); cam.SetFocalPoint(*(pos + 500 * d)); cam.SetViewUp(*up); cam.SetViewAngle(vf); cam.SetWindowCenter(0, 0); cam.SetClippingRange(15, 8000)
    return hf, vf
def px_count(ren, win, acts, white, hide):
    mine = {a.GetAddressAsString('vtkActor') for a, g, n, oc in acts}; extra = []
    ac = ren.GetActors(); ac.InitTraversal()
    for _ in range(ac.GetNumberOfItems()):
        a = ac.GetNextActor()
        if a is not None and a.GetAddressAsString('vtkActor') not in mine and a.GetVisibility(): extra.append(a); a.SetVisibility(0)
    keep = []
    for a, g, n, oc in acts:
        p = a.GetProperty(); keep.append((p.GetColor(), p.GetLighting(), a.GetVisibility())); p.LightingOff(); p.SetColor(*((1, 1, 1) if g in white else (0, 0, 0)))
        if hide(g, n): a.SetVisibility(0)
    bg = ren.GetBackground(); gb = ren.GetGradientBackground(); ren.GradientBackgroundOff(); ren.SetBackground(0, 0, 0); win.Render(); w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(win); w2i.ReadFrontBufferOff(); w2i.Update()
    im = vtk_to_numpy(w2i.GetOutput().GetPointData().GetScalars()); k = int((im[:, :3].mean(1) > 128).sum())
    for (a, g, n, oc), (c, l, vis) in zip(acts, keep):
        p = a.GetProperty(); p.SetColor(*c); (p.LightingOn() if l else p.LightingOff()); a.SetVisibility(vis)
    for a in extra: a.SetVisibility(1)
    ren.SetBackground(*bg); ren.SetGradientBackground(gb); return k
ARMG = ('arm', 'metal_arm', 'motor', 'rotor', 'hub', 'hub_cap', 'knuckle', 'wrist_j', 'gripper', 'grip_func', 'tpu')
def view_into(ren, win, acts, cols):
    """floor pixels: visible now / with the arms hidden / floor alone -> what blocks the view into the tote"""
    fl = {g for g, c in cols.items() if c == 'flr'}
    vis = px_count(ren, win, acts, fl, lambda g, n: False)
    noarm = px_count(ren, win, acts, fl, lambda g, n: g in ARMG)
    alone = px_count(ren, win, acts, fl, lambda g, n: g not in fl)
    tot = win.GetSize()[0] * win.GetSize()[1]
    return dict(floor_in_frame_pct_of_image=round(100 * alone / tot, 2), floor_seen_pct=round(100 * vis / alone, 0) if alone else 'floor not in frame',
                hidden_by_arms_pct=round(100 * (noarm - vis) / alone, 0) if alone else '-', hidden_by_tote_wall_rim_or_body_pct=round(100 * (alone - noarm) / alone, 0) if alone else '-')
def reach_pose(base_items, target, avoid, side='R'):
    """coarse-to-fine search over J1-J4 (J5, J6 = 0) on the Design-pose arm, lift at the low stop: gripper tip at target, hand pointing down;
    then the best candidate whose arm keeps >= 8 mm from the body (KD-tree) and the tote (SDF)"""
    from scipy.spatial import cKDTree
    dz = R.POSES['bottom_park']['_dz']
    arm = [it for it in base_items if R.TAGS.get(id(it[2])) and R.TAGS[id(it[2])][0] == side]
    sub = []
    for n, g, V_, F, oc in arm:
        if g in ('grip_func', 'wrist_j'):
            c = V_[np.unique(F)].mean(0)[None, :].copy(); R.TAGS[id(c)] = R.TAGS[id(V_)]; sub.append((n, g, c, None, oc))
    def ev(q):
        out = R.articulate(sub, {side: q, '_dz': dz}); tc = np.mean([o[2][0] for o in out if o[1] == 'grip_func'], 0); w = np.mean([o[2][0] for o in out if o[1] == 'wrist_j'], 0)
        ax = tc - w; ax /= np.linalg.norm(ax); return np.linalg.norm(tc - target) + 150 * max(0, ax[2] + 0.6), tc, ax
    cands = []
    grid = [(j1, j2, j3, j4) for j1 in range(-60, 61, 15) for j2 in range(-40, 131, 10) for j3 in range(-150, 151, 15) for j4 in range(-120, 121, 20)]
    for j in grid:
        q = dict(zip((1, 2, 3, 4), j)); cost, tc, ax = ev(q); cands.append((cost, q, tc, ax))
    cands.sort(key=lambda c: c[0]); seeds = cands[:40]; fine = []
    for cost, q, tc, ax in seeds:
        for d in [(a1, a2, a3, a4, a5) for a1 in (-6, 0, 6) for a2 in (-6, 0, 6) for a3 in (-6, 0, 6) for a4 in (-6, 0, 6) for a5 in (-60, -30, 0, 30, 60)]:
            q2 = {kk: q.get(kk, 0) + d[kk - 1] for kk in (1, 2, 3, 4, 5)}; c2, t2, x2 = ev(q2); fine.append((c2, q2, t2, x2))
    fine.sort(key=lambda c: c[0])
    body = np.concatenate([V_[np.unique(F)][::3] for n, g, V_, F, oc in R.articulate(base_items, R.POSES['bottom_park']) if not R.TAGS.get(id(V_)) and g not in ('wheel',)])
    tree = cKDTree(body); armit = [it for it in arm if R.TAGS[id(it[2])][1] >= 2]; tried = 0
    seen = []
    for cost, q, tc, ax in fine:
        if cost > 80: break
        out = R.articulate(armit, {side: q, '_dz': dz}); P = np.concatenate([o[2][np.unique(o[3])][::3] for o in out])
        gb = float(tree.query(P)[0].min()); gt = float(avoid(P).min()); tried += 1; seen.append((round(float(cost)), round(gb), round(gt)))
        if gb >= 5 and gt >= 3: return dict(q=q, tip=tc.round(0).tolist(), axis=ax.round(2).tolist(), cost=round(float(cost), 1), gap_body=round(gb, 1), gap_tote=round(gt, 1), tried=tried)
        if tried > 400: break
    print('reach: no pose; (cost, gap body, gap tote) of the first tries:', seen[:12], 'best cost', round(float(fine[0][0]), 1), flush=True)
    return None
LIFT_UP = 560.0
def wrist_cam(IR, side):
    """the wrist ELP board on that arm (after articulation): PCA normal, pointing toward the gripper tip"""
    v = [V_[np.unique(F)] for n, g, V_, F, oc in IR if n.startswith('ELP') and R.TAGS.get(id(V_)) and R.TAGS[id(V_)][0] == side]
    tip = [V_[np.unique(F)] for n, g, V_, F, oc in IR if g == 'grip_func' and R.TAGS.get(id(V_)) and R.TAGS[id(V_)][0] == side]
    if not v or not tip: return None
    c, nrm = pca_normal(np.concatenate(v)); t = np.concatenate(tip).mean(0)
    if nrm @ (t - c) < 0: nrm = -nrm
    return (c + 12 * nrm, nrm, (88, 57))
def joints(items):
    J = {}
    for n, g, V_, F, oc in items:
        nm = n.split(' ')[0]
        if g in ('motor', 'rotor') and nm[:2] in ('J1', 'J2', 'J3', 'J4', 'J5', 'J6') and len(nm) <= 6:
            v = V_[np.unique(F)]; c = v.mean(0); side = 'L' if c[1] > 0 else 'R'
            J.setdefault(side, {}).setdefault(nm[:2], []).append(c)
        if g == 'grip_func':
            v = V_[np.unique(F)]; side = 'L' if v[:, 1].mean() > 0 else 'R'; J.setdefault(side, {}).setdefault('tip', []).append(v)
    out = {}
    for s, d in J.items():
        jc = {k: np.mean(v, 0) for k, v in d.items() if k != 'tip'}; tip = np.concatenate(d['tip']) if 'tip' in d else None
        out[s] = (jc, tip)
    return out

if __name__ == '__main__':
    want = (sys.argv[1] if len(sys.argv) > 1 else ','.join(V)).split(',')
    base_items, miss = R.load_pose('Design'); base_items = base_items + Hd.d2_caps(); items = R.articulate(base_items, R.POSES['bottom_park'])
    # where can the screws go? gusset front edges (metal) behind the carriage front shell
    for n, g, V_, F, oc in items:
        if n.startswith(('Gusset', 'Seat plate', 'Carriage plate')):
            v = V_[np.unique(F)]; f = v[v[:, 0] > v[:, 0].max() - 12]
            print('FRONT', n[:20], 'x', v[:, 0].max().round(0), 'y', f[:, 1].min().round(0), f[:, 1].max().round(0), 'z', f[:, 2].min().round(0), f[:, 2].max().round(0), flush=True)
    JS = joints(items)
    kit = [V_[np.unique(F)] for n, g, V_, F, oc in items if n.startswith('KIT_mask')]; kitc = np.concatenate(kit).mean(0)
    elp = [V_[np.unique(F)] for n, g, V_, F, oc in items if n.startswith('ELP')]; elpc = np.concatenate(elp).mean(0) if elp else np.array([118.0, 0, 1290])
    print('KIT cam', kitc.round(0), 'head cam', elpc.round(0), flush=True)
    CAMS = model_cams(items); print('CAMS', {k: (v[0].round(0).tolist(), v[1].round(2).tolist(), v[2]) for k, v in CAMS.items()}, flush=True)
    CK = json.load(open(OUT + 'checks.json')) if os.path.exists(OUT + 'checks.json') else {}
    for k in want:
        title, p = V[k]; parts, inner, box = tote(**p); ck = {}
        # clearance: fixed base / dome / wheels at the low stop, and arms in every pose (tote rides with the carriage)
        fixed = np.concatenate([V_[np.unique(F)] for n, g, V_, F, oc in items if g in ('base', 'indent', 'dome', 'wheel', 'metal_base', 'indent_m')])
        allf = U(*[f for c, f in parts.values()])
        lo, hi = allf.bb; m = ((fixed >= lo - 5) & (fixed <= hi + 5)).all(1)
        ck['base_gap_min_mm'] = round(float(allf(fixed[m]).min()), 1) if m.any() else 'none within 5 mm'
        for pz in ('bottom_park', 'counter', 'wave', 'top_fwd'):
            PI = items if pz == 'bottom_park' else R.articulate(base_items, R.POSES[pz]); dz = R.POSES[pz].get('_dz', 0.0) - R.POSES['bottom_park']['_dz']
            pts = np.concatenate([V_[np.unique(F)][::2] for n, g, V_, F, oc in PI if g in ('arm', 'metal_arm', 'motor', 'rotor', 'hub', 'knuckle', 'wrist_j', 'gripper', 'grip_func', 'camera', 'tpu')]) - [0, 0, dz]
            m = ((pts >= lo - 20) & (pts <= hi + 20)).all(1)
            ck[f'arm_gap_{pz}_mm'] = round(float(allf(pts[m]).min()), 1) if m.any() else '> 20'
        # reach (joint-chain distances; tip pointing down into the tote centre, 40 mm above its floor)
        x0, x1, y0, y1, zb, zr = box; tgt = np.array([(x0 + x1) / 2, 0.0, zb + 40])
        for s, (jc, tip) in JS.items():
            if not all(j in jc for j in ('J2', 'J3', 'J5')) or tip is None: continue
            L23 = np.linalg.norm(jc['J3'] - jc['J2']); L35 = np.linalg.norm(jc['J5'] - jc['J3']); Ltip = np.max(np.linalg.norm(tip - jc['J5'], axis=1))
            for lab, t in (('centre', tgt), ('far corner', np.array([x1 - 25, (y1 - 25) * (1 if s == 'R' else -1), zb + 40]))):
                wrist = t + [0, 0, Ltip]; need = np.linalg.norm(wrist - jc['J2'])
                ck[f'reach_{s}_{lab}'] = dict(needed_mm=round(float(need)), available_mm=round(float(L23 + L35)), wrist_above_rim_mm=round(float(wrist[2] - zr)))
        sc = list(items); cols = {}
        for pn, (c, f) in parts.items():
            Vm, Fm = mesh(f, 1.5); sc.append((k + ':' + pn, 'S:' + pn, Vm, Fm, None)); cols['S:' + pn] = c
        ren, win, acts, ALL = R.build(sc, '#ecedee'); R.paint(acts, 'S0')
        for a, g, n, oc in acts:
            if g in cols:
                hx, fin, _ = Hd.COL[cols[g]]; pp = a.GetProperty(); pp.SetColor(*R.H(hx))
                if fin == 'm': pp.SetAmbient(0.16); pp.SetDiffuse(0.86); pp.SetSpecular(0.06); pp.SetSpecularPower(12)
                else: pp.SetAmbient(0.18); pp.SetDiffuse(0.78); pp.SetSpecular(0.28); pp.SetSpecularPower(22)
        views = [('front', '3/4 front, lowest lift height'), ('eye', 'eye level 1.1 m'), ('close', 'close-up')]
        for vid, lab in views:
            if vid == 'front': R.cam_parallel(ren, ALL, (1.0, -0.82, 0.45))
            elif vid == 'eye': R.cam_eye(ren)
            elif vid == 'close': cam_close(ren)
            else: cam_close(ren)
            pth = OUT + f'{k}_{vid}.png'; R.snap(win, pth); R.caption(pth, title, lab); print('wrote', pth, flush=True)
        for cn, cd in CAMS.items():
            cam_model(ren, cd); ck[f'cam_{cn}_parked'] = view_into(ren, win, acts, cols)
            pth = OUT + f'{k}_cam_{cn}_parked.png'; R.snap(win, pth); R.caption(pth, title, f'{cn} camera, arms parked ({cd[2][0]} x {cd[2][1]} deg)'); print('wrote', pth, flush=True)
        del ren, win, acts
        # one gripper reaching in (right arm), as if dropping something in
        tgt = np.array([(box[0] + box[1]) / 2, -20.0, box[4] + 70]); avoid = U(*[f for c, f in parts.values() if c != 'flr'])
        best = reach_pose(base_items, tgt, avoid, 'R')
        if best is None: print(k, 'no collision-free reach pose found', flush=True); ck['reach_pose'] = 'none found (>= 5 mm body, >= 3 mm tote)'; CK[k] = ck; json.dump(CK, open(OUT + 'checks.json', 'w'), indent=1, default=str); continue
        ck['reach_pose'] = dict(right_arm_deg=best['q'], tip_mm=best['tip'], tip_target_mm=tgt.round(0).tolist(), hand_axis=best['axis'], gap_to_body_mm=best['gap_body'], gap_to_tote_mm=best['gap_tote'])
        Qr = {'L': R.POSES['bottom_park']['L'], 'R': best['q'], '_dz': R.POSES['bottom_park']['_dz']}
        IR = R.articulate(base_items, Qr)
        sc2 = list(IR) + sc[len(items):]
        ren, win, acts, ALL = R.build(sc2, '#ecedee'); R.paint(acts, 'S0')
        for a, g, n, oc in acts:
            if g in cols:
                hx, fin, _ = Hd.COL[cols[g]]; pp = a.GetProperty(); pp.SetColor(*R.H(hx))
        for vid in ('front', 'close'):
            (R.cam_parallel(ren, ALL, (1.0, -0.82, 0.45)) if vid == 'front' else cam_close(ren))
            pth = OUT + f'{k}_reach_{vid}.png'; R.snap(win, pth); R.caption(pth, title, f'right gripper reaching in: J1-J5 = {best["q"]} deg'); print('wrote', pth, flush=True)
        wc = wrist_cam(IR, 'R')
        for cn, cd in list(CAMS.items()) + ([('wrist_R', wc)] if wc else []):
            cam_model(ren, cd); ck[f'cam_{cn}_reaching'] = view_into(ren, win, acts, cols)
            pth = OUT + f'{k}_cam_{cn}_reaching.png'; R.snap(win, pth); R.caption(pth, title, f'{cn} camera, right gripper reaching in'); print('wrote', pth, flush=True)
        del ren, win, acts
        # lift raised: the crown camera is fixed, the tote rides up with the carriage
        Qu = dict(R.POSES['bottom_park']); Qu['_dz'] = R.POSES['bottom_park']['_dz'] + LIFT_UP
        IU = R.articulate(base_items, Qu); sc3 = list(IU) + [(n, g, V_ + [0, 0, LIFT_UP], F, oc) for n, g, V_, F, oc in sc[len(items):]]
        ren, win, acts, ALL = R.build(sc3, '#ecedee'); R.paint(acts, 'S0')
        for a, g, n, oc in acts:
            if g in cols:
                hx, fin, _ = Hd.COL[cols[g]]; pp = a.GetProperty(); pp.SetColor(*R.H(hx))
        cam_model(ren, CAMS['crown_front']); ck[f'cam_crown_front_lift_up_{LIFT_UP}'] = view_into(ren, win, acts, cols)
        pth = OUT + f'{k}_cam_crown_front_liftup.png'; R.snap(win, pth); R.caption(pth, title, f'crown_front camera, lift raised {LIFT_UP} mm, arms parked'); print('wrote', pth, flush=True)
        CK[k] = ck; print(k, json.dumps(ck), flush=True)
        camv = [f'cam_{cn}_parked' for cn in CAMS] + [f'cam_{cn}_reaching' for cn in list(CAMS) + ['wrist_R']] + ['cam_crown_front_liftup']
        R.sheet([OUT + f'{k}_{v}.png' for v in ['front', 'eye', 'close', 'reach_front', 'reach_close'] + camv if os.path.exists(OUT + f'{k}_{v}.png')], 4, OUT + f'{k}_sheet.png', title,
                f"inside {round(box[1]-box[0])} x {round(box[3]-box[2])} x {round(box[5]-box[4])} mm; PLA Basic Silver body, black rim; hangs on the carriage front, 4 x M5 from outside")
        del ren, win, acts
        json.dump(CK, open(OUT + 'checks.json', 'w'), indent=1, default=str)
    ks = [k for k in V if os.path.exists(OUT + f'{k}_front.png')]
    R.sheet([OUT + f'{k}_{v}.png' for k in ks for v in ('front', 'reach_close', 'cam_stereo_parked', 'cam_stereo_reaching')], 4, OUT + 'tote_sheet.png', 'Carriage tote concepts (S0 colours, lowest lift height)', '  |  '.join(V[k][0] for k in ks))
