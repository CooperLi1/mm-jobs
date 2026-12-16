"""sbB_exact_clearance: exact BRep check of the SB-RACK RC (v3) with its boards, plugs, leads and M8 screws against the
placed carriage neighbours (Onshape export 6cbedb3c, mid stroke), the fixed crown / lift at 3 bar heights, plug pull-out,
M8 driver access and rack lift-out. Self-contained: reads only ./inputs, writes only ./out. Relative paths only.

Frames: 'mid' = robot frame at MID stroke (crossbar top z = 784.45). Rack STEPs and sbB_rack.py are carriage frame
(dz above the crossbar top): mid z = dz + 784.45. Fixed (column) parts at bar b move by (784.45 - b) in the mid frame.
"""
import os, sys, json, re, time, itertools
import numpy as np, cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

J = os.path.dirname(os.path.abspath(__file__)); IN = os.path.join(J, 'inputs'); OUT = os.path.join(J, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, IN); import sbB_rack as S
MID = 784.45; BARS = (384.45, 784.45, 1192.45); PRE = 30.0          # bbox prefilter (mm): pairs farther apart are reported as '> PRE'
LOG = open(os.path.join(OUT, 'check.log'), 'w')
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()

def mv(s, dx=0, dy=0, dz=0): return s.translate(cq.Vector(dx, dy, dz))
def vol(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, g); return g.Mass()
def bb(s): b = s.BoundingBox(); return np.array([b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax])
def bbgap(a, b): return max(max(b[:3] - a[3:]), max(a[:3] - b[3:]))
def pair(a, b, pre=PRE):
    """(overlap mm3, min distance mm, point on a, point on b) or None when the bboxes are > pre apart"""
    g = bbgap(bb(a), bb(b))
    if g > pre: return None
    ov = vol(cq.Shape.cast(BRepAlgoAPI_Common(a.wrapped, b.wrapped).Shape()))
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    if not d.IsDone(): return (ov, None, None, None)
    p1, p2 = d.PointOnShape1(1), d.PointOnShape2(1)
    return (ov, d.Value(), (p1.X(), p1.Y(), p1.Z() - MID), (p2.X(), p2.Y(), p2.Z() - MID))
def box(b):                                   # sbB_rack ('box', lo, hi) in carriage frame -> solid in mid frame
    lo, hi = b[1], b[2]
    return cq.Solid.makeBox(*(hi - lo), cq.Vector(lo[0], lo[1], lo[2] + MID))
def tube(t):                                  # sbB_rack ('tube', points, r) -> compound of cylinders + joint spheres, mid frame
    p, r = np.asarray(t[1], float), float(t[2]); sol = []
    for a, b in zip(p[:-1], p[1:]):
        v = b - a; L = float(np.linalg.norm(v))
        if L < 1e-6: continue
        sol.append(cq.Solid.makeCylinder(r, L, cq.Vector(a[0], a[1], a[2] + MID), cq.Vector(*(v / L))))
    for a in p[1:-1]: sol.append(cq.Solid.makeSphere(r, cq.Vector(a[0], a[1], a[2] + MID)))
    return cq.Compound.makeCompound(sol)
def solid_of(it): return box(it) if it[0] == 'box' else tube(it)

t0 = time.time(); RES = {}
# ------------------------------------------------------------------ rack parts (released v3 STEPs)
R = os.path.join(IN, 'rack'); bj = json.load(open(os.path.join(R, 'build.json')))
RACK = {'SB_base': mv(cq.importers.importStep(os.path.join(R, 'SB_base.step')).val(), dz=MID)}
TN = {'tray0': 'SB_R', 'tray1': 'SA_L', 'tray2': 'SA_R', 'tray3': 'SB_L'}
for k, pl in bj['assembly']['placements'].items():
    RACK['tray_' + TN[k]] = mv(cq.importers.importStep(os.path.join(R, pl['part'] + '.step')).val(), dx=pl['dx'], dz=MID)
G, m = S.geometry(4)
# ------------------------------------------------------------------ real XT30 splitter boards (rev 2 STEP), one per tray
# Board frame (README): KiCad x right / y down, origin top-left, 31 x 33 x 1.6; holes (5, 4) / (5, 29) => the IN edge is KiCad x = 0
# and lies on the tray's IN side; KiCad y spans the 33 board height (rack z); component side (STEP +z) faces rack +x.
bs = cq.importers.importStep(os.path.join(IN, 'xt30_splitter.step')).val()
pcb = [s for s in bs.Solids() if (lambda d: 1.3 < d[0] < 1.7 and abs(d[1] - 31) < 0.2 and abs(d[2] - 33) < 0.2)(sorted(bb(s)[3:] - bb(s)[:3]))]   # STEP substrate is 1.44 thick
assert len(pcb) == 1, 'PCB substrate not found by size 1.6 x 31 x 33: %s' % [list(np.round(bb(s)[3:] - bb(s)[:3], 2)) for s in bs.Solids()][:12]
pb = bb(pcb[0]); log('board STEP pcb bbox', np.round(pb, 2), 'solids', len(bs.Solids()))
assert abs((pb[3] - pb[0]) - 31.0) < 0.2 and abs((pb[4] - pb[1]) - 33.0) < 0.2, 'expected KiCad x = 31 along STEP x, 33 along STEP y'
IN_SIDE = dict(SB_R=1, SA_L=1, SA_R=1, SB_L=-1)
BOARDS = {}
for k, name in enumerate(('SB_R', 'SA_L', 'SA_R', 'SB_L')):
    xa = m['xs'][k]; br = xa - S.BOARD['axis_h'] - S.BOARD['t']; s_ = IN_SIDE[name]
    # raw STEP (X, Y, Z) -> rack: x = br + (Z - zmin); y = y1 - (X - xmin) (+y IN) or y0 + (X - xmin) (-y IN); z picked so det = +1
    Rm = np.array([[0, 0, 1], [-s_, 0, 0], [0, -s_, 0]], float); assert np.linalg.det(Rm) > 0
    o = np.array([pb[0], pb[4] if s_ > 0 else pb[1], pb[2]])
    tgt = np.array([br, m['y1'] if s_ > 0 else m['y0'], m['zc'] + MID - 16.5])   # origin corner -> board bottom edge (holes symmetric in z)
    T = gp_Trsf(); tr = tgt - Rm @ o
    T.SetValues(*Rm[0], tr[0], *Rm[1], tr[1], *Rm[2], tr[2])
    sh = cq.Shape.cast(BRepBuilderAPI_Transform(bs.wrapped, T, True).Shape())
    BOARDS['board_' + name] = sh
    pbb = bb(cq.Shape.cast(BRepBuilderAPI_Transform(pcb[0].wrapped, T, True).Shape()))
    exp = G['board%d' % k]; err = np.abs(np.r_[pbb[:3] - (exp[1] + [0, 0, MID]), pbb[3:] - (exp[2] + [0, 0, MID])]).max()
    log('placed', name, 'pcb bbox (carriage)', np.round(pbb - [0, 0, MID, 0, 0, MID], 2), 'vs model box err', round(float(err), 3))
    assert err < 0.3, 'board placement disagrees with sbB_rack.geometry() by %.2f mm' % err
    assert bb(sh)[3] > br + S.BOARD['t'] + 3.0, 'components not on the +x (front) side: check the STEP z direction'
# ------------------------------------------------------------------ M8 rack screws (x 279, y +-78): SHCS d13 k8 + DIN 125 16/8.4 x 1.6 on the flange seat
HW = {}
for s_ in (1, -1):
    z0 = S.ARM['t'] - S.M8_SEAT['depth'] + MID
    w = cq.Solid.makeCylinder(8.0, S.M8_WASHER, cq.Vector(279, s_ * 78, z0))
    h = cq.Solid.makeCylinder(6.5, 8.0, cq.Vector(279, s_ * 78, z0 + S.M8_WASHER))
    HW['rack M8 %+d' % s_] = cq.Compound.makeCompound([w, h])
M8TOP = S.ARM['t'] - S.M8_SEAT['depth'] + S.M8_WASHER + 8.0      # carriage dz of the head top
# ------------------------------------------------------------------ plugs, boots and leads (sbB_rack.wiring4)
W = S.wiring4(m); PLUGS = {n: box(v) for n, v in W.items() if n.startswith(('plug ', 'boot ')) and v[0] == 'box'}
LEADS = {n: tube(v) for n, v in W.items() if v[0] == 'tube'}
log('plugs/boots', len(PLUGS), 'leads', len(LEADS), sorted(LEADS))
# ------------------------------------------------------------------ neighbours: placed Onshape export (mid frame) + modelled extras
man = json.load(open(os.path.join(IN, 'placed', 'manifest.json')))
NB = {n: cq.importers.importStep(os.path.join(IN, 'placed', os.path.basename(d['file']))).val() for n, d in man.items()}
LID = [n for n in NB if n.startswith('CD ') or 'deck_lid' in n or n.startswith('TI ')]
log('neighbours', len(NB), '| lid-like (off for driver / lift-out):', LID)
# missing -y mast screws (Onshape has only +y web + foot screw): mirror every +y M8 SHCS / washer that has no -y partner
scr = {n: s for n, s in NB.items() if re.search(r'M8x1\.25|washer.*M8', n)}
for n, s in list(scr.items()):
    c = (bb(s)[:3] + bb(s)[3:]) / 2
    if c[1] > 5 and not any(abs(((bb(t)[:3] + bb(t)[3:]) / 2)[1] + c[1]) < 2 and abs(((bb(t)[:3] + bb(t)[3:]) / 2)[0] - c[0]) < 2 for t in scr.values()):
        NB['MIRRORED -y ' + n] = s.mirror('XZ'); log('added mirror of', n, 'at y', round(-c[1], 2))
for n, b in S.obst_boxes().items():
    if n.startswith(('mast rear M8', 'EC1', 'TB', 'Pi 5', 'A6')): continue        # mast screws come from Onshape (+mirror); boards are placed parts
    NB['model ' + n] = box(b)
CABLES = {'cable ' + n: tube(t) for n, t in S.obst_cables().items()}
# fixed parts at bar heights: crown (robot frame, column-fixed) and the fixed lift solids
crown = cq.importers.importStep(os.path.join(IN, 'crown.step')).val(); log('crown bbox (robot frame as exported)', np.round(bb(crown), 1))
lift = cq.importers.importStep(os.path.join(IN, 'lift_5.3d.step')).val().Solids()
FIX = [s for s in lift if (bb(s)[5] - bb(s)[2]) > 900 or bb(s)[5] < 300]        # column-length parts or base-level parts = fixed
log('lift solids', len(lift), 'classed fixed', len(FIX), '(height > 900 or top < z 300; moving carriage parts are in the placed export)')

def table(A, B, tag, pre=PRE, skip=lambda a, b: False):
    rows = []
    for (an, a), (bn, b) in itertools.product(A.items(), B.items()):
        if skip(an, bn): continue
        r = pair(a, b, pre)
        if r is None: continue
        ov, d, pa, pb_ = r
        rows.append(dict(check=tag, a=an, b=bn, overlap_mm3=round(ov, 3), min_gap=None if d is None else round(d, 3),
                         at_a=None if pa is None else [round(v, 2) for v in pa], at_b=None if pb_ is None else [round(v, 2) for v in pb_]))
    return rows

ALL = []
RIGID = {**RACK, **BOARDS, **HW}
own = lambda an, bn: False
# 1+2: rack + boards + M8 hardware + plugs vs every placed neighbour, mid stroke (carriage-frame parts do not change with bar)
ALL += table({**RIGID, **PLUGS}, NB, 'C1/C2 rigid+plugs vs neighbours (any bar)')
log('C1/C2 rows', len(ALL), round(time.time() - t0), 's')
# internal: plugs vs rack parts other than their own board / tray (plug boxes touch their own connector by design)
def ownb(an, bn):
    b = an.split(' ', 1)[1].split('.')[0]
    return bn in ('board_' + b, 'tray_' + b)
ALL += table(PLUGS, {**RACK, **BOARDS, **HW}, 'C1 plugs vs rack (not own board/tray)', skip=ownb)
# 2b: fixed crown / lift at the 3 bar heights
REG = np.array([bb(s) for s in {**RIGID, **PLUGS, **LEADS}.values()]); REG = np.r_[REG[:, :3].min(0), REG[:, 3:].max(0)]
for bar in BARS:
    sh = {'crown @bar %.2f' % bar: mv(crown, dz=MID - bar)}
    for i, s in enumerate(FIX):
        ss = mv(s, dz=MID - bar)
        if bbgap(bb(ss), REG) < 60.0: sh['lift fixed #%d @bar %.2f' % (i, bar)] = ss
    log('bar', bar, 'fixed solids near the rack:', len(sh) - 1)
    ALL += table({**RIGID, **PLUGS, **LEADS}, sh, 'C2 vs fixed @bar %.2f' % bar, pre=60.0)
log('C2 fixed done', round(time.time() - t0), 's')
# 3: leads vs neighbours, cables and rack (not the board they plug into)
ALL += table(LEADS, {**NB, **RACK, **HW}, 'C3 leads vs rigid')
ALL += table(LEADS, CABLES, 'C3 leads vs other cables')
log('C3 done', round(time.time() - t0), 's')
# 4: plug pull-out: each plug+boot swept 15 mm further along its own y direction
SW = {}
for n, v in W.items():
    if n.startswith('plug ') and v[0] == 'box':
        bt = W['boot ' + n[5:]]; lo = np.minimum(v[1], bt[1]); hi = np.maximum(v[2], bt[2])
        cy = (v[1][1] + v[2][1]) / 2; s_ = 1 if (bt[1][1] + bt[2][1]) / 2 > cy else -1
        lo2, hi2 = lo.copy(), hi.copy()
        if s_ > 0: hi2[1] += 15.0
        else: lo2[1] -= 15.0
        SW['pull ' + n[5:]] = box(('box', lo2, hi2))
ALL += table(SW, {**NB, **RACK, **BOARDS, **HW}, 'C4 plug pull-out 15 vs rigid', skip=lambda an, bn: ownb('x ' + an[5:], bn))
# 5: M8 driver (lid off): cylinder d10 (T-handle / ball-end key shaft) on the screw axis from the head top up 120 mm
DRV = {'driver %+d' % s_: cq.Solid.makeCylinder(5.0, 120.0, cq.Vector(279, s_ * 78, M8TOP + MID)) for s_ in (1, -1)}
NBnolid = {n: s for n, s in NB.items() if n not in LID}
ALL += table(DRV, {**NBnolid, **RACK, **BOARDS}, 'C5 M8 driver d10 x 120 (lid off)')
for bar in BARS:
    ALL += table({n: HW[n] for n in HW}, {'crown @bar %.2f' % bar: mv(crown, dz=MID - bar)}, 'C5 M8 head vs crown @bar %.2f' % bar, pre=200.0)
# 6: lift-out, lid off: rack + boards + plugs straight up 0..60 in 2 mm steps; first contact with anything
LO = {**RACK, **BOARDS, **PLUGS}; first = None
for dz in np.arange(2.0, 60.1, 2.0):
    hit = []
    for an, a in LO.items():
        aa = mv(a, dz=dz)
        for bn, b in {**NBnolid, **CABLES}.items():
            if bn.startswith('crossbar') or 'T-nut' in bn or 'MIRRORED' in bn or bn.startswith('Hex_socket') or 'washer' in bn.lower(): continue
            if bbgap(bb(aa), bb(b)) > 0.5: continue
            if vol(cq.Shape.cast(BRepAlgoAPI_Common(aa.wrapped, b.wrapped).Shape())) > 1e-3: hit.append((an, bn))
    if hit: first = (float(dz), hit[:10]); break
RES['C6_liftout_first_contact'] = first if first else 'none up to 60'
log('C6 lift-out', RES['C6_liftout_first_contact'])
# ------------------------------------------------------------------ write
def flag(r, lim): return r['overlap_mm3'] > 1e-3 or (r['min_gap'] is not None and r['min_gap'] < lim)
CONTACT = lambda r: (r['a'] == 'SB_base' and 'crossbar' in r['b'] and r['overlap_mm3'] < 0.5)   # pads / flange seat on the bar: contact by design
lim = lambda r: 0.5 if r['check'].startswith('C3') else (0.0 if r['check'].startswith(('C4', 'C5 M8 driver')) else 1.0)
with open(os.path.join(OUT, 'gaps.csv'), 'w') as f:
    f.write('check,a,b,overlap_mm3,min_gap,at_a_dz,at_b_dz,flag\n')
    for r in ALL:
        fl = 'contact-by-design' if CONTACT(r) else ('FLAG' if flag(r, lim(r)) else '')
        r['flag'] = fl
        f.write('"%s","%s","%s",%s,%s,"%s","%s",%s\n' % (r['check'], r['a'], r['b'], r['overlap_mm3'], r['min_gap'], r['at_a'], r['at_b'], fl))
json.dump(dict(rows=ALL, res=RES, runtime_s=round(time.time() - t0)), open(os.path.join(OUT, 'result.json'), 'w'), indent=1)
F = [r for r in ALL if r['flag'] == 'FLAG']
with open(os.path.join(OUT, 'RESULT.md'), 'w') as f:
    f.write(('PASS' if not F and not isinstance(first, tuple) else 'FLAGS: %d pair(s)%s' % (len(F), ', lift-out contact' if isinstance(first, tuple) else '')) + '\n\n')
    f.write('Run time %d s. Pairs computed %d (bbox prefilter %g mm; C2 60, C5 crown 200).\n\n' % (time.time() - t0, len(ALL), PRE))
    f.write('Lift-out (lid off, 2 mm steps): %s\n\n' % (RES['C6_liftout_first_contact'],))
    f.write('| check | a | b | overlap mm3 | min gap | at a (dz) | at b (dz) |\n|---|---|---|---|---|---|---|\n')
    for r in sorted(F, key=lambda r: (r['check'], r['min_gap'] if r['min_gap'] is not None else -1)):
        f.write('| %s | %s | %s | %s | %s | %s | %s |\n' % (r['check'], r['a'], r['b'], r['overlap_mm3'], r['min_gap'], r['at_a'], r['at_b']))
    f.write('\nSmallest gap per check:\n\n')
    for c in sorted({r['check'] for r in ALL}):
        rr = [r for r in ALL if r['check'] == c and r['min_gap'] is not None and r['flag'] != 'contact-by-design']
        if rr: b = min(rr, key=lambda r: r['min_gap']); f.write('- %s: %s vs %s = %.3f (overlap %s)\n' % (c, b['a'], b['b'], b['min_gap'], b['overlap_mm3']))
log('done', len(ALL), 'rows', len(F), 'flagged', round(time.time() - t0), 's')
