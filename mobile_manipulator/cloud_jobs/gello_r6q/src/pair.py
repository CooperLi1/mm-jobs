"""Right arm + pair base for the GELLO leader (rev3). Run on the 2nd Mac: python pair.py -> out/pair_<tag>.json, out/pair_<tag>_*.png,
out/parts_R/*.step (handed printed parts only).

RIGHT ARM = the y-mirror of the left (the follower's right arm is a y-mirror, SCOPE 1).
- Every printed part and every round / hex hardware part is mirrored (y -> -y).
- The sensor boards are NOT mirrored: a real board can't be. Each right board is the left board mirrored in its own module-local x
  (its 2 M2 holes at x +-13.5 and the IC on the axis map onto themselves) and then mirrored in world y. The two mirrors make a
  proper rotation. The IDC header lands on the other side of the axis, so it is checked against its own module below.
- Joint signs: J2-J4 are unchanged (their axes are +-y). J1, J5, J6 flip: q_R = (-J1, J2, J3, J4, -J5, -J6). Limits for those
  three are mirrored too, and software handles it with a sign vector.

PAIR BASE (one per pair; robot left arm at +y):
- J1 spacing 476 (follower, SCOPE 1), so the arms sit at y +-238.
- Each arm keeps its own foot on its own 2020 bar along x (r6p: 500 long, x -150 .. 350: the rest post stands on it behind the base, the handle stand in front), 3 x M5 hammer nuts + 2 for the stand + 2 for the rest post.
- One 2020 cross bar along y (600), x -170 .. -150, under the rear ends (r6p: moved 45 back from -125 so the post fits between the T plate and the base).
- Each T-joint gets a flat 2020 T joining plate (3 mm, 3 + 2 M5 hammer nuts) on top.
- 2 C-clamps at the cross bar's outboard ends hold it to the desk. Desk = the bars' underside, z = Z_MOUNT - 20.

CHECKS:
1. Right arm, poses zero / ready / reach / fold / side / park (right joint signs), every part pair, the same rules as check_arm.
   This also catches the board / module pairs that check_arm skips (same-joint pairs). Left arm: the same board pairs, for
   reference.
2. Pair: left arm vs right arm, and both vs the base bars / plates / clamps, in zero / ready / park / fold. J1 at 0 means both
   arms point forward.
3. The lowest point of each arm in every pose vs the desk.
4. Handedness of every printed design (LESSONS P92). Mirror it across each principal plane through its centroid. Overlap >= 0.995
   means it is its own mirror, so it is the same file for both arms. Otherwise it is HANDED and gets an R file in out/parts_R/.
5. Renders: the pair in park and zero (iso + top), and a close-up of one right-arm module."""
import sys, os, json, itertools, math
sys.argv = sys.argv[:1]
import leader_arm as LA
import cadquery as cq
import numpy as np
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

OUT = LA.OUT
YJ1 = 476.0 / 2
def vol(s):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p); return p.Mass()
def bbox(s):
    b = Bnd_Box(); BRepBndLib.Add_s(s.wrapped, b); return b.Get()
def overlap(b1, b2, tol=0.2):
    return not (b1[3] < b2[0] - tol or b2[3] < b1[0] - tol or b1[4] < b2[1] - tol or b2[4] < b1[1] - tol or b1[5] < b2[2] - tol or b2[5] < b1[2] - tol)
def common(a, b):
    c = BRepAlgoAPI_Common(a.wrapped, b.wrapped); c.Build()
    if not c.IsDone(): raise RuntimeError('boolean Common failed')
    sh = cq.Shape.cast(c.Shape()); v = vol(sh)
    return v, ([round(x, 1) for x in bbox(sh)] if v > 0.5 else None)
_cb = cq.Workplane().box(10, 10, 10).val(); assert common(_cb, _cb.translate(cq.Vector(5, 0, 0)))[0] > 400, 'canary: a known 500 mm3 overlap must be found'   # 12-14 review

def val(x): return x.val() if isinstance(x, cq.Workplane) else x
def mirror_y(s): return s.mirror('XZ', (0, 0, 0))

# ---------------------------------------------------------------- parts at q = 0 (left), and the right-arm versions
links = LA.build_links()
parent_of = {'J1': 0, 'J2': 1, 'J3': 2, 'J4': 3, 'J5': 4, 'J6': 5}
parts = {k: (v, int(k[4])) for k, v in links.items()}
for li, d in LA.EXTRA.items():
    for k, v in d.items(): parts[k] = (val(v), li)
for j in LA.CHAIN:
    hw, pr = LA.module_parts(j); p = parent_of[j]
    for k, v in pr.items(): parts['%s_%s' % (j, k)] = (v, p + 1 if k == 'magnet_cap' else p)
    parts['%s_board' % j] = (LA.board_world(j), p)
    for k, v in hw.items():
        parts['%s_%s' % (j, k)] = (v, p + 1 if k in ('bolt', 'nyloc', 'washer0', 'washer1', 'washer2', 'washer3', 'washer4', 'magnet', 'hubset') else p)

def mod_mirror_y(s, j):
    """rev6m (Codex 12-18 #3): reflect a module-placed shape in its own module x-z plane (module y -> -y). The right arm is the world
    y-mirror of the left; every module x axis lies in the mirror's invariant directions, so the right board must keep IN at module -x
    (the J6 frame has only the -x slot). The real board's only proper placement doing that is the left one mirrored in module y here,
    then world-mirrored: net a rigid move of the left board. rev6k mirrored it in module x instead = a 180 deg turn: IN at +x, behind
    the J6 closed wall, and IN / OUT swapped on J1-J5. The lid (M2 bosses at module y +8.5) and its M2 screws follow the board, so the
    right arm prints the SAME lids as the left (no cover_lid_J6_R)."""
    xl, yl, zl = LA.frame_rot(LA.J[j]['n'])
    return s.mirror(yl, cq.Vector(*LA.J[j]['O']))
MODY = ('_board', '_cover_lid', '_m2_0', '_m2_1')
partsR0 = {k: ((mod_mirror_y(s, k[:2]) if k[:2] in LA.CHAIN and k.endswith(MODY) else s), li) for k, (s, li) in parts.items()}   # still left-side geometry

def qR(q):     # right-arm joint values that give the mirror image of the left pose q
    return {j: (-v if j in ('J1', 'J5', 'J6') else v) for j, v in q.items()}

def place(side, q):
    """side 'L': at y +YJ1. side 'R': the y-mirror, at y -YJ1. q = the LEFT-arm joint values (the right arm's own values are qR(q))."""
    locs = LA.pose_locs(q); out = {}
    src = parts if side == 'L' else partsR0
    for k, (s, li) in src.items():
        w = s.moved(locs[li])
        if side == 'R': w = mirror_y(w)
        out['%s_%s' % (side, k)] = (w.translate(cq.Vector(0, YJ1 if side == 'L' else -YJ1, 0)), li)
    return out

# ---------------------------------------------------------------- pair base
ZB0, ZB1 = LA.Z_MOUNT - 20.0, LA.Z_MOUNT
def box(dx, dy, dz, c): return cq.Workplane().box(dx, dy, dz).translate(c).val()
XC0 = -170.0      # r6p: was -125 (the rest post sits on the bar between the T plate and the base foot)
BAR_L = 500.0      # rev6n: was 300; the rest stand needs x up to ~395
base = {'base_xbar_L': box(BAR_L, 20, 20, (XC0 + 20 + BAR_L / 2, YJ1, (ZB0 + ZB1) / 2)),
        'base_xbar_R': box(BAR_L, 20, 20, (XC0 + 20 + BAR_L / 2, -YJ1, (ZB0 + ZB1) / 2)),
        'base_ybar': box(20, 600, 20, (XC0 + 10, 0, (ZB0 + ZB1) / 2))}
for s in (1, -1):
    tp = box(20, 80, 3, (XC0 + 10, s * YJ1, ZB1 + 1.5)).fuse(box(40, 20, 3, (XC0 + 20 + 20, s * YJ1, ZB1 + 1.5)))     # flat T plate
    base['base_tplate_%s' % ('L' if s > 0 else 'R')] = tp
    base['base_clamp_%s' % ('L' if s > 0 else 'R')] = box(30, 26, 40, (XC0 + 10, s * 275.0, ZB1 + 20))               # C-clamp frame + pad above the bar
foot_x = LA.info['base']['foot_x']
assert XC0 + 20 + BAR_L >= foot_x[1] and XC0 + 20 <= foot_x[0] - 20, ('foot not on the bar', foot_x)
rest_x = LA.info['base']['rest_stand']['x']
assert XC0 + 20 <= rest_x[0] and rest_x[1] <= XC0 + 20 + BAR_L, ('rest stand not on the bar', rest_x)
post_x = LA.info['base']['rest_post']['x']
assert XC0 + 20 + 40 <= post_x[0] and post_x[1] <= foot_x[0] - 2, ('rest post not between the T plate and the base foot', post_x, foot_x)
assert rest_x[0] >= foot_x[1] + 2, ('handle stand on the base foot', rest_x, foot_x)
# rev6n+ (SCOPE 21.10): hub tray + hub r2c.2 + 2 Nunchuk breakouts on the cross bar at y 0, and their connector / antenna
# keep-outs. The keep-outs go into the pair check as base parts, so an arm part entering one is a hit like any other.
import hub_tray as HT
assert abs(HT.XB - (XC0 + 10)) < 1e-6 and abs(HT.Z_TOP_BAR - ZB1) < 1e-6, 'hub tray not on the cross bar'
_ht = HT.parts()
hub_tray_problems = HT.keepout_check(_ht)
assert not hub_tray_problems, hub_tray_problems
_hb = bbox(_ht['hub_tray'])
assert _hb[2] >= ZB1 - 0.01 and max(abs(_hb[1]), abs(_hb[4])) < YJ1 - 40, ('hub tray off the bar top / too close to the T plates', _hb)
for k, v in _ht.items(): base['base_hub_' + k] = v
for k, v in HT.keepouts().items(): base['base_hubkeep_' + k] = v

def allowed(a, b):
    a, b = a[2:], b[2:]
    if {a, b} == {'link3_forearm_beam', 'link3_forearm_riser'}: return True
    if 'hand_env' in a + b:
        o = b if 'hand_env' in a else a
        return o.startswith(('link6_handle', 'handle_', 'nunchuk'))   # K-PARKHAND1
    return a[:2] == b[:2] and a.startswith('J') and b.startswith('J') and not (a.endswith('_board') or b.endswith('_board'))

def check(placed, pairs_filter=None):
    keys = sorted(placed); bbs = {k: bbox(placed[k][0]) for k in keys}; res = []
    for a, b in itertools.combinations(keys, 2):
        if pairs_filter and not pairs_filter(a, b): continue
        if a[:2] == b[:2] and allowed(a, b): continue
        if not overlap(bbs[a], bbs[b]): continue
        v, bb = common(placed[a][0], placed[b][0])
        if v > 1.0: res.append((a, b, round(v, 1), bb))
    return res

report_hub = {'hub_tray_keepout_problems': hub_tray_problems, 'hub_tray_bbox': [round(v, 1) for v in _hb]}
report = {'qR_rule': 'q_R = (-J1, J2, J3, J4, -J5, -J6)', 'J1_spacing': 2 * YJ1, 'base_x_bars': [XC0 + 20, XC0 + 20 + BAR_L], 'rest_x': rest_x, 'post_x': post_x, 'foot_x': foot_x, **report_hub}
BOARD_FITS = ('_m2_',)       # M2 self-tappers go through the board's clearance holes (modelled in the clearance) - none expected
# 1. right arm alone (all pairs incl. board / own module), left board pairs for reference
for p in ('zero', 'ready', 'reach', 'fold', 'side', 'park'):
    q = LA.POSES[p]
    for j, qv in qR(q).items():                                   # K-POSELIM1, with the mirrored limits for J1 / J5 / J6
        lo, hi = LA.J[j]['lim']
        if j in ('J1', 'J5', 'J6'): lo, hi = -hi, -lo
        assert lo <= qv <= hi, (p, j, qv)
    R = place('R', q)
    report['R_' + p] = check(R)
    L = place('L', q)
    report['Lboard_' + p] = check(L, lambda a, b: a.endswith('_board') or b.endswith('_board'))
    print('R', p, report['R_' + p], '| L board pairs', report['Lboard_' + p], flush=True)
# 2. pair + base, 3. desk
pairs = {}
PQ = {p: LA.POSES[p] for p in ('zero', 'ready', 'park', 'fold')}
for s6 in (-118, 118):                  # rev6d (12-14 review): the C swings inboard with J6 roll; both arms rolled at ready
    PQ['ready_J6%+d' % s6] = dict(LA.POSES['ready'], J6=s6)
for p in PQ:
    L, R = place('L', PQ[p]), place('R', PQ[p])
    allp = dict(L); allp.update(R); allp.update({k: (v, -1) for k, v in base.items()})
    hits = check(allp, lambda a, b: a[0] != b[0] and not (a.startswith('base') and b.startswith('base')))
    zmin = {side: round(min(bbox(s)[2] for k, (s, li) in d.items() if 'nunchuk' not in k or True), 1) for side, d in (('L', L), ('R', R))}
    pairs[p] = dict(hits=hits, z_min=zmin, desk_z=ZB0, desk_ok=all(z >= ZB0 - 0.01 for z in zmin.values()))
    print('pair', p, pairs[p], flush=True)
    if p in ('park', 'zero'):
        pairs[p]['_render'] = allp
report['pair'] = {p: {k: v for k, v in d.items() if k != '_render'} for p, d in pairs.items()}

# 4. handedness of every printed design
def principal_mirror_overlap(s):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p); V = p.Mass(); c = p.CentreOfMass()
    M = p.MatrixOfInertia(); I = np.array([[M.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
    w, ev = np.linalg.eigh(I); best = 0.0
    normals = [ev[:, k] for k in range(3)]
    for k in range(3):                         # two (near-)equal moments: the axes in that plane are arbitrary (hex / round parts),
        for k2 in range(k + 1, 3):             # so also try planes turned about the third axis in 5 deg steps
            if abs(w[k] - w[k2]) < 0.02 * max(abs(w).max(), 1e-9):
                a_, b_ = ev[:, k], ev[:, k2]
                normals += [math.cos(t) * a_ + math.sin(t) * b_ for t in np.radians(np.arange(1, 180, 1))]   # 1 deg: 5 deg missed the hex cap planes (0.988)
    for nrm in normals:
        m = s.mirror(cq.Vector(*nrm), cq.Vector(c.X(), c.Y(), c.Z()))
        v, _ = common(s, m); best = max(best, v / V)
        if best > 0.999: break
    return round(best, 4)
os.makedirs(os.path.join(OUT, 'parts_R'), exist_ok=True)
ONLY = [t for t in os.environ.get('PAIR_HANDED_ONLY', '').split(',') if t]   # e.g. 'link6,handle_clamp': only parts changed since the last full run
if not ONLY:
    for f_ in os.listdir(os.path.join(OUT, 'parts_R')): os.remove(os.path.join(OUT, 'parts_R', f_))
hand = {}
printed = dict(links)
for k, f in [('shared_cover_frame', LA.cover_frame), ('shared_cover_lid', LA.cover_lid), ('shared_magnet_cap', LA.magnet_cap), ('shared_outer_spacer', LA.outer_spacer)]:
    printed[k] = val(f())
printed['rest_stand'] = val(LA.EXTRA[0]['rest_stand']); printed['rest_post'] = val(LA.EXTRA[0]['rest_post']); printed['handle_clamp'] = val(LA.EXTRA[6]['handle_clamp']); printed['handle_cbody'] = val(LA.EXTRA[6]['handle_cbody']); (printed.__setitem__('cable_keeper', LA.cable_keeper(LA.NECK)[0]) if not LA.ZIPTIE else None)
for k, s in printed.items():
    if ONLY and not any(k.startswith(t) for t in ONLY): continue
    r = principal_mirror_overlap(s)
    hand[k] = dict(self_mirror_overlap=r, handed=r < 0.995)
    if r < 0.995:
        cq.exporters.export(cq.Workplane().add(mirror_y(s)), os.path.join(OUT, 'parts_R', k + '_R.step'))
    print('handed?', k, hand[k], flush=True)
report['handedness'] = hand

# 5. renders
def tess(shape, tol=0.8):
    vs, fs = shape.tessellate(tol, 0.5); return np.array([[v.x, v.y, v.z] for v in vs]), fs
# colours (user 12-18 via main): black = Bambu PLA Matte Charcoal 11101 #2B2B2D for every link / handle / clamp / rest stand / hub tray;
# silver = PLA Matte Ash Gray 11102 #9B9EA0 for the encoder pods (cover frame + lid, magnet cap, outer spacer); both arms alike
BLACK, SILVER = (0x2B / 255, 0x2B / 255, 0x2D / 255), (0x9B / 255, 0x9E / 255, 0xA0 / 255)
POD = ('cover_frame', 'cover_lid', 'magnet_cap', 'outer_spacer', 'cover')
def colour(k):
    if k.startswith('base_hub_'):
        return BLACK if 'tray' in k else (0.1, 0.5, 0.2) if 'board' in k else (0.15, 0.3, 0.75) if 'nk_' in k else (0.8, 0.8, 0.82)
    if k.startswith('base'): return (0.55, 0.55, 0.6) if 'clamp' not in k else (0.8, 0.2, 0.2)
    k2 = k[2:]
    if 'nunchuk' in k2: return (0.9, 0.9, 0.88)
    if 'board' in k2: return (0.1, 0.5, 0.2)
    if any(t in k2 for t in ('bolt', 'nyloc', 'bearing', 'm3', 'm2', 'm5', 'washer', 'nut', 'magnet_', 'felt', 'setscrew')) and 'magnet_cap' not in k2: return (0.8, 0.8, 0.82)
    if any(t in k2 for t in POD): return SILVER
    return BLACK
def render(placed, name, views, zoom=0.62, title=''):
    meshes = []
    for k, (s, li) in placed.items():
        if any(t in k for t in ('m2_', 'washer', 'hand_env', 'hubkeep')): continue
        V, F = tess(s, 1.0 if 'link' in k or k.startswith('base') else 0.5)
        if len(F): meshes.append((V, F, colour(k)))
    allv = np.vstack([m[0] for m in meshes]); lo, hi = allv.min(0), allv.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * zoom
    for vn, el, az in views:
        fig = plt.figure(figsize=(10, 8), dpi=120); ax = fig.add_subplot(111, projection='3d')
        Ld = np.array([0.4, -0.5, 0.75]); Ld = Ld / np.linalg.norm(Ld)
        for V, F, col in meshes:
            T = np.array([V[list(f)] for f in F]); nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            nn = np.linalg.norm(nrm, axis=1, keepdims=True); nn[nn == 0] = 1
            fc = np.clip(np.outer(0.35 + 0.65 * np.abs((nrm / nn) @ Ld), col), 0, 1)
            ax.add_collection3d(Poly3DCollection(T, facecolors=fc, edgecolors=fc, linewidths=0.1, shade=False))
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(title + ' ' + vn, fontsize=9)
        fig.savefig(os.path.join(OUT, 'pair_%s_%s_%s.png' % (LA.TAG, name, vn)), bbox_inches='tight'); plt.close(fig)
for p in ('park', 'zero'):
    render(pairs[p]['_render'], p, (('iso', 25, -60), ('top', 90, -90)),
           title='GELLO leader pair (black links, silver encoder pods), J1 476 apart, base 2020, pose=%s' % p)
# right-arm J3 module close-up (board side), zero pose
Rz = place('R', LA.POSES['zero'])
O3 = LA.J['J3']['O']; cen = (O3[0], -(O3[1]) - YJ1, O3[2])
win = cq.Workplane().box(90, 90, 90).translate(cen).val()
close = {}
for k, (s, li) in Rz.items():
    if not overlap(bbox(s), bbox(win)): continue
    try:
        cs = s.intersect(win)
    except Exception:
        continue
    if cs.Volume() > 0.01: close[k] = (cs, li)
render(close, 'R_J3_module', (('iso', 20, -120), ('lid', 0, 90)), zoom=1.0, title='right arm J3 module (real board, rotated)')
json.dump(report, open(os.path.join(OUT, 'pair_%s.json' % LA.TAG), 'w'), indent=1, default=str)
print('done')
