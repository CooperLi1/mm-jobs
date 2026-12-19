"""Bambu-style cover GEOMETRY concepts (12-18, covers session). Read-only: real robot from render2's cached Onshape tessellations at the
bottom_park pose; the cover parts are hidden and replaced by concept shells modelled as signed-distance fields (exact radii, cheap clash test).
usage: python concepts.py [A,B,C,D] -> out/<k>_front.png, out/<k>_side.png, out/<k>_sheet.png, out/contact_sheet.png, out/clash.json"""
import os, sys, json, numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy
sys.path.insert(0, '@@ROOT@@/review/colour_schemes_1216/scripts')
import render2 as R
OUT = '@@ROOT@@/review/bambu_concepts_1218/out/'; os.makedirs(OUT, exist_ok=True)
VOX = float(os.environ.get('VOX', '3.0'))

# ---------------- SDF toolkit ----------------
def rrect2(x, y, cx, cy, hx, hy, r):
    qx = np.abs(x - cx) - hx + r; qy = np.abs(y - cy) - hy + r
    return np.minimum(np.maximum(qx, qy), 0) + np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - r
def rbox(lo, hi, rv, rh=None):
    """box lo..hi, vertical-edge radius rv (plan corners), horizontal-edge radius rh (top / bottom edges)"""
    rh = rv if rh is None else rh; lo = np.asarray(lo, float); hi = np.asarray(hi, float); c = (lo + hi) / 2; h = (hi - lo) / 2
    def f(P):
        d2 = rrect2(P[..., 0], P[..., 1], c[0], c[1], h[0] - rh, h[1] - rh, max(rv - rh, 0.01))
        wx = d2 + rh * 0; wz = np.abs(P[..., 2] - c[2]) - h[2] + rh
        wx = d2
        return np.minimum(np.maximum(wx, wz), 0) + np.hypot(np.maximum(wx, 0), np.maximum(wz, 0)) - rh
    f.bb = (lo, hi); return f
def cyl(c, r, z0, z1, axis=2):
    c = np.asarray(c, float)
    def f(P):
        a = [i for i in range(3) if i != axis]; d = np.hypot(P[..., a[0]] - c[0], P[..., a[1]] - c[1]) - r
        h = np.maximum(z0 - P[..., axis], P[..., axis] - z1); return np.minimum(np.maximum(d, h), 0) + np.hypot(np.maximum(d, 0), np.maximum(h, 0))
    lo = np.zeros(3); hi = np.zeros(3); a = [i for i in range(3) if i != axis]
    lo[a[0]], hi[a[0]], lo[a[1]], hi[a[1]], lo[axis], hi[axis] = c[0] - r, c[0] + r, c[1] - r, c[1] + r, z0, z1
    f.bb = (lo, hi); return f
def chbox(lo, hi, cv, ct):
    """box with 45 deg chamfers: cv on the vertical edges, ct on the top / bottom edges"""
    lo = np.asarray(lo, float); hi = np.asarray(hi, float); c = (lo + hi) / 2; h = (hi - lo) / 2; s = np.sqrt(0.5)
    def f(P):
        q = np.abs(P - c) - h
        d = np.max(q, axis=-1)
        d = np.maximum(d, (q[..., 0] + q[..., 1] + cv) * s)
        d = np.maximum(d, (q[..., 0] + q[..., 2] + ct) * s); d = np.maximum(d, (q[..., 1] + q[..., 2] + ct) * s); return d
    f.bb = (lo, hi); return f
def U(*fs):
    def f(P): return np.min([g(P) for g in fs], axis=0)
    f.bb = (np.min([g.bb[0] for g in fs], 0), np.max([g.bb[1] for g in fs], 0)); return f
def SU(k, *fs):      # smooth union, blend radius k
    def f(P):
        d = fs[0](P)
        for g in fs[1:]:
            e = g(P); h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1); d = e * (1 - h) + d * h - k * h * (1 - h)
        return d
    f.bb = (np.min([g.bb[0] for g in fs], 0), np.max([g.bb[1] for g in fs], 0)); return f
def SUB(a, *bs):
    def f(P): return np.max([a(P)] + [-b(P) for b in bs], axis=0)
    f.bb = a.bb; return f
def I(a, b):
    def f(P): return np.maximum(a(P), b(P))
    f.bb = (np.maximum(a.bb[0], b.bb[0]), np.minimum(a.bb[1], b.bb[1])); return f
def grow(f, d):
    def g(P): return f(P) - d
    g.bb = (f.bb[0] - d, f.bb[1] + d); return g
def rotx(f, deg, about):      # rotate a field about the y axis through 'about' (tilt a panel back by deg)
    t = np.radians(deg); ab = np.asarray(about, float)
    def g(P):
        Q = P - ab; x = Q[..., 0] * np.cos(t) - Q[..., 2] * np.sin(t); z = Q[..., 0] * np.sin(t) + Q[..., 2] * np.cos(t)
        return f(np.stack([x, Q[..., 1], z], -1) + ab)
    lo, hi = f.bb; m = np.max(hi - lo); g.bb = (ab - m, ab + m); return g

def mesh(f, vox=VOX):
    lo, hi = f.bb[0] - 3 * vox, f.bb[1] + 3 * vox
    n = np.ceil((hi - lo) / vox).astype(int) + 1
    xs, ys, zs = [lo[i] + vox * np.arange(n[i]) for i in range(3)]
    vol = np.empty((n[2], n[1], n[0]), np.float32)
    for k, z in enumerate(zs):
        X, Y = np.meshgrid(xs, ys); vol[k] = f(np.stack([X, Y, np.full_like(X, z)], -1))
    im = vtk.vtkImageData(); im.SetDimensions(*n); im.SetSpacing(vox, vox, vox); im.SetOrigin(*lo)
    a = numpy_to_vtk(vol.ravel(), deep=True); im.GetPointData().SetScalars(a)
    fe = vtk.vtkFlyingEdges3D(); fe.SetInputData(im); fe.SetValue(0, 0.0); fe.ComputeNormalsOff(); fe.Update()
    pd = fe.GetOutput(); V = vtk_to_numpy(pd.GetPoints().GetData()).astype(float)
    F = vtk_to_numpy(pd.GetPolys().GetConnectivityArray()).reshape(-1, 3).astype(np.int64)
    return V, F

# ---------------- colours (stocked Bambu filaments) ----------------
FIL = {
 'blk': ('Bambu PETG HF Black', '#161617', 'm'),
 'slv': ('Bambu PLA Basic Silver (PETG HF has no silver)', '#ACADAF', 's'),
 'gry': ('Bambu PETG HF Gray', '#9C9FA2', 'm'),
 'dgr': ('Bambu PETG HF Dark Gray', '#4A4B4D', 'm'),
 'smk': ('Bambu PETG Translucent Gray (smoked)', '#202124', 'g'),
 'red': ('bought e-stop (red)', '#C8302C', 's'),
 'lit': ('light strip behind PETG Translucent', '#DDEBFF', 'e'),
}
HIDE = {'base', 'dome', 'indent', 'indent_m', 'column', 'crown', 'crown_front', 'handle', 'grip', 'face', 'estop', 'led', 'carriage', 'tpu'}
HIDE_NAME = ('C2f ', 'C2r ', 'E-stop', 'estop_rear')
ARMS = {'arm', 'metal_arm', 'motor', 'rotor', 'hub', 'hub_cap', 'knuckle', 'wrist_j', 'gripper', 'grip_func', 'camera'}

# ---------------- shared envelopes (park pose, robot frame mm) ----------------
def env(items):
    E = {}
    for n, g, V, F, oc in items:
        if n.startswith('B0 '):
            v = V[np.unique(F)]; E.setdefault('B0', []).append((v.min(0), v.max(0)))
        if n.startswith('KIT_mast'):
            v = V[np.unique(F)]; E['mast'] = (v.min(0), v.max(0))
    return E
def carriage_cuts(E, top):
    cuts = []
    for lo, hi in E['B0']:
        c = (lo + hi) / 2; r = max(hi[0] - lo[0], hi[1] - lo[1]) / 2 + 5
        cuts.append(cyl((c[0], c[1]), r, top - 40, top + 40))
    lo, hi = E['mast']; cuts.append(rbox((lo[0] - 5, lo[1] - 5, top - 40), (hi[0] + 5, hi[1] + 5, top + 40), 6))
    return cuts
def carfoot(mk, rf, rc, h=(165, 386), out=0):
    return U(mk((117 - out, -328 - out, h[0]), (408 + out, 328 + out, h[1]), rf), mk((-120 - out, -159 - out, h[0]), (160 + out, 159 + out, h[1]), rc))
PASS = rbox((-112, -152, 100), (118, 152, 1300), 20)       # column passage through the carriage (collar inner opening)

def inset(face_x, ylo, yhi, zlo, zhi, depth=10.0, frame=6.0, r=8.0, axis='x', sign=1):
    """flush smoked panel in a pocket, with a silver frame ring standing 0.6 proud: returns (pocket cut, panel, frame)"""
    if axis == 'x':
        a0 = face_x - sign * depth
        pocket = rbox((min(a0, face_x + sign * 5), ylo - frame, zlo - frame), (max(a0, face_x + sign * 5), yhi + frame, zhi + frame), r + frame, 0.5)
        panel = rbox((min(a0, face_x - sign * 1.2), ylo, zlo), (max(a0, face_x - sign * 1.2), yhi, zhi), r, 0.5)
        fr = SUB(rbox((min(a0, face_x + sign * 1.0), ylo - frame, zlo - frame), (max(a0, face_x + sign * 1.0), yhi + frame, zhi + frame), r + frame, 0.5),
                 rbox((min(a0, face_x) - 9, ylo, zlo), (max(a0, face_x) + 9, yhi, zhi), r, 0.01))
    else:   # pocket in a y face
        a0 = face_x - sign * depth
        pocket = rbox((ylo - frame, min(a0, face_x + sign * 5), zlo - frame), (yhi + frame, max(a0, face_x + sign * 5), zhi + frame), r + frame, 0.5)
        panel = rbox((ylo, min(a0, face_x - sign * 1.2), zlo), (yhi, max(a0, face_x - sign * 1.2), zhi), r, 0.5)
        fr = SUB(rbox((ylo - frame, min(a0, face_x + sign * 1.0), zlo - frame), (yhi + frame, max(a0, face_x + sign * 1.0), zhi + frame), r + frame, 0.5),
                 rbox((ylo, min(a0, face_x) - 9, zlo), (yhi, max(a0, face_x) + 9, zhi), r, 0.01))
    return pocket, panel, fr

def handle(z0, kind='bar'):
    if kind == 'bar':
        return U(rbox((-20, -128, z0 - 2), (20, 128, z0 + 70), 10, 10)) if False else SUB(rbox((-20, -128, z0 - 2), (20, 128, z0 + 72), 14, 12), rbox((-40, -100, z0 - 10), (40, 100, z0 + 46), 10, 10))
    return SUB(rbox((-22, -130, z0 - 2), (22, 130, z0 + 70), 22, 22), rbox((-40, -96, z0 - 10), (40, 96, z0 + 44), 22, 22))
def estop(x, y, z):
    return U(cyl((y, z), 20, x - 14, x, axis=0), cyl((y, z), 26, x - 26, x - 12, axis=0))

# ---------------- concepts ----------------
def concept_A(E):
    """H3C box: crisp tight-radius boxes, flush smoked insets in silver frames, dark plinth, black soft-shoulder hood + tilted screen"""
    P = {}
    base = rbox((-403, -323, 44), (403, 323, 295), 26, 5)
    well = rbox((112, -191, 148), (440, 191, 420), 10, 1)
    pk1, pn1, fr1 = inset(403, -290, 290, 66, 140)                 # front glass under the well
    pkL, pnL, frL = inset(323, -330, 60, 80, 240, axis='y', sign=1)
    pkR, pnR, frR = inset(-323, -330, 60, 80, 240, axis='y', sign=-1)
    P['base'] = ('slv', SUB(base, well, pk1, pkL, pkR)); P['base_glass'] = ('smk', U(pn1, pnL, pnR)); P['base_frame'] = ('slv', U(fr1, frL, frR))
    P['logo'] = ('slv', U(rbox((-300, 322.6, 214), (-230, 325, 232), 3, 0.5), rbox((-300, -325, 214), (-230, -322.6, 232), 3, 0.5)))
    P['plinth'] = ('blk', rbox((-395, -315, 26), (395, 315, 46), 20, 1))
    P['hood'] = ('blk', rbox((-403, -192, 290), (-145, 192, 516), 26, 40))
    col = rbox((-108, -148, 282), (114, 148, 1252), 16, 1)
    pkc, pnc, frc = inset(114, -112, 112, 430, 1230, r=10)
    P['column'] = ('slv', SUB(col, pkc)); P['col_glass'] = ('smk', pnc); P['col_frame'] = ('slv', frc)
    crown = rbox((-137, -152, 1252), (124, 152, 1363), 16, 34)
    pkw, pnw, frw = inset(124, -110, 110, 1262, 1300, depth=10, frame=4, r=6)
    P['crown'] = ('blk', SUB(crown, pkw)); P['crown_glass'] = ('smk', pnw); P['crown_frame'] = ('dgr', frw)
    scr = rotx(rbox((116, 20, 1306), (128, 120, 1344), 5, 2), 18, (124, 70, 1306))
    P['screen'] = ('smk', scr); P['screen_bz'] = ('slv', rotx(rbox((114, 16, 1303), (126, 124, 1347), 7, 2), 18, (124, 70, 1306)))
    P['handle'] = ('blk', handle(1361)); P['estop'] = ('red', estop(-137, 70, 1310))
    car = carfoot(lambda a, b, r: rbox(a, b, r, 6), 24, 16)
    pkf, pnf, frf = inset(408, -290, 290, 200, 360, r=8)
    P['carriage'] = ('slv', SUB(car, PASS, pkf, *carriage_cuts(E, 386))); P['car_glass'] = ('smk', pnf); P['car_frame'] = ('slv', frf)
    P['car_plinth'] = ('blk', SUB(carfoot(lambda a, b, r: rbox(a, b, r, 1), 20, 12, h=(158, 168), out=-5), PASS))
    return P

def concept_B(E):
    """one continuous silhouette: base, column sleeve, dome and crown blended into one tall body (blend R90); the column front is a
    full-height black bellows strip the carriage plate runs in; carriage = a ring in the same radius language"""
    P = {}
    base = rbox((-403, -323, 30), (403, 323, 295), 60, 22)
    col = rbox((-130, -160, 200), (124, 160, 1250), 60, 1)
    dome = rbox((-403, -200, 200), (-120, 200, 520), 60, 50)
    crown = rbox((-137, -165, 1200), (128, 165, 1372), 62, 50)
    body = SU(90, base, col, dome, crown)
    well = rbox((112, -191, 148), (460, 191, 460), 14, 1)
    slot = rbox((96, -84, 320), (200, 84, 1244), 8, 1)
    P['body'] = ('gry', SUB(body, well, slot))
    ribs = [rbox((104, -82, z), (122, 82, z + 9), 4, 2) for z in np.arange(330, 1230, 18)]
    P['bellows'] = ('blk', U(rbox((98, -82, 320), (110, 82, 1240), 4, 1), *ribs))
    P['crown_cap'] = ('blk', I(grow(SU(90, base, col, dome, crown), 1.0), rbox((-200, -200, 1296), (200, 200, 1400), 1, 1)))
    P['plinth'] = ('blk', I(grow(SU(90, base, col, dome, crown), 1.0), rbox((-420, -340, 20), (420, 340, 52), 1, 1)))
    pkw, pnw, frw = inset(128, -110, 110, 1236, 1282, depth=10, frame=4, r=10)
    P['body'] = ('gry', SUB(P['body'][1], pkw)); P['cam_glass'] = ('smk', pnw)
    P['handle'] = ('blk', handle(1360, 'soft')); P['estop'] = ('red', estop(-137, 70, 1320))
    car = carfoot(lambda a, b, r: rbox(a, b, r, 30), 60, 50, out=4)
    P['carriage'] = ('gry', SUB(car, rbox((-142, -172, 100), (132, 172, 1300), 64, 1), *carriage_cuts(E, 386)))
    P['car_band'] = ('blk', SUB(carfoot(lambda a, b, r: rbox(a, b, r, 8), 60, 50, h=(165, 190), out=5), rbox((-142, -172, 100), (132, 172, 1300), 64, 1)))
    return P

def concept_C(E):
    """soft appliance (AMS / air purifier): big plan radii, pill crown, round-sided column, few seams"""
    P = {}
    base = rbox((-403, -323, 40), (403, 323, 295), 150, 55)
    well = rbox((112, -191, 148), (470, 191, 460), 60, 1)
    P['base'] = ('gry', SUB(base, well))
    P['plinth'] = ('blk', rbox((-388, -308, 26), (388, 308, 60), 140, 10))
    P['dome'] = ('gry', rbox((-395, -195, 250), (-145, 195, 520), 110, 90))
    P['seam'] = ('blk', SUB(rbox((-391, -191, 268), (-149, 191, 276), 106, 2), rbox((-380, -180, 200), (-160, 180, 300), 96, 1)))
    col = rbox((-108, -148, 282), (114, 148, 1262), 100, 1)
    P['column'] = ('gry', col)
    P['col_strip'] = ('blk', I(grow(col, 1.0), rbox((60, -60, 420), (130, 60, 1240), 30, 20)))
    crown = rbox((-140, -156, 1250), (128, 156, 1370), 110, 58)
    P['crown'] = ('blk', SUB(crown, cyl((0, 0), 40, 1355, 1380)))
    P['crown_light'] = ('lit', SUB(rbox((-136, -152, 1244), (124, 152, 1252), 106, 3), col))
    P['knob'] = ('gry', cyl((0, 0), 34, 1340, 1372))
    P['handle'] = ('gry', handle(1368, 'soft')); P['estop'] = ('red', estop(-133, 70, 1310))
    car = carfoot(lambda a, b, r: rbox(a, b, r, 45), 140, 90, out=4)
    P['carriage'] = ('gry', SUB(car, rbox((-112, -152, 100), (118, 152, 1300), 100, 1), *carriage_cuts(E, 386)))
    P['car_seam'] = ('blk', SUB(I(grow(car, 1.0), rbox((-200, -400, 230), (500, 400, 238), 1, 1)), rbox((-112, -152, 100), (118, 152, 1300), 100, 1)))
    return P

def concept_D(E):
    """wildcard 'monolith': 45 deg chamfered prisms (speaker-cabinet / H2D facets), a lit seam above a black plinth, slanted crown visor"""
    P = {}
    base = chbox((-403, -323, 52), (403, 323, 295), 70, 18)
    well = chbox((112, -191, 148), (470, 191, 470), 20, 1)
    P['base'] = ('dgr', SUB(base, well))
    P['plinth'] = ('blk', chbox((-392, -312, 26), (392, 312, 46), 64, 4))
    P['light'] = ('lit', SUB(chbox((-396, -316, 46), (396, 316, 52), 66, 1), well))
    P['dome'] = ('dgr', chbox((-403, -196, 270), (-145, 196, 516), 50, 40))
    P['column'] = ('dgr', chbox((-108, -148, 282), (114, 148, 1252), 40, 1))
    P['col_rib'] = ('blk', chbox((104, -40, 430), (120, 40, 1240), 8, 6))
    crown = I(chbox((-137, -152, 1252), (124, 152, 1372), 40, 24), rotx(rbox((-400, -400, 0), (400, 400, 1362), 1, 1), -12, (124, 0, 1362)))
    P['crown'] = ('blk', crown)
    P['visor'] = ('smk', I(chbox((-60, -118, 1268), (127, 118, 1325), 30, 8), rbox((118, -200, 1200), (140, 200, 1400), 1, 1)))
    P['crown_light'] = ('lit', SUB(chbox((-133, -148, 1246), (120, 148, 1252), 38, 1), chbox((-108, -148, 282), (114, 148, 1252), 40, 1)))
    P['handle'] = ('blk', handle(1362)); P['estop'] = ('red', estop(-137, 70, 1310))
    car = carfoot(lambda a, b, r: chbox(a, b, r, 20), 70, 40, out=4)
    P['carriage'] = ('dgr', SUB(car, chbox((-112, -152, 100), (118, 152, 1300), 40, 1), *carriage_cuts(E, 386)))
    P['car_light'] = ('lit', SUB(carfoot(lambda a, b, r: chbox(a, b, r, 1), 72, 42, h=(162, 168), out=5), chbox((-112, -152, 100), (118, 152, 1300), 40, 1)))
    return P

CONCEPTS = dict(
 A=('A  H3C box', concept_A, 'Crisp boxes, R16-26 vertical corners, flush smoked panels in silver frames, black plinth, black soft-shoulder hood + tilted screen'),
 B=('B  One silhouette', concept_B, 'Base, column sleeve, dome and crown blended into one tall body (R90 blends); the column front is a full-height black bellows strip'),
 C=('C  Soft appliance', concept_C, 'AMS / air-purifier: R100-150 plan radii, pill crown with a top knob + light ring, round-sided column, two seams'),
 D=('D  Monolith (wildcard)', concept_D, '45 deg chamfered prisms, lit seam over a black plinth, slanted crown with a smoked visor'),
)

def clash(items, parts):
    """kept visible arm / camera / stereo-mast points that fall inside a concept shell (sdf < -0.5)"""
    pts = []
    for n, g, V, F, oc in items:
        if g in ARMS or n.startswith(('KIT_mast', 'KIT_bracket')): pts.append(V[np.unique(F)][::2])
    Q = np.concatenate(pts); res = {}
    for k, (c, f) in parts.items():
        lo, hi = f.bb; m = ((Q >= lo - 1) & (Q <= hi + 1)).all(1)
        if not m.any(): continue
        d = f(Q[m]); bad = d < -0.5
        if bad.any(): res[k] = dict(n=int(bad.sum()), deepest=round(float(-d.min()), 1), at=Q[m][np.argmin(d)].round(0).tolist())
    return res

def paint(acts, spec):
    for a, g, n, oc in acts:
        p = a.GetProperty(); p.LightingOn(); p.SetSpecularColor(1, 1, 1)
        if g.startswith('S:'): fil = spec[g[2:]]; rgb, fin = R.H(FIL[fil][1]), FIL[fil][2]
        elif g in ('arm', 'metal_arm', 'hub', 'knuckle', 'wrist_j', 'hub_cap'): rgb, fin = R.H(FIL['slv'][1]), 's'
        elif g in ('gripper', 'camera'): rgb, fin = R.H(FIL['blk'][1]), 'm'
        elif g in R.FIX: rgb, fin = R.H(R.FIX[g][0]), R.FIX[g][1]
        else: rgb, fin = (oc if oc is not None else R.H('#2b2b2d')), 's'
        p.SetColor(*rgb)
        if fin == 'm': p.SetAmbient(0.16); p.SetDiffuse(0.86); p.SetSpecular(0.06); p.SetSpecularPower(12)
        elif fin == 's': p.SetAmbient(0.18); p.SetDiffuse(0.78); p.SetSpecular(0.3); p.SetSpecularPower(24)
        elif fin == 'g': p.SetAmbient(0.12); p.SetDiffuse(0.5); p.SetSpecular(0.8); p.SetSpecularPower(80)
        elif fin == 'e': p.LightingOff()

if __name__ == '__main__':
    want = (sys.argv[1] if len(sys.argv) > 1 else 'A,B,C,D').split(',')
    items, miss = R.load_pose('Design'); items = R.articulate(items, R.POSES['bottom_park']); E = env(items)
    keep = [it for it in items if it[1] not in HIDE and not it[0].startswith(HIDE_NAME)]
    CL = json.load(open(OUT + 'clash.json')) if os.path.exists(OUT + 'clash.json') else {}
    for k in want:
        title, fn, sub = CONCEPTS[k]; parts = fn(E)
        CL[k] = clash(keep, {n: v for n, v in parts.items()}); print(k, 'clash', CL[k], flush=True)
        sc = list(keep); spec = {}
        for n, (c, f) in parts.items():
            V, F = mesh(f); sc.append((k + ':' + n, 'S:' + n, V, F, None)); spec[n] = c
        ren, win, acts, ALL = R.build(sc, '#eceef0'); paint(acts, spec)
        fils = sorted({FIL[c][0] for c in spec.values() if c not in ('red', 'lit')})
        for vid, d, lab in (('front', (1.0, -0.82, 0.45), '3/4 front, park pose'), ('side', (0.0, -1.0, 0.12), 'side, park pose')):
            R.cam_parallel(ren, ALL, d); p = OUT + f'{k}_{vid}.png'; R.snap(win, p); R.caption(p, title, lab); print('wrote', p, flush=True)
        R.sheet([OUT + f'{k}_front.png', OUT + f'{k}_side.png'], 2, OUT + f'{k}_sheet.png', title, sub + '\nFilaments: ' + ', '.join(fils))
        del ren, win, acts
    json.dump(CL, open(OUT + 'clash.json', 'w'), indent=1)
    ks = [k for k in 'ABCD' if os.path.exists(OUT + f'{k}_front.png')]
    R.sheet([OUT + f'{k}_front.png' for k in ks] + [OUT + f'{k}_side.png' for k in ks], len(ks), OUT + 'contact_sheet.png',
            'Bambu-style cover geometry concepts (park pose)', '  |  '.join(CONCEPTS[k][0] for k in ks))
