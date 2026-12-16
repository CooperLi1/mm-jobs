"""Renders of the column enclosure on the real robot meshes (VTK painter from ../a2_soft_pebble_less_human/viz.py, read only).
    <cqw venv>/bin/python render.py [name ...]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ENC, 'a2_soft_pebble_less_human'))
import viz
import col, mesh as M
OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
L = col.L
MAT = dict(acrylic_grey=((0.80, 0.81, 0.81), 0.42, 60), petg_white=((0.90, 0.893, 0.865), 0.07, 14), petg_grey=((0.55, 0.56, 0.56), 0.06, 12),
           petg_grey_dark=((0.40, 0.41, 0.42), 0.05, 10), alu=((0.76, 0.77, 0.79), 0.55, 40), blind=((0.47, 0.475, 0.47), 0.02, 6),
           glow=((1.0, 1.0, 1.0), 0.0, 2), led=((1.0, 0.95, 0.80), 0.0, 4), black=((0.10, 0.10, 0.11), 0.3, 30), red=((0.80, 0.08, 0.07), 0.35, 40),
           sleeve=((0.945, 0.93, 0.90), 0.03, 8), lift=((0.70, 0.71, 0.73), 0.35, 30), base=((0.50, 0.51, 0.52), 0.25, 25), wheel=((0.18, 0.18, 0.19), 0.1, 10),
           arm=((0.88, 0.875, 0.86), 0.08, 14), tpu_grey=((0.64, 0.645, 0.64), 0.02, 6), acr_white=((0.95, 0.94, 0.92), 0.30, 45), steel=((0.6, 0.6, 0.62), 0.4, 30),
           window=((0.12, 0.13, 0.15), 0.6, 60), petg_dark=((0.36, 0.37, 0.38), 0.06, 12), panel_grey=((0.80, 0.81, 0.81), 0.30, 40))
def it(P, T, mat, op=1.0):
    c, s, p = MAT[mat]; return dict(P=np.asarray(P, float), T=np.asarray(T), color=c, spec=s, power=p, opacity=op)

def crop(P, T, lo, hi, compact=False):
    tri = P[T]; m = np.all((tri.min(1) <= hi) & (tri.max(1) >= lo), axis=1); T = T[m]
    if not compact or len(T) == 0: return P, T
    u, inv = np.unique(T, return_inverse=True); return P[u], inv.reshape(T.shape)

_MECH = None
def scene(bar, sleeve=True, crown=True, wrap_op=1.0, crown_cut=False, skip=(), panes=True):
    global _MECH
    if _MECH is None: _MECH = M.mech()
    Mm = _MECH; out = []
    F = M.fixed()
    for f in F:
        if f['name'] in skip: continue
        if f['mat'] == 'led' or (f['lift'] and not M.proxy_ok(f['name'])): continue
        if not crown and (f['name'].startswith('C2') or f['mat'] == 'glow'): continue
        P, T = f['P'], f['T']
        if crown_cut and (f['name'].startswith('C2') or f['mat'] == 'glow' or f['name'].startswith('C1')):
            P, T = crop(P, T, np.array([-1e4, -1e4, -1e4]), np.array([1e4, 1e4 if not crown_cut else 1e4, 1e4])); T = T[(P[T][:, :, 1] >= -0.5).all(1)]
        out.append(it(P, T, f['mat'], wrap_op if f['name'].startswith('C1') else 1.0))
    if crown_cut:
        f = [x for x in F if x['mat'] == 'led'][0]; out.append(it(f['P'], f['T'][(f['P'][f['T']][:, :, 1] >= -0.5).all(1)], 'led'))
    # windows in the camera pods (smoked PC)
    for W in ():                                                                  # (no camera panes since 2026-11-30)
        P, T = M.tess(W); out.append(it(P, T, 'window', 0.85))
    dz = bar - Mm['bar0']
    P, T = Mm['lift_fixed']; out.append(it(P, T, 'lift'))
    P, T = Mm['lift_moving']; out.append(it(P + [0, 0, dz], T, 'lift'))
    P, T = Mm['base']; out.append(it(P, T, 'base')); P, T = Mm['wheels']; out.append(it(P, T, 'wheel'))
    for n, k, P, T in Mm['base_enc']:
        if n.startswith('HW'): continue
        out.append(it(P, T, 'tpu_grey' if k == 'band' else 'acr_white'))
    P, T = Mm['arms']; out.append(it(P + [0, 0, bar - L.Z_MIN], T, 'arm'))
    for m in M.moving(bar): out.append(it(m['P'], m['T'], m['mat']))
    if sleeve:
        P, T = M.sleeve_v2(bar); out.append(it(P, T, 'sleeve', sleeve if isinstance(sleeve, float) else 1.0))
    return out

def shoot(items, name, d, box=None, size=(1300, 1500), zoom=1.0, fov=18, persp=True):
    if box is not None:
        lo, hi = np.array(box[0], float), np.array(box[1], float); keep = []
        for x in items:
            P, T = crop(x['P'], x['T'], lo, hi, True)
            if len(T): keep.append(dict(x, P=np.clip(P, lo, hi), T=T))
        items = keep + [dict(P=np.array([lo, hi, lo + [0, 0, 0.01]]), T=np.array([[0, 1, 2]]), color=viz.BG, opacity=0.0)]
    p = os.path.join(OUT, name + '.png'); viz.shot(items, p, d, (0, 0, 1), persp, size=size, ss=2, zoom=zoom, ground=box is None, fov=fov); print(p, flush=True)

LOW, HIGH, MID = L.Z_MIN, L.Z_MAX, (L.Z_MIN + L.Z_MAX) / 2
JOBS = {
    'front34_low':  lambda: shoot(scene(LOW), 'front34_low', (1.0, -0.75, 0.38), zoom=1.15),
    'rear34_low':   lambda: shoot(scene(LOW), 'rear34_low', (-1.0, -0.8, 0.38), zoom=1.15),
    'front34_high': lambda: shoot(scene(HIGH), 'front34_high', (1.0, -0.75, 0.38), zoom=1.15),
    'rear34_high':  lambda: shoot(scene(HIGH), 'rear34_high', (-1.0, -0.8, 0.38), zoom=1.15),
    'crown_front':  lambda: shoot(scene(LOW), 'crown_front', (1.0, -0.55, 0.30), box=((-190, -230, 1150), (200, 230, 1430)), size=(1400, 1000), zoom=1.05),
    'crown_rear_estop': lambda: shoot(scene(LOW), 'crown_rear_estop', (-1.0, 0.45, 0.45), box=((-210, -230, 1170), (130, 230, 1430)), size=(1400, 1000), zoom=1.05),
    'led_ring_section': lambda: shoot(scene(LOW, crown_cut=True, skip=('C4 crown bracket -Y',)), 'led_ring_section', (0.25, -1.0, 0.25),
                                      box=((-170, -5, 1150), (160, 200, 1430)), size=(1400, 1000), zoom=1.1),
    'well_closure_high': lambda: shoot(scene(HIGH), 'well_closure_high', (1.0, -0.35, 0.85), box=((-220, -340, 0), (460, 340, 700)), size=(1400, 1100), zoom=1.05),
    'well_closure_low': lambda: shoot(scene(LOW), 'well_closure_low', (1.0, -0.35, 0.85), box=((-220, -340, 0), (460, 340, 700)), size=(1400, 1100), zoom=1.05),
    'front_slots_mid': lambda: shoot(scene(MID, sleeve=0.35), 'front_slots_mid', (1.0, -0.25, 0.12), box=((-160, -330, 60), (460, 330, 1400)), size=(1100, 1500), zoom=1.0),
}
JOBS.update({   # 2026-11-30 camera window shrouds: close-ups (panes off = what the shroud hides; panes on = as built), off-axis views, section y 0
    'cam_front_noPane': lambda: shoot(scene(LOW, panes=False), 'cam_front_noPane', (1.0, -0.45, 0.25), box=((40, -90, 1225), (150, 110, 1365)), size=(1200, 1000), zoom=1.0),
    'cam_front_low60': lambda: shoot(scene(LOW, panes=False), 'cam_front_low60', (0.5, 0.25, -0.83), box=((40, -90, 1225), (150, 110, 1365)), size=(1200, 1000), zoom=1.0),
    'cam_front_side60': lambda: shoot(scene(LOW, panes=False), 'cam_front_side60', (0.5, 0.86, 0.05), box=((40, -90, 1225), (150, 110, 1365)), size=(1200, 1000), zoom=1.0),
    'cam_front_pane': lambda: shoot(scene(LOW), 'cam_front_pane', (1.0, -0.45, 0.25), box=((40, -90, 1225), (150, 110, 1365)), size=(1200, 1000), zoom=1.0),
    'cam_rear_noPane': lambda: shoot(scene(LOW, panes=False), 'cam_rear_noPane', (-1.0, 0.45, 0.25), box=((-175, -90, 1235), (-70, 100, 1365)), size=(1200, 1000), zoom=1.0),
    'cam_rear_low60': lambda: shoot(scene(LOW, panes=False), 'cam_rear_low60', (-0.5, -0.25, -0.83), box=((-175, -90, 1235), (-70, 100, 1365)), size=(1200, 1000), zoom=1.0),
    'cam_rear_pane': lambda: shoot(scene(LOW), 'cam_rear_pane', (-1.0, 0.45, 0.25), box=((-175, -90, 1235), (-70, 100, 1365)), size=(1200, 1000), zoom=1.0),
    'cam_section': lambda: shoot(scene(LOW, crown_cut=True, panes=True), 'cam_section', (0.0, -1.0, 0.05), box=((-180, -5, 1200), (170, 120, 1380)), size=(1500, 800), zoom=1.0, persp=False),
})
TAG = os.environ.get('SEAM_TAG', '')
JOBS.update({
    'seam_rear_corner': lambda: shoot(scene(HIGH, sleeve=False), 'seam_rear_corner' + TAG, (-1.0, 1.0, 0.3), box=((-130, 70, 560), (-30, 165, 800)), size=(1000, 1000), zoom=1.0),
    'seam_front_corner': lambda: shoot(scene(HIGH, sleeve=False), 'seam_front_corner' + TAG, (1.0, 0.7, 0.3), box=((50, 80, 560), (135, 165, 800)), size=(1000, 1000), zoom=1.0),
    'seam_crown': lambda: shoot(scene(LOW, sleeve=False), 'seam_crown' + TAG, (-1.0, 0.8, 0.45), box=((-150, 0, 1180), (-20, 165, 1440)), size=(1000, 1000), zoom=1.0),
    'seam_dock': lambda: shoot(scene(HIGH, sleeve=False), 'seam_dock' + TAG, (-0.5, 0.9, 0.9), box=((-160, 60, 100), (180, 200, 340)), size=(1200, 900), zoom=1.0),
})
JOBS.update({   # 2026-12-02 D1 front-floor service hatch (fuse access): fitted / removed, lift at the top stop
    'd1_hatch': lambda: shoot(scene(HIGH, sleeve=False), 'd1_hatch', (0.55, -0.45, 1.0), box=((140, -200, 60), (360, 200, 300)), size=(1300, 1100), zoom=1.0),
    'd1_hatch_open': lambda: shoot(scene(HIGH, sleeve=False, skip=('D1h dock service hatch (fuse access)',)), 'd1_hatch_open', (0.55, -0.45, 1.0), box=((140, -200, 60), (360, 200, 300)), size=(1300, 1100), zoom=1.0),
})
if __name__ == '__main__':
    sel = sys.argv[1:] or list(JOBS)
    for k in sel: JOBS[k]()
