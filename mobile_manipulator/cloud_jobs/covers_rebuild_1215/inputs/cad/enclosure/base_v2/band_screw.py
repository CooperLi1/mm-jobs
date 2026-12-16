"""2026-12-06 BAND SCREWS (user: every enclosure part screwed down; band PETG with screws clamping PETG, not TPU).
Tail features on the FROZEN part STEPs (out/frozen/, = Onshape today), so the replay = the Onshape tail port, feature for feature:
  BS1  band corner + BM fixings: 15 x M4 x 12 ISO 7380 from the deck top through the wing edge and the band shelf into a DIN 934 M4 nut in a CLOSED drop-lock
       channel in a boss under the shelf (FIX 2026-12-06, audit B1 + check: all nut cavities slip = nut + 0.3): per point boss s -8 .. 16, channel 7.3 wide x 3.5 tall
       s -4.34 .. 13.2, drop shaft s 4.6 .. 13.2 through the shelf top (capped by the wing), hex seat AF 7.3 x 1.0 deep at the axis, d4.2 hole.
  BS2  the 5 CS1 sleeve holes d12.2 in the shelf filled back and re-drilled d8.5 (shelf is PETG now: the M8 clamps wing + shelf onto the stud top; CS1 deleted).
  BS3  wings TC1 L / R: d4.2 at every BS1 point on their side.
  BS4  dome rear fixings: 2 x M4 x 16 ISO 7380 from the REAR, through the BR band wall into a DIN 934 M4 nut in a top-open slip slot (3.5 x 7.3) in a boss on the DM-L / DM-R rear lip.
Run (2nd Mac): <cqw venv>/bin/python -u band_screw.py build check render  -> out/bandscrew/*.step, bandscrew.json, renders/bs_*.png"""
import os, sys, json, math, time, pickle
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); FR = os.path.join(HERE, 'out', 'frozen'); OUT = os.path.join(HERE, 'out', 'bandscrew'); os.makedirs(OUT, exist_ok=True)
import enc_params as EP
E = EP.E; AI, BI, CI = EP.A_IN, EP.B_IN, EP.C_IN; ZC0 = E['cover_bot']; WT = EP.WING_T; HEAD_Z = ZC0 + WT
SB = ZC0 - 3.0                                  # shelf bottom 285.95 (= shelf-stud top)
S2 = math.sqrt(2)
BS = dict(off=-41.5,                            # screw axis offset from the band inner face (= the existing shelf studs |y| 278)
          boss_s=(-8.0, 16.0), boss_o=(-49.0, -31.0),   # boss extent along the band s (axis at 0, drop shaft on +s) and offset o (shelf inner edge .. 10 mm short of the roll)
          web_bot_z0=232.76,                     # web lower surface z = web_bot_z0 - o (enclosure.band_full cone(tv) + 0.05 lift)
          nut_af=7.0, nut_h=3.2, nut_ac=7.0 / math.cos(math.pi / 6),   # DIN 934 M4
          fit=0.3,                               # FIX 2026-12-06 (check hw_vs_parts 3.25 mm3 x 15, user: no press fits): every nut cavity = nut + 0.3 (slip, drops in)
          ch_w=7.3, ch_h=3.5, ch_s=(-(7.0 / math.cos(math.pi / 6)) / 2 - 0.3, 13.2),   # closed channel: AF 7 + 0.3 wide (stops rotation: corners 8.08), 3.2 + 0.3 tall, s -4.34 .. 13.2
          shaft_s=(4.6, 13.2),                   # drop shaft through the shelf top (8.6 x 7.3 >= corners 8.08 + 0.3 x AF 7 + 0.3), capped by the wing
          seat_af=7.3, seat_d=1.0,               # hex seat at the axis (corners along s, like the nut): the dropped / pushed nut falls 1.0 into it and stays on the axis
          hole=4.2, hole_z0=279.0, screw=dict(L=12.0, head_d=7.6, head_h=2.2, d=4.0))
SIDE_X = 215.0                                   # side-straight point on each corner (between the x 145 seam stud and the corner arc)
DIAG_F = (0.30, 0.70)                            # 2 points on each corner's 45 deg straight (fractions of the inner-face diagonal)
BMR_X = 0.0                                      # BM-R mid point (BM-R had only the 2 seam studs, 290 apart)
SL1_X, BML_X = 153.5, 120.0                       # BS6: SL1 + its M8 deleted; boss in BF-L x 145.5..161.5 (inner split 145.25), BM-L boss x 112..128
DR = dict(y=130.0, z=258.0, boss_x=(-(AI - 0.3), -(AI - 0.3) + 11.0), boss_hy=7.0, boss_z=(250.0, 266.5),
          slot_x=(-(AI - 0.3) + 3.2, -(AI - 0.3) + 6.7), slot_w=7.3,   # FIX 2026-12-06: top-open nut slot, slip (3.2 + 0.3 thick, AF 7 + 0.3 wide), nut corner down; x -397.0 .. -393.5 so the M4 x 16 (tip -390.5) passes the whole nut (+3.2)
          hole=4.2, screw=dict(L=16.0, head_d=7.6, head_h=2.2, d=4.0))
SLEEVE_STUDS = [(x, y) for x, y, r, _ in EP.studs() if 'shelf' in r]
SHELF_STUDS = [(x, y) for x, y, r, _ in EP.studs() if 'shelf' in r and 'seamlock' not in r]   # the 4 plate-stud shelf points
SPACER = dict(d=19.0, web_hole=20.0, notch_hw=10.0, notch_z0=276.0)   # main ruling 2026-12-06, spacer rev B: d19 nut blocks (d13 neck; envelope taken as d19 full height); band web hole d18 -> d20, BM-L lip notch x +-7.7 -> +-10.0
SERVICE_RAISE = 200.0                            # FIX 2026-12-06: carriage raised >= 200 mm (probe: 140 clears every tool column) while the band nuts / wing M4s go in
INNER_SPLIT = dict(F=(145.25, 1e3), M=(-144.75, 144.75), R=(-1e3, -145.25))   # inner-body x domains (enclosure.segments: xs 150, step 5, gap 0.25)

def box(x0, x1, y0, y1, z0, z1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def cyl(x, y, z0, z1, d): return cq.Workplane('XY', origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)

def points():
    """(seg, x, y, ux, uy, nx, ny): screw axis, band tangent u, OUTWARD normal n (u = n x z)."""
    P = []
    for sx, segc in ((1, 'BF'), (-1, 'BR')):
        for sy, side in ((1, 'L'), (-1, 'R')):
            seg = f'{segc}-{side}'; o = BS['off']
            P.append((seg, sx * SIDE_X, sy * (BI + o), 0, sy))                        # side straight
            A = np.array([sx * (AI - CI), sy * BI]); B = np.array([sx * AI, sy * (BI - CI)]); n = np.array([sx, sy]) / S2
            for f in DIAG_F:
                p = A + f * (B - A) + o * n; P.append((seg, p[0], p[1], n[0], n[1]))
    P.append(('BM-R', BMR_X, -(BI + BS['off']), 0, -1))
    P.append(('BF-L', SL1_X, BI + BS['off'], 0, 1))                          # BS6: replaces SL1 (user 2026-12-06: no reaching in); in BF-L's tongue, clear of the x 145 inner split
    P.append(('BM-L', BML_X, BI + BS['off'], 0, 1))                          # BS6: BM-L's own screw near the L front seam (was held there by SL1)
    return [(s, x, y, ny, -nx, nx, ny) for s, x, y, nx, ny in P]

def lplane(x, y, ux, uy, nx, ny): return cq.Plane(origin=(x, y, 0), xDir=(ux, uy, 0), normal=(0, 0, 1))   # local X = u, local Y = z x u = n (outward)

def boss(pt):
    _, x, y, ux, uy, nx, ny = pt; pl = lplane(x, y, ux, uy, nx, ny); o0 = BS['off']; s0, s1 = BS['boss_s']
    y0, y1 = BS['boss_o'][0] - o0, BS['boss_o'][1] - o0
    b = cq.Workplane(pl).center((s0 + s1) / 2, (y0 + y1) / 2).rect(s1 - s0, y1 - y0).extrude(SB + 0.05)
    b = b.intersect(cq.Workplane('XY').box(1e3, 1e3, SB + 0.05 - 250.0, centered=False).translate((-500, -500, 250.0)))
    # remove everything below the web lower surface (z < web_bot_z0 - o, o = local y + off): local (Y, Z) polygon, extruded along local X
    c0 = BS['web_bot_z0'] - o0
    wpl = cq.Plane(origin=(x - ux * 30, y - uy * 30, 0), xDir=(nx, ny, 0), normal=(ux, uy, 0))
    cutw = cq.Workplane(wpl).polyline([(-30, c0 + 30), (30, c0 - 30), (30, 200), (-30, 200)]).close().extrude(60)
    return b.cut(cutw)

def slot_hole(pt):
    """closed nut channel + drop shaft + hex seat + d4.2 hole (all slip: nut + 0.3)."""
    _, x, y, ux, uy, nx, ny = pt
    zf = SB - BS['ch_h']                                                   # channel floor 282.45
    def pz(z): return cq.Plane(origin=(x, y, z), xDir=(ux, uy, 0), normal=(0, 0, 1))
    (c0, c1), (h0, h1), w = BS['ch_s'], BS['shaft_s'], BS['ch_w']
    ch = cq.Workplane(pz(zf)).center((c0 + c1) / 2, 0).rect(c1 - c0, w).extrude(BS['ch_h'])
    sh = cq.Workplane(pz(zf)).center((h0 + h1) / 2, 0).rect(h1 - h0, w).extrude(ZC0 + 0.5 - zf)
    seat = cq.Workplane(pz(zf - BS['seat_d'])).polygon(6, BS['seat_af'] / math.cos(math.pi / 6)).extrude(BS['seat_d'] + 0.01)
    h = cyl(x, y, BS['hole_z0'], ZC0 + 1.0, BS['hole'])
    return ch.union(sh).union(seat).union(h)

def m4_screw(x, y, zh, L, hd, hh, d, axis=(0, 0, -1)):
    """button-head screw body: head above the bearing point, shank along `axis`."""
    ax = cq.Vector(*axis); pl = cq.Plane(origin=(x, y, zh), xDir=(1, 0, 0) if abs(axis[0]) < 0.5 else (0, 1, 0), normal=(-ax).toTuple())
    head = cq.Workplane(pl).circle(hd / 2).extrude(hh); sh = cq.Workplane(pl).circle(d / 2).extrude(-L)
    return head.union(sh)
def nut(x, y, z0, ux, uy, af=7.0, h=3.2, axis_z=True):
    pl = cq.Plane(origin=(x, y, z0), xDir=(ux, uy, 0), normal=(0, 0, 1))
    return cq.Workplane(pl).polygon(6, af / math.cos(math.pi / 6)).extrude(h).cut(cq.Workplane(pl).circle(1.7).extrude(h))

def load(f): return cq.importers.importStep(os.path.join(FR, f)).val()
FILES = {'BF-L': 'BF_L_band_front_corner.step', 'BF-R': 'BF_R_band_front_corner.step', 'BM-L': 'BM_L_band_side_middle.step', 'BM-R': 'BM_R_band_side_middle.step',
         'BR-L': 'BR_L_band_rear_corner.step', 'BR-R': 'BR_R_band_rear_corner.step', 'TC1-L': 'TC1_deck_wing_L.step', 'TC1-R': 'TC1_deck_wing_R.step',
         'DM-L': 'DM_L_battery_dome_half_L.step', 'DM-R': 'DM_R_battery_dome_half_R.step'}   # SL1 deleted (BS6)
SEAMLOCK_XY = [(x, y) for x, y, r, _ in EP.studs() if 'seamlock' in r]

def build():
    t0 = time.time(); P = {k: cq.Workplane(obj=load(f)) for k, f in FILES.items()}; V0 = {k: w.val().Volume() for k, w in P.items()}
    pts = points(); hw = []; log = {}
    for pt in pts:                                                        # BS1
        seg, x, y, ux, uy, nx, ny = pt
        P[seg] = P[seg].union(boss(pt)).cut(slot_hole(pt))
        sc = BS['screw']; hw.append(('M4x12 ISO 7380 band', m4_screw(x, y, HEAD_Z, sc['L'], sc['head_d'], sc['head_h'], sc['d'])))
        hw.append(('DIN 934 M4 band', nut(x, y, SB - BS['nut_h'], ux, uy)))
    for x, y in SLEEVE_STUDS:                                              # BS2
        for s, dk in (('BF', 'F'), ('BM', 'M'), ('BR', 'R')):
            d = INNER_SPLIT[dk]
            if not (d[0] - 6.2 < x < d[1] + 6.2): continue
            k = f'{s}-{"L" if y > 0 else "R"}'
            fill = cyl(x, y, SB, ZC0, EP.SLEEVE['hole']).intersect(box(d[0], d[1], -500, 500, 0, 400))
            if fill.val().Volume() > 1e-3:
                P[k] = P[k].union(fill)
                if (x, y) not in SEAMLOCK_XY: P[k] = P[k].cut(cyl(x, y, SB - 1, ZC0 + 1, E['screw_hole']))   # BS6: the SL1 point is filled solid (no M8 there)
    for x, y in SHELF_STUDS:                                               # BS5 spacer clearance (main ruling): web hole d23, lip notch +-11.5 (y > 0 studs)
        segs = [k for k in ('BF', 'BM', 'BR') for _ in [0] if (INNER_SPLIT[{'BF': 'F', 'BM': 'M', 'BR': 'R'}[k]][0] - 12 < x < INNER_SPLIT[{'BF': 'F', 'BM': 'M', 'BR': 'R'}[k]][1] + 12)]
        for sgm in segs:
            k = f'{sgm}-{"L" if y > 0 else "R"}'
            P[k] = P[k].cut(cyl(x, y, 200.0, SB, SPACER['web_hole']))
            if y > 0:
                n_ = EP.BML_SLIDE_NOTCH; P[k] = P[k].cut(box(x - SPACER['notch_hw'], x + SPACER['notch_hw'], y + n_['y'][0], y + n_['y'][1], SPACER['notch_z0'], SB))   # FIX 2026-12-06 (E1: 0.02-0.08 mm3 slivers at z 277.7 .. 278.5 vs the d19 spacers in the slide): notch floor 278.5 -> 276.0
    for x, y in SEAMLOCK_XY:                                               # BS6: wing L hole d8.5 at the old SL1 M8 filled
        P['TC1-L'] = P['TC1-L'].union(cyl(x, y, ZC0, HEAD_Z, E['screw_hole']))
    for side, sy in (('L', 1), ('R', -1)):                                 # BS3
        for pt in pts:
            if pt[2] * sy > 0: P[f'TC1-{side}'] = P[f'TC1-{side}'].cut(cyl(pt[1], pt[2], ZC0 - 1, HEAD_Z + 1, BS['hole']))
    for side, sy in (('L', 1), ('R', -1)):                                 # BS4
        y = sy * DR['y']; (bx0, bx1), (bz0, bz1) = DR['boss_x'], DR['boss_z']
        b = box(bx0, bx1, y - DR['boss_hy'], y + DR['boss_hy'], bz0, bz1).edges('|X').fillet(1.0)
        hole = cq.Workplane('YZ', origin=(-AI - 5.0, y, DR['z'])).circle(DR['hole'] / 2).extrude(bx1 + AI + 6.0)
        (sx0, sx1), sw = DR['slot_x'], DR['slot_w']; zf = DR['z'] - BS['nut_ac'] / 2 - 0.15
        pk = box(sx0, sx1, y - sw / 2, y + sw / 2, zf, bz1 + 1.0)
        P[f'DM-{side}'] = P[f'DM-{side}'].union(b).cut(hole).cut(pk)
        P[f'BR-{side}'] = P[f'BR-{side}'].cut(cq.Workplane('YZ', origin=(-AI - 5.0, y, DR['z'])).circle(DR['hole'] / 2).extrude(6.0))
        sc = DR['screw']; hw.append(('M4x16 ISO 7380 dome rear', m4_screw(-AI - 3.0, y, DR['z'], sc['L'], sc['head_d'], sc['head_h'], sc['d'], axis=(1, 0, 0)).translate((0, 0, 0))))
        npl = cq.Plane(origin=(sx0 + 0.05, y, DR['z']), xDir=(0, 0, 1), normal=(1, 0, 0))      # corners along z (corner down), flats on the slot walls
        hw.append(('DIN 934 M4 dome rear', cq.Workplane(npl).polygon(6, BS['nut_ac']).extrude(3.2).cut(cq.Workplane(npl).circle(1.7).extrude(3.2))))
    rows = {}
    for k, w in P.items():
        s = w.val(); bb = s.BoundingBox()
        rows[k] = dict(vol_mm3=round(s.Volume(), 3), dv_mm3=round(s.Volume() - V0[k], 3), solids=len(s.Solids()), valid=s.isValid(),
                       bbox=[round(v, 3) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
        cq.exporters.export(w, os.path.join(OUT, FILES[k]))
        print(k, rows[k], flush=True)
    cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound([h.val() for _, h in hw])), os.path.join(OUT, 'hardware_bandscrew.step'))
    pickle.dump([(n, h.val()) for n, h in hw], open(os.path.join(OUT, 'hw.pkl'), 'wb'))
    json.dump(dict(parts=rows, points=[dict(seg=p[0], x=round(p[1], 3), y=round(p[2], 3), u=[round(p[3], 4), round(p[4], 4)], n_out=[round(p[5], 4), round(p[6], 4)]) for p in pts],
                   params=dict(BS=BS, DR=DR, SIDE_X=SIDE_X, DIAG_F=DIAG_F, BMR_X=BMR_X, sleeve_studs=SLEEVE_STUDS), secs=round(time.time() - t0)),
              open(os.path.join(OUT, 'bandscrew.json'), 'w'), indent=1, default=str)
    return P, hw

def context():
    """same context as asm.check(): near.brep (no stale sleeve / column) + fresh column_v2 / carriage_v2 + dock shoes + elec keep-outs + brake KO."""
    import asm, enclosure as EN
    near = cq.Shape.importBrep(os.path.join(HERE, 'cache', 'near.brep')).Solids(); names = pickle.load(open(os.path.join(HERE, 'cache', 'near_names.pkl'), 'rb'))
    keep = [i for i, (g, b) in enumerate(names) if g not in ('sleeve', 'column')]; near = [near[i] for i in keep]; names = [names[i][0] for i in keep]
    fo, _ = asm.fresh_others(); near += [s for _, s in fo]; names += [g for g, _ in fo]
    for s_ in EN.dock_shoes(): near.append(s_); names.append('dock_shoe')
    for n, s in asm.elec_keepouts(): near.append(s); names.append('elec_ko ' + n)
    for h in EN.hardware():
        if h['name'] == 'sleeve': continue                         # CS1 sleeves are deleted by BS2
        if tuple(h['xy']) in [tuple(q) for q in SEAMLOCK_XY]: continue   # SL1 M8 screw + nut deleted (BS6)
        near.append(h['shape']); names.append('HW %s %.0f,%.0f' % (h['name'], *h['xy']))
    return near, names

def vol(a, b):
    ba, bb_ = a.BoundingBox(), b.BoundingBox()
    if ba.xmax < bb_.xmin or bb_.xmax < ba.xmin or ba.ymax < bb_.ymin or bb_.ymax < ba.ymin or ba.zmax < bb_.zmin or bb_.zmax < ba.zmin: return 0.0
    try: return a.intersect(b).Volume()
    except Exception: return -1.0

def check():
    t0 = time.time(); res = dict()
    P = {k: cq.importers.importStep(os.path.join(OUT, f)).val() for k, f in FILES.items()}
    hw = pickle.load(open(os.path.join(OUT, 'hw.pkl'), 'rb')); pts = points()
    near, names = context()
    import enclosure as EN
    for x, y, r, _ in EP.studs():                                          # d19 printed-spacer envelope (rev B) at all 14 studs (plate top .. stud top)
        if 'seamlock' in r: continue
        near.append(cyl(x, y, EP.PT, EN.stud_top(r, x), SPACER['d']).val()); names.append('SPACER d19 %.0f,%.0f' % (x, y))
    print('context', len(near), round(time.time() - t0), 's', flush=True)
    # 1 new bodies (bosses + screws + nuts) vs context. Bosses: the added material only (part minus frozen part).
    added = {}
    for k in ('BF-L', 'BF-R', 'BR-L', 'BR-R', 'BM-L', 'BM-R', 'DM-L', 'DM-R'):
        a = cq.Workplane(obj=P[k]).cut(cq.Workplane(obj=load(FILES[k]))).val()
        keep = [q for q in a.Solids() if 0.01 < q.Volume() < 0.2 * P[k].Volume()]          # FIX 2026-12-06: the DM cut left 841 000 mm3 of unchanged dome (round-trip), = the false
        added[k] = cq.Compound.makeCompound(keep) if keep else a                           # dome_drop / gap 0.0 rows vs its own M3 pad screw; keep only the real feature solids
    rows = []
    items = [('ADDED ' + k, s) for k, s in added.items()] + [('HW ' + n, s) for n, s in hw]
    for n, s in items:
        for o, g in zip(near, names):
            if g.startswith('HW stud') and n.startswith('ADDED'): pass
            v = vol(s, o)
            if abs(v) > 0.01: rows.append(dict(item=n, other=g, vol=round(v, 3)))
    res['new_vs_context'] = rows; print('new vs context', len(rows), rows[:20], flush=True)
    # 2 pairwise: every made part (new) vs every other made part + new hardware vs made parts it should not touch
    pair = []; ks = list(P)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            v = vol(P[ks[i]], P[ks[j]])
            if abs(v) > 0.01: pair.append(dict(a=ks[i], b=ks[j], vol=round(v, 3)))
    hwp = []
    for n, s in hw:
        for k, p in P.items():
            v = vol(s, p)
            if abs(v) > 0.01: hwp.append(dict(hw=n, part=k, vol=round(v, 3)))
    res['pairwise_parts'] = pair; res['hw_vs_parts'] = hwp; print('pairwise', pair, 'hw vs parts', hwp, flush=True)
    # 3 tool access: d12 column 150 mm above every band M4 head; d12 column 80 mm behind every dome-rear head.
    # FIX 2026-12-06: the moving lift group (lift_moving + carriage_v2 A, exported at the bottom stop) is RAISED by SERVICE_RAISE for the band / wing fitting
    # (service note: raise the carriage >= 200 mm before dropping the band nuts and fitting the wings). The bottom-stop hits are kept as info rows.
    MOV = ('carriage_v2 A', 'lift_moving')
    nearR = [o.translate(cq.Vector(0, 0, SERVICE_RAISE)) if g in MOV else o for o, g in zip(near, names)]
    tool = []; tool_bottom = []
    sc = BS['screw']
    for p in pts:
        c = cyl(p[1], p[2], HEAD_Z + sc['head_h'] + 0.2, HEAD_Z + 150, 12.0).val()
        for o, o0, g in zip(nearR + list(P.values()), near + list(P.values()), names + list(P)):
            v = vol(c, o)
            if abs(v) > 0.01: tool.append(dict(pt=p[0], x=round(p[1], 1), y=round(p[2], 1), other=g, vol=round(v, 2)))
            if g in MOV:
                v0 = vol(c, o0)
                if abs(v0) > 0.01: tool_bottom.append(dict(pt=p[0], x=round(p[1], 1), y=round(p[2], 1), other=g, vol=round(v0, 2)))
    for sy in (1, -1):
        c = cq.Workplane('YZ', origin=(-AI - 3.0 - DR['screw']['head_h'] - 0.2 - 80, sy * DR['y'], DR['z'])).circle(6.0).extrude(80).val()
        for o, g in zip(nearR + list(P.values()), names + list(P)):
            v = vol(c, o)
            if abs(v) > 0.01: tool.append(dict(pt='dome rear', y=sy * DR['y'], other=g, vol=round(v, 2)))
    res['tool_access'] = tool; res['tool_access_info_bottom_stop'] = tool_bottom; res['service_raise_mm'] = SERVICE_RAISE; print('tool', tool, flush=True)
    # 4 nut insertion (drop-lock, FIX 2026-12-06): the nut + tweezers / 2.5 key go DOWN the drop shaft from above the shelf top (wing off, carriage raised).
    # Path = shaft footprint grown 3 mm each side (fingers / tweezers), shelf top .. +80, vs the context (raised lift group); the channel itself is inside the boss.
    ins = []
    for p in pts:
        _, x, y, ux, uy, nx, ny = p; (h0, h1) = BS['shaft_s']
        pl = cq.Plane(origin=(x, y, ZC0 + 0.05), xDir=(ux, uy, 0), normal=(0, 0, 1))
        b = cq.Workplane(pl).center((h0 + h1) / 2, 0).rect(h1 - h0 + 6.0, BS['ch_w'] + 6.0).extrude(80.0).val()
        for o, g in zip(nearR, names):
            v = vol(b, o)
            if abs(v) > 0.01: ins.append(dict(pt=p[0], x=round(x, 1), y=round(y, 1), other=g, vol=round(v, 2)))
    for sy in (1, -1):                                                     # dome-rear nut: dropped into its top-open slot from inside the dome (dome upright, rear rim over the bench edge, before it goes on)
        # x: the dome rear wall inner face is at -399.0 (2.0 behind the slot), tweezers come from the +x side
        (sx0, sx1) = DR['slot_x']; b = box(sx0 - 1.5, sx1 + 3, sy * DR['y'] - DR['slot_w'] / 2 - 3, sy * DR['y'] + DR['slot_w'] / 2 + 3, DR['boss_z'][1] + 0.05, DR['boss_z'][1] + 40).val()
        q = P['DM-L' if sy > 0 else 'DM-R']; v = vol(b, q)
        if abs(v) > 0.01: ins.append(dict(pt='dome rear', y=sy * DR['y'], other='own dome', vol=round(v, 2)))
    res['nut_insertion'] = ins; print('insertion', ins, flush=True)
    # 5 slide-on: added band material swept along its slide direction (+-y outward, 0 .. 60 mm) vs context (studs incl.)
    sl = []
    for k in ('BF-L', 'BF-R', 'BR-L', 'BR-R', 'BM-L', 'BM-R'):
        sy = 1 if k.endswith('L') else -1
        for d in (2.0, 5.0, 10.0, 20.0, 40.0, 60.0):
            s = added[k].translate(cq.Vector(0, sy * d, 0))
            for o, g in zip(near, names):
                v = vol(s, o)
                if abs(v) > 0.01: sl.append(dict(seg=k, d=d, other=g, vol=round(v, 2)))
    res['slide'] = sl; print('slide', sl, flush=True)
    # 6 dome drop: added dome boss swept straight up 0 .. 60 vs the band (new) and context
    dd = []
    for k in ('DM-L', 'DM-R'):
        for d in (0.0, 1.0, 3.0, 10.0, 30.0, 60.0):
            s = added[k].translate(cq.Vector(0, 0, d))
            for o, g in zip(near + [P[q] for q in P if q.startswith('B')], names + [q for q in P if q.startswith('B')]):
                v = vol(s, o)
                if abs(v) > 0.01: dd.append(dict(part=k, dz=d, other=g, vol=round(v, 2)))
    res['dome_drop'] = dd; print('dome drop', dd, flush=True)
    # 7 min static gaps of the added material to context (BRepExtrema), nearest 5
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    gaps = []; contacts = []
    for k, a in added.items():
        best = []
        for o, g in zip(near, names):
            ba, bo = a.BoundingBox(), o.BoundingBox()
            if ba.xmax + 20 < bo.xmin or bo.xmax + 20 < ba.xmin or ba.ymax + 20 < bo.ymin or bo.ymax + 20 < ba.ymin or ba.zmax + 20 < bo.zmin or bo.zmax + 20 < ba.zmin: continue
            dss = BRepExtrema_DistShapeShape(a.wrapped, o.wrapped); dss.Perform()
            if dss.IsDone():
                best.append((round(dss.Value(), 3), g))
                if dss.Value() < 0.01:                                     # FIX 2026-12-06: explain every 0.0 gap (contact face z + overlap volume; 0 vol = face contact)
                    pz = sorted({round(dss.PointOnShape1(i).Z(), 2) for i in range(1, dss.NbSolution() + 1)})
                    contacts.append(dict(part=k, other=g, vol=round(vol(a, o), 3), contact_z=pz[:6], n=dss.NbSolution()))
        gaps.append(dict(part=k, nearest=sorted(best)[:5]))
    res['zero_gap_contacts'] = contacts
    res['gaps'] = gaps; print('gaps', gaps, flush=True)
    # 8 section probe: each boss is ONE solid with the band (no hair gap), and the nut slot is open to the interior (ray from the slot inward hits nothing of the band)
    pr = []
    for p in pts:
        _, x, y, ux, uy, nx, ny = p; seg = p[0]
        q = P[seg]
        inb = q.isInside(cq.Vector(x + nx * 4.0, y + ny * 4.0, 280.0))
        def at(sv, ov, z): return cq.Vector(x + ux * sv + nx * ov, y + uy * sv + ny * ov, z)
        hs = sum(BS['shaft_s']) / 2; zc = SB - BS['ch_h'] / 2
        pr.append(dict(seg=seg, x=round(x, 1), y=round(y, 1), boss_material=inb,
                       shaft_open_top=not q.isInside(at(hs, 0, ZC0 - 0.3)), channel_open=not q.isInside(at(0, 0, zc)) and not q.isInside(at(hs, 0, zc)),
                       channel_closed_inner=q.isInside(at(0, -(BS['ch_w'] / 2 + 1.5), zc)), channel_closed_outer=q.isInside(at(0, BS['ch_w'] / 2 + 1.5, zc)),
                       channel_closed_ends=q.isInside(at(BS['ch_s'][0] - 1.5, 0, zc)) and q.isInside(at(BS['ch_s'][1] + 1.5, 0, zc)),
                       shelf_solid_over_nut=q.isInside(at(-3.0, 0, SB + 1.5)) and q.isInside(at(3.0, 0, SB + 1.5)),
                       seat_open=not q.isInside(at(3.2, 0, SB - BS['ch_h'] - 0.5)), shelf_hole_open=not q.isInside(cq.Vector(x, y, 287.5))))
    res['probe'] = pr; print('probe', pr, flush=True)
    res['secs'] = round(time.time() - t0)
    json.dump(res, open(os.path.join(OUT, 'check.json'), 'w'), indent=1, default=str); print('CHECK_DONE', round(time.time() - t0), 's', flush=True)

def render():
    sys.path.insert(0, HERE); import render as R
    P = {k: cq.importers.importStep(os.path.join(OUT, f)).val() for k, f in FILES.items()}
    hw = pickle.load(open(os.path.join(OUT, 'hw.pkl'), 'rb'))
    G = (215 / 255, 217 / 255, 220 / 255); W = (238 / 255, 238 / 255, 235 / 255); K = (0.15, 0.15, 0.16); N = (0.75, 0.6, 0.2)
    def tess(s, tol=0.25):
        v, t = s.tessellate(tol, 0.3); return dict(P=np.array([p.toTuple() for p in v], float), T=np.array(t, int))
    M = {k: tess(s) for k, s in P.items()}; H = [(n, tess(s, 0.1)) for n, s in hw]
    def items(skip=(), hw_on=True, op=None, hw_xmax=1e9):
        o = [dict(**M[k], color=G if k.startswith('B') else W, **({'opacity': op[k]} if op and k in op else {})) for k in M if k not in skip]
        if hw_on: o += [dict(**h, color=N if 'DIN' in n else K) for n, h in H if h['P'][:, 0].max() < hw_xmax]   # hw_xmax: hide hardware of hidden front parts
        return o
    R.shot(items(), os.path.join(OUT, 'bs_overview.png'), (0.9, -0.8, 0.9), size=(1600, 1200), zoom=1.1,
           labels=['2026-12-06 band screws: 15 x M4 x 12 through the wing edge into the band (PETG), 2 x M4 x 16 dome rear'])
    R.shot(items(), os.path.join(OUT, 'bs_corner_FR.png'), (0.8, -0.6, 1.0), size=(1400, 1100), zoom=1.0, bounds=[[150, -330, 200], [410, -150, 300]],
           labels=['front-right corner: 3 x M4 band screws (side x 215, 2 on the 45 deg) + the existing M8 at (145, -278)'])
    R.shot(items(skip=('TC1-L', 'TC1-R')), os.path.join(OUT, 'bs_corner_FR_nowing.png'), (0.6, -0.4, 1.0), size=(1400, 1100), zoom=1.0,
           bounds=[[150, -330, 240], [410, -150, 300]], labels=['wing hidden: band shelf with the 3 M4 holes / nuts; M8 shelf hole d8.5 (sleeve gone)'])
    p = points()[1]
    R.shot(items(skip=('TC1-L',)), os.path.join(OUT, 'bs_boss_section.png'), (-p[3], -p[4], 0.25), size=(1400, 1100), zoom=1.0,
           clip=[(p[1], p[2], 0), (p[3], p[4], 0)], bounds=[[p[1] - 40, p[2] - 40, 250], [p[1] + 40, p[2] + 40, 300]],
           labels=['section through a 45 deg boss (BF-L), normal to the band: wing / shelf / M4 nut in its closed channel + hex seat / boss on the web'])
    R.shot(items(skip=('TC1-L',)), os.path.join(OUT, 'bs_boss_section_tan.png'), (-p[5], -p[6], 0.2), size=(1400, 1100), zoom=1.0,
           clip=[(p[1] + p[5] * 0.0, p[2] + p[6] * 0.0, 0), (p[5], p[6], 0)], bounds=[[p[1] - 30, p[2] - 30, 265], [p[1] + 30, p[2] + 30, 296]],
           labels=['section along the band through the screw axis: drop shaft (right, under the wing), channel, hex seat, nut, M4 x 12'])
    R.shot(items(skip=('TC1-L', 'TC1-R', 'BF-L', 'BF-R', 'BM-L', 'BM-R'), hw_xmax=-140.0), os.path.join(OUT, 'bs_dome_rear.png'), (-1.0, 0.35, 0.3), size=(1400, 1100), zoom=1.0,
           bounds=[[-420, -200, 200], [-300, 200, 530]], labels=['rear: 2 x M4 x 16 through the BR band wall into the dome lip bosses (y +-130, z 258)'])
    R.shot(items(skip=('BR-L', 'BR-R', 'TC1-L', 'TC1-R', 'BF-L', 'BF-R', 'BM-L', 'BM-R')), os.path.join(OUT, 'bs_dome_boss.png'), (0.8, 0.5, -0.3), size=(1400, 1100), zoom=1.0,
           bounds=[[-410, 100, 240], [-370, 160, 280]], labels=['dome rear lip boss (DM-L) from inside: M4 nut in a top-open slot (walls both faces, floor below)'])

def e1():
    """E1 re-run (main 2026-12-06): BM-L (new, with the d20 web holes / +-10 notches / M4 bosses) slides out +y with wing L off, against the rev B2 spacers
    (d19 envelope, plate top .. stud top) at every stud, the other band parts (new), both dome halves and the context (old stud / coupling bodies left out)."""
    import enclosure as EN
    P = {k: cq.importers.importStep(os.path.join(OUT, f)).val() for k, f in FILES.items()}
    near, names = context(); keep = [i for i, g in enumerate(names) if not g.startswith('HW')]; near = [near[i] for i in keep]; names = [names[i] for i in keep]
    for x, y, r, _ in EP.studs():
        if 'seamlock' in r: continue
        near.append(cyl(x, y, EP.PT, EN.stud_top(r, x), SPACER['d']).val()); names.append('SPACER d19 %.0f,%.0f' % (x, y))
    for k in ('BF-L', 'BR-L', 'BF-R', 'BR-R', 'BM-R', 'DM-L', 'DM-R'): near.append(P[k]); names.append(k)
    b = P['BM-L']; rows = []; base = {}
    for d in (0.0, 2.0, 5.0, 10.0, 20.0, 40.0, 80.0, 150.0):
        s_ = b.translate(cq.Vector(0, d, 0))
        for o, g in zip(near, names):
            v = vol(s_, o)
            if d == 0.0: base[g] = v
            elif v > base.get(g, 0.0) + 0.01: rows.append(dict(d=d, other=g, vol=round(v, 3), static=round(base.get(g, 0.0), 3)))
    res = dict(static=[dict(other=g, vol=round(v, 3)) for g, v in base.items() if abs(v) > 0.01], new_overlaps=rows, verdict='PASS' if not rows else 'FAIL')
    json.dump(res, open(os.path.join(OUT, 'e1_bml.json'), 'w'), indent=1); print('E1_VERDICT', res['verdict'], rows[:10], 'static', res['static'], flush=True)

if __name__ == '__main__':
    if 'e1' in sys.argv: e1()
    if 'build' in sys.argv: build()
    if 'check' in sys.argv: check()
    if 'render' in sys.argv: render()
