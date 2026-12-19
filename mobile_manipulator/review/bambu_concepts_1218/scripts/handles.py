"""12-18 (main relaying user): crown handle concepts H1-H5 and base silver accents BA1-BA3, on the S0 baseline
(L3c minus arm covers: black base + crown, silver column, silver satin carriage, bare satin-black arms, no logo). Park pose.
usage: python handles.py [H1,...,BA3] -> out3/<k>_{front,eye,crown}.png, <k>_sheet.png, handles_sheet.png, base_sheet.png, out3/checks.json"""
import os, sys, json, copy, numpy as np, vtk
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concepts import rbox, cyl, U, SU, SUB, I, grow, mesh, R
from vtk.util.numpy_support import vtk_to_numpy, numpy_to_vtk, numpy_to_vtkIdTypeArray
from scipy.spatial import ConvexHull
OUT = '@@ROOT@@/review/bambu_concepts_1218/out3/'; os.makedirs(OUT, exist_ok=True)
SVS = R.SVS
if 'S0' not in R.SCHEMES:          # main is adding S0 to render2; same definition here until it lands
    R.SCHEMES['S0'] = copy.deepcopy(R.SCHEMES['X5nb']); R.SCHEMES['S0']['c']['carriage'] = (SVS, 's')
    R.SCHEMES['S0']['recolor'] = [(r'^LT', ('#161617', 'm'))]
    R.SCHEMES['S0']['title'] = R.SCHEMES['S0']['rule'] = 'S0: black base + crown, silver column, satin silver carriage, bare satin-black arms, no logo'
R.SCHEMES['S0']['c']['accent'] = ('#ACADAF', 's')      # D2 arm caps (user picked 12-18), PLA Basic Silver
def d2_caps():
    """the arm-cover session's D2 caps (review/arm_accents_1218/accents.py), placed on the arm links; call after load_pose"""
    sys.path.insert(0, '@@ROOT@@/review/arm_accents_1218'); import accents
    return [it for it in accents.accent_items() if it[0].startswith('ACC_D2_')]
COL = dict(slv=(SVS, 's', 'PLA Basic Silver #ACADAF'), blk=('#161617', 'm', 'PETG HF Black'), alu=('#C9CCD0', 's', 'aluminium tube, bead-blasted'),
           web=('#1E1E20', 'm', 'black polyester webbing 38 mm'), dk=('#0B0B0C', 'm', 'pocket / recess (black)'))

# ---------------- convex-polygon SDF in plan (for trim that follows the real base outline) ----------------
def hull_at(polys, z):
    pts = []
    for pd in polys:
        pl = vtk.vtkPlane(); pl.SetOrigin(0, 0, z); pl.SetNormal(0, 0, 1); c = vtk.vtkCutter(); c.SetCutFunction(pl); c.SetInputData(pd); c.Update()
        if c.GetOutput().GetNumberOfPoints(): pts.append(vtk_to_numpy(c.GetOutput().GetPoints().GetData())[:, :2])
    p = np.concatenate(pts); h = ConvexHull(p); return p[h.vertices]
def poly2(hv):
    """signed distance to a convex polygon (exact outside incl. corners, inside = max of edge distances)"""
    A = hv; B = np.roll(hv, -1, 0); E = B - A; L = np.linalg.norm(E, axis=1); N = np.stack([E[:, 1], -E[:, 0]], 1) / L[:, None]
    if np.mean((A - A.mean(0)) @ N.T) < 0: N = -N
    def f(x, y):
        P = np.stack([x, y], -1)[..., None, :]
        t = np.clip(((P - A) * E).sum(-1) / (L ** 2), 0, 1); Q = A + t[..., None] * E; d = np.linalg.norm(P - Q, axis=-1).min(-1)
        inside = (((P - A) * N).sum(-1) <= 0).all(-1); return np.where(inside, -d, d)
    return f
def band(hv, z0, z1, out=2.5, inn=2.0, rr=1.2):
    f2 = poly2(hv); lo = hv.min(0) - 10; hi = hv.max(0) + 10
    def f(P):
        d = f2(P[..., 0], P[..., 1]); w = np.maximum(d - out, -(d + inn)); h = np.maximum(z0 - P[..., 2], P[..., 2] - z1)
        return np.minimum(np.maximum(w, h), 0) + np.hypot(np.maximum(w, 0), np.maximum(h, 0)) - 0.0
    f.bb = (np.array([lo[0], lo[1], z0 - 3]), np.array([hi[0], hi[1], z1 + 3])); return f

# ---------------- handles (crown top ~z1363, C4 brackets |y| 74..111 x -40..60 top z1357: the load path) ----------------
def tube_path(pts, r):
    """round tube along a polyline (capsule chain)"""
    pts = np.asarray(pts, float)
    def f(P):
        d = np.full(P.shape[:-1], 1e9)
        for a, b in zip(pts[:-1], pts[1:]):
            ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[..., None] * ab, axis=-1))
        return d - r
    f.bb = (pts.min(0) - r, pts.max(0) + r); return f
def arc_pts(y0, y1, z0, h, x=0.0, n=24, rc=40):
    """rounded-rectangle loop in the y-z plane: up from (y0,z0), across at z0+h, down to (y1,z0); corner radius rc"""
    out = []
    for th in np.linspace(np.pi, np.pi / 2, n // 2): out.append((x, y0 + rc + rc * np.cos(th), z0 + h - rc + rc * np.sin(th)))
    for th in np.linspace(np.pi / 2, 0, n // 2): out.append((x, y1 - rc + rc * np.cos(th), z0 + h - rc + rc * np.sin(th)))
    return [(x, y0, z0)] + out + [(x, y1, z0)]
def anchor(y, z=1361, kind='slv'):
    return rbox((-34, y - 22, z - 2), (34, y + 22, z + 12), 12, 5)

TOP = 1362.0
def H1():   # flush bar in a top pocket (between the mic discs, over the brackets): nothing stands proud of the crown
    pocket = rbox((-24, -78, TOP - 42), (24, 78, TOP + 30), 10, 1)
    wall = SUB(rbox((-27, -81, TOP - 45), (27, 81, TOP - 0.5), 12, 2), rbox((-24, -78, TOP - 42), (24, 78, TOP + 30), 10, 1))
    bar = rbox((-11, -78, TOP - 16), (11, 78, TOP - 1), 6, 6)
    return dict(parts={'pocket': ('dk', wall), 'bar': ('slv', bar)}, cut=pocket, void=pocket,
                note='a 48 x 156 x 42 deep pocket between the 4 mic discs; the silver bar spans it flush with the crown top and screws down into the two crown brackets with 2 x M5 each end')
def H2():   # full-width flat arch (AMS-lid style band), feet over the brackets
    pts = arc_pts(-128, 128, TOP + 6, 58, rc=46); body = tube_path(pts, 1)
    def f(P):   # flat band: 64 wide in x, 9 thick, along the arch path
        Q = P.copy(); d = body(np.stack([np.zeros_like(P[..., 0]), P[..., 1], P[..., 2]], -1)) + 1
        return np.maximum(d - 4.5, np.abs(P[..., 0]) - 32)
    f.bb = (np.array([-32, -133, TOP]), np.array([32, 133, TOP + 70]))
    feet = U(rbox((-36, -140, TOP - 1), (36, -90, TOP + 10), 14, 4), rbox((-36, 90, TOP - 1), (36, 140, TOP + 10), 14, 4))
    return dict(parts={'arch': ('slv', f), 'feet': ('blk', feet)}, note='64 wide flat band arch the full crown width; each foot screws through the crown into a crown bracket (2 x M5)')
def H3():   # no bar: two side grip ledges (lift with two hands like a box)
    P = {}
    for s in (1, -1):
        y0, y1 = sorted((s * 151, s * 183))
        outer = rbox((-95, y0, 1262), (75, y1, 1332), 12, 8)
        under = rbox((-80, y0 + (3 if s > 0 else -40), 1230), (60, y1 + (40 if s > 0 else -3), 1306), 8, 6)
        P[f'ledge{s}'] = ('slv', SUB(outer, under))
    return dict(parts=P, note='two silver ledges on the crown sides with a 44 mm finger undercut; each screws through the crown wall into a printed block on the crown bracket (no load on the cover)')
def H4():   # thin silver loop (bent aluminium tube or PLA Silver)
    pts = arc_pts(-100, 100, TOP + 8, 74, rc=34); loop = tube_path(pts, 9)
    feet = U(rbox((-24, -118, TOP - 1), (24, -82, TOP + 12), 12, 5), rbox((-24, 82, TOP - 1), (24, 118, TOP + 12), 12, 5))
    return dict(parts={'loop': ('alu', loop), 'feet': ('blk', feet)}, note='18 mm tube loop, 200 wide, 74 high; black printed feet clamp the tube ends and screw into the crown brackets (2 x M5 each)')
def H5():   # webbing strap between two silver printed anchors
    def strap(P):
        y = P[..., 1]; zc = TOP + 14 + 34 * np.clip(1 - (y / 100) ** 2, 0, 1) ** 0.6
        return np.maximum(np.maximum(np.abs(P[..., 2] - zc) - 1.6, np.abs(P[..., 0]) - 19), np.abs(y) - 100)
    strap.bb = (np.array([-19, -100, TOP + 8]), np.array([19, 100, TOP + 52]))
    anc = U(*[SUB(rbox((-30, s * 100 - 18, TOP - 1), (30, s * 100 + 18, TOP + 26), 12, 8), rbox((-21, s * 100 - 6, TOP + 10), (21, s * 100 + 6, TOP + 18), 2, 2)) for s in (1, -1)])
    return dict(parts={'strap': ('web', strap), 'anchors': ('slv', anc)}, note='38 mm webbing loop through two silver anchors; anchors screw into the crown brackets (2 x M5 each), strap sewn closed under each anchor')

# ---------------- carriage side blocks (user 12-18: 'js blocks on the sides') ----------------
# at the low stop: base top z295, PC cap z305 (x -232..-51), arm motors from z395; column tiers |y|<=148, collar |y|<=159, drag chain |y|<=125
CPZ = (312, 389)
def CP():
    P = {}
    for s in (1, -1):
        y0, y1 = sorted((s * 166, s * 326))
        blk = rbox((-118, y0, CPZ[0]), (125, y1, CPZ[1]), 22, 6)
        P[f'side{s}'] = ('slv', blk)
    return dict(parts=P, note='a silver block each side of the column (243 x 160 x 77, back of the column open), flush with the carriage front shell; '
                'each hangs on a printed bracket screwed to the carriage side gusset (screws from outside, through slots in the collar)')

# ---------------- base accents ----------------
def base_parts(kind, HV):
    P = {}
    if 'plinth' in kind: P['plinth_band'] = ('slv', band(HV[45], 40, 52))
    if 'shoulder' in kind: P['shoulder_band'] = ('slv', band(HV[280], 276, 288))
    if 'corners' in kind:
        hv = HV[150]; f2 = poly2(hv)
        def caps(P_):
            d = f2(P_[..., 0], P_[..., 1]); w = np.maximum(d - 3, -(d + 1)); h = np.maximum(60 - P_[..., 2], P_[..., 2] - 270)
            c = np.maximum(330 - np.abs(P_[..., 0]), 250 - np.abs(P_[..., 1]))
            return np.maximum(np.maximum(w, h), c)
        caps.bb = (np.array([-410, -330, 57]), np.array([410, 330, 273])); P['corner_caps'] = ('slv', caps)
    if 'lip' in kind:      # U-lip round the front well opening (well x>=148, |y|<=191, z 148..292 at the base front face)
        lip = SUB(rbox((396, -203, 136), (407, 203, 300), 10, 2), rbox((380, -191, 148), (420, 191, 400), 8, 1))
        P['well_lip'] = ('slv', lip)
    return P

V = dict(
 H1=('H1  Flush bar in a top pocket', 'h', H1), H2=('H2  Full-width arch (AMS lid)', 'h', H2), H3=('H3  Side grip ledges, no bar', 'h', H3),
 H4=('H4  Thin silver loop', 'h', H4), H5=('H5  Webbing strap', 'h', H5),
 BA1=('BA1  Silver plinth line + corner caps', 'b', 'plinth+corners'), BA2=('BA2  Silver shoulder line + well lip', 'b', 'shoulder+lip'),
 BA3=('BA3  Plinth + shoulder lines + well lip', 'b', 'plinth+shoulder+lip'),
 CP=('CP  Carriage side blocks (wider silver platform)', 'c', None),
)

def tri_cut(V_, F, f):
    c = V_[F].mean(1); return F[f(c) > 0]

def internals(items):
    pts = []
    for n, g, V_, F, oc in items:
        v = V_[np.unique(F)]
        if v[:, 2].max() > 1180 and g not in ('crown', 'handle', 'grip', 'crown_front') and not g.startswith(('arm',)):
            pts.append(v)
    return np.concatenate(pts)

def cam_crown(ren):
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOff(); tgt = np.array([0.0, 0.0, 1340.0]); d = np.array([1.0, -0.85, 0.75]); d /= np.linalg.norm(d)
    cam.SetFocalPoint(*tgt); cam.SetPosition(*(tgt + 1250 * d)); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(26); cam.SetWindowCenter(0, 0); ren.ResetCameraClippingRange()

if __name__ == '__main__':
    want = (sys.argv[1] if len(sys.argv) > 1 else ','.join(V)).split(',')
    items, miss = R.load_pose('Design'); items = R.articulate(items + d2_caps(), R.POSES['bottom_park'])
    INT = internals(items)
    HV = None
    if any(V[k][1] == 'b' for k in want):
        from probe_tools import polys_of
    CK = json.load(open(OUT + 'checks.json')) if os.path.exists(OUT + 'checks.json') else {}
    for k in want:
        title, fam, spec = V[k]; sc = []
        if fam == 'h':
            d = spec(); parts = d['parts']
            for it in items:
                n, g, V_, F, oc = it
                if g in ('handle', 'grip'): continue
                if g == 'crown' and 'cut' in d: F = tri_cut(V_, F, d['cut'])
                sc.append((n, g, V_, F, oc))
            # interference: new parts (and an empty pocket) against the crown internals
            ck = {}
            for pn, (c, f) in list(parts.items()) + ([('pocket_void', (None, d['void']))] if 'void' in d else []):
                lo, hi = f.bb; m = ((INT >= lo - 1) & (INT <= hi + 1)).all(1)
                if m.any():
                    dd = f(INT[m]); bad = dd < -0.5
                    if bad.any(): ck[pn] = dict(n=int(bad.sum()), deepest=round(float(-dd.min()), 1), at=INT[m][np.argmin(dd)].round(0).tolist())
            CK[k] = dict(interference=ck, note=d['note'])
        elif fam == 'c':
            d = CP(); parts = d['parts']; sc = list(items); ck = {}
            # rides with the carriage: check every pose (arm parts + motors) and the fixed column / base / dome / drag chain over the travel
            for pz in ('bottom_park', 'counter', 'wave', 'top_fwd'):
                PI = R.articulate(R.load_pose('Design')[0], R.POSES[pz]) if pz != 'bottom_park' else items
                dz = R.POSES[pz].get('_dz', 0.0) - R.POSES['bottom_park']['_dz']
                pts = np.concatenate([V_[np.unique(F)][::2] for n, g, V_, F, oc in PI if g in ('arm', 'metal_arm', 'motor', 'rotor', 'hub', 'knuckle', 'wrist_j', 'gripper', 'grip_func', 'camera', 'tpu')]) - [0, 0, dz]
                for pn, (c, f) in parts.items():
                    lo, hi = f.bb; m = ((pts >= lo - 1) & (pts <= hi + 1)).all(1)
                    if m.any():
                        dd = f(pts[m]); bad = dd < 2.0
                        if bad.any(): ck[f'{pz}:{pn}'] = dict(n=int(bad.sum()), gap_min=round(float(dd.min()), 1), at=(pts[m][np.argmin(dd)] + [0, 0, dz]).round(0).tolist())
            fixed = np.concatenate([V_[np.unique(F)] for n, g, V_, F, oc in items if g in ('column', 'base', 'dome', 'indent', 'led') or n.startswith(('drag_chain', 'CT', 'BPC', 'E-stop', 'estop'))])
            for pn, (c, f) in parts.items():
                for dz in np.arange(0, 801, 10):
                    lo, hi = f.bb; Q = fixed - [0, 0, dz]; m = ((Q >= lo - 1) & (Q <= hi + 1)).all(1)
                    if m.any():
                        dd = f(Q[m]); bad = dd < 3.0
                        if bad.any(): ck.setdefault(f'travel:{pn}', []).append(dict(dz=int(dz), gap_min=round(float(dd.min()), 1), at=(Q[m][np.argmin(dd)] + [0, 0, dz]).round(0).tolist()))
            for kk in [x for x in ck if x.startswith('travel')]: ck[kk] = ck[kk][:3] + ([f'... {len(ck[kk])} heights'] if len(ck[kk]) > 3 else [])
            CK[k] = dict(interference=ck, note=d['note'])
        else:
            if HV is None:
                polys = polys_of(items, ('base', 'indent', 'dome')); HV = {z: hull_at(polys, z) for z in (45, 150, 280)}
                for z in HV: print('hull', z, np.round(HV[z]).astype(int).tolist(), flush=True)
            parts = base_parts(spec, HV); sc = list(items); CK[k] = dict(note=spec)
        print(k, CK[k], flush=True)
        cols = {}
        for pn, (c, f) in parts.items():
            Vm, Fm = mesh(f, 1.5 if fam == 'h' else 2.0); sc.append((k + ':' + pn, 'S:' + pn, Vm, Fm, None)); cols['S:' + pn] = c
        ren, win, acts, ALL = R.build(sc, '#ecedee'); R.paint(acts, 'S0')
        for a, g, n, oc in acts:
            if g in cols:
                hx, fin, _ = COL[cols[g]]; p = a.GetProperty(); p.SetColor(*R.H(hx))
                if fin == 'm': p.SetAmbient(0.16); p.SetDiffuse(0.86); p.SetSpecular(0.06); p.SetSpecularPower(12)
                else: p.SetAmbient(0.18); p.SetDiffuse(0.78); p.SetSpecular(0.28); p.SetSpecularPower(22)
        mats = sorted({COL[c][2] for c in cols.values()})
        views = [('front', '3/4 front, park pose'), ('eye', 'eye level 1.1 m')] + ([('crown', 'crown close-up')] if fam == 'h' else []) + ([('rear', '3/4 rear, park pose')] if fam == 'c' else [])
        for vid, lab in views:
            if vid == 'front': R.cam_parallel(ren, ALL, (1.0, -0.82, 0.45))
            elif vid == 'eye': R.cam_eye(ren)
            elif vid == 'rear': R.cam_parallel(ren, ALL, (-1.0, -0.9, 0.5))
            else: cam_crown(ren)
            p = OUT + f'{k}_{vid}.png'; R.snap(win, p); R.caption(p, title, lab); print('wrote', p, flush=True)
        R.sheet([OUT + f'{k}_{v}.png' for v, _ in views], len(views), OUT + f'{k}_sheet.png', title, CK[k]['note'] + '\nMaterials: ' + ', '.join(mats))
        del ren, win, acts
        json.dump(CK, open(OUT + 'checks.json', 'w'), indent=1)
    hs = [k for k in V if k[0] == 'H' and os.path.exists(OUT + f'{k}_crown.png')]
    if hs: R.sheet([OUT + f'{k}_crown.png' for k in hs] + [OUT + f'{k}_eye.png' for k in hs], len(hs), OUT + 'handles_sheet.png', 'Crown handle concepts (S0 colours)', '  |  '.join(V[k][0] for k in hs))
    bs = [k for k in V if k[:2] == 'BA' and os.path.exists(OUT + f'{k}_front.png')]
    if bs: R.sheet([OUT + f'{k}_front.png' for k in bs] + [OUT + f'{k}_eye.png' for k in bs], len(bs), OUT + 'base_sheet.png', 'Silver base accents (S0 colours)', '  |  '.join(V[k][0] for k in bs))
