"""Fit / sweep check + renders for leader_arm.py.  Run: python check_arm.py [poses...]  (default: all poses)
- interference: volume of the common of every pair of parts that should not touch (> 1 mm^3 reported)
  * hardware of a module vs its own printed parts is skipped only for known press / screw fits (listed in ALLOW)
- renders: matplotlib tessellation, iso + side + top, per pose -> out/render_<pose>_<view>.png
"""
import sys, os, json, itertools
os.environ['KEEPOUT'] = '1'          # rev6: the hand keep-out rides in LA.main()'s parts for the pose checks
sys.argv = [sys.argv[0]] + sys.argv[1:]
import leader_arm as LA
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

OUT = LA.OUT
poses = sys.argv[1:] or list(LA.POSES)

# intended contacts (screw threads / press fits / clamped stacks) -> skip
def allowed(a, b):
    """rev1: module hardware vs links is CHECKED (rev0 skipped it and hid a J1 cover / base clash). Only pairs inside one
    module (checked in module_check) are skipped; self-tap screws are modelled at their core diameter, so they need no skip."""
    if {a, b} == {'link3_forearm_beam', 'link3_forearm_riser'}:   # rev2 half-lap: the two halves clamp face to face (1.6 mm3 sliver)
        return True
    if 'hand_env' in a + b:                                       # rev6 hand keep-out: not vs its own link, not vs the base (park = hands off)
        o = b if 'hand_env' in a else a
        return o.startswith(('link6_handle', 'handle_', 'nunchuk'))   # K-PARKHAND1: checked vs the base
    ja, jb = a[:2], b[:2]
    if ja == jb and a.startswith('J') and b.startswith('J'):
        return True
    return False

def vol(s):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p); return p.Mass()

def bbox(s):
    b = Bnd_Box(); BRepBndLib.Add_s(s.wrapped, b); return b.Get()

def overlap(b1, b2, tol=0.2):
    return not (b1[3] < b2[0] - tol or b2[3] < b1[0] - tol or b1[4] < b2[1] - tol or b2[4] < b1[1] - tol
                or b1[5] < b2[2] - tol or b2[5] < b1[2] - tol)

LAST_BB = [None]
def common_vol(a, b):
    c = BRepAlgoAPI_Common(a.wrapped, b.wrapped); c.Build()
    if not c.IsDone():
        raise RuntimeError('boolean Common failed (12-14 Astra: never pass silently)')
    sh = cq.Shape.cast(c.Shape()); v = vol(sh)
    LAST_BB[0] = [round(x, 1) for x in bbox(sh)] if v > 0.5 else None
    return v

_cb = cq.Workplane().box(10, 10, 10).val(); assert common_vol(_cb, _cb.translate(cq.Vector(5, 0, 0))) > 400, 'canary: a known 500 mm3 overlap must be found'   # 12-14 review

MODULE_PARTS = [None]
def module_check():
    """one module in its own frame: printed vs hardware vs board, all should be clear except designed fits."""
    O0 = (0, 0, 0); n0 = (0, 0, -1)                    # module frame == world (to_world with n = -z is identity)
    hw, pr = LA.module_parts('J2')
    parts = {}
    parts.update({'hw_' + k: v for k, v in hw.items()})
    parts.update({'pr_' + k: v for k, v in pr.items()})
    parts['board'] = LA.board_world('J2')
    h, _ = LA.housing_for('J2', (1, 0, 0)); parts['housing'] = h
    hub = LA.hubcut(LA.W(LA.hub_disc(), 'J2'), 'J2'); parts['hub'] = hub
    FITS = {frozenset(p) for p in [
        ('hw_bearing1', 'housing'), ('hw_bearing2', 'housing'),             # slip pocket, zero nominal clearance
        ('hw_bolt', 'hw_bearing1'), ('hw_bolt', 'hw_bearing2'),             # bolt through bores (nominal 8 = 8)
        ('hw_bolt', 'hw_nyloc'), ('hw_bolt', 'pr_magnet_cap'),              # threads
        ('hw_bolt', 'hw_washer0'), ('hw_bolt', 'hw_washer1'), ('hw_bolt', 'hw_washer2'), ('hw_bolt', 'hw_washer3'), ('hw_bolt', 'hw_washer4'),
        ('hw_magnet', 'pr_magnet_cap'),                                      # magnet pressed in the cap
    ]}
    for i in range(4):
        FITS |= {frozenset(('hw_m3_%d' % i, 'hw_m3nut_%d' % i))}
    for i in range(2):
        FITS |= {frozenset(('hw_m2_%d' % i, 'pr_cover_lid'))}               # self-tapping into the standoff
    MODULE_PARTS[0] = parts
    res = []
    keys = sorted(parts)
    bbs = {k: bbox(parts[k]) for k in keys}
    for a, b in itertools.combinations(keys, 2):
        if frozenset((a, b)) in FITS or not overlap(bbs[a], bbs[b]):
            continue
        v = common_vol(parts[a], parts[b])
        if v > 0.5 and not thread_fit(a, b, v):
            res.append((a, b, round(v, 2), LAST_BB[0]))
    return res

# rev6m: a screw modelled at full OD in its printed pilot overlaps it by the thread engagement only:
# M3 (d 3.0) in a d2.5 pilot = pi*(1.5^2 - 1.25^2) = 2.16 mm2 x engaged length. Accept ONLY that pair (screw vs the part it threads into) and only
# up to that volume + 5 %; anything larger is a real clash and is still reported (main 12-18, cloud gello_r6m stage A).
THREAD_ENG = {'hubset': 2.16 * 6.0, 'brake_m3x8': 2.16 * 5.0}      # M3x6 set screw full length in the hub; M3x8 brake screw 5 engaged in the ear
THREAD_OK = []
def thread_fit(a, b, v):
    for tag, lim in THREAD_ENG.items():
        for s_, o_ in ((a, b), (b, a)):
            if tag in s_ and (o_.startswith('link') or o_ in ('hub', 'housing')) and v <= lim * 1.05:
                THREAD_OK.append((s_, o_, round(v, 2))); return True
    return False

def pose_check(placed):
    keys = sorted(placed)
    bbs = {k: bbox(placed[k][0]) for k in keys}
    res = []
    for a, b in itertools.combinations(keys, 2):
        if allowed(a, b) or not overlap(bbs[a], bbs[b]):
            continue
        # only links vs links / links vs foreign modules / foreign module vs module
        v = common_vol(placed[a][0], placed[b][0])
        if v > 1.0 and not thread_fit(a, b, v):
            res.append((a, b, round(v, 1), LAST_BB[0]))
    return res

def tess(shape, tol=0.6):
    vs, fs = shape.tessellate(tol, 0.5)
    return np.array([[v.x, v.y, v.z] for v in vs]), fs

ZOOM = 0.62
TITLE = 'GELLO leader rev3, left arm, ' + LA.TAG + '  pose=%s %s  q=%s'
def render(placed, pose, views=(('iso', 25, -60), ('side', 0, -90), ('top', 90, -90))):
    meshes = []
    for k, (s, li) in placed.items():
        if any(t in k for t in ('m2_', 'washer')):
            continue
        V, F = tess(s, 0.8 if k.startswith('link') else 0.5)
        if len(F) == 0:
            continue
        col = (0.15, 0.35, 0.85) if (k.startswith('link') and li % 2 == 1) else (0.25, 0.25, 0.28) if k.startswith('link') \
            else (0.85, 0.86, 0.9) if ('tube' in k or 'nunchuk' in k) else (0.1, 0.45, 0.95) if k.endswith('clip') \
            else (0.12, 0.12, 0.14) if any(t in k for t in ('shell', 'trigger', 'cap_', 'stick_cap', 'clamp')) else (0.45, 0.45, 0.5) if 'FJH' in k \
            else (0.1, 0.5, 0.2) if 'board' in k else (0.8, 0.8, 0.82) if any(t in k for t in ('bolt', 'nyloc', 'bearing', 'm3')) \
            else (0.95, 0.6, 0.1)
        meshes.append((V, F, col))
    allv = np.vstack([m[0] for m in meshes])
    lo, hi = allv.min(0), allv.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * ZOOM
    files = []
    for name, el, az in views:
        fig = plt.figure(figsize=(10, 8), dpi=120); ax = fig.add_subplot(111, projection='3d')
        L = np.array([0.4, -0.5, 0.75]); L = L / np.linalg.norm(L)
        for V, F, col in meshes:
            T = np.array([V[list(f)] for f in F])
            nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nn = np.linalg.norm(nrm, axis=1, keepdims=True); nn[nn == 0] = 1
            k = 0.35 + 0.65 * np.abs((nrm / nn) @ L)
            fc = np.clip(np.outer(k, col), 0, 1)
            ax.add_collection3d(Poly3DCollection(T, facecolors=fc, edgecolors=fc, linewidths=0.1, shade=False))
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off()
        ax.set_title(TITLE % (pose, name, LA.POSES.get(pose, '')), fontsize=9)
        f = os.path.join(OUT, 'render_%s_%s_%s.png' % (LA.TAG, pose, name)); fig.savefig(f, bbox_inches='tight'); plt.close(fig)
        files.append(f)
    return files

report = {}
for p in poses:                                        # K-POSELIM1: every check pose inside every joint's limits
    for j, qv in LA.POSES[p].items():
        lo, hi = LA.J[j]['lim']; assert lo <= qv <= hi, (p, j, qv, lo, hi)
    sys.argv = [sys.argv[0], p]
    placed = LA.main()
    hits = pose_check(placed)
    report[p] = hits
    print(p, 'interferences:', hits)
    render(placed, p, views=(('iso', 25, -60), ('side', 0, -90)) if p != 'zero' else (('iso', 25, -60), ('side', 0, -90), ('top', 90, -90)))
_hp = LA.handle_parts(); _he = _hp['handle_hand_env']
report['hand_vs_handle'] = {k: round(common_vol(_he, v), 1) for k, v in [('guard_frame', _hp['_handle_frame']), ('clamp', _hp['handle_clamp']), ('c_body', _hp['handle_cbody'])] + [(k, v) for k, v in _hp.items() if k.startswith(('keeper_handle', 'handle_lap_', 'handle_m3x20', 'handle_nut'))]}   # rev6h: every keeper + handle screw / nut (review #5)
print('hand vs own handle parts (fingers inside the guard; want ~0):', report['hand_vs_handle'])
report['module'] = module_check()                     # needs info{} from a build
print('module interferences:', report['module'])
report['thread_engagement_accepted'] = sorted(set(THREAD_OK))
print('ACCEPTED thread engagement (screw vs its pilot, <= engagement volume):', report['thread_engagement_accepted'])
# half-section of the J2 module (cut at world x > 0 keeps the -x half), viewed along +x
ZOOM, TITLE = 1.0, 'J2 joint module, half section %s %s %s'
O = LA.J['J2']['O']
keep = cq.Workplane().box(60, 120, 120).translate((-30, O[1], O[2])).val()
sec = {}
for k, v in MODULE_PARTS[0].items():
    if k == 'housing' or k == 'hub':
        v = v.intersect(cq.Workplane().box(60, 60, 60).translate((O[0], O[1] + 8, O[2])).val())   # local only, no lugs far away
    try:
        c = v.intersect(keep)
    except Exception:
        c = cq.Compound.makeCompound([sv.intersect(keep) for sv in v.Solids()])
    if c.Volume() > 0.01:
        sec[('link_' if k in ('housing', 'hub') else 'J2_') + k] = (c, 1 if k == 'housing' else 2)
render(sec, 'module', views=(('section', 0, 0), ('section_iso', 20, 30)))
json.dump(report, open(os.path.join(OUT, 'check_report_%s.json' % LA.TAG), 'w'), indent=1)
print('done')
