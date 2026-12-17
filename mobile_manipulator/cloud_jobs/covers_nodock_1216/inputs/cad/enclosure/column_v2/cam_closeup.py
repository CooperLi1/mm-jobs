"""Close-ups of the two camera U-notches with the black shrouds C2f / C2r (no panes): crown, C2s, shrouds, lift camera boards + brackets
(cad/lift/fab.py), wrap + C8a. Writes renders/cc_*.png: each opening straight on, at 45 deg and from below; section y 0."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ENC, 'a2_soft_pebble_less_human'))
import viz
import col, mesh as M
import fab as LF
OUT = os.path.join(HERE, 'renders')
C = dict(crown=(0.90, 0.893, 0.865), shroud=(0.10, 0.10, 0.11), pane=(0.12, 0.13, 0.15), cam=(0.20, 0.45, 0.25), brk=(0.76, 0.77, 0.79), grey=(0.80, 0.81, 0.81))

def shapes():
    out = [('crown', col.crown(), 'crown'), ('ring', col.cap_ring(), 'crown'), ('C2f', col.shroud('top'), 'shroud'), ('C2r', col.shroud('rear'), 'shroud'),
           ('C8a', col.front_panel(), 'grey'), ('wrap', col.wrap(), 'grey')]
    for w in ('top', 'rear'): out += [('cam_' + w, LF.cam_board(w), 'cam'), ('brk_' + w, LF.cam_bracket(w), 'brk')]
    out.append(('C2r-w', col.rear_plug(), 'crown'))
    return [(n, s.val() if hasattr(s, "val") else s, c) for n, s, c in out]

def parts(S, lo, hi):
    """Cut every solid with the box lo..hi BEFORE tessellating (a triangle-centroid crop leaves spikes from long thin triangles)."""
    import cadquery as cq
    box = cq.Solid.makeBox(*(hi - lo), pnt=cq.Vector(*lo))
    res = []
    for n, s, c in S:
        try:
            s = s.intersect(box)
        except Exception as e:
            print('cut failed', n, e, flush=True); continue
        if not s.Solids() and not s.Faces(): continue
        P, T = M.tess(s, 0.25)
        if len(T) == 0: continue
        if n.startswith('cam_'):                                     # board green; holder + lens (in front of the board face) black, as bought
            (o, xl, yl, zl), _ = col.lift_cam(n[4:]); w = (P[T].mean(1) - o) @ zl; fr = w > 1.7
            res.append(dict(name=n + '_lens', P=P, T=T[fr], color=(0.06, 0.06, 0.07), opacity=1.0)); T = T[~fr]
        res.append(dict(name=n, P=P, T=T, color=C[c], opacity=1.0))
    return res

def crop(items, lo, hi):
    out = []
    for it in items:
        P, T = it['P'], it['T']; c = P[T].mean(1); m = ((c > lo) & (c < hi)).all(1)
        if m.any():
            T2 = T[m]; u, inv = np.unique(T2, return_inverse=True); out.append(dict(it, P=P[u], T=inv.reshape(T2.shape)))
    return out

if __name__ == '__main__':
    S = shapes()
    F = (np.array([124 - 100, -100, 1280 - 100]), np.array([124 + 100, 100, 1280 + 100])); R = (np.array([-138 - 100, -100, 1300 - 100]), np.array([-138 + 100, 100, 1300 + 100]))   # true box cut (section box); same framing as before
    J = {'front_straight': (F, (1.0, 0.0, 0.0)), 'front_45': (F, (0.707, -0.707, 0.0)), 'front_below': (F, (0.5, 0.0, -0.866)),
         'rear_straight': (R, (-1.0, 0.0, 0.0)), 'rear_45': (R, (-0.707, -0.707, 0.0)), 'rear_below': (R, (-0.5, 0.0, -0.866))}
    for k in (sys.argv[1:] or list(J) + ['sec']):
        if k == 'sec':
            its = parts(S, np.array([-200.0, 0.0, 1200.0]), np.array([200.0, 200.0, 1400.0]))
            viz.shot(its, os.path.join(OUT, 'cc_sec.png'), (0, -1, 0.0001), (0, 0, 1), False, size=(1600, 800), ss=2, zoom=1.0, ground=False); print('cc_sec', flush=True); continue
        (lo, hi), d = J[k]
        viz.shot(parts(S, lo.astype(float), hi.astype(float)), os.path.join(OUT, f'cc_{k}.png'), d, (0, 0, 1), True, size=(1200, 1000), ss=2, zoom=2.0, ground=False, fov=18)
        print('cc_' + k, flush=True)
