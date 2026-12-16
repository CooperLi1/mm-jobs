"""2026-12-04 packaging O7 high exhaust field in the band front wall (g2.BAND_VENTS): exact free area, what is left of the band, what stands behind the field.
-> out/verify_vent.json.   <cqw venv>/bin/python verify_vent.py"""
import os, json, math, numpy as np, cadquery as cq
import g2 as G, sleeve2 as S, scene2 as SC
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def sh(a): return a.val().wrapped if hasattr(a, 'val') else a.wrapped
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a), sh(b)); d.Perform(); p, q = d.PointOnShape1(1), d.PointOnShape2(1)
    return [round(d.Value(), 3), [round(p.X(), 1), round(p.Y(), 1), round(p.Z(), 1)], [round(q.X(), 1), round(q.Y(), 1), round(q.Z(), 1)]]
def V(w):
    try: return round(sum(s.Volume() for s in w.solids().vals()), 2)
    except Exception: return 0.0
def bb(s): b = s.BoundingBox(); return [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
VN = G.BAND_VENTS; R = {}; t = G.X_FRONT - 387.0
ys = [VN['y0'] + VN['pitch'] * i for i in range(VN['n'])]; z_lo = min(r[0] for r in VN['rows']); z_hi = max(r[1] for r in VN['rows']); ymax = ys[-1] + VN['w'] / 2
bh = S.band_half(); G.BAND_VENTS['on'] = False; bh0 = S.band_half(); G.BAND_VENTS['on'] = True
dv = bh0.val().Volume() - bh.val().Volume(); PI_Z = -111.0
R['band_half'] = dict(valid=bh.val().isValid(), solids=len(bh.solids().vals()), vol=round(bh.val().Volume(), 1), vol_before=round(bh0.val().Volume(), 1), removed=round(dv, 2))
R['field'] = dict(face='band front wall, outer face x %.1f, wall %.1f thick (foaming TPU)' % (G.X_FRONT, t), slots=2 * VN['n'] * len(VN['rows']), columns=2 * VN['n'], rows=[list(r) for r in VN['rows']],
                  slot_w=VN['w'], slot_h=[r[1] - r[0] for r in VN['rows']], pitch=VN['pitch'], y_first=ys[0], y_last=ys[-1], y_extent=[-ymax, ymax], dz=[z_lo, z_hi],
                  free_area_cm2_exact=round(2 * dv / t / 100.0, 2), free_area_cm2_nominal=round(2 * VN['n'] * sum(r[1] - r[0] for r in VN['rows']) * VN['w'] / 100.0, 2),
                  per_row_cm2=[round(2 * VN['n'] * (r[1] - r[0]) * VN['w'] / 100.0, 2) for r in VN['rows']], wall_depth=t,
                  lowest_edge_above_PCB_plane=z_lo - PI_Z, centroid_above_PCB_plane=round((z_lo + z_hi) / 2 - PI_Z, 1), top_edge_above_PCB_plane=z_hi - PI_Z, open_ratio_of_field=round(2 * dv / t / (2 * ymax * (z_hi - z_lo)), 3))
R['left_solid'] = dict(rib=VN['pitch'] - VN['w'], bar_between_rows=VN['rows'][1][0] - VN['rows'][0][1], land_each_side_of_seam_y0=ys[0] - VN['w'] / 2, above_seam=round(z_lo - G.ZSEAM, 2), under_TI_ledge_dz14p5=14.5 - z_hi,
                       to_gusset_line_y115=round(115.0 - ymax, 2))
# TPU rib as a guard: fixed-fixed beam, point load mid-span, E of low-expansion foaming TPU is NOT published for the print setting [E]
b_ = VN['pitch'] - VN['w']; I = b_ * t ** 3 / 12.0
R['rib_push_mm_per_N'] = {('E%d' % E): {('L%.0f' % L): round(L ** 3 / (192.0 * E * I), 3) for L in (27.0, 57.0)} for E in (10, 30, 60)}
P = S.parts('B'); slab = S.box(387.0, 390.0, -ymax, ymax, z_lo, z_hi); zone = S.box(372.0, 387.0, -ymax, ymax, z_lo, z_hi)
R['sleeve_parts'] = {}
for nm, key, mat, w, ex in P:
    k = nm.split()[0]
    if k in ('BL', 'BR'): continue
    try: d = dist(slab, w)
    except Exception as e: d = [str(e)]
    if d[0] < 60: R['sleeve_parts'][k] = dict(dist_to_field_wall=d, vol_in_15mm_zone_behind=V(w.intersect(zone)))
bl = [w for nm, key, mat, w, ex in P if nm.startswith('BL')][0]
R['band_in_assembly'] = dict(valid=bl.val().isValid(), solids=len(bl.solids().vals()), vol=round(bl.val().Volume(), 1))
LP, LT, LMOV, LBAR = SC.lift(); Q = LP - [0, 0, LBAR]; idx = np.unique(LT[LMOV]); q = Q[idx]
m = (np.abs(q[:, 1]) < ymax + 2) & (q[:, 2] > z_lo - 4) & (q[:, 2] < z_hi + 3) & (q[:, 0] > 300)
R['lift_moving_mesh_vertices_behind_field'] = dict(n=int(m.sum()), max_x=(round(float(q[m][:, 0].max()), 1) if m.any() else None), gap_to_inner_face=(round(387.0 - float(q[m][:, 0].max()), 1) if m.any() else None), note='mesh vertices only, x > 300')
ep = os.path.join(G.CAD, '..', 'electrical', 'carriage', 'out', 'carriage_package.step'); R['electronics'] = dict(file=os.path.basename(ep))
try:
    el = cq.importers.importStep(ep); rows = []
    for s in el.solids().vals():
        b = s.BoundingBox()
        if b.xmax < 330 or b.ymin > ymax + 20 or b.ymax < -ymax - 20 or b.zmax < z_lo - 30: continue
        dd = dist(slab, cq.Workplane().add(s)); rows.append(dict(dist=dd[0], at=dd[2], bbox=bb(s), in_zone_mm3=V(cq.Workplane().add(s).intersect(zone))))
    rows.sort(key=lambda r: r['dist']); R['electronics'].update(n_solids=len(el.solids().vals()), n_near=len(rows), nearest=rows[:14])
except Exception as e: R['electronics']['error'] = str(e)
json.dump(R, open(os.path.join(G.HERE, 'out', 'verify_vent.json'), 'w'), indent=1)
print('VENT free %.2f cm2 exact, %d slots, band valid %s solids %d' % (R['field']['free_area_cm2_exact'], R['field']['slots'], R['band_half']['valid'], R['band_half']['solids']))
