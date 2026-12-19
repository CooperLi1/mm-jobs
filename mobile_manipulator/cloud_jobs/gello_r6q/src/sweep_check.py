"""Continuous-motion clash check (rev3). check_arm.py only looks at 6 static poses; this one walks between them and sweeps each
wrist joint over its whole range, so a clash that exists only mid-motion is found.  Run on the remote Mac:
  python sweep_check.py  -> out/sweep_<tag>.json
Motions:
  - straight joint-space lines between pose pairs (park_via<->zero (PARK is left / entered by J2 only), zero->ready, ready->reach/fold/side, fold->park), 10 steps
  - J4, J5, J6 alone over lim +-3 deg in 10 deg steps, at 'ready' and at 'reach'; J1 alone at 'ready' (base vs arm)
Parts: every link, module part, board and handle part (same set as LA.main()); same allowed pairs as check_arm.py."""
import sys, os, json, itertools
sys.argv = sys.argv[:1]
import leader_arm as LA
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

def vol(s):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p); return p.Mass()
def bbox(s):
    b = Bnd_Box(); BRepBndLib.Add_s(s.wrapped, b); return b.Get()
def overlap(b1, b2, tol=0.2):
    return not (b1[3] < b2[0] - tol or b2[3] < b1[0] - tol or b1[4] < b2[1] - tol or b2[4] < b1[1] - tol
                or b1[5] < b2[2] - tol or b2[5] < b1[2] - tol)
def common(a, b):
    c = BRepAlgoAPI_Common(a.wrapped, b.wrapped); c.Build()
    if not c.IsDone(): raise RuntimeError('boolean Common failed')
    return vol(cq.Shape.cast(c.Shape()))
_cb = cq.Workplane().box(10, 10, 10).val(); assert common(_cb, _cb.translate(cq.Vector(5, 0, 0))) > 400, 'canary: a known 500 mm3 overlap must be found'   # 12-14 review

def allowed(a, b):
    if {a, b} == {'link3_forearm_beam', 'link3_forearm_riser'}:
        return True
    if 'hand_env' in a + b:
        o = b if 'hand_env' in a else a
        return False                                            # K-PARKHAND1: the hand IS checked vs the base / rest (it holds the grip while parking)
    return a[:2] == b[:2] and a.startswith('J') and b.startswith('J')
def val(x): return x.val() if isinstance(x, cq.Workplane) else x

links = LA.build_links()
parent_of = {'J1': 0, 'J2': 1, 'J3': 2, 'J4': 3, 'J5': 4, 'J6': 5}
parts = {k: (v, int(k[4])) for k, v in links.items()}
for li, d in LA.EXTRA.items():
    for k, v in d.items():
        parts[k] = (val(v), li)
for j in LA.CHAIN:
    hw, pr = LA.module_parts(j); p = parent_of[j]
    for k, v in pr.items():
        parts['%s_%s' % (j, k)] = (v, p + 1 if k == 'magnet_cap' else p)
    parts['%s_board' % j] = (LA.board_world(j), p)
    for k, v in hw.items():
        parts['%s_%s' % (j, k)] = (v, p + 1 if k in ('bolt', 'nyloc', 'washer0', 'washer1', 'washer2', 'washer3', 'washer4', 'magnet') else p)
# small hardware inside a module never reaches another link: keep links, housings-in-links, covers, boards, handle parts
keep = {k: v for k, v in parts.items() if k.startswith('link') or k.startswith('handle') or k.startswith('nunchuk')
        or any(t in k for t in ('cover', 'lid', 'board', 'brake', 'nyloc', 'bolt', 'magnet_cap', 'L3_', 'keeper', '_m3_', 'qwiic'))}   # rev6j: Qwiic plugs + cable stubs   # 12-14 review: J*_m3_* lid screw heads too

def check(q, motion=''):
    locs = LA.pose_locs(q)
    placed = {k: s.moved(locs[li]) for k, (s, li) in keep.items()}
    bbs = {k: bbox(s) for k, s in placed.items()}
    hits = []
    for a, b in itertools.combinations(sorted(placed), 2):
        if keep[a][1] == keep[b][1] or allowed(a, b) or not overlap(bbs[a], bbs[b]):
            continue                                            # same rigid body: checked statically in check_arm
        v = common(placed[a], placed[b])
        if v > 1.0:
            o = b if 'hand_env' in a else a
            acc = ('hand_env' in a + b and motion.startswith('J5 x J6') and o.startswith(('J4_cover', 'J4_board', 'J4_m3_')) and abs(q.get('J5', 0.0)) >= 70.0
                   and v <= 1500.0)                          # user 12-14 'hand is the stop': only this corner, only cover / board, capped
            hits.append((a, b, round(v, 1)) + (('ACCEPTED user 12-14: hand is the stop',) if acc else ()))
    return hits

def lerp(qa, qb, t):
    ks = set(qa) | set(qb)
    return {k: (1 - t) * qa.get(k, 0.0) + t * qb.get(k, 0.0) for k in ks}

P = LA.POSES
COARSE = os.environ.get('SWEEP_COARSE') == '1'      # 12-14: gello_r6 run 1 took 32 min; coarse = 8 path steps, 15 deg joint steps
NL, DJ = (8, 15.0) if COARSE else (11, 10.0)
def main():
  motions = []
  P['park_via'] = dict(LA.PARK_VIA)                           # r6p park procedure: J2 / J4 at PARK with the forearm 30 up (beam on the post), then fold J3 only
  for a, b in [('park_via', 'zero'), ('zero', 'ready'), ('ready', 'reach'), ('ready', 'fold'), ('ready', 'side'), ('fold', 'park_via'), ('park_via', 'park')]:
      motions.append(('%s->%s' % (a, b), [lerp(P[a], P[b], i / float(NL - 1)) for i in range(NL)]))
  for base in ('ready', 'reach'):
      for j in ('J4', 'J5', 'J6'):
          lo, hi = LA.J[j]['lim']; qs = []
          x = lo + 3
          while x <= hi - 3 + 1e-6:
              q = dict(P[base]); q[j] = x; qs.append(q); x += DJ
          motions.append(('%s sweep at %s' % (j, base), qs))
  motions.append(('J5 x J6 corners at reach', [dict(P['reach'], J5=a5, J6=a6) for a5 in (-78, -70, 70, 78) for a6 in (-118, -90, 90, 118)]))   # Astra 12-14: coupled endpoints
  lo, hi = LA.J['J1']['lim']
  motions.append(('J1 sweep at ready', [dict(P['ready'], J1=x) for x in range(int(lo + 3), int(hi - 2), 10)]))

  part = os.environ.get('SWEEP_PART')                       # '1' / '2': every other motion, so the fine sweep fits two cloud stages
  if part in ('1', '2'): motions = motions[int(part) - 1::2]
  report = {}
  for name, qs in motions:
      bad = []; accepted = []
      for q in qs:
          for j, v in q.items():
              lo, hi = LA.J[j]['lim']; assert lo - 1e-6 <= v <= hi + 1e-6, (name, j, v)
          hh = check(q, name); h = [x for x in hh if len(x) == 3]   # accepted-by-user hits (4th field) are listed, not counted
          if len(h) < len(hh): accepted.append(dict(q={k: round(v, 1) for k, v in q.items()}, hits=[x for x in hh if len(x) == 4]))
          if h:
              bad.append(dict(q={k: round(v, 1) for k, v in q.items()}, hits=h))
      report[name] = dict(steps=len(qs), clashing_steps=len(bad), detail=bad, accepted_by_user=accepted)
      if accepted: print(name, 'ACCEPTED (user 12-14, hand is the stop):', accepted, flush=True)
      print(name, 'steps', len(qs), 'clashing', len(bad), bad[:2], flush=True)
  json.dump(report, open(os.path.join(LA.OUT, 'sweep_%s.json' % LA.TAG), 'w'), indent=1)
  print('done')

if __name__ == '__main__':
    main()
