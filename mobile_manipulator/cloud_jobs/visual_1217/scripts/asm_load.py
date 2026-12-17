"""Load robot #1 for the 12-17 visual review: V2 arm (arm_v2b.py, posed by its own AXES) + arm covers + the robot body.
Must be imported from a copy placed in cad/v2_arm/arm_covers (same paths as views66.py). Read-only."""
import os, sys, json, math, time, glob
import numpy as np
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__))
J = os.environ['VJ']                                     # job folder (inputs/)
SB = os.environ['SBB']                                   # sbB_exact_clearance/inputs (lift_5.3d.step + placed/)
BAR0 = 784.45; BAR_LO, BAR_HI = 384.45, 1184.45          # covers26 ctx.py: BAR0, LO, HI
T0 = time.time()
def log(*a): print('[%5.0fs]' % (time.time() - T0), *a, flush=True)

ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py')); LOOPS = os.path.join(os.path.dirname(ARM), 'out_loops')
ALT_LT = os.path.normpath(os.path.join(HERE, '..', '..', 'assembly', 'onshape_param', 'armv2p', 'ref', 'loops_fbfa5453', 'LT_L.step'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
P = g['P']; AXES = g['AXES']; posed_one = g['posed_one']; GRIP_REAL = g['GRIP_REAL']
log('arm loaded', len(P), 'parts')
imp = lambda p: cq.importers.importStep(p).val()

COVERS = dict(CV1_hub=1, CV1_front=1, CV1_rear=1, CV1_cheek=1, CV2_in=2, CV2_out=2, CV2_knuckle_shield=2, CV3_in=3, CV3_out=3, CV4_in=4, CV4_out=4, CV5_L=5, CV5_R=5)
CV_SRC = {}
cv = {}
for nm, li in COVERS.items():
    for p in (os.path.join(J, 'inputs', 'arm_covers', nm + '.step'), os.path.join(HERE, 'nb66', nm + '.step')):
        if os.path.exists(p): cv[nm] = (imp(p), li); CV_SRC[nm] = p; break
    else: log('MISSING cover', nm)
log('covers', {k: os.path.relpath(v, HERE) for k, v in CV_SRC.items()})
LOOPSTEP = []
for f, li in ((ALT_LT if os.path.exists(ALT_LT) else os.path.join(LOOPS, 'LT_L.step'), 0), (os.path.join(LOOPS, 'LD_L.step'), 1)):
    if os.path.exists(f): LOOPSTEP.append((imp(f), li, os.path.basename(f)))

def rot(p, a, deg):
    """4x4: right-hand rotation by deg about the line through p along a (as OCC gp_Ax1 rotate)"""
    a = np.asarray(a, float); a = a / np.linalg.norm(a); th = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    R = np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K; M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.asarray(p, float) - R @ np.asarray(p, float); return M
def link_M(li, q):
    """posed_one applies j = 6..1 in turn (each about its home axis) for j <= li: M = R1 @ R2 @ ... @ R_li"""
    M = np.eye(4)
    for j in sorted(q, reverse=True):
        if q[j] and li >= j: p, a = AXES[j]; M = rot(p, a, q[j]) @ M
    return M

def arm_items():
    """[(name, shape, link, kind)] in arm frame A (left arm)"""
    it = []
    for k, (s_, li, kind) in P.items():
        if k == 'GRIP' or kind == 'capenv' or k.startswith('h_CVsk'): continue
        it.append((k, s_, li, kind))
    it.append(('GRIP_REAL', GRIP_REAL, 6, 'gripper'))
    for nm, (s_, li) in cv.items(): it.append((nm, s_, li, 'cover'))
    for s_, li, nm in LOOPSTEP: it.append(('loop_' + nm, s_, li, 'loop'))
    return it

def bb(s): b = s.BoundingBox(); return np.array([b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax])

# ---- body
def body_items():
    """[(name, shape, group, moves_with_carriage)] in robot frame at bar BAR0"""
    out = []
    lift = imp(os.path.join(SB, 'lift_5.3d.step')).Solids(); placed = []
    for f in sorted(glob.glob(os.path.join(SB, 'placed', '*.step'))):
        if 'IB_USB_VBUS' in f: continue                           # 33 MB injector board inside the carriage, not visible (left out for time)
        try: placed.append((os.path.basename(f)[:-5], imp(f)))
        except Exception as e: log('placed fail', f, repr(e))
    pbb = [bb(s) for _, s in placed]
    nfix = nmov = ndup = 0
    for i, s in enumerate(lift):
        b = bb(s); fixed = (b[5] - b[2]) > 900 or b[5] < 300
        if not fixed and any(np.abs(b - q).max() < 1.0 for q in pbb): ndup += 1; continue
        out.append(('lift#%d' % i, s, 'lift', not fixed)); nfix += fixed; nmov += (not fixed)
    log('lift solids', len(lift), 'fixed', nfix, 'moving', nmov, 'dropped as duplicates of the placed export', ndup)
    for n, s in placed: out.append((n, s, 'carriage', True))
    for f in sorted(glob.glob(os.path.join(J, 'inputs', 'covers_r5', '*.step'))):
        n = os.path.basename(f)[:-5]
        if n == 'x_tube': continue
        out.append(('cov_' + n, imp(f), 'cover_body', False))
    for f in ('C4_pY.step', 'C4_mY.step'):
        s = imp(os.path.join(J, 'inputs', 'metal', f)); log('C4 bbox', f, bb(s).round(1).tolist())
        out.append((f[:-5], s, 'c4', False))
    return out

def npz_meshes():
    out = []
    for f in ('base.npz', 'wheels.npz'):
        z = np.load(os.path.join(J, 'inputs', 'base', f)); out.append((f[:-4], z['P'].astype(float), z['T']))
    return out

def placement(log_=True):
    """arm frame -> robot frame for the left arm, from the Onshape-placed B0_L vs arm_v2b B0 (bboxes)."""
    b_arm = bb(P['B0'][0]); res = {}
    for side in ('L', 'R'):
        f = glob.glob(os.path.join(SB, 'placed', 'B0_%s_*.step' % side))[0]; b = bb(imp(f)); res[side] = b
    ext_arm = b_arm[3:] - b_arm[:3]; ext_L = res['L'][3:] - res['L'][:3]
    off = (res['L'][3:] + res['L'][:3]) / 2 - (b_arm[3:] + b_arm[:3]) / 2
    info = dict(B0_arm_bbox=b_arm.round(2).tolist(), B0_L_bbox=res['L'].round(2).tolist(), B0_R_bbox=res['R'].round(2).tolist(),
                extents_arm=ext_arm.round(2).tolist(), extents_L=ext_L.round(2).tolist(), offset_from_B0=off.round(2).tolist(), doc_offset=[299, 238, BAR0])
    if log_: log('PLACEMENT', json.dumps(info))
    return off, info
