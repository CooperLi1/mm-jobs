"""Local VTK renders of crown_int (reads out/tess_<TAG>.pkl from the second Mac + ../cache/fixed.pkl; no CadQuery). usage: render_ci.py <TAG> [jobs...]"""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); COLDIR = os.path.dirname(HERE); ENC = os.path.dirname(COLDIR)
sys.path.insert(0, os.path.join(ENC, 'a2_soft_pebble_less_human'))
import viz
TAG = sys.argv[1]; OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
Tm = pickle.load(open(os.path.join(HERE, 'out', f'tess_{TAG}.pkl'), 'rb'))
F = pickle.load(open(os.path.join(COLDIR, 'cache', 'fixed.pkl'), 'rb'))
MAT = dict(acrylic_grey=((0.80, 0.81, 0.81), 0.42, 60), petg_white=((0.90, 0.893, 0.865), 0.07, 14), petg_grey=((0.55, 0.56, 0.56), 0.06, 12), petg_grey_dark=((0.40, 0.41, 0.42), 0.05, 10),
           alu=((0.76, 0.77, 0.79), 0.55, 40), black=((0.10, 0.10, 0.11), 0.3, 30), petg_dark=((0.36, 0.37, 0.38), 0.06, 12))
S_ = ((0.75, 0.76, 0.78), 0.6, 40)
COL = dict(cup=((0.30, 0.31, 0.33), 0.06, 12), tray=((0.95, 0.55, 0.15), 0.06, 12), driver=((0.12, 0.12, 0.13), 0.3, 30), pcb=((0.10, 0.30, 0.16), 0.2, 20), comps=((0.20, 0.20, 0.22), 0.3, 30),
           usb_plug=((0.25, 0.35, 0.75), 0.2, 20), aux_plug=((0.15, 0.15, 0.16), 0.3, 30), sw_head=((0.80, 0.82, 0.85), 0.7, 50), sw_body=((0.70, 0.20, 0.15), 0.2, 20), sw_nut=((0.80, 0.82, 0.85), 0.7, 50),
           amp_base=((0.20, 0.65, 0.60), 0.06, 12), amp_cap=((0.10, 0.45, 0.45), 0.06, 12), amp_board=((0.10, 0.20, 0.55), 0.2, 20), amp_env=((0.55, 0.55, 0.60), 0.2, 20), iso_env=((0.15, 0.15, 0.16), 0.3, 30),
           screws_amp=S_, screws_new=S_, spider=((0.15, 0.15, 0.16), 0.06, 12), gaskets=((0.05, 0.05, 0.05), 0.0, 4),
           ma_pY=((0.20, 0.55, 0.85), 0.06, 12), br_mY=((0.20, 0.55, 0.85), 0.06, 12), lr_pY=((0.85, 0.35, 0.55), 0.06, 12), lr_mY=((0.85, 0.35, 0.55), 0.06, 12),
           strip_pY=((1.0, 0.92, 0.55), 0.0, 4), strip_mY=((1.0, 0.92, 0.55), 0.0, 4), ab=((0.55, 0.30, 0.80), 0.06, 12), ae1_fpc=((0.85, 0.65, 0.20), 0.2, 20), ae2_fpc=((0.85, 0.65, 0.20), 0.2, 20),
           ae1_cover=((0.40, 0.25, 0.60), 0.06, 12), ae2_cover=((0.40, 0.25, 0.60), 0.06, 12), usb_tube=((0.25, 0.35, 0.75), 0.2, 20), usb_joint=((0.45, 0.60, 0.90), 0.2, 20),
           c8k_pY=((0.95, 0.55, 0.15), 0.06, 12), c8k_mY=((0.95, 0.55, 0.15), 0.06, 12), c8k_heads=S_, spk_gasket=((0.05, 0.05, 0.05), 0.0, 4), w51_joint=((0.92, 0.92, 0.90), 0.1, 10), w60_joint=((0.92, 0.92, 0.90), 0.1, 10), usb_hank=((0.25, 0.35, 0.75), 0.2, 20), wago_bundle=((0.95, 0.75, 0.20), 0.1, 10), c2s_ring=((0.90, 0.893, 0.865), 0.07, 14), lift_top=((0.70, 0.71, 0.73), 0.35, 30))
INNER = [k for k in COL if k not in ('lift_top', 'c2s_ring')]
def it(P, T, c, op=1.0): return dict(P=np.asarray(P, float), T=np.asarray(T), color=c[0], spec=c[1], power=c[2], opacity=op)
def crop(P, T, lo, hi):
    tri = P[T]; m = np.all((tri.min(1) <= hi) & (tri.max(1) >= lo), axis=1); T = T[m]
    if len(T) == 0: return P, T
    u, inv = np.unique(T, return_inverse=True); return P[u], inv.reshape(T.shape)
def scene(crown=True, crown_dz=0.0, skip=(), hide=(), lift=True, crown_op=1.0, ring=True, cut_x=None):
    out = []
    for f in F:
        if f['P'] is None or f['mat'] not in MAT: continue
        if f['name'].startswith('C2 crown') or f['name'].startswith('C2s') or any(f['name'].startswith(s) for s in skip): continue
        out.append(it(f['P'], f['T'], MAT[f['mat']]))
    if crown:
        P, T = Tm['crown']; P = np.asarray(P, float) + [0, 0, crown_dz]; T = np.asarray(T)
        if cut_x is not None: T = T[(P[T][:, :, 0] <= cut_x).all(1)]
        out.append(it(P, T, MAT['petg_white'], crown_op))
    if ring and 'c2s_ring' in Tm: out.append(it(*Tm['c2s_ring'], COL['c2s_ring']))
    for k in INNER:
        if k in hide or k not in Tm: continue
        out.append(it(*Tm[k], COL[k]))
    if 'pcb' not in hide: out.append(it(*Tm['pcb'], COL['pcb'])); out.append(it(*Tm['comps'], COL['comps']))
    if lift: out.append(it(*Tm['lift_top'], COL['lift_top']))
    return out
def shoot(items, name, d, box, size=(1500, 1200), zoom=1.3):
    lo, hi = np.array(box[0], float), np.array(box[1], float); keep = []
    for x in items:
        P, T = crop(x['P'], x['T'], lo, hi)
        if len(T): keep.append(dict(x, P=np.clip(P, lo, hi), T=T))
    keep.append(dict(P=np.array([lo, hi, lo + [0, 0, 0.01]]), T=np.array([[0, 1, 2]]), color=viz.BG, opacity=0.0))
    p = os.path.join(OUT, f'{name}_{TAG}.png'); viz.shot(keep, p, d, (0, 0, 1), True, size=size, ss=2, zoom=zoom, ground=False, fov=18); print(p, flush=True)
BOX = ((-200, -230, 1180), (200, 230, 1445))
JOBS = {
 'closed_front':  lambda: shoot(scene(), 'ci_closed_front_right', (1.0, -1.05, 0.42), BOX, zoom=1.55),
 'closed_rear':   lambda: shoot(scene(), 'ci_closed_rear_right', (-1.0, -0.95, 0.45), BOX, zoom=1.55),
 'lifted':        lambda: shoot(scene(crown_dz=150.0), 'ci_crown_lifted_150', (0.9, -1.0, 0.55), ((-200, -230, 1180), (200, 230, 1600)), size=(1400, 1500), zoom=1.25),
 'off_top':       lambda: shoot(scene(crown=False, skip=('H1',)), 'ci_crown_off_top', (0.25, -0.55, 1.0), ((-150, -170, 1230), (150, 170, 1400)), size=(1600, 1300), zoom=1.1),
 'off_mY':        lambda: shoot(scene(crown=False, skip=('H1',)), 'ci_crown_off_minusY', (0.15, -1.0, 0.35), ((-150, -175, 1230), (150, 175, 1400)), size=(1600, 1100), zoom=1.1),
 'off_pY':        lambda: shoot(scene(crown=False, skip=('H1',)), 'ci_crown_off_plusY', (-0.15, 1.0, 0.35), ((-150, -175, 1230), (150, 175, 1400)), size=(1600, 1100), zoom=1.1),
 'foot_close':    lambda: shoot(scene(crown=False, skip=('H1',)), 'ci_rail_foot_finger_close', (-0.25, -0.6, 1.0), ((-70, 95, 1200), (125, 160, 1300)), size=(1600, 1000), zoom=1.0),
 'c8k':           lambda: shoot(scene(crown=False, skip=('H1', 'C1')), 'ci_c8k_keeper', (0.9, 0.8, 0.6), ((-60, 40, 1150), (140, 175, 1300)), size=(1500, 1100), zoom=1.0),
 'switch':        lambda: shoot(scene(), 'ci_switch_close', (-1.0, -0.45, 0.25), ((-180, -160, 1240), (-60, 60, 1365)), size=(1500, 1100), zoom=1.2),
}
if __name__ == '__main__':
    for n in (sys.argv[2:] or list(JOBS)): JOBS[n]()
