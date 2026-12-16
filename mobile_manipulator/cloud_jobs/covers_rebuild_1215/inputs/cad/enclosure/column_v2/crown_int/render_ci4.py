"""Local VTK renders for the crown r4 carrier, from out/tess_<TAG>.pkl (second Mac) + ../cache/fixed.pkl. No CadQuery.
usage: render_ci3.py <TAG> [jobs...]   (TAG r4). X-ray jobs paint every part inside the crown MAGENTA: any magenta seen from outside = see-through."""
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
           ma_pY=BLUE, br_mY=BLUE, sb_pY=BLUE, sb_mY=BLUE, carrier=((0.20, 0.55, 0.85), 0.06, 12), lr_pY=PINK, lr_mY=PINK, strip_pY=((1.0, 0.92, 0.55), 0.0, 4), strip_mY=((1.0, 0.92, 0.55), 0.0, 4),
           ab=PURP, ae1_cover=PURP, ae2_cover=PURP, ae_cover=PURP, ae1_fpc=((0.85, 0.65, 0.20), 0.2, 20), ae2_fpc=((0.85, 0.65, 0.20), 0.2, 20),
           usb_tube=((0.25, 0.35, 0.75), 0.2, 20), usb_joint=((0.45, 0.60, 0.90), 0.2, 20), washers=S_,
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
def slid(dx, dz):
    """carrier mid-path: carrier + its bench items moved by (dx, 0, dz)."""
    out = scene(crown=False, skip=('H1',), hide=('carrier', 'driver', 'spk_gasket', 'washers', 'sw_head', 'sw_body', 'sw_nut', 'sw_lead', 'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'iso_env', 'screws_amp', 'spider', 'gaskets', 'pcb', 'usb_plug', 'aux_plug', 'usb_tube', 'screws_new'))
    for k in ('carrier', 'driver', 'spk_gasket', 'sw_head', 'sw_body', 'sw_nut', 'sw_lead', 'washers'):
        P, T = Tm[k]; out.append(it(np.asarray(P, float) + [dx, 0, dz], T, COL[k]))
    return out
JOBS = {
 'off_mY':     lambda: shoot(scene(crown=False, skip=('H1',)), 'r4_carrier_in_place_minusY', (0.15, -1.0, 0.35), TOP, size=(1600, 1100), zoom=1.1),
 'off_iso':    lambda: shoot(scene(crown=False, skip=('H1',)), 'r4_carrier_iso_rear', (-0.8, -0.7, 0.7), TOP, size=(1600, 1300), zoom=1.15),
 'off_top':    lambda: shoot(scene(crown=False, skip=('H1',)), 'r4_crown_off_top', (0.25, -0.55, 1.0), TOP, size=(1600, 1300), zoom=1.1),
 'bridge':     lambda: shoot(scene(crown=False, skip=('H1',)), 'r4_bridge_behind_leg', (-0.9, -0.8, 0.35), ((-90, -160, 1260), (20, -60, 1360)), size=(1500, 1100), zoom=1.0),
 'under':      lambda: shoot(scene(crown=False, skip=('H1',), hide=('spider', 'gaskets', 'pcb', 'sb_pY')), 'r4_under_deck_splice_hairpin', (0.45, -0.35, -0.55), ((-118, -108, 1255), (0, -20, 1340)), size=(1500, 1200), zoom=1.05),
 'midslide':   lambda: shoot(slid(-30.0, 3.0), 'r4_carrier_mid_slide', (-0.7, -0.9, 0.6), ((-200, -175, 1230), (130, 175, 1400)), size=(1600, 1200), zoom=1.1),
 'start':      lambda: shoot(slid(-55.0, 3.0), 'r4_carrier_slide_start', (-0.7, -0.9, 0.6), ((-200, -175, 1230), (130, 175, 1400)), size=(1600, 1200), zoom=1.1),
 'closed':     lambda: shoot(scene(), 'r4_closed_front_right', (1.0, -1.05, 0.42), BOX, zoom=1.55),
 'ls1_front':  lambda: shoot(scene(crown=False, skip=('H1',)), 'r4d_ls1_screws_front', (0.1, -1.0, 0.15), ((-60, -175, 1265), (75, -95, 1360)), size=(1500, 1100), zoom=1.0),
 'cup_screws': lambda: shoot(scene(crown=False, skip=('H1',), lift=False, hide=('spider', 'gaskets', 'pcb', 'sb_pY')), 'r4d_cup_screws_inside', (0.3, 0.9, 0.35), ((-40, -150, 1265), (80, -60, 1350)), size=(1500, 1100), zoom=1.0),
 'tunnels':    lambda: shoot(scene(crown=False, skip=('H1',), hide=('amp_base', 'amp_cap', 'amp_board', 'amp_env', 'iso_env', 'screws_amp')), 'r4e_cup_tunnels_outside', (0.45, -1.0, 0.25), ((25, -160, 1265), (85, -95, 1350)), size=(1500, 1100), zoom=1.0),
 'ledge':      lambda: shoot(scene(crown=False, skip=('H1',)), 'r4e_amp_base_on_ledge', (0.9, -0.6, 0.3), ((40, -160, 1265), (95, -90, 1350)), size=(1500, 1100), zoom=1.0),
 'post':       lambda: shoot(scene(crown=False, skip=('H1',), hide=('spider', 'gaskets', 'pcb')), 'r4e_post_on_foot', (-0.9, -0.6, 0.2), ((-60, -140, 1215), (0, -90, 1300)), size=(1500, 1100), zoom=1.0),
 'xray_rear':  lambda: shoot(scene(xray=True), 'r4_xray_rear', (-1.0, -0.2, 0.35), BOX, zoom=1.5),
}
if __name__ == '__main__':
    for n in (sys.argv[2:] or list(JOBS)): JOBS[n]()
