"""Deck / band corner check: no acrylic corner may stick out past the band. For every vertex of every sheet part's top face:
  - plan margin = how far inside the band's top-strip inner edge (shadow-line edge) it is (must be >= the 2 mm shadow line);
  - the band there must be at full height (top within 0.5 of the deck top), i.e. the sheet is never above a dipped or missing band;
vertices on the well / dock edges (|y| <= dock edge, x >= well rear) are reported separately (they sit on the dock walls, not on the band).
Also compares the plan corner radii (deck edge vs band top-strip edge) at the 8 corners. -> out/corner_check.json"""
import os, json, math
import numpy as np
import mesh as M, enc_params as EP
from scipy.spatial import cKDTree
E = EP.E; HERE = os.path.dirname(os.path.abspath(__file__))
def seg_dist(P, poly):
    a = poly; b = np.roll(poly, -1, 0); d = np.full(len(P), np.inf)
    for p0, p1 in zip(a, b):
        v = p1 - p0; t = np.clip(((P - p0) @ v) / (v @ v), 0, 1); q = p0 + t[:, None] * v; d = np.minimum(d, np.linalg.norm(P - q, axis=1))
    return d
def main():
    Ee = M.enc(); O_GAP = E['t'] - E['roll_R'] - E['flange_w']
    a, b = EP.A_IN + O_GAP, EP.B_IN + O_GAP; c = a + b - (E['diag_in'] + O_GAP) * math.sqrt(2)
    strip = EP.rpoly(EP.octagon(a, b, c), E['r_in'] + O_GAP, 24)
    band = np.vstack([M.samples(e['P'].astype(float), e['T'], 3.0, box=([-500, -500, 270], [500, 500, 300])) for e in Ee if e['key'] == 'band']); tree = cKDTree(band[:, :2])   # surface samples (a long flat strip has vertices only at its ends)
    out = {}; worst = 99.0; bad = []
    for e in Ee:
        if e['key'] != 'deck': continue
        P = e['P'].astype(float); top = P[np.abs(P[:, 2] - P[:, 2].max()) < 0.01][:, :2]
        top = np.unique(np.round(top, 2), axis=0)
        well = (np.abs(top[:, 1]) <= E['dock_hy'] + E['shadow'] + 0.5) & (top[:, 0] >= E['well_x0'] - 1)
        rr = top[~well]
        if not len(rr): continue
        inside = np.array([abs(x) < a and abs(y) < b and abs(x) + abs(y) < a + b - c for x, y in rr])
        d = seg_dist(rr, strip) * np.where(inside, 1, -1)
        # band height beside each sheet vertex (band points within 40 mm in plan)
        hz = []
        for p in rr:
            idx = tree.query_ball_point(p, 40.0); hz.append(band[idx, 2].max() if idx else -1)
        hz = np.array(hz); edge = d < 10.0; low = edge & (hz < E['top_z'] - 0.5)
        out[e['name']] = dict(n=int(len(rr)), outer_edge_vertices=int(edge.sum()), band_top_min_at_edge=round(float(hz[edge].min()), 2) if edge.any() else None, min_margin_mm=round(float(d.min()), 2), vertices_over_low_band=int(low.sum()), well_edge_vertices=int(well.sum()))
        worst = min(worst, float(d.min()))
        if (d < E['deck_gap'] - 0.02).any() or low.any(): bad.append(e['name'])   # 2026-12-02: zero-gap deck edge (was the 2 mm shadow)
    radii = dict(band_strip_edge=E['r_in'] + O_GAP, deck_edge=E['r_in'] + O_GAP - E['deck_gap'], band_outer=E['r_in'] + E['t'])
    res = dict(parts=out, worst_margin_mm=round(worst, 2), parts_overhanging=bad, corner_radii_mm=radii,
               verdict='OK: every sheet corner is tucked inside the band top strip, over a full-height band' if not bad else 'FAIL')
    json.dump(res, open(os.path.join(HERE, 'out', 'corner_check.json'), 'w'), indent=1); print(json.dumps(res, indent=1))
if __name__ == '__main__': main()
