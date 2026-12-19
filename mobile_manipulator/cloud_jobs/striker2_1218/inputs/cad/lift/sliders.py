"""rev 5.2h (user): numbered printed T-slot SLIDERS that set every lift T-nut at its screw position.
Each row = one slot line. The slider drops into the slot from the row's reference end (the extrusion end nearer the nuts): a continuous NECK strip
(7.6 wide, in the slot opening, 0.5 below the face: never touches a mounted part, rail or panel) with a clearance hole at each nut, and a short
cavity BLOCK (8 long, cavity-wide) each side of every nut window: the nut sits in its window, located to +-0.3 along the slot. The neck carries the
row label (engraved: row ID + segment) so a segment fits only its row (segments <= 240 long, butt-jointed, numbered from the reference end).
Prints flat on the neck face with no supports (all faces vertical or flat). Stays in the slot for good. PETG.
python sliders.py -> out/sliders.json (rows, nut positions, segment lengths)"""
import json, math, os
import cadquery as cq
import params_lift as P
from lib import box, cyl, V
SEG_MAX = 320.0;   # rev 5.2u (consolidation #9, H2S bed): was 240
SEG_MAX = SEG_MAX; NECK_W = P.SLOT_OPEN - 0.5; FACE_GAP = 2.0;   # rev 5.3c (D42): neck face 2.0 below the slot face (was 0.5): never near a mounted part
BLOCK = 8.0
# rev 5.3e (USER 2026-12-11 "Yes, use generic", FREEZE_REGISTER): generic slot-8 nuts loaded from the slot ends replace 80/20 40-3915 / 40-3913.
# Only the nut WINDOWS change; nut positions, block depth and every other lift part stay. Sizes are LISTING values (not measured): correct them
# here after ONE test nut (PARTS section 9) and re-run run_sliders_generic.sh. Nothing else in this file needs editing for that.
import os as _os
import math as _m
def _env(k, d):
    v = float(_os.environ.get(k, d))
    assert _m.isfinite(v) and v >= 0, f'{k}={v}: must be a finite number >= 0'      # rev 5.3e-3 (Astra review): reject bad overrides
    return v
def _flag(k, d):
    v = _os.environ.get(k, str(d)); assert v in ('0', '1'), f'{k}={v}: must be 0 or 1'
    return int(v)
assert 'NECK_OPEN' not in _os.environ, 'use NECK_OPEN_M8 / NECK_OPEN_M5 (NECK_OPEN alone is ignored)'
NUT_L = dict(M8=_env('NUT_L_M8', 20.0), M5=_env('NUT_L_M5', 23.0))      # rev 5.3e-2 (main 2026-12-11): M8 = uxcell roll-in B0D5645X4J 20 x 12.5 x 6.8 (listing drawing), all 98; M5 = uxcell roll-in B0D569ZHXS 23 x 13.8 x 8.8 (18 rail nuts)
NUT_W = dict(M8=_env('NUT_W_M8', 12.5), M5=_env('NUT_W_M5', 13.8))
WIN_CLR_L = _env('WIN_CLR_L', 0.3)     # each end -> window 23.6 long (was 22.6)
WIN_CLR_W = _env('WIN_CLR_W', 0.4)     # each side -> window 14.6 wide (was 14.3); side rails keep 1.7 (>= 1.2)
MIN_WALL = _env('MIN_WALL', 1.2)       # a wall between two windows thinner than this is removed (24 pitch: 0.4 left -> merged window)
NECK_OPEN = dict(M8=_flag('NECK_OPEN_M8', 0), M5=_flag('NECK_OPEN_M5', 1))  # M8 6.8 high fits under the lip as a plain block (6.89 free at 12.5 wide): neck KEPT as in 5.3d. M5 8.8 high needs >= 2.6 standing in the opening: neck cut away. 1 = the neck strip is cut away over that window. ASSUMED worst case: the generic nut has a full-length neck
                                       # (up to 8.1 wide, up to 3.6 high) standing in the slot opening; the old d9 hole only cleared a round boss. Set 0 if the test nut is flat.
# rev 5.3f (U1, USER 2026-12-13 via main: "yes, u can change for u1, i want to be able to slide them up and down so they're in perfect pose"):
# the 4 limit-switch-mount nuts (back face of the -Y upright, row E) get LONG windows so each mount slides along the slot with its 2 nuts:
# SW_TRAVEL_STOP toward its hard stop, SW_TRAVEL_MID toward mid-travel (the first strokes start ~20 early, then the mount is slid to the exact trip point).
# The neck is cut away over those windows (the M8 screw passes anywhere along them). Nominal nut positions, the mounts' round d9.0 holes and every other nut stay.
SW_TRAVEL_STOP = _env('SW_TRAVEL_STOP', 2.0); SW_TRAVEL_MID = _env('SW_TRAVEL_MID', 21.0)
def _sw_travel(r, c):
    """(extra window length toward the reference end, away from it) for nut c of row r; (0, 0) unless it is a limit-switch-mount nut."""
    import limit as _L
    x, y, zr = r['ref']
    if abs(r['slot'][2]) < 0.5 or abs(x - P.XB) > 0.1 or abs(y + P.UPRIGHT_Y) > 0.1: return (0.0, 0.0)
    z = zr + r['slot'][2] * c
    for nm in ('lo', 'hi'):
        sd = _L.SWITCHES[nm]['sd']; zc = _L.body_mid_z(nm)
        if any(abs(z - (zc + sd * dz)) < 0.05 for dz in P.SWM['screw_dz']):
            mid_is_away = (sd * r['slot'][2]) > 0            # +c direction = toward mid-travel?
            return (SW_TRAVEL_STOP, SW_TRAVEL_MID) if mid_is_away else (SW_TRAVEL_MID, SW_TRAVEL_STOP)
    return (0.0, 0.0)
def _ty(r, c): return r.get('ty', {}).get(round(c, 2), 'M8')
def _nl(r): return max(NUT_L[_ty(r, c)] for c in r['s'])
def windows(r):
    """[(z_a, z_b)] nut windows of a row from the reference end, merged where the wall between two would be < MIN_WALL."""
    out = []                                # (z_a, z_b, half width, neck open)
    for c in sorted(r['s']):
        t = _ty(r, c); l = NUT_L[t]; a, b = c - l / 2 - WIN_CLR_L, c + l / 2 + WIN_CLR_L; hw = NUT_W[t] / 2 + WIN_CLR_W
        ta, tb = _sw_travel(r, c); a -= ta; b += tb; no = 1 if ta + tb > 0 else NECK_OPEN[t]      # rev 5.3f (U1): sliding switch-mount nuts
        assert ta + tb == 0 or a >= 4.0, f'{r.get("id")}: window at {c} starts {a:.2f} from the reference end (end wall < 4)'
        if out and a - out[-1][1] < MIN_WALL: out[-1] = (out[-1][0], b, max(out[-1][2], hw), max(out[-1][3], no))
        else: out.append((a, b, hw, no))
    return out
LIP_CLR, BLOCK_UP_Y, BLOCK_LO_X = 0.3, 7.0, 6.5   # rev 5.2s: plate 0.3 below the lip; block upper tier to depth 7.0, lower tier half-width 6.5 (cavity taper)
RAIL_X1, RAIL_T = 9.0, 2.0   # rev 5.2s: side-rail outer half-width (cavity 20, UNVERIFIED: 1.0 each side) and depth below the lip (1.85 x 2.0 PETG each)
ARM_J1 = dict(top=[(x, sy * y) for x in (279.0, 319.0) for sy in (-1, 1) for y in (238.0 - 63.5, 238.0 + 63.5)],   # rev 5.3e-4 (v2-simplify 2026-12-11, main's go-ahead): rows Q / R BACK for the V2 arm
              #   shoulder hat B0: 4 x M8x16 + washer per arm into the crossbar TOP slots (x 279 / 319) at J1 (y +-238) +- 63.5 -> |y| 174.5 / 301.5; 8 nuts, pre-loaded
              #   (the bar ends are closed when the arms go on, step 22b of cad/review/BUILD_ROBOT1.md). Earlier history of this line:
              # rev 5.2x (arm bolt-on module): rows Q / R DELETED; the module's AB brackets use 8 roll-in face-slot nuts (assembly 'armab', no slider). Was:
              # top=[(x, sy * y) for x in (279.0, 319.0) for sy in (-1, 1) for y in (238.0 - 63.5, 238.0 + 63.5)],
              front=[])   # rev 5.2r (arm lead 2026-11-29, cad/arm_b/pb.py JB_M8): light-arm JB hat = 4 x M8x16 into 40-3915 in the TOP slots at J1 (299, +-238) + (+-20, +-63.5) -> |y| 174.5 / 301.5; NO front-face nuts (was rev 7.1h: |y| 170 / 306 + 2 front-face)


# rev 5.2p (user): slider label = LETTER (one per slot line) + NUMBER (order along that slot: 1 at the bottom counting up on the uprights;
# 1 at the -Y end counting toward +Y on the crossbar). I and O are skipped (read as 1 / 0). Key: ('Z', slot x, slot y) on the uprights,
# ('Y', slot x, slot z) on the crossbar (z: 0 = bar top, -40 = bar bottom, -20 = front face).
SLOT_LETTERS = [
    ('A', ('Z', -20, -100), '-Y upright, outer side face (y -100), rear slot (x -20)'),
    ('B', ('Z', 20, -100), '-Y upright, outer side face (y -100), front slot (x +20)'),
    ('C', ('Z', -20, -60), '-Y upright, inner side face (y -60), rear slot (x -20)'),
    ('D', ('Z', 20, -60), '-Y upright, inner side face (y -60), front slot (x +20)'),
    ('E', ('Z', -40, -80), '-Y upright, back face (x -40)'),
    ('F', ('Z', 40, -80), '-Y upright, front face (x +40, under the rail)'),
    ('G', ('Z', -20, 100), '+Y upright, outer side face (y +100), rear slot (x -20)'),
    ('H', ('Z', 20, 100), '+Y upright, outer side face (y +100), front slot (x +20)'),
    ('J', ('Z', -20, 60), '+Y upright, inner side face (y +60), rear slot (x -20)'),
    ('K', ('Z', 20, 60), '+Y upright, inner side face (y +60), front slot (x +20)'),
    ('L', ('Z', -40, 80), '+Y upright, back face (x -40)'),
    ('M', ('Z', 40, 80), '+Y upright, front face (x +40, under the rail)'),
    ('N', ('Y', 279, -40), 'crossbar, bottom face, rear slot (x 279)'),
    ('P', ('Y', 319, -40), 'crossbar, bottom face, front slot (x 319)'),
    ('Q', ('Y', 279, 0), 'crossbar, top face, rear slot (x 279)'),
    ('R', ('Y', 319, 0), 'crossbar, top face, front slot (x 319)'),
    ('S', ('Y', 339, -20), 'crossbar, front face slot'),
]


def _slot_key(r):
    x, y, z = r['ref']
    return ('Z', round(x), round(y)) if abs(r['slot'][2]) > 0.5 else ('Y', round(x), round(z))


def _rows():
    import assembly as A
    rows = {}
    def add(key, ref, s, d, sd, dims, moving, nm, ty='M8'):
        rw = rows.setdefault(key, dict(ref=ref, depth=d, slot=sd, dims=dims, moving=moving, name=nm, s=[], ty={})); rw['s'].append(s); rw['ty'][round(s, 2)] = ty
    for moving, scs in ((False, A.fixed_screws()), (True, A.carriage_screws())):
        for sc in scs:
            if not sc.tnut or 'no slider' in sc.group: continue      # rev 5.2q: carriage_v2 bridge nuts roll in (bar-connector tongues share that slot)
            pos, d, sd = sc.tnut[0], tuple(sc.tnut[1]), sc.tnut[2]; m8 = sc.tnut[3:] == ('M8',)
            dims = P.TNUT_M8 if m8 else P.TNUT
            if sd == 'Z':
                key = ('Z', round(pos[0], 1), round(pos[1], 1), d); z = pos[2]
                zr = P.COL_Z0 if z - P.COL_Z0 < P.COL_Z1 - z else P.COL_Z1
                add(key + (zr,), (pos[0], pos[1], zr), abs(z - zr), d, (0, 0, 1 if zr == P.COL_Z0 else -1), dims, moving, sc.group, 'M8' if m8 else 'M5')
            else:
                y = pos[1]; yr = math.copysign(P.CROSSBAR_L / 2, y)
                key = ('Y', round(pos[0], 1), round(pos[2], 1), d, yr)
                add(key, (pos[0], yr, pos[2]), abs(y - yr), d, (0, -math.copysign(1, y), 0), dims, moving, sc.group, 'M8' if m8 else 'M5')
    for x, y in ARM_J1['top']:
        yr = math.copysign(P.CROSSBAR_L / 2, y); add(('Y', x, 0.0, (0, 0, -1), yr), (x, yr, 0.0), abs(y - yr), (0, 0, -1), (0, -math.copysign(1, y), 0), P.TNUT_M8, True, 'J1 bracket (arm), top slots')
    for y in ARM_J1['front']:
        yr = math.copysign(P.CROSSBAR_L / 2, y); xf = P.BAR_X0 + P.BAR_W
        add(('Y', xf, -20.0, (-1, 0, 0), yr), (xf, yr, -20.0), abs(y - yr), (-1, 0, 0), (0, -math.copysign(1, y), 0), P.TNUT_M8, True, 'J1 bracket (arm), front-face slot')
    out = []
    for i, (k, r) in enumerate(sorted(rows.items(), key=lambda kv: str(kv[0]))):
        r['s'] = sorted(set(round(v, 2) for v in r['s'])); r['id'] = f'S{i + 1:02d}'; out.append(r)
    return out


def nut_detail(rows=None):
    """2026-12-02 (DFA H6): per-nut loading detail {row id: [(pos from the reference end, nut type, what screws into it, abs position)]}.
    Same keys as _rows(), but every nut keeps its own type (rows F / M mix 3 x M8 end-angle nuts with the M5 rail nuts) and its user."""
    import assembly as A
    rows = rows if rows is not None else _rows(); det = {}
    key_of = {}
    for r in rows:
        key_of[(r['ref'], r['slot'], r['depth'])] = r['id']
    def put(ref, sd, d, s, typ, use, pos):
        rid = key_of[(ref, sd, d)]; det.setdefault(rid, {})[round(s, 2)] = (round(s, 2), typ, use, tuple(round(v, 1) for v in pos))
    for moving, scs in ((False, A.fixed_screws()), (True, A.carriage_screws())):
        for sc in scs:
            if not sc.tnut or 'no slider' in sc.group: continue
            pos, d, sd = sc.tnut[0], tuple(sc.tnut[1]), sc.tnut[2]; typ = 'generic slot-8 M8' if sc.tnut[3:] == ('M8',) else 'generic slot-8 M5'
            if sd == 'Z':
                z = pos[2]; zr = P.COL_Z0 if z - P.COL_Z0 < P.COL_Z1 - z else P.COL_Z1
                put((pos[0], pos[1], zr), (0, 0, 1 if zr == P.COL_Z0 else -1), d, abs(z - zr), typ, sc.group, pos)
            else:
                y = pos[1]; yr = math.copysign(P.CROSSBAR_L / 2, y)
                put((pos[0], yr, pos[2]), (0, -math.copysign(1, y), 0), d, abs(y - yr), typ, sc.group, pos)
    for x, y in ARM_J1['top']:
        yr = math.copysign(P.CROSSBAR_L / 2, y)
        put((x, yr, 0.0), (0, -math.copysign(1, y), 0), (0, 0, -1), abs(y - yr), 'generic slot-8 M8', 'arm J1 bracket JB (arm-owned M8x16 + washer)', (x, y, 0.0))
    return {k: [v[s] for s in sorted(v)] for k, v in det.items()}


def slider_local(r, seg, label=None):
    """local frame: x across the slot, y = depth into the profile (0 = face), z = along the slot from the reference end. Returns (solid, z0, z1)."""
    l = _nl(r); wins = windows(r); e = WIN_CLR_L; L = max(r['s']) + l / 2 + 3.0      # 5.3e length rule: unchanged for every row (Astra U1 #2: 5.3f must not lengthen other strips)
    _wb = max(wb for _, wb, _, _ in wins)
    if sum(_sw_travel(r, max(r['s']))) > 0:      # rev 5.3f: ONLY a strip whose LAST window is a switch travel window gets a closing block after it
        L = _wb + BLOCK
        if L > SEG_MAX:                          # ... capped at the bed length (closing block >= 4) instead of a nut-less sliver segment
            assert _wb + 4.0 <= SEG_MAX, f'{r.get("id")}: travel window ends {_wb:.2f}: no room for a 4 mm closing block inside SEG_MAX (shorten SW_TRAVEL_MID or use the 20 mm nut)'
            L = SEG_MAX
    cuts = [0.0]
    while cuts[-1] + SEG_MAX < L:
        z_ = cuts[-1] + SEG_MAX
        for c in r['s']:                    # rev 5.2s: never cut a segment inside a nut window (the neck end there has nothing to join: a loose sliver)
            pass
        for wa, wb, _, _ in wins:                 # rev 5.3e: merged windows count as one
            if wa - MIN_WALL < z_ < wb + MIN_WALL:      # rev 5.3e-3 (Astra): keep MIN_WALL (1.2), not 1.0, between a cut end and a window
                z_ = wa - MIN_WALL
        assert z_ > cuts[-1] + 5.0, f'segment cut does not advance at {z_:.1f} (a merged window is longer than SEG_MAX?)'      # rev 5.3e-3 (Astra): no endless loop
        cuts.append(z_)
    cuts.append(L); z0, z1 = cuts[seg], cuts[seg + 1]
    # rev 5.2s (Onshape port finding + new checks.py slider gate): the d9.0 screw hole is wider than the 7.6 neck, so the neck was cut at every nut
    # and a segment fell apart into 2-8 solids; and the 16-wide blocks ran into the cavity's tapered lower walls. Now, in the modelled 80/20 cavity
    # (lip 4.5 deep, cavity half-width 10 from 4.5 to ~7.5, tapering to 5.8 at 12):
    #   neck    |x| <= 3.8, depth FACE_GAP .. LIP + LIP_CLR + 0.1 (reaches the plate);
    #   plate   |x| <= RAIL_X1 (9.0), depth LIP + LIP_CLR .. + RAIL_T, continuous, nut windows (w + 0.6) cut out: ties every neck piece and block into ONE solid;
    #   blocks  two tiers each side of every nut: upper |x| <= 9.0 to depth 7.0, lower |x| <= BLOCK_LO_X (6.5) down to the nut bottom (+0.3).
    yl = P.SLOT_LIP + LIP_CLR; yb = P.SLOT_LIP + r['dims']['t'] + 0.3
    s = box(-NECK_W / 2, NECK_W / 2, FACE_GAP, yl + 0.1, z0, z1)
    s = s.fuse(box(-RAIL_X1, RAIL_X1, yl, yl + RAIL_T, z0, z1))
    for wa, wb, _, _ in wins:                     # rev 5.3e: blocks bracket each (merged) window
        for a, b in ((wa - BLOCK, wa), (wb, wb + BLOCK)):
            a, b = max(a, z0), min(b, z1)
            if b - a > 0.5:
                s = s.fuse(box(-RAIL_X1, RAIL_X1, yl, BLOCK_UP_Y, a, b)).fuse(box(-BLOCK_LO_X, BLOCK_LO_X, BLOCK_UP_Y - 0.01, yb, a, b))
    for wa, wb, rx0, nopen in wins:
        a, b = max(wa, z0 - 1), min(wb, z1 + 1)
        if b > a:
            s = s.cut(box(-rx0, rx0, P.SLOT_LIP, yb + 1.0, a, b))
            s = s.cut(box(-RAIL_X1 - 0.1, RAIL_X1 + 0.1, yl + RAIL_T, yb + 1.0, a, b))      # no block stubs beside a window: only the 2 side rails pass it
            if nopen: s = s.cut(box(-NECK_W / 2 - 0.1, NECK_W / 2 + 0.1, FACE_GAP - 0.1, yl + 0.01, a, b))   # nut neck stands in the slot opening
    for c in r['s']:
        if z0 - 6 < c < z1 + 6: s = s.cut(cyl((0, -1, c), (0, 1, 0), 9.0, P.SLOT_LIP + 2))      # screw + nut boss clearance through the neck
    txt = label if label is not None else f"{r['id']}-{seg + 1}"
    if txt:                                                                 # '' = geometry-only pass (labels()); engraving failures now raise
        # rev 5.3e-5 (main 2026-12-12): every segment gets a label. Try the 3.5 mm text first; a short single-nut segment (A2 / B2 / G2 / H2 / L3)
        # falls back to smaller text with smaller margins (text runs along the slot; margins = half the text length + 1.5 to a window, + 1.0 to an end).
        zt = None
        for h_, mw_, me_ in ((3.5, 7.0, 6.0), (2.8, 5.0, 4.0), (2.2, 4.0, 3.2)):
            free = lambda z: all(not (wa - mw_ < z < wb + mw_) for wa, wb, _, _ in wins) and z0 + me_ <= z <= z1 - me_
            cand = [z0 + me_ + 0.5 * i for i in range(0, int((z1 - z0) / 0.5))]
            zt = next((z for z in cand if free(z)), None)
            if zt is not None:
                if h_ < 3.5: SMALL_LABEL.append((txt, h_))
                break
        if zt is None:                                                      # rev 5.3e-5: no neck room at any size (29.5 / 48.5 long A2 / B2 / G2 / H2 / L3): engrave the END FACE of the block
            wz = [(wa, wb) for wa, wb, _, _ in wins if wb > z0 and wa < z1]  # that closes the segment (lower tier 13 wide x (yb - 7.0) tall), 3.0 text, 0.4 deep, needs a block >= 2.0 thick
            for ze, nz, ok_ in ((z1, 1.0, z1 - max(b_ for _, b_ in wz) >= 2.0), (z0, -1.0, min(a_ for a_, _ in wz) - z0 >= 2.0)):
                if ok_:
                    t = cq.Workplane(cq.Plane(origin=(0, (BLOCK_UP_Y + yb) / 2, ze), xDir=(nz, 0, 0), normal=(0, 0, nz))).text(txt, 3.0, -0.4, combine=False).val()
                    END_LABEL.append(txt); return s.cut(t), z0, z1, len(cuts) - 1
            NO_LABEL.append(txt); return s, z0, z1, len(cuts) - 1          # still nowhere: REPORTED (run_labels / the run script fail on it)
        t = cq.Workplane(cq.Plane(origin=(0, FACE_GAP, zt), xDir=(0, 0, 1), normal=(0, -1, 0))).text(txt, h_, -0.4, combine=False).val()
        s = s.cut(t)
    return s, z0, z1, len(cuts) - 1


END_LABEL = []   # rev 5.3e-5: labels engraved on the segment's end face (no neck room)
SMALL_LABEL = []   # rev 5.3e-5: (label, text height) engraved smaller than 3.5
NO_LABEL = []   # rev 5.3e: labels that found no free neck length for the engraving (listed by __main__; such a segment needs a longer tail or a label elsewhere)


def place(r, s):
    import numpy as np
    from fab import _place
    zl = np.array(r['slot'], float); yl = np.array(r['depth'], float); xl = np.cross(yl, zl)
    return _place(s, np.array(r['ref'], float), xl, yl, zl)


def labels(rows=None):
    """{(row id, segment index): label}, e.g. 'G3': letter of the slot line, number counted along the slot from the bottom (uprights) or the -Y end (crossbar)."""
    rows = rows if rows is not None else _rows()
    letter = {k: L for L, k, _ in SLOT_LETTERS}; per = {}
    for r in rows:
        key = _slot_key(r)
        if key not in letter:
            raise KeyError(f'slider row {r["id"]} {r["name"]}: slot {key} has no letter in SLOT_LETTERS')
        n = slider_local(r, 0, '')[3]
        axis = 2 if key[0] == 'Z' else 1
        for k in range(n):
            _, z0, z1, _ = slider_local(r, k, '')
            pos = r['ref'][axis] + r['slot'][axis] * (z0 + z1) / 2
            per.setdefault(key, []).append((pos, r['id'], k))
    out = {}
    for key, segs in per.items():
        for i, (_, rid, k) in enumerate(sorted(segs)):
            out[(rid, k)] = f'{letter[key]}{i + 1}'
    return out


def all_sliders():
    res = []
    rows = _rows(); lab = labels(rows)
    for r in rows:
        n = slider_local(r, 0, '')[3]
        for k in range(n):
            s, z0, z1, _ = slider_local(r, k, lab[(r['id'], k)])
            res.append((f"slider_{lab[(r['id'], k)]}", place(r, s), r['moving'], r, round(z1 - z0, 1)))
    return res


LOAD_STEP = {   # (when the row must be loaded, what closes its entry end)
    'Z0': ('bench, upright lying on its side, BEFORE the foot brackets / end angles / BK12 plate / switch mount / draw-wire bracket go on and BEFORE the upright stands on the base plate', 'base plate under the upright bottom end'),
    'Z1': ('bench, BEFORE the top cap', 'top cap over the upright top end'),
    'NP': ('BEFORE the crossbar is slid onto the seat plates (assembly step 4)', 'gusset seat tabs + seat plates under the bar'),
    'QR': ('BEFORE the arms (J1 JB) and the carriage_v2 stereo mast go on', 'arm J1 brackets on the bar top'),
}


def segments(r, lab):
    out = []
    n = slider_local(r, 0, '')[3]
    for k in range(n):
        _, z0, z1, _ = slider_local(r, k, '')
        out.append(dict(label=lab[(r['id'], k)], from_ref=(round(z0, 1), round(z1, 1)), nuts=sum(1 for c in r['s'] if z0 <= c < z1)))
    return out


def checklist(rows, lab, det):
    """markdown T-nut loading checklist (DFA H6), one line per slider segment, in loading order."""
    L = ['## T-nut loading checklist (generated by sliders.py from out/sliders.json; DFA H6, 2026-12-02)', '',
         'Every slot nut sits in a numbered printed slider. Nuts are generic roll-in slot-8 nuts (rev 5.3e: M8 uxcell B0D5645X4J 20 x 12.5 x 6.8, M5 uxcell B0D569ZHXS 23 x 13.8 x 8.8). Load a row by dropping each nut into its slider window (ball side DOWN, thread centred under the d9 neck hole; '
         'the M5 windows are longer and have an open neck); then push the slider into the slot from the row\'s **entry end**, label first, until its end is flush with the extrusion end. '
         'Where one slot has two segments from the same entry end, push in FIRST the segment that ends up farthest from that end (it is listed first below): bottom entry F2 then F1, M2 then M1, L2 then L1; top entry E2 then E3, L3 then L4, F3 then F4, M3 then M4. '
         'Tick each line, then count the nuts through the d9 holes before the entry end is closed.', '']
    groups = [('Z0', 'Uprights, entry = BOTTOM end'), ('Z1', 'Uprights, entry = TOP end'), ('NP', 'Crossbar bottom slots N / P, entry = bar ends'), ('QR', 'Crossbar top slots Q / R, entry = bar ends')]
    tot = {}
    for g, title in groups:
        L += [f'### {title}', '', f'When: {LOAD_STEP[g][0]}. The entry end is closed by: {LOAD_STEP[g][1]}.', '',
              '| done | slider | row | slot | nuts | type | distance from the entry end (mm) | what screws in |', '|---|---|---|---|---|---|---|---|']
        for r in rows:
            key = _slot_key(r); letter = {k: Lr for Lr, k, _ in SLOT_LETTERS}[key]
            if key[0] == 'Z': gg = 'Z0' if r['slot'][2] > 0 else 'Z1'
            else: gg = 'NP' if letter in 'NP' else 'QR'
            if gg != g: continue
            d = det[r['id']]; slot = {Lr: ds for Lr, _, ds in SLOT_LETTERS}[letter]
            segs = segments(r, lab)
            for sg in sorted(segs, key=lambda q: -q['from_ref'][0]):      # 12-15 (Astra asm review): farthest segment first = the loading order
                nn = [x for x in d if sg['from_ref'][0] <= x[0] < sg['from_ref'][1]]
                types = {}
                for x in nn: types[x[1]] = types.get(x[1], 0) + 1; tot[x[1]] = tot.get(x[1], 0) + 1
                uses = {}
                for x in nn: uses[x[2]] = uses.get(x[2], 0) + 1
                L.append(f"| [ ] | **{sg['label']}** | {r['id']} | {slot} | {len(nn)} | " + ' + '.join(f'{v} x {k}' for k, v in types.items()) +
                         ' | ' + ', '.join(f'{x[0]:g}' + (' (M5)' if 'M5' in x[1] and len(types) > 1 else '') for x in nn) + ' | ' + '; '.join(f'{v} x {k}' for k, v in uses.items()) + ' |')
        L.append('')
    n = sum(tot.values())
    L += [f'**Total in sliders: {n} nuts in {len(rows)} rows / {sum(len(segments(r, lab)) for r in rows)} slider segments: ' + ', '.join(f'{v} x {k}' for k, v in sorted(tot.items())) + '.** '
          '**NOT USED ON ROBOT #1: the 8 arm-module AB-F / AB-R bracket nuts and the 2 connector-bracket nuts (V1 arm not built, user 2026-12-08). Do not fit them; the V2 arm uses the 8 top-slot nuts in sliders Q / R.** ' +
          '**Robot #1 count (recounted 2026-12-15): load 82 M8 + 18 M5 into the strips** (the M8 total above minus the 2 connector-bracket pockets: the window at 226 mm in N1 and N2 stays empty). **Later, rolled in from the face: 6 M8** (2 stereo-mast feet, top rear slot y +-50; 2 stereo-mast web screws, rear-face slot y +-30; 2 splitter rack). **Total 88 M8 + 18 M5.** The older text that follows counts 12 face nuts including 8 for the V1 arm module, which is not built. '
          'Plus 12 x M8 nuts put in from the face without a slider (must be a face-loading type, PARTS section 10): 2 for the carriage_v2 stereo mast web (crossbar rear-face slot, y +-30; was the camera bridge), (rev 5.2x) 2 for the carriage_v2 stereo mast (crossbar top rear slot, (279, +-50)) and 8 for the arm bolt-on module '
          'AB-F / AB-R brackets (crossbar front + rear face slots, |y| 198 / 278, dz -20; roll in after the bar is on, before the arm module). Rows Q / R are back (rev 5.3e-4) for the V2 arm shoulder hats, 8 nuts at |y| 174.5 / 301.5; the following V1 text is history: the arm-module JB M6 and CB1 M6 tips enter the top slots 3.3 deep at |y| 138 / 174.5 / 301.5, so NO slider or nut may sit in the crossbar top slots outboard of the mast nuts (keep |y| 132..307.5 empty). '
          '', '',
          '**Recovery (a nut missed, cross-threaded or damaged):** the slider neck covers the slot opening, so a nut cannot be rolled into a slider window from the face. '
          'Pull that slider out of its entry end, fix the nut, slide it back. If the entry end is already closed (column standing, cap or bar fitted), use a spare nut that loads from the FACE '
          '(only if the generic nut passed the face-loading check in PARTS section 10; otherwise a roll-in nut) put in from the face at a free spot of the same slot just past the slider end, and move the part by one hole only if the '
          'screw position allows; otherwise open the entry end. Spares: 8 x M8 + 2 x M5.', '']
    return '\n'.join(L), tot


if __name__ == '__main__':
    rows = _rows(); lab = labels(rows); desc = {L: d for L, _, d in SLOT_LETTERS}; det = nut_detail(rows)
    json.dump(dict(letters=[dict(letter=L, slot=d) for L, _, d in SLOT_LETTERS],
                   rows=[dict(row=r['id'], labels=[lab[(r['id'], k)] for k in range(slider_local(r, 0, '')[3])], use=r['name'], nuts=len(r['s']), nut_pos_from_ref=r['s'], ref=r['ref'], moving=r['moving'],
                              nut=('mixed: ' if len({x[1] for x in det[r['id']]}) > 1 else '') + ' + '.join(f"{sum(1 for x in det[r['id']] if x[1] == t)} x {t}" for t in sorted({x[1] for x in det[r['id']]})),
                              nut_detail=[dict(from_ref=x[0], type=x[1], use=x[2], at=x[3]) for x in det[r['id']]],
                              segments=slider_local(r, 0, '')[3], segment_nuts=segments(r, lab)) for r in rows]),
              open(os.path.join(P.HERE, 'out', 'sliders.json'), 'w'), indent=1)
    md, tot = checklist(rows, lab, det)
    open(os.path.join(P.HERE, 'out', 'TNUT_CHECKLIST.md'), 'w').write(md)
    print(md)
    print('generic nut windows:', {r['id']: [(round(a, 2), round(b, 2)) for a, b, _, _ in windows(r)] for r in rows})
    all_sliders(); print('NO_LABEL (no free neck length for the engraving):', sorted(set(NO_LABEL))); print('SMALL_LABEL (text height under 3.5):', sorted(set(SMALL_LABEL))); print('END_LABEL (on the end face):', sorted(set(END_LABEL)))
