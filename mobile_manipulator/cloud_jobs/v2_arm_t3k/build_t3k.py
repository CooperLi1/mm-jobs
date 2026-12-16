"""T3K builder (JOB.md, written in stage SA 2026-12-15): geometry check, seam pads, PBC offsets, gmsh fragments, meshes, .inp writer, cases_t3k.json.
usage (from this folder; run.sh sets PYTHONPATH / copies as T3H):
  python3 build_t3k.py cases                               -> out/cases_t3k.json (26 cases, T3H link_cases + extra + wrench_pitch + real_pin + spring)
  python3 build_t3k.py seam [R]                            -> out/geom/B2_seam_R<R>.step (T3H seam_fuse.py B2 branch, verbatim logic; R 5 default, 3 = S2g)
  python3 build_t3k.py geocheck <dir with T3H v2b_B2u.step, v2b_B2c.step>   -> volume outside x 60..170, z 115..200 (< 1 mm3)
  python3 build_t3k.py mesh <level SM|W1|W2|W3> <g> [R]    -> out/mesh/<level>_g<g>[_R3].npz (+ .log line with dofs)
  python3 build_t3k.py inp <mesh tag> <job> <kind J0|J2|RUN> [key=val ...]  -> out/jobs/<job>/<job>.inp (+ meta.json)
     keys: case=SPR1 combo=LLL ncyc=3 p15=1 lam=1e6 knf=1.0 dT=<json per bolt> chain=SPR1,S4,...
Preload method: axial-only thermal shrink of a 1 mm shank band (JOB.md fallback). Reason: ccx 2.21 accepts *PRE-TENSION SECTION on C3D10, but in
the SA test (clamped C3D10 bar, 1000 N pretension) the bar carried 64.8 N (6.5 %): the C3D10 pretension MPC is not usable (see RESULT_SA.md)."""
import os, sys, json, math, time
import numpy as np
J = os.path.dirname(os.path.abspath(__file__)); MM = os.path.abspath(os.path.join(J, '..', '..')); INP = os.path.join(J, 'inputs')
OUT = os.environ.get('T3K_OUT', os.path.join(J, 'out')); os.makedirs(OUT, exist_ok=True)
G = json.load(open(os.path.join(INP, 'v2b_geom.json')))
Z2 = 162.2
# ------------------------------------------------------------------ fixed design data (JOB.md "Frame and geometry", "Fasteners")
PAX = (123.25, 137.70)                          # post B axis (x, z)
M4X = [(73.0, 138.2), (89.5, 138.2), (106.0, 138.2), (140.5, 138.2)]
M5X = [(110.0, 132.0), (132.4, 132.0)]
Y_PBS0, Y_PBT0, Y_WALL_U = 6.45, 12.8, 19.15     # PBS -y face (seat), PBT/PBS plane, B2u inner face
Y_U_OUT, Y_C_IN, Y_C_OUT, Y_PBC1 = 23.9, -33.25, -38.0, -30.075
POST = dict(head=(-49.05, -43.55, 6.5), sh_r=7.951 / 2, brk=0.15, seat_r_in=6.427 / 2, neck_r=2.2, neck_y1=6.45 + 2.5, fil=0.53,
            d3=4.773, pilot=5.16, Le=3.40, band=(10.4, 11.4), neck_mid=7.70)
M4 = dict(head=(24.7, 26.9, 3.8), wash=(23.9, 24.7, 2.15, 4.5), d3=3.141, pilot=3.41, Le=4.95, band=(21.0, 22.0))
M5 = dict(flange=(-40.75, -38.0, 9.99 / 2), d=5.0, d3=4.019, pilot=4.32, y_eng=-32.85, band=(-36.1, -35.1), y_sh=-33.35)
ANG_PUSH = 342.4; C_RAD = (8.2 - 7.951) / 2
def pbc_offset(g):
    e = C_RAD - g; a = math.radians(ANG_PUSH); return e * math.cos(a), e * math.sin(a)
GVAR = {0.02: (0.0996, -0.0316), 0.0: (0.1187, -0.0377), 0.05: (0.0710, -0.0225), -0.005: (0.1234, -0.0392)}   # JOB.md table (checked in cases)
PRE = dict(P=dict(L=1016.0, H=6949.0), S=dict(L=1302.0, H=5300.0), C=dict(L=853.0, H=5653.0)); SNUG = 50.0
MAT = {'AL': (70300.0, 0.33, None), 'SS': (193000.0, 0.29, (205.0, 515.0, 0.40)), 'ST': (205000.0, 0.29, None)}
KN = {('ST', 'ST'): 1.0e7, ('ST', 'SS'): 1.0e7, ('SS', 'SS'): 1.0e7, ('ST', 'AL'): 3.5e6, ('SS', 'AL'): 3.5e6}
MU = 0.15; LAM = 1.0e6
# mesh sizes per level (JOB.md "Mesh"); SM = SA smoke-test level (coarser than W1, NOT a spec level)
SIZES = {'SX': dict(far=10.0, box=8.0, bulk=5.0, gate=4.0, contact=1.6, seat=0.45, neck=0.45, thread=1.6),
         'SXr': dict(far=10.0, box=8.0, bulk=5.0, gate=4.0, contact=1.6, seat=0.30, neck=0.30, thread=0.8, c8=0.6, c8r=8.0, c8r4=8.0, c8t=0.5),   # S0c: SX + gate refinement
         'SXq': dict(far=10.0, box=8.0, bulk=5.0, gate=4.0, contact=1.6, seat=0.30, neck=0.30, thread=0.8, c8=0.6, c8r=5.5, c8r4=0.0, c8t=0.5),   # S0c memory fallback
         'SM': dict(far=8.0, box=6.0, bulk=4.0, gate=2.5, contact=1.0, seat=0.30, neck=0.30, thread=1.0),
         'W1': dict(far=5.0, box=4.0, bulk=3.0, gate=1.2, contact=0.6, seat=0.15, neck=0.13, thread=0.5),
         'W2': dict(far=5.0, box=3.5, bulk=2.5, gate=0.9, contact=0.45, seat=0.10, neck=0.09, thread=0.35),
         'W3': dict(far=5.0, box=3.0, bulk=2.0, gate=0.7, contact=0.3, seat=0.07, neck=0.06, thread=0.25)}
GATES = [(109.8, 19.4, 131.5), (90.5, 23.8, 144.0), (87.0, 19.3, 144.3), (106, 23.9, 138.2), (70.3, -33.1, 137.7), (80.6, 19.1, 188.8),
         (123.25, -35.6, 131.0), (132.4, -35.6, 132.0), (110.0, -35.6, 132.0)]
FAR = [(254.0, -33.5, 160.9), (261.7, -33.5, 192.1), (242.2, 23.7, 129.3), (206.5, 19.1, 191.7)]
BODIES = ['B2', 'PBT', 'PBS', 'PBC', 'POST'] + ['M4_%d' % i for i in range(4)] + ['W_%d' % i for i in range(4)] + ['M5_%d' % i for i in range(2)]
BMAT = {'B2': 'AL', 'PBT': 'SS', 'PBS': 'SS', 'PBC': 'SS'}
def bmat(b): return BMAT.get(b, 'ST')

# ------------------------------------------------------------------ cases (T3H fea_v2b_t3h.py B2 branch, reproduced)
def build_cases():
    for src, dst in (('cloud_jobs/v2_arm_spring2_fea/inputs/coupled_limits.json', 'cad/arm/out/coupled_limits.json'),
                     ('cloud_jobs/v2_arm_spring2_fea/inputs/variant_C.json', 'cad/claw/out/variant_C.json')):
        d = os.path.join(MM, dst)
        if not os.path.exists(d): os.makedirs(os.path.dirname(d), exist_ok=True); import shutil; shutil.copy(os.path.join(MM, src), d)
    sys.path.insert(0, os.path.join(MM, 'cad', 'arm_b')); import pb, loads_b as LB
    if 'G0' in G: LB.GRIP_X = G['G0']['XR'] + 121.55
    X3 = pb.L1
    def wrench_pitch(case, s, sign, q4):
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
    def extra(s):
        F, M = LB.wrench('S4', s); C = {}
        for nm, T, need in (('PK3', pb.FW_LIMIT['J3'], 1.5), ('PKA3', pb.DM['DM6248P']['peak'], 1.0)):
            C[nm] = (F, M + np.sign(M[1]) * np.array([0, T * 1e3, 0]), need)
        for nm, T, need in (('PK2', pb.FW_LIMIT['J2'], 1.5), ('PKA2', pb.DM['DMJ10010L']['peak'], 1.0)):
            C[nm] = (np.array([0, 0, -T * 1e3 / pb.L1]), np.zeros(3), need)
        return C
    def link_cases(s):
        C = {}
        for c, need in LB.NEED.items():
            F, M = LB.wrench(c, s); C[c] = (F, M, need)
        for c in ('G1o', 'G1l', 'G2o', 'E1o', 'E1l'):
            if c.startswith('E') and s > pb.L1: continue
            F, M = LB.wrench(c, s, -1.0); C[c + '-'] = (F, M, LB.NEED[c])
        if s < pb.L1 + pb.L2 - 1e-6:
            for c in ('G1o', 'G1l'):
                for q4 in (90.0, -90.0):
                    for sg in (1.0, -1.0):
                        F, M = wrench_pitch(c, s, sg, q4); C['%s%+d%s' % (c, int(q4), '-' if sg < 0 else '')] = (F, M, LB.NEED[c])
        C.update(extra(s)); return C
    cases = link_cases(X3)
    m0 = np.array((X3, 0, Z2), float); m1 = np.array([X3, G['B3']['fi'][0] - 6.0, Z2])        # real_pin
    for k, v in list(cases.items()): cases[k] = (np.array(v[0], float), np.array(v[1], float) + np.cross(m0 - m1, np.array(v[0], float)), v[2])
    print('real pin: master', m0, '->', m1)
    sp = G['SPRING']
    def f1_(q):
        d = math.radians(sp['alpha'] - q); a = np.array([sp['a'] * math.cos(d), sp['a'] * math.sin(d)]); b = np.array([sp['B'][0], sp['B'][1] - Z2])
        L = float(np.linalg.norm(a - b)); x = L - 119.0; return (120.1 + 8.756 * x if x > 0 else 0.0), (a - b) / L
    Fsc = max(f1_(q)[0] for q in range(-15, 191))
    def fq(q):
        m, d = f1_(q); return 377.4 * m / Fsc * np.array([d[0], 0.0, d[1]])
    def q2(k):
        if k.startswith(('G1o', 'G2o', 'E1o')): return 90.0
        if k.startswith(('PK2', 'PKA2', 'SPR1')): return -15.0
        return -15.0                                   # SPR1_QLEVEL=-15 (T3H run.sh)
    out = {}
    for k, (F, M, need) in cases.items():
        Fs = fq(q2(k)); out[k] = dict(F=F.tolist(), M=M.tolist(), need=need, Fspr=Fs.tolist(), q2=q2(k))
        print('SPR1 case %-8s q2 %6.1f F %s |F| %.1f' % (k, q2(k), np.round(Fs, 1), np.linalg.norm(Fs)))
    out['SPR1'] = dict(F=[0, 0, 0], M=[0, 0, 0], need=1.5, Fspr=fq(-15.0).tolist(), q2=-15.0)
    out['SPR1b'] = dict(F=[0, 0, 0], M=[0, 0, 0], need=1.5, Fspr=fq(190.0).tolist(), q2=190.0)
    print('SPR1 curve max', round(Fsc, 1), '-> 377.4; SPR1', np.round(fq(-15.0), 1), 'SPR1b', np.round(fq(190.0), 1), '|%.1f| at %.1f deg' % (
        np.linalg.norm(fq(190.0)), math.degrees(math.atan2(fq(190.0)[2], fq(190.0)[0]))))
    for g, (dx, dz) in GVAR.items():
        ex, ez = pbc_offset(g); assert abs(ex - dx) < 6e-4 and abs(ez - dz) < 6e-4, (g, ex, ez, dx, dz)
    meta = dict(master=m1.tolist(), master0=m0.tolist(), pin=m1.tolist(), spring_point=[sp['B'][0], sp['plane'], sp['B'][1]], ncases=len(out))
    json.dump(dict(meta=meta, cases=out), open(os.path.join(OUT, 'cases_t3k.json'), 'w'), indent=1)
    print('cases', len(out), '(need 26)'); assert len(out) == 26, len(out)
    return out

# ------------------------------------------------------------------ seam (T3H seam_fuse.py B2 branch: R pads at FAST['CAP'], 0.5 skin gap, B2u side -1, B2c side +1)
def seam(R=5.0):
    import cadquery as cq
    F = {f['name']: f for f in G['FAST']}
    imp = lambda n: cq.importers.importStep(os.path.join(INP, n)).val()
    def pads(names, r):
        s = None
        for n in names:
            for p, a in F[n]['pts']:
                assert abs(a[1]) > .99, (n, a); c = cq.Solid.makeCylinder(r, 400, cq.Vector(p[0], -200, p[2]), cq.Vector(0, 1, 0)); s = c if s is None else s.fuse(c)
        return s
    def skin(s, side, pad, gap=0.5):
        b = s.BoundingBox(); y = (b.ymax - gap) if side > 0 else (b.ymin - 1)
        k = cq.Solid.makeBox(b.xlen + 4, gap + 1, b.zlen + 4, cq.Vector(b.xmin - 2, y, b.zmin - 2)).cut(pad); v0 = s.Volume(); s = s.cut(k); print('  skin removed', round(v0 - s.Volume()), 'mm3'); return s
    pd = pads(['CAP'], R); A = imp('lift_B2u_5052_187_qty1_r8.step'); B = imp('lift_B2c_5052_187_qty1_r10.step')
    A = skin(A, -1, pd); B = skin(B, 1, pd)
    s = A.fuse(B).clean(); print('B2 solids', len(s.Solids()), 'valid', s.isValid(), 'pads', len(F['CAP']['pts']), 'R', R)
    os.makedirs(os.path.join(OUT, 'geom'), exist_ok=True); p = os.path.join(OUT, 'geom', 'B2_seam_R%g.step' % R)
    cq.exporters.export(cq.Workplane().add(s), p); return p

def geocheck(d):
    """S0b explained-difference rule (S0_RELAUNCH_SPEC 1): every connected difference solid outside the x 60..170 / z 115..200 box must be
    (bend_corner) inside an 11.2 x 11.2 (y,z) square at a bend line along x touching the part's z extreme, or (hole_ring) a hole-wall ring
    of radial width <= 0.06 mm.  Anything else > 1 mm3 = STOP.  One log line per solid with its class."""
    import cadquery as cq
    box = cq.Solid.makeBox(110, 400, 85, cq.Vector(60, -200, 115)); ok = True; TOL = 0.05
    for new, old in (('lift_B2u_5052_187_qty1_r8.step', 'v2b_B2u.step'), ('lift_B2c_5052_187_qty1_r10.step', 'v2b_B2c.step')):
        a = cq.importers.importStep(os.path.join(INP, new)).val(); b = cq.importers.importStep(os.path.join(d, old)).val(); pb_ = a.BoundingBox()
        print('GEOCHECK %s V %.1f | T3H %s V %.1f' % (new, a.Volume(), old, b.Volume())); nb = 0; nr = 0; bad = 0
        for lab, dv in (('order-only', a.cut(b)), ('T3H-only', b.cut(a))):
            for sol in dv.cut(box).Solids():
                v = sol.Volume()
                if v < 1e-3: continue
                bb = sol.BoundingBox(); dx, dy, dz = bb.xlen, bb.ylen, bb.zlen
                cls = 'UNEXPLAINED'
                ar = v / max(dx, 1e-9)       # cross-section area per mm of bend: sharp corner 26.4 (T3H-only), inner fill 8.65 (order-only)
                if dy <= 11.2 + TOL and dz <= 11.2 + TOL and dx > 11.2 and (bb.zmin < pb_.zmin + 11.2 + TOL or bb.zmax > pb_.zmax - 11.2 - TOL) and ar <= 26.5:
                    cls = 'bend_corner(A=%.2f mm2)' % ar; nb += 1
                elif v < 20 and max(dx, dz) < 6.0 and dy < 5.0:
                    w = v / (dy * math.pi * max(dx - 0.05, 1e-6))      # ring: V = t * pi * d_mean * w
                    cls = 'hole_ring(w=%.4f)' % w
                    if w <= 0.06 + 1e-3: nr += 1
                    else: cls = 'UNEXPLAINED ' + cls
                if cls.startswith('UNEXPLAINED') and v > 1.0: bad += 1
                print('  %s outside box: V %.1f x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f -> %s' % (lab, v, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, cls))
        print('GEOCHECK %s: bend_corner %d, hole_ring %d, unexplained(>1 mm3) %d -> %s' % (new, nb, nr, bad, 'OK' if bad == 0 else 'FAIL'))
        ok &= bad == 0
    print('GEOCHECK', 'PASS' if ok else 'FAIL'); return ok

# ------------------------------------------------------------------ mesh
def mesh(level, g, R=5.0):
    import gmsh
    S = SIZES[level]; t0 = time.time()
    b2 = os.path.join(OUT, 'geom', 'B2_seam_R%g.step' % R)
    if not os.path.exists(b2): b2 = seam(R)
    dx, dz = pbc_offset(g)
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); gmsh.model.add('t3k'); occ = gmsh.model.occ
    def imp(p, tr=None):
        v = [e for e in occ.importShapes(p) if e[0] == 3]
        if tr: occ.translate(v, *tr)
        return v
    vB2 = imp(b2); vPBT = imp(os.path.join(INP, 'lift_PBT_304_250_qty1_r9.step')); vPBS = imp(os.path.join(INP, 'lift_PBS_304_250_qty1_r8.step'))
    vPBC = imp(os.path.join(INP, 'lift_PBC_304_125_qty2_r10.step'), (dx, 0, dz))
    # PBS post hole at its max d6.427
    hc = occ.addCylinder(PAX[0], Y_PBS0 - 1, PAX[1], 0, 8.35, 0, POST['seat_r_in']); vPBS, _ = occ.cut(vPBS, [(3, hc)])
    def cyl(x, z, y0, y1, r): return (3, occ.addCylinder(x, y0, z, 0, y1 - y0, 0, r))
    # post B (ISO 7379 d8 x 50 / M6, min dims), segments = section planes
    P = POST; x, z = PAX; segs = {}
    segs['head'] = cyl(x, z, P['head'][0], P['head'][1], P['head'][2])
    segs['sh'] = cyl(x, z, P['head'][1], Y_PBS0 - P['brk'], P['sh_r'])
    segs['brk'] = (3, occ.addCone(x, Y_PBS0 - P['brk'], z, 0, P['brk'], 0, P['sh_r'], P['sh_r'] - P['brk']))
    f0 = cyl(x, z, Y_PBS0, Y_PBS0 + P['fil'], P['neck_r'] + P['fil'])
    tor = occ.addTorus(x, Y_PBS0 + P['fil'], z, P['neck_r'] + P['fil'], P['fil'], zAxis=[0, 1, 0])
    segs['fil'] = occ.cut([f0], [(3, tor)])[0][0]
    segs['n1'] = cyl(x, z, Y_PBS0 + P['fil'], P['neck_mid'], P['neck_r']); segs['n2'] = cyl(x, z, P['neck_mid'], P['neck_y1'], P['neck_r'])
    segs['t1'] = cyl(x, z, P['neck_y1'], P['band'][0], P['d3'] / 2); segs['band'] = cyl(x, z, P['band'][0], P['band'][1], P['d3'] / 2)
    segs['t2'] = cyl(x, z, P['band'][1], Y_PBT0, P['d3'] / 2); segs['eng'] = cyl(x, z, Y_PBT0, Y_PBT0 + P['Le'], P['pilot'] / 2)
    post = list(segs.values())
    # M4 x 18 + washers
    m4s = []; wsh = []
    for (x, z) in M4X:
        s = [cyl(x, z, M4['head'][0], M4['head'][1], M4['head'][2]), cyl(x, z, M4['band'][1], M4['head'][0], M4['d3'] / 2),
             cyl(x, z, M4['band'][0], M4['band'][1], M4['d3'] / 2), cyl(x, z, Y_PBT0, M4['band'][0], M4['d3'] / 2),
             cyl(x, z, Y_PBT0 - M4['Le'], Y_PBT0, M4['pilot'] / 2)]
        m4s.append(s); w = occ.cut([cyl(x, z, M4['wash'][0], M4['wash'][1], M4['wash'][3])], [cyl(x, z, M4['wash'][0] - 1, M4['wash'][1] + 1, M4['wash'][2])])[0]; wsh.append(w)
    m5s = []
    for (x, z) in M5X:
        x += dx; z += dz
        s = [cyl(x, z, M5['flange'][0], M5['flange'][1], M5['flange'][2]), cyl(x, z, Y_C_OUT, M5['band'][0], M5['d'] / 2), cyl(x, z, M5['band'][0], M5['band'][1], M5['d'] / 2),
             cyl(x, z, M5['band'][1], M5['y_sh'], M5['d'] / 2), cyl(x, z, M5['y_sh'], Y_C_IN, M5['d3'] / 2), cyl(x, z, Y_C_IN, M5['y_eng'], M5['d3'] / 2),
             cyl(x, z, M5['y_eng'], Y_PBC1, M5['pilot'] / 2)]
        m5s.append(s)
    occ.synchronize()
    # fragments: only bodies that share nodes (fastener segments + their tapped plate). Contact faces stay separate entities.
    owner = {}
    def frag(groups):
        objs = [e for g_ in groups for e in g_[1]]
        out, mp = occ.fragment(objs, [])
        k = 0
        for nm, ents in groups:
            for e in ents:
                for o in mp[k]: owner[o[1]] = nm
                k += 1
    frag([('PBT', vPBT), ('POST', post)])
    frag([('PBS', vPBS)] + [('M4_%d' % i, m4s[i]) for i in range(4)])
    frag([('PBC', vPBC)] + [('M5_%d' % i, m5s[i]) for i in range(2)])
    for e in vB2: owner[e[1]] = 'B2'
    for i, w in enumerate(wsh):
        for e in w: owner[e[1]] = 'W_%d' % i
    occ.synchronize()
    vols = [t for d_, t in gmsh.model.getEntities(3)]
    miss = [v for v in vols if v not in owner]; assert not miss, ('unowned volumes', miss)
    # merged-node coupling surfaces (cylinders shared by screw and plate)
    # size field
    gp = np.array(GATES, float)
    def size(dim, tag, x, y, z, lc):
        h = S['far'] if (x < 40 or x > 195) else S['box']
        if math.hypot(x - 118, z - 140) < 30 or (64 < x < 150 and -34 < y < 20 and 124 < z < 163): h = min(h, S['bulk'])
        if ((gp[:, 0] - x) ** 2 + (gp[:, 1] - y) ** 2 + (gp[:, 2] - z) ** 2).min() < 36: h = min(h, S['gate'])
        rp = math.hypot(x - PAX[0], z - PAX[1])
        if rp < 4.8 and -34.5 < y < -28.8: h = min(h, S['contact'])                            # PBC hole wall
        if rp < 6.5 and -39 < y < -32: h = min(h, S['contact'])                                # notch edges
        for (a, c) in M4X:
            r = math.hypot(x - a, z - c)
            if r < 5.5 and (22.5 < y < 27.5 or 11.8 < y < 20.2 or 5.8 < y < 13.8): h = min(h, S['contact'])
            if r < 4 and abs(y - Y_PBT0) < 1: h = min(h, S['thread'])
        for (a, c) in M5X:
            r = math.hypot(x - a, z - c)
            if r < 6 and -41.5 < y < -29: h = min(h, S['contact'])
            if r < 4 and abs(y - M5['y_eng']) < 1: h = min(h, S['thread'])
        if rp < 5 and abs(y - G['SPRING']['plane']) < 3.0: h = min(h, S['contact'])                 # spring load band
        if 2.7 < rp < 4.4 and abs(y - Y_PBS0) < 0.5: h = min(h, S['seat'])
        if rp < 3.0 and Y_PBS0 - 0.3 < y < POST['neck_y1'] + 0.5: h = min(h, S['neck'])
        if rp < 4 and abs(y - Y_PBT0) < 1: h = min(h, S['thread'])
        if 'c8' in S:    # S0c: contact faces within c8r of each M4 axis (B2u/PBT y 19.15, PBT/PBS y 12.8) and M5 axis (B2c/PBC y -33.25)
            for (a, c) in M4X:
                if math.hypot(x - a, z - c) < S.get('c8r4', S['c8r']) and (abs(y - Y_WALL_U) < S['c8t'] or abs(y - Y_PBT0) < S['c8t']): h = min(h, S['c8'])
            for (a, c) in M5X:
                if math.hypot(x - (a + dx), z - (c + dz)) < S['c8r'] and abs(y - Y_C_IN) < S['c8t']: h = min(h, S['c8'])
        return h
    gmsh.model.mesh.setSizeCallback(size)
    for o in ('Mesh.MeshSizeExtendFromBoundary', 'Mesh.MeshSizeFromPoints', 'Mesh.MeshSizeFromCurvature'): gmsh.option.setNumber(o, 0)
    gmsh.option.setNumber('Mesh.ElementOrder', 2); gmsh.option.setNumber('Mesh.Algorithm3D', 1); gmsh.option.setNumber('Mesh.Optimize', 1)
    gmsh.option.setNumber('Mesh.HighOrderOptimize', int(os.environ.get('HO_OPT', 2))); gmsh.option.setNumber('General.NumThreads', int(os.environ.get('MESH_THREADS', 4)))
    gmsh.model.mesh.generate(3)
    nt, xyz, _ = gmsh.model.mesh.getNodes(); xyz = xyz.reshape(-1, 3); nt = nt.astype(np.int64)
    idx = -np.ones(int(nt.max()) + 1, np.int64); idx[nt] = np.arange(len(nt))
    T = []; Bid = []
    for v in vols:
        et, etags, en = gmsh.model.mesh.getElements(3, v)
        for ty, e in zip(et, en):
            if ty == 11:
                tt = idx[e.astype(np.int64)].reshape(-1, 10)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]   # gmsh tet10 -> ccx C3D10
                T.append(tt); Bid.append(np.full(len(tt), BODIES.index(owner[v])))
            elif ty == 4: raise RuntimeError('linear tets in a 2nd-order mesh')
    gmsh.finalize()
    T = np.vstack(T); Bid = np.concatenate(Bid); used = np.unique(T); rm = -np.ones(len(xyz), np.int64); rm[used] = np.arange(len(used))
    X = xyz[used]; T = rm[T]
    nbad = jac_check(X, T); print('quadratic-tet jacobian check: %d bad elements' % nbad)
    if nbad: raise RuntimeError('%d C3D10 with nonpositive jacobian' % nbad)
    tag = '%s_g%g%s' % (level, g, '' if R == 5.0 else '_R%g' % R)
    os.makedirs(os.path.join(OUT, 'mesh'), exist_ok=True)
    np.savez_compressed(os.path.join(OUT, 'mesh', tag + '.npz'), X=X, T=T, B=Bid, g=g, R=R, level=level, off=np.array([dx, dz]))
    # coupling node counts (merged nodes on each coupled cylinder) and the JOB.md minimum pi d Le / h^2 * 0.5
    cnt = coupling_counts(X, T, Bid, g, S)
    line = dict(tag=tag, nodes=int(len(X)), dofs=int(3 * len(X)), tets=int(len(T)), minutes=round((time.time() - t0) / 60, 2),
                per_body={b: int((Bid == i).sum()) for i, b in enumerate(BODIES)}, coupling=cnt)
    json.dump(line, open(os.path.join(OUT, 'mesh', tag + '.json'), 'w'), indent=1)
    print('MESH', json.dumps(line)); return tag

def jac_check(X, T):
    """min det J of each C3D10 at its 4 corners + centroid (ccx rejects nonpositive)."""
    pts = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (.25, .25, .25)]; bad = np.zeros(len(T), bool); P = X[T]
    for (r, s_, t) in pts:
        L = [1 - r - s_ - t, r, s_, t]
        dN = np.array([[4 * L[0] - 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]], float)
        # derivatives of the 10 shape functions wrt r, s, t (ccx C3D10 node order)
        def d(Lr, Ls, Lt):
            g = np.zeros((10, 3)); Ld = np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1]], float)
            for i in range(4): g[i] = (4 * L[i] - 1) * Ld[i]
            for k, (i, j) in enumerate([(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]): g[4 + k] = 4 * (L[i] * Ld[j] + L[j] * Ld[i])
            return g
        g = d(0, 0, 0); Jm = np.einsum('eni,nj->eij', P, g); bad |= np.linalg.det(Jm) <= 0
    return int(bad.sum())

def coupling_counts(X, T, Bid, g, S):
    dx, dz = pbc_offset(g); res = {}
    def shared(b1, b2):
        n1 = np.unique(T[Bid == BODIES.index(b1)]); n2 = np.unique(T[Bid == BODIES.index(b2)]); return np.intersect1d(n1, n2)
    items = [('POST', 'PBT', PAX, POST['pilot'], POST['Le'])] + [('M4_%d' % i, 'PBS', M4X[i], M4['pilot'], M4['Le']) for i in range(4)] + \
            [('M5_%d' % i, 'PBC', (M5X[i][0] + dx, M5X[i][1] + dz), M5['pilot'], Y_PBC1 - M5['y_eng']) for i in range(2)]
    for b, p, ax, d, Le in items:
        sh = shared(b, p); r = np.hypot(X[sh, 0] - ax[0], X[sh, 2] - ax[1]); on = int((np.abs(r - d / 2) < 1e-3).sum())
        need = math.pi * d * Le / S['thread'] ** 2 * 0.5
        res[b] = dict(merged=on, shared=int(len(sh)), need=round(need, 1), ok=bool(on >= need))
    return res

# ------------------------------------------------------------------ .inp writer
FACES = {1: (0, 1, 2, 4, 5, 6), 2: (0, 3, 1, 7, 8, 4), 3: (1, 3, 2, 8, 9, 5), 4: (2, 3, 0, 9, 7, 6)}
class Mesh:
    def __init__(self, tag):
        d = np.load(os.path.join(OUT, 'mesh', tag + '.npz')); self.X = d['X']; self.T = d['T']; self.B = d['B']; self.g = float(d['g']); self.off = d['off']; self.tag = tag
        self.R = float(d['R']); self._faces()
    def _faces(self):
        """exterior faces of each body (corner triple appears once inside the body); 'shared' = also a face of another body (merged coupling)."""
        fc = np.vstack([self.T[:, list(FACES[k][:3])] for k in (1, 2, 3, 4)]); el = np.tile(np.arange(len(self.T)), 4); fn = np.repeat([1, 2, 3, 4], len(self.T))
        key = np.sort(fc, 1); kb = np.c_[key, self.B[el]]
        _, inv, cnt = np.unique(kb, axis=0, return_inverse=True, return_counts=True); ext = cnt[inv.ravel()] == 1
        _, inv2, cnt2 = np.unique(key, axis=0, return_inverse=True, return_counts=True); shared = cnt2[inv2.ravel()] > 1
        sel = ext & ~shared
        self.fe, self.ff, self.fk = el[sel], fn[sel], key[sel]
        P = self.X[fc[sel]]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.linalg.norm(n, axis=1)
        ce = self.X[self.T[el[sel], :4]].mean(1); n = n * np.sign(np.einsum('ij,ij->i', P.mean(1) - ce, n))[:, None]   # outward
        self.fn_ = n / a[:, None]; self.fa = a / 2; self.fc = P.mean(1); self.fb = self.B[self.fe]
        self.fnode = self.T[self.fe[:, None], np.array([FACES[k] for k in self.ff])] if False else np.array([self.T[e, list(FACES[k])] for e, k in zip(self.fe, self.ff)])
    def faces(self, body, pred):
        b = BODIES.index(body) if isinstance(body, str) else body; m = (self.fb == b) & pred(self.fc, self.fn_); return np.nonzero(m)[0]
    def plane_faces(self, body, y0, ax, r, side):
        """faces of 'body' elements lying in the plane y = y0 within r of the axis (internal section), element on side sign(side)."""
        b = BODIES.index(body); el = np.nonzero(self.B == b)[0]; out = []
        for k in (1, 2, 3, 4):
            c = self.T[el][:, list(FACES[k][:3])]; P = self.X[c]
            on = (np.abs(P[:, :, 1] - y0) < 1e-4).all(1) & (np.hypot(P[:, :, 0] - ax[0], P[:, :, 2] - ax[1]) <= r + 1e-3).all(1)
            cen = self.X[self.T[el][:, :4]].mean(1)[:, 1]; ok = on & (np.sign(cen - y0) == side)
            out += [(int(e), k) for e in el[ok]]
        return out
    def nodes_of(self, fidx): return np.unique(self.fnode[fidx])

def _w(f, lst, per=8):
    for i in range(0, len(lst), per): f.write(', '.join(str(v) for v in lst[i:i + per]) + '\n')

def write_inp(tag, job, kind, **kw):
    """kind: J0 (zero load: preloads 0, no load), J2 (linear BC check: mount bonded, linear elastic, 4 far-field cases), RUN (preload A/B/C + cycles + P15)."""
    m = Mesh(tag); C = json.load(open(os.path.join(OUT, 'cases_t3k.json'))); meta = C['meta']; cases = C['cases']
    d = os.path.join(OUT, 'jobs', job); os.makedirs(d, exist_ok=True); f = open(os.path.join(d, job + '.inp'), 'w')
    dx, dz = m.off; X = m.X; N = len(X)
    lam = float(kw.get('lam', LAM)); knf = float(kw.get('knf', 1.0)); combo = kw.get('combo', 'LLL'); ncyc = int(kw.get('ncyc', 3)); p15 = int(kw.get('p15', 1))
    chain = kw.get('chain', kw.get('case', 'SPR1')).split(','); info = dict(job=job, tag=tag, kind=kind, combo=combo, ncyc=ncyc, p15=p15, lam=lam, knf=knf, chain=chain, g=m.g, steps=[])
    f.write('** T3K job %s (build_t3k.py, mesh %s, kind %s)\n*NODE, NSET=NALL\n' % (job, tag, kind))
    for i, p in enumerate(X): f.write('%d, %.6f, %.6f, %.6f\n' % (i + 1, *p))
    # ---- pretension cut (SA): at the bottom plane of each fastener's 1 mm band, the nodes of the elements ABOVE the plane are duplicated and joined
    # to the nodes below by linear *EQUATIONs: u_x, u_z equal; u_y(above) - u_y(below) - u_ref = 0. A CLOAD -F on the reference node dof 1 closes the
    # cut = preload F (force-controlled), then *BOUNDARY, FIXED holds it. Same mechanics as *PRE-TENSION SECTION, whose C3D10 version failed the SA test.
    Tw = m.T.copy(); cen0 = X[m.T[:, :4]].mean(1); cuts = {}; ndup = N
    fast0 = [('POST', PAX, POST['band'], POST['d3'] / 2)] + [('M4_%d' % i, M4X[i], M4['band'], M4['d3'] / 2) for i in range(4)] + \
            [('M5_%d' % i, (M5X[i][0] + dx, M5X[i][1] + dz), M5['band'], M5['d'] / 2) for i in range(2)]
    dupl = []
    for b, ax, bd, r in fast0:
        y0 = bd[0]; eb = np.nonzero(m.B == BODIES.index(b))[0]; nb = np.unique(m.T[eb])
        onp = nb[(np.abs(X[nb, 1] - y0) < 1e-4) & (np.hypot(X[nb, 0] - ax[0], X[nb, 2] - ax[1]) <= r + 1e-3)]
        up = eb[cen0[eb, 1] > y0]; mp = {}
        for n_ in onp: ndup += 1; mp[int(n_)] = ndup; dupl.append((ndup, X[n_]))
        sub = Tw[up]; msk = np.isin(sub, onp)
        sub[msk] = np.vectorize(lambda v: mp[int(v)] - 1)(sub[msk]); Tw[up] = sub
        cuts[b] = [(int(a_) + 1, d_) for a_, d_ in mp.items()]
    for k_, p_ in dupl: f.write('%d, %.6f, %.6f, %.6f\n' % (k_, *p_))
    ref = {}; nxt = [ndup + 1]
    def refnode(name, p):
        k = nxt[0]; nxt[0] += 1; ref[name] = k; f.write('*NODE, NSET=N%s\n%d, %.6f, %.6f, %.6f\n' % (name, k, *p)); return k
    # elements per body; the 1 mm preload band of each fastener is its own elset (thermal shrink material)
    cen = X[m.T[:, :4]].mean(1); band = np.zeros(len(m.T), bool); bandof = {}
    def axr(ax): return np.hypot(cen[:, 0] - ax[0], cen[:, 2] - ax[1])
    fast = [('POST', PAX, POST['band'], POST['d3'] / 2)] + [('M4_%d' % i, M4X[i], M4['band'], M4['d3'] / 2) for i in range(4)] + \
           [('M5_%d' % i, (M5X[i][0] + dx, M5X[i][1] + dz), M5['band'], M5['d'] / 2) for i in range(2)]
    for b, ax, bd, r in fast:
        s = (m.B == BODIES.index(b)) & (cen[:, 1] > bd[0]) & (cen[:, 1] < bd[1]) & (axr(ax) < r + 0.01); band |= s; bandof[b] = np.nonzero(s)[0]
    for i, b in enumerate(BODIES):
        for bd_ in (False, True):
            el = np.nonzero((m.B == i) & (band == bd_))[0]
            if not len(el): continue
            f.write('*ELEMENT, TYPE=C3D10, ELSET=E%s%s\n' % (b, '_BAND' if bd_ else ''))
            for e in el: f.write('%d, ' % (e + 1) + ', '.join(str(v + 1) for v in Tw[e]) + '\n')
    lin = kind == 'J2'
    f.write('*MATERIAL, NAME=AL\n*ELASTIC\n%g, %g\n' % MAT['AL'][:2])
    f.write('*MATERIAL, NAME=SS\n*ELASTIC\n%g, %g\n' % MAT['SS'][:2])
    if not lin: sy, su, eu = MAT['SS'][2]; f.write('*PLASTIC\n%g, 0.0\n%g, %.5f\n' % (sy, su, eu - su / MAT['SS'][0]))
    f.write('*MATERIAL, NAME=ST\n*ELASTIC\n%g, %g\n' % MAT['ST'][:2])
    f.write('*MATERIAL, NAME=STB\n*ELASTIC\n%g, %g\n*EXPANSION, TYPE=ORTHO, ZERO=0.\n0., 1.0e-3, 0., 0.\n' % MAT['ST'][:2])   # axial-only (y) shrink band
    for i, b in enumerate(BODIES):
        f.write('*SOLID SECTION, ELSET=E%s, MATERIAL=%s\n' % (b, bmat(b)))
        if b in bandof and len(bandof[b]): f.write('*SOLID SECTION, ELSET=E%s_BAND, MATERIAL=STB\n' % b)
    # ---------- supports (T3H B2 branch geometry, fea_core.patch criteria: |n.a| > 0.9, |axial| <= tol, rin <= r <= R)
    wi0, wi1 = G['B2']['wi']; wo0, wo1 = G['B2']['wo']
    def patch(c, a, R, tol, rin=0.0, body='B2'):
        c = np.asarray(c, float); a = np.asarray(a, float); a = a / np.linalg.norm(a)
        def pr(fc, fn):
            dd = fc - c; ax = dd @ a; perp = np.linalg.norm(dd - np.outer(ax, a), axis=1)
            return (np.abs(fn @ a) > 0.9) & (perp <= R) & (perp >= rin) & (np.abs(ax) <= tol)
        return m.faces(body, pr)
    def sp_y(pts, y, rin, rout): return [((x, y, z), (0, 1, 0), rout, 0.15, rin) for x, z in pts]
    X3 = meta['master0'][0]
    fixed = [((0, wi0, Z2), (0, 1, 0), 24.0, 0.15, 12.0)] + sp_y(G['B2']['j2_out'], wi1, 2.8, 4.3)
    brp = sp_y(G['B2']['brp'][:4], wo1, 2.3, 4.5)
    tie = [((X3, wo0, Z2), (0, 1, 0), 38.0, 0.15, 31.5)] + sp_y(G['B2']['j3_sh'], wo1, 2.3, 3.9)
    pin = [((X3, wi0, Z2), (0, 1, 0), 8.0, 0.15, 4.0)]
    def nset(name, sps):
        fs = np.concatenate([patch(*s_) for s_ in sps]); n = m.nodes_of(fs) + 1; info.setdefault('nsets', {})[name] = int(len(n))
        f.write('*NSET, NSET=%s\n' % name); _w(f, list(n), 12); return n
    nFIX = nset('FIXJ2', fixed); nBRP = nset('BRP', brp); nTIE = nset('TIEJ3', tie); nPIN = nset('PINJ3', pin)
    if len(np.intersect1d(nTIE, nPIN)): raise RuntimeError('tie / pin overlap')
    mst = meta['master']; rM = refnode('MASTER', mst); rMr = refnode('MASTER_ROT', mst); rP = refnode('PIN', mst); rPr = refnode('PIN_ROT', mst)
    # rigid groups as LINEAR rigid-body MPCs (*EQUATION): u_i = u_ref + theta x (x_i - c). (ccx *RIGID BODY = nonlinear MPC; with frictional contact the
    # SA smoke run diverged at the pin's rotation node, so the small-rotation linear form is used: same constraint at NLGEOM off.)
    # Moments go on the rotation node dofs 1..3 (N.mm), as with *RIGID BODY.
    def rigid_eq(nodes, tref, rot, c):
        f.write('*EQUATION\n')
        for n_ in nodes:
            r = X[n_ - 1] - np.asarray(c, float)
            for k_ in range(3):
                # (theta x r)_k terms: k=0: th1 r2 - th2 r1 ; k=1: th2 r0 - th0 r2 ; k=2: th0 r1 - th1 r0
                tt = {0: ((1, r[2]), (2, -r[1])), 1: ((2, r[0]), (0, -r[2])), 2: ((0, r[1]), (1, -r[0]))}[k_]
                terms = [(n_, k_ + 1, 1.0), (tref[k_], k_ + 1, -1.0)] + [(rot, j + 1, -v) for j, v in tt if abs(v) > 1e-12]
                f.write('%d\n' % len(terms) + ', '.join('%d, %d, %.10g' % t_ for t_ in terms) + '\n')
    rigid_eq(nTIE, (rM, rM, rM), rMr, mst)
    rigid_eq(nPIN, (rM, rP, rM), rPr, mst)       # BRG3 pin: x, z translate with the master (radial only), y free (own node); rotations free
    pt = {}
    for b, lst in cuts.items():
        ax = [q for q in fast0 if q[0] == b][0]; k = refnode('PT_' + b, (ax[1][0], ax[2][0], ax[1][1])); pt[b] = k
        f.write('*EQUATION\n')
        for a_, d_ in lst:
            f.write('2\n%d, 1, 1., %d, 1, -1.\n2\n%d, 3, 1., %d, 3, -1.\n3\n%d, 2, 1., %d, 2, -1., %d, 1, -1.\n' % (d_, a_, d_, a_, d_, a_, k))
    info['cut_nodes'] = {b: len(v) for b, v in cuts.items()}
    # ---------- spring load: distributing coupling on a 3 mm band (180 deg about the load direction) of the shoulder at the loop plane y -13.5
    spy = G['SPRING']['plane']; Fdir = {}
    for c in set(chain + ['SPR1']):
        v = np.array(cases[c]['Fspr']); Fdir[c] = v
    def spring_faces(v):
        u = v / (np.linalg.norm(v) or 1.0)
        def pr(fc, fn):
            rr = np.c_[fc[:, 0] - PAX[0], fc[:, 2] - PAX[1]]; r = np.hypot(rr[:, 0], rr[:, 1])
            rad = (fn[:, 0] * rr[:, 0] + fn[:, 2] * rr[:, 1]) / np.maximum(r, 1e-9)
            return (np.abs(fc[:, 1] - spy) <= 1.5) & (rad > 0.9) & (r > POST['sh_r'] - 0.5) & ((rr @ u[[0, 2]]) >= 0)
        return m.faces('POST', pr)
    # ---------- contact surfaces
    surf_idx = {}
    def surf(name, idx):
        if not len(idx): raise RuntimeError('empty surface ' + name)
        f.write('*SURFACE, NAME=%s, TYPE=ELEMENT\n' % name)
        for i in idx: f.write('%d, S%d\n' % (m.fe[i] + 1, m.ff[i]))
        info.setdefault('surfs', {})[name] = int(len(idx)); surf_idx[name] = idx; return idx
    def ny(sgn, y0, tol=1e-3): return lambda fc, fn: (np.abs(fc[:, 1] - y0) < tol) & (fn[:, 1] * sgn > 0.9)
    def near(pts, r): return lambda fc, fn: np.min([np.hypot(fc[:, 0] - a, fc[:, 2] - c) for a, c in pts], axis=0) < r
    AND = lambda *ps: (lambda fc, fn: np.logical_and.reduce([p(fc, fn) for p in ps]))
    pairs = []
    if kind != 'J2':
        pbt_box = lambda fc, fn: (fc[:, 0] > 63) & (fc[:, 0] < 150) & (fc[:, 2] > 129) & (fc[:, 2] < 157)
        for i, (a, c) in enumerate(M4X):
            surf('S_W%d_DN' % i, m.faces('W_%d' % i, ny(-1, Y_U_OUT))); surf('S_B2_W%d' % i, m.faces('B2', AND(ny(1, Y_U_OUT), near([(a, c)], 5.0))))
            surf('S_H%d' % i, m.faces('M4_%d' % i, ny(-1, M4['head'][0]))); surf('S_W%d_UP' % i, m.faces('W_%d' % i, ny(1, M4['wash'][1])))
            pairs += [('S_W%d_DN' % i, 'S_B2_W%d' % i, 'ST', 'AL', 'washer/B2u %d' % i), ('S_H%d' % i, 'S_W%d_UP' % i, 'ST', 'ST', 'M4 head/washer %d' % i)]
        surf('S_PBT_U', m.faces('PBT', ny(1, Y_WALL_U))); surf('S_B2_PBT', m.faces('B2', AND(ny(-1, Y_WALL_U), pbt_box)))
        surf('S_PBT_D', m.faces('PBT', ny(-1, Y_PBT0))); surf('S_PBS_U', m.faces('PBS', ny(1, Y_PBT0)))
        pairs += [('S_PBT_U', 'S_B2_PBT', 'SS', 'AL', 'B2u/PBT'), ('S_PBS_U', 'S_PBT_D', 'SS', 'SS', 'PBT/PBS')]
        for i, (a, c) in enumerate(M5X):
            surf('S_F%d' % i, m.faces('M5_%d' % i, ny(1, Y_C_OUT))); surf('S_B2_F%d' % i, m.faces('B2', AND(ny(-1, Y_C_OUT), near([(a, c)], 6.0))))
            pairs += [('S_F%d' % i, 'S_B2_F%d' % i, 'ST', 'AL', 'M5 flange/B2c %d' % i)]
        pbc_box = lambda fc, fn: (fc[:, 0] > 103 + dx) & (fc[:, 0] < 139 + dx) & (fc[:, 2] > 123 + dz) & (fc[:, 2] < 163.5 + dz)
        surf('S_PBC_D', m.faces('PBC', ny(-1, Y_C_IN))); surf('S_B2_PBC', m.faces('B2', AND(ny(1, Y_C_IN), pbc_box)))
        pairs += [('S_PBC_D', 'S_B2_PBC', 'SS', 'AL', 'B2c/PBC')]
        rs = lambda r0, r1: (lambda fc, fn: (np.hypot(fc[:, 0] - PAX[0], fc[:, 2] - PAX[1]) > r0) & (np.hypot(fc[:, 0] - PAX[0], fc[:, 2] - PAX[1]) < r1))
        surf('S_SEAT', m.faces('POST', AND(ny(1, Y_PBS0), rs(0, 9)))); surf('S_PBS_SEAT', m.faces('PBS', AND(ny(-1, Y_PBS0), rs(0, 6))))
        pairs += [('S_SEAT', 'S_PBS_SEAT', 'ST', 'SS', 'seat')]
        hole = lambda fc, fn: (np.abs(np.hypot(fc[:, 0] - PAX[0] - dx, fc[:, 2] - PAX[1] - dz) - 4.1) < 0.05) & (fc[:, 1] > Y_C_IN - 1e-3) & (fc[:, 1] < Y_PBC1 + 1e-3)
        shl = lambda fc, fn: (np.abs(np.hypot(fc[:, 0] - PAX[0], fc[:, 2] - PAX[1]) - POST['sh_r']) < 0.05) & (fc[:, 1] > Y_C_IN - 2.0) & (fc[:, 1] < Y_PBC1 + 2.0)
        surf('S_SHL', m.faces('POST', shl)); surf('S_PBC_HOLE', m.faces('PBC', hole))
        pairs += [('S_SHL', 'S_PBC_HOLE', 'ST', 'SS', 'post shoulder/PBC hole')]
        info['pairs'] = [p[4] for p in pairs]
        info['slaves'] = {}; info['masters'] = {}
        for sl, ms, a, b, nm in pairs:
            info['slaves'][nm] = [int(v) for v in m.nodes_of(surf_idx[sl]) + 1]; info['masters'][nm] = [int(v) for v in m.nodes_of(surf_idx[ms]) + 1]
        for k, (sl, ms, a, b, nm) in enumerate(pairs):
            kn = KN[(a, b)] if (a, b) in KN else KN[(b, a)]
            n2s = kw.get('ctype', 's2s') == 'n2s'; sinf = float(kw.get('sinf', 0.25))
            f.write('*SURFACE INTERACTION, NAME=SI%d\n*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR\n%s\n*FRICTION\n%g, %.4g\n' % (
                k, ('%.4g, %g' % (kn * knf, sinf)) if n2s else '%.4g' % (kn * knf), MU, lam))
            f.write('*CONTACT PAIR, INTERACTION=SI%d, TYPE=%s\n%s, %s\n' % (k, 'NODE TO SURFACE' if n2s else 'SURFACE TO SURFACE', sl, ms))
        info['contact_type'] = kw.get('ctype', 's2s')
    else:
        # J2 linear BC check: mount bonded (fasteners and plates tied to the walls), linear elastic
        for nm, sl, ms in (('PBT', 'PBT', ny(1, Y_WALL_U)), ('PBS', 'PBS', ny(1, Y_PBT0)), ('PBC', 'PBC', ny(-1, Y_C_IN))):
            pass
        ties = [('S_PBT_U', m.faces('PBT', ny(1, Y_WALL_U)), 'B2'), ('S_PBS_U', m.faces('PBS', ny(1, Y_PBT0)), 'PBT'), ('S_PBC_D', m.faces('PBC', ny(-1, Y_C_IN)), 'B2'),
                ('S_SEAT', m.faces('POST', ny(1, Y_PBS0)), 'PBS')] + [('S_W%d_DN' % i, m.faces('W_%d' % i, ny(-1, Y_U_OUT)), 'B2') for i in range(4)] + \
               [('S_H%d' % i, m.faces('M4_%d' % i, ny(-1, M4['head'][0])), 'W_%d' % i) for i in range(4)] + [('S_F%d' % i, m.faces('M5_%d' % i, ny(1, Y_C_OUT)), 'B2') for i in range(2)]
        for k, (nm, idx, mb) in enumerate(ties):
            n = m.nodes_of(idx) + 1; f.write('*NSET, NSET=NTS%d\n' % k); _w(f, list(n), 12); f.write('*SURFACE, NAME=TS%d, TYPE=NODE\nNTS%d\n' % (k, k))
            yv = float(np.median(m.fc[idx, 1])); sg = 1 if m.fn_[idx[0], 1] > 0 else -1
            mf = m.faces(mb, lambda fc, fn: (np.abs(fc[:, 1] - yv) < 1e-3) & (fn[:, 1] * sg < -0.9)); surf('TM%d' % k, mf)
            f.write('*TIE, NAME=T%d, POSITION TOLERANCE=0.05, ADJUST=NO\nTS%d, TM%d\n' % (k, k, k))
    # ---------- preload bands: band nodes get the shrink temperature
    bandn = {}
    for b, ax, bd, r in fast:
        n = np.unique(m.T[bandof[b]]) + 1; bandn[b] = n; f.write('*NSET, NSET=NB_%s\n' % b); _w(f, list(n), 12)
    f.write('*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 0.\n')
    for b in bandn: f.write('NB_%s, 0.\n' % b)
    # ---------- section surfaces (SECTION PRINT): band (preload), first engaged thread, neck mid, M4 PBT/PBS plane, M5 B2c/PBC plane, prop R
    secs = {}
    def sec(name, lst):
        if not lst: print('WARNING empty section', name); return
        f.write('*SURFACE, NAME=%s, TYPE=ELEMENT\n' % name); [f.write('%d, S%d\n' % (e + 1, k)) for e, k in lst]; secs[name] = len(lst)
    sec('X_POST_BAND', m.plane_faces('POST', POST['band'][0], PAX, POST['d3'] / 2, 1)); sec('X_POST_THR', m.plane_faces('POST', Y_PBT0, PAX, POST['d3'] / 2, -1))
    sec('X_POST_NECK', m.plane_faces('POST', POST['neck_mid'], PAX, POST['neck_r'], 1))
    for i in range(4):
        sec('X_M4_%d_BAND' % i, m.plane_faces('M4_%d' % i, M4['band'][0], M4X[i], M4['d3'] / 2, 1)); sec('X_M4_%d_THR' % i, m.plane_faces('M4_%d' % i, Y_PBT0, M4X[i], M4['d3'] / 2, 1))
    for i in range(2):
        a = (M5X[i][0] + dx, M5X[i][1] + dz)
        sec('X_M5_%d_BAND' % i, m.plane_faces('M5_%d' % i, M5['band'][0], a, M5['d'] / 2, 1)); sec('X_M5_%d_PLANE' % i, m.plane_faces('M5_%d' % i, Y_C_IN, a, M5['d3'] / 2, -1))
        sec('X_M5_%d_THR' % i, m.plane_faces('M5_%d' % i, M5['y_eng'], a, M5['d3'] / 2, -1))
    info['sections'] = secs
    # ---------- output node set (mount + gate points + far-field points), contact-related node sets for the post-processor
    pts = np.array(GATES + FAR, float); dpt = np.min(np.linalg.norm(X[:, None, :] - pts[None], axis=2), axis=1) if len(X) < 3_000_000 else None
    mnt = (X[:, 0] > 60) & (X[:, 0] < 175) & (X[:, 2] < 200) & (X[:, 1] > -52) | (dpt < 8)
    nm_ = np.nonzero(mnt)[0] + 1; f.write('*NSET, NSET=NMOUNT\n'); _w(f, list(nm_), 12)
    np.save(os.path.join(d, 'nmount.npy'), nm_)
    # ---------- steps
    pre = {b: PRE[k][combo[j]] for j, k in enumerate('PSC') for b in ([ 'POST'] if k == 'P' else (['M4_%d' % i for i in range(4)] if k == 'S' else ['M5_%d' % i for i in range(2)]))}
    dT = json.loads(kw['dT']) if kw.get('dT') else {}
    def dt(b, stage):     # stage A/B/C temperature of bolt b (calibrated, else first guess from a stiffness estimate)
        key = '%s@%s' % (b, stage)
        if key in dT: return dT[key]
        tgt = target(b, stage); E = MAT['ST'][0]; r = {'POST': POST['d3'] / 2, 'M5': M5['d'] / 2, 'M4': M4['d3'] / 2}[b.split('_')[0]]
        Lc = {'POST': 25.0, 'M4': 16.0, 'M5': 10.0}[b.split('_')[0]]                   # rough clamp + bolt compliance length, mm
        return -tgt * Lc / (E * math.pi * r * r) / 1.0e-3                               # band strain needed / alpha
    def target(b, stage):
        k = b.split('_')[0]; full = pre[b]
        if k == 'POST': return full
        if k == 'M5': return SNUG if stage == 'A' else full
        return full if stage == 'C' else SNUG
    info['targets'] = {b: {s_: target(b, s_) for s_ in 'ABC'} for b in bandn}
    info['dT'] = {'%s@%s' % (b, s_): dt(b, s_) for b in bandn for s_ in 'ABC'}
    outs = ('*NODE FILE, NSET=NMOUNT\nU\n*EL FILE, NSET=NMOUNT\nS, PEEQ\n*CONTACT FILE\nCDIS, CSTR\n'
            '*NODE PRINT, NSET=FIXJ2, TOTALS=ONLY\nRF\n*NODE PRINT, NSET=BRP, TOTALS=ONLY\nRF\n*NODE PRINT, NSET=PINJ3, TOTALS=ONLY\nRF\n'
            '*NODE PRINT, NSET=NMASTER\nU, RF\n*NODE PRINT, NSET=NMASTER_ROT\nU, RF\n*NODE PRINT, NSET=NPIN\nU\n*NODE PRINT, NSET=NPIN_ROT\nU\n') + ''.join('*NODE PRINT, NSET=NPT_%s\nU, RF\n' % b for b in pt)
    outs += ''.join('*SECTION PRINT, SURFACE=%s, NAME=%s\nSOF, SOM, SOAREA\n' % (s_, s_) for s_ in secs)
    outs += ''.join('*SECTION PRINT, SURFACE=%s, NAME=P_%s\nSOF, SOM, SOAREA\n' % (s_, s_) for s_ in ('S_PBC_HOLE', 'S_SEAT', 'S_PBS_U', 'S_PBC_D') if s_ in info.get('surfs', {}))
    spr_ref = {}
    for c in set(chain + ['SPR1']):
        if np.linalg.norm(Fdir[c]) > 0 and kind == 'RUN':
            fs = spring_faces(Fdir[c]); nmr = 'SPR_' + c.replace('+', 'p').replace('-', 'm'); surf('S_' + nmr, fs)
            k = refnode(nmr, meta['spring_point']); f.write('*COUPLING, REF NODE=%d, SURFACE=S_%s, CONSTRAINT NAME=C_%s\n*DISTRIBUTING\n1, 3\n' % (k, nmr, nmr)); spr_ref[c] = k
    # weak grounding springs (numerical regularisation, SA): 10 nodes per contact-held body group, k_stab N/mm per dof (default 0.1).
    # They make the zero-pressure start (J0, start of step A) non-singular; at 0.1 N/mm they carry < 0.01 N at the mount's um displacements.
    kst = float(kw.get('kstab', 0.1))
    if kst > 0 and kind != 'J2':
        f.write('*ELEMENT, TYPE=SPRING1, ELSET=ESTAB\n'); ne = len(m.T) + 1; sn = []
        for grp in (['W_0'], ['W_1'], ['W_2'], ['W_3'], ['PBT', 'POST'], ['PBS'] + ['M4_%d' % i for i in range(4)], ['PBC', 'M5_0', 'M5_1']):
            nn = np.unique(m.T[np.isin(m.B, [BODIES.index(b) for b in grp])][:, :4]); pick = nn[np.linspace(0, len(nn) - 1, 10).astype(int)]
            gname = 'STAB_' + '_'.join(grp[:2]); f.write('*NSET, NSET=N%s\n' % gname); _w(f, [int(q) + 1 for q in pick], 12); outs += '*NODE PRINT, NSET=N%s\nU\n' % gname
            info.setdefault('stab_groups', {})[gname] = [int(q) + 1 for q in pick]
            for n_ in pick:
                for dof in (1, 2, 3): f.write('%d, %d\n' % (ne, n_ + 1)); sn.append((ne, dof)); ne += 1
        for k_, (e_, dof) in enumerate(sn):
            f.write('*ELSET, ELSET=ESTAB%d\n%d\n*SPRING, ELSET=ESTAB%d\n%d\n%g\n' % (k_, e_, k_, dof, kst))
        info['kstab'] = kst; info['nstab'] = len(sn)
    f.write('*BOUNDARY\nFIXJ2, 1, 3\nBRP, 1, 1\nBRP, 3, 3\n')
    for c, k in spr_ref.items():
        if c not in chain: f.write('%d, 1, 3\n' % k)          # unused spring couplings: held at zero load is wrong -> only couplings of this chain are created
    last_t = [None]
    q0 = float(kw.get('q0', 0.0))     # SA: ccx's own average force (~0.007 N over the mostly unloaded link) made R_n unreachable; q0 = reference average force, N
    rn = float(kw.get('rn', 0.005))   # ccx R_n (residual / average force); default 0.005. SA: ccx averages over ALL dofs (q ~0.004 N here)
    CTRL = '*CONTROLS, PARAMETERS=FIELD\n%g, 0.01\n' % rn if rn != 0.005 else '*CONTROLS, RESET\n'
    if kw.get('contact'): CTRL += '*CONTROLS, PARAMETERS=CONTACT\n%s\n' % kw['contact'].replace(':', ', ')     # e.g. contact=0.01:0.1:100:60 (delcon, alea, kscalemax, itf2f)
    info['controls'] = CTRL.strip().replace('\n', ' | ')
    def step(name, temps, loads, inc='0.25, 1.0, 1e-4, 0.25', out=True, ctrl=None, fixed=''):
        ctrl = CTRL if ctrl is None else ctrl
        f.write('** --- step %s\n*STEP, INC=1000, NLGEOM=NO\n*STATIC\n%s\n%s' % (name, inc, ctrl))
        if temps is None: temps = last_t[0] or {b: 0.0 for b in bandn}
        last_t[0] = temps
        if temps is not None:
            f.write('*TEMPERATURE\nNALL, 0.\n'); [f.write('NB_%s, %.6g\n' % (b, t)) for b, t in temps.items()]
        if fixed: f.write(('*BOUNDARY, FIXED\n' if name != 'Z0' else '*BOUNDARY\n') + fixed)
        f.write('*CLOAD, OP=NEW\n'); [f.write('%d, %d, %.6g\n' % (n, dof, v)) for n, dof, v in loads]
        if out: f.write(outs)
        f.write('*END STEP\n'); info['steps'].append(name)
    def case_loads(c, s):
        cv = cases[c]; L = []
        for k in range(3):
            L.append((rM, k + 1, s * cv['F'][k])); L.append((rMr, k + 1, s * cv['M'][k]))
        if c in spr_ref:
            for k in range(3): L.append((spr_ref[c], k + 1, s * cv['Fspr'][k]))
        return L
    method = kw.get('pre', 'mpc'); info['preload_method'] = method
    def pre_loads(stage):
        L = []
        for b in pt:
            k = b.split('_')[0]
            if (k == 'POST' and stage != 'A') or (k == 'M5' and stage == 'C'): continue      # held by *BOUNDARY, FIXED
            L.append((pt[b], 1, -target(b, stage)))
        return L
    def fixed_after(stage):
        return [pt[b] for b in pt if (b == 'POST' and stage in 'BCL') or (b.startswith('M5') and stage in 'CL') or (b.startswith('M4') and stage == 'L')]
    def step_pre(name, stage, loads, **k2):
        extra = ''.join('%d, 1, 1\n' % n_ for n_ in fixed_after(stage))
        step(name, None if method == 'mpc' else {b: dt(b, stage) for b in bandn}, loads, fixed=extra, **k2)
    if kind == 'J0':
        step('Z0', {b: 0.0 for b in bandn}, [], inc='1.0, 1.0, 1e-4, 1.0', ctrl='*CONTROLS, PARAMETERS=FIELD\n0.005, 10.\n*CONTROLS, PARAMETERS=CONTACT\n%s\n' % kw.get('z0contact', '1.0, 0.1, 100, 60'), fixed=''.join('%d, 1, 1\n' % n_ for n_ in pt.values()))
    elif kind == 'J2':
        f.write('*BOUNDARY\n' + ''.join('%d, 1, 1\n' % n_ for n_ in pt.values()))
        for c in chain: step('L_' + c, {b: 0.0 for b in bandn}, case_loads(c, 1.0), inc='1.0, 1.0, 1.0, 1.0')
    else:
        pinc = kw.get('preinc', '1.0, 1.0, 1e-4, 1.0')     # preload steps: JOB.md fixes 0.25 only for load / unload steps; SA uses one increment (cutbacks allowed)
        for st_ in 'ABC': step_pre(st_, st_, pre_loads(st_) if method == 'mpc' else [], inc=pinc)
        if int(kw.get('preonly', 0)) == 0:
            for c in chain:
                for k in range(1, (ncyc if len(chain) == 1 else 1) + 1):
                    step_pre('L%d_%s' % (k, c), 'L', case_loads(c, 1.0)); step_pre('U%d_%s' % (k, c), 'L', case_loads(c, 0.0))
            if p15:
                step_pre('P15_%s' % chain[-1], 'L', case_loads(chain[-1], 1.5))
    f.close()
    info['ref'] = ref; info['spring_ref'] = spr_ref; info['nodes'] = N; info['bandn'] = {b: int(len(v)) for b, v in bandn.items()}
    json.dump(info, open(os.path.join(d, 'meta.json'), 'w'), indent=1); print('INP', job, json.dumps({k: info[k] for k in ('steps', 'nsets', 'sections')})[:600])
    return os.path.join(d, job + '.inp')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'cases': build_cases()
    elif a[0] == 'seam': seam(float(a[1]) if len(a) > 1 else 5.0)
    elif a[0] == 'geocheck': sys.exit(0 if geocheck(a[1]) else 1)
    elif a[0] == 'mesh': mesh(a[1], float(a[2]), float(a[3]) if len(a) > 3 else 5.0)
    elif a[0] == 'inp': write_inp(a[1], a[2], a[3], **dict(q.split('=', 1) for q in a[4:]))
    else: raise SystemExit(__doc__)
