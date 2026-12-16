"""Local VTK renders for the crown r3 clean-up, before (r2_5) and after (r3), from out/tess_<TAG>.pkl (second Mac) + ../cache/fixed.pkl. No CadQuery.
usage: render_ci3.py <TAG> [jobs...]   (TAG r2_5 or r3). X-ray jobs paint every part inside the crown MAGENTA: any magenta seen from outside = see-through."""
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
S_ = ((0.75, 0.76, 0.78), 0.6, 40); BLUE = ((0.20, 0.55, 0.85), 0.06, 12); PURP = ((0.55, 0.30, 0.80), 0.06, 12); PINK = ((0.85, 0.35, 0.55), 0.06, 12)
COL = dict(cup=((0.30, 0.31, 0.33), 0.06, 12), tray=((0.95, 0.55, 0.15), 0.06, 12), driver=((0.12, 0.12, 0.13), 0.3, 30), usb_plug=((0.25, 0.35, 0.75), 0.2, 20), aux_plug=((0.15, 0.15, 0.16), 0.3, 30),
           sw_head=((0.80, 0.82, 0.85), 0.7, 50), sw_body=((0.78, 0.30, 0.18), 0.2, 20), sw_nut=((0.80, 0.82, 0.85), 0.7, 50), sw_lead=((0.12, 0.25, 0.70), 0.2, 20),
           amp_base=((0.20, 0.65, 0.60), 0.06, 12), amp_cap=((0.10, 0.45, 0.45), 0.06, 12), amp_board=((0.10, 0.20, 0.55), 0.2, 20), amp_env=((0.55, 0.55, 0.60), 0.2, 20), iso_env=((0.15, 0.15, 0.16), 0.3, 30),
           screws_amp=S_, screws_new=S_, screws_nylon=((0.93, 0.92, 0.88), 0.1, 10), spider=((0.15, 0.15, 0.16), 0.06, 12), gaskets=((0.05, 0.05, 0.05), 0.0, 4),
           ma_pY=BLUE, br_mY=BLUE, sb_pY=BLUE, sb_mY=BLUE, lr_pY=PINK, lr_mY=PINK, strip_pY=((1.0, 0.92, 0.55), 0.0, 4), strip_mY=((1.0, 0.92, 0.55), 0.0, 4),
           ab=PURP, ae1_cover=PURP, ae2_cover=PURP, ae_cover=PURP, ae1_fpc=((0.85, 0.65, 0.20), 0.2, 20), ae2_fpc=((0.85, 0.65, 0.20), 0.2, 20),
           usb_tube=((0.25, 0.35, 0.75), 0.2, 20), usb_joint=((0.45, 0.60, 0.90), 0.2, 20), c8k_pY=((0.95, 0.55, 0.15), 0.06, 12), c8k_mY=((0.95, 0.55, 0.15), 0.06, 12), c8k_heads=S_,
           spk_gasket=((0.05, 0.05, 0.05), 0.0, 4), w51_joint=((0.92, 0.92, 0.90), 0.1, 10), w60_joint=((0.92, 0.92, 0.90), 0.1, 10), usb_hank=((0.25, 0.35, 0.75), 0.2, 20),
           wago_bundle=((0.95, 0.75, 0.20), 0.1, 10), sw_keep=None,
           spl_led=((0.10, 0.10, 0.11), 0.3, 30), led_pY_lead=((0.85, 0.15, 0.15), 0.2, 20), led_mY_lead=((0.85, 0.15, 0.15), 0.2, 20), led_pY_flat=((0.85, 0.15, 0.15), 0.2, 20))
PCB, COMPS, LIFT, RING = ((0.10, 0.30, 0.16), 0.2, 20), ((0.20, 0.20, 0.22), 0.3, 30), ((0.70, 0.71, 0.73), 0.35, 30), ((0.90, 0.893, 0.865), 0.07, 14)
MAG = ((1.0, 0.0, 0.85), 0.0, 4)
INNER = [k for k in COL if k in Tm and COL[k] is not None]
def it(P, T, c, op=1.0): return dict(P=np.asarray(P, float), T=np.asarray(T), color=c[0], spec=c[1], power=c[2], opacity=op)
def crop(P, T, lo, hi):
    tri = P[T]; m = np.all((tri.min(1) <= hi) & (tri.max(1) >= lo), axis=1); T = T[m]
    if len(T) == 0: return P, T
    u, inv = np.unique(T, return_inverse=True); return P[u], inv.reshape(T.shape)
def scene(crown=True, crown_dz=0.0, skip=(), hide=(), lift=True, xray=False, cut_x=None):
    out = []
    for f in F:
        if f['P'] is None or f['mat'] not in MAT: continue
        if f['name'].startswith('C2 crown') or f['name'].startswith('C2s') or any(f['name'].startswith(s) for s in skip): continue
        out.append(it(f['P'], f['T'], MAT[f['mat']]))
    if crown:
        P, T = Tm['crown']; P = np.asarray(P, float) + [0, 0, crown_dz]; T = np.asarray(T)
        if cut_x is not None: T = T[(P[T][:, :, 0] <= cut_x).all(1)]
        out.append(it(P, T, MAT['petg_white']))
    if 'c2s_ring' in Tm: out.append(it(*Tm['c2s_ring'], RING))
    for k in INNER:
        if k in hide: continue
        out.append(it(*Tm[k], MAG if xray else COL[k]))
    if 'pcb' not in hide: out.append(it(*Tm['pcb'], MAG if xray else PCB)); out.append(it(*Tm['comps'], MAG if xray else COMPS))
    if lift: out.append(it(*Tm['lift_top'], LIFT))
    return out
def shoot(items, name, d, box, size=(1500, 1200), zoom=1.3):
    lo, hi = np.array(box[0], float), np.array(box[1], float); keep = []
    for x in items:
        P, T = crop(x['P'], x['T'], lo, hi)
        if len(T): keep.append(dict(x, P=np.clip(P, lo, hi), T=T))
    keep.append(dict(P=np.array([lo, hi, lo + [0, 0, 0.01]]), T=np.array([[0, 1, 2]]), color=viz.BG, opacity=0.0))
    p = os.path.join(OUT, f'{name}_{TAG}.png'); viz.shot(keep, p, d, (0, 0, 1), True, size=size, ss=2, zoom=zoom, ground=False, fov=18); print(p, flush=True)
BOX = ((-200, -230, 1180), (200, 230, 1445)); TOP = ((-160, -175, 1230), (160, 175, 1400))
JOBS = {
 'closed_front':  lambda: shoot(scene(), 'r3_closed_front_right', (1.0, -1.05, 0.42), BOX, zoom=1.55),
 'closed_rear':   lambda: shoot(scene(), 'r3_closed_rear_right', (-1.0, -0.95, 0.45), BOX, zoom=1.55),
 'closed_rear_l': lambda: shoot(scene(), 'r3_closed_rear_left', (-1.0, 0.95, 0.45), BOX, zoom=1.55),
 'lifted':        lambda: shoot(scene(crown_dz=150.0), 'r3_crown_lifted_150', (0.9, -1.0, 0.55), ((-200, -230, 1180), (200, 230, 1600)), size=(1400, 1500), zoom=1.25),
 'off_top':       lambda: shoot(scene(crown=False, skip=('H1',)), 'r3_crown_off_top', (0.25, -0.55, 1.0), TOP, size=(1600, 1300), zoom=1.1),
 'off_iso':       lambda: shoot(scene(crown=False, skip=('H1',)), 'r3_crown_off_iso_rear', (-0.8, -0.7, 0.7), TOP, size=(1600, 1300), zoom=1.15),
 'off_mY':        lambda: shoot(scene(crown=False, skip=('H1',)), 'r3_crown_off_minusY', (0.15, -1.0, 0.35), TOP, size=(1600, 1100), zoom=1.1),
 'off_pY':        lambda: shoot(scene(crown=False, skip=('H1',)), 'r3_crown_off_plusY', (-0.15, 1.0, 0.35), TOP, size=(1600, 1100), zoom=1.1),
 'ant_close':     lambda: shoot(scene(crown=False, skip=('H1',)), 'r3_antenna_corner', (0.9, 1.0, 0.45), ((20, 60, 1290), (130, 160, 1360)), size=(1500, 1100), zoom=1.0),
 'switch':        lambda: shoot(scene(), 'r3_switch_close', (-1.0, -0.45, 0.25), ((-180, -160, 1240), (-60, 60, 1365)), size=(1500, 1100), zoom=1.2),
 'switch_in':     lambda: shoot(scene(crown=False, skip=('H1',)), 'r3_switch_inside', (0.55, -0.9, 0.55), ((-125, -110, 1245), (-20, -20, 1360)), size=(1500, 1100), zoom=1.0),
 'switch_back':   lambda: shoot(scene(crown=False, skip=('H1',), lift=False), 'r3_switch_back', (1.0, 0.45, 0.45), ((-125, -108, 1245), (-35, -25, 1352)), size=(1500, 1100), zoom=1.1),
 'estop':         lambda: shoot(scene(), 'r3_estop_close', (-1.0, 0.55, 0.75), ((-180, 0, 1230), (-20, 160, 1370)), size=(1500, 1100), zoom=1.15),
 'estop_xray':    lambda: shoot(scene(xray=True), 'r3_estop_xray', (-1.0, 0.55, 0.75), ((-180, 0, 1230), (-20, 160, 1370)), size=(1500, 1100), zoom=1.15),
 'estop_xray_lo': lambda: shoot(scene(xray=True), 'r3_estop_xray_low', (-1.0, 0.25, 0.15), ((-180, 0, 1230), (-20, 160, 1370)), size=(1500, 1100), zoom=1.15),
 'xray_rear':     lambda: shoot(scene(xray=True), 'r3_xray_rear', (-1.0, -0.2, 0.35), BOX, zoom=1.5),
 'xray_front':    lambda: shoot(scene(xray=True), 'r3_xray_front', (1.0, 0.25, 0.3), BOX, zoom=1.5),
 'r3a_deck':      lambda: shoot(scene(crown=False, skip=('H1',)), 'r3a_deck_joints', (0.35, -0.45, 1.0), ((-118, -108, 1300), (-10, 10, 1358)), size=(1500, 1200), zoom=1.05),
 'r3a_under':     lambda: shoot(scene(crown=False, skip=('H1',), hide=('tray', 'spider', 'gaskets', 'pcb', 'sb_pY', 'cup', 'driver')), 'r3a_under_deck_splice', (0.45, -0.35, -0.55), ((-118, -108, 1255), (0, -20, 1340)), size=(1500, 1200), zoom=1.05),
 'r3a_pY_feed':   lambda: shoot(scene(crown=False, skip=('H1',)), 'r3a_pY_feed_route', (-0.6, 0.8, 0.6), ((-118, -40, 1255), (-30, 140, 1345)), size=(1500, 1200), zoom=1.05),
 'xray_top':      lambda: shoot(scene(xray=True), 'r3_xray_top_rear', (-0.6, 0.3, 1.0), BOX, zoom=1.5),
}
if __name__ == '__main__':
    for n in (sys.argv[2:] or list(JOBS)): JOBS[n]()
