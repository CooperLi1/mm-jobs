"""2026-12-07 BASE LEDGE + band rev L + spacer rev C + TPU front bumper (ledge agent). Supersedes band_screw.py BS1 / BS2 / BS3 / BS5 / BS6 (BS4 kept).
User: covers held by one screw and by the lid screws -> a printed ledge on the base with captured nuts; the band screws into it from OUTSIDE and
stays on with the lid off; spacers = plain square columns with nut slots.
Tail features on the out/frozen STEPs (= Onshape before section 10), so each step below is one Onshape tail feature group:
  L1  plate hooks deleted (top + bottom, front |y| <= 106, sides |x| <= 186)
  L2  shelf: the 5 old CS1 holes filled; U-notch (19 wide, open to the shelf's inner edge, through shelf + web + lip) at the 4 shelf spacers
  L3  d4.2 band-screw holes (normal to the band) at 13 points: front seam y 0 (z 55.14), front y +-90, sides x 45 / 140 / 175 (z 66), BR sides x -165 / -198 (z 117)
  L4  BF-L / BF-R: PETG bead -> dovetail rail on the front straight / arc / diagonal; TPU 95A strip on it (part BS-L / BS-R)
  L5  BM-L / BM-R: 2 shelf ribs each (wing lap, no screw); wings get 2 slots each, the 15 BS3 holes are not there, wing L (145, 278) filled (BS6)
  L6  BF-L: self-plug S1 opening (x 318.4 .. 381.0, z 91.9 .. 232.1, s 418 .. 432) + boss-hole B fill (cad/self_plug ONSHAPE_DELTA_S1 section 2)
  L8  BR rear-wall rib trimmed below z 129.5 (+y removal slide vs the rear wheel bracket)
  L7  BS4 kept: BR d4.2 dome-rear holes, DM-L / DM-R rear lip bosses + slip nut slots (band_screw.py DR)
New parts: LF (front ledge), LS-L / LS-R (side ledges), LB-L / LB-R (BR side brackets), spacer rev C3 (full-height square 24, per-site wire reliefs) x 14, BS-L / BS-R TPU strips.
Run (2nd Mac): <cqw venv>/bin/python -u ledge.py build check render  -> out/ledge/*.step, ledge.json, check.json, renders/ledge_*.png"""
import os, sys, json, math, time, pickle
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FR = os.path.join(HERE, 'out', 'frozen'); OUT = os.path.join(HERE, 'out', 'ledge'); REN = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
import enc_params as EP
E = EP.E; AI, BI, CI = EP.A_IN, EP.B_IN, EP.C_IN; PT = EP.PT; ZC0 = E['cover_bot']; WT = EP.WING_T; HEAD_Z = ZC0 + WT; SB = ZC0 - 3.0
T = E['t']; RI = E['r_in']; S2 = math.sqrt(2)
LG = EP.LEDGE; SK = EP.SKIN; SPC = EP.SPACER
INNER_SPLIT = dict(F=(145.25, 1e3), M=(-144.75, 144.75), R=(-1e3, -145.25))
FILES = {'BF-L': 'BF_L_band_front_corner.step', 'BF-R': 'BF_R_band_front_corner.step', 'BM-L': 'BM_L_band_side_middle.step', 'BM-R': 'BM_R_band_side_middle.step',
         'BR-L': 'BR_L_band_rear_corner.step', 'BR-R': 'BR_R_band_rear_corner.step', 'TC1-L': 'TC1_deck_wing_L.step', 'TC1-R': 'TC1_deck_wing_R.step',
         'DM-L': 'DM_L_battery_dome_half_L.step', 'DM-R': 'DM_R_battery_dome_half_R.step'}
NUT_AC = LG['nut_af'] / math.cos(math.pi / 6)
Z_SEAM = PT + 0.15 + NUT_AC / 2                        # 55.14: seam nut stands on the plate (pocket open through the ledge bottom)

def box(x0, x1, y0, y1, z0, z1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def cyl(x, y, z0, z1, d): return cq.Workplane('XY', origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)
def load(f): return cq.importers.importStep(os.path.join(FR, f)).val()
def W(s): return cq.Workplane(obj=s)

# ---------------------------------------------------------------- band screw points: (seg list, x, y, z, n_out, u_along, ledge)
def screw_points():
    P = []
    P.append((('BF-L', 'BF-R'), AI, 0.0, Z_SEAM, (1, 0), (0, 1), 'LF'))                    # front seam: one screw, both pieces, both TPU strip ends
    for sy, s in ((1, 'L'), (-1, 'R')):
        P.append((('BF-' + s,), AI, sy * 90.0, LG['z_hi'], (1, 0), (0, 1), 'LF'))
        for x in LG['LS']['screws']:
            seg = 'BF-' + s if x > 147.5 else 'BM-' + s
            P.append(((seg,), x, sy * BI, LG['z_hi'], (0, sy), (1, 0), 'LS-' + s))
        for x in LG['LB']['screws']:
            P.append((('BR-' + s,), x, sy * BI, LG['LB']['z'], (0, sy), (1, 0), 'LB-' + s))
    return P

def m4_screw(x, y, z, n):
    """ISO 7380-2 M4 x 12: flange head on the band outer face (o = +3), shank inward along -n."""
    sc = LG['screw']; nv = cq.Vector(n[0], n[1], 0); o = cq.Vector(x, y, z) + nv * T
    pl = cq.Plane(origin=o.toTuple(), xDir=(0, 0, 1), normal=nv.toTuple())
    return cq.Workplane(pl).circle(sc['head_d'] / 2).extrude(sc['head_h']).union(cq.Workplane(pl).circle(sc['d'] / 2).extrude(-sc['L']))
def m4_nut(x, y, z, n):
    """DIN 934 M4 in its slip pocket: plane normal to n, corners along z (first polygon vertex on local x = z), centred in o -3.15 .. -6.35."""
    nv = cq.Vector(n[0], n[1], 0); c = cq.Vector(x, y, z) - nv * (LG['wall'] + LG['fit'] / 2)
    pl = cq.Plane(origin=c.toTuple(), xDir=(0, 0, 1), normal=(-nv).toTuple())
    return cq.Workplane(pl).polygon(6, NUT_AC).extrude(LG['nut_h']).cut(cq.Workplane(pl).circle(1.7).extrude(LG['nut_h']))
def nut_pocket(x, y, z, n, u, top, through=False):
    """top-open slip slot: along u AF + 0.3, along n nut + 0.3 (o -3 .. -6.5), z from 0.15 under the lower corner (or through the bottom) to above the top."""
    w = LG['nut_af'] + LG['fit']; h = LG['nut_h'] + LG['fit']; zf = PT - 1.0 if through else z - NUT_AC / 2 - 0.15
    c = cq.Vector(x, y, 0) - cq.Vector(n[0], n[1], 0) * (LG['wall'] + h / 2)
    pl = cq.Plane(origin=(c.x, c.y, zf), xDir=(u[0], u[1], 0), normal=(0, 0, 1))
    return cq.Workplane(pl).rect(w, h).extrude(top + 1.0 - zf)
def hole_n(x, y, z, n, o0, o1, d):
    nv = cq.Vector(n[0], n[1], 0); a = cq.Vector(x, y, z) + nv * o1
    return cq.Workplane(cq.Plane(origin=a.toTuple(), xDir=(0, 0, 1), normal=(-nv).toTuple())).circle(d / 2).extrude(o1 - o0)

def m5(x, y, zseat):
    """LF / LS hold-down (2026-12-07: M6, LEDGE['hold'] in enc_params; name kept): ISO 4762 head on the counterbore floor + shank."""
    h = LG['hold']; return cyl(x, y, zseat, zseat + h['head_h'], h['head_d']).union(cyl(x, y, zseat - h['L'], zseat, 6.0 if h['size'] == 'M6' else 5.0))
def m5_cut(x, y, ztop, zseat):
    h = LG['hold']; return cyl(x, y, PT - 1, ztop + 1, h['d']).union(cyl(x, y, zseat, ztop + 1, h['cb_d']))
def lb_stud(x, y, ztop):
    """LB hold-down (2026-12-07 main ruling): M6 stud / set screw from the plate underside up, ISO 10511 nyloc on the column top (no threadlocker)."""
    h = LG['hold_LB']; z0 = PT - h['plate_t']
    nut = cq.Workplane(cq.Plane(origin=(x, y, ztop), xDir=(1, 0, 0), normal=(0, 0, 1))).polygon(6, h['nut_s'] / math.cos(math.pi / 6)).extrude(h['nut_h'])
    return cyl(x, y, z0, z0 + h['L'], h['rod_d']), nut.cut(cyl(x, y, ztop - 1, ztop + h['nut_h'] + 1, h['rod_d']))
def lb_cut(x, y, ztop):
    return cyl(x, y, PT - 1, ztop + 1, LG['hold_LB']['d'])

# ---------------------------------------------------------------- ledges
def ledges():
    out = {}; pts = screw_points(); top = LG['top']; hs = LG['hold']['floor']
    lf = LG['LF']; b = box(lf['x0'], AI, -lf['hy'], lf['hy'], PT, top)
    for x, y in lf['taps']: b = b.cut(m5_cut(x, y, top, PT + hs))
    out['LF'] = b
    ls = LG['LS']
    for sy, s in ((1, 'L'), (-1, 'R')):
        b = box(ls['x'][0], ls['x'][1], min(sy * ls['y0'], sy * BI), max(sy * ls['y0'], sy * BI), PT, top)
        for x, y in ls['taps']: b = b.cut(m5_cut(x, sy * y, top, PT + hs))
        out['LS-' + s] = b
        lb = LG['LB']; f = lb['foot']; a = lb['arm']
        fy = (min(sy * f['y'][0], sy * f['y'][1]), max(sy * f['y'][0], sy * f['y'][1]))
        b = box(lb['col_x'][0], lb['col_x'][1], *fy, PT, a['z'][1])
        b = b.union(box(a['x'][0], a['x'][1], min(sy * a['y0'], sy * BI), max(sy * a['y0'], sy * BI), a['z'][0], a['z'][1]))
        for x1, y1 in lb['taps']: b = b.cut(lb_cut(x1, sy * y1, a['z'][1]))
        out['LB-' + s] = b
    for segs, x, y, z, n, u, led in pts:                                   # nut pockets + screw clearance holes in the ledge
        t_ = LG['LB']['arm']['z'][1] if led.startswith('LB') else top
        out[led] = out[led].cut(nut_pocket(x, y, z, n, u, t_, through=(z == Z_SEAM))).cut(hole_n(x, y, z, n, -11.5, 0.5, LG['screw']['hole']))
    return out

def ledge_taps():
    t = [('LF', x, y) for x, y in LG['LF']['taps']]
    for sy, s in ((1, 'L'), (-1, 'R')):
        t += [('LS-' + s, x, sy * y) for x, y in LG['LS']['taps']] + [('LB-' + s, x, sy * y) for x, y in LG['LB']['taps']]
    return t

# ---------------------------------------------------------------- band rev L
def octs(off, z0, z1):
    a, b = AI + off, BI + off; c = a + b - (E['diag_in'] + off) * S2; r = max(RI + off, 2.0)
    return cq.Workplane('XY', origin=(0, 0, z0)).polyline(EP.octagon(a, b, c)).close().extrude(z1 - z0).edges('|Z').fillet(r)

def skin_path(o, y0, end_back):
    """BF-L outer path at offset o: front line from y0 -> arc -> diagonal, ending end_back before the diagonal -> side arc tangent point."""
    a, b = AI + o, BI + o; c = a + b - (E['diag_in'] + o) * S2; r = RI + o; d = r * math.tan(math.pi / 8)
    ud = np.array([-1.0, 1.0]) / S2
    p0 = np.array([a, y0]); p1 = np.array([a, b - c - d]); ctr = np.array([a - r, b - c - d])
    pm = ctr + r * np.array([math.cos(math.pi / 8), math.sin(math.pi / 8)]); p2 = ctr + r * np.array([S2 / 2, S2 / 2])
    p3 = np.array([a - c, b]) - d * ud - end_back * ud
    V = lambda q: cq.Vector(float(q[0]), float(q[1]), 0.0)
    return cq.Wire.assembleEdges([cq.Edge.makeLine(V(p0), V(p1)), cq.Edge.makeThreePointArc(V(p1), V(pm), V(p2)), cq.Edge.makeLine(V(p2), V(p3))])
def tangent_end():
    """diagonal -> side arc tangent point on the band inner face (BF-L) and the along-band direction u (towards the front)."""
    a, b = AI, BI; c = CI; d = RI * math.tan(math.pi / 8); ud = np.array([-1.0, 1.0]) / S2
    return np.array([a - c, b]) - d * ud, -ud
def sweep(profile_xz, y0, end_back):
    path = skin_path(0.0, y0, end_back)
    prof = cq.Workplane('XZ', origin=(0, y0, 0)).polyline(profile_xz).close()
    return prof.sweep(cq.Workplane(obj=path), transition='right')
def rail_prof():
    r = SK['rail']; o0, o1 = r['o']; return [(AI + o0, r['root'][0]), (AI + o1, r['tip'][0]), (AI + o1, r['tip'][1]), (AI + o0, r['root'][1])]
def groove_prof():
    r = SK['rail']; o0, o1 = r['o']; f = SK['clr_flank'] * S2; t_ = SK['clr_tip']
    return [(AI + o0 - 0.05, r['root'][0] - f), (AI + o1 + t_, r['tip'][0] - f - t_), (AI + o1 + t_, r['tip'][1] + f + t_), (AI + o0 - 0.05, r['root'][1] + f)]
def strip_prof():
    s = SK['strip']; o0, o1 = s['o']; z0, z1 = s['z']; ch = 2.0
    return [(AI + o0, z0), (AI + o1 - ch, z0), (AI + o1, z0 + ch), (AI + o1, z1 - ch), (AI + o1 - ch, z1), (AI + o0, z1)]
def y_strip0(): return LG['screw']['head_d'] / 2 + SK['end_gap']        # 5.25: strip / rail start beside the seam screw flange
def bead_region_L():
    """plan region of BF-L where the PETG bead is replaced: y >= 0 and in front of the tangent plane (x - y >= Tx - Ty), z 30 .. 61, outside the wall."""
    Tp, _ = tangent_end(); k = Tp[0] - Tp[1]
    pr = cq.Workplane('XY', origin=(0, 0, 30.0)).polyline([(k, 0.0), (800.0, 0.0), (800.0, 800.0 - k)]).close().extrude(31.0)
    return pr.cut(octs(T, 0, 400))
def skin_L():
    """(rail to add to BF-L, TPU strip part, bead cut region)."""
    y0 = y_strip0()
    rail = sweep(rail_prof(), y0, -0.02)
    strip = sweep(strip_prof(), y0, SK['end_gap']).cut(sweep(groove_prof(), y0 - 1.0, -2.0))
    return rail, strip, bead_region_L()
def mirror_y(w): return w.mirror('XZ')

def build():
    t0 = time.time(); P = {k: W(load(f)) for k, f in FILES.items()}; V0 = {k: w.val().Volume() for k, w in P.items()}; hw = []
    band = [k for k in P if k[:2] in ('BF', 'BM', 'BR')]
    # L6 self-plug S1 on BF-L (exact numbers of cad/self_plug ONSHAPE_DELTA_S1 section 2)
    nB = cq.Vector(S2 / 2, S2 / 2, 0); cB = cq.Vector(307.59, 294.87, 208.0)
    fillB = cq.Workplane(cq.Plane(origin=(cB - nB * 3.0).toTuple(), xDir=(0, 0, 1), normal=nB.toTuple())).circle((9.6 + 0.02) / 2).extrude(3.0)   # s 423 .. 426 (wall), as onstruct.band_new
    P['BF-L'] = P['BF-L'].union(fillB)
    x_lo, x_hi, z_lo, z_hi = 318.4, 381.0, 91.9, 232.1
    sl = cq.Workplane('XY').workplane(offset=z_lo).polyline([(x_lo - 5, 418 * S2 - x_lo + 5), (x_hi + 5, 418 * S2 - x_hi - 5), (x_hi + 5, 432 * S2 - x_hi - 5), (x_lo - 5, 432 * S2 - x_lo + 5)]).close().extrude(z_hi - z_lo)   # s = (x + y) / sqrt2
    v_ = P['BF-L'].val().Volume(); P['BF-L'] = P['BF-L'].cut(box(x_lo, x_hi, 0, 400, z_lo, z_hi).intersect(sl)); print('S1 opening removed', round(v_ - P['BF-L'].val().Volume(), 1), flush=True)
    # L1 hooks
    hk = box(AI - 10.0, AI, -106.0, 106.0, 35.0, 57.0).union(box(-186.0, 186.0, BI - 10.0, BI, 35.0, 57.0)).union(box(-186.0, 186.0, -BI, -BI + 10.0, 35.0, 57.0))
    for k in band:
        P[k] = P[k].cut(hk); print('hooks cut', k, P[k].val().isValid(), round(P[k].val().Volume(), 1), flush=True)
    # L2 shelf fills + U-notches
    for x, y, r, _ in EP.studs():
        if 'shelf' not in r: continue
        for s, dk in (('BF', 'F'), ('BM', 'M'), ('BR', 'R')):
            d = INNER_SPLIT[dk]
            if not (d[0] - 6.2 < x < d[1] + 6.2): continue
            k = f'{s}-{"L" if y > 0 else "R"}'
            fill = cyl(x, y, SB, ZC0, EP.SLEEVE['hole']).intersect(box(d[0], d[1], -500, 500, 0, 400))
            if fill.val().Volume() > 1e-3: P[k] = P[k].union(fill)
    NO = LG['NOTCH']; notch_sites = [(x, y) for x, y, r, _ in EP.studs() if 'shelf' in r and 'seamlock' not in r]
    for x, y in notch_sites:
        import spacers as SPC
        if EP.SPACER.get('c3'):                                             # C3: notch = rotated square half-extent + 0.5 static
            e_ = SPC.half_extent(SPC.site_ang(x, y)); hwn = e_ + 0.5; yo = abs(y) + e_ + 0.5
        else:
            hwn = NO['hw_rot'] if SPC.site_ang(x, y) else NO['hw']
            yo = NO['y_out_rot'] if SPC.site_ang(x, y) else NO['y_out']
        sy = 1 if y > 0 else -1; nb = box(x - hwn, x + hwn, min(sy * 250.0, sy * yo), max(sy * 250.0, sy * yo), 200.0, ZC0 + 1.0)
        for k in band:
            if k.endswith('L' if sy > 0 else 'R'): P[k] = P[k].cut(nb)
    # L3 band-screw holes
    pts = screw_points()
    for segs, x, y, z, n, u, led in pts:
        for k in segs: P[k] = P[k].cut(hole_n(x, y, z, n, -1.0, T + 6.5, LG['screw']['hole']))
        hw.append(('M4x12 ISO 7380-2 band->ledge', m4_screw(x, y, z, n))); hw.append(('DIN 934 M4 ledge', m4_nut(x, y, z, n)))
    # L4 BF bead -> rail + TPU strip
    rail, strip, breg = skin_L()
    P['BF-L'] = P['BF-L'].cut(breg).union(rail); P['BF-R'] = P['BF-R'].cut(mirror_y(breg)).union(mirror_y(rail))
    P['BS-L'] = strip; P['BS-R'] = mirror_y(strip)
    # L5 BM shelf ribs + wing slots; wing L (145, 278) filled (BS6)
    rb = LG['RIB']; yr = BI + rb['o']
    for sy, s in ((1, 'L'), (-1, 'R')):
        for xc in rb['x']:
            ztop = HEAD_Z - rb['top_below_wing_top']
            P['BM-' + s] = P['BM-' + s].union(box(xc - rb['len'] / 2, xc + rb['len'] / 2, sy * yr - rb['w'] / 2, sy * yr + rb['w'] / 2, ZC0 - 0.05, ztop))
            c = rb['slot_clear']
            P['TC1-' + s] = P['TC1-' + s].cut(box(xc - rb['len'] / 2 - c, xc + rb['len'] / 2 + c, sy * yr - rb['w'] / 2 - c, sy * yr + rb['w'] / 2 + c, ZC0 - 1, HEAD_Z + 1))
    for x, y, r, _ in EP.studs():
        if 'seamlock' in r: P['TC1-L'] = P['TC1-L'].union(cyl(x, y, ZC0, HEAD_Z, E['screw_hole']))
    # L8 BR rear-wall rib (frozen, x -399.5 .. -390, |y| 98 .. 104, z 51.25 .. 247.5) trimmed below z 129.5: on the +y removal slide its lower part ran
    #    into the rear wheel-module bearing bracket (top z 128) at 30 .. 45 mm travel (check 1206_135056_55163 + br_slide_probe.py: up to 797 mm3)
    for side, sy in (('L', 1), ('R', -1)):
        k = 'BR-' + side; P[k] = P[k].cut(box(-AI, -389.0, min(sy * 95.0, sy * 110.0), max(sy * 95.0, sy * 110.0), 50.0, 129.5))
    # L7 BS4 (unchanged from section 10): BR rear holes + DM bosses / slots + hardware
    import band_screw as BSm
    DR = BSm.DR
    for side, sy in (('L', 1), ('R', -1)):
        y = sy * DR['y']; (bx0, bx1), (bz0, bz1) = DR['boss_x'], DR['boss_z']
        bb_ = box(bx0, bx1, y - DR['boss_hy'], y + DR['boss_hy'], bz0, bz1).edges('|X').fillet(1.0)
        hole = cq.Workplane('YZ', origin=(-AI - 5.0, y, DR['z'])).circle(DR['hole'] / 2).extrude(bx1 + AI + 6.0)
        (sx0, sx1), sw = DR['slot_x'], DR['slot_w']; zf = DR['z'] - BSm.BS['nut_ac'] / 2 - 0.15
        P[f'DM-{side}'] = P[f'DM-{side}'].union(bb_).cut(hole).cut(box(sx0, sx1, y - sw / 2, y + sw / 2, zf, bz1 + 1.0))
        P[f'BR-{side}'] = P[f'BR-{side}'].cut(cq.Workplane('YZ', origin=(-AI - 5.0, y, DR['z'])).circle(DR['hole'] / 2).extrude(6.0))
        sc = DR['screw']; hw.append(('M4x16 ISO 7380 dome rear', BSm.m4_screw(-AI - 3.0, y, DR['z'], sc['L'], sc['head_d'], sc['head_h'], sc['d'], axis=(1, 0, 0))))
        npl = cq.Plane(origin=(sx0 + 0.05, y, DR['z']), xDir=(0, 0, 1), normal=(1, 0, 0))
        hw.append(('DIN 934 M4 dome rear', cq.Workplane(npl).polygon(6, BSm.BS['nut_ac']).extrude(3.2).cut(cq.Workplane(npl).circle(1.7).extrude(3.2))))
    # ledges + their M6 hold-downs (LB: stud + nyloc)
    L = ledges(); P.update(L)
    for led, x, y in ledge_taps():
        if led.startswith('LB'):
            rod, nut = lb_stud(x, y, LG['LB']['arm']['z'][1])
            hw.append(('M6x%.0f DIN 976-1 stud (set screw) LB hold-down' % LG['hold_LB']['L'], rod)); hw.append(('ISO 10511 M6 nyloc LB hold-down', nut))
        else: hw.append(('M6x16 ISO 4762 ledge hold-down', m5(x, y, PT + LG['hold']['floor'])))
    # spacers rev C + their nuts / set screws (via enclosure.hardware, stud_top rev C)
    import enclosure as EN
    for h in EN.hardware():
        if h['name'] in ('spacer',): P['SP %.0f,%.0f' % h['xy']] = W(h['shape'])
        elif h['name'] in ('spacer nuts', 'set screw', 'screw', 'screw M4 pad'): hw.append(('%s %.0f,%.0f' % (h['name'], *h['xy']), W(h['shape'])))
    rows = {}
    for k, w in P.items():
        s = w.val(); bb = s.BoundingBox()
        rows[k] = dict(vol_mm3=round(s.Volume(), 3), dv_mm3=round(s.Volume() - V0[k], 3) if k in V0 else None, solids=len(s.Solids()), valid=s.isValid(),
                       bbox=[round(v, 3) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
        fn = FILES.get(k, k.replace(' ', '_').replace(',', '_') + '.step')
        if not k.startswith('SP ') or k in ('SP 0,200', 'SP 110,165', 'SP 350,100'): cq.exporters.export(w, os.path.join(OUT, fn))
        print(k, rows[k], flush=True)
    cq.exporters.export(W(cq.Compound.makeCompound([h.val() for _, h in hw])), os.path.join(OUT, 'hardware_ledge.step'))
    pickle.dump([(n, h.val()) for n, h in hw], open(os.path.join(OUT, 'hw.pkl'), 'wb'))
    allp = {k: w.val() for k, w in P.items()}
    cq.Compound.makeCompound(list(allp.values())).exportBrep(os.path.join(OUT, 'parts.brep')); json.dump(list(allp), open(os.path.join(OUT, 'parts.json'), 'w'))
    json.dump(dict(parts=rows, screws=[dict(segs=p[0], xyz=[round(v, 3) for v in p[1:4]], n=p[4], ledge=p[6]) for p in pts],
                   taps=[dict(ledge=l, xy=(x, y)) for l, x, y in ledge_taps()], secs=round(time.time() - t0)),
              open(os.path.join(OUT, 'ledge.json'), 'w'), indent=1, default=str)
    return P, hw

def load_parts():
    sol = cq.Shape.importBrep(os.path.join(OUT, 'parts.brep')).Solids(); names = json.load(open(os.path.join(OUT, 'parts.json')))
    # some parts are multi-solid? keep the mapping by re-reading compound children
    comp = cq.Shape.importBrep(os.path.join(OUT, 'parts.brep'))
    from OCP.TopoDS import TopoDS_Iterator
    it = TopoDS_Iterator(comp.wrapped); kids = []
    while it.More(): kids.append(cq.Shape.cast(it.Value())); it.Next()
    return dict(zip(names, kids))

def vol(a, b):
    ba, bb_ = a.BoundingBox(), b.BoundingBox()
    if ba.xmax < bb_.xmin or bb_.xmax < ba.xmin or ba.ymax < bb_.ymin or bb_.ymax < ba.ymin or ba.zmax < bb_.zmin or bb_.zmax < ba.zmin: return 0.0
    try: return a.intersect(b).Volume()
    except Exception: return -1.0

def context():
    """perimeter neighbours (ledge_nb: base / wheels / lift / column / dock shoes / every electrical body, fastener, wire route, keep-out near the band)
    + spacer neighbours (spacer_nb_full, minus old cover parts) + dock shoe screws + self-plug S1 parts. (kind, name, solid)"""
    ctx = []
    sol = cq.Shape.importBrep(os.path.join(OUT, 'ledge_nb.brep')).Solids(); meta = json.load(open(os.path.join(OUT, 'ledge_nb.json')))
    ctx += [(k, n, s) for (k, n, _), s in zip(meta, sol)]
    sol = cq.Shape.importBrep(os.path.join(HERE, 'out', 'spacer_nb_full.brep')).Solids(); meta = json.load(open(os.path.join(HERE, 'out', 'spacer_nb_full.json')))
    seen = {(round(s.Volume(), 1), tuple(round(v, 1) for v in s.Center().toTuple())) for _, _, s in ctx}
    cover = ('BF_', 'BM_', 'BR_', 'DM_', 'SL1', 'TC1', 'HW ')
    for (k, n), s in zip(meta, sol):
        if n.startswith(cover): continue
        key = (round(s.Volume(), 1), tuple(round(v, 1) for v in s.Center().toTuple()))
        if key in seen: continue
        seen.add(key); ctx.append((k, n, s))
    for f in ('guide_shoe_screws_L.step', 'guide_shoe_screws_R.step'):
        p = os.path.join(ROOT, 'electrical', 'dock', 'out', 'robot_side', f)
        if os.path.exists(p): ctx += [('HARD', 'dock shoe screw', s) for s in cq.importers.importStep(p).val().Solids()]
    for f in ('IB1_inlet_bracket.step', 'SP1S_inlet_pod.step', 'SP2S_socket_carrier.step', 'hardware_onstruct.step'):
        p = os.path.join(ROOT, 'cad', 'self_plug', 'out', 'onstruct', f)
        if os.path.exists(p): ctx += [('HARD', 'self-plug S1 ' + f[:-5], s) for s in cq.importers.importStep(p).val().Solids()]
    # 2026-12-07 (electrical WIREFIX section 14, LESSONS K-ROUTESRC1): the fit-study route tubes are NOT the routed wires. Drop them and use the
    # routed conductors of the harness STEPs + the printed WAGO holders (harness_ctx.py).
    import harness_ctx as HC
    ctx = [(k, n, s) for k, n, s in ctx if 'route_' not in n] + HC.routed()
    return ctx

def check():
    t0 = time.time(); res = {}
    P = load_parts(); hw = pickle.load(open(os.path.join(OUT, 'hw.pkl'), 'rb')); ctx = context()
    print('context', len(ctx), 'parts', len(P), round(time.time() - t0), flush=True)
    hard = [(n, s) for k, n, s in ctx if k == 'HARD']; soft = [(n, s) for k, n, s in ctx if k == 'SOFT']
    old_spacer = lambda n: ('spacer' in n.lower() or 'stud' in n.lower() or 'set screw' in n.lower() or 'coupling' in n.lower())
    hard = [(n, s) for n, s in hard if not old_spacer(n)]
    band = [k for k in P if k[:2] in ('BF', 'BM', 'BR')]
    # C-ADDED1: band / wing / dome "added" material = new - frozen, filtered to small solids
    added = {}
    for k in ([] if FAST else band + ['DM-L', 'DM-R']):
        a = P[k].cut(load(FILES[k]))
        keep = [q for q in a.Solids() if 0.01 < q.Volume() < 0.2 * P[k].Volume()]
        added[k] = cq.Compound.makeCompound(keep) if keep else None
        print('added', k, round(sum(q.Volume() for q in keep), 1), len(keep), flush=True)
    res['added_vol'] = {k: (round(v.Volume(), 1) if v is not None else 0) for k, v in added.items()}
    new = [(k, P[k]) for k in P if k.startswith(('LF', 'LS', 'LB', 'SP ', 'BS-'))] + [('ADDED ' + k, s) for k, s in added.items() if s is not None] + [('HW ' + n, s) for n, s in hw]
    if FAST: new = []                                                       # 'fast': sections 1-4 were run in job 1206_135056_55163
    # 1 new vs context (hard: vol; soft: vol)
    rows = []
    for n, s in new:
        for (g, o), kind in [(q, 'HARD') for q in hard] + [(q, 'SOFT') for q in soft]:
            v = vol(s, o)
            if abs(v) > 0.01: rows.append(dict(item=n, other=g, kind=kind, vol=round(v, 3)))
    res['new_vs_context'] = rows; print('new vs context', len(rows), rows[:40], flush=True)
    # 2 pairwise parts + hw vs parts
    ks = list(P); pair = []
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            v = vol(P[ks[i]], P[ks[j]])
            if abs(v) > 0.01: pair.append(dict(a=ks[i], b=ks[j], vol=round(v, 3)))
    hwp = []
    for n, s in hw:
        for k, p in P.items():
            v = vol(s, p)
            if abs(v) > 0.01: hwp.append(dict(hw=n, part=k, vol=round(v, 3)))
    res['pairwise_parts'] = pair; res['hw_vs_parts'] = hwp; print('pairwise', pair, '\nhw vs parts', hwp, flush=True)
    # 3 tool access. Band screws: d12 x 80 from the head top outward along n, vs context + every made part (the strips included).
    pts = [] if FAST else screw_points(); tool = []
    allobs = hard + [(k, p) for k, p in P.items()]
    for segs, x, y, z, n, u, led in pts:
        nv = cq.Vector(n[0], n[1], 0); a = cq.Vector(x, y, z) + nv * (T + LG['screw']['head_h'] + 0.3)
        c = cq.Workplane(cq.Plane(origin=a.toTuple(), xDir=(0, 0, 1), normal=nv.toTuple())).circle(6.0).extrude(80.0).val()
        for g, o in allobs:
            v = vol(c, o)
            if abs(v) > 0.01: tool.append(dict(screw=led, xyz=[round(x, 1), round(y, 1), round(z, 1)], other=g, vol=round(v, 2)))
    # ledge hold-down M6 (2026-12-07): LF / LS hex key d10 x 60 above the head; LB nut socket d17 x 60 above the column top (band, wings, dome not fitted yet)
    for led, x, y in ledge_taps():
        lb_ = led.startswith('LB'); z0 = (LG['LB']['arm']['z'][1] + 0.2) if lb_ else (PT + LG['hold']['floor'] + LG['hold']['head_h'] + 0.2)
        c = cyl(x, y, z0, z0 + 60.0, 17.0 if lb_ else 10.0).val()
        for g, o in hard + [(k, p) for k, p in P.items() if not k[:2] in ('BF', 'BM', 'BR', 'BS', 'TC', 'DM')]:
            if g == led: continue
            v = vol(c, o)
            if abs(v) > 0.01: tool.append(dict(screw='M6 ' + led, xy=[x, y], other=g, vol=round(v, 2)))
    res['tool_access'] = tool; print('tool', tool, flush=True)
    # 4 nut insertion: pocket footprint + 3 each side, from the ledge top up 60 (band off) vs context + other made non-cover parts
    ins = []
    for segs, x, y, z, n, u, led in pts:
        t_ = LG['LB']['arm']['z'][1] if led.startswith('LB') else LG['top']
        w = LG['nut_af'] + LG['fit'] + 6.0; h = LG['nut_h'] + LG['fit'] + 6.0
        c = cq.Vector(x, y, 0) - cq.Vector(n[0], n[1], 0) * (LG['wall'] + (LG['nut_h'] + LG['fit']) / 2)
        b = cq.Workplane(cq.Plane(origin=(c.x, c.y, t_ + 0.05), xDir=(u[0], u[1], 0), normal=(0, 0, 1))).rect(w, h).extrude(60.0).val()
        for g, o in hard + [(k, p) for k, p in P.items() if k.startswith(('LF', 'LS', 'LB', 'SP '))]:
            v = vol(b, o)
            if abs(v) > 0.01: ins.append(dict(screw=led, xyz=[round(x, 1), round(y, 1)], other=g, vol=round(v, 2)))
    res['nut_insertion'] = ins; print('insertion', ins, flush=True)
    # 5 slides (removal paths, wing off; static overlaps subtracted): BM first, then BF / BR with BM gone.
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape as _D
    def _dist(a, b):
        ba, bo = a.BoundingBox(), b.BoundingBox()
        gx = max(bo.xmin - ba.xmax, ba.xmin - bo.xmax, 0); gy = max(bo.ymin - ba.ymax, ba.ymin - bo.ymax, 0); gz = max(bo.zmin - ba.zmax, ba.zmin - bo.zmax, 0)
        if max(gx, gy, gz) > 0: return max(gx, gy, gz)
        d = _D(a.wrapped, b.wrapped); d.Perform(); return d.Value() if d.IsDone() else 0.0
    def slide(k, d_vec, steps, obs):
        dd = {g: _dist(P[k], o) for g, o in obs}                         # an obstacle further than d (any direction) cannot be hit at travel d
        base = {g: (vol(P[k], o) if dd[g] < 1e-6 else 0.0) for g, o in obs}; out = []
        for d in steps:
            s_ = P[k].translate(cq.Vector(*[c * d for c in d_vec]))
            for g, o in [(g, o) for g, o in obs if dd[g] < d + 0.01]:
                v = vol(s_, o)
                if v > base[g] + 0.01: out.append(dict(seg=k, d=d, other=g, vol=round(v, 3), static=round(base[g], 3)))
        return out
    sl = []
    for s, sy in ([] if 'noslide' in sys.argv else (('L', 1), ('R', -1))):   # noslide: slides from job 1206_135056_55163 + br_slide_probe.py
        others = [(q, P[q]) for q in P if not q.startswith(('TC1', 'BS-'))]
        bm = 'BM-' + s
        sl += slide(bm, (0, sy, 0), (2.0, 5.0, 10.0, 20.0, 40.0, 80.0, 150.0), hard + [(q, p) for q, p in others if q != bm])
        rest = [(q, p) for q, p in others if q != bm]
        for k in ('BF-' + s, 'BR-' + s):
            obs = hard + [(q, p) for q, p in rest if q != k] + [('BS-' + ('R' if s == 'L' else 'L'), P['BS-' + ('R' if s == 'L' else 'L')])]
            sl += slide(k, (0, sy, 0), (2.0, 5.0, 10.0, 20.0, 35.0, 60.0, 110.0), obs)
            if k.startswith('BF'):                                         # the TPU strip rides with BF
                sl += [dict(r, seg='BS-' + s) for r in slide('BS-' + s, (0, sy, 0), (2.0, 5.0, 10.0, 20.0, 35.0, 60.0, 110.0), [(g, o) for g, o in obs if g != k])]
    res['slide'] = sl; print('slide', sl, flush=True)
    # 6 lid: wing up 0.5 .. 30 vs the band (ribs) and spacers
    lid = []
    for s in ('L', 'R'):
        w = P['TC1-' + s]
        for dz in (0.0, 0.5, 2.0, 5.0, 30.0):
            for q in band + [q for q in P if q.startswith('SP ')]:
                v = vol(w.translate(cq.Vector(0, 0, dz)), P[q])
                if abs(v) > 0.01: lid.append(dict(wing=s, dz=dz, other=q, vol=round(v, 3)))
    res['lid_lift'] = lid; print('lid', lid, flush=True)
    # 7 TPU strip trap: 1 mm towards the seam screw head (-y for L) must hit the head; 1 mm towards the far end must hit BF (bead end face); at rest 0
    Tp, uf = tangent_end(); trap = []
    head = [s for n, s in hw if n.startswith('M4x12') and abs(s.Center().y) < 1.0 and s.Center().x > 390][0]
    for s, sy in (('L', 1), ('R', -1)):
        st = P['BS-' + s]; bf = P['BF-' + s]
        u_far = cq.Vector(-S2 / 2, sy * S2 / 2, 0)
        trap.append(dict(strip=s, rest_vs_BF=round(vol(st, bf), 3), rest_vs_head=round(vol(st, head), 3),
                         toward_head_1mm=round(vol(st.translate(cq.Vector(0, -sy * 1.0, 0)), head), 3),
                         toward_far_end_1mm=round(vol(st.translate(u_far * 1.0), bf), 3),
                         outward_1mm_vs_rail=round(vol(st.translate(cq.Vector(1.0, 0, 0)), bf), 3)))
    res['strip_trap'] = trap; print('trap', trap, flush=True)
    # 8 nearest static gaps of the ledges to the context
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    gaps = []
    for k in [q for q in P if q.startswith(('LF', 'LS', 'LB'))]:
        a = P[k]; best = []
        for g, o in hard:
            ba, bo = a.BoundingBox(), o.BoundingBox()
            if ba.xmax + 15 < bo.xmin or bo.xmax + 15 < ba.xmin or ba.ymax + 15 < bo.ymin or bo.ymax + 15 < ba.ymin or ba.zmax + 15 < bo.zmin or bo.zmax + 15 < ba.zmin: continue
            d = BRepExtrema_DistShapeShape(a.wrapped, o.wrapped); d.Perform()
            if d.IsDone(): best.append((round(d.Value(), 2), g))
        gaps.append(dict(part=k, nearest=sorted(best)[:6]))
    res['ledge_gaps'] = gaps; print('gaps', gaps, flush=True)
    # 9 spacers: nearest hard neighbour per site (static 0.5) — vs context minus the plate / electrical plates it stands on (contact faces)
    spg = []
    for k in [q for q in P if q.startswith('SP ')]:
        a = P[k].intersect(box(-500, 500, -500, 500, PT + 0.5, 400)).val() if False else P[k]
        best = []
        bb_ = a.BoundingBox()
        for g, o in hard + [(q, P[q]) for q in band + ['TC1-L', 'TC1-R']]:
            bo = o.BoundingBox()
            if bb_.xmax + 8 < bo.xmin or bo.xmax + 8 < bb_.xmin or bb_.ymax + 8 < bo.ymin or bo.ymax + 8 < bb_.ymin or bb_.zmax + 8 < bo.zmin or bo.zmax + 8 < bb_.zmin: continue
            d = BRepExtrema_DistShapeShape(a.wrapped, o.wrapped); d.Perform()
            if d.IsDone():
                pz = d.PointOnShape1(1).Z(); best.append((round(d.Value(), 2), g, round(pz, 1)))
        spg.append(dict(site=k, nearest=sorted(best)[:6]))
    res['spacer_gaps'] = spg; print('spacer gaps', spg, flush=True)
    res['secs'] = round(time.time() - t0)
    json.dump(res, open(os.path.join(OUT, 'check.json'), 'w'), indent=1, default=str); print('CHECK_DONE', res['secs'], flush=True)

def render():
    import render as R
    P = load_parts(); hw = pickle.load(open(os.path.join(OUT, 'hw.pkl'), 'rb'))
    G = (215 / 255, 217 / 255, 220 / 255); Wc = (238 / 255, 238 / 255, 235 / 255); K = (0.15, 0.15, 0.16); N = (0.75, 0.6, 0.2)
    LC = (0.55, 0.75, 0.95); TP = (0.25, 0.27, 0.30); SPc = (0.95, 0.85, 0.55)
    def col(k):
        if k.startswith('BS-'): return TP
        if k.startswith(('LF', 'LS', 'LB')): return LC
        if k.startswith('SP '): return SPc
        return G if k[:2] in ('BF', 'BM', 'BR') else Wc
    def tess(s, tol=0.25):
        v, t = s.tessellate(tol, 0.3); return dict(P=np.array([p.toTuple() for p in v], float), T=np.array(t, int))
    M = {k: tess(s) for k, s in P.items()}; H = [(n, tess(s, 0.1)) for n, s in hw]
    ctx = []
    try:
        sol = cq.Shape.importBrep(os.path.join(OUT, 'ledge_nb.brep')).Solids(); meta = json.load(open(os.path.join(OUT, 'ledge_nb.json')))
        for (k, n, b), s in zip(meta, sol):
            if k == 'HARD' and (n in ('base', 'wheels', 'dock_shoe') or n.startswith('column')): ctx.append(tess(s, 0.6))
        pl = cq.Workplane('XY', origin=(0, 0, PT - EP.MP.PLATE_T)).polyline(EP.PLATE).close().extrude(EP.MP.PLATE_T).val(); ctx.append(tess(pl, 0.5))
    except Exception as ex: print('ctx render skip', ex)
    CG = (0.62, 0.62, 0.64)
    def items(skip=(), only=None, hw_on=True, ctx_on=False, hwf=None):
        o = [dict(**M[k], color=col(k)) for k in M if k not in skip and (only is None or only(k))]
        if hw_on: o += [dict(**h, color=N if 'DIN' in n or 'nut' in n else K) for n, h in H if (hwf is None or hwf(n, h))]
        if ctx_on: o += [dict(**c, color=CG) for c in ctx]
        return o
    R.shot(items(ctx_on=True), os.path.join(REN, 'ledge_overview.png'), (0.9, -0.75, 0.75), size=(1600, 1200), zoom=1.1,
           labels=['2026-12-07 band rev L: band screwed from outside into printed ledges (blue); lid screws separate; TPU bumper (dark) on BF; square spacers (yellow)'])
    band_off = lambda k: not (k[:2] in ('BF', 'BM', 'BR', 'BS', 'TC', 'DM'))
    R.shot(items(only=band_off, ctx_on=True, hwf=lambda n, h: 'band' not in n and 'dome' not in n and 'screw ' not in n and 'pad' not in n),
           os.path.join(REN, 'ledge_band_off.png'), (0.85, -0.7, 0.9), size=(1600, 1200), zoom=1.15,
           labels=['band, wings and dome off: front ledge LF, side ledges LS, BR side brackets LB (over the dock shoe), nuts dropped in, 14 square spacers'])
    R.shot(items(only=band_off, ctx_on=True, hwf=lambda n, h: 'band' not in n and 'dome' not in n and 'screw ' not in n and 'pad' not in n),
           os.path.join(REN, 'ledge_band_off_rearL.png'), (-0.6, 0.9, 0.7), size=(1600, 1200), zoom=1.0, bounds=[[-260, 220, 40], [220, 340, 300]],
           labels=['left side, band off: LB-L bracket over the dock shoe, LS-L ledge, square spacers at (-145, 278) / (11, 278)'])
    # section through a side ledge screw (BM-L x 140), normal to the band
    x = 140.0
    R.shot(items(skip=('TC1-R',), ctx_on=True), os.path.join(REN, 'ledge_section_side.png'), (-1.0, 0.0, 0.15), size=(1400, 1100), zoom=1.0,
           clip=[(x, 0, 0), (1, 0, 0)], bounds=[[x - 5, 285, 35], [x + 5, 335, 95]],
           labels=['section x 140 (BM-L): M4 x 12 ISO 7380-2 from outside through the band wall into the DIN 934 nut in the LS-L ledge (drop-in slip slot); ledge M6 x 16 to the plate'])
    R.shot(items(skip=('TC1-R',), ctx_on=True), os.path.join(REN, 'ledge_section_seam.png'), (0.0, -1.0, 0.25), size=(1400, 1100), zoom=1.0,
           clip=[(0, 0.0, 0), (0, -1, 0)], bounds=[[370, -20, 25], [420, 20, 80]],
           labels=['section y 0 (front seam): seam screw (nut on the plate) clamps BF-L + BF-R to LF; its flange captures both TPU strip ends (0.5 gap)'])
    R.shot(items(skip=('TC1-R',), ctx_on=True), os.path.join(REN, 'ledge_seam_front.png'), (1.0, -0.25, 0.3), size=(1400, 1100), zoom=1.0,
           bounds=[[390, -40, 25], [420, 40, 85]], labels=['front seam from outside: TPU strips end 0.5 from the seam screw flange; front y +-90 screws above the strip'])
    R.shot(items(skip=('TC1-R',), ctx_on=True), os.path.join(REN, 'ledge_section_LB.png'), (-1.0, 0.0, 0.2), size=(1400, 1100), zoom=1.0,
           clip=[(-165.0, 0, 0), (1, 0, 0)], bounds=[[-170, 270, 40], [-160, 335, 135]],
           labels=['section x -165 (BR-L): LB-L arm over the dock shoe, M4 into its nut above the dock window; column M6 stud + ISO 10511 nyloc on the plate inboard of the shoe'])
    sp = [k for k in P if k.startswith('SP ') and '11,278' in k][0]
    R.shot([dict(**M[sp], color=SPc)] + [dict(**h, color=N if 'nut' in n else K) for n, h in H if '11,278' in n and ('nut' in n or 'set' in n)],
           os.path.join(REN, 'ledge_spacer.png'), (0.9, -0.6, 0.35), size=(1000, 1400), zoom=1.0, ground=False,
           labels=['spacer rev C3: full-height square 24 x 24 column (>= 4.3 mm PETG round each M8 lock nut), d17 foot spigot, bottom nut slot + top drop pocket, set screw in the plate tap'])
    R.shot(items(ctx_on=True), os.path.join(REN, 'ledge_spacer_site.png'), (0.3, -0.9, 0.45), size=(1400, 1100), zoom=1.0, clip=[(0, 278.0 - 0.0, 0), (0, -1, 0)],
           bounds=[[-170, 250, 40], [40, 330, 300]], labels=['section y 278: shelf spacers (-145, 278) / (11, 278) through the U-notched band shelf, wing on top; BM-L ribs in the wing slots'])

FAST = 'fast' in sys.argv
if __name__ == '__main__':
    if 'build' in sys.argv: build()
    if 'check' in sys.argv: check()
    if 'render' in sys.argv: render()
