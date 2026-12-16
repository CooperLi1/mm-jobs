"""Local renders of the merged crown (VTK only: reads out/tess_<TAG>.pkl from the second Mac + ../cache/fixed.pkl; no CadQuery import).
usage: <cqw venv python> render_av.py <TAG> [names...]"""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); COLDIR = os.path.dirname(HERE); ENC = os.path.dirname(COLDIR)
sys.path.insert(0, os.path.join(ENC, 'a2_soft_pebble_less_human'))
import viz
TAG = sys.argv[1]; OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
Tm = pickle.load(open(os.path.join(HERE, 'out', f'tess_{TAG}.pkl'), 'rb'))
F = pickle.load(open(os.path.join(COLDIR, 'cache', 'fixed.pkl'), 'rb'))
MAT = dict(acrylic_grey=((0.80, 0.81, 0.81), 0.42, 60), petg_white=((0.90, 0.893, 0.865), 0.07, 14), petg_grey=((0.55, 0.56, 0.56), 0.06, 12), petg_grey_dark=((0.40, 0.41, 0.42), 0.05, 10),
           alu=((0.76, 0.77, 0.79), 0.55, 40), black=((0.10, 0.10, 0.11), 0.3, 30), petg_dark=((0.36, 0.37, 0.38), 0.06, 12), glow=((1.0, 1.0, 1.0), 0.0, 2), led=((1.0, 0.95, 0.80), 0.0, 4))
COL = dict(cup=((0.30, 0.31, 0.33), 0.06, 12), tray=((0.95, 0.55, 0.15), 0.06, 12), driver=((0.12, 0.12, 0.13), 0.3, 30), spk_gasket=((0.05, 0.05, 0.05), 0.0, 4), mic_gaskets=((0.05, 0.05, 0.05), 0.0, 4),
           pcb=((0.10, 0.30, 0.16), 0.2, 20), comps=((0.20, 0.20, 0.22), 0.3, 30), screws_mic=((0.75, 0.76, 0.78), 0.6, 40), screws_spk=((0.75, 0.76, 0.78), 0.6, 40), screws_ch=((0.75, 0.76, 0.78), 0.6, 40),
           usb_plug=((0.25, 0.35, 0.75), 0.2, 20), sw_head=((0.80, 0.82, 0.85), 0.7, 50), sw_body=((0.70, 0.20, 0.15), 0.2, 20), sw_nut=((0.80, 0.82, 0.85), 0.7, 50),
           ch_base=((0.95, 0.80, 0.20), 0.06, 12), ch_cap=((0.85, 0.65, 0.10), 0.06, 12), usb_a_plug=((0.25, 0.35, 0.75), 0.2, 20), usb_a_socket=((0.45, 0.60, 0.90), 0.2, 20),
           mf_plug=((0.92, 0.92, 0.90), 0.1, 10), mf_receptacle=((0.70, 0.70, 0.68), 0.1, 10), tube=((0.25, 0.35, 0.75), 0.2, 20),
           amp_base=((0.20, 0.65, 0.60), 0.06, 12), amp_cap=((0.10, 0.45, 0.45), 0.06, 12), amp_board=((0.10, 0.20, 0.55), 0.2, 20), amp_env=((0.55, 0.55, 0.60), 0.2, 20), screws_amp=((0.75, 0.76, 0.78), 0.6, 40),
           aux_plug=((0.15, 0.15, 0.16), 0.3, 30), mf2_plug=((0.92, 0.92, 0.90), 0.1, 10), mf2_receptacle=((0.70, 0.70, 0.68), 0.1, 10), iso_plate=((0.75, 0.35, 0.65), 0.06, 12), iso_env=((0.15, 0.15, 0.16), 0.3, 30),
           screws_iso=((0.75, 0.76, 0.78), 0.6, 40), lift_top=((0.70, 0.71, 0.73), 0.35, 30))
def it(P, T, c, op=1.0): return dict(P=np.asarray(P, float), T=np.asarray(T), color=c[0], spec=c[1], power=c[2], opacity=op)
def crop(P, T, lo, hi):
    tri = P[T]; m = np.all((tri.min(1) <= hi) & (tri.max(1) >= lo), axis=1); T = T[m]
    if len(T) == 0: return P, T
    u, inv = np.unique(T, return_inverse=True); return P[u], inv.reshape(T.shape)
PARTS = ['cup', 'tray', 'driver', 'spk_gasket', 'mic_gaskets', 'pcb', 'comps', 'screws_mic', 'screws_spk', 'screws_ch', 'usb_plug', 'sw_head', 'sw_body', 'sw_nut', 'ch_base', 'ch_cap',
         'usb_a_plug', 'usb_a_socket', 'mf_plug', 'mf_receptacle', 'tube',
         'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'screws_amp', 'aux_plug', 'mf2_plug', 'mf2_receptacle', 'iso_plate', 'iso_env', 'screws_iso']
def scene(crown=True, drop_roof=None, skip=(), zones=False, ko=False, lift=True, hide=(), crown_op=1.0, cut_y=None, cut_x=None):
    out = []
    for f in F:
        if f['P'] is None or f['mat'] in ('led',) or any(f['name'].startswith(s) for s in skip): continue
        if f['name'].startswith('C2 crown') or f['mat'] == 'glow': continue
        if f['mat'] not in MAT: continue
        out.append(it(f['P'], f['T'], MAT[f['mat']]))
    if crown:
        P, T = Tm['crown']; P = np.asarray(P, float); T = np.asarray(T)
        if drop_roof is not None: T = T[~(P[T][:, :, 2] > drop_roof).all(1)]
        if cut_y is not None: T = T[(P[T][:, :, 1] >= cut_y).all(1)]
        if cut_x is not None: T = T[(P[T][:, :, 0] <= cut_x).all(1)]
        out.append(it(P, T, MAT['petg_white'], crown_op))
    for k in PARTS:
        if k in hide or k not in Tm: continue
        out.append(it(*Tm[k], COL[k]))
    if lift: out.append(it(*Tm['lift_top'], COL['lift_top']))
    if zones:
        for k in Tm:
            if k.startswith('zone_'): out.append(it(*Tm[k], ((0.2, 0.7, 0.3), 0.0, 4), 0.25))
    if ko: out.append(it(*Tm['ko'], ((0.85, 0.2, 0.2), 0.1, 10), 0.30))
    return out
def shoot(items, name, d, box, size=(1500, 1200), zoom=1.3):
    lo, hi = np.array(box[0], float), np.array(box[1], float); keep = []
    for x in items:
        P, T = crop(x['P'], x['T'], lo, hi)
        if len(T): keep.append(dict(x, P=np.clip(P, lo, hi), T=T))
    keep.append(dict(P=np.array([lo, hi, lo + [0, 0, 0.01]]), T=np.array([[0, 1, 2]]), color=viz.BG, opacity=0.0))
    p = os.path.join(OUT, f'{name}_{TAG}.png'); viz.shot(keep, p, d, (0, 0, 1), True, size=size, ss=2, zoom=zoom, ground=False, fov=18); print(p, flush=True)
BOX = ((-200, -230, 1200), (200, 230, 1445))
JOBS = {
 'rear_right':   lambda: shoot(scene(), 'av_rear_right', (-1.0, -0.95, 0.5), BOX, zoom=1.55),
 'rear':         lambda: shoot(scene(), 'av_rear', (-1.0, -0.15, 0.25), BOX, zoom=1.5),
 'front_right':  lambda: shoot(scene(), 'av_front_right', (1.0, -1.05, 0.42), BOX, zoom=1.55),
 'front_left':   lambda: shoot(scene(), 'av_front_left', (1.0, 1.05, 0.42), BOX, zoom=1.55),
 'roof':         lambda: shoot(scene(), 'av_roof', (0.35, -0.45, 1.0), ((-150, -175, 1300), (150, 175, 1445)), zoom=1.1),
 'switch_close': lambda: shoot(scene(), 'av_switch_close', (-1.0, -0.45, 0.25), ((-180, -160, 1250), (-60, 60, 1365)), size=(1500, 1100), zoom=1.2),
 'cut_roof_off': lambda: shoot(scene(drop_roof=1338.0, skip=('H1',), zones=True, ko=True), 'av_cut_roof_off', (0.25, -0.75, 1.0), ((-150, -170, 1240), (150, 170, 1362)), size=(1600, 1300), zoom=1.1),
 'cut_rear_in':  lambda: shoot(scene(drop_roof=1345.0, skip=('H1', 'C4 crown bracket / handle leg -Y'), hide=('tray', 'pcb', 'comps', 'mic_gaskets', 'screws_mic', 'usb_plug'), cut_x=-20.0), 'av_cut_rear_inside', (1.0, -0.35, 0.55),
                                 ((-140, -160, 1245), (-20, 10, 1362)), size=(1600, 1200), zoom=1.15),
 'cut_holder':   lambda: shoot(scene(crown=False, skip=('H1', 'C4 crown bracket / handle leg -Y', 'C2'), lift=False, hide=('tray', 'pcb', 'comps', 'mic_gaskets', 'screws_mic', 'cup', 'driver', 'spk_gasket', 'screws_spk')), 'av_holder_parts',
                               (1.0, 0.25, 0.35), ((-125, -140, 1250), (-45, -35, 1362)), size=(1500, 1300), zoom=1.15),
 'section_x0':   lambda: shoot(scene(), 'av_section_x0', (1.0, -0.30, 0.22), ((-150, -175, 1230), (0.0, 175, 1445)), size=(1600, 1100), zoom=1.1),
 'amp':          lambda: shoot(scene(crown=False, skip=('H1', 'C2', 'C4'), lift=False, hide=('tray', 'pcb', 'comps', 'mic_gaskets', 'screws_mic', 'usb_plug', 'tube')), 'av_cup_amp_parts',
                               (1.0, 0.9, 0.45), ((-70, -152, 1270), (95, -85, 1352)), size=(1600, 1200), zoom=1.15),
 'amp_in':       lambda: shoot(scene(drop_roof=1338.0, skip=('H1',), cut_x=200.0), 'av_cup_amp_in_crown', (0.55, 0.75, 1.0), ((-80, -156, 1245), (126, -60, 1362)), size=(1600, 1200), zoom=1.15),
 'below':        lambda: shoot(scene(skip=('C1', 'C2s', 'C8', 'C7', 'D', 'C9'), lift=False), 'av_from_below', (-0.35, -0.45, -1.0), ((-150, -175, 1245), (150, 175, 1445)), size=(1600, 1300), zoom=1.1),
}
if __name__ == '__main__':
    for n in (sys.argv[2:] or list(JOBS)): JOBS[n]()
