"""Native-Onshape recipe numbers for C2f / C2r (robot frame mm): camera frame, keep-out pyramid (apex + 4 corner rays + its quad on the face plane),
holder box, barrel, plate holes, the fill boxes, final volume / bbox. Writes out/shroud_recipe.json and prints it."""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col
R = {}
S = col.SHROUD; v = col.L.VCAM_BOARD
for which, tag in (('top', 'C2f'), ('rear', 'C2r')):
    (o, xl, yl, zl), corners = col.lift_cam(which); c = col.L.CAMS[which]
    wl = v['t'] + v['holder'][2] + v['lens'][1]
    (ah, av), g_ = col.view_angles(which, 'own'); th, tv = math.tan(ah), math.tan(av)      # 2026-11-30: VIEW volume ('own'), see col.VIEW
    apex = col.view_frame(which)[0] - g_ / math.sin(min(ah, av)) * zl
    dirs = [zl + sv * th * xl + su * tv * yl for sv, su in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    xface = col.CX1 - S['rec'] if which == 'top' else (col.CAM_R['lens'][0] - col.POD['gap'] - col.POD['t'] + S['rec'])
    quad = [apex + d * (xface - apex[0]) / d[0] for d in dirs]
    P = lambda u, vv, w: o + u * xl + vv * yl + w * zl
    r = R[tag] = dict(
        cam_frame=dict(origin_board_back_centre=o.round(3).tolist(), xl_image_horizontal=xl.round(4).tolist(), yl_image_up=yl.round(4).tolist(), zl_view_axis=zl.round(4).tolist()),
        plate_plane=dict(origin=(o + 1.6 * zl).round(3).tolist(), normal=zl.round(4).tolist(), note='board FRONT face; the fill is cut to the zl side of this plane (everything behind it removed)'),
        m2_holes=[dict(at=P(u, vv, 1.6).round(2).tolist(), d=S['m2'], bore_d=S['bore'], bore_from_w=1.6 + S['plate'], bore_axis=zl.round(4).tolist()) for u, vv in corners],
        relief=dict(note='0.8 deep pocket in the plate back face, 36 x 36 centred on the board, minus 9 x 9 pads at the 4 corners (centres u, v = +-15.5)'),
        keepout_pyramid=dict(apex=apex.round(3).tolist(), half_angles_deg=[round(math.degrees(ah), 3), round(math.degrees(av), 3)], basis=f"{col.VIEW[which]['basis']}: H {col.VIEW[which]['H']:.2f} x V {col.VIEW[which]['V']:.2f} + 5 + 0.5 deg; apex = pupil (lens front - 2) moved back {g_:.1f}/sin(min half angle)",
                             corner_ray_dirs=[(d / np.linalg.norm(d)).round(5).tolist() for d in dirs],
                             quad_on_face_plane_x=round(float(xface), 2), quad=[q.round(2).tolist() for q in quad],
                             onshape='loft (ruled) from a 0.1 mm square at the apex (or the apex point) to the quad, extended 60 past the face; or loft quad_A (plane x = face) to the apex'),
        holder_box=dict(centre_start=P(0, 0, v['t'] - 0.5).round(3).tolist(), axis=zl.round(4).tolist(), size=[S['hole'], S['hole']], length=v['holder'][2] + 1.0, sides_along=[xl.round(4).tolist(), yl.round(4).tolist()]),
        barrel=dict(start=P(0, 0, v['t'] + v['holder'][2] - 0.5).round(3).tolist(), axis=zl.round(4).tolist(), d=v['lens'][0] + 1.0, length=v['lens'][1] + 2.0))
    sh = col.shroud(which).val(); bb = sh.BoundingBox()
    r['final'] = dict(valid=sh.isValid(), solids=len(sh.Solids()), volume_cm3=round(sh.Volume() / 1e3, 2), bbox=[round(a, 2) for a in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
pg = col.rear_plug().val(); bb = pg.BoundingBox()
R['C2r-w'] = dict(note='white PETG slot plug (AMS 2nd colour of C2r): box x CX0+0.4 .. rear_x1, y +-25.6, z CZ0 .. pod_z0  U  lip x X0+T_WRAP+0.4 .. rear_x1, y +-25.6, z WZ1-6 .. CZ0',
                  boxes=[[-117.6, -98.4, -25.6, 25.6, 1252.0, 1298.0], [-104.6, -98.4, -25.6, 25.6, 1243.5, 1252.0]],
                  final=dict(valid=pg.isValid(), solids=len(pg.Solids()), volume_cm3=round(pg.Volume() / 1e3, 2), bbox=[round(a, 2) for a in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]))
json.dump(R, open(os.path.join(HERE, 'out', 'shroud_recipe.json'), 'w'), indent=1)
print(json.dumps(R, indent=1))
