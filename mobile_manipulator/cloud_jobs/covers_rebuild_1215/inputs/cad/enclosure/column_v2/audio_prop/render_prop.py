"""Renders of the audio proposal on the column_v2 scene (render.py / mesh.py / viz are imported read-only; output: audio_prop/renders/).
usage: render_prop.py [A_front A_rear A_roof B_front cut_top cut_section]"""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); COLDIR = os.path.dirname(HERE); sys.path.insert(0, COLDIR); sys.path.insert(0, HERE)
import prop as A
import mesh as M, render as R
R.OUT = os.path.join(HERE, 'renders'); os.makedirs(R.OUT, exist_ok=True)
CACHE = os.path.join(HERE, 'out', 'tess.pkl')
SRC = [os.path.join(HERE, 'prop.py')] + [os.path.join(A.REF, 'col_crown.brep')]
def build():
    if os.path.exists(CACHE) and all(os.path.getmtime(CACHE) > os.path.getmtime(s) for s in SRC): return pickle.load(open(CACHE, 'rb'))
    out = {}
    for k in ('A', 'B'): out['crown_' + k] = M.tess(A.crown_mod(k)[0])
    N = A.new_parts()
    for k in ('cup', 'tray', 'driver', 'spk_gasket', 'mic_gaskets', 'usb_plug'): out[k] = M.tess(N[k])
    b = N['board'].val(); sol = b.Solids(); pcb = max(sol, key=lambda s: s.Volume())
    out['pcb'] = M.tess(pcb, 0.05, 0.1)
    Ps, Ts, off = [], [], 0
    for s in sol:
        if s is pcb: continue
        v, t = s.tessellate(0.1, 0.3)
        if not t: continue
        Ps.append(np.array([p.toTuple() for p in v])); Ts.append(np.array(t) + off); off += len(v)
    out['comps'] = (np.concatenate(Ps), np.concatenate(Ts))
    for k in ('screws_mic', 'screws_spk'):
        Ps, Ts, off = [], [], 0
        for s in N[k]:
            P, T = M.tess(s); Ps.append(P); Ts.append(T + off); off += len(P)
        out[k] = (np.concatenate(Ps), np.concatenate(Ts))
    out['button'] = M.tess(A.button_keepout())
    pickle.dump(out, open(CACHE, 'wb')); return out
COL = dict(cup=((0.30, 0.31, 0.33), 0.06, 12), tray=((0.95, 0.55, 0.15), 0.06, 12), driver=((0.12, 0.12, 0.13), 0.3, 30), spk_gasket=((0.05, 0.05, 0.05), 0.0, 4),
           mic_gaskets=((0.05, 0.05, 0.05), 0.0, 4), pcb=((0.10, 0.30, 0.16), 0.2, 20), comps=((0.20, 0.20, 0.22), 0.3, 30), screws_mic=((0.75, 0.76, 0.78), 0.6, 40),
           screws_spk=((0.75, 0.76, 0.78), 0.6, 40), usb_plug=((0.25, 0.35, 0.75), 0.2, 20), button=((0.85, 0.2, 0.2), 0.1, 10))
def item(T_, k, op=1.0):
    c, s, p = COL[k]; return dict(P=np.asarray(T_[k][0], float), T=np.asarray(T_[k][1]), color=c, spec=s, power=p, opacity=op)
_orig = M.fixed
def with_crown(T_, look, drop_roof=None, skip=()):
    base = _orig(); P, T = T_['crown_' + look]; P = np.asarray(P, float); T = np.asarray(T)
    if drop_roof is not None: T = T[~(P[T][:, :, 2] > drop_roof).all(1)]
    F = [dict(f, P=P, T=T) if f['name'].startswith('C2 crown') else f for f in base if not any(f['name'].startswith(s) for s in skip)]
    M.fixed = lambda force=False, _F=F: _F
def inside(T_, button=False):
    ks = ['cup', 'tray', 'driver', 'spk_gasket', 'mic_gaskets', 'pcb', 'comps', 'screws_mic', 'screws_spk', 'usb_plug']
    return [item(T_, k) for k in ks] + ([item(T_, 'button', 0.35)] if button else [])
def run(names):
    T_ = build(); LOW = R.L.Z_MIN
    BOX = ((-200, -230, 1200), (200, 230, 1445))
    for n in names:
        if n == 'A_front':
            with_crown(T_, 'A'); R.shoot(R.scene(LOW) + inside(T_), 'audio_A_front_speaker_side', (1.0, -1.05, 0.42), box=BOX, size=(1500, 1200), zoom=1.55)
        elif n == 'A_rear':
            with_crown(T_, 'A'); R.shoot(R.scene(LOW) + inside(T_), 'audio_A_rear_speaker_side', (-1.0, -0.95, 0.5), box=BOX, size=(1500, 1200), zoom=1.55)
        elif n == 'A_roof':
            with_crown(T_, 'A'); R.shoot(R.scene(LOW) + inside(T_), 'audio_A_roof', (0.35, -0.45, 1.0), box=((-150, -175, 1300), (150, 175, 1445)), size=(1500, 1200), zoom=1.1)
        elif n == 'B_front':
            with_crown(T_, 'B'); R.shoot(R.scene(LOW) + inside(T_), 'audio_B_front_speaker_side', (1.0, -1.05, 0.42), box=BOX, size=(1500, 1200), zoom=1.55)
        elif n == 'A_right':
            with_crown(T_, 'A'); R.shoot(R.scene(LOW) + inside(T_), 'audio_A_front_mirror_side', (1.0, 1.05, 0.42), box=BOX, size=(1500, 1200), zoom=1.55)
        elif n == 'cut_top':
            with_crown(T_, 'A', drop_roof=1338.0, skip=('H1',)); R.shoot(R.scene(LOW) + inside(T_, button=True), 'audio_cut_roof_off', (0.25, -0.75, 1.0), box=((-150, -170, 1240), (150, 170, 1362)), size=(1600, 1300), zoom=1.1)
        elif n == 'cut_section':
            with_crown(T_, 'A'); R.shoot(R.scene(LOW) + inside(T_), 'audio_cut_section_x0', (1.0, -0.30, 0.22), box=((-150, -175, 1230), (0.0, 175, 1445)), size=(1600, 1100), zoom=1.1)
        M.fixed = _orig
if __name__ == '__main__':
    run(sys.argv[1:] or ['A_front', 'A_rear', 'A_roof', 'B_front', 'A_right', 'cut_top', 'cut_section'])
