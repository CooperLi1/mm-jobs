"""Shaded renders of the lift module (VTK offscreen through the cadquery-workshop render backend).
python render_lift.py            -> renders/*.png"""
import math
import os
import sys

import numpy as np

import params_lift as P
import lib
import assembly as A
from cqw import render as R


ISOLATE = {'gus_keeper': ('gusset_L', 'gusset_nut_keeper_L', 'carriage_plate', 'hw_carriage')}   # view name -> part-name prefixes drawn alone


def scene(parts, tol=0.15):
    items = []
    for p in parts:
        Pn, T, cut = R._tris(p.shape, tol, None)
        col = np.tile(np.array(p.color), (len(T), 1))
        edges = [] if p.name in ('drag_chain',) or p.name.startswith('hw_') else R._edges(p.shape, tol)
        items.append((Pn, T, col, edges))
    return items


def vtk_scene(items, size):
    """Same scene as cqw.render._vtk_scene, with the cell array built through VTK 9 SetData(offsets, connectivity); real z-buffered VTK, no PIL fallback."""
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for Pn, T, colors, E in items:
        pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(Pn.astype(np.float64), deep=True))
        cells = vtk.vtkCellArray()                                      # rev 5.2p: VTK 9 SetData(offsets, connectivity) (SetCells is deprecated in 9.6)
        off = numpy_to_vtkIdTypeArray(np.arange(0, 3 * len(T) + 1, 3, dtype=np.int64), deep=True)
        con = numpy_to_vtkIdTypeArray(np.asarray(T, dtype=np.int64).ravel(), deep=True)
        cells.SetData(off, con)
        assert cells.GetNumberOfCells() == len(T), 'vtkCellArray build failed'
        pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
        col = numpy_to_vtk((np.asarray(colors) * 255).astype(np.uint8), deep=True); col.SetName('c'); pd.GetCellData().SetScalars(col)
        nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.ComputeCellNormalsOn(); nf.SplittingOn(); nf.SetFeatureAngle(30)
        m = vtk.vtkPolyDataMapper(); m.SetInputConnection(nf.GetOutputPort()); m.SetScalarModeToUseCellData()
        m.SetResolveCoincidentTopologyToPolygonOffset(); m.SetRelativeCoincidentTopologyPolygonOffsetParameters(1, 1)
        a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetAmbient(0.4); a.GetProperty().SetDiffuse(0.65); ren.AddActor(a)
        if E:
            lp = vtk.vtkPoints(); la = vtk.vtkCellArray(); k = 0
            lp.SetData(numpy_to_vtk(np.concatenate(E).astype(np.float64), deep=True))
            for e in E:
                la.InsertNextCell(len(e))
                for i in range(len(e)):
                    la.InsertCellPoint(k + i)
                k += len(e)
            lpd = vtk.vtkPolyData(); lpd.SetPoints(lp); lpd.SetLines(la)
            lm = vtk.vtkPolyDataMapper(); lm.SetInputData(lpd)
            la_ = vtk.vtkActor(); la_.SetMapper(lm); la_.GetProperty().SetColor(0.1, 0.1, 0.12); la_.GetProperty().SetLineWidth(1.2)
            la_.GetProperty().LightingOff(); ren.AddActor(la_)
    with R._quiet_fd2():
        w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(*size); w.SetMultiSamples(4)
    return vtk, ren, w


def shot(vt, path, direction, up=(0, 0, 1), focus=None, scale=None):
    vtk, ren, w = vt
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOn()
    d = R._norm(direction)
    cam.SetFocalPoint(0, 0, 0); cam.SetPosition(*d); cam.SetViewUp(*up)
    ren.ResetCamera()
    if focus is not None:
        f = np.array(focus, float); dist = 4000.0
        cam.SetFocalPoint(*f); cam.SetPosition(*(f + d * dist)); cam.SetParallelScale(scale)
    else:
        cam.Zoom(1.08)
    ren.ResetCameraClippingRange()
    light = vtk.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(0.3, 0.6, 1); ren.RemoveAllLights(); ren.AddLight(light)
    with R._quiet_fd2():
        w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f.GetOutputPort()); wr.Write()


def main():
    out = os.path.join(P.HERE, 'renders'); os.makedirs(out, exist_ok=True)
    R.ANG = 0.2
    zmid = P.Z_MIN + P.STROKE / 2
    zb = P.Z_BK; bx = P.CROSSBAR_X
    jobs_by_z = {
        zmid: [('iso', (1, -0.8, 0.5), None, None, (1000, 1300)), ('front', (1, 0, 0), None, None, (900, 1300)),
               ('side', (0, -1, 0), None, None, (1000, 1300)), ('back_iso', (-1, 0.8, 0.5), None, None, (900, 1300)),
               ('top', (0, 0, 1), None, None, (1000, 800)),
               ('gusset_closeup', (0.25, -1, 0.15), (bx - 130, -200, zmid - 100), 200, (1300, 850)),
               ('gusset_iso', (0.8, -1, 0.45), (bx - 130, -60, zmid - 90), 270, (1200, 900)),
               ('seat_two_piece', (0.9, -1, -0.35), (bx, -165, zmid - 55), 115, (1100, 850)),
               ('carriage_back', (-1, 0.7, 0.35), (20, 0, zmid - 90), 250, (1100, 850)),
               ('chain_end_moving', (-0.7, 1, 0.45), (P.CHAIN_X, P.CHAIN_MOV_Y, zmid + P.CHAIN_MOV_DZ + 25), 85, (1100, 900)),
               ('chain_end_fixed', (-1, 0.45, 0.4), (P.CHAIN_X, P.CHAIN_FIX_Y - 30, P.CHAIN_FIX_Z + 30), 95, (1100, 900)),
               ('back_chain', (-1, 0.3, 0.25), (-40, 20, zmid - 150), 430, (900, 1100)),
               ('conn_bracket_m8', (-0.75, 0.2, -0.6), (262, 88, zmid - 28), 80, (1100, 900))],      # rev 5.2q: bar connector bracket, M8 flange screw from below
        P.Z_MIN: [('foot', (1, -0.9, 0.5), (30, 0, 130), 210, (1100, 900)),
                  ('foot_behind', (-1, 0.7, 0.5), (-30, 30, 130), 210, (1100, 900)),
                  ('motor_mount', (0.9, -1, 0.35), (40, P.SCREW_Y, zb - 30), 170, (1100, 900)),
                  ('bottom_of_travel', (1, -0.7, 0.4), (bx - 170, 0, P.Z_MIN - 120), 400, (1100, 900)),
                  ('camera_top', (1.0, 0.85, 0.45), (78, 4, 1312), 48, (1100, 900)),      # rev 5.1c (carriage down): from the +Y (open) side: open corner, JST plug + lead stub
                  ('camera_rear', (-1.0, -0.85, 0.45), (-100, -4, 1312), 48, (1100, 900)),
                  ('cam_brackets_side', (0.15, 1.0, 0.3), (-12, 0, 1305), 105, (1300, 850)),      # rev 5.2g: one part twice, windows
                  ('cam_window_back', (-0.55, 0.45, 1.0), (60, 0, 1300), 55, (1100, 900)),
                  ('drawwire_closeup', (-1.0, 0.35, 0.35), (-14, 15, 115), 75, (1100, 900)),      # rev 5.2g: sensor from listing drawing, raised .187 shelf
                  ('drawwire_under', (-1.0, 0.25, -0.3), (-14, 25, 80), 55, (1100, 900)),
                  ('bk12_shim', (0.45, 0.3, 1.0), (5, -56, 320), 32, (1100, 900)),
                  ('tie_holders', (-1.0, 0.35, 0.25), (-42, 60, 715), 300, (900, 1300)),      # rev 5.3c: 4 zip-tie holders on the +Y upright BACK face
                  ('tie_holder_back', (-1.0, -0.25, 0.3), (-42, 55, 592), 34, (1100, 900)),     # rev 5.3c: d6 hole, tie, bundle (from behind)
                  ('tie_holder_inside', (0.45, -1.0, 0.35), (-38, 45, 592), 34, (1100, 900)),   # rev 5.3c: from inside the column
                  ('coax_saddles', (-0.6, 1.0, 0.35), (-48, 104, 1251), 42, (1100, 900)),
                  ('switch_mount_lo', (-1.0, -0.55, 0.35), (-52, -72, 305), 45, (1100, 900)),
                  ('slider_bar_end', (0.5, -1.0, 0.9), (300, -300, P.Z_MIN - 10), 50, (1100, 900)),
                  ('usb_window', (-1.0, 0.45, 0.35), (250, 82, P.Z_MIN - 20), 42, (1100, 900)),      # rev 5.2u: USB-A receptacle (C456015) + XT30 window, +Y bracket, carriage side
                  ('motor_bracket_tnuts', (-1.0, -0.45, 0.25), (-46, -80, 224), 60, (1100, 900)),      # rev 5.2q: 2 x M8 into 40-3915 (Y-slot kept)
                  ('chain_adapter_tnuts', (-1.0, -0.6, 0.3), (-50, -70, P.CHAIN_FIX_Z + 10), 75, (1100, 900))],   # rev 5.2q: round d8.5, M8
        P.Z_MAX: [('top_end', (1, -0.8, 0.4), (60, 0, P.Z_MAX - 20), 330, (1100, 900)),
                  ('top_of_travel_iso', (1, -0.8, 0.5), None, None, (900, 1300)),
                  ('estop_closeup', (-1.0, 0.75, 0.55), (-95, 80, 1200), 75, (1100, 900)),          # rev 5.1c: rear e-stop, carriage at the top
                  ('estop_robot_rear', (-1.0, 0.18, 0.12), None, None, (900, 1300)),
                  ('top_stop', (0.75, 0.9, -0.45), (76, 8, 1196), 34, (1100, 900)),                # rev 5.2x: screwed stop block + pad, carriage at the top
                  ('drawwire_top', (-0.55, 1.0, 0.7), (5, 45, 1240), 70, (1100, 900)),              # rev 5.2x: sensor + C bracket on the cap
                  ('drawwire_clamp_top', (-0.7, 0.9, 0.35), (25, 45, P.Z_MAX - 140), 70, (1100, 900)),
                  ('coax_saddles_x', (0.8, 1.0, 0.45), (-44, 104, 1251), 42, (1100, 900)),          # rev 5.2x: screwed saddles from the screw side
                  ('gus_keeper', (0.25, -1.0, 0.2), (128, 110, P.Z_MAX - 110), 130, (1100, 900)),      # rev 5.3e-5: was from below, hidden behind the carriage electronics; now ISOLATEd, from inside the channel
                  #      # rev 5.2x: +Y keeper from below inside the channel
                  ('gus_keeper_lip', (0.6, 1.0, 0.55), (130, 122, P.Z_MAX - 18), 45, (1100, 900)),      # rev 5.3e-b: +Y keeper lips over the flange + gusset top edge, from outside above
                  ('drawwire_guide_hole', (0.35, 0.55, -1.0), (16, 47, P.TOP_Z - 8), 30, (1100, 900))],      # rev 5.3c: d13.5 tube in the d17.5 foot + cap hole, from below
        P.ZC_STOP_HI: [('top_stop_contact', (0.6, 1.0, -0.25), (74, 8, P.CAP_Z0 - P.BF_L - P.BUMPER_T), 30, (1100, 900)),   # rev 5.3c: plate top edge ON the printed block (solid)
                       ('top_stop_nuts', (0.35, 0.6, 1.0), (81, 8, P.TOP_Z + 3), 28, (1100, 900))],                       # rev 5.3c: DIN 985 on the cap top
        P.ZC_STOP_LO: [('bottom_stop_contact', (0.7, -1.0, 0.3), (72, P.SCREW_Y, P.Z_BK + P.BK_COLLAR_FACE), 40, (1100, 900))],   # rev 5.3c: notch edge ON the BK12 face (metal, no pad)
    }
    only = set(sys.argv[1:])
    for zc, jobs in jobs_by_z.items():
        jobs = [j for j in jobs if not only or j[0] in only]
        if not jobs:
            continue
        parts = A.build(zc)
        parts.append(A.Part('REF_plate', A.reference_base(), 'ref', (0.6, 0.63, 0.68), 0))      # base plate patch with the requested cut-out (reference)
        items_g = scene(parts)
        by_size = {}
        for j in jobs:
            by_size.setdefault(j[4], []).append(j)
        for size, js in by_size.items():
            vt = vtk_scene(items_g, size)
            for name, d, focus, scale, _ in js:
                p = os.path.join(out, f'{name}.png')
                if name in ISOLATE:      # rev 5.3e-5: draw only the named parts, so nothing stands between the camera and the subject
                    sub = scene([q for q in parts if q.name.startswith(ISOLATE[name])])
                    shot(vtk_scene(sub, size), p, d, focus=focus, scale=scale)
                else:
                    shot(vt, p, d, focus=focus, scale=scale)
                print('wrote', p, flush=True)


def tof_cone_shot():
    """The 15 deg ROI cone (green, to the target tray) and the full 27 deg cone (red, transparent look via a wire-thin shell) at the top of travel."""
    import fab as F
    from PIL import Image, ImageDraw
    out = os.path.join(P.HERE, 'renders')
    frames = []
    for zc, tag in ((P.Z_MIN, 'bottom'), (P.Z_MAX, 'top')):
        hide = ('tof_target_pan',) if False else ()
        parts = [p for p in A.build(zc, chain_links=False) if p.name not in hide and not p.name.startswith('hw_')]
        parts.append(A.Part('REF_plate', A.reference_base(), 'ref', (0.6, 0.63, 0.68), 0))
        parts.append(A.Part('cone15', F.tof_cone(zc - 0.5), 'ref', (0.2, 0.85, 0.3), 0))
        for nm, d in (('side', (0, -1, 0)), ('front', (1, 0, 0))):
            sel = [p for p in parts if not (nm == 'side' and (p.name.endswith('_R') and p.name.startswith(('gusset', 'seat_plate', 'foot_bracket')) or p.name == 'tof_target_pan' and False))]
            if nm == 'side':                                         # cut-away: drop the -Y gusset / seat plate so the cone is visible from -Y
                sel = [p for p in sel if p.name not in ('gusset_R', 'seat_plate_R', 'bar_conn_bracket_R')]
            else:
                sel = [p for p in sel if p.name not in ('crossbar_4080', 'bar_conn_bracket_R', 'bar_conn_bracket_L')]
            vt = vtk_scene(scene(sel), (700, 900))
            pth = os.path.join(out, f'_tof_{tag}_{nm}.png')
            shot(vt, pth, d, focus=(P.TOF_XY[0] - (90 if nm == 'side' else 0), 0, (P.TOF_Z + zc + P.TOF_PAN['dz']) / 2 + 40), scale=(zc + P.TOF_PAN['dz'] - P.TOF_Z) / 2 + 190)
            im = Image.open(pth).convert('RGB'); ImageDraw.Draw(im).text((10, 8), f'ToF 15 deg ROI cone, carriage at the {tag} (bar top z {zc:.0f}), {nm} view', fill=(0, 0, 0)); frames.append(im); os.remove(pth)
    W = sum(f.width for f in frames); strip = Image.new('RGB', (W, frames[0].height), 'white'); x = 0
    for f in frames: strip.paste(f, (x, 0)); x += f.width
    strip.save(os.path.join(out, 'tof_cone.png')); print('wrote tof_cone.png', flush=True)


def switch_shots():
    """Each limit switch seen from behind (-X) at three carriage positions: 3 mm before first contact, at the trip point, at bumper contact (hard stop)."""
    import limit as L
    from PIL import Image, ImageDraw
    out = os.path.join(P.HERE, 'renders')
    show = ('gusset_R', 'striker', 'upright_4080_R', 'carriage_plate', 'bk12', 'bf12', 'bumper_lo', 'bumper_hi', 'top_cap_plate', 'support_plate_bk')
    for nm in ('lo', 'hi'):
        r = L.report(nm); sgn = L.SWITCHES[nm]['sd']
        zh = L.SWITCHES[nm]['z_hole']
        frames = []
        for tag, zc in (('1_before_contact', r['zc_contact'] + sgn * 3.0), ('2_trip', r['zc_trip']), ('3_hard_stop_bumper', r['zc_stop'])):
            parts = A.build(zc, chain_links=False)
            sel = []
            for p in parts:
                if p.name in show or p.name in (f'limit_switch_{nm}', f'switch_lever_{nm}', f'switch_mount_{nm}'):
                    q = A.Part(p.name, p.shape, p.kind, p.color, 0)
                    if p.name.startswith('limit_switch'): q.color = (0.25, 0.27, 0.3)
                    if p.name.startswith('switch_lever'): q.color = (0.8, 0.1, 0.1)
                    sel.append(q)
            vt = vtk_scene(scene(sel), (560, 520))
            path = os.path.join(out, f'_switch_{nm}_{tag}.png')
            shot(vt, path, (-1, -0.25, 0.12 * sgn), focus=(P.SW_X_MID, P.SW_Y_ROLLER + 8.0, zh + sgn * 22.0), scale=48.0)
            im = Image.open(path).convert('RGB'); d = ImageDraw.Draw(im)
            d.text((10, 8), f'{nm.upper()} switch  {tag[2:].replace("_", " ")}', fill=(0, 0, 0))
            d.text((10, 24), f'carriage bar-top z = {zc:.1f}  ({abs(zc - r["zc_stop"]):.1f} mm from the bumper)', fill=(0, 0, 0))
            frames.append(im); os.remove(path)
        W = sum(f.width for f in frames); strip = Image.new('RGB', (W, frames[0].height), 'white'); x = 0
        for f in frames: strip.paste(f, (x, 0)); x += f.width
        strip.save(os.path.join(out, f'switch_{nm}_sequence.png')); print('wrote', f'switch_{nm}_sequence.png', flush=True)


def crossbar_concept():
    """Concept only (CROSSBAR_STUDY.md option d): the 4080 replaced by a solid 6061 .750 plate bar with vendor-tapped M8 holes, on the present seats."""
    import fab as F
    from lib import box, cyl
    zc = P.Z_MIN + P.STROKE / 2; out = os.path.join(P.HERE, 'renders'); t = 19.05
    parts = [p for p in A.build(zc, chain_links=False) if p.name not in ('crossbar_4080', 'bar_conn_bracket_R', 'bar_conn_bracket_L', 'hw_carriage_tnuts')]
    z0 = zc - P.BAR_H
    bar = box(P.BAR_X0, P.BAR_X0 + P.BAR_W, -P.CROSSBAR_L / 2, P.CROSSBAR_L / 2, z0, z0 + t)
    holes = [(x, y) for x, y in F.B.bar_hole_xy()]
    arm = [(P.J1_X + dx, sy * (P.J1_Y + dy)) for sy in (-1, 1) for dx, dy in ((0, -68), (0, -30), (40, -55), (40, 55), (0, 55))]
    for x, y in holes + arm:
        bar = bar.cut(cyl((x, y, z0 - 1), 'Z', 6.8, t + 2))
    parts.append(A.Part('plate_bar', bar, 'fab', (0.55, 0.65, 0.85), 0, True))
    heads = [cyl((x, y, z0 + t), 'Z', 13.0, 8.0) for x, y in arm]
    parts.append(A.Part('arm_m8', lib.comp(heads), 'hw', (0.85, 0.15, 0.1), 0, True))
    vt = vtk_scene(scene(parts), (1300, 850))
    shot(vt, os.path.join(out, 'crossbar_plate_concept.png'), (0.8, -1, 0.5), focus=(P.CROSSBAR_X - 60, -150, zc - 60), scale=230)
    print('wrote crossbar_plate_concept.png', flush=True)


def drawwire_shot():
    """rev 5.1c: draw-wire sensor + wire + carriage clamp, seen from -Y with the -Y upright / rail / foot / gusset / seat hidden."""
    out = os.path.join(P.HERE, 'renders'); R.ANG = 0.2
    hide = ('upright_4080_R', 'rail_hgr15_R', 'foot_bracket_R', 'end_angle_front_R', 'end_angle_rear_R', 'gusset_R', 'seat_plate_R', 'support_plate_bk',
            'limit_switch_lo', 'switch_lever_lo', 'switch_mount_lo', 'limit_switch_hi', 'switch_lever_hi', 'switch_mount_hi', 'striker', 'motor_bracket', 'motor_nema24', 'coupler', 'bk12',
            'carriage_plate', 'hw_fixed_heads', 'hw_fixed_shanks', 'hw_fixed_tnuts', 'drag_chain', 'chain_fix_adapter', 'block_hgh15ca_0', 'block_hgh15ca_1', 'rear_guard')
    for zc, tag, f, sc in ((P.Z_MIN, 'drawwire_mount', (0, 30, 170), 120), (P.Z_MIN + 300, 'drawwire_clamp', (25, 35, P.Z_MIN + 300 - 140), 70)):
        parts = [p for p in A.build(zc, chain_links=False) if p.name not in hide]
        parts.append(A.Part('REF_plate', A.reference_base(), 'ref', (0.6, 0.63, 0.68), 0))
        vt = vtk_scene(scene(parts), (1100, 900))
        shot(vt, os.path.join(out, f'{tag}.png'), (0.35, -1.0, 0.45), focus=f, scale=sc); print('wrote', tag, flush=True)


def detail_shots():
    """rev 5.3c: close-ups with only the parts that matter (the full scene hides these contacts behind the crossbar / uprights)."""
    out = os.path.join(P.HERE, 'renders')
    sx, sy = P.SCREW_X, P.SCREW_Y
    jobs = [('stop_bottom_detail', P.ZC_STOP_LO, ('carriage_plate', 'bk12', 'support_plate_bk', 'support_shim', 'ballscrew_sfu1610', 'nut_housing_16h'),
             (0.35, -1.0, 0.45), (72, -30, P.Z_BK + P.BK_L / 2), 45),
            ('stop_bottom_side', P.ZC_STOP_LO, ('carriage_plate', 'bk12', 'support_plate_bk', 'support_shim', 'ballscrew_sfu1610'),
             (1.0, 0.0, 0.0), (72, -30, P.Z_BK + P.BK_L / 2), 45),
            ('stop_top_detail', P.ZC_STOP_HI, ('carriage_plate', 'bf12', 'top_stop_block', 'top_cap_plate', 'ballscrew_sfu1610', 'hw_fixed_heads'),
             (0.6, 1.0, -0.3), (74, 8, P.CAP_Z0 - P.BF_L - P.BUMPER_T), 32),
            ('drawwire_guide_detail', P.Z_MIN, ('drawwire_sensor', 'drawwire_bracket', 'top_cap_plate', 'drawwire_wire'),
             (0.5, 0.8, -0.5), (16, 47, P.TOP_Z), 40),
            ('drawwire_bracket_side', P.Z_MIN, ('drawwire_sensor', 'drawwire_bracket', 'top_cap_plate', 'hw_fixed_heads'),
             (-1.0, 0.0, 0.0), (0, 60, P.TOP_Z + 30), 55),
            ('tie_holder_detail', P.Z_MIN + P.STROKE / 2, ('tie_holder_2', 'zip_tie_ref', 'cable_bundle', 'upright_4080_L', 'hw_fixed_heads', 'drag_chain'),
             (-0.8, -0.6, 0.35), (-40, 50, P.TIE_HOLDERS['z'][1]), 45),
            ('gusset_relief_detail', P.Z_MIN + P.STROKE / 2, ('gusset_L', 'seat_plate_L', 'crossbar_4080', 'hw_carriage_heads'),   # rev 5.3d: deep seat-tab relief
             (0.15, 1.0, 0.25), (230, 140, P.Z_MIN + P.STROKE / 2 - 50), 110),
            ('seat_rows_below', P.Z_MIN + P.STROKE / 2, ('gusset_L', 'seat_plate_L', 'crossbar_4080', 'hw_carriage_heads'),        # rev 5.3d: first T-nut row at 25 from the tangent
             (0.25, 0.35, -1.0), (300, 175, P.Z_MIN + P.STROKE / 2 - 45), 95),
            ('stop_bottom_head', P.ZC_STOP_LO, ('carriage_plate', 'bk12', 'support_plate_bk', 'hw_fixed_heads'),               # rev 5.3d: edge relief over the BK12 head
             (1.0, 0.0, 0.0), (72, -20, P.Z_BK + P.BK_L / 2), 30)]
    for name, zc, show, d, focus, scale in jobs:
        sel = [p for p in A.build(zc, chain_links=False) if p.name in show]
        vt = vtk_scene(scene(sel), (1100, 900))
        p = os.path.join(out, f'{name}.png'); shot(vt, p, d, focus=focus, scale=scale); print('wrote', p, flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['concept']:
        crossbar_concept(); sys.exit()
    if a == ['switches']:
        switch_shots()
    elif a == ['details']:
        detail_shots()
    elif a == ['tof']:
        tof_cone_shot()
    elif a == ['drawwire']:
        drawwire_shot()
    else:
        main()
        if not a:
            switch_shots(); drawwire_shot()
