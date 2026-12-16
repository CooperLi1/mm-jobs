"""Light FEA (coarse P2 tets, cad/review/fea/fea_core.py) of the 2026-11-30 overhead stereo mount: mast (.250) + 2 gussets (.125) + camera
bracket (.190), bonded where they touch. Supports: the web's front face round the 2 rear-slot M8 (R 10) and the gusset feet round the 2
top-slot M8 (R 9). Load: an RBE2 master at the camera CG tied to the bracket plate under the board, 10 N in x / y / z in turn.
Out: stiffness, first-mode estimate (Rayleigh: tip mass + 0.24 x beam mass), 1 g sag, stress at a 50 N knock. Writes out/fea_mast.json.
Run ALONE (memory)."""
import os, sys, json, math, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FEA = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'review', 'fea'); sys.path.insert(0, FEA)
import g2 as G
OUT = os.path.join(HERE, 'out'); TMP = os.path.join(OUT, 'fea_mast'); os.makedirs(TMP, exist_ok=True)
names = ['mast', 'bracket']   # 2026-12-01: one .125 channel (feet folded), gussets / angles merged
paths = [os.path.join(TMP, n + '.step') for n in names]; META = os.path.join(TMP, 'meta.json')
RHO_AL, RHO_PETG = 2.68e-6, 1.27e-6
if len(sys.argv) > 1 and sys.argv[1] == 'export':      # stage 1 (cadquery venv): STEPs + masses + camera frame
    import cadquery as cq, sleeve2 as S
    K = S.camera_kit()
    for n, p_ in zip(names, paths): cq.exporters.export(K[n], p_)
    B, u, n = S._cam_frame()
    json.dump(dict(m_mast=K['mast'].val().Volume() * RHO_AL, m_br=K['bracket'].val().Volume() * RHO_AL, v_hood=K['hood'].val().Volume(),
                   B=list(B.toTuple()), u=list(u.toTuple()), n=list(n.toTuple())), open(META, 'w')); print('exported'); sys.exit(0)
import fea_core as fc                                   # stage 2 (review/fea venv: gmsh)
md = json.load(open(META)); m_mast, m_br = md['m_mast'], md['m_br']
m_tip = m_br + 0.045 + md['v_hood'] * RHO_PETG + 0.004            # bracket + AR0144 board / lens holders ~45 g + hood + standoffs
t0 = time.time(); p, t, vid, bbs = fc.mesh_step(paths, 4.0, hmin=2.0); print('mesh', t.shape[1], 'tets', round(time.time() - t0), 's', flush=True)
B, u, n = (np.array(md[k]) for k in ('B', 'u', 'n')); c = G.CAM; bc = c['bc']
cg = B + u * bc + n * (c['standoff'] + 8.0)
face_c = B + u * bc; nv = n
res = dict(mass_kg=dict(mast=round(m_mast, 3), bracket=round(m_br, 3), tip=round(m_tip, 3)), cases={})
for lab, F in (('x fore-aft', (10.0, 0, 0)), ('y lateral', (0, 10.0, 0)), ('z vertical', (0, 0, -10.0))):
    M = fc.Model(p, t, vid, '5052-H32')
    for s_ in (1, -1):
        M.fix(M.patch((259.0, s_ * 30.0, -20.0), (1, 0, 0), 10.0, 0.3), name='web front face at the rear-slot M8')
        M.fix(M.patch((G.MAST['foot']['m8'][0], s_ * G.MAST['foot']['m8'][1], 0.0), (0, 0, 1), 9.0, 0.3), name='channel foot at the top-slot M8')
    g = M.tie([M.patch(face_c, nv, 34.0, 0.4)], cg, F=F, name='camera on the bracket plate')
    M.solve(verbose=False); M.stress(); d = M.master[g][:3]; dm = float(np.linalg.norm(d)); k = 10.0 / dm
    vm, at, _ = M.peak(exclude_r=4.0)
    f = math.sqrt(k * 1000.0 / (m_tip + 0.24 * m_mast)) / (2 * math.pi)
    res['cases'][lab] = dict(disp_mm_at_10N=round(dm, 4), k_N_per_mm=round(k, 1), f1_Hz=round(f, 1), vm_MPa_at_50N=round(5 * vm, 1), at=[round(v, 1) for v in at])
    print(lab, res['cases'][lab], flush=True)
kz = res['cases']['z vertical']['k_N_per_mm']
res['sag_1g_mm'] = round((m_tip + 0.38 * m_mast) * 9.81 / kz, 4)
res['f1_min_Hz'] = min(v['f1_Hz'] for v in res['cases'].values())
res['yield_margin_50N'] = round(193.0 / max(v['vm_MPa_at_50N'] for v in res['cases'].values()), 1)
json.dump(res, open(os.path.join(OUT, 'fea_mast.json'), 'w'), indent=1); print(json.dumps(res), flush=True)
