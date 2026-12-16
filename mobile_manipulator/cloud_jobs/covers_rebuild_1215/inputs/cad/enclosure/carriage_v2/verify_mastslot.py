import sys, json, math, numpy as np
HERE='/Users/yl526/helpfulcad/mobile_manipulator/cad/enclosure/carriage_v2'
sys.path.insert(0, HERE)
import cadquery as cq, g2 as G, sleeve2 as S
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
box, cyl = S.box, S.cyl
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.val().wrapped, b.val().wrapped); d.Perform(); p = d.PointOnShape1(1); q = d.PointOnShape2(1)
    return round(d.Value(), 3), (round(p.X(),1), round(p.Y(),1), round(p.Z(),1)), (round(q.X(),1), round(q.Y(),1), round(q.Z(),1))
V = lambda w: round(w.val().Volume(), 2)
R = {}
kit = S.camera_kit(); ti = S.T_inner(); ti0 = S.T_inner(stereo=False); mast = kit['mast']
R['BEND_LOG_failed'] = [b for b in S.BEND_LOG if 'FAILED' in str(b[2])]
R['TI'] = dict(valid=ti.val().isValid(), solids=len(ti.solids().vals()), vol=V(ti), mass_kg=round(V(ti)/1e6*1.19,3), vol_nostereo=V(ti0), solids_nostereo=len(ti0.solids().vals()))
R['overlap_TI_kit_mm3'] = {k: V(ti.intersect(w)) if ti.intersect(w).vals() and ti.intersect(w).solids().vals() else 0.0 for k, w in kit.items()}
R['dist_TI_kit'] = {k: dist(ti, w) for k, w in kit.items()}
R['overlap_usb_mast'] = V(kit['usb'].intersect(mast)) if kit['usb'].intersect(mast).solids().vals() else 0.0
R['dist_usb_mast'] = dist(kit['usb'], mast)
# hardware bodies: M8x16 ISO 4762 heads (dk 13, k 8) + DIN 125-A M8 washer (16 x 1.6) on the feet; web M8 heads behind the web
f = G.MAST['foot']; hw = None
for s_ in (1, -1):
    b_ = cyl(f['m8'][0], s_*f['m8'][1], 8.0, G.MAST['t'], G.MAST['t']+1.6).union(cyl(f['m8'][0], s_*f['m8'][1], 6.5, G.MAST['t']+1.6, G.MAST['t']+1.6+8.0))
    hw = b_ if hw is None else hw.union(b_)
    xw0 = G.MAST['web_x1'] - G.MAST['t']
    hw = hw.union(cq.Workplane('YZ', origin=(xw0 - 8.0, 0, 0)).center(s_*30.0, -20.0).circle(6.5).extrude(8.0))
R['dist_TI_M8_heads'] = dist(ti, hw); R['dist_usb_M8_heads'] = dist(kit['usb'], hw); R['M8_head_top_dz'] = G.MAST['t']+9.6; R['TI_underside_dz'] = G.ZT-3
# straight USB-C overmold 11 x 6.5 through the notch (two orientations: wide along y)
om = box(G.MAST['x'][0]-0.3-6.5, G.MAST['x'][0]-0.3, -5.5, 5.5, 5, 35)
R['dist_TI_overmold_11x6.5_in_notch'] = dist(ti, om); R['overlap_overmold_TI'] = V(ti.intersect(om)) if ti.intersect(om).solids().vals() else 0.0
# assembly sweep: TI straight up over the mast (bracket / camera OFF, lead in place), dz 0..440, 5 mm steps; and tilted about y at the last 40 mm
sw = []; 
for dz in list(np.arange(0, 445, 5.0)):
    t_ = ti.translate((0, 0, float(dz))); sw.append((float(dz), dist(t_, mast)[0], dist(t_, kit['usb'])[0]))
R['sweep_TI_up_min_dist_mast'] = min(s[1] for s in sw); R['sweep_TI_up_min_dist_usb'] = min(s[2] for s in sw)
R['sweep_TI_up_first5'] = sw[:5]; R['sweep_last'] = sw[-3:]
tl = {}
for ang in (3.0, 5.0, 8.0):
    for dz in (0.0, 60.0, 400.0):
        t2 = ti.rotate((390.0, 0, G.ZT), (390.0, 1, G.ZT), -ang).translate((0, 0, dz))
        tl[f'{ang}deg_dz{dz}'] = (dist(t2, mast)[0], dist(t2, kit['usb'])[0])
R['sweep_TI_tilted_rear_up_about_front_edge'] = tl
# with the module ON the TI cannot pass (expected: bracket off first)
t_ = ti.translate((0, 0, 420.0)); R['TI_at_dz420_overlap_bracket'] = V(t_.intersect(kit['bracket'])) if t_.intersect(kit['bracket']).solids().vals() else 0.0
# acrylic rules: webs / radii
g0 = cyl(251.0, 50.0, 8.0, 0, 40); mo = S.mast_opening(0, 40)
R['web_mast_opening_to_G0'] = dist(mo, g0)[0]
R['web_mast_opening_to_TI_screw_hole'] = dist(mo, cyl(160.0, 104.0, 2.25, 0, 40))[0]
R['web_mast_opening_to_MD_notch'] = dist(mo, box(206.0, 297.3, 109.7, 141.0, 0, 40))[0]
pads = box(305.0, 335.0, 25.0, 55.0, 0.0, G.ZT - 3); R['mast_opening_to_TP_pad'] = dist(mo, pads)[0]
# radii of the vertical cylindrical faces of the opening (acrylic inside corners = concave on TI)
rad = {}
sec = ti.faces('>Z').val()
for e in sec.Edges():
    if e.geomType() == 'CIRCLE':
        c = e.Center(); bb = e.BoundingBox()
        if 240 < bb.xmin and bb.xmax < 300 and abs(bb.ymin) < 40 and abs(bb.ymax) < 40: rad[f'({bb.center.x:.1f},{bb.center.y:.1f})'] = round(e.radius(), 3)
R['opening_arc_radii'] = rad
bbm = mo.val().BoundingBox(); R['opening_bbox'] = [round(v, 3) for v in (bbm.xmin, bbm.xmax, bbm.ymin, bbm.ymax)]
R['opening_area_mm2'] = round(mo.val().Volume() / 40.0, 1); R['old_hole_area_mm2'] = 41.175 * 70
# tongue: 20 N finger push at the tip
mt = S.mast_opening(0, 40, tongue=True); tiT = S.T_inner(stereo=False).cut(mt)
R['tongue_variant_NOT_adopted'] = dict(dist_mast=dist(tiT, mast)[0], lift_min_dist_usb=min(dist(tiT.translate((0, 0, float(z))), kit['usb'])[0] for z in (0, 40, 48, 60, 100)))
json.dump(R, open(HERE + '/out/verify_mastslot.json', 'w'), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
# reference outline for the porter / cart: TI top face as DXF, and the parts as a small STEP
cq.exporters.exportDXF(ti.faces('>Z').workplane().add(ti.faces('>Z')).section() if False else cq.Workplane('XY').add(ti.section(G.ZT - 1.5) if hasattr(ti, 'section') else ti), HERE + '/out/TI_deck_mastslot.dxf') if False else None
a = cq.Assembly(); a.add(ti, name='TI'); 
for k, w in kit.items(): a.add(w, name='KIT_' + k)
a.save(HERE + '/out/mastslot_local.step')
cq.exporters.export(ti, HERE + '/out/TI_mastslot.step'); cq.exporters.export(ti0, HERE + '/out/TI_nostereo.step')
