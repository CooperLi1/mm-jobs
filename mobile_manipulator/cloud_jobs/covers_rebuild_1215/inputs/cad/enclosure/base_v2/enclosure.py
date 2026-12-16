"""Base enclosure v2, CadQuery model (numbers: enc_params.E). One colour, one-piece look: the band rolls over the top edge (R 26) into a flat
top strip that is flush with the deck, with a 2 mm shadow line to the deck edge; the deck rests on a shelf under that line.
Band = 2 halves (L / R) that slide on sideways (y) with a stepped joint front (in the dip) and rear (lintel over the rear panel).
parts() -> list of dict(name, shape, mat, key, ex). hardware() -> standoffs + screws. Materials: TPU foaming TPU; SHEET 3 mm cast acrylic."""
import os, math, numpy as np, cadquery as cq
import enc_params as EP
E, MP = EP.E, EP.MP
PT, PB, t = EP.PT, EP.PB, E['t']; AI, BI, CI, RI = EP.A_IN, EP.B_IN, EP.C_IN, E['r_in']; S2 = math.sqrt(2)
ZT, ZC0, ZC1, HEM = E['top_z'], E['cover_bot'], E['cover_top'], E['hem_z']
R = E['roll_R']; ZR = ZT - R                                   # roll starts at z ZR (wall top)
O_FL = t - R; O_GAP = O_FL - E['flange_w']; O_DECK = O_GAP - E['deck_gap']; O_SHELF = O_GAP - E['shelf_w']   # offsets from the band inner face
STUDS = EP.studs()

def box(x0, x1, y0, y1, z0, z1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def octs(off, z0, z1, da=0.0, db=0.0):
    """Rounded octagon solid = band inner face offset by `off` (da / db: extra on the front-rear / side faces only)."""
    a, b = AI + off + da, BI + off + db; c = a + b - (E['diag_in'] + off + max(da, db)) * S2; r = max(RI + off, 2.0)
    return cq.Workplane('XY', origin=(0, 0, z0)).polyline(EP.octagon(a, b, c)).close().extrude(z1 - z0).edges('|Z').fillet(r)
def cyl(x, y, z0, z1, d): return cq.Workplane('XY', origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)
def mir(wp, sy): return wp.mirror('XZ') if sy < 0 else wp
def outline(off, z):
    a, b = AI + off, BI + off; c = a + b - (E['diag_in'] + off) * S2
    return rounded_wire(EP.octagon(a, b, c), max(RI + off, 2.0), z)
def rounded_wire(pts, r, z):
    """closed polygon with every corner a TRUE arc of radius r (lines + arcs: smooth lofts, no facets; was an 8-segment polyline)."""
    P = [np.array(p, float) for p in pts]; N = len(P); arcs = []
    for i in range(N):
        p0, p1, p2 = P[i - 1], P[i], P[(i + 1) % N]
        u, v = (p0 - p1) / np.linalg.norm(p0 - p1), (p2 - p1) / np.linalg.norm(p2 - p1)
        ang = math.acos(max(-1, min(1, float(u @ v)))); d = r / math.tan(ang / 2)
        a_, b_ = p1 + u * d, p1 + v * d; bis = (u + v) / np.linalg.norm(u + v); c_ = p1 + bis * (r / math.sin(ang / 2)); m_ = c_ - bis * r
        arcs.append((a_, m_, b_))
    V = lambda q: cq.Vector(float(q[0]), float(q[1]), z); e = []
    for i in range(N):
        a_, m_, b_ = arcs[i]; e.append(cq.Edge.makeThreePointArc(V(a_), V(m_), V(b_)))
        e.append(cq.Edge.makeLine(V(b_), V(arcs[(i + 1) % N][0])))
    return cq.Wire.assembleEdges(e)
def dome(r, n=9):
    """filled solid under the rolled surface of radius r (centre at offset t - R, height ZR): offset t-R + r cos(th), z ZR + r sin(th).
    2026-11-30: EXACT (octagon prism, top edge filleted r -> cylinders + tori) instead of the 9-section ruled loft, whose 11 deg facet kinks
    refused every fillet along the roll (dip mouth). Starts 1 mm below ZR (always unioned / cut with the wall prisms there)."""
    try:
        w = octs(O_FL + r, ZR - 1.0, ZR + r).edges('>Z').fillet(r)
        if w.val().isValid(): return w
    except Exception: pass
    th = np.linspace(0, math.pi / 2, n)                          # fallback: the old ruled loft
    return cq.Workplane(obj=cq.Solid.makeLoft([outline(O_FL + r * math.cos(a), ZR + r * math.sin(a)) for a in th], True))
FLATS = box(380, 420, -105, 105, 0, 400).union(box(-185, 185, 300, 340, 0, 400)).union(box(-185, 185, -340, -300, 0, 400))   # plate-edge hooks: front |y| <= 105, sides |x| <= 185 (clear of the corner bearing brackets, x 193+ / y 113+); none at the rear (panel foot)

def band_full():
    ring = lambda d, z0, z1: octs(0, z0, z1).cut(octs(-d, z0 - 1, z1 + 1))
    wall = octs(t, HEM, ZR + 0.01).cut(octs(0, HEM - 1, ZR + 1))
    roll = dome(R).cut(dome(R - t)).cut(octs(O_GAP, ZT - 3.0, ZT + 1))        # shell + top strip (offsets O_FL .. O_GAP)
    shelf = octs(-11.0, ZC0 - 3.0, ZC0).cut(octs(O_SHELF, ZC0 - 4, ZC0 + 1))   # deck rests on it, 3 below the top = under the shadow line
    r = E['rib']
    top_hook = ring(r, PT + 0.3, PT + 5.0).intersect(FLATS)
    und = box(380, 420, -92, 92, 0, 400).union(box(-420, -380, -92, 92, 0, 400)).union(box(-130, 130, 300, 340, 0, 400)).union(box(-130, 130, -340, -300, 0, 400))
    bot_hook = ring(r, PB - 5.0, PB - 0.3).intersect(und)
    side = max(0.0, E['side_half'] - (BI + t))
    bead = octs(t, E['bead_z'][0], E['bead_z'][1], da=E['bead'], db=side)          # FULL solid, edges rounded, THEN hollowed (a 0.5 ring won't fillet)
    try: bead = bead.edges('not |Z').edges('>X or <X').chamfer(2.0)
    except Exception: pass
    bead = soft_try(bead, lambda w: w.edges('not |Z'), (2.0, 1.5, 1.0), 'bead edges (pre-union)').cut(octs(0.0, 0, 400))
    # 45 deg web from the wall to the shelf's inner edge: closes the roll cavity so the band prints upright with NO supports (roll, strip and shelf
    # sit on it) and stiffens the top edge. Vertical thickness 4.25 = 3.0 normal.
    zw1 = ZC0 - 3.0; zw0 = zw1 + O_SHELF; tv = 3.0 * S2
    def cone(dz): return cq.Workplane(obj=cq.Solid.makeLoft([outline(0.0, zw0 - dz), outline(O_SHELF, zw1 - dz)], True))
    web = cone(0.0).union(octs(0, zw0 - tv, zw0 + 0.01)).cut(cone(tv))          # + the wedge at the wall (cone(0)'s cap clipped it to a knife edge)
    web = web.cut(octs(O_SHELF + 0.01, zw0 - 20, zw1 + 5)).translate((0, 0, 0.05))   # lifted 0.05: overlaps the shelf (was a 0.01 gap) -> one manifold solid
    b = wall.union(roll).union(shelf).union(top_hook).union(bot_hook).union(bead).union(web)
    # (v2 final) no tambour ribs: fewer small steps and slivers; wires tie to the 45 deg web and the plate hooks
    for x, y, role, _ in STUDS:
        if 'shelf' in role: b = b.cut(cyl(x, y, ZC0 - 10, ZC0 + 1, EP.SLEEVE['hole']))      # PETG compression sleeve seat (TPU out of the clamp)
        if 'shelf' in role and 'seamlock' not in role: b = b.cut(cyl(x, y, 200, ZC0 - 3.0, 18.0))   # web clear of the coupling nut
        if 'seamlock' in role:                               # slot for the SL1 nut block (from inside, under the shelf, across the tongue joint)
            (sx0, sx1), (sy0, sy1), (sz0, _) = EP.SEAM_LOCK['slot']; b = b.cut(box(sx0, sx1, sy0, sy1, sz0, ZC0 - 3.0))
    # front dip (well mouth), REWORKED 2026-11-30 (Onshape covers agent: the cap section's corner arc came out 0.41 mm and the cheeks / corner fills
    # were 2.55 mm fins with 0.05 / 0.14 slivers, so no R1.5 would take). Now: U opening, flat |y| <= dip_hy at dip_z, R4 corners, vertical sides
    # at |y| = well_hy 179 = the column_v2 D1 inner wall face; one mouth block per side closes the window between the D1 wall end and the band
    # (sightline), flush with the U sides; the proud rim is a uniform 10 mm U frame with R14 / R4 corners.
    hyw = E['well_hy']; rdp = hyw - E['dip_hy']
    def u_solid(hw, z0, z1, r, x0=330.0, x1=470.0):
        w = cq.Workplane('YZ', origin=(x0, 0, 0)).polyline([(-hw, z1), (-hw, z0), (hw, z0), (hw, z1)]).close().extrude(x1 - x0)
        return soft_try(w, lambda w_: w_.edges('|X').edges(cq.selectors.BoxSelector((x0 - 1, -hw - 1, z0 - 1), (x1 + 1, hw + 1, z0 + 1))), (r,), 'U corners r%g (pre-boolean)' % r)
    ucut = u_solid(hyw, E['dip_z'], ZT + 30, rdp)
    b = b.cut(ucut)
    hyd = E['dock_hy'] + 0.05; xw = E['pocket_wall_x1']
    dk = box(330, xw + 0.05, -hyd, hyd, 95, 400).union(box(330, AI - 0.5, -hyd, hyd, 95, E['dip_z'] + 3.0))   # D1 pocket outline + 0.05 (walls to x 391 above the rim)
    d1o = box(-142.55, 398.55, -181.55, 181.55, 0, 400).edges('|Z').fillet(16.55)      # column_v2 D1 outline + 0.05 (front corners outer r 16.5)
    mreg = box(382.0, AI + 0.5, -186.0, 186.0, E['dip_z'] - 7.0, ZT).cut(d1o).cut(ucut)  # mouth region: D1 corner arc .. band, |y| >= 179 above the rim
    b = b.cut(dk.cut(mreg))                    # the band shell is NOT cut inside the mouth region (one unbroken roll / strip surface, no seams)
    fill = mreg.intersect(octs(t - 1.5, -20, ZR + 0.01).union(dome(R - 1.5)))           # solid fill of the cavity there, ending inside the 3 mm shell
    b = b.union(fill)
    # under-lip below the dock's front floor edge (x 398.5, z 219.5): closes the 1 mm slot between dock and band at the dip (sightline)
    hy2 = hyd
    b = b.union(box(395.5, AI + 0.5, -hy2, hy2, E['dip_z'] - 7.0, E['dip_z'] - 2.5).cut(dk.intersect(box(330, 500, -500, 500, E['dip_z'] - 2.5, 400))))
    capf = u_solid(hyw + 10.0, E['dip_z'] - 10.0, ZR, rdp + 10.0).cut(ucut)            # uniform 10 mm U frame round the dip, up to the roll start
    capf = capf.intersect(octs(t + 4.0, 0, 400).cut(octs(t, -1, 401)))                   # only the 4 mm proud part (back face on the wall face)
    capf = soft_try(capf, lambda w: w.edges(cq.selectors.BoxSelector((AI + t + 0.2, -300, 150), (AI + t + 5, 300, 400))), (1.5, 1.0), 'dip cap rims (pre-union)')
    b = b.union(capf)   # soft dip rim: 4 proud OUTWARD only (keel clearance inside)
    # rear: opening for the rear panel below the lintel; band ends overlap the panel edges
    b = b.cut(soft_try(box(-470, -360, -E['rear_hy'], E['rear_hy'], -10, E['lintel_z']), lambda w: w.edges('|X').edges('>Z'), (4.0, 2.0), 'rear opening top corners (pre-cut)'))
    for sy in (1, -1):   # band-end returns: close the 2.5 mm slot between the band and the panel face at the panel's side edges (sightline)
        b = b.union(box(-AI - 0.5, -397.5, min(sy * E['rear_hy'], sy * (E['rear_hy'] + 6.0)), max(sy * E['rear_hy'], sy * (E['rear_hy'] + 6.0)), PT + 0.3, E['lintel_z']))
        b = b.union(box(-AI - 0.5, -390.0, min(sy * 102.0, sy * 104.0), max(sy * 102.0, sy * 104.0), PT + 0.3, E['lintel_z']))   # L-leg beside the panel's side edge (0.4 off it)
    # deliberate shadow grooves (2 wide x 1 deep) on all 4 visible seams: sides x +-150, front + rear centre y 0
    gw, gd = E['seam_groove']; xs = E['side_joint']
    skin_in = octs(t - gd, -20, ZR + 0.01).union(dome(R - gd)) if gw > 0 else None
    for g in (() if gw <= 0 else (box(xs - gw / 2, xs + gw / 2, -500, 500, -10, ZT + 1), box(-xs - gw / 2, -xs + gw / 2, -500, 500, -10, ZT + 1),
              box(-500, -300, -gw / 2, gw / 2, -10, ZT + 1), box(300, 500, -gw / 2, gw / 2, -10, ZT + 1))):
        b = b.cut(g.cut(skin_in))
    V = EP.VENTS
    for f_ in EP.VENT_FIELDS:                                  # vents (electrical item 5, 2026-11-29): through the wall (and the web above z 237)
        z0, z1 = f_['z']
        for xc in EP.vent_slots(f_):
            b = b.cut(cq.Workplane('XZ', origin=(0, f_['side'] * 300.0, 0)).center(xc, (z0 + z1) / 2).slot2D(z1 - z0, V['w'], 90).extrude(40.0, both=True))
    for w_ in dock_windows(): b = b.cut(w_)                   # dock rev 1.2: windows where the metal guide-shoe stacks pass through the skin
    for h_ in self_plug_holes(): b = b.cut(h_)                # 2026-12-03 self-plug inlet: 3 plain holes in the BF-L chamfer wall (EP.SELF_PLUG)
    n = EP.BATP_NOTCH                                         # BAT+ drop through the rear shelf + web (inside the dome footprint)
    b = b.cut(box(n['x'][0], n['x'][1], n['y'][0], n['y'][1], n['z'][0], ZC0 + 1.0))
    try: b.val().exportBrep(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache', 'band_raw.brep'))   # pre-smoothing band (fillet experiments)
    except Exception: pass
    b = smooth(b)
    tr = EP.DOME_LT50['trim']                                  # 2026-12-05 LT50 dome: band rear above the roll start is replaced by the dome
    b = b.cut(box(-500, tr['x1'], -tr['hy'], tr['hy'], tr['z0'], ZT + 10))
    # end caps (3 mm) on the cut roll at |y| 192.5: the hollow roll section above the web would otherwise be open into the dome cavity (sightline, plugged run 2026-12-05)
    env = octs(t, zw0, ZR + 0.01).union(dome(R)).cut(cone(0.0)).cut(octs(O_SHELF, zw0 - 5, ZT + 5))
    for sy in (1, -1):
        b = b.union(env.intersect(box(-500, tr['x1'], min(sy * tr['hy'], sy * (tr['hy'] + 3.0)), max(sy * tr['hy'], sy * (tr['hy'] + 3.0)), zw0, ZT + 1)))
    # 2026-12-05 main ruling (base covers tier 3): the cap corner ran under the TC1 wing plate (106.093 mm3 per side, x -363.3..-351, |y| 192.5..195.5,
    # z 288.95..291.95; encl/ovl_wing_br.py). Notch the PRINTED cap only (wing unchanged): 0.5 static clearance to the wing outline
    # (wing rear edge x >= -363.286 there, wing bottom z 288.95): no BR material in x -363.786 .. -350.5, |y| 192.0 .. 196.0, z >= 288.45.
    for sy in (1, -1):
        b = b.cut(box(-363.786, -350.5, min(sy * 192.0, sy * 196.0), max(sy * 192.0, sy * 196.0), 288.45, ZT + 10))
    for x_, y_, role_, _ in STUDS:                             # round 8b E1: BM-L slides off in +y past the shelf-stud couplings (d14.4, top ZC0 - 3):
        if 'shelf' in role_ and 'seamlock' not in role_ and y_ > 0:   # the inner lip under the shelf gets a straight notch (x +-7.7) instead of the round one
            n_ = EP.BML_SLIDE_NOTCH; b = b.cut(box(x_ - n_['hw'], x_ + n_['hw'], y_ + n_['y'][0], y_ + n_['y'][1], n_['z0'], ZC0 - 3.0))
    return b

def dock_shoes():
    """electrical dock rev 1.2 guide-shoe stacks (read only, robot frame): list of solids (all layers, both sides; screws dropped)."""
    import os
    out = []
    if not EP.DOCK_SHOES['on']: return out
    for f in EP.DOCK_SHOES['steps']:
        if not os.path.exists(f): continue
        for s_ in cq.importers.importStep(f).val().Solids():
            b_ = s_.BoundingBox()
            if b_.xlen > 60: out.append(s_)                      # layers only (screws are short)
    return out
def dock_windows():
    """dock rev 1.2 band windows (electrical MECHANICAL_REQUESTS item 7): the +y SHADOW of each stack, z 56.3 ... 102.25, x -331.5 ... +30.5,
    cut straight through the band for every |y| >= 150 (so the band half slides on in y past the bolted stack)."""
    D_ = EP.DOCK_SHOES; (x0, x1), (z0, z1), ys = D_['win_x'], D_['z'], D_['shadow_y']
    return [box(x0, x1, ys, 500, z0, z1), box(x0, x1, -500, -ys, z0, z1)] if D_['on'] else []

def self_plug_holes():
    """2026-12-03 self-plug charge inlet (BF-L 45 deg chamfer, outer face s 426): plain cylinders normal to the face, cut over s 418 .. 432 only."""
    import math
    S_ = getattr(EP, 'SELF_PLUG', None)
    if not S_ or not S_['on']: return []
    n = cq.Vector(*S_['n']).normalized(); out = []
    for _, c, d in S_['holes']:
        c = cq.Vector(*c); s0 = (c.x + c.y) / math.sqrt(2); p0 = c + n * (S_['s_cut'][0] - s0)
        out.append(cq.Workplane('XY').add(cq.Solid.makeCylinder(d / 2, S_['s_cut'][1] - S_['s_cut'][0], p0, n)))
    return out

def soft_try(w, sel, rs, name):
    """fillet the edges sel(w) of a SIMPLE solid (before it is joined / cut), first radius that works; logged in SMOOTH_LOG."""
    for r in rs:
        try:
            nw = sel(w).fillet(r)
            if nw.val().isValid(): SMOOTH_LOG.append((name, r, 'ok')); return nw
        except Exception: pass
    SMOOTH_LOG.append((name, 0, 'failed')); return w
def smooth(b):
    """generous edge rounds on every visible / print-critical edge group; each group is tried separately (OCC fillets can fail on
    the joined solid) and the result is logged in SMOOTH_LOG."""
    BS = cq.selectors.BoxSelector
    # (internal web / plate-hook edges and the post-boolean dip / rear groups never fillet on the joined solid: the visible ones are now
    #  rounded on the simple tool solids before the booleans - see soft_try() in band_full)
    def mouth_edges(sy):          # the dip opening edge over the roll: strip end + strip top + roll at the D1 cut / D1 corner arc / U side, R1.5
        def f(w):                 # (not the x 382 tangent seam, not the hidden web / shelf edges facing the D1 wall, not the cap end)
            y0, y1 = (178.9, 181.7) if sy > 0 else (-181.7, -178.9); out = []
            for e in w.edges(BS((369, y0, ZR - 2), (403.6, y1, ZT + 0.1))).vals():
                bb = e.BoundingBox(); g = e.geomType()
                if e.Length() < 0.01 or (g == 'LINE' and abs(e.Center().x - 382.0) < 0.1): continue
                if g == 'LINE' and abs(e.Center().x - 370.6) < 0.5: out.append(e); continue          # strip end (shadow-line face), vertical
                if bb.zmin > 287.5 and not (g == 'LINE' and bb.zlen > 1): out.append(e); continue  # strip top / roll at the dk plane / arc
                if g == 'BSPLINE' and e.Length() > 20: out.append(e)                               # U side into the roll
            return out
        return f
    groups = [('dip mouth opening edge (L)', mouth_edges(1), 1.5),
              ('dip mouth opening edge (R)', mouth_edges(-1), 1.5),
              ('hem (wall bottom)', BS((-500, -500, HEM - 0.5), (500, 500, HEM + 0.5)), 0.8),
              *[(f'vents {f_["name"]}, outer rims', BS((f_['x'][0] - 5, 321.3 if f_['side'] > 0 else -324, f_['z'][0] - 5), (f_['x'][1] + 5, 324 if f_['side'] > 0 else -321.3, f_['z'][1] + 3)), 1.0)
                for f_ in EP.VENT_FIELDS],   # 2026-12-02 (porter): rim groups generated from VENT_FIELDS (the hand-made boxes still followed the old slot positions)
              ('dock window L, outer rims', BS((-333, 321.3, 56), (32, 324, 103)), 1.0),
              ('dock window R, outer rims', BS((-333, -324, 56), (32, -321.3, 103)), 1.0),
              ('BAT+ notch', BS((-367, -98, 215), (-338, -55, ZC0 + 2)), 1.0)]
    import time as _t
    for name, sel, r0 in groups:
        t0_ = _t.time(); print('smooth group', name, flush=True)
        for r in (r0, 0.8, 0.5):
            if r > r0: continue
            try:
                nb = cq.Workplane(obj=b.val().fillet(r, sel(b))) if callable(sel) else b.edges(sel).fillet(r)
                if nb.val().isValid(): b = nb; SMOOTH_LOG.append((name, r, 'ok')); break
            except Exception: pass
        else: SMOOTH_LOG.append((name, 0, 'failed -> sharp'))
    return b
SMOOTH_LOG = []

def skin_split(b):
    """outer 1.5 mm skin (wall, bead, roll, top strip, dip cap) vs the inner body (hooks, web, shelf, cheeks, under-lip, returns)."""
    inner_env = octs(t - 1.5, -20, ZR + 0.01).union(dome(R - 1.5))
    return b.cut(inner_env), b.intersect(inner_env)
def segments(b):
    """6 band segments (each fits the H2S bed). Every seam is ONE plane on the visible skin (side x +-150, centre y 0, in a 2 x 1 mm
    shadow groove) with a 5 mm tongue of the inner body behind it (step-lapped: no sightline, no visible jog). The corner pieces carry
    the tongues at the side seams, so the side middles slide on last / off first; the left pieces carry them at the centre seams."""
    sk, inn = skin_split(b); g = 0.25; xs = E['side_joint']; st = E['joint_step']
    def piece(rs, ri): return sk.intersect(rs).union(inn.intersect(ri))
    out = []
    for name, sy in (('L', 1), ('R', -1)):
        Y = (lambda lo: box(-500, 500, lo, 500, -10, 400)) if sy > 0 else (lambda hi: box(-500, 500, -500, hi, -10, 400))
        ys, yi = (Y(g), Y(-st + g)) if sy > 0 else (Y(-g), Y(-st - g))           # L: skin y >= 0, tongue to y -5; R: skin y <= 0, body y <= -5
        F = piece(ys.intersect(box(xs + g, 500, -500, 500, -10, 400)), yi.intersect(box(xs - st + g, 500, -500, 500, -10, 400)))
        M = piece(ys.intersect(box(-xs + g, xs - g, -500, 500, -10, 400)), yi.intersect(box(-xs + st + g, xs - st - g, -500, 500, -10, 400)))
        Rr = piece(ys.intersect(box(-500, -xs - g, -500, 500, -10, 400)), yi.intersect(box(-500, -xs + st - g, -500, 500, -10, 400)))
        out += [(f'BF-{name} band front corner', F), (f'BM-{name} band side middle', M), (f'BR-{name} band rear corner', Rr)]
    return out

def deck(z0=ZC0, z1=ZC1): return octs(O_DECK, z0, z1)
def soft(w, r=2.0):
    for rr in (r, 1.0, 0.5):
        try:
            out = w.edges('|Z').fillet(rr)
            if out.val().isValid() and len(out.val().Solids()) == 1: return out   # 2026-12-02: R2 on the wing returned an INVALID solid without raising
        except Exception: pass
    return w
def opening_w(z0, z1):
    """wing well cut-out: opening() with the rear corners rounded R14 about the column_v2 D1 rear corner centre (-126, +-165) (D1 outer r16.5 -> 2.5 lap)."""
    r = EP.WING_OPEN_R; x0 = E['well_x0']; hy = E['well_hy']
    return box(x0, 500, -hy, hy, z0, z1).edges('|Z').edges('<X').fillet(r)
def opening(z0, z1):
    """FINAL deck well: |y| <= 179, x >= -140 to the front (carriage_v2 tall collar dives into column_v2's D1 dock at the bottom stop)."""
    return box(E['well_x0'], 500, -E['well_hy'], E['well_hy'], z0, z1)
D = EP.DOME
HEAD_Z = ZC0 + EP.WING_T                                     # wing top = bearing face of every deck screw head (5052 .125 wings)
def wing(sy=1):
    """deck wing (3 mm white acrylic, same DXF flipped): band strip edge to the well (|y| 179 + shadow) and, behind the well, in to the dome
    (|y| DOME_JOINT 170, 2 mm shadow line to the dome toe at 168). The rear lid is gone: the dome takes its place."""
    a, c, gp = ZC0 - 1, ZC1 + 1, E['dome_gap']   # 2026-12-02: 0.3 (was the 2 mm shadow)
    L = EP.DOME_LT50      # 2026-12-05 LT50 dome: the dome stands ON the wing (x > -351.5); opening = dome inner plan (wide |y| < 187, nose |y| < 150), and
    #                       the whole dome plan + 0.5 behind x -351 (the dome drops to the band wall there). D1 corner void: well corners R14 (JB tab deleted)
    w = deck(ZC0, HEAD_Z).cut(opening_w(a, c)).cut(box(-500, L['xi'][1], -500, L['hyi'], a, c)).cut(loft([rrw(L['nose_x0'] + 10, L['nose_xi1'], L['nose_hyi'], D['R'] - D['t'], a), rrw(L['nose_x0'] + 10, L['nose_xi1'], L['nose_hyi'], D['R'] - D['t'], c)], True))   # round 6: nose opening = the nose INNER plan (R23.6 corners); a box left a 1.7 slot under the rounded nose corners
    w = w.cut(box(-500, L['trim']['x1'], -500, L['trim']['hy'], a, c)).cut(box(-500, 500, -500, 0, a, c))
    P_ = L['pad']; g_ = P_['wing_gap']
    if P_.get('mode') != 'r8': w = w.cut(box(P_['x'][0] - g_, P_['x'][1] + g_, P_['y'][0] - g_, P_['y'][1] + g_, a, c))   # round 8: pad ON the wing again (no cut-out)   # round 4: pad in the wing plane   # 2026-12-02 (porter): stop at the well edge x -140 (gap 0.3 left a 0.7 x 168.3 sliver)
    w = w.cut(box(AI + O_SHELF, 500, -500, E['dock_hy'] + E['dome_gap'], a, c))          # front-inner corner tucked inside the band strip (over the shelf)
    w = mir(soft(w), sy)
    for x, y, role, _ in STUDS:                                 # holes at the real positions (the L / R stud sets differ since 2026-11-29)
        if y * sy > 0 and 'wing' in role: w = w.cut(cyl(x, y, a, c, E['screw_hole']))
    if P_.get('mode') == 'r8':                                  # round 8: M4 tap for the dome pad screw (SCS pre-tap)
        mx, my = P_['m4']['xy']; w = w.cut(cyl(mx, sy * my, a, c, P_['m4']['tap']))
    return w

def seam_lock_block():
    """SL1 seam-lock nut block (white PETG print, 24 x 20 x 14.9): captive M8 plain nut DIN 934 (2026-12-02, was DIN 985 nyloc) in a side groove open to +y, bore 8.5 through
    top and bottom; slides (+y) into the band slot under the shelf at the L front side seam; the M8 x 20 from above pulls it up to the shelf."""
    L = EP.SEAM_LOCK; (x0, x1), (y0, y1), (z0, z1) = L['block']; (cx, cy), n = L['xy'], L['nut']
    b = box(x0, x1, y0, y1, z0, z1).edges('|Y').fillet(1.0)
    b = b.cut(cyl(cx, cy, z0 - 1, z1 + 1, n['bore']))
    hexw = cq.Workplane('XY', origin=(cx, cy, n['z'][0])).polygon(6, n['af'] / math.cos(math.pi / 6) + 0.2).extrude(n['z'][1] - n['z'][0])
    return b.cut(hexw).cut(box(cx - n['groove'] / 2, cx + n['groove'] / 2, cy, y1 + 1, n['z'][0], n['z'][1]))

def rrw(x0, x1, hy, r, z):
    """rounded-rectangle wire (x0..x1, |y| <= hy, corner radius r) at height z; always 8 edges in the same order (for lofts)."""
    r = max(0.3, min(r, hy - 0.05, (x1 - x0) / 2 - 0.05)); V = cq.Vector; k = 1 - 1 / math.sqrt(2)
    P = lambda x, y: V(x, y, z)
    e = [cq.Edge.makeLine(P(x0 + r, -hy), P(x1 - r, -hy)),
         cq.Edge.makeThreePointArc(P(x1 - r, -hy), P(x1 - r * k, -hy + r * k), P(x1, -hy + r)),
         cq.Edge.makeLine(P(x1, -hy + r), P(x1, hy - r)),
         cq.Edge.makeThreePointArc(P(x1, hy - r), P(x1 - r * k, hy - r * k), P(x1 - r, hy)),
         cq.Edge.makeLine(P(x1 - r, hy), P(x0 + r, hy)),
         cq.Edge.makeThreePointArc(P(x0 + r, hy), P(x0 + r * k, hy - r * k), P(x0, hy - r)),
         cq.Edge.makeLine(P(x0, hy - r), P(x0, -hy + r)),
         cq.Edge.makeThreePointArc(P(x0, -hy + r), P(x0 + r * k, -hy + r * k), P(x0 + r, -hy))]
    return cq.Wire.assembleEdges(e)
def loft(ws, ruled=False): return cq.Workplane(obj=cq.Solid.makeLoft(ws, ruled))
def dome_profile_outer():
    """(inset from the wall, z) of the outer top edge: R26 roll to 45 deg, 45 deg chamfer, R5 blend into the roof (prints roof-down)."""
    R, top, bl = D['R'], D['top'], D['blend']; z0 = top - R; pts = []
    for ph in np.linspace(0, math.pi / 4, 7): pts.append((R * (1 - math.cos(ph)), z0 + R * math.sin(ph)))
    i45, z45 = pts[-1]; ic = i45 + (top - z45)                 # chamfer would reach the roof at inset ic
    d = bl * math.tan(math.pi / 8); pts.append((ic - d / math.sqrt(2), top - d / math.sqrt(2)))
    cx, cz = ic + d, top - bl
    for th in np.linspace(3 * math.pi / 4, math.pi / 2, 5)[1:]: pts.append((cx + bl * math.cos(th), cz + bl * math.sin(th)))
    return pts
def dome_profile_inner():
    """inner roll: same centre, radius R - t, cut by the roof's inner face (roof_in)."""
    R, t, top = D['R'], D['t'], D['top']; zc = top - R; ri = R - t; ph1 = math.asin(min(1.0, (D['roof_in'] - zc) / ri))
    return [(ri * (1 - math.cos(ph)), zc + ri * math.sin(ph)) for ph in np.linspace(0, ph1, 7)]
def canon_planes(solid, tol=1e-4):
    """rebuild the PLANAR B-spline faces of a ruled loft as true planes (OCC fillets refuse plane / planar-B-spline edges); returns a cq.Solid."""
    from OCP.ShapeAnalysis import ShapeAnalysis_CanonicalRecognition
    from OCP.gp import gp_Pln
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
    from OCP.BRepTools import BRepTools
    from OCP.TopoDS import TopoDS
    sew = BRepBuilderAPI_Sewing(1e-4)
    for f in cq.Workplane(obj=solid).faces().vals():
        F = f.wrapped
        if f.geomType() == 'BSPLINE':
            pl = gp_Pln()
            if ShapeAnalysis_CanonicalRecognition(F).IsPlane(tol, pl):
                mf = BRepBuilderAPI_MakeFace(pl, BRepTools.OuterWire_s(F), True)
                if mf.IsDone(): F = mf.Face()
        sew.Add(F)
    sew.Perform(); sh = sew.SewedShape()
    out = cq.Solid(BRepBuilderAPI_MakeSolid(TopoDS.Shell_s(sh)).Solid()).fix()
    return out if out.isValid() and abs(out.Volume() - solid.Volume()) < 1e-3 * solid.Volume() else solid
def battery_dome():
    """LT50 dome (2026-12-05), whole (both halves, without the seam fins): T plan, R26 roll + print chamfer + R5 roof blend, roof inner 510.6."""
    L = EP.DOME_LT50; R, top, t = D['R'], D['top'], D['t']; zr = top - R; pr = D['plan_r']; po = dome_profile_outer(); zb = L['z_rear'] - 0.0
    def body(x0, x1, hy, pr):
        return loft([rrw(x0, x1, hy, pr, zb), rrw(x0, x1, hy, pr, zr)], True).union(loft([rrw(x0 + i, x1 - i, hy - i, pr - i, z) for i, z in po]))
    _w = body(L['xo'][0], L['xo'][1], L['hyo'], L['plan_r'][0]); _n = body(L['nose_x0'], L['nose_xo1'], L['nose_hyo'], pr); outer = _w.union(_n)
    if outer.val().Volume() < _w.val().Volume() + 0.3 * _n.val().Volume():     # round 8: OCC silently dropped the nose at xo1 -169.75 (K66)
        raise RuntimeError('dome outer union lost the nose (xo1 %.2f): move xo1 by 0.05' % L['xo'][1])
    outer = outer.intersect(octs(t_band_out(), zb - 1, top + 1))              # rear / corners flush with the band outer face
    P = L['pad']
    outer = outer.cut(box(L['x_step'], 500, -500, 500, zb - 10, HEAD_Z))       # front of the step: stands on the wing top
    pi = dome_profile_inner(); ri = R - t
    def cav(x0, x1, hy, ri):
        return loft([rrw(x0, x1, hy, ri, zb - 20), rrw(x0, x1, hy, ri, zr)], True).union(loft([rrw(x0 + i, x1 - i, hy - i, ri - i, z) for i, z in pi]))
    inner = cav(L['xi'][0], L['xi'][1], L['hyi'], L['plan_r'][1]).union(cav(L['nose_x0'] + 10, L['nose_xi1'], L['nose_hyi'], ri))
    dm = outer.cut(inner)
    for sy in (1, -1): dm = dm.union(mir(box(P['x'][0], P['x'][1], P['y'][0], P['y'][1], P['z'][0], P['z'][1]), sy))   # pads in the wing plane (round 4)
    for sy in (1, -1): dm = dm.union(mir(box(P['lip']['x'][0], P['lip']['x'][1], P['lip']['y'][0], P['lip']['y'][1], HEAD_Z, P['z'][1]), sy))   # round 7: lip over the wing
    lp = L['lip']                                                              # inner locating lip inside the band wall (rear straight part)
    lip = octs(lp['off'][0], lp['z'][0], lp['z'][1]).cut(octs(lp['off'][1], lp['z'][0] - 1, lp['z'][1] + 1)).intersect(box(-500, -360, -lp['hy'], lp['hy'], 0, 400))
    dm = dm.union(lip.translate((0, 0, 0.0)))
    px, py = D['joint_screw']
    for sy in (1, -1):
        if P.get('mode') == 'r8':                                  # round 8: blind pocket over the wing screw head + the M4 pad screw hole
            dm = dm.cut(cyl(px, sy * py, P['z'][0] - 1, P['z'][0] + P['pocket']['h'], P['pocket']['d']))
            mx, my = P['m4']['xy']; dm = dm.cut(cyl(mx, sy * my, P['z'][0] - 1, P['z'][1] + 1, P['m4']['hole']))
        else:
            dm = dm.cut(cyl(px, sy * py, P['z'][0] - 1, P['z'][1] + 1, E['screw_hole'])).cut(cyl(px, sy * py, P['head_z'], P['z'][1] + 1, P['cb_d']))
    for r in (3.0, 2.0, 1.0):                                                  # pad outer corners
        try:
            nb = dm.edges('|Z').edges(cq.selectors.BoxSelector((P['lip']['x'][1] - 0.5, -P['lip']['y'][1] - 0.5, HEAD_Z - 0.5), (P['lip']['x'][1] + 0.5, P['lip']['y'][1] + 0.5, P['z'][1] + 0.5))).fillet(r)
            if nb.val().isValid(): dm = nb; DOME_LOG.append(('pad corners', r, 'ok')); break
        except Exception: pass
    else: DOME_LOG.append(('pad corners', 0, 'failed'))
    return dm
def t_band_out(): return t                                                     # band outer face offset (wall 3)
def dome_half(sy=1):
    """one printed half (y >= 0 for sy = 1): the whole dome cut at y 0 + its 6 mm seam fins; L half = screw-head side, R half = DIN 934 hex pockets."""
    L = EP.DOME_LT50; F = L['fin']; T = F['t']
    h = battery_dome().intersect(box(-500, 0, 0, 500, 0, 600) if sy > 0 else box(-500, 0, -500, 0, 0, 600))
    y0, y1 = (0.0, T) if sy > 0 else (-T, 0.0)
    for k in ('rear', 'roof', 'front'):
        (x0, x1), (z0, z1) = F[k]['x'], F[k]['z']; h = h.union(box(x0, x1, y0, y1, z0, z1))
    for k, x, z in F['screws']:
        h = h.cut(cq.Workplane('XZ', origin=(x, 0, z)).circle(F['hole'] / 2).extrude(30, both=True))
        if sy < 0:   # hex pocket from the R fin outer face (y -6) inward 3.4
            h = h.cut(cq.Workplane('XZ', origin=(x, -T, z)).polygon(6, (F['nut_af'] + 0.2) / math.cos(math.pi / 6)).extrude(-F['nut_h']))
    return h
DOME_LOG = []
def backer(sy=1):
    """joint backer under the dome toe / wing shadow line (y 151 ... 187), from the rear shelf to the dock wall; clamped by the joint screw at (-165, 174);
    the dome toe (y <= 168) and the wing edge (y >= 170) both rest on it. Same white sheet as the deck."""
    b = box(-(AI + O_SHELF) + 0.2, -142.7, D['hy_in'] + 1.0, EP.DOME_JOINT + 17.0, ZC0 - EP.JB_T, ZC0)
    b = soft(b, 3.0).cut(cyl(D['joint_screw'][0], D['joint_screw'][1], 0, 400, E['screw_hole']))
    # corner tab: column_v2 D1's rear corners are rounded (outer r 16.5), so the well's rear corner (x -140, y 174 ... 179) has a void beside the
    # dock wall; the tab fills it at backer level (no sightline into the base past the dock corner)
    d1o = box(-142.85, 398.85, -181.85, 181.85, 0, 400).edges('|Z').fillet(16.85)
    b = b.union(box(-143.0, -124.0, 160.0, EP.DOME_JOINT + 17.0, ZC0 - EP.JB_T, ZC0).cut(d1o))
    return mir(b, sy)

def sleeve_solid(x, y):
    """CS1 PETG compression sleeve in the TPU band shelf (d12 / d9 x 3.0): wing -> sleeve -> nut, TPU out of the clamp."""
    S_ = EP.SLEEVE; return cyl(x, y, ZC0 - S_['h'], ZC0, S_['od']).cut(cyl(x, y, ZC0 - 10, ZC0 + 1, S_['id']))
def cap_solid(x, y):
    """CP1 white PETG cap press-fitted over an M8 flanged button head (3 crush ribs in the pocket)."""
    C_ = EP.CAP; c = cyl(x, y, HEAD_Z, HEAD_Z + C_['h'], C_['d'])
    try: c = c.faces('>Z').edges().fillet(C_['r'])
    except Exception: pass
    c = c.cut(cyl(x, y, HEAD_Z - 1, HEAD_Z + C_['pocket_h'], C_['pocket_d']))
    for k in range(3):
        a = 2 * math.pi * k / 3; r = C_['pocket_d'] / 2 - C_['rib'] / 2
        c = c.union(cq.Workplane('XY', origin=(x + r * math.cos(a), y + r * math.sin(a), HEAD_Z)).circle(0.8).extrude(C_['pocket_h']).intersect(cyl(x, y, HEAD_Z, HEAD_Z + C_['pocket_h'], C_['pocket_d'] + 0.1)))
    return c
def stud_top(role, x=0.0):
    if role == 'dock': return (131.0 if x < 182 else 150.0 if x < 225 else 222.0) - 2.5 - 3.0     # under the D1 floor tab (floor 131 / 150 / 222, 2.5 thick)
    if EP.SPACER.get('rev') == 'C': return ZC0                    # 2026-12-07 rev C: the band shelf leaves the lid clamp (U-notch round the spacer); the wing sits on all 10 deck / shelf spacers
    return {'screw wing+shelf': ZC0 - 3}.get(role, ZC0)   # 2026-12-05: JB backers deleted -> the dome+wing stud nut top is at the wing underside ZC0
def hardware():
    """Standoff = M8 rod in a vendor-tapped plate hole + M8 x 30 coupling nut (threadlocked). Screws: all M8 x 20 ISO 7380-2 flanged button head."""
    out = []
    def screw(x, y, z, washer=False):
        pl = cq.Plane(origin=(x, y, z), xDir=(1, 0, 0), normal=(0, 0, 1)); h0 = 0.0
        k = cq.Workplane(pl).workplane(offset=h0).circle(8.75).extrude(1.0).union(cq.Workplane(pl).workplane(offset=h0 + 1.0).circle(7.0).extrude(3.4))
        return k.val()
    for x, y, role, why in STUDS:
        zt = stud_top(role, x)
        if 'seamlock' not in role and EP.SPACER.get('on'):          # 2026-12-06: printed spacer + 2 DIN 985 lock nuts + threadlocked M8 x 25 set screw
            import spacers as SPC
            out.append(dict(name='spacer', shape=SPC.spacer(x, y, zt).val(), key='dome', xy=(x, y)))
            out.append(dict(name='spacer nuts', shape=SPC.nuts(x, y, zt).val(), key='steel', xy=(x, y)))
            out.append(dict(name='set screw', shape=SPC.setscrew(x, y).val(), key='steel', xy=(x, y)))
        elif 'seamlock' not in role:
            out.append(dict(name='stud', shape=cyl(x, y, PB + 1.0, zt - E['rod_top_below_nut'], 8.0).union(cyl(x, y, zt - 30, zt, 14.4).cut(cyl(x, y, zt - E['rod_top_below_nut'], zt + 1, 6.8))).val(), key='steel', xy=(x, y)))   # free M8 thread above the rod at its pre-tap size 6.8
        else:
            n = EP.SEAM_LOCK['nut']
            out.append(dict(name='nut DIN 934', shape=cq.Workplane('XY', origin=(x, y, n['z'][0])).polygon(6, n['af'] / math.cos(math.pi / 6)).extrude(n['h']).cut(cyl(x, y, 0, 400, 6.8)).val(), key='steel', xy=(x, y)))   # nyloc thread at pre-tap 6.8
        if 'screw' in role:
            out.append(dict(name='screw', shape=screw(x, y, EP.DOME_LT50['pad']['head_z'] if 'dome' in role else HEAD_Z), key='knob', xy=(x, y)))
            pass   # 2026-12-02 coordinator: the 11 CP1 press-on head caps are DELETED (screws-only rule; the ISO 7380-2 flanged button heads stay exposed, low and round)
        if 'shelf' in role: out.append(dict(name='sleeve', shape=sleeve_solid(x, y).val(), key='dome', xy=(x, y)))
    P = EP.DOME_LT50['pad']
    if P.get('mode') == 'r8':                                       # round 8: M4 x 10 ISO 7380-2 dome pad screws (head on the pad top)
        m = P['m4']
        for sy in (1, -1):
            x, y = m['xy'][0], sy * m['xy'][1]; z = P['z'][1]
            out.append(dict(name='screw M4 pad', shape=cyl(x, y, z, z + m['head_h'], m['head_d']).union(cyl(x, y, z - m['L'], z, 3.0 if m.get('size') == 'M3' else 4.0)).val(), key='knob', xy=(x, y)))
    return out

def parts():
    P = []
    ex = {'BF': (60, 0, 0), 'BM': (0, 0, 0), 'BR': (-60, 0, 0)}
    for n, w in segments(band_full()):
        sy = 1 if '-L' in n else -1; e = ex[n[:2]]
        P.append(dict(name=n, shape=w.val(), mat='TPU', key='band', ex=(e[0], 170 * sy, 0)))
    P += [dict(name='TC1 deck wing L', shape=wing(1).val(), mat='SHEET', key='deck', ex=(0, 60, 220), note='5052-H32 .125 powder-coated white'),
          dict(name='TC1 deck wing R (own DXF since 2026-11-29: L/R stud sets differ)', shape=wing(-1).val(), mat='SHEET', key='deck', ex=(0, -60, 220), note='5052-H32 .125 powder-coated white'),
          dict(name='DM-L battery dome half L (white PETG)', shape=dome_half(1).val(), mat='PETG', key='dome', ex=(-40, 40, 330)),
          dict(name='DM-R battery dome half R (white PETG)', shape=dome_half(-1).val(), mat='PETG', key='dome', ex=(-40, -40, 330)),
          dict(name='SL1 seam-lock nut block (white PETG)', shape=seam_lock_block().val(), mat='PETG', key='dome', ex=(0, -40, 60)),
          ]   # 2026-12-05: JB joint backers L / R DELETED (LT50 dome: the dome pads + wing are clamped straight onto the stud nut)
    return P
if __name__ == '__main__':
    import time; t0 = time.time()
    for p in parts():
        s = p['shape']; bb = s.BoundingBox(); print('%-36s vol %8.1f cm3 bbox %5.0f x %5.0f x %5.0f solids %d valid %s' % (p['name'], s.Volume() / 1000, bb.xlen, bb.ylen, bb.zlen, len(s.Solids()), s.isValid()), flush=True)
    print(round(time.time() - t0), 's')
