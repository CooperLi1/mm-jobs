"""2026-12-06 audit C1 / C4 (main + electrical OK in principle; port waits for the user's OK on 2 new M4 taps in the KIT_mast feet).
PROPOSAL geometry, carriage frame (dz from the crossbar top), +y side (R = mirror):
  LP   lead plate (black PETG), flat on the mast foot top (dz 3.175 .. 10.0), 2 x M4x6 ISO 7380-2 into 2 NEW SCS M4 taps in the foot, heads in c-bores.
  BHa / BHb  bushing tower halves (black PETG), split on x = BC_X, from the plate top (dz 10) to the TI top (dz 20.5, flush), each 2 x M3x14 ISO 7380-2
       down into #m3Self pilots in LP (heads in c-bores, flush). Inside: the existing H0 collar (electrical's part, unchanged, moved with the axis) sits in a
       pocket (r 11.4, dz 9.9..15.8) between LP and the tower ceiling -> up-pull = collar -> tower -> M3 -> LP -> M4 -> mast foot. Nothing on TI.
  Bore: H0 tube d9.7 -> 10.1, U0 (CSMUAB 4.70 bare / ~6.0 sleeved) -> 6.5, obround, every bore edge R1.0 (no lip).
  TI: the G0 hole becomes an obround cut-out 46 x 29 round the tower (1.0 gap) that also passes the AT06 plug (40.6 x 18.3 + rib): TI lifts off over the
       tower and the unplugged AT06 (AT06 / AT04 is unplugged above the deck anyway to lift the arm module off). Heyco G0 snap bushings deleted.
  AT06 tie: tie slot pair through the tower cap at the H0 exit (+x side), the tie holds H0 axially at the exit; the AT06 itself is not tied sideways.
  r2 2026-12-06 (electrical h0_leadplate.py: H0 above-TI turn R 15.7 at (249.5, 54) < 18.8 needed): bushing centre (248, 54) -> (251.5, 47), H0 axis (253, 47)
       = R 19.3. To keep the TI web to the mast opening, the tower is now a SHOULDER (dz 10..17, under TI: collar pocket + 4 x M3x10 heads, stops 8.0 off the foot
       M8 axis) + a NECK (obround 24 x 15, dz 17..20.5: bore + tie slots) through TI; the TI cut-out (obround 44 x 26, offset +4.5 outboard) clears the neck
       by >= 1.0 and passes the 12-way AT06 plug section. LP M8 relief fixed to the DIN 125 washer (r8 + 0.5).
  r2b (main / electrical): U0 lobe dropped (plain round d10.1 H0 bore); neck = rounded rectangle 20 x 16 R4; TI cut-out centre y +4.0. Old copy: out/lead_plate_pre_h0fix.py.txt.
    python ledge/lead_plate.py   -> ledge/out/lead_plate.step, ledge/out/lead_plate.json (fit numbers), ledge/out/lead_plate_*.png"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cadquery as cq
import g2 as G, sleeve2 as S
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out')
box, cyl = S.box, S.cyl

BC_X, BC_Y = 251.5, 47.0            # 2026-12-06 r2 (electrical h0_leadplate: H0 R 15.7 at (249.5, 54) < 18.8): bushing centre -> H0 axis (253, 47) = R 19.3 (target >= 19.0)
OFF_X = G.ARM_MODULE['collar']['off_x']   # H0 / collar axis +1.5 in x from the bushing centre (as today)
H0 = (BC_X + OFF_X, BC_Y); H0_D = 10.1
U0 = None; U0_D = None                # r2b (main / electrical): the wrist cable runs the exterior route, nothing uses the U0 lobe -> plain round H0 bore
Z_FOOT, Z_PL, Z_TI0, Z_TI1 = 3.175, 10.0, 17.5, 20.5
Z_SH = 17.0                         # shoulder top = TI underside - 0.5 (the shoulder sits UNDER TI; only the neck passes through the deck)
SHOULDER = dict(x=(229.5, 271.0), y=(BC_Y - 13.5, BC_Y + 13.5), r=5.0)   # rounded rectangle, dz 10 .. 17 (holds the collar pocket + 4 M3)
NECK = dict(x=(244.5, 264.5), y=(BC_Y - 8.0, BC_Y + 8.0), r=4.0)        # r2b: rounded rectangle through TI, dz 17 .. 20.5: H0 bore + tie slots (>= 2.5 wall; the r2 obround W15 let the slot corners break out by 0.1)
CUT = dict(cx=BC_X, cy=BC_Y + 4.0, L=44.0, W=26.0)  # TI cut-out: >= 1.0 round the neck, passes the AT06 plug (12-way 22 x 31.3 section, conservative), web to the mast opening >= 4
PLUG_SEC = (31.3, 22.0)
POCKET = dict(r=11.9, z=(9.9, 15.8))   # r2: collar ear corner reaches r 11.3 (0.1 at r 11.4) -> r 11.9 = 0.5 radial; 0.3 axial play under the ceiling (up-pull stop)
M3_TOWER = [(235.5, BC_Y - 5.5), (235.5, BC_Y + 5.5), (266.5, 37.8), (266.5, 56.2)]   # -x half / +x half, heads on the shoulder top (under TI); +x pair straddles the pocket, >= 8.0 off the M8 axis (head r6.5: key path clear)
M3_CLEAR, M3_PILOT, M3_CB = 3.2, 2.8, dict(r=3.2, depth=1.9)   # user hole sizes: M3 3.2 (#m3Med); #m3Self 2.8 (studio value); c-bore d6.4 x 1.9
# 12-15 REVIEW_lp_port B1/B2: LP -y edge 36 -> 33.5 (pilot wall 0.4 -> 2.9); the 8 tower screws are ISO 7380-1 M3x10 (dk 5.7 x 1.65), NOT 7380-2 (flange dc 6.5-6.9 > c-bore 6.4)
M4_FOOT = [(294.0, 44.0), (294.0, 56.0)]      # 12-15 REVIEW_a2a6 X1: (294, 47) -> (294, 44): 12 pitch so the 2 ISO 7380-2 flanges (dc 9.4) fit in d10.1 c-bores (1.9 web); (294, 44) edge 7.1 past the foot-bend tangent = 10.6 flat from the centreline (>= 10.0), 16.2 off the M8, 2.95 c-bore wall to the LP edge y 36. Earlier, 12-15 review A2: (273.5, 37.5) sat in the KIT_mast foot bend (edge 0.62 past the tangent, 4.2 from the centreline < 8.0) -> (294, 56): 19.1 off the tangent, 16.2 off the M8, 5.6 ligament to (294, 47). LP is printed and not yet made.
M8 = (279.0, 50.0)                  # foot M8 SHCS + DIN 125 washer (verify_g0 model: washer r8 dz 3.175..4.775, head r6.5 to dz 12.775)
M8_WASHER = dict(r=8.5, z1=5.3); M8_HEAD = dict(r=7.0, z1=13.3)   # +0.5 all round (LP relief); the shoulder stops 8.0 off the M8 axis: nothing over the head (A1)
PLATE = dict(x=(224.0, 302.0), y=(33.5, 70.0))   # 12-15 night: +x edge 300 -> 302 so the M4 c-bore (d10.1 at x 294) leaves a 2.95 wall (was 0.95)
WEB_NOTCH = dict(x=(G.MAST['web_x1'] - G.MAST['t'] - 0.5, G.MAST['web_x1'] + 0.5), y=G.MAST['hy_low'] + 0.5, z=6.35 + 0.5)
TIE_X = H0[0] + 6.5

def obround(cx, cy, L, W, z0, z1):
    r = W / 2.0
    return box(cx - L / 2 + r, cx + L / 2 - r, cy - r, cy + r, z0, z1).union(cyl(cx - L / 2 + r, cy, r, z0, z1)).union(cyl(cx + L / 2 - r, cy, r, z0, z1))

def bore(z0, z1):
    return cyl(H0[0], H0[1], H0_D / 2, z0, z1)

def edge_round(w, z, r=1.0):
    return S.try_fillet(w, cq.selectors.BoxSelector((H0[0] - 6, BC_Y - 6, z - 0.05), (H0[0] + 6, BC_Y + 6, z + 0.05)), r)

def m8_relief(z0, z1):
    return cyl(M8[0], M8[1], M8_WASHER['r'], z0, M8_WASHER['z1']).union(cyl(M8[0], M8[1], M8_HEAD['r'], z0, M8_HEAD['z1']))

def lead_plate():
    p = box(PLATE['x'][0], PLATE['x'][1], PLATE['y'][0], PLATE['y'][1], Z_FOOT, Z_PL)
    p = p.edges('|Z').fillet(4.0)
    p = p.cut(box(WEB_NOTCH['x'][0], WEB_NOTCH['x'][1], PLATE['y'][0] - 1, WEB_NOTCH['y'], Z_FOOT - 1, WEB_NOTCH['z']))   # mast web (|y| <= 40 below dz 6.35)
    p = p.cut(m8_relief(Z_FOOT - 1, Z_PL + 1))
    p = p.cut(box(270.5, 291.5, PLATE['y'][0] - 0.5, 35.7, Z_FOOT - 1, Z_FOOT + 1.0))   # 12-15 night: foot-bend relief (the KIT_mast flange-to-foot bend rises 0.5 above the foot top to y 35.2; Onshape 'lp br')
    p = p.cut(bore(Z_FOOT - 1, Z_PL + 1))
    p = edge_round(p, Z_FOOT); p = edge_round(p, Z_PL)
    for x, y in M4_FOOT:
        p = p.cut(cyl(x, y, G.M4['clear'] / 2, Z_FOOT - 1, Z_PL + 1)).cut(cyl(x, y, 5.05, 6.6, Z_PL + 1))   # 12-15 night: c-bore floor 7.0 -> 6.6: M4x6 tip dz 0.6 (0.36 clear of the bar top at +0.24 length), 2.6 engaged in the .125 foot (was 2.2). 12-15 X1: c-bore d10.1 (ISO 7380-2 dc 9.4 + 0.7, printed) to dz 7.0 (was d9.5 / 6.5): M4x6 tip dz 1.0 (bar top 0; was 0.5, could bottom with +0.24 length tol), 2.2 engaged in the .125 foot; head top dz 9.2 < LP top 10. Note: c-bore wall to the LP +x edge (x 300) is 0.95
    for x, y in M3_TOWER:
        p = p.cut(cyl(x, y, M3_PILOT / 2, Z_PL - 5.5, Z_PL + 1))      # #m3Self pilot (Onshape studio value 2.8) 5.5 deep + 118 deg tip in Onshape (12-15 night; 6 left a 0.07 skin) (M3x10: 4.9 engaged)
    return p

def tower():
    x0, x1 = SHOULDER['x']; y0, y1 = SHOULDER['y']
    t = box(x0, x1, y0, y1, Z_PL, Z_SH).edges('|Z').fillet(SHOULDER['r'])
    t = t.union(box(NECK['x'][0], NECK['x'][1], NECK['y'][0], NECK['y'][1], Z_SH - 0.5, Z_TI1).edges('|Z').fillet(NECK['r']))
    t = t.cut(cyl(H0[0], H0[1], POCKET['r'], *POCKET['z'])).cut(bore(Z_PL - 1, Z_TI1 + 1))
    t = edge_round(t, Z_TI1)
    for x, y in M3_TOWER:
        t = t.cut(cyl(x, y, M3_CLEAR / 2, Z_PL - 1, Z_SH + 1)).cut(cyl(x, y, M3_CB['r'], Z_SH - M3_CB['depth'], Z_SH + 1))
    tx = TIE_X                                                                           # tie slot pair at the H0 exit (+x side), tunnel under the cap skin
    t = t.cut(box(tx - 1.75, tx + 1.75, BC_Y - 5.5, BC_Y - 3.5, Z_TI1 - 3.5, Z_TI1 + 1)).cut(box(tx - 1.75, tx + 1.75, BC_Y + 3.5, BC_Y + 5.5, Z_TI1 - 3.5, Z_TI1 + 1))
    t = t.cut(box(tx - 1.75, tx + 1.75, BC_Y - 5.5, BC_Y + 5.5, Z_TI1 - 3.5, Z_TI1 - 1.5))   # 12-15 REVIEW_lp_port S3: tunnel dz 17..19 (floor over the pocket 0.7 -> 1.2; cap skin 1.5)
    return t

def tower_halves():
    t = tower()
    a = t.intersect(box(BC_X - 60, BC_X - 0.15, 0, 200, -10, 40)); b = t.intersect(box(BC_X + 0.15, BC_X + 60, 0, 200, -10, 40))
    return a, b

def ti_cutout():
    return obround(CUT['cx'], CUT['cy'], CUT['L'], CUT['W'], 0, 40)

if __name__ == '__main__':
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    def dist(a, b):
        d = BRepExtrema_DistShapeShape(a.val().wrapped, b.val().wrapped); d.Perform(); return round(d.Value(), 2)
    def ovl(a, b):
        try: return round(a.val().intersect(b.val()).Volume(), 3)
        except Exception as e: return f'ERR {e}'[:60]
    lp = lead_plate(); ba, bb = tower_halves(); tw = ba.union(bb)
    col = S.h0_collar(); dy = BC_Y - G.ARM_MODULE['g0']['xy'][1]; dx = H0[0] - (G.ARM_MODULE['g0']['xy'][0] + OFF_X)
    collar = col['a'].union(col['b']).intersect(box(0, 500, 0, 200, -50, 50)).translate((dx, dy, 0))
    kit = S.camera_kit()
    res = dict(bushing_centre=[BC_X, BC_Y], H0_axis=list(H0), U0_axis=None, axis='+z (vertical)', bore=dict(H0_d=H0_D, shape='round', edges_R=1.0),
               exit_dz=Z_TI1, tie=dict(x=TIE_X, y=BC_Y, dz=Z_TI1, note='tie slot pair through the neck cap at the H0 exit (+x side), axial tie on H0'),
               tower=dict(shoulder=SHOULDER, shoulder_dz=[Z_PL, Z_SH], neck=NECK, neck_dz=[Z_SH, Z_TI1], M3=M3_TOWER, M3_screw='M3x10 ISO 7380-1 (NOT -2: flange dc 6.5-6.9 > c-bore 6.4)'),
               ti_cutout=CUT, collar_z=list(G.ARM_MODULE['collar']['z']), vols={}, overlaps={}, dists={})
    for nm, w in (('LP', lp), ('BHa', ba), ('BHb', bb)): res['vols'][nm] = round(w.val().Volume(), 1); res[nm + '_valid'] = w.val().isValid(); res[nm + '_solids'] = len(w.solids().vals())
    f = G.MAST['foot']
    m8 = cyl(f['m8'][0], f['m8'][1], 8.0, G.MAST['t'], G.MAST['t'] + 1.6).union(cyl(f['m8'][0], f['m8'][1], 6.5, G.MAST['t'] + 1.6, G.MAST['t'] + 9.6))
    bar = box(259.0, 299.0, 0.0, 320.0, -40.0, 0.0)
    others = {'collar': collar, 'M8_head_washer': m8, 'crossbar': bar}
    for k, w in kit.items():
        try: others['KIT_' + k] = w if hasattr(w, 'val') else cq.Workplane().add(w)
        except Exception: pass
    for nm, w in (('LP', lp), ('BHa', ba), ('BHb', bb)):
        for on, ow in others.items():
            v = ovl(w, ow)
            if not isinstance(v, float) or v > 0.01: res['overlaps'][f'{nm} x {on}'] = v
    res['overlaps']['LP x BHa'] = ovl(lp, ba); res['overlaps']['LP x BHb'] = ovl(lp, bb); res['overlaps']['BHa x BHb'] = ovl(ba, bb)
    for on in ('collar', 'M8_head_washer'): res['dists'][f'tower to {on}'] = dist(tw, others[on]); res['dists'][f'LP to {on}'] = dist(lp, others[on])
    for k in kit:
        if 'KIT_' + k in others:
            try: res['dists'][f'tower to KIT_{k}'] = dist(tw, others['KIT_' + k])
            except Exception as e: res['dists'][f'tower to KIT_{k}'] = f'ERR {e}'[:50]
    # H0 sleeve envelope (max d7.96) on the new riser axis, crossbar top .. TI top: clear of the bar front face / mast web
    h0env = cyl(H0[0], H0[1], 7.96 / 2, -12.0, Z_TI1)
    res['dists']['H0 envelope to crossbar'] = dist(h0env, bar)
    for k in kit:
        if 'KIT_' + k in others:
            try: res['dists'][f'H0 envelope to KIT_{k}'] = dist(h0env, others['KIT_' + k])
            except Exception: pass
    # lift (frozen, co-moving): mesh vertices inside the new parts and inside the riser envelope
    import scene2 as SC
    LP_, LT_, LMOV_, LBAR_ = SC.lift(); P = LP_ - [0, 0, LBAR_]; V = P[np.unique(LT_[LMOV_])]
    m = (V[:, 0] > 220) & (V[:, 0] < 305) & (V[:, 1] > 25) & (V[:, 1] < 75) & (V[:, 2] > -15) & (V[:, 2] < 22)
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.gp import gp_Pnt
    from OCP.TopAbs import TopAbs_IN
    n_in = {}
    for nm, w in (('LP', lp), ('BHa', ba), ('BHb', bb), ('H0_envelope', h0env)):
        n_in[nm] = int(sum(BRepClass3d_SolidClassifier(w.val().wrapped, gp_Pnt(*map(float, q)), 1e-3).State() == TopAbs_IN for q in V[m]))
    res['lift_vertices_inside'] = n_in; res['lift_vertices_tested'] = int(m.sum())
    # TI: new deck = T_inner - cut-out (the old G0 d22.2 hole lies inside the cut-out)
    ti = S.T_inner(); cut = ti_cutout(); mo = S.mast_opening(0, 40)
    ti_new = ti.cut(cut).cut(S.mirror(cut))
    res['dists']['TI web: cut-out to mast opening'] = dist(cut.intersect(box(200, 320, 0, 120, Z_TI0, Z_TI1)), mo.intersect(box(200, 320, 0, 120, Z_TI0, Z_TI1)))
    res['dists']['TI to tower (neck gap)'] = dist(ti_new.intersect(box(200, 320, 0, 120, -10, 40)), tw)
    res['overlaps']['TI x tower'] = ovl(ti_new, tw)
    res['dists']['tower to M8 axis (plan)'] = round(min(np.hypot(x - M8[0], y - M8[1]) for x, y in [(SHOULDER['x'][1] - SHOULDER['r'] + SHOULDER['r'] * np.cos(a), SHOULDER['y'][0] + SHOULDER['r'] + (SHOULDER['y'][1] - SHOULDER['y'][0] - 2 * SHOULDER['r']) * f + 0 * a) for a in [0.0] for f in np.linspace(0, 1, 50)]), 2)
    res['dists']['TI underside to shoulder top'] = round(Z_TI0 - Z_SH, 2)
    old_g0 = cyl(G.ARM_MODULE['g0']['xy'][0], G.ARM_MODULE['g0']['xy'][1], G.ARM_MODULE['g0']['d'] / 2, Z_TI0, Z_TI1)
    res['old G0 hole outside cut-out mm3'] = round(old_g0.cut(cut).val().Volume(), 3) if old_g0.cut(cut).solids().size() else 0.0
    pl = box(CUT['cx'] - PLUG_SEC[0] / 2, CUT['cx'] + PLUG_SEC[0] / 2, CUT['cy'] - PLUG_SEC[1] / 2, CUT['cy'] + PLUG_SEC[1] / 2, Z_TI0, Z_TI1)
    res['AT06 12-way section 31.3 x 22 outside cut-out mm3'] = round(pl.cut(cut).val().Volume(), 3) if pl.cut(cut).solids().size() else 0.0
    res['finger_room_neck_to_cutout_edge'] = dict(inboard=round(NECK['y'][0] - (CUT['cy'] - CUT['W'] / 2), 2), outboard=round(CUT['cy'] + CUT['W'] / 2 - NECK['y'][1], 2))
    a = cq.Assembly()
    for nm, w in (('LP', lp), ('BHa', ba), ('BHb', bb)):
        a.add(w, name=nm + '_L'); a.add(S.mirror(w), name=nm + '_R')
    a.save(os.path.join(OUT, 'lead_plate.step'))
    json.dump(res, open(os.path.join(OUT, 'lead_plate.json'), 'w'), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str)); print('LEAD_PLATE DONE')
