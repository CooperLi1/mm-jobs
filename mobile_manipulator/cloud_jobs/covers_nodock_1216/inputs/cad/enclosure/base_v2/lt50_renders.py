"""2026-12-05 covers tier 3: LT50 dome renders (enclosure + packaging rev 12i-G battery group + column D1 / base where relevant). -> renders/lt50_*.png"""
import os, numpy as np, cadquery as cq, render as R, mesh as M
HERE = os.path.dirname(os.path.abspath(__file__)); MO = os.path.join(HERE, '../../../electrical/packaging/mounts/out')
E = M.enc(); W = (238/255, 238/255, 235/255); G = (215/255, 217/255, 220/255); DK = (0.35, 0.37, 0.40); BAT = (0.20, 0.45, 0.75); AL = (0.70, 0.70, 0.68)
def its(explode=0.0, skip=()):
    o = []
    for e in E:
        if e['key'] == 'steel' or any(e['name'].startswith(s) for s in skip): continue
        c = G if e['key'] == 'band' else W if e['key'] in ('deck', 'dome') else (0.62, 0.62, 0.60)
        if e['name'].startswith('DM-R') and explode: c = (0.93, 0.90, 0.82)
        o.append(dict(P=e['P'].astype(float) + explode * np.asarray(e['ex'], float), T=e['T'], color=c))
    return o
def step_mesh(path, color):
    s = cq.importers.importStep(path).val(); v, t = s.tessellate(0.4, 0.3); return dict(P=np.array([q.toTuple() for q in v], float), T=np.array(t, np.int32), color=color)
def box_mesh(x0, x1, y0, y1, z0, z1, color):
    s = cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val(); v, t = s.tessellate(0.5, 0.5)
    return dict(P=np.array([q.toTuple() for q in v], float), T=np.array(t, np.int32), color=color)
pack = [box_mesh(-353.0, -181.0, -165.1, 165.1, 203.455, 419.355, BAT)]
pack += [step_mesh(os.path.join(MO, f), AL) for f in sorted(os.listdir(MO)) if f.startswith('battery_') and f.endswith('.step')]
mech = M.mech(); col = [dict(P=mech['column'][0], T=mech['column'][1], color=DK)] if 'column' in mech else []
R.shot(its(), 'renders/lt50_dome_rear34.png', (-1.0, 0.75, 0.55), size=(1500, 1100), zoom=1.0, bounds=[[-420, -340, 150], [-100, 340, 530]],
       labels=['LT50 dome (2 PETG halves, seam y 0): rear face flush with the band wall, band roll trimmed behind x -351'])
R.shot(its() + col, 'renders/lt50_dome_front34.png', (0.9, -0.8, 0.6), size=(1500, 1100), zoom=1.0, bounds=[[-420, -260, 250], [-100, 260, 530]],
       labels=['LT50 dome from the front: wide part |y| 192, nose |y| 155, corner pads on the wing + M3 x 12 at (-150.5, +-166) (M8 wing screws under the pads); column D1 dark'])
R.shot(its(skip=('DM-L',)) + pack, 'renders/lt50_dome_cut_L_pack.png', (0.2, 1.0, 0.45), size=(1500, 1100), zoom=1.0, bounds=[[-420, -200, 180], [-120, 200, 530]],
       labels=['DM-L hidden: DM-R inside (seam fins + M4 pockets) over the LiTime 50Ah pack, tray, posts, bars (packaging 12i-G)'])
R.shot(its(skip=('DM-',)) + pack + col, 'renders/lt50_deck_no_dome.png', (-0.5, 0.6, 1.0), size=(1500, 1100), zoom=1.0, bounds=[[-420, -330, 180], [-100, 330, 450]],
       labels=['dome off: wing opening (|y| 187 wide / 150 nose), band rear trim (|y| <= 192.5, z >= 265.95), pack group; D1 corners R14'])
R.shot(its() + col, 'renders/lt50_d1_corner.png', (0.3, 0.8, 1.0), size=(1300, 1000), zoom=1.0, bounds=[[-185, 130, 270], [-110, 200, 310]],
       labels=['wing well corner R14 over the D1 corner (JB tab deleted); dome pad + M8 head pocket'])
R.shot(its(), 'renders/lt50_rear_trim.png', (-0.6, 1.0, 0.5), size=(1300, 1000), zoom=1.0, bounds=[[-410, 150, 230], [-330, 240, 320]],
       labels=['band trim at the dome side (0.5 gap), dome foot on the band wall at z 265.95'])
R.shot(its(1.0), 'renders/lt50_exploded.png', (-0.9, -0.9, 0.6), size=(1600, 1300), zoom=1.05,
       labels=['exploded: DM-L / DM-R halves (4 x M4 x 16 + DIN 934), wings, 6 band segments; JB backers deleted'])
# round 8 (2026-12-05): corner joint (pad on the wing, M8 wing screw under a blind pocket, M4 pad screw) and E1 (BM-L out with wing L off)
R.shot(its() + col, 'renders/lt50_pad_r8.png', (0.8, 0.45, 0.9), size=(1300, 1000), zoom=1.0, bounds=[[-185, 140, 280], [-135, 195, 320]],
       labels=['round 8c: dome pad ON the wing (6.05), M3 x 12 into a wing tap; M8 wing screw under the pad (blind pocket 4.9); wall inner -172.15'])
R.shot(its(skip=('DM-', 'HW screw M4 pad')) + col, 'renders/lt50_pad_r8_nodome.png', (0.8, 0.45, 0.9), size=(1300, 1000), zoom=1.0, bounds=[[-185, 140, 280], [-135, 195, 320]],
       labels=['round 8c, dome off: M8 x 20 wing screw at (-165, 166) fitted first; M3 tap at (-150.5, 166)'])
def moved(dy, dz):
    o = []
    for q, e in zip(its(skip=('TC1 deck wing L', 'DM-')), [e for e in E if e['key'] != 'steel' and not any(e['name'].startswith(s) for s in ('TC1 deck wing L', 'DM-'))]):
        if e['name'].startswith('BM-L'): q = dict(q, P=q['P'] + np.array([0.0, dy, dz]), color=(0.85, 0.55, 0.35))
        if e['name'] in ('HW screw', 'HW sleeve', 'HW screw M4 pad') and float(e['P'][:, 1].mean()) > 0: continue
        o.append(q)
    return o
R.shot(moved(80.0, 0.0) + col, 'renders/e1_bml_out.png', (0.3, 1.0, 0.6), size=(1500, 1100), zoom=1.0, bounds=[[-300, 100, 150], [250, 420, 420]],
       labels=['E1: wing L + its screws / sleeves off, BM-L (orange) slid straight out 80 in +y (lip notches pass the 2 shelf-stud couplings); panel L behind'])
print('RENDERS DONE')
