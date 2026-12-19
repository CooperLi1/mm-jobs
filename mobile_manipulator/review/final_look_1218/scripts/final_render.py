"""12-18 FINAL LOOK robot #1 (user decisions via main): S0 (black base + crown, silver column + carriage, bare satin-black arms) + D2 silver arm caps
+ SB3 small accents (PC cap + side inlet pod silver) + silver plinth line (base shells' bottom 10 mm, printed in PETG HF Gray by a filament swap)
+ original crown handle + medium front carry box T2 (default; small T1 = option, same 4 x M5).
Views: 3/4 front, eye level, 3/4 rear, side; with T2 and without; T1 option; robot at a 0.75 m table + its stereo camera's own view.
usage: python final_render.py -> out/final_*.png, out/final_sheet.png, out/stereo_table_sheet.png, out/render_info.json"""
import os, sys, json, numpy as np, vtk
sys.path.insert(0, '@@ROOT@@/review/colour_schemes_1216/scripts')
sys.path.insert(0, '@@ROOT@@/review/bambu_concepts_1218/scripts')
import render2 as R
import handles as Hd
import tote as T
from probe_tools import poly
from vtk.util.numpy_support import vtk_to_numpy as v2n
OUT = '@@ROOT@@/review/final_look_1218/out/'
CB = '@@ROOT@@/cad/enclosure/carry_box/out/'
PL_Z = 26.0 + 10.0          # plinth line top (shell bottom edge z 26)
SC = 'SB3'                  # S0 + PC cap + inlet pod silver
SILVER = R.SVS
def vf(pd):
    tri = vtk.vtkTriangleFilter(); tri.SetInputData(pd); tri.Update(); o = tri.GetOutput()
    V = v2n(o.GetPoints().GetData()).astype(float); F = v2n(o.GetPolys().GetData()).reshape(-1, 4)[:, 1:]; return V, F
def split_plinth(items):
    """base shells cut at z PL_Z: upper keeps its group, lower -> group 'plinth' (silver)"""
    out = []; n_pl = 0
    for n, g, V, F, oc in items:
        if g == 'base' and 'base shell' in n and V[:, 2].min() < PL_Z:
            pd = poly(V, F); pl = vtk.vtkPlane(); pl.SetOrigin(0, 0, PL_Z); pl.SetNormal(0, 0, 1)
            cl = vtk.vtkClipPolyData(); cl.SetInputData(pd); cl.SetClipFunction(pl); cl.GenerateClippedOutputOn(); cl.Update()
            Vu, Fu = vf(cl.GetOutput()); Vl, Fl = vf(cl.GetClippedOutput())
            if len(Fu): out.append((n, g, Vu, Fu, oc))
            if len(Fl): out.append((n + ' [plinth]', 'plinth', Vl, Fl, oc)); n_pl += 1
        else: out.append((n, g, V, F, oc))
    print('plinth pieces', n_pl, flush=True); return out
def stl_item(k, grp, dz=0.0):
    r = vtk.vtkSTLReader(); r.SetFileName(CB + k + '.stl'); r.Update(); V, F = vf(r.GetOutput()); return (k, grp, V + [0, 0, dz], F, None)
def scene(items, extra, bg='#ecedee'):
    ren, win, acts, ALL = R.build(items + extra, bg); R.paint(acts, SC)
    for a, g, n, oc in acts:
        p = a.GetProperty()
        if g in ('plinth', 'tote'):
            p.SetColor(*R.H(SILVER)); p.SetAmbient(0.18); p.SetDiffuse(0.78); p.SetSpecular(0.28); p.SetSpecularPower(22)
        elif g == 'dock': p.SetColor(*R.H('#161617'))
        elif g == 'table': p.SetColor(*R.H('#B98E62')); p.SetAmbient(0.2); p.SetDiffuse(0.8); p.SetSpecular(0.05)
        elif g == 'thing': p.SetColor(*R.H(n.split(':')[1])); p.SetAmbient(0.2); p.SetDiffuse(0.8); p.SetSpecular(0.1)
    return ren, win, acts, ALL
def boxmesh(lo, hi):
    s = vtk.vtkCubeSource(); s.SetBounds(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]); s.Update(); return vf(s.GetOutput())
def cylmesh(c, r, h):
    s = vtk.vtkCylinderSource(); s.SetRadius(r); s.SetHeight(h); s.SetResolution(48); s.CappingOn(); s.Update()
    V, F = vf(s.GetOutput()); V = V[:, [0, 2, 1]]; V[:, 2] += h / 2; return V + c, F[:, ::-1]
VIEWS = [('front', '3/4 front', (1.0, -0.82, 0.45)), ('eye', 'eye level 1.1 m', None), ('rear', '3/4 rear', (-1.0, -0.82, 0.45)), ('side', 'side', (0.0, -1.0, 0.12))]
if __name__ == '__main__':
    base_items, miss = R.load_pose('Design'); base_items = base_items + Hd.d2_caps()
    park = split_plinth(R.articulate(base_items, R.POSES['bottom_park'])); info = {}
    docks = [stl_item('dock_L', 'dock'), stl_item('dock_R', 'dock')]
    paths = {}
    for cfg, extra, lab in () if os.environ.get('TABLE_ONLY') else (('T2', docks + [stl_item('T2', 'tote')], 'medium carry box fitted (default)'), ('none', docks, 'no carry box'), ('T1', docks + [stl_item('T1', 'tote')], 'small carry box (option)')):
        ren, win, acts, ALL = scene(park, extra)
        for vid, vl, d in (VIEWS if cfg != 'T1' else VIEWS[:1]):
            (R.cam_eye(ren) if d is None else R.cam_parallel(ren, ALL, d))
            p = OUT + f'final_{cfg}_{vid}.png'; R.snap(win, p); R.caption(p, 'Robot #1 final look', f'{vl}; {lab}'); paths[(cfg, vid)] = p; print('wrote', p, flush=True)
        del ren, win, acts
    if not os.environ.get('TABLE_ONLY'): R.sheet([paths[('T2', v[0])] for v in VIEWS] + [paths[('none', v[0])] for v in VIEWS] + [paths[('T1', 'front')]], 4, OUT + 'final_sheet.png', 'Robot #1 final look (lift at the low stop)',
            'black base + crown, silver column + carriage, bare satin-black arms + D2 silver caps, silver PC cap + inlet pod, silver plinth line, original crown handle; row 1 medium box, row 2 no box, last: small box option')
    # ---- stereo camera at a 0.75 m table, arms in the counter pose (the designed working pose), lift set so the grippers sit just above the table
    Q = dict(R.POSES['counter']); sub = R.articulate(base_items, dict(Q, _dz=0.0))
    tips = np.concatenate([V[np.unique(F)] for n, g, V, F, oc in sub if g == 'grip_func']); tip_z = float(tips[:, 2].min()); tip_x = float(tips[:, 0].max())
    TABLE = 750.0; dzw = float(np.clip(TABLE + 60.0 - tip_z, 388.5 - 591.3, 1188.5 - 591.3)); Q['_dz'] = dzw
    IW = R.articulate(base_items, Q); dzp = dzw - R.POSES['bottom_park']['_dz']      # carriage rise above the low stop (tote rides with it)
    tips = np.concatenate([V[np.unique(F)] for n, g, V, F, oc in IW if g == 'grip_func'])
    x0 = 615.0; things = []      # table edge 15 mm in front of the medium box (x 600): with the box fitted the robot cannot drive closer at this lift height
    for lo, hi in (((x0, -600, TABLE - 25), (x0 + 600, 600, TABLE)), ((x0 + 20, -580, 0), (x0 + 60, -540, TABLE - 25)), ((x0 + 20, 540, 0), (x0 + 60, 580, TABLE - 25)),
                   ((x0 + 540, -580, 0), (x0 + 580, -540, TABLE - 25)), ((x0 + 540, 540, 0), (x0 + 580, 580, TABLE - 25))):
        V, F = boxmesh(lo, hi); things.append(('table', 'table', V, F, None))
    for c, r, h, col in (((x0 + 120, -150, TABLE), 40, 95, '#2E6FB6'), ((x0 + 230, 140, TABLE), 35, 110, '#C0392B'), ((x0 + 330, -10, TABLE), 30, 60, '#27AE60')):
        V, F = cylmesh(np.array(c), r, h); things.append(('thing:' + col, 'thing', V, F, None))
    V, F = boxmesh((x0 + 60, 40, TABLE), (x0 + 160, 180, TABLE + 45)); things.append(('thing:#E1B12C', 'thing', V, F, None))
    wp = split_plinth(IW) + [stl_item('dock_L', 'dock', dzp), stl_item('dock_R', 'dock', dzp), stl_item('T2', 'tote', dzp)] + things
    CAMS = T.model_cams(IW); st = CAMS['stereo']
    ren, win, acts, ALL = scene(wp, [])
    R.cam_parallel(ren, ALL, (0.35, -1.0, 0.35)); p1 = OUT + 'table_side.png'; R.snap(win, p1)
    R.caption(p1, 'Stereo camera check', f'table top 0.75 m, arms in the counter pose, lift {dzp:.0f} mm above the low stop; stereo lens at z {st[0][2]:.0f} mm, aimed {np.degrees(np.arcsin(-st[1][2])):.0f} deg down')
    win.SetSize(1280, 800); T.cam_model(ren, st); p2 = OUT + 'table_stereo_view.png'; R.snap(win, p2)
    R.caption(p2, 'Stereo camera view (65 x 43 deg)', 'table 0.75 m, grippers over the table, medium box fitted')
    # what part of the image is table / arms / box, and are the gripper tips in frame
    def frac(groups):
        return T.px_count(ren, win, acts, set(groups), lambda g, n: False) / (1280 * 800)
    info['stereo_table'] = dict(lift_above_low_stop_mm=round(dzp), lens=st[0].round(0).tolist(), aim=st[1].round(2).tolist(), table_top_mm=TABLE,
                                 image_pct=dict(table=round(100 * frac(['table']), 1), objects=round(100 * frac(['thing']), 1), arms_and_grippers=round(100 * frac(list(T.ARMG) + ['accent']), 1), carry_box=round(100 * frac(['tote']), 1)),
                                 gripper_tips_mm=tips.mean(0).round(0).tolist())
    # gripper tips inside the stereo frustum?
    pos, d, (hf, vfv) = st; rt = np.cross(d, [0, 0, 1.0]); rt /= np.linalg.norm(rt); up = np.cross(rt, d); inside = 0
    for tp in (tips[tips[:, 1] > 0].mean(0), tips[tips[:, 1] < 0].mean(0)):
        v = tp - pos; a_h = np.degrees(np.arctan2(v @ rt, v @ d)); a_v = np.degrees(np.arctan2(v @ up, v @ d)); inside += int(abs(a_h) < hf / 2 and abs(a_v) < vfv / 2)
        info['stereo_table'].setdefault('tips_angles_deg', []).append([round(a_h, 1), round(a_v, 1)])
    info['stereo_table']['tips_in_frame'] = inside
    R.sheet([p1, p2], 2, OUT + 'stereo_table_sheet.png', 'Stereo camera at a 0.75 m table', 'share of the camera image (%): ' + ', '.join(f'{k} {v}' for k, v in info['stereo_table']['image_pct'].items()))
    json.dump(info, open(OUT + 'render_info.json', 'w'), indent=1, default=str); print(json.dumps(info, default=str), flush=True)
