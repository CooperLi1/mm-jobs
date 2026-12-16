"""FEA of V2 arm concept B parts with the V1 method (cad/arm_b/fea_b.run: bolted spiders, linearised read-out, margin = 193 / (Pm+Pb)).
Loads are V1's (loads_b point-mass chain = V1 masses, heavier than V2: conservative) and V1's criteria (pb.CRIT / loads_b.NEED).
Geometry: out/v2b_*.step + out/v2b_geom.json from arm_v2b.py (frame A, home pose; arm frame = frame A axes, origin at J2).
Simplifications (all conservative unless noted):
  * B2 (upper arm): U and cap FUSED into one solid = a perfectly joined seam (NOT conservative for the seam screws: checked by hand).
    Held on the J2 output + the J2 outboard support screw (fixed); J3 inboard support bearing pinned (translations) to the J3 load point.
  * B3 (forearm): one bent U (2 L-walls + top web, open bottom; V1 dogleg layering); fixed on the J3 output + the J3 inboard support bearing (BRG3) flange.
  * B1 (yoke): fixed on the J1 output (6 x M4 heads + boss annulus); load on the J2 rear-face spiders; run twice:
    YK2 = outboard bearing spiders pinned (translations) to the J2 master, YK1 = without it (the 1-bend L-yoke case).
usage: fea_v2b.py fuse (CadQuery python) ; fea_v2b.py B2 | B3 | B1 | B1L | B4 (FEA python)"""
import os, sys, json, math
part = sys.argv[1]
if part == 'fuse':                                       # run with the CadQuery python: U + cap -> one solid per link (before the FEA imports)
    import cadquery as cq
    O = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get('OUTD', 'out'))
    a = cq.importers.importStep(os.path.join(O, 'v2b_B1.step')).val(); b = cq.importers.importStep(os.path.join(O, 'v2b_B1o.step')).val()   # r6: yoke + cheek plate, bonded at the 6-screw overlap
    cq.exporters.export(cq.Workplane().add(a.fuse(b).clean()), os.path.join(O, 'fea_v2b_B1_fused.step'))
    for k in ('B2', 'B3'):                              # B3: dogleg U + bottom lid (R6)
        a = cq.importers.importStep(os.path.join(O, f'v2b_{k}u.step')).val(); b = cq.importers.importStep(os.path.join(O, f'v2b_{k}c.step')).val()
        cq.exporters.export(cq.Workplane().add(a.fuse(b).clean()), os.path.join(O, f'fea_v2b_{k}_fused.step'))
    sys.exit(0)
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ARM = os.path.join(HERE, '..', 'arm_b'); sys.path.insert(0, ARM)
import fea_b, pb, loads_b as LB
if os.environ.get('SPRING_J2'):                         # 2026-12-14 spring2 FEA (cloud_jobs/v2_arm_spring2_fea): J2 balancer max override (default pb 9.1 unchanged); fea_turret reads it at import (B1 PK2 / PKA2 / CR')
    pb.SPRING_J2 = float(os.environ['SPRING_J2']); print('SPRING_J2 override', pb.SPRING_J2, 'N.m', flush=True)
# 2026-12-12 Astra (stress review #5): the proximal support-bearing units (BRG3 on B3, BRG4 on B4) carry RADIAL load only (the KFL08 slides on its
# shank, its flange screws do not clamp rotation). They were fully fixed. Specs listed in RADIAL are fixed in x and z only (joint axes are along y). RADSUP_OLD=1 = old behaviour.
RADIAL = set()
if os.environ.get('MAT_SY'):     # 2026-12-13 user decision (A): 5052-H32 checked at the ASTM B209 minimum 159 MPa. Patches fea_b, fea_core and the TT readers in this process only.
    _sy = float(os.environ['MAT_SY']); fea_b.SY = _sy; _e, _nu, _ = fea_b.fc.MAT['5052-H32']; fea_b.fc.MAT['5052-H32'] = (_e, _nu, _sy); print('yield basis', _sy, 'MPa', flush=True)
_fc = fea_b.fc; _patch0, _fix0 = _fc.Model.patch, _fc.Model.fix
def _patch_r(self, c, a, R, tol, rin=0.0, cosmin=0.9):
    f = _patch0(self, c, a, R, tol, rin=rin, cosmin=cosmin)
    if tuple(np.round(np.asarray(c, float), 3)) in RADIAL: self._rad = getattr(self, '_rad', []) + [f]
    return f
def _fix_r(self, facets, comps=(0, 1, 2), name=''):
    if any(facets is f_ for f_ in getattr(self, '_rad', [])): comps = (0, 2); print('  radial-only support', len(facets), 'facets', flush=True)
    return _fix0(self, facets, comps=comps, name=name)
if not os.environ.get('RADSUP_OLD'): _fc.Model.patch, _fc.Model.fix = _patch_r, _fix_r
def radial(specs):
    for sp in specs: RADIAL.add(tuple(np.round(np.asarray(sp[0], float), 3)))
    return specs
if os.environ.get('HEAL'):                              # r5b: OCC healing on import (+ MeshAdapt 2D at HEAL=2) for STEPs gmsh rejects ('overlapping facets')
    import gmsh; _gi = gmsh.initialize
    def _init(*a_, **k_):
        _gi(*a_, **k_)
        for o_ in ('Geometry.OCCFixDegenerated', 'Geometry.OCCFixSmallEdges', 'Geometry.OCCFixSmallFaces', 'Geometry.OCCSewFaces'): gmsh.option.setNumber(o_, 1)
        if os.environ['HEAL'] == '2': gmsh.option.setNumber('Mesh.Algorithm', 1)
    gmsh.initialize = _init
if os.environ.get('SPLIT'):                             # r5b: mesh U + lid as two solids, fragmented = bonded (same as the fused seam), when gmsh rejects the fused STEP
    import fea_core as _fc; _ms = _fc.mesh_step
    def _ms2(paths, *a_, **k_):
        paths = [q_ for p_ in paths for q_ in ([p_.replace('fea_v2b_B3_fused', 'v2b_B3u'), p_.replace('fea_v2b_B3_fused', 'v2b_B3c')] if 'fea_v2b_B3_fused' in str(p_) else [p_])]
        r_ = list(_ms(paths, *a_, **k_)); r_[2] = r_[2] * 0; return tuple(r_)   # one material (5052) for both solids
    _fc.mesh_step = _ms2; fea_b.fc.mesh_step = _ms2
fea_b.OUT = os.path.join(HERE, 'out', 'fea')
def real_pin(cases, pin, x, yb, comps=(0, 2)):
    """2026-12-11 (C192): support bearing where it really is. Until now the support force acted at y 0 (41 mm inside the wall) and also locked y.
    Real: the KFL08 centre is at yb, outside the wall, and slides along the shank: radial (x, z) only. The master moves to yb, every case moment is carried over, the motor mount stays rigid."""
    m0 = np.array(cases['_master'], float); m1 = np.array([x, yb, m0[2]])
    for k, v in list(cases.items()):
        if not k.startswith('_'): cases[k] = (np.array(v[0], float), np.array(v[1], float) + np.cross(m0 - m1, np.array(v[0], float)), *v[2:])
    if os.environ.get('NOPIN'): cases['_master'] = tuple(m0); [cases.__setitem__(k, (v[0], v[1] - np.cross(m0 - m1, v[0]), *v[2:])) for k, v in list(cases.items()) if not k.startswith('_')]; print('no support'); return []      # motor bearing carries everything: equilibrium below yield = safe, whatever the support does
    cases['_master'] = tuple(m1); print('real pin: master', m0, '->', m1, flush=True); return [(pin[0][0], comps)]
if os.environ.get('TT3'): sys.path.insert(0, os.path.join(HERE, 'tt3')); import read3; read3.SY = fea_b.SY      # 2026-12-12: Astra-review TT reader (per-feature thickness, fixed sections, unmasked report)
elif os.environ.get('TTT'): sys.path.insert(0, HERE); import read2; read2.SY = fea_b.SY
if os.environ.get('PADS'):                              # screw-only seam model: force carried by each pad = volume average of the stress in the 0.5 gap layer
    import fea_core as _fp; _st = _fp.Model.stress; _G = json.load(open(os.path.join(HERE, os.environ.get('OUTD', 'out'), 'v2b_geom.json')))
    _nm = {'B1': 'YKP', 'B2': 'CAP', 'B3': 'LID'}[part]; _pts = [f for f in _G['FAST'] if f['name'] == _nm][0]['pts']; _rp = 8.0 if part == 'B1' else 5.0
    def _st2(self):
        _st(self); v = self.p[:, self.t]; vol = np.abs(np.einsum('ij,ij->j', v[:, 1] - v[:, 0], np.cross((v[:, 2] - v[:, 0]).T, (v[:, 3] - v[:, 0]).T).T)) / 6
        dof = (3 * self.nodes10.T[:, :, None] + np.arange(3)).reshape(self.t.shape[1], 10, 3); ue = self.u[dof]; sg = 0
        E_, nu_, _ = _fp.MAT[self.mats[0]]; la, mu = _fp.lame_parameters(E_, nu_); gg = _fp._grads(np.full(4, .25), self.gL)
        Gm = np.einsum('nai,naj->nij', ue, gg); ep = 0.5 * (Gm + Gm.transpose(0, 2, 1)); sg = 2 * mu * ep + la * np.trace(ep, axis1=1, axis2=2)[:, None, None] * np.eye(3)
        out = []
        for p_, a_ in _pts:
            d = np.hypot(self.cent[0] - p_[0], self.cent[2] - p_[2]); best = None
            for yc in _planes(p_, a_):
                m = (d < _rp + 0.3) & (np.abs(self.cent[1] - yc) < 0.25)
                dm = np.min([np.hypot(self.cent[0] - q_[0], self.cent[2] - q_[2]) for q_, _a in _pts], axis=0); ring = ((dm > _rp + 0.5) & (d < _rp + 2.0) & (np.abs(self.cent[1] - yc) < 0.2)).sum()      # the real gap has no metal around the pad
                if m.sum() < 8 or ring > 5: continue
                F = np.einsum('nj,n->j', sg[m][:, :, 1], vol[m]) / 0.5; best = F if best is None else best
            out.append([None if best is None else [round(float(np.hypot(best[0], best[2]))), round(float(best[1]))], [round(p_[0]), round(p_[2])]])
        print('  SEAMLOAD [shear N, axial N] per screw', out, flush=True)
    _SF = _G['B1'], _G['B2'], _G['B3']
    def _planes(p_, a_):                               # centre of the 0.5 gap under this screw
        s = 1 if a_[1] > 0 else -1; return [s_ for s_ in _PL]
    _PL = {'B1': [_G['B1']['co0'] - 0.25], 'B2': [_G['B2']['wi'][1] + o_ for o_ in (-0.25, 0.25)] + [_G['B2']['wo'][0] + o_ for o_ in (-0.25, 0.25)], 'B3': [_G['B3']['fi'][1] + o_ for o_ in (-0.25, 0.25)] + [_G['B3']['fo'][0] + o_ for o_ in (-0.25, 0.25)]}[part]
    _fp.Model.stress = _st2
O = os.path.join(HERE, os.environ.get('OUTD', 'out')); G = json.load(open(os.path.join(O, 'v2b_geom.json')))
if 'G0' in G and not os.environ.get('GRIP_OLD'): LB.GRIP_X = G['G0']['XR'] + 121.55      # 2026-12-12 Astra: the V2 grip point for EVERY part (was set only for B5/G0, so B1-B4 used pb.REACH)
Z2 = 162.2; X3 = pb.L1; X4 = pb.L1 + pb.L2; Z4 = Z2 + pb.RISE; X5 = X4 + pb.D45
RFP = [((v[0], v[1], v[2]), v[3], v[4]) for v in (tuple(map(float, q.split(','))) for q in os.environ.get('RFP', '').split(';') if q)]      # local mesh refinement: x,y,z,radius,size;...
H = float(os.environ.get('H', 2.4)); TAG = os.environ.get('TAG', '')
def spiders_y(pts, y, rin, rout, tol=0.15):           # head / contact annuli on a face normal to y
    return [((x, y, z), (0, 1, 0), rout, tol, rin) for x, z in pts]
def link_cases(s, extra):
    C = {}
    for c, need in LB.NEED.items():
        F, M = LB.wrench(c, s); C[c] = (F, M, need)
    for c in ('G1o', 'G1l', 'G2o', 'E1o', 'E1l'):
        if c.startswith('E') and s > pb.L1: continue
        F, M = LB.wrench(c, s, -1.0); C[c + '-'] = (F, M, LB.NEED[c])
    if s < pb.L1 + pb.L2 - 1e-6 and not os.environ.get('NO_G1P'):          # 2026-12-12 Astra: G1 'any pose incl. wrist pitch q4 +-90' (pb.CRIT['G1']); was only q4 = 0
        for c in ('G1o', 'G1l'):
            for q4 in (90.0, -90.0):
                for sg in (1.0, -1.0):
                    F, M = wrench_pitch(c, s, sg, q4); C['%s%+d%s' % (c, int(q4), '-' if sg < 0 else '')] = (F, M, LB.NEED[c])
    C.update(extra(s)); return C
def wrench_pitch(case, s, sign, q4):
    """loads_b.wrench with every point beyond J4 (x > L1 + L2, at z = RISE) turned by q4 about the J4 axis (arm-frame y): wrist pitched up (+) / down (-)."""
    pose, pl, gf, fx = dict(G1o=('overhead', 2.0, 1.0, 100.0), G1l=('level', 2.0, 1.0, 100.0))[case]
    x4 = pb.L1 + pb.L2; th = np.radians(q4)
    def pos(x):
        z = pb.RISE if x > pb.L1 + 1e-6 else 0.0
        if x <= x4: return np.array([x, 0.0, z])
        d = x - x4; return np.array([x4 + d * np.cos(th), 0.0, pb.RISE + d * np.sin(th)])
    pts = LB.points(s) + ([(pl, LB.GRIP_X)] if LB.GRIP_X > s else [])
    gv = np.array([0, 0, -LB.g * gf]) if pose == 'level' else np.array([-LB.g * gf, 0, 0])
    o = np.array([s, 0.0, pb.RISE if s > pb.L1 + 1e-6 else 0.0]); F = np.zeros(3); M = np.zeros(3)
    for m, x in pts:
        f = m * gv; F += f; M += np.cross(pos(x) - o, f)
    f = np.array([0, sign * fx, 0]); F += f; M += np.cross(pos(LB.GRIP_X) - o, f)
    return F, M

if part == 'B2':
    wi0, wi1 = G['B2']['wi']; wo0, wo1 = G['B2']['wo']
    fixed = [((0, wi0, Z2), (0, 1, 0), 24.0, 0.15, 12.0)] + spiders_y(G['B2']['j2_out'], wi1, 2.8, 4.3)
    _brp = spiders_y(G['B2']['brp'][:4], wo1, 2.3, 4.5)                 # t3d (Astra r3 #1): the 6808 is RADIAL-ONLY (slip fit d52.4 in BRP, no axial shoulder): x, z only; J2 + inboard take y. RAD6808_OLD=1 = old fully fixed (base)
    fixed += _brp if os.environ.get('RAD6808_OLD') else radial(_brp); print('6808 BRP support', 'FULL (base)' if os.environ.get('RAD6808_OLD') else 'RADIAL-ONLY x,z', flush=True)
    # rev 5: J2 outboard support = 6808 in the steel BRP, 4 x M4 csk through the wall (BRP + bearing + CORE + cheek = ground)
    pin = [([((X3, wi0, Z2), (0, 1, 0), 8.0, 0.15, 4.0)], (0, 1, 2))]   # J3 inboard support (BRG3 on the forearm): translations to the J3 load point
    tie = [((X3, wo0, Z2), (0, 1, 0), 38.0, 0.15, 31.5)] + spiders_y(G['B2']['j3_sh'], wo1, 2.3, 3.9)
    def extra(s):
        F, M = LB.wrench('S4', s); C = {}
        for nm, T, need in (('PK3', pb.FW_LIMIT['J3'], 1.5), ('PKA3', pb.DM['DM6248P']['peak'], 1.0)):
            C[nm] = (F, M + np.sign(M[1]) * np.array([0, T * 1e3, 0]), need)
        for nm, T, need in (('PK2', pb.FW_LIMIT['J2'], 1.5), ('PKA2', pb.DM['DMJ10010L']['peak'], 1.0)):
            C[nm] = (np.array([0, 0, -T * 1e3 / pb.L1]), np.zeros(3), need)       # J2 torque against an obstacle at J3
        return C
    cases = link_cases(X3, extra); cases['_master'] = (X3, 0, Z2)
    # fea_b.run meshes ONE step: fuse U + cap first
    f = os.path.join(O, 'fea_v2b_B2_fused.step')                                   # made by `fea_v2b.py fuse` (CadQuery venv)
    if not os.environ.get('PIN_OLD'): pin = real_pin(cases, pin, X3, G['B3']['fi'][0] - 6.0)      # BRG3 centre, on the outer face of the forearm wall
    tie2 = ()
    if os.environ.get('SPR2'):                          # spring 2 (spring2_v2b.py) on the B2u outer face; SPR2=1: r1 posts (12-14), SPR2=2: r2 lost-motion strap (12-15)
        # Force on link 2 at the hook toward A' (link 1, about J2 at al - q2), worst at q2 -10, applied to EVERY case (conservative: the spring is slack from
        # q2 ~20 / ~33) plus a spring-only case SPR2; the job also runs the same mesh without SPR2.
        if os.environ['SPR2'] in ('1', '3'):            # r1 (mode 3 reuses its annuli, then overrides point / force below): post B' (112, w 65.25, z +4), A' r 33 / 117, 266 N, SB2 on CAPX x85 / x150 + PBT
            Fs = float(os.environ.get('SPR2_F', 266.0)); q_ = math.radians(117.0 + 10.0); ax_, az_ = 33.0 * math.cos(q_), 33.0 * math.sin(q_); hx_, hz_, hw_ = 112.0, 4.0, 65.25
            capx_ = [(85.0, 187.27), (150.0, 187.27)]
        else:                                           # r2: strap at its stop, hook H0 (120, +10), loop w ~64.5; A' r 26 / 118; 316 N = 1.1 x the nominal F2max 287
            Fs = float(os.environ.get('SPR2_F', 316.0)); q_ = math.radians(118.0 + 10.0); ax_, az_ = 26.0 * math.cos(q_), 26.0 * math.sin(q_); hx_, hz_, hw_ = 120.0, 10.0, 64.5
            capx_ = [(150.0, 187.27), (205.0, 187.27)]  # SB2 on CAPX x150 / x205 + PBT; the strap and the 2 guide columns are inside the rigid group
        d_ = np.array([ax_ - hx_, 0.0, az_ - hz_]); F2 = Fs * d_ / np.linalg.norm(d_)
        if os.environ['SPR2'] == '3':                   # 2026-12-15 t3 (approved spring 2, coordinator): B' (122.0, w 65.25, z 176.2), 304 N along (-1.000, 0, 0.006) at q2 -10; SB2 on CAPX x85 / x150 + PBT (as r1)
            Fs = float(os.environ.get('SPR2_F', 304.0)); hx_, hz_, hw_ = float(os.environ.get('SPR2_HX', 122.0)), float(os.environ.get('SPR2_HZ', 14.0)), float(os.environ.get('SPR2_HW', 65.25))
            d_ = np.array([float(os.environ.get('SPR2_DX', -1.0)), 0.0, float(os.environ.get('SPR2_DZ', 0.006))]); F2 = Fs * d_ / np.linalg.norm(d_); capx_ = [(85.0, 187.27), (150.0, 187.27)]
        tie2 = spiders_y(capx_, wo1, 1.7, 4.5) + spiders_y([(106.0, 138.2)], wo1, 2.25, 5.5)
        for k_, v_ in list(cases.items()):
            if not k_.startswith('_'): cases[k_] = (v_[0], v_[1], v_[2], F2, np.zeros(3))
        cases['SPR2'] = (np.zeros(3), np.zeros(3), 1.5, F2, np.zeros(3)); cases['_master2'] = (hx_, hw_, Z2 + hz_)
        print('SPR2', os.environ['SPR2'], 'spring-2 load F2', F2.round(1), 'N at', cases['_master2'], 'on 3 screw annuli at w', wo1, capx_, flush=True)
    if os.environ.get('SPR2') in ('4', '5'):            # 2026-12-15 t3b: spring 1 (4) / spring 1 + spring 2 as ONE rigid group (5) in the tie2 slot (fea_b has one extra group)
        # spring 1 on link 2: post B (123.25, w SPW -13.5, z 137.70), d8 shank tapped in PBT (+ PBS) on the B2u wall inner face, shoulder in the B2c d8.2 hole.
        # Worst 365 N (coordinator) toward post A; direction at q2 -15 (max extension, Fmax of the r1 posts): (-0.953, 0, 0.302) = 162.4 deg in xz.
        P1 = np.array([float(os.environ.get('SPR1_X', 123.25)), float(os.environ.get('SPR1_W', -13.5)), float(os.environ.get('SPR1_Z', 137.70))])
        d1 = np.array([float(os.environ.get('SPR1_DX', -0.953)), 0.0, float(os.environ.get('SPR1_DZ', 0.302))]); F1 = float(os.environ.get('SPR1_F', 365.0)) * d1 / np.linalg.norm(d1)
        wi1_ = G['B2']['wi'][1]
        tie2 = spiders_y([(106.0, 138.2)], wo0, 2.25, 6.0) + spiders_y([(P1[0], P1[2])], wo0, 2.0, 10.0) + spiders_y([(P1[0], P1[2])], wi1_, 4.2, 8.0)   # PBT M4 + PBT seat on the wall inner face; B2c d8.2 hole rim
        Fg, Mg = F1.copy(), np.zeros(3)
        if os.environ['SPR2'] == '5':                   # + spring 2 (mode-3 point / load / SB2 annuli), its moment carried about the post-B master (N.mm)
            P2 = np.array([float(os.environ.get('SPR2_HX', 122.0)), float(os.environ.get('SPR2_HW', 65.25)), Z2 + float(os.environ.get('SPR2_HZ', 14.0))])
            d2 = np.array([float(os.environ.get('SPR2_DX', -1.0)), 0.0, float(os.environ.get('SPR2_DZ', 0.006))]); F2b = float(os.environ.get('SPR2_F', 304.0)) * d2 / np.linalg.norm(d2)
            tie2 = tie2 + spiders_y([(85.0, 187.27), (150.0, 187.27)], wo1, 1.7, 4.5) + spiders_y([(106.0, 138.2)], wo1, 2.25, 5.5)
            Fg = Fg + F2b; Mg = np.cross(P2 - P1, F2b)
        cases.pop('SPR2', None)
        for k_, v_ in list(cases.items()):
            if not k_.startswith('_'): cases[k_] = (v_[0], v_[1], v_[2], Fg, Mg)
        cases['SPR' + ('1' if os.environ['SPR2'] == '4' else '12')] = (np.zeros(3), np.zeros(3), 1.5, Fg, Mg); cases['_master2'] = tuple(P1)
        print('SPR2', os.environ['SPR2'], 'spring group F', Fg.round(1), 'N, M', Mg.round(0), 'N.mm at', tuple(P1), flush=True)
    if os.environ.get('SPR2') in ('6', '7'):            # 2026-12-15 t3c (Astra r2 #5): spring-1 post B carried by PBT / PBS ONLY (B2c d8.2 rim free: d8 in d8.2, 0.10 radial play)
        # t3d: 377.4 N (spring-1 max, coordinator 12-15); PBS now .250 (shoulder seat w 6.45, lever to the loop 19.95); load point unchanged (loop plane w -13.5).
        # Post B = cantilever from the PBT tap / PBS seat; 365 N at the loop plane (123.25, w -13.5, z 137.70) along (-0.953, 0, 0.302) (q2 -15).
        # Moment at the wall inner face (w 19.15): r x F = (-3.6, 0, -11.4) N.m: the PBT +x end (x 123..138) lifts, its -x end (x 100..106) bears.
        # Plate PBT x 100..138.4, z 130.2..155.9 on the wall inner face; PBS under it; ONE M4 at PBTH (106, 138.2), head on the B2u OUTER face (w 23.9).
        # 6 = PRYING BOUND: the group grips only the M4 head annulus (outer face, r 2.25..3.8) + a 3 mm strip at the PBT -x edge on the inner face
        #     (x 100..103; circles r 1.5 every 2.5 in z, the ones over the LS2 slot find no facets and drop) = tension at the M4, compression at the edge.
        # 7 = BONDED FOOTPRINT: the whole PBT footprint on the inner face (r 3 circles on a 5 mm grid) + the M4 head annulus (optimistic counterpart).
        P1 = np.array([float(os.environ.get('SPR1_X', 123.25)), float(os.environ.get('SPR1_W', -13.5)), float(os.environ.get('SPR1_Z', 137.70))])
        d1 = np.array([float(os.environ.get('SPR1_DX', -0.953)), 0.0, float(os.environ.get('SPR1_DZ', 0.302))]); Fg = float(os.environ.get('SPR1_F', 377.4)) * d1 / np.linalg.norm(d1); Mg = np.zeros(3)
        PBTW_R = float(os.environ.get('PBTW_R', 3.8)); head = spiders_y([(106.0, 138.2)], wo1, 2.25, PBTW_R)   # t3g (Astra r6 #2): rigid washer footprint on the B2u outer face (ISO 7089 M4 R4.5; ISO 7093 R6)
        print('PBTw load patch R', PBTW_R, '(rin 2.25)', flush=True)
        X0_ = float(os.environ.get('PBT_X0', 100.0)); print('PBT -x edge x', X0_, '(t3e: 100 = as ordered; 92 = fallback PBT grown in -x)', flush=True)
        CLIP_ = set()
        if os.environ.get('PBT_CLIP'):   # t3g (Astra r6 #2): compression patches keep only facets inside the real PBT outline x X0..138.4, z 130.2..155.9, R4 corners
            def _in_pbt(x, z, x0=X0_, x1=138.4, z0=130.2, z1=155.9, r=4.0):
                cx = np.clip(x, x0 + r, x1 - r); cz = np.clip(z, z0 + r, z1 - r)
                return (x >= x0) & (x <= x1) & (z >= z0) & (z <= z1) & ((x - cx) ** 2 + (z - cz) ** 2 <= r * r + 1e-9)
            _pp_ = _fc.Model.patch
            def _patch_clip(self, c, a, R, tol, rin=0.0, cosmin=0.9):
                f = _pp_(self, c, a, R, tol, rin=rin, cosmin=cosmin)
                if tuple(np.round(np.asarray(c, float), 3)) in CLIP_ and len(f):
                    pos = np.nonzero(np.isin(self.bf, f))[0]; k = _in_pbt(self.bc[0, pos], self.bc[2, pos])
                    print('  PBT-clip patch (%.1f, %.1f): kept %d of %d facets' % (c[0], c[2], int(k.sum()), len(pos)), flush=True); f = self.bf[pos[k]]
                return f
            _fc.Model.patch = _patch_clip; print('PBT outline clip ON x', X0_, '..138.4 z 130.2..155.9 R4', flush=True)
        if os.environ['SPR2'] == '6':
            pts_ = [(X0_ + 1.5, 131.5 + 2.5 * k_) for k_ in range(10)]; tie2 = head + spiders_y(pts_, wo0, 0.0, 1.5)
        else:
            pts_ = [(x_, z_) for x_ in np.arange(X0_ + 3.0, 137.0, 5.0) for z_ in np.arange(133.0, 155.0, 5.0) if math.hypot(x_ - 106.0, z_ - 138.2) > 5.0 and math.hypot(x_ - P1[0], z_ - P1[2]) > 1.0]
            tie2 = head + spiders_y(pts_, wo0, 0.0, 3.0)
        if os.environ.get('PBT_BOND_R'):   # t3h J3 bound: preloaded joint closed round the bolt -> PBT bonded to B2u in a disc r PBT_BOND_R round the PBTw axis (clipped to the PBT outline), prying contact elsewhere
            _bd = spiders_y([(106.0, 138.2)], wo0, 2.25, float(os.environ['PBT_BOND_R'])); tie2 = tie2 + _bd; CLIP_.update(tuple(np.round(np.asarray(s_[0], float), 3)) for s_ in _bd)
            print('PBT bonded disc r', float(os.environ['PBT_BOND_R']), 'round PBTw on the wall inner face (clipped to the PBT outline) + prying contact elsewhere', flush=True)
        CLIP_.update(tuple(np.round(np.array([x_, wo0, z_], float), 3)) for x_, z_ in pts_)
        cases.pop('SPR2', None)
        # t3e (Astra r5 #2): SPR1_POSE=1 -> each case gets the spring-1 force of ITS pose: spring_check curve (arm_v2b: 81046CS Fi 120.1 + k 8.756 x (L - 119), 0 when slack),
        # scaled so its max over q2 -15..190 (329.9 N at q2 -15) = SPR1_F 377.4; direction B -> A(q2) in the link-2 frame (post A turns by -q2 about J2).
        # level cases (S4, CR, G1l*, E1l*, PK3, PKA3: link 2 horizontal) q2 = SPR1_QLEVEL (0); overhead (G1o*, G2o*, E1o*) q2 = 90 (slack -> 0 N);
        # PK2 / PKA2 (J2 against an obstacle, any pose) and the spring-only case SPR1 at the stretched worst q2 = -15 (377.4 N).
        def f1_(q_):
            sp_ = G['SPRING']; d_ = math.radians(sp_['alpha'] - q_); a_ = np.array([sp_['a'] * math.cos(d_), sp_['a'] * math.sin(d_)]); b_ = np.array([sp_['B'][0], sp_['B'][1] - Z2])
            L_ = float(np.linalg.norm(a_ - b_)); x_ = L_ - 119.0; return (120.1 + 8.756 * x_ if x_ > 0 else 0.0), (a_ - b_) / L_
        Fsc_ = max(f1_(q_)[0] for q_ in range(-15, 191)); P1[0], P1[2] = G['SPRING']['B'][0], G['SPRING']['B'][1]
        def fq_(q_):
            m_, d_ = f1_(q_); return float(os.environ.get('SPR1_F', 377.4)) * m_ / Fsc_ * np.array([d_[0], 0.0, d_[1]])
        QL_ = float(os.environ.get('SPR1_QLEVEL', 0.0))
        def q2_(k_):
            if k_.startswith(('G1o', 'G2o', 'E1o')): return 90.0
            if k_.startswith(('PK2', 'PKA2', 'SPR1')): return -15.0
            return QL_
        for k_, v_ in list(cases.items()):
            if k_.startswith('_'): continue
            Fk_ = fq_(q2_(k_)) if os.environ.get('SPR1_POSE') else Fg
            cases[k_] = (v_[0], v_[1], v_[2], Fk_, Mg); print('SPR1 case %-8s q2 %6.1f F %s |F| %.1f' % (k_, q2_(k_) if os.environ.get('SPR1_POSE') else -15.0, np.round(Fk_, 1), np.linalg.norm(Fk_)), flush=True)
        Fg = fq_(-15.0) if os.environ.get('SPR1_POSE') else Fg
        cases['SPR1'] = (np.zeros(3), np.zeros(3), 1.5, Fg, Mg); cases['_master2'] = tuple(P1)
        print('SPR1 pose-consistent', bool(os.environ.get('SPR1_POSE')), 'curve max', round(Fsc_, 1), 'N -> scaled to', os.environ.get('SPR1_F', 377.4), 'level q2', QL_, flush=True)
        print('SPR2', os.environ['SPR2'], 'post-B-only group F', Fg.round(1), 'N at', tuple(P1), 'patches', len(tie2), flush=True)
    if os.environ.get('SEC_X') and os.environ.get('TT3'):   # t3e (Astra r5 #2): fixed wall-normal sections at the PBT-side spot, pb.py-style Pm+Pb through the 4.75 wall
        _sx = [float(v_) for v_ in os.environ['SEC_X'].split(',')]; _sz = [float(v_) for v_ in os.environ.get('SEC_Z', '140.0,142.0,143.4').split(',')]; _st0 = fea_b.fc.Model.stress
        _sp = [(x_, z_) for x_ in _sx for z_ in _sz] + [tuple(map(float, q_.split(','))) for q_ in os.environ.get('SEC_PTS', '').split(';') if q_]   # t3g: + explicit x,z points
        if os.environ.get('SEC_RIM'): _rr = float(os.environ.get('PBTW_R', 3.8)) + 0.5; _sp += [(round(106.0 + _rr * math.cos(math.radians(a_)), 2), round(138.2 + _rr * math.sin(math.radians(a_)), 2)) for a_ in range(0, 360, 30)]
        def _st_sec(self):
            r_ = _st0(self)
            if not hasattr(self, '_et'): from scipy.spatial import cKDTree as _KD; self._et = _KD(self.cent.T)
            best_ = None
            for x_, z_ in _sp:
                if True:
                    val_ = None
                    for e_ in (0.02, 0.1, 0.25):
                        ys_ = np.linspace(wo0 + e_, wo1 - e_, 17); pt_ = np.c_[np.full(17, x_), ys_, np.full(17, z_)]; el_, w_ = read3.locate(self, pt_)
                        if (el_ >= 0).all(): val_ = read3.linearise(ys_, read3.ps(self, el_, w_)); break
                    if val_ is None: print('  SEC (%.1f, %.1f) none' % (x_, z_)); continue
                    print('  SEC (%.1f, %.1f) Pm+Pb %.1f margin %.2f' % (x_, z_, val_, fea_b.SY / val_))
                    if best_ is None or val_ > best_[0]: best_ = (val_, x_, z_)
            print('  SECMAX', round(fea_b.SY / best_[0], 2) if best_ else None, 'at', best_[1:] if best_ else None, flush=True)
            for nm_, mp_ in [(q_.split('@')[0], tuple(map(float, q_.split('@')[1].split(',')))) for q_ in os.environ.get('MASK_P', '').split(';') if q_]:   # t3g: name@x,y,z,r search ball
                ids_ = self._et.query_ball_point(mp_[:3], mp_[3])
                if not ids_: print('  MASKCHK %s empty' % (mp_,)); continue
                i_ = ids_[int(np.argmax(self.vm[ids_]))]; dc_ = float(self._dc[i_]) if hasattr(self, '_dc') else float('nan')
                ex_ = max(3.0, min(float(v_) for v_ in (os.environ.get('TTS') or os.environ.get('TTT') or '6.35').split(',')))
                rd_ = read3.readings(self, self.cent[:, i_], sorted(set(map(float, (os.environ.get('TTS') or os.environ.get('TTT') or '6.35').split(',')))))
                ln_ = max((q_['stress'] for q_ in rd_), default=None)
                print('  MASKCHK [' + nm_ + '] (%.1f, %.1f, %.1f) r %.1f: peak %.1f MPa (peak margin %.2f) at %s, dist to constrained/rigid node %.2f, mask EX %.2f -> %s; unmasked Pm+Pb %s' % (
                    *mp_, float(self.vm[i_]), fea_b.SY / float(self.vm[i_]), np.round(self.cent[:, i_], 1).tolist(), dc_, ex_, 'MASKED by TT3' if dc_ <= ex_ else 'NOT masked (in TT3 ranking)',
                    ('%.1f (margin %.2f)' % (ln_, fea_b.SY / ln_)) if ln_ else 'none'), flush=True)
            return r_
        fea_b.fc.Model.stress = _st_sec; print('SEC wall-normal sections x', _sx, 'z', _sz, '+ points', len(_sp) - len(_sx) * len(_sz), 'w', wo0, '..', wo1, flush=True)
    fea_b.run('v2b_B2' + TAG, f, G['TL'], fixed, tie, cases, pin=pin, h=H, refine=RFP, tie2=tie2)
elif part == 'B3':
    fo0, fo1 = G['B3']['fo']; u = G['B3']['u']
    fixed = [((X3, fo0, Z2), (0, 1, 0), 19.0, 0.15, 10.0)] + spiders_y(G['B3']['j3_out'], fo1, 2.3, 3.9)
    fi0 = G['B3']['fi'][0]
    fixed += radial([((X3, fi0, Z2), (0, 1, 0), 18.0, 0.15, 9.0)] + spiders_y(G['B3']['brg3'], fi0, 2.0, 3.6))   # J3 inboard bearing unit on the outer face (screw into B2u = ground here)
    tie = [((X4, fo0, Z4), (0, 1, 0), 38.0, 0.15, 31.5)] + spiders_y(G['B3']['j4_sh'], fo1, 2.3, 3.9)
    pin = [([((X4, fi0, Z4), (0, 1, 0), 8.0, 0.15, 4.0)], (0, 1, 2))]   # J4 inboard support (BRG4 on the B4 clevis): translations to the J4 load point
    L3 = G['B3']['L3']; n = np.array([-u[1], 0, u[0]])
    def extra(s):
        F, M = LB.wrench('S4', s); C = {}
        for nm, T, need in (('PK4', pb.FW_LIMIT['J4'], 1.5), ('PKA4', pb.DM['DM6248P']['peak'], 1.0)):
            C[nm] = (F, M + np.sign(M[1] if M[1] else 1) * np.array([0, T * 1e3, 0]), need)
        for nm, T, need in (('PK3', pb.FW_LIMIT['J3'], 1.5), ('PKA3', pb.DM['DM6248P']['peak'], 1.0)):
            C[nm] = (-n * T * 1e3 / L3, np.zeros(3), need)                       # J3 torque against an obstacle at J4
        return C
    cases = link_cases(X4, extra); cases['_master'] = (X4, 0, Z4)
    f = os.path.join(O, 'fea_v2b_B3_fused.step')                                   # dogleg U + bottom lid, fused (perfect seam)
    if not os.environ.get('PIN_OLD'): pin = real_pin(cases, pin, X4, G['B4']['il'][0] - 6.0)      # BRG4 centre, on the outer face of the B4 inboard leg
    fea_b.run('v2b_B3' + TAG, f, G['B3'].get('t', G['TL']), fixed, tie, cases, pin=pin, h=H, refine=RFP)
elif part in ('B1', 'B1L'):
    import fea_turret as FT
    g1 = G['B1']; zb0, zb1 = g1['zb0'], g1['zb1']
    ZH1 = zb1 + float(os.environ.get('B1DBL_T', 0.0))     # 2026-12-13 B1 G2o fix study: with a doubler on top of the base (diag/b1_dbl.py) the J1 screw heads sit on the doubler top
    fixed = [((0, 0, zb0), (0, 0, 1), 19.0, 0.15, 6.0)] + [((x, y, ZH1), (0, 0, 1), 3.9, 0.15, 2.3) for x, y in
             [(12.5 * math.cos(math.radians(60 * k)), 12.5 * math.sin(math.radians(60 * k))) for k in range(6)]]
    tie = [((0, g1['ci1'], Z2), (0, 1, 0), 60.0, 0.15, 47.0)] + spiders_y(g1['j2_rear'], g1['ci0'], 2.3, 3.9)
    pin = [(spiders_y(g1['brg'], g1['co1'], (3.4 if len(g1['brg']) == 6 and abs(math.hypot(g1['brg'][0][0], g1['brg'][0][1] - Z2) - 12.5) < 0.1 else 2.0), (5.6 if abs(math.hypot(g1['brg'][0][0], g1['brg'][0][1] - Z2) - 12.5) < 0.1 else 3.6)), (0, 1, 2))] if part == 'B1' else []   # 2026-12-14 ADP merge: M6 washer annuli (r 3.4..5.6) on the r12.5 CORE6 holes
    cases = {}
    for n_, (F_, M_, need_, pose_, gf_) in FT.j2_cases().items():
        Fy, My = FT.yk_case(F_, M_, gf_); cases[n_] = (Fy, My, need_)      # + J10010L weight on the inboard cheek (as V1 YK)
    cases['_master'] = (0, 0, Z2)
    _c6808 = (0, 1, 2) if os.environ.get('RAD6808_OLD') else (0, 2); print('6808 B1 pin comps', _c6808, 'FULL (base)' if os.environ.get('RAD6808_OLD') else 'RADIAL-ONLY x,z', flush=True)   # t3d (Astra r3 #1)
    if pin and not os.environ.get('PIN_OLD'): pin = real_pin(cases, pin, 0.0, G['B2']['wo'][0] - 3.5, _c6808)      # 6808 centre; both rings are held, so it also carries y
    fea_b.run('v2b_' + part + TAG, (os.environ.get('B1STEP') or os.path.join(O, 'fea_v2b_B1_fused.step' if part == 'B1' else 'v2b_B1.step')), 6.35, fixed, tie, cases, pin=pin, h=float(os.environ.get('H', 2.8)), refine=RFP if RFP else ([((sx * float(os.environ['NX1']), 23.0, 71.7), 9.0, float(os.environ['RF'])) for sx in (-1, 1)] if os.environ.get('RF') else ()))   # 2026-12-13 s17b: RFP spheres win over RF/NX1
elif part == 'B4':
    g4 = G['B4']; wb0, wb1 = g4['wb']; zf0, zf1 = g4['zf']; il0 = g4['il'][0]
    fixed = [((X4, wb0, Z4), (0, 1, 0), 19.0, 0.15, 10.0)] + spiders_y(g4['j4_out'], wb1, 2.3, 3.9)
    fixed += radial([((X4, il0, Z4), (0, 1, 0), 18.0, 0.15, 9.0)] + spiders_y(g4['brg4'], il0, 2.0, 3.6))   # J4 support bearing unit on the inboard leg (screw into B3u = ground here)
    tie = [((X5, 0, zf0), (0, 0, 1), 28.0, 0.15, 16.0)] + [((x, y, zf1), (0, 0, 1), 3.0, 0.15, 1.8) for x, y in g4['j5_rear']]
    def extra(s):
        F, M = LB.wrench('S4', s); C = {}
        for nm, T, need in (('PK5', pb.FW_LIMIT['J5'], 1.5), ('PKA5', pb.DM['DM4340P']['peak'], 1.0)):
            C[nm] = (F, M + np.array([0, 0, T * 1e3]), need)
        for nm, T, need in (('PK4', pb.FW_LIMIT['J4'], 1.5), ('PKA4', pb.DM['DM6248P']['peak'], 1.0)):
            C[nm] = (np.array([0, 0, -T * 1e3 / pb.D45]), np.zeros(3), need)      # J4 torque against an obstacle at J5
        return C
    cases = link_cases(X5, extra); cases['_master'] = (X5, 0, Z4)
    fea_b.run('v2b_B4' + TAG, os.path.join(O, 'v2b_B4.step'), g4['t'], fixed, tie, cases, h=float(os.environ.get('H', 2.2)), refine=RFP)      # 2026-12-12 Astra: RFP was ignored for B4
elif part in ('B5', 'G0'):
    # rev 3 wrist (2026-12-07): masses re-placed in the V2 positions (arm frame x = V1 x); V1 gripper 0.703 kg + hat surplus 0.12 kg.
    gg = G['G0']; g5 = G['B5']
    GX = gg['XR'] + 121.55                                       # grip point: V1 offset from the gripper 4310 rear face (794.25 - 672.70)
    LB.GRIP_X = GX
    def xface(x, pts, rin, rout): return [((x, y, z), (1, 0, 0), rout, 0.15, rin) for y, z in pts]
    if part == 'G0':
        LB.MASS = {6: [(0.703 + 0.12, gg['XR'] + 74.29)]}
        X6F = gg['X6F']; th = gg['t']
        fixed = [((X6F, 0, Z4), (1, 0, 0), 17.5, 0.15, 5.0)] + xface(X6F + th, gg['j6_out'], 1.8, 3.0)
        tie = xface(gg['XBP'], gg['taps'], 1.3, 4.5)                                  # gripper base plate clamped by the 4 rail screws
        def extra(s):
            F, M = LB.wrench('S4', s); C = {}
            for nm, T, need in (('PK6', pb.FW_LIMIT['J6'], 1.5), ('PKA6', pb.DM['DM4310P']['peak'], 1.0)):
                C[nm] = (F, M + np.array([T * 1e3, 0, 0]), need)
            return C
        cases = link_cases(X6F, extra); cases['_master'] = (X6F, 0, Z4)
        fea_b.run('v2b_G0' + TAG, os.path.join(O, 'v2b_G0.step'), th, fixed, tie, cases, h=float(os.environ.get('H', 2.0)))
    else:
        LB.MASS = {5: [(0.10, X5 + 20.0), (pb.DM['DM4310P']['mass'], 675.9 + g5['reach_delta'])], 6: [(0.703 + 0.12, gg['XR'] + 74.29)]}
        t5 = g5['t']; o5z = g5['o5z']; xr6 = g5['xr6']
        fixed = [((X5, 0, o5z), (0, 0, 1), 13.5, 0.15, 5.0)] + [((x, y, o5z - t5), (0, 0, 1), 3.0, 0.15, 1.8) for x, y in g5['j5_out']]
        tie = [((xr6, 0, Z4), (1, 0, 0), 28.0, 0.15, 7.0)] + xface(xr6 - t5, g5['j6_rear'], 1.8, 3.0)
        def extra(s):
            F, M = LB.wrench('S4', s); C = {}
            for nm, T, need in (('PK5', pb.FW_LIMIT['J5'], 1.5), ('PKA5', pb.DM['DM4340P']['peak'], 1.0)):
                C[nm] = (F, M + np.array([0, 0, T * 1e3]), need)
            for nm, T, need in (('PK6', pb.FW_LIMIT['J6'], 1.5), ('PKA6', pb.DM['DM4310P']['peak'], 1.0)):
                C[nm] = (F, M + np.array([T * 1e3, 0, 0]), need)
            return C
        cases = link_cases(X5, extra); cases['_master'] = (X5, 0, Z4)                # M is about the cut at X5 (as B4)
        fea_b.run('v2b_B5' + TAG, os.path.join(O, 'v2b_B5.step'), t5, fixed, tie, cases, h=float(os.environ.get('H', 1.6)))
