"""Assembly AND service of every cover (base, column, crown, carriage), one move at a time in the written order, against the lift at the stated bar height, all electronics, boards, plugs, cables, cameras, e-stop,
dock shoes and ALL covers already fitted. A clash check of the finished robot is not an assembly check (LESSONS D63). Solids: out/m_*.npz (built), else the parametric part. Both ways: context points inside the moving
part, and the moving part's surface points inside the fitted covers. 1 mm voxels pick candidates, then an exact inside test (deeper than 0.05). Wires and the battery strap are held aside: listed, not counted.
Needs cache/elec.npz (mesh_ctx.py). usage: fitting.py [--param]   -> out/fitting.json"""
import os, sys, json, numpy as np, vtk, ctx, base as B, column as C, carriage as K
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy
from light import thin
from draw import poly, voxel
from prims import Ext
H = os.path.dirname(os.path.abspath(__file__)); Q_ = '--param' in sys.argv
class Solid:
    """closed mesh: surface points + inside test"""
    def __init__(s, pd):
        g = vtk.vtkTriangleFilter(); g.SetInputData(pd); g.Update(); s.pd = g.GetOutput(); P = vtk_to_numpy(s.pd.GetPoints().GetData()).astype(float); T = vtk_to_numpy(s.pd.GetPolys().GetData()).reshape(-1, 4)[:, 1:]
        s.Q = thin(ctx.sample(P, T, 3.0), 2.0); s.o = np.floor(P.min(0)) - 2; n = np.ceil(P.max(0) - s.o).astype(int) + 3; im = vtk.vtkImageData(); im.SetDimensions(*[int(v) for v in n]); im.SetOrigin(*s.o); im.SetSpacing(1, 1, 1); im.GetPointData().SetScalars(numpy_to_vtk(np.ones(int(n.prod()), np.uint8), deep=True))
        a = vtk.vtkPolyDataToImageStencil(); a.SetInputData(s.pd); a.SetOutputOrigin(*s.o); a.SetOutputSpacing(1, 1, 1); a.SetOutputWholeExtent(im.GetExtent()); b = vtk.vtkImageStencil(); b.SetInputData(im); b.SetStencilConnection(a.GetOutputPort()); b.ReverseStencilOff(); b.SetBackgroundValue(0); b.Update()
        V = vtk_to_numpy(b.GetOutput().GetPointData().GetScalars()).reshape(n[::-1]) > 0; W = V.copy()
        for ax in range(3): W[:] |= np.roll(V, 1, ax) | np.roll(V, -1, ax); V = W.copy()
        s.V = W; s.n = n
    def inside(s, Q):
        """points inside by more than 0.05 (surface distance)"""
        i = np.round(Q - s.o).astype(int); k = ((i >= 0) & (i < s.n)).all(1); k[k] = s.V[i[k][:, 2], i[k][:, 1], i[k][:, 0]]; J = np.flatnonzero(k)
        if not len(J): return J
        pd = vtk.vtkPolyData(); p = vtk.vtkPoints(); p.SetData(numpy_to_vtk(Q[J], deep=True)); pd.SetPoints(p); e = vtk.vtkSelectEnclosedPoints(); e.SetInputData(pd); e.SetSurfaceData(s.pd); e.SetTolerance(1e-6); e.Update(); J = J[vtk_to_numpy(e.GetOutput().GetPointData().GetArray('SelectedPoints')) > 0]
        if not len(J): return J
        if not hasattr(s, 'd'): s.d = vtk.vtkImplicitPolyDataDistance(); s.d.SetInput(s.pd)
        return J[np.array([abs(s.d.EvaluateFunction(*q)) > 0.05 for q in Q[J]], bool)]
SCRAPE = 0.4      # a contact shallower than this (mesh error 0.15 + print tolerance) is listed as a touch, not counted
def load(mod, k, part):
    f = os.path.join(H, 'out', f'm_{mod}_{k}.npz')
    if not Q_ and os.path.exists(f): z = np.load(f); return Solid(poly(z['P'], z['T']))
    if isinstance(part['s'], Ext) and part['s'].mesh is not None and 'extra' not in part: return Solid(poly(*part['s'].mesh))
    return Solid(voxel(part.get('extra', part['s']), 1.0))
def lin(a, b, st=3.0):
    a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.ceil(np.linalg.norm(b - a) / st))); return [a + (b - a) * i / n for i in range(n + 1)]
def context():
    """[(name, moves with the bar, soft, points)], robot frame, bar at BAR0. soft = wires and the battery strap: they are held aside by hand, listed but not counted. The clamped Wi-Fi coax counts as hard."""
    from light import groups, shoe_pts
    L = [(n, m, False, P, T) for n, m, P, T in ctx.lift()] + [('coax', False, False, *C._mesh('WIFI coax'))]
    L += [(n, False, n.startswith('route/') or 'VELCRO' in n, P, T) for n, P, T in groups('base') if not n.startswith('lift/')]
    M = json.load(open(os.path.join(H, 'cache/elec.json'))); z = np.load(os.path.join(H, 'cache/elec.npz'))
    for i, (g, n) in enumerate(M):
        if ctx.v1_arm_lead(n): continue      # V1 arm H0/U0a leads: nothing passes there on robot #1 (electrical 12-12)
        P = z[f'P{i}'].astype(float); L.append((f'{g} {n}', g.startswith('car/'), g.startswith(('harness', 'car/cable')), P + ([0, 0, ctx.BAR0] if g.startswith('car/') else 0), z[f'T{i}']))
    z = np.load(os.path.join(ctx.ROOT, 'electrical/carriage/cache/sleeve.npz'))      # stereo mast (31), its camera module (32..40) and lead (41); the rest of that file is the old covers
    for i in range(31, 42): L.append((MAST if i == 31 else 'stereo lead' if i == 41 else STEREO, True, i == 41, z['P'].astype(float) + [0, 0, ctx.BAR0], z['T'][z['S'] == i]))
    import pickle      # crown internals r3 (column_v2/crown_int): placed after the camera unit; their own fitting is checked by crown_int (LESSONS A33)
    D = pickle.load(open(os.path.join(ctx.ROOT, 'cad/enclosure/column_v2/crown_int/out/tess_r3.pkl'), 'rb'))
    for k in CROWN_INT: P, T = D[k]; L.append((f'{CI}{k}', False, k in ('sw_lead', 'usb_tube', 'usb_hank', 'spk_gasket'), np.asarray(P, float), np.asarray(T)))
    s_ = [(n, P, T) for n, m, s, P, T in L if any(t in n for t in RIDERS)]; context.riders = s_
    from arm_b0 import placed      # V2 arm B0 hat + J1 on the bar before the carriage shells and lid (main 12-11, build guide step 22)
    arm = [('arm B0 + J1', True, False, thin(placed(0.0) + [0, 0, ctx.BAR0], 1.5))]
    z = np.load(os.path.join(H, 'cache/lt_102.npz'))      # 12-14 (main): J1 loop trays LT turned 102 inboard (cloud v2_arm_j1loop_inboard/out/loops LT_L/R.step md5 29b33970 / 8112c6c8, carriage frame); fitted after the lid. Was r14 (cache/lt_r14.npz)
    arm.append((LT14, True, False, thin(ctx.sample(z['P'], z['T'], 1.5) + [0, 0, ctx.BAR0], 1.0)))
    return arm + [(n, m, s, thin(ctx.sample(P, T, 3.0), 2.0)) for n, m, s, P, T in L if len(T)]      # no dock shoes on robot #1 (never ordered): window guards instead
LT14 = 'arm J1 loop trays LT (102 inboard)'; DG = ('deck_guard_L', 'deck_guard_R'); MAST, STEREO = 'stereo mast', 'stereo camera module'; CAMS = ('camera_top', 'camera_rear', 'camera_bracket_strip'); DW = ('drawwire_sensor', 'drawwire_bracket'); RIDERS = CAMS + DW + ('SP1S inlet pod', MAST)
CI = 'crown int/'; CROWN_INT = ('pcb', 'comps', 'cup', 'driver', 'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'iso_env', 'screws_amp', 'tray', 'spider', 'gaskets', 'usb_plug', 'aux_plug', 'sb_pY', 'sb_mY', 'sw_head', 'sw_body', 'sw_nut', 'sw_lead',
    'ae1_fpc', 'ae2_fpc', 'ae_cover', 'usb_tube', 'usb_joint', 'screws_nylon', 'spk_gasket', 'w51_joint', 'w60_joint', 'usb_hank', 'wago_bundle')      # not: old crown, C2s ring, bezels, old rails, old wrap (all replaced by covers26)
STRIP_PCS = {'front': (0, 185), 'arc': (185, 215), 'diag': (215, 400)}; STRIP_WAY = {'front': (60, 0), 'arc': (55, 23), 'diag': (42, 42)}
class Rig:
    def __init__(s):
        s.L = context(); s.PP = {}; s.S = {}
        for m, M in (('base', B), ('column', C), ('carriage', K)):
            for k, v in ({**M.parts(), **M.internals()} if m == 'column' else M.parts()).items(): s.PP[k] = (m, v)
        for n, P, T in context.riders: s.S[n] = Solid(poly(P, T)); s.PP[n] = ('lift', None)
        if 'curtain' in s.PP:      # S07 (12-13): one curtain part, 2 off: curtain_L as modelled, curtain_R the same mesh moved y -CURTAIN_DY
            m, v = s.PP.pop('curtain'); f = os.path.join(H, 'out', 'm_carriage_curtain.npz')
            for n, dy in (('curtain_L', 0.0), ('curtain_R', 1.0)):      # 12-14: dy is only a flag now (R = mirror)
                s.PP[n] = (m, dict(v, s=K.lead_curtain(-1 if dy else 1)))      # (--param: lead_curtain(-1) is the same solid, checked 12-13)
                if not Q_ and os.path.exists(f): z = np.load(f); s.S[n] = Solid(poly(z['P'] * ([1, -1, 1] if n == 'curtain_R' else 1), z['T'][:, ::-1] if n == 'curtain_R' else z['T']))      # 12-14: the -Y grommet is the y mirror
        if 'mic_disc' in s.PP:      # Codex C08 (12-13): mic_disc is one part with qty 4, modelled at MIC_PORTS[0]: fit all four, copies shifted from that mesh
            m, v = s.PP.pop('mic_disc'); f = os.path.join(H, 'out', 'm_column_mic_disc.npz'); x0, y0 = C.MIC_PORTS[0]
            for i, (x, y) in enumerate(C.MIC_PORTS):
                n = f'mic_disc {i + 1}'; s.PP[n] = (m, dict(v, s=C.mic_disc(x, y)))
                if not Q_ and os.path.exists(f): z = np.load(f); s.S[n] = Solid(poly(z['P'] + [x - x0, y - y0, 0], z['T']))
        from prims import Box as Bx
        for k, q in (('strip_L', 1), ('strip_R', -1)) if 'strip_L' in s.PP else ():      # TPU: pressed on face by face, each piece square to its own face (none since 12-12: base all PETG)
            for z_, (a, b) in STRIP_PCS.items(): s.PP[f'{k} {z_}'] = ('base', dict(s=s.PP[k][1]['s'] & Bx(0, 500, *sorted((q * a, q * b)), -100, 400)))
        s.off_bodies = set(); s.n = [l[0] for l in s.L]; s.mov = np.concatenate([np.full(len(l[3]), l[1]) for l in s.L]); s.id = np.concatenate([np.full(len(l[3]), i) for i, l in enumerate(s.L)]); s.Q = np.vstack([l[3] for l in s.L]); s.on = []; s.bad = 0; s.log = []; s.wires = {}
    def part(s, k):
        if k not in s.S: s.S[k] = load(s.PP[k][0], k, s.PP[k][1])
        return s.S[k]
    def off(s, k, bar): return np.array([0, 0, bar if s.PP[k][0] == 'carriage' else bar - ctx.BAR0 if k == MAST else 0.0])
    def path(s, names, bar, way, on, ride=(), skip=()):
        """contacts of the moving parts (and lift bodies that ride along) with everything else; way: offsets from the seat"""
        O = np.array([o for a, b in zip(way, way[1:]) for o in lin(a, b)]); R = {}; W = set(); ride = [k for k in s.PP if s.PP[k][0] == 'lift' and any(t in k for t in ride)]; names = list(names) + ride; rid = np.array([n in ride for n in s.n]); sk = np.array([any(t in n for t in tuple(skip) + tuple(s.off_bodies)) for n in s.n]); Q = s.Q + np.outer(s.mov, [0, 0, bar - ctx.BAR0])
        def hit(a, b, o, q, sol, loc):
            dp = max(abs(sol.d.EvaluateFunction(*v)) for v in loc[::max(1, len(loc) // 40)]); R.setdefault((a, b), []).append((np.round(o).tolist(), len(q), q.min(0).round(1).tolist(), q.max(0).round(1).tolist(), round(float(dp), 2)))
        for k in names:
            p = s.part(k); z = s.off(k, bar); lo, hi = p.o + z + O.min(0), p.o + p.n + z + O.max(0); w = ((Q > lo) & (Q < hi)).all(1) & ~rid[s.id] & ~sk[s.id]; q, i = Q[w], s.id[w]
            for o in O:
                e = q - o - z; m = np.flatnonzero(((e > p.o) & (e < p.o + p.n)).all(1))
                if len(m):
                    h = m[p.inside(e[m])]
                    for j in np.unique(i[h]):
                        t = h[i[h] == j]
                        if len(t) < 3: continue
                        if s.L[j][2]: W.add(s.n[j])
                        else: hit(k, s.n[j], o, q[t], p, q[t] - o - z)
                for f in on:
                    if f.split(' ')[0] == k.split(' ')[0] and k.startswith('strip_'): continue      # pieces of one TPU strip are one part
                    g = s.part(f); zf = s.off(f, bar)
                    if ((p.o + z + o > g.o + g.n + zf) | (p.o + p.n + z + o < g.o + zf)).any(): continue
                    a = p.Q + z + o; t = g.inside(a - zf); b = g.Q + zf; u = p.inside(b - z - o)
                    if len(t) > 2: hit(k, f, o, a[t], g, a[t] - zf)
                    if len(u) > 2: hit(k, f, o, b[u], p, b[u] - z - o)
        s.touch = {k: v for k, v in R.items() if max(h[4] for h in v) <= SCRAPE}; return {k: v for k, v in R.items() if k not in s.touch}, W
    def show(s, title, R, W):
        print(f'== {title}: {len(R)} in the way' + (f', {len(W)} wires to hold aside' if W else ''), flush=True)
        for (k, n), r in R.items(): print(f'   {k[:40]} / {n[:70]}: offsets {r[0][0]}..{r[-1][0]}, worst {max(r, key=lambda e: e[1])}')
        for (k, n), r in s.touch.items(): print(f'     touch {k[:30]} / {n[:60]}: {max(h[4] for h in r)} deep, offsets {r[0][0]}..{r[-1][0]}')
        for w in sorted(W): print('     wire', w[:110])
    def fit(s, names, bar, way, ride=(), skip=()):
        R, W = s.path(names, bar, way, s.on, ride, skip); s.bad += len(R); s.show(f'fit {"+".join(list(names) + list(ride))} (bar {bar:g})', R, W); s.log.append(dict(step='fit ' + '+'.join(list(names) + list(ride)), bar=bar, way=way, hits=[list(k) for k in R], wires=sorted(W))); s.on += [n for n in names if n not in s.on]
    def remove(s, what, name, ways, gone, ride=(), skip=(), also=()):
        """service: everything is fitted except `gone`; the first clear way out counts"""
        on = [k for k in s.on if k not in gone and k != name and k not in also]; best = None
        for bar, way in ways:
            R, W = s.path([name, *also], bar, way, on, ride, skip)
            if best is None or len(R) < len(best[2]): best = (bar, way, R, W)
            if not R: break
        bar, way, R, W = best; s.bad += len(R); s.show(f'service [{what}] take off {name} (bar {bar:g}, way {way[1:]})', R, W); s.log.append(dict(step=f'service [{what}] {name}', bar=bar, way=way, gone=list(gone), hits=[list(k) for k in R], wires=sorted(W)))
BMAX = 1184.0; UP = [(0, 0, 260), (0, 0, 0)]; POD = ('SP1S inlet pod',); PODS = ('S1 inlet hardware',); FOOT = [(330, 0, 180), (40, 0, 180), (40, 0, 0), (0, 0, 0)]; PANEL = [(330, 0, 130), (35, 0, 130), (35, 0, 0), (0, 0, 0)]; DOWN = [(0, 0, 195), (0, 0, 0)]; DWP = [(0, -14, 195), (0, -14, 20), (0, 0, 20), (0, 0, 0)]; TRAY = [(90, 0, 260), (90, 0, 115), (0, 0, 115), (0, 0, 0)]; RISE = 16.0
TIER = [(-340, 0, RISE), (0, 0, RISE), (0, 0, 0)]; SHF, SHR = [(200, 0, 16), (0, 0, 16), (0, 0, 0)], [(-200, 0, 20), (0, 0, 20), (0, 0, 0)]; COL = [(-340, 0, -33.5), (0, 0, -33.5), (0, 0, 0)]; RAIL = [(0, 0, 130), (0, 0, 0)]      # 12-17: TRAY slides in at 115 (was 140): at 140 its rear lip crossed the skirt's front wall (1.2 deep, r3); 115 is clear (local test on the r3 meshes); a 2.5 forward offset hit the front shells
LID = [(0, 0, 440), (0, 0, 0)]; BACK = [(-60, 0, 0), (0, 0, 0)]
def shell(q): return [(0, 360 * q, -11.5), (0, 0, -11.5), (0, 0, 0)]
def build(r):
    for k in ('C4_+Y', 'C4_-Y'): r.on.append(k)
    r.off_bodies = set(CAMS + DW[:1] + POD + PODS + (MAST, STEREO, 'stereo lead', CI, LT14))      # off the robot until their own step. The draw-wire SENSOR is not fitted on robot #1 (electrical, user 12-08); its bracket is lift hardware and stays
    for k in (('guard_L', 'guard_R') if B.OPT.DOCK == 'shoes' else ()): r.fit([k], BMAX, UP)      # dock-shoe window blanks (robot #1 has no shoes) first: their screws sit under the deck
    for k in ('base_RL', 'base_RR', 'base_FL', 'base_FR', 'base_ML', 'base_MR'): r.fit([k], BMAX, UP)      # the middle shells go on last, on top
    r.fit([], BMAX, [(90, 90, 0), (0, 0, 0)], ride=POD); r.off_bodies -= set(POD + PODS)
    r.fit(['dome_L', 'dome_R'], BMAX, UP); r.fit(['pc_cap'], BMAX, UP)      # Codex V04 12-13: the 2 dome join M4x12 heads face inside dome_L (no key reaches them in place): domes joined on the bench, lowered as one unit
    if 'cb1_hood' in r.PP: r.fit(['cb1_hood'], BMAX, BACK)      # 12-16 night: merged into base_RR by default (OPT.HOOD). F5: PETG hood over the breaker window, 2 M4 from behind
    for k, q in (('strip_L', 1), ('strip_R', -1)) if 'strip_L' in r.PP else ():
        for z_, (a, b) in STRIP_WAY.items(): r.fit([f'{k} {z_}'], BMAX, [(a, q * b, 0), (0, 0, 0)])
        r.on = [n for n in r.on if not n.startswith(k + ' ')] + [k]
    r.fit(['foot_bracket'], BMAX, FOOT, skip=('hw_fixed_heads', 'hw_fixed_shanks'))      # its own 2 M8 are out
    r.fit(['tier_1', 'skirt'], 500.0, [(-340, 0, 262), (0, 0, 262), (0, 0, 0)])      # 12-17 (r3 fitting): up 262, was 236: the skirt's lower edge (20 below tier 1) met the domes (top 516) and 3 carriage cable ties (511.5); 262 clears them by 8 / 12.5 (local test on the r3 meshes)
    r.fit(['collar'], 830.0, COL)
    r.fit(['tier_2'], 580.0, TIER); r.fit(['tier_3'], 580.0, TIER)
    r.fit(['led_rail_+Y'], 385.0, RAIL, skip=('coax', 'SMA plug')); r.fit(['led_rail_-Y'], 385.0, RAIL)      # the 2 coax plugs go on after the rail
    r.fit(['front_panel'], 385.0, PANEL)
    r.fit([], 385.0, DOWN, ride=(MAST,), skip=('hw_carriage_heads', 'hw_carriage_shanks')); r.off_bodies -= {MAST}      # 4 M8; the panel path goes through its place
    r.fit(['estop_frame'], 385.0, SHR); (r.fit(['estop_blank'], 385.0, BACK) if 'estop_blank' in r.PP else None)      # F8: blank over the frame's rear cut-out, from behind
    r.fit(['shroud_front', 'shroud_rear'], 385.0, DOWN, ride=CAMS, skip=('hw_fixed_heads',)); r.off_bodies -= set(CAMS)      # one unit made on the bench: strip, 2 cameras, 2 shrouds (6 M2); 4 M4 into the cap
    r.off_bodies -= {CI}      # crown internals go in after the camera unit: the bracket strip lies under the mic board (LESSONS A33)
    r.fit([f'mic_disc {i + 1}' for i in range(len(C.MIC_PORTS))], 385.0, [(0, 0, 40), (0, 0, 0)])      # laid on their foam rings (vent up) before the crown (README)
    r.fit(['crown'], 385.0, [(0, 0, 200), (0, 0, 0)])
    r.fit(['shell_L'], 700.0, shell(1)); r.fit(['shell_R'], 700.0, shell(-1)); r.fit(['deck_guard_L', 'deck_guard_R'], 700.0, LID); r.fit(['curtain_L', 'curtain_R'], 700.0, LID);      # 12-14 LT notch: guards, then the curtains in their grooves
    r.fit(['lid'], 700.0, LID); r.fit(['mast_boot'], 700.0, LID); r.off_bodies -= {STEREO, 'stereo lead'}
    r.off_bodies -= {LT14}      # the arm's J1 loop trays go on after the lid (they lie 1.5 over it). Service: the lid moves below are tested with them on
    r.fit(['well_tray'], BMAX, TRAY)
def service(r):
    rev = lambda w: w[::-1]; off = lambda *a: a; T = lambda w, *bars: [(b, rev(w)) for b in bars]; up = T(UP, BMAX, 800.0)
    r.remove('base board', 'well_tray', T(TRAY, BMAX), ()); r.remove('PC', 'pc_cap', up, ()); r.remove('carriage boards: boot up the mast first (camera module off)', 'mast_boot', T(LID, 700.0), (), skip=(STEREO,)); r.remove('carriage boards', 'lid', T(LID, 700.0), ('mast_boot',), skip=(STEREO,))
    for q in 'LR': r.remove(f'deck guard {q}: lid off, its LT tray off first (upper arm first; the tray holds the guard and covers a grommet screw), then its lead grommet off the leads (2 M4)', f'deck_guard_{q}', T(LID, 700.0), ('lid', 'mast_boot', f'curtain_{q}'), skip=(STEREO, LT14))      # 12-14 LT notch
    for k, q in (('strip_L', 1), ('strip_R', -1)) if 'strip_L' in r.PP else ():
        for z_, (a, b) in STRIP_WAY.items(): r.remove('strip', f'{k} {z_}', T([(a, q * b, 0), (0, 0, 0)], 800.0), (k,))
    r.remove('battery: joined domes as one unit (2 pads + 2 rear lip M4 out)', 'dome_R', up, (), also=('dome_L',))
    r.remove('right fuses: PC cap fully off (its flange hides the M8 at (-145, -278)), then the middle shell alone', 'base_MR', up, ('pc_cap',))      # Codex C12 12-13: was cap-on, which hid a screw (README service table)
    r.remove('left side: middle shell alone', 'base_ML', up, ())
    g = ['dome_R', 'pc_cap', 'well_tray', 'base_MR', 'cb1_hood']
    for k in ('base_RR', 'base_FR'): r.remove('right end shells, middle off', k, up, tuple(g), also=('strip_R',) if k == 'base_FR' and 'strip_R' in r.PP else ())
    g = ['dome_R', 'dome_L', 'well_tray', 'base_FR', 'strip_R', 'base_ML', 'base_RR', 'cb1_hood']      # the right front shell laps over the left one
    for q, k in ((('L', 'guard_L'), ('R', 'guard_R')) if B.OPT.DOCK == 'shoes' else ()): r.remove(f'window guard {q}: base_M{q} and base_R{q} off', k, up, (f'base_M{q}', f'base_R{q}', 'pc_cap', 'dome_L', 'dome_R', 'cb1_hood'))
    for k in ('base_RL', 'base_FL'): r.remove('left end shells', k, up, tuple(g), skip=POD + PODS if k == 'base_FL' else (), also=('strip_L',) if k == 'base_FL' and 'strip_L' in r.PP else ()); g.append(k)
    r.remove('carriage', 'shell_R', T(shell(-1), 700.0), ('lid', 'mast_boot', 'curtain_L', 'curtain_R') + DG, skip=(STEREO,)); r.remove('carriage', 'shell_L', T(shell(1), 700.0), ('lid', 'mast_boot', 'curtain_L', 'curtain_R', 'shell_R') + DG, skip=(STEREO,))
    HIGH = [(35, 0, 1150), (35, 0, 0), (0, 0, 0)]      # straight up between the column and the mast
    r.remove('front panel, carriage lid off', 'front_panel', T(HIGH, 385.0), ('lid', 'mast_boot'), skip=(STEREO,)); r.remove('front panel, carriage lid + shells off', 'front_panel', T(HIGH, 385.0), ('shell_L', 'shell_R', 'lid', 'mast_boot', 'curtain_L', 'curtain_R') + DG, skip=(STEREO,))
    r.remove('crown', 'crown', T([(0, 0, 200), (0, 0, 0)], 385.0), ())
    D = [f'mic_disc {i + 1}' for i in range(len(C.MIC_PORTS))]; r.remove('crown off: lift the 4 loose mic discs (count them)', D[0], T([(0, 0, 40), (0, 0, 0)], 385.0), ('crown',), also=tuple(D[1:])); g = ['crown'] + D
    r.remove('cameras, crown internals off first', 'shroud_rear', T(DOWN, 385.0), tuple(g), ride=CAMS, skip=('hw_fixed_heads', CI), also=('shroud_front',)); r.remove('e-stop', 'estop_frame', T(SHR, 385.0), tuple(g) + ('estop_blank',)); r.remove('e-stop, camera unit off', 'estop_frame', T(SHR, 385.0), tuple(g) + ('estop_blank', 'shroud_rear', 'shroud_front'), skip=CAMS)
    for k in ('led_rail_+Y', 'led_rail_-Y'): r.remove('LED, crown internals out first', k, T(RAIL, 385.0), tuple(g), skip=('coax', 'SMA plug', CI))
    g += ['estop_frame', 'estop_blank', 'led_rail_+Y', 'led_rail_-Y', 'shroud_rear', 'shroud_front']
    for k, b in (('tier_3', 580.0), ('tier_2', 580.0)): r.remove('lift from behind, panel and carriage covers on', k, T(TIER, b, 385.0), tuple(g), skip=(CI,)); g.append(k)
    r.remove('collar', 'collar', T(COL, 830.0, 1000.0), tuple(g) + ('lid', 'mast_boot', 'curtain_L', 'curtain_R', 'shell_L', 'shell_R') + DG); g += ['collar', 'lid', 'mast_boot', 'curtain_L', 'curtain_R', 'shell_L', 'shell_R'] + list(DG)
    r.remove('lift foot', 'tier_1', T([(-340, 0, 262), (0, 0, 262), (0, 0, 0)], 500.0), tuple(g), also=('skirt',)); g += ['tier_1', 'skirt', 'front_panel']      # 12-16: the skirt is screwed to tier 1 on the bench, on and off with it
    r.remove('lift foot', 'foot_bracket', T(FOOT, BMAX), tuple(g) + ('well_tray',), skip=('hw_fixed_heads', 'hw_fixed_shanks'))
if __name__ == '__main__':
    r = Rig(); build(r); a = r.bad; print('fitting: pairs in the way', a, 'in', len(r.log), 'moves, covers fitted', len(r.on), 'of', sum(m != 'lift' for m, v in r.PP.values()), flush=True)
    n = len(r.log); service(r); print('service: pairs in the way', r.bad - a, 'in', len(r.log) - n, 'moves'); json.dump(dict(fit=a, service=r.bad - a, moves=r.log, not_fitted=[k for k, (m, v) in r.PP.items() if m != 'lift' and k not in r.on]), open(os.path.join(H, 'out/fitting.json'), 'w'), indent=1, default=float)
    print('fitting + service: pairs in the way', r.bad)
