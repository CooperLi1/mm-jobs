"""soap_wristlid.py rev 2 (2026-12-16 night): CV3_lid, the printed lid over the wrist-pitch motor and the rear of the cable bay at the forearm end.
NEVER RUN (written without a CAD kernel: py_compile, an ast name-order walk, numpy hand checks on the 12-12 arm clouds and the job 62 cover meshes). Notes: out/wrist_lid_notes.md, section rev 2.
Rev 1 (0656e4f1, ran as jobs 55 / 58 / 62) is the outboard half alone; it is still built by INB=C.

WHAT IT IS. One PETG part fixed to the FOREARM (link 3), 1.2 skin, top 0.4 below the wall tops. Three shapes, switch INB:
  INB=A (DEFAULT, the design of record, main 12-16 night): the rev 1 outboard half (y 4.5 .. 40.6: flat top from the top sheet's end x 469.6 to the pitch axis, then a
        quarter drum of outer radius 43.6 down to 1.5 above the axis) PLUS a flat tongue over the rear of the cable bay: x 469.6 .. INB_X1 (485.5), y -40.7 .. 4.5, straight
        front edge, R 3 corners. No inboard drum, no lead slot. Why 485.5: the trimmed keeper A, the J5 plug sleeve, the first 15 mm of the J5 lead and its tie strap are fixed to the fork and reach
        back to x 488.5 / 488.5 / 488.5 / 487.5 at pitch +85 (arm session, out/kp_j5_A/check.json); a lid closed over the whole bay cannot exist while that crossing is above the axis.
  INB=B the full lid as first briefed: flat + quarter drum over y -40.7 .. 40.6 with ONE slot in the drum for the two leads tied at the fork web's rear
        (SLOT_Y0 / SLOT_Y1 / SLOT_TOP_DEG, R 3 corners). Kept as a switch only: it needs pitch capped at +53 or a different J5 lead crossing.
  INB=C the rev 1 shape (outboard half only), with the rev 2 gates.
HOW IT IS HELD (A and B). ONE flanged M3 x 8 into tap T15 in the outboard wall (x 484.0, z 326.0), as rev 1. No screw on the inboard wall (T16 stays unused: the inboard
fork leg passes 3.01 from that wall). Positive keys instead, engaged by the way the lid goes on (down, then 2.3 back):
  - ONE tongue under the END of the forearm's top sheet (underside z 331.45) on the outboard half: y 23.0 .. 32.5, 2.0 under the sheet end x 469, clear of the sheet's bend
    to the outboard wall (the ordered sheet has a bend radius that arm_v2b does not draw: 8.4 kept from the wall's inner face). It stops the rear edge lifting and, with the
    bridge, the lid turning about its one screw. An INBOARD tongue was drawn and dropped: the only place under the sheet outside the two re-tied leads + 3 is y -35.9 .. -33.1,
    which is inside the bend of the sheet's inboard lip.
  - a rear rib under the inboard plate's rear edge (x 469.6 .. 471.6, down to the sheet's underside level 331.45, so it hangs no lower than the sheet it continues): it is the
    beam that carries the inboard plate from the outboard half;
  - the bridge through the outboard wall's bend-relief slot (now 4.0 long in a 7.0 slot: it needs the 2.3 of travel) and the ear on the wall's outer face;
  - a lip inside the inboard wall (0.3) and the rear edge on the sheet end face (0.6 nominal; the screw hole sets x).
  The screw stops the lid sliding forward off the tongue. Nothing snaps. What is NOT positively keyed: the FAR (inboard) edge of the inboard plate in z. It is a 45 mm
  cantilever of a 1.2 plate + rear rib + wall lip from the outboard half (hand: about 1 mm per N at the far corner). No rib is allowed under the plate itself (bodies up to
  z 332.6 and cables up to z 331.6 pass below). The clean fix needs main's word: see the notes ("at risk": a headless M3 set screw in T16 as a pin).
NOTCH: rev 1 cut the lid back over loop J4b (the lead lying on the pitch motor can, top at z 337.0 at pitch +30 in the 12-13 loop data). With INB=A / B the notch would cut
the inboard part off the outboard half, so NOTCH defaults to 0 there and the cable gates say what the loops do; INB=C keeps NOTCH=1.

ENVELOPE GATES (new). Fork-fixed bodies read from files: KEEPER_STEP (default: the trimmed keeper A, v2_arm_r14/out/kp_j5_A/KP_J5A_L.step ad1f06f0; the released one is
v2_arm_r14/out/prints_extra/KP_J5_PETG_qty1_L_b4relief.step dca04caf and must FAIL), the plug + cap
envelope CP_J5 of arm_v2b, and ENV_STEPS (comma list of extra STEP files in the arm frame at home, link 4: plug sleeve, lead stub; arm_v2b has neither). Per y band the
script prints the largest radius about the pitch axis, the rearmost x reached at lid height, the highest z reached under the inboard flat and the clearance to the lid.
Cables: LOOPS = a folder of loop .npz files that replace the same-named ones of v2_arm_r14/diag/loops; DROPFIX = comma list of fixed-run name starts to leave out.
Without LOOPS the cable rows are printed for the OLD route and the cable gates are NOT EVALUATED (listed, never True).

Env: INB=A|B|C, INB_X1, NOTCH, TONGUE=0 (no rear tongues: straight drop, rev 1 bridge), HOOK=1 (a 0.84 strip over the inboard wall top as a rest against pushing down; hand 2.15 to the fork at +87; it stands above the lid top, so the
lid no longer prints flat: off by default), SLOT_Y0 / SLOT_Y1 / SLOT_TOP_DEG (B), ASM_Q4 (pitch at which the lid goes on / off, default -60), KEEPER_STEP, ENV_STEPS, LOOPS, DROPFIX,
TAPOX / TAPOZ, SEAT, CBORE, Y0, YN, XNE, SW=0 (build + own rows only), NOARM=1 (lid only).
Run: python3 -u soap_wristlid.py   (after the forearm and wrist cover STEPs are in out/soap). Exit: 0 all gates true, 2 a gate false, 3 not one valid solid."""
import os, sys, json, math, time, hashlib, io, contextlib, itertools, glob
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(HERE, 'out', 'soap'); os.makedirs(BASE, exist_ok=True)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
t0 = time.time(); REV = 2
TAP_OUT = dict(name='T15 outboard wall', x=float(os.environ.get('TAPOX', 484.0)), z=float(os.environ.get('TAPOZ', 326.0)), y_outer=45.65, y_inner=40.90)
TAP_IN = dict(name='T16 inboard wall', x=484.0, z=326.0, y_outer=-45.75, y_inner=-41.00)
print('TAPS used by this script:', TAP_OUT, '| NOT used:', TAP_IN, flush=True)
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script soap_wristlid.py md5', SMD5, 'rev', REV, flush=True)
INB = os.environ.get('INB', 'A').upper()
if INB not in ('A', 'B', 'C'): print('INB must be A, B or C'); sys.exit(3)
NOARM = bool(os.environ.get('NOARM')); SW = os.environ.get('SW', '1') != '0'; CBORE = os.environ.get('CBORE', '1') != '0'
NOTCH = os.environ.get('NOTCH', '1' if INB == 'C' else '0') != '0'
TONGUE = os.environ.get('TONGUE', '0' if INB == 'C' else '1') != '0'
HOOK = os.environ.get('HOOK', '0') == '1' and INB != 'C'
if NOTCH and INB != 'C': print('NOTCH=1 with INB=%s would cut the inboard part off the outboard half: NOTCH set to 0' % INB, flush=True); NOTCH = False
def log(*a): print(*a, round(time.time() - t0), 's', flush=True)
if NOARM:
    import cadquery as cq; P = {}; g = {}; MD5 = 'noarm'; posed_one = None
else:
    os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}
    try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
    except SystemExit: pass
    cq = g['cq']; P = g['P']; posed_one = g['posed_one']
    MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]
log('arm', MD5, '| INB', INB, '| NOTCH', NOTCH, '| TONGUE', TONGUE, '| HOOK', HOOK)
RES = dict(script_md5=SMD5, rev=REV, arm=MD5, INB=INB, taps=dict(used=TAP_OUT, unused=TAP_IN)); NOTES = []
def note(s): NOTES.append(s); print('NOTE', s, flush=True)
def dump(): json.dump(RES, open(os.path.join(BASE, 'soap_wristlid.json'), 'w'), indent=1, default=str)

# ---- numbers of the arm, each read from arm_v2b (K-RECALLNUM1); the fallbacks are r14 96658724
ARMN = {}
def armv(k, d):
    v = g.get(k, d)
    if not NOARM and k not in g: note('arm_v2b has no variable %s: fallback %s used' % (k, d))
    ARMN[k] = float(v); return float(v)
X4 = armv('X4', 509.0); Z4 = armv('Z4', 292.2); HF = armv('HF', 44.0); FWE = armv('FWE', X4 - 40.0); RWR = armv('RWR', 7.0); SKE = armv('SKE', X4 - 42.0)
FO0 = armv('fo0', 40.90); FO1 = armv('fo1', 45.65)             # outboard wall, inner / outer face
FI0 = armv('fi0', -45.75); FI1 = armv('fi1', -41.00)           # inboard wall, outer / inner face
T3 = armv('T3', 4.75); RD3 = armv('rd3', 11.7); XW = armv('XW', HF + 2.0)
WT = Z4 + HF                                                   # wall top edge 336.2
ZWU = WT - T3                                                  # underside of the top sheet 331.45
YREL = FI1 + RD3                                               # the top sheet's inboard corner relief: the sheet edge is x SKE for y < YREL, x FWE beyond
YLIP = FI1 + T3                                                # inner face of the top sheet's inboard lip (the lip ends at x SKE)
print('ARM numbers (arm_v2b %s):' % MD5, json.dumps(ARMN), '| derived: wall top', WT, 'sheet underside', ZWU, 'corner relief y <', round(YREL, 2), 'x', SKE, '..', FWE, '| lip inner face y', round(YLIP, 2), flush=True)
if abs(FO1 - TAP_OUT['y_outer']) > 0.011 or abs(FO0 - TAP_OUT['y_inner']) > 0.011: note('outboard wall faces of arm_v2b (%.2f / %.2f) differ from the tap record (%.2f / %.2f)' % (FO0, FO1, TAP_OUT['y_inner'], TAP_OUT['y_outer']))
if not NOARM and not any(k in g for k in ('T15', 'TAP15', 'T15X')): note('arm_v2b.py %s carries no T15 / T16: the tap is modelled here from the arm session numbers (no hole in the wall solid; the screw is a body of this script)' % MD5)

# ---- lid numbers
RO = 43.6                      # outer level of the D outline (flat: height over the axis; drum: radius). The fork cross-plate's rear face sweeps at radius XW (46.0) -> 2.4
T = 1.2                        # skin
XA = FWE + 0.6                 # rear edge: 0.6 in front of the top sheet's end face
Y1 = FO0 - 0.3                 # outboard edge, 0.3 inside the wall's inner face
Y0 = float(os.environ.get('Y0', 4.5))      # inboard edge of the outboard half (rev 1)
YI = FI1 + 0.3                 # inboard edge of the inboard part, 0.3 inside the inboard wall's inner face
INB_X1 = float(os.environ.get('INB_X1', 485.5))          # A: front edge of the inboard flat. Fork-fixed parts at pitch +85 (arm session): keeper A 488.51, sleeve 488.5, J5 lead 488.51, its tie strap 487.5 -> 485.5 leaves the strap 2.0
RC = 3.0                       # plan corner radius of the inboard flat and of the lead slot
YN = float(os.environ.get('YN', 18.0)); XNE = float(os.environ.get('XNE', X4 + 10.0))    # rev 1 notch (INB=C)
ZLOW = Z4 + 1.5                # lower front edge of the drum
ZU = Z4 + RO - T               # underside of the flat: 334.6
LIPD = 3.6; LIPW = 1.2         # stiffening lips: down to level 40.0, 1.2 wide
LIPD_IN = 3.2                  # lips of the inboard drum (B): level 40.4, 2.4 over a keeper held inside radius 38
GE = 0.1; TE = 1.0             # ear to the wall face; ear plate
SEAT = float(os.environ.get('SEAT', 2.5))  # plastic under the screw head
SCR = dict(d=3.0, L=8.0, L_tol=0.29, head_d=6.9, head_k=1.65, hole=3.4, name='M3 x 8 flanged button head, ISO 7380-2, McMaster 97654A675, 2 mm hex key')
BOSS_D = 9.2; CB_D = 7.5; CB_H = SCR['head_k'] + 0.1        # rev 2: boss 9.1 -> 9.2, counterbore rim 0.85 (K-TWOLINE1: 0.84 at a screw seat)
ENG = 2.0; SLIDE = (ENG + 0.3) if TONGUE else 0.0            # tongue engagement under the sheet; travel of the lid along -x after it is down
TGT = 1.5; ZT1 = ZWU - 0.3; ZT0 = ZT1 - TGT                  # tongue: 1.5 thick, 0.3 under the sheet (sheet .187 +- 0.23 assumed: 0.07 left at the thickest)
TGR = 2.4                                                    # riser from the skin down to the tongue, x XA .. XA + 2.4
BENDK = 8.4                                                  # kept from a wall's inner face under the sheet: bend radius of the ordered .187 sheet (not drawn in arm_v2b; .250 has R 6.35) + 2
TOY = (FO0 - BENDK - 9.5, FO0 - BENDK)                       # outboard tongue, y 23.0 .. 32.5
RIBX = 2.0                                                   # rear rib under the inboard plate: x XA .. XA + 2, bottom at the sheet underside level
LEAD_D = 6.2; LEAD_CL = 3.0; TIE_Y = (-27.0, -18.2)          # the two leads re-tied at the fork web's rear (arm session): diameter assumed 6.2 each, 3 to a cable
TIY = (YLIP + 0.35, TIE_Y[0] - LEAD_D / 2.0 - LEAD_CL)       # NOT BUILT: the only inboard tongue place outside the leads + 3 (-35.9 .. -33.1) lies inside the lip bend (needs y > 0.0)
KX = (FWE + 0.35, FWE + RWR - 0.35 - SLIDE)                  # bridge in the wall's bend-relief slot (x FWE .. FWE + 7): 0.35 behind, 0.35 in front when the lid sits SLIDE forward
KZ0 = 325.0
ZE = Z4 + RO - 2.0             # top of everything outside the wall's mid plane (the outboard fork-leg cover passes above)
TX, TZ = TAP_OUT['x'], TAP_OUT['z']
ENOSE = 5.0 if TONGUE else 6.0 # ear nose ahead of the tap: 1 shorter with the tongues (the lid stands SLIDE forward on its way down; pitch motor screw head at x 492.5)
EARP = [(KX[0], ZE), (KX[1], ZE), (TX + ENOSE, TZ + 3.5), (TX + ENOSE, TZ - 3.5), (TX + 2.5, TZ - 6.0), (TX - 6.0, TZ - 6.0), (KX[0], TZ)]
# lead slot of INB=B: y = tie positions -+ (lead radius + 3); top = highest angle of the tied lead centre about the pitch axis + lead radius + 3 at the drum radius
_tie_r = math.hypot(XW - LEAD_D / 2.0, 257.0 - Z4); _tie_a0 = math.degrees(math.atan2(257.0 - Z4, XW - LEAD_D / 2.0))
SLOT_Y0 = float(os.environ.get('SLOT_Y0', TIE_Y[0] - LEAD_D / 2.0 - LEAD_CL)); SLOT_Y1 = float(os.environ.get('SLOT_Y1', TIE_Y[1] + LEAD_D / 2.0 + LEAD_CL))
SLOT_TOP_DEG = float(os.environ.get('SLOT_TOP_DEG', math.ceil(_tie_a0 + 87.0 + math.degrees((LEAD_D / 2.0 + LEAD_CL) / RO))))
ASM_Q4 = float(os.environ.get('ASM_Q4', -60.0))
RES['numbers'] = dict(INB=INB, RO=RO, T=T, XA=XA, Y0=Y0, Y1=Y1, YI=YI, INB_X1=INB_X1, RC=RC, YN=YN, XNE=XNE, NOTCH=NOTCH, ZLOW=ZLOW, ZU=ZU, ZE=ZE, LIPD=LIPD, LIPD_IN=LIPD_IN, LIPW=LIPW, TE=TE, SEAT=SEAT,
                      CBORE=CBORE, BOSS_D=BOSS_D, KX=KX, KZ0=KZ0, EARP=EARP, TONGUE=TONGUE, ENG=ENG, SLIDE=SLIDE, tongue_z=(ZT0, ZT1), tongue_out_y=TOY, inboard_tongue='not built: y %.1f .. %.1f is inside the lip bend (clear from y %.1f)' % (TIY[0], TIY[1], YLIP + BENDK), rib=dict(x=(XA, XA + RIBX), z0=ZWU), HOOK=HOOK, ASM_Q4=ASM_Q4,
                      lead_assumed=dict(d=LEAD_D, clearance=LEAD_CL, tie_y=TIE_Y, tie_radius=round(_tie_r, 1), tie_angle_home=round(_tie_a0, 1)),
                      slot=dict(y0=SLOT_Y0, y1=SLOT_Y1, top_deg=SLOT_TOP_DEG, built=INB == 'B'), screw=SCR)
print('LID numbers', json.dumps(RES['numbers']), flush=True)
print('LEADS assumed (INB=B slot, inboard tongue): 2 leads d %.1f tied at y %s on the web rear (radius %.1f, %.1f deg at home, %.1f at pitch +87), %.1f to a cable -> slot y %.1f .. %.1f, top %.0f deg%s'
      % (LEAD_D, TIE_Y, _tie_r, _tie_a0, _tie_a0 + 87.0, LEAD_CL, SLOT_Y0, SLOT_Y1, SLOT_TOP_DEG, '' if INB == 'B' else ' (not built: INB=%s)' % INB), flush=True)

V = cq.Vector
def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def ycyl(r, x, z, y0, y1): return cq.Solid.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))
def zcyl(r, x, y, z0, z1): return cq.Solid.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))
def fuse(a, *bs):
    for b in bs: a = a.fuse(b)
    return a.clean()
def dsol(r, y0, y1, xa):
    """the D outline filled, level r: a block from xa to the axis up to r over the axis + the cylinder of radius r about the axis"""
    return box(xa, X4, y0, y1, Z4 - 6.0, Z4 + r).fuse(ycyl(r, X4, Z4, y0, y1))
def ring(r_out, r_in, y0, y1):
    """the D shell between two levels, y0 .. y1, cut to the lid's extent (x >= XA, z >= ZLOW)"""
    s = dsol(r_out, y0, y1, XA - 8.0).cut(dsol(r_in, y0 - 1.0, y1 + 1.0, XA - 9.0))
    return s.intersect(box(XA, X4 + r_out + 1.0, y0 - 0.5, y1 + 0.5, ZLOW, Z4 + r_out + 1.0))
BIG = (Z4 - 10.0, Z4 + RO + 2.0)
def slot_cutter():
    """INB=B: everything of the drum below the radial line at SLOT_TOP_DEG, y SLOT_Y0 .. SLOT_Y1; the two top corners R 3 (seen along the radius)"""
    c = cq.Workplane('XY').box(45.0, SLOT_Y1 - SLOT_Y0, 60.0, centered=False).translate((X4 + 12.0, SLOT_Y0, Z4 - 60.0))
    try: c = c.edges('|X and >Z').fillet(RC)
    except Exception as e: note('slot corner R 3 failed (square corners built): ' + str(e)[:60])
    c = c.val(); best = None
    for sg in (-1.0, 1.0):                                                     # the turn that lifts +x towards +z (checked on the result, not assumed)
        r_ = c.rotate(V(X4, 0, Z4), V(X4, 1, Z4), sg * SLOT_TOP_DEG); cc = r_.Center()
        if cc.x > X4 and (best is None or cc.z > best[0]): best = (cc.z, r_)
    return best[1]
def build():
    lips = []; extra = []
    if INB == 'C':
        lid = ring(RO, RO - T, Y0, Y1)
        if NOTCH: lid = lid.cut(box(XA - 1.0, XNE, Y0 - 1.0, YN, *BIG))
        lips.append(ring(RO - T + 0.05, RO - LIPD, Y1 - LIPW, Y1))
        if NOTCH:
            lips.append(ring(RO - T + 0.05, RO - LIPD, YN, YN + LIPW).intersect(box(XA - 1.0, XNE + LIPW, YN - 1.0, YN + LIPW + 1.0, *BIG)))
            lips.append(ring(RO - T + 0.05, RO - LIPD, Y0, YN + LIPW).intersect(box(XNE, XNE + LIPW, Y0 - 1.0, YN + LIPW + 1.0, *BIG)))
            lips.append(ring(RO - T + 0.05, RO - LIPD, Y0, Y0 + LIPW).intersect(box(XNE, X4 + RO + 2.0, Y0 - 1.0, Y0 + LIPW + 1.0, *BIG)))
        else: lips.append(ring(RO - T + 0.05, RO - LIPD, Y0, Y0 + LIPW))
    elif INB == 'A':
        lid = ring(RO, RO - T, Y0, Y1)
        z0_, z1_ = ZU, Z4 + RO
        flat = box(XA, INB_X1 - RC, YI, Y0 + 0.05, z0_, z1_).fuse(box(XA, INB_X1, YI + RC, Y0 + 0.05, z0_, z1_)).fuse(zcyl(RC, INB_X1 - RC, YI + RC, z0_, z1_))     # front inboard corner R 3
        web_ = box(INB_X1 - 0.05, INB_X1 + RC, Y0 - RC, Y0 + 0.05, z0_, z1_).cut(zcyl(RC, INB_X1 + RC, Y0 - RC, z0_ - 1.0, z1_ + 1.0))                              # inside corner R 3 to the outboard half
        extra += [flat, web_]
        lips.append(ring(RO - T + 0.05, RO - LIPD, Y1 - LIPW, Y1))                                                                     # outboard lip, whole length
        lips.append(ring(RO - T + 0.05, RO - LIPD, Y0, Y0 + LIPW).intersect(box(INB_X1 + RC, X4 + RO + 2.0, Y0 - 1.0, Y0 + LIPW + 1.0, *BIG)))   # inboard edge of the outboard half, ahead of the tongue plate
        lips.append(box(XA, INB_X1 - RC, YI, YI + LIPW, Z4 + RO - LIPD, ZU + 0.05))                                                    # lip inside the inboard wall
    else:
        lid = ring(RO, RO - T, YI, Y1).cut(slot_cutter())
        lips.append(ring(RO - T + 0.05, RO - LIPD, Y1 - LIPW, Y1))
        lips.append(ring(RO - T + 0.05, RO - LIPD_IN, YI, YI + LIPW))
        for ya, yb in ((SLOT_Y0 - LIPW, SLOT_Y0), (SLOT_Y1, SLOT_Y1 + LIPW)):                                                          # beads along the slot sides (drum part only)
            lips.append(ring(RO - T + 0.05, RO - LIPD_IN, ya, yb).intersect(box(X4 + 2.0, X4 + RO + 2.0, ya - 1.0, yb + 1.0, *BIG)))
    if TONGUE:                                                                                                                         # riser + finger under the sheet end (outboard half)
        extra.append(box(XA, XA + TGR, TOY[0], TOY[1], ZT0, ZU + 0.05).fuse(box(FWE - ENG, XA + 0.05, TOY[0], TOY[1], ZT0, ZT1)))
    if INB != 'C': extra.append(box(XA, XA + RIBX, YI, Y0 + 0.05, ZWU, ZU + 0.05))                                                     # rear rib of the inboard part
    if HOOK: extra.append(box(XA, INB_X1 - RC, FI0 + 0.3, YI + LIPW, WT + 0.2, WT + 1.04).fuse(box(XA, INB_X1 - RC, YI, YI + LIPW, ZU, WT + 1.04)))   # only with HOOK=1: strip over the inboard wall top
    key = box(KX[0], KX[1], Y1 - LIPW, FO1 - 0.6, KZ0, Z4 + RO).fuse(box(KX[0], KX[1], FO1 - 0.7, FO1 + GE + TE, KZ0, ZE))   # through the relief slot, from the lip to the ear; lower outside
    ear = cq.Workplane('XZ').polyline(EARP).close().extrude(TE).val()
    bb = ear.BoundingBox(); ear = ear.translate(V(0, FO1 + GE - bb.ymin, 0))   # whichever way the plane extrudes: put it at y FO1 + GE .. + TE
    bh = SEAT + (CB_H if CBORE else 0.0)
    boss = ycyl(BOSS_D / 2.0, TX, TZ, FO1 + GE, FO1 + GE + bh)
    lid = fuse(lid, *extra, *lips, key, ear, boss)
    lid = lid.cut(ycyl(SCR['hole'] / 2.0, TX, TZ, FO1 - 1.0, FO1 + GE + bh + 1.0))
    if CBORE: lid = lid.cut(ycyl(CB_D / 2.0, TX, TZ, FO1 + GE + SEAT, FO1 + GE + bh + 1.0))
    return lid
lid = build()
YSEAT = FO1 + GE + SEAT                                                        # head seat plane
screw = ycyl(SCR['head_d'] / 2.0, TX, TZ, YSEAT + 0.02, YSEAT + SCR['head_k']).fuse(ycyl(SCR['d'] / 2.0, TX, TZ, YSEAT - SCR['L'], YSEAT + 0.03))   # nominal, head 0.02 off its seat
tool = ycyl(3.0, TX, TZ, YSEAT + SCR['head_k'] + 0.6, YSEAT + SCR['head_k'] + 50.6)          # 2 mm key with a d6 x 50 handle envelope, from outboard

# ---- one valid solid, volume, tolerance, export (K-KERNELVOL1: mesh volume, not the kernel's)
def meshvol(s, tol=0.005, ang=0.05):
    vs, ts = s.tessellate(tol, ang); v = np.array([(p.x, p.y, p.z) for p in vs], float); t = np.array(ts, int)
    return float(np.einsum('ij,ij->i', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6.0)
def tolmax(s):
    try:
        from OCP.BRep import BRep_Tool
        return round(max([BRep_Tool.Tolerance_s(x.wrapped) for x in s.Vertices()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Edges()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Faces()]), 6)
    except Exception as e: return 'failed: ' + str(e)[:60]
def bbl(b): return [round(v_, 2) for v_ in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
sol = lid.Solids(); nsol = len(sol); valid = bool(lid.isValid()); mv = meshvol(lid); tm = tolmax(lid)
if nsol != 1:
    for i_, s_ in enumerate(sol): print('  STRAY solid', i_, bbl(s_.BoundingBox()), round(s_.Volume(), 2), flush=True)
RES['parts'] = dict(CV3_lid=dict(solids=nsol, valid=valid, vol_mesh_mm3=round(mv, 3), vol_kernel_mm3=round(float(lid.Volume()), 3), g_PETG=round(mv / 1000.0 * 1.27, 2), tol_max=tm, bbox=bbl(lid.BoundingBox())))
print('SOLID CV3_lid', RES['parts']['CV3_lid'], flush=True)
print('SOLIDTOL CV3_lid', tm, 'ok' if isinstance(tm, float) and tm <= 0.01 else 'LOOSE', flush=True)
lid.exportStep(os.path.join(BASE, 'CV3_lid.step'))
try: cq.exporters.export(cq.Workplane(obj=lid), os.path.join(BASE, 'CV3_lid.stl'), tolerance=0.01, angularTolerance=0.1)
except Exception as e: note('STL export failed: ' + str(e)[:80])
screw.exportStep(os.path.join(BASE, 'CV3_lid_ref_screw.step'))
try:
    _m = lid.mirror('XZ'); cq.exporters.export(cq.Workplane(obj=_m), os.path.join(BASE, 'CV3_lid_R.stl'), tolerance=0.01, angularTolerance=0.1)
    print('mirrored (right arm) CV3_lid_R.stl: valid', bool(_m.isValid()), 'mesh volume', round(abs(meshvol(_m)), 3), flush=True)
except Exception as e: note('mirrored STL failed: ' + str(e)[:80])
log('lid built')
G = {}; NOTEVAL = {}                                                            # gates; gates that could not be evaluated (name -> why): never counted as True
G['one_valid_solid'] = bool(nsol == 1 and valid)
_seatw = (BOSS_D - CB_D) / 2.0 if CBORE else 9.9
G['walls_ge_0p84'] = bool(round(min(T, TE, LIPW, TGT if TONGUE else 9.9, _seatw, (BOSS_D - SCR['hole']) / 2.0), 3) >= 0.84)
print('MINWALL skin %.2f | ear %.2f | lips %.2f | boss wall round the hole %.2f%s%s | need 0.84 (K-TWOLINE1)' % (T, TE, LIPW, (BOSS_D - SCR['hole']) / 2.0, (' | counterbore rim %.2f' % _seatw) if CBORE else '',
      (' | tongue %.2f thick, %.2f wide' % (TGT, TOY[1] - TOY[0])) if TONGUE else ''), flush=True)
if TONGUE:
    print('TONGUE under the top sheet end (underside z %.2f): outboard half y %.1f .. %.1f, tip x %.2f (sheet end x %.1f), top z %.2f, %.1f under, %.1f from the outboard wall (bend) | travel %.1f | inboard tongue NOT built: '
          'free of the leads + 3 only at y %.2f .. %.2f, the lip bend needs y > %.2f' % (ZWU, TOY[0], TOY[1], FWE - ENG, FWE, ZT1, ENG, FO0 - TOY[1], SLIDE, TIY[0], TIY[1], YLIP + BENDK), flush=True)
if INB != 'C':
    _I = RIBX * (ZU + T - ZWU) ** 3 / 12.0; _L = Y0 - YI
    print('FAR EDGE not keyed in z: inboard plate %.1f x %.1f, rear rib %.1f x %.2f (I %.1f mm4) -> about %.2f mm per N at the far corner (E 2000 MPa, cantilever from y %.1f; the wall lip and the skin not counted)'
          % (_L, INB_X1 - XA if INB == 'A' else X4 - XA, RIBX, ZU + T - ZWU, _I, _L ** 3 / (3.0 * 2000.0 * _I), Y0), flush=True)

# ---- the screw row with its tolerances (K-STACKTOL1): wall .187 = 4.75 (the tap record), sheet +-0.23 assumed (SCS .187 5052), ear print +-0.15, screw length js15 +-0.29
WALL = TAP_OUT['y_outer'] - TAP_OUT['y_inner']; WTOL = 0.23; PTOL = 0.15
def srow(L_, seat_, wall_):
    under = L_ - seat_ - GE; eng = min(under, wall_); tip = under - wall_
    return dict(thread_in_wall=round(eng, 2), tip_past_inner_face=round(tip, 2))
nom = srow(SCR['L'], SEAT, WALL)
w_eng = min(srow(SCR['L'] - SCR['L_tol'], SEAT + PTOL, w_)['thread_in_wall'] for w_ in (WALL - WTOL, WALL + WTOL))        # shortest screw on the thickest seat
w_tip = srow(SCR['L'] + SCR['L_tol'], SEAT - PTOL, WALL - WTOL)['tip_past_inner_face']                                 # longest screw, thinnest seat, thinnest wall (GE closed: + 0.1)
w_tip = round(w_tip + GE, 2)
head_proud = 0.0 if CBORE else SCR['head_k']
SROW = dict(screw=SCR['name'], tap=TAP_OUT, seat=SEAT, nominal=nom, worst_thread_in_wall=round(w_eng, 2), need_thread=4.5, worst_tip_past_inner_face=w_tip, tip_limit=1.5,
            motor_can_behind_inner_face=2.5, worst_tip_to_can=round(2.5 - w_tip, 2), head_top_y=round(YSEAT + SCR['head_k'], 2), head_proud_of_seat=head_proud,
            head='SUNK 0.1 in a counterbored d%.1f boss (outer face y %.2f)' % (BOSS_D, YSEAT + CB_H) if CBORE else 'NOT sunk (CBORE=0): it stands 1.65 on the 2.5 seat')
G['screw_thread_ge_4p5_worst'] = bool(w_eng >= 4.5); G['screw_tip_le_1p5_worst'] = bool(w_tip <= 1.5)
print('STACKTOL lid screw:', json.dumps(SROW), flush=True); RES['screw_row'] = SROW
print('plate screws (lid): ONE screw. nominal %s | worst thread %.2f (need 4.5; the wall alone is %.2f +- %.2f, so the thinnest wall sets it) | worst tip past the inner face %.2f (limit 1.5, can at 2.5)' % (nom, w_eng, WALL, WTOL, w_tip), flush=True)
ORDER = ('INSTALL: 1 pitch the fork DOWN to %g or lower (at the home pose the fork cross-plate stands 2.4 in front of the lid and the outer fork-leg cover roof reaches over it: the lid does not go on there). '
         '2 lower the lid %.1f FORWARD of its place: the bridge enters the outboard wall slot, the ear goes outside the wall, the lips inside both walls. '
         '3 push it back %.1f until the rear edge meets the top sheet end: the tongue goes under the sheet. 4 ONE flanged M3 x 8 from outboard, 2 mm key. '
         '| REMOVE: fork down to %g, screw out, pull forward %.1f, lift. | Fork-leg covers: the gate takes the outer one as removed; the row below says whether the lid also passes with it on. '
         'The forearm cover halves slide off sideways with the lid in place.') % (ASM_Q4, SLIDE, SLIDE, ASM_Q4, SLIDE) if TONGUE else \
        ('INSTALL: fork pitched to %g or lower; lower the lid straight down, ONE flanged M3 x 8 from outboard. | REMOVE: screw out, lift straight up.' % ASM_Q4)
print('ORDER', ORDER, flush=True); RES['order'] = ORDER
if NOARM:
    RES['gates'] = G; dump(); print('done (NOARM=1: lid only, nothing checked against the arm)', flush=True); sys.exit(0 if all(G.values()) else 3 if not G['one_valid_solid'] else 2)

# ---- sampling and poses (as soap_wrist.py)
def sample(s, sp, tol=0.1, ang=0.2):
    v, t = s.tessellate(tol, ang); V_ = np.array([[p.x, p.y, p.z] for p in v], float).reshape(-1, 3); T_ = np.array(t, int).reshape(-1, 3)
    if len(T_) == 0: return V_
    A_, B_, C_ = V_[T_[:, 0]], V_[T_[:, 1]], V_[T_[:, 2]]
    L = np.maximum.reduce([np.linalg.norm(B_ - A_, axis=1), np.linalg.norm(C_ - B_, axis=1), np.linalg.norm(A_ - C_, axis=1)]); n = np.clip(np.ceil(L / sp), 1, 150).astype(int)
    out = [V_]
    for k in np.unique(n):
        if k == 1: continue
        m = n == k; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); mk = (i + j) <= k; u = i[mk] / k; w = j[mk] / k
        out.append((A_[m][:, None, :] * (1 - u - w)[None, :, None] + B_[m][:, None, :] * u[None, :, None] + C_[m][:, None, :] * w[None, :, None]).reshape(-1, 3))
    return np.vstack(out)
_XF = {}
def xform(li, q):
    key = (li, tuple(sorted((j, round(v, 4)) for j, v in q.items() if v)))
    if key not in _XF:
        o = np.array(posed_one(cq.Vertex.makeVertex(0, 0, 0), li, q).Center().toTuple())
        R_ = np.column_stack([np.array(posed_one(cq.Vertex.makeVertex(*e), li, q).Center().toTuple()) - o for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))])
        _XF[key] = (R_, o)
    return _XF[key]
def fw_all(q2, q3, q4, q5=0.0, q6=0.0):
    """firmware coupled limits, the same expression as soap_wrist.py fw_all"""
    return not ((q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130) or (q3 < -140 and q4 < 30) or (q3 < -105 and (q4 < 0 or abs(q5) > 60)) or (abs(q5) >= 40 and q4 < -30) or (q5 < -88 and 75 <= q6 <= 110))
Q4S = (-89.0, 86.0)            # soft limits -88 / +85 and 1 deg of overshoot (soap_wrist.py Q4S): the GATED range
Q4G = np.unique(np.r_[np.arange(Q4S[0], Q4S[1] + 1e-9, 1.0), 0.0, 87.0])        # + 87: printed as a margin row, gated for the bodies of arm_v2b and the covers as in rev 1
Q5G = (-90.0, -45.0, 0.0, 45.0, 90.0); Q6G = (-135.0, 0.0, 135.0)

# ---- neighbours: every arm body, the exported covers
INPUTS = {}; MISSING = []
def fmd5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
def opt(name, path):
    if not os.path.exists(path): print('  !! MISSING input (inputs_complete False):', name, path, flush=True); MISSING.append(name); INPUTS[name] = dict(path=path, missing=True); return None
    s_ = cq.importers.importStep(path).val(); INPUTS[name] = dict(md5=fmd5(path), bbox=bbl(s_.BoundingBox())); print('  input', name, INPUTS[name], flush=True); return s_
NB = {}; NBS = {}                                                              # name -> (points at home, link, kind); name -> solid
for k, (s_, li, kind) in P.items():
    if k == 'GRIP' or li < 3: continue
    NB[k] = (sample(s_, 1.0), li, kind); NBS[k] = s_
for nm, li in (('CV3_out', 3), ('CV3_in', 3), ('CV4_out', 4), ('CV4_in', 4), ('CV5_L', 5), ('CV5_R', 5)):
    s_ = opt(nm, os.path.join(BASE, nm + '.step'))
    if s_ is not None: NB[nm] = (sample(s_, 1.0, 0.05, 0.1), li, 'cover'); NBS[nm] = s_
# ---- fork-fixed ENVELOPE bodies read from files (link 4, arm frame at home)
KEEPER_STEP = os.environ.get('KEEPER_STEP', os.path.normpath(os.path.join(os.path.dirname(ARM), 'out', 'kp_j5_A', 'KP_J5A_L.step')))
ENVB = {}                                                                      # name -> points at home
_ks = opt('KEEPER_STEP ' + os.path.basename(KEEPER_STEP), KEEPER_STEP)
if _ks is not None:
    ENVB['keeper ' + os.path.basename(KEEPER_STEP)] = sample(_ks, 0.7, 0.05, 0.1)
    if 'KP_J5' in NB: NB['KP_J5'] = (NB['KP_J5'][0], 4, 'replaced'); note('the keeper body KP_J5 built by arm_v2b %s is REPLACED in the gates by KEEPER_STEP %s (md5 %s); its own row is printed, not gated' % (MD5, KEEPER_STEP, fmd5(KEEPER_STEP)))
if 'CP_J5' in NB: ENVB['CP_J5 (J5 plug + cap envelope of arm_v2b)'] = NB['CP_J5'][0]
else: note('arm_v2b has no body CP_J5 (J5 plug envelope): not in the envelope rows')
for _p in [p_ for p_ in os.environ.get('ENV_STEPS', '').split(',') if p_.strip()]:
    _es = opt('ENV_STEPS ' + os.path.basename(_p.strip()), _p.strip())
    if _es is not None: ENVB['file ' + os.path.basename(_p.strip())] = sample(_es, 0.7, 0.05, 0.1)
if not os.environ.get('ENV_STEPS'): note('ENV_STEPS not given: the plug SLEEVE (PS3), the first 15 mm of the J5 LEAD and its TIE STRAP are not bodies of arm_v2b and are NOT in the envelope rows (arm session numbers at pitch +85: sleeve x 488.5, lead 488.51, strap 487.5)')
G['inputs_complete'] = not MISSING; RES['inputs'] = INPUTS
note('the fork-leg cover screws are not in the cover STEPs: they sit on the outer faces of the fork legs (y > 69 outboard, y < -55 inboard), 19 mm or more to the side of this lid; not swept here')
LP = sample(lid, 0.5, 0.03, 0.1); SP = sample(screw, 0.4, 0.03, 0.1); TP = sample(tool, 0.8)
TREE = dict(lid=cKDTree(LP), screw=cKDTree(SP)); BB = dict(lid=(LP.min(0), LP.max(0)), screw=(SP.min(0), SP.max(0)))
log('sampled: lid %d screw %d points, %d neighbours, %d envelope bodies' % (len(LP), len(SP), len(NB), len(ENVB)))
def near(tk, Q, cap=12.0):
    """(distance, neighbour point, lid point) of the nearest pair, or None beyond cap"""
    lo, hi = BB[tk]; m = np.all((Q > lo - cap) & (Q < hi + cap), axis=1)
    if not m.any(): return None
    d, i = TREE[tk].query(Q[m], distance_upper_bound=cap); j = int(np.argmin(d))
    if not np.isfinite(d[j]): return None
    return float(d[j]), Q[m][j], (LP if tk == 'lid' else SP)[i[j]]
def r1(p): return [round(float(c), 1) for c in p]

# ---- own link (static): need 1.2 except the declared seats on the two forearm halves
SEATS = {'B3u': 'outboard forearm half: ear on the wall (0.1), bridge in the bend-relief slot, outboard lip 0.3 inside the wall, rear edge and rear rib 0.6 from the top sheet end, tongue 0.3 under the sheet',
         'B3c': 'inboard forearm half: the inboard lip runs 0.3 inside its wall'}
OWN = {}
for k, (pts, li, kind) in NB.items():
    if li != 3: continue
    for tk in ('lid', 'screw'):
        r_ = near(tk, pts, 8.0)
        if r_ is not None: OWN[k + ' / ' + tk] = dict(min=round(r_[0], 2), at=r1(r_[1]), lid_at=r1(r_[2]), kind=kind, seat=k in SEATS)
for k, v in sorted(OWN.items(), key=lambda kv: kv[1]['min']): print('  own', k, v, flush=True)
_ng = {k: v['min'] for k, v in OWN.items() if not v['seat']}
G['own_link_ge_1p2_except_seats'] = bool(min(_ng.values(), default=99.0) >= 1.2)
print('row own link (lid on the forearm, static) | min outside the seats %s (need 1.2) | seats: %s' % (min(_ng.items(), key=lambda kv: kv[1]) if _ng else None, SEATS), flush=True)
EX = {}
for k in ('B3u', 'B3c', 'J4', 'CV3_out', 'CV3_in', 'KP_J4A', 'CAP4', 'h_J4sh', 'h_SS4'):
    if k in NBS:
        try: EX[k] = round(float(lid.intersect(NBS[k]).Volume()), 3)
        except Exception as e: EX[k] = 'failed: ' + str(e)[:60]
G['exact_home_overlap_none'] = bool(EX) and all(isinstance(v, float) and v <= 0.01 for v in EX.values())
print('neighbour exact (lid in place, common volume mm3):', EX, flush=True)
try:
    _thr = float(screw.intersect(NBS['B3u']).Volume()); print('  screw in the wall solid: %.1f mm3 common (expected about %.1f: the tap is not cut in arm_v2b)' % (_thr, math.pi * 1.5 ** 2 * min(WALL, SCR['L'] - SEAT - GE)), flush=True)
    _sj = near('screw', NB['J4'][0], 8.0) if 'J4' in NB else None; print('  screw tip to the pitch motor body (nominal):', None if _sj is None else round(_sj[0], 2), flush=True)
except Exception as e: note('screw checks failed: ' + str(e)[:80])
RES['own'] = OWN; RES['exact'] = EX; dump()

# ---- driver access at home: the d6 x 50 envelope from outboard
TT = cKDTree(TP); TOOLR = {}
for k, (pts, li, kind) in NB.items():
    R_, o_ = xform(li, {}); Q = pts @ R_.T + o_
    m = np.all((Q > TP.min(0) - 6) & (Q < TP.max(0) + 6), axis=1)
    if m.any():
        d = TT.query(Q[m], distance_upper_bound=6.0)[0]
        if np.isfinite(d.min()): TOOLR[k] = round(float(d.min()), 2)
G['driver_access_home'] = bool(min(TOOLR.values(), default=99.0) >= 0.5)
print('row driver access at home (d6 x 50 from outboard on the screw axis): bodies within 6:', dict(sorted(TOOLR.items(), key=lambda kv: kv[1])), '| need 0.5', flush=True)

# ---- on / off (CHANGED GATE, rev 2). Rev 1's 'lid_lifts_off_with_fork_covers_on' (False in jobs 55 / 58 / 62: at home the outer fork-leg cover's roof reaches over the lid) is
# replaced by: (1) lid_lifts_off_with_outer_fork_leg_cover_removed: the lid's way off with the fork at pitch ASM_Q4, every neighbour on except CV4_out, need 1.0;
# (2) the same way against CV4_out left on, and the way at the home pose: printed, not gated; (3) way_off_clear_of_forearm_metal: exact common volume with the forearm
# halves at six positions of the way (the tongues pass under the sheet end); (4) the ORDER line above. The way: forward SLIDE (0 without tongues), then straight up 40.
PATH = [(float(x_), 0.0) for x_ in np.linspace(0.0, SLIDE, 4 if SLIDE else 1)] + [(SLIDE, float(z_)) for z_ in np.arange(1.0, 40.01, 1.0)]
def way(names, q, cap=6.0):
    out = {}
    for k in names:
        if k not in NB: continue
        R_, o_ = xform(NB[k][1], q if NB[k][1] >= 4 else {}); Q = NB[k][0] @ R_.T + o_; best = (99.0, None)
        for dx, dz in PATH:
            r_ = near('lid', Q - np.array([dx, 0.0, dz]), cap)
            if r_ is not None and r_[0] < best[0]: best = (round(r_[0], 2), (round(dx, 2), dz))
        if best[0] < cap: out[k] = dict(min=best[0], lid_moved_by=best[1])
    return out
_others = [k for k in NB if k not in SEATS and NB[k][2] != 'replaced']
LIFT_Q = way([k for k in _others if k != 'CV4_out'], {4: ASM_Q4}); LIFT_QC = way(['CV4_out'], {4: ASM_Q4}); LIFT_H = way(_others, {})
G['lid_lifts_off_with_outer_fork_leg_cover_removed'] = bool(min([v['min'] for v in LIFT_Q.values()], default=99.0) >= 1.0)
print('way off at pitch %g, outer fork-leg cover REMOVED (forward %.1f, up 0..40; screw out); bodies within 6: %s | need 1.0 | gate %s' % (ASM_Q4, SLIDE, dict(sorted(LIFT_Q.items(), key=lambda kv: kv[1]['min'])), G['lid_lifts_off_with_outer_fork_leg_cover_removed']), flush=True)
_qc = min([v['min'] for v in LIFT_QC.values()], default=99.0)
print('way off at pitch %g against the outer fork-leg cover left ON (printed, not gated): %s | %s' % (ASM_Q4, LIFT_QC or 'nothing within 6', 'the lid also comes off with every fork cover on' if _qc >= 1.0 else 'take the outer fork-leg cover off first'), flush=True)
print('way off at the HOME pose, every cover on (printed, not gated; rev 1 read 0.44 to the outer fork-leg cover; with the tongues the lid also has to move %.1f towards the fork cross-plate, which stands 2.4 in front of it): %s' % (SLIDE, dict(sorted(LIFT_H.items(), key=lambda kv: kv[1]['min']))), flush=True)
PEX = {}
for k in ('B3u', 'B3c'):
    if k not in NBS: continue
    for dx, dz in [(SLIDE / 2.0, 0.0), (SLIDE, 0.0), (SLIDE, 1.0), (SLIDE, 3.0), (SLIDE, 6.0), (SLIDE, 12.0)]:
        try: PEX['%s at +x %.2f +z %.0f' % (k, dx, dz)] = round(float(lid.translate(V(dx, 0, dz)).intersect(NBS[k]).Volume()), 3)
        except Exception as e: PEX['%s at +x %.2f +z %.0f' % (k, dx, dz)] = 'failed: ' + str(e)[:60]
G['way_off_clear_of_forearm_metal'] = bool(PEX) and all(isinstance(v, float) and v <= 0.01 for v in PEX.values())
print('way off against the forearm halves (exact common volume mm3 at 6 positions each; arm_v2b draws the bends sharp):', PEX, flush=True)
def slide(ax, sgn, steps, names, cap=6.0):
    out = {}
    for k in names:
        if k not in NB: continue
        R_, o_ = xform(NB[k][1], {}); Q = NB[k][0] @ R_.T + o_; best = (99.0, 0.0)
        for s_ in steps:
            Qs = Q.copy(); Qs[:, ax] += sgn * s_
            for tk in ('lid', 'screw'):
                r_ = near(tk, Qs, cap)
                if r_ is not None and r_[0] < best[0]: best = (round(r_[0], 2), float(s_))
        out[k] = dict(min=best[0], at_travel=best[1])
    return out
SLO = slide(1, 1.0, np.arange(0.0, 70.01, 1.0), ['CV3_out']); SLI = slide(1, -1.0, np.arange(0.0, 70.01, 1.0), ['CV3_in'])
G['forearm_covers_slide_off_with_lid_on'] = bool(min([v['min'] for v in list(SLO.values()) + list(SLI.values())], default=99.0) >= 1.0) and bool(SLO) and bool(SLI)
print('slide-off forearm halves with the lid and its screw on: outboard half +y 0..70', SLO, '| inboard half -y 0..70', SLI, '| need 1.0', flush=True)
SL4 = dict(slide(1, 1.0, np.arange(0.0, 40.01, 1.0), ['CV4_out']), **slide(1, -1.0, np.arange(0.0, 40.01, 1.0), ['CV4_in']))
print('slide-off fork-leg covers at home with the lid on (outer +y, inner -y, 0..40; printed, not gated):', SL4, flush=True)
RES['tool'] = TOOLR; RES['lift'] = dict(asm_q4_without_CV4_out=LIFT_Q, asm_q4_CV4_out=LIFT_QC, home_all_on=LIFT_H, exact_forearm=PEX); RES['slide_cv3'] = dict(out=SLO, inn=SLI); dump()

# ---- COVERAGE from above at home (the method of soap_wrist.py: 1.5 cells, a cover cell counts when it is over the top-most point of the target in that cell)
def covg(target, covers):
    lo = target[:, :2].min(0) - 3.0; shp = tuple(int(c_) for c_ in np.ceil((target[:, :2].max(0) + 3.0 - lo) / 1.5).astype(int) + 1)
    def dm(P_):
        ij = np.floor((P_[:, :2] - lo) / 1.5).astype(int); ok = np.all((ij >= 0) & (ij < np.array(shp)), axis=1); M_ = np.full(shp, -1e9); np.maximum.at(M_, (ij[ok, 0], ij[ok, 1]), P_[ok, 2]); return M_
    Mm, Mc = dm(target), dm(covers); has = Mm > -1e8
    return round(100.0 * float(((Mc >= Mm - 0.3) & has).sum()) / max(int(has.sum()), 1), 1), round(float(has.sum()) * 2.25 / 100.0, 1)
try:
    home = {k: (pts @ xform(li, {})[0].T + xform(li, {})[1]) for k, (pts, li, kind) in NB.items()}
    cov0 = np.vstack([home[k] for k in home if NB[k][2] == 'cover']); cov1 = np.vstack([cov0, LP])
    gy, gx = np.meshgrid(np.arange(FI1 + 0.75, FO0, 1.5), np.arange(FWE + 0.75, X4 + HF, 1.5)); _op = np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, Z4 + 20.0)]
    TG = {'pitch motor (whole body)': home.get('J4'),
          'pitch motor between the walls': None if 'J4' not in home else home['J4'][home['J4'][:, 1] < FO0],
          'opening between the forearm walls, sheet end to the round end (x %.0f..%.0f, y %.1f..%.1f)' % (FWE, X4 + HF, FI1, FO0): _op,
          'cable bay part of it (y < 0)': _op[gy.ravel() < 0.0],
          'motor part of it (y >= 0)': _op[gy.ravel() >= 0.0],
          'wrist fork metal (link 4)': np.vstack([home[k] for k in home if NB[k][1] == 4 and NB[k][2] not in ('cover', 'screw', 'replaced', 'capenv')])}
    COVG = {}
    for k, tg in TG.items():
        if tg is None or not len(tg): continue
        a_, cm2 = covg(tg, cov0); b_, _ = covg(tg, cov1); COVG[k] = dict(without_lid=a_, with_lid=b_, top_view_cm2=cm2)
        print('COVERAGE from above, %s: without the lid %.0f %% | with the lid %.0f %% | top-view area %.1f cm2' % (k, a_, b_, cm2), flush=True)
    RES['coverage_top'] = COVG
except Exception as e: note('coverage failed: ' + str(e)[:120])
dump()
if not SW:
    V_ = dict(G); RES['gates'] = V_; dump()
    print('pass_own_only', V_, '| False:', [k for k, v in V_.items() if not v], '| NOT evaluated (SW=0): fork_side_ge_2, envelope gates, cable gates', flush=True)
    print('done (SW=0)', round(time.time() - t0), 's', flush=True); sys.exit(3 if not G['one_valid_solid'] else 0 if all(V_.values()) else 2)

# ---- the fork side over the whole pitch range (K-SWEEPMETAL1: metal, motors, prints, screws AND covers of links 4 / 5 / 6), need 2
SWR = {}; nposes = 0
for k, (pts, li, kind) in NB.items():
    if li < 4: continue
    grid = [(a, 0.0, 0.0) for a in Q4G] if li == 4 else [(a, b, 0.0) for a in Q4G for b in Q5G] if li == 5 else [(a, b, c) for a in Q4G[::3] for b in Q5G for c in Q6G]
    best = {}
    for q4, q5, q6 in grid:
        if not fw_all(186.0, 0.0, q4, q5, q6): continue
        R_, o_ = xform(li, {4: q4, 5: q5, 6: q6}); Q = pts @ R_.T + o_; nposes += 1
        for tk in ('lid', 'screw'):
            r_ = near(tk, Q, 8.0)
            if r_ is not None and r_[0] < best.get(tk, (99.0,))[0]: best[tk] = (round(r_[0], 2), dict(q4=float(q4), q5=q5, q6=q6), r1(r_[1]), r1(r_[2]))
    for tk, b_ in best.items(): SWR[k + ' / ' + tk] = dict(min=b_[0], pose=b_[1], at=b_[2], lid_at=b_[3], kind=kind, link=li)
    print('sweep1 %s link %d done' % (k, li), {tk: b_[0] for tk, b_ in best.items()}, round(time.time() - t0), 's', flush=True)
for k, v in sorted(SWR.items(), key=lambda kv: kv[1]['min']): print('  row fork side', k, v, '(REPLACED by KEEPER_STEP: not gated)' if v['kind'] == 'replaced' else '(envelope body: gated in the envelope rows over q4 %s)' % (Q4S,) if k.startswith('CP_J5 /') else '', flush=True)
_sg = {k: v for k, v in SWR.items() if v['kind'] != 'replaced' and not k.startswith('CP_J5 /')}
_m = min(_sg.items(), key=lambda kv: kv[1]['min']) if _sg else None
G['fork_side_ge_2'] = bool(_sg) and _m[1]['min'] >= 2.0
print('row fork side vs lid + screw over q4 %s (1 deg; link 5 x q5 %s; link 6 every 3 deg x q5 x q6 %s) | poses %d | min %s | need 2 | verdict row %s' % ((float(Q4G[0]), float(Q4G[-1])), Q5G, Q6G, nposes, _m, 'PASS' if G['fork_side_ge_2'] else 'FAIL'), flush=True)
RES['fork_side'] = SWR; dump()

# ---- ENVELOPE rows: the fork-fixed bodies read from files (keeper, plug envelope, ENV_STEPS) against the lid, per y band
YB = [(FI1, -33.1), (-33.1, -20.0), (-20.0, -12.1), (-12.1, -4.0), (-4.0, Y0), (Y0, FO0)]
ZBAND = (ZU - 2.0, Z4 + RO + 2.0)                                              # the lid's height band +- 2: z 332.6 .. 337.8
XEDGE = INB_X1 if INB == 'A' else None
ENVR = {}; env_min = (99.0, None); env_zun = (-99.0, None); env_rear = {}
def _rz(P_, q4):
    t = math.radians(q4); c_, s_ = math.cos(t), math.sin(t); x = P_[:, 0] - X4; z = P_[:, 2] - Z4
    return np.c_[X4 + x * c_ - z * s_, P_[:, 1], Z4 + x * s_ + z * c_]
_chk = None
for nm, pts in ENVB.items():
    if _chk is None:                                                           # the hand rotation against posed_one, once (sign of q4)
        R_, o_ = xform(4, {4: 30.0}); _chk = float(np.abs(_rz(pts[:50], 30.0) - (pts[:50] @ R_.T + o_)).max()); print('  envelope rotation check against posed_one at pitch +30: max difference %.4f (need < 0.01)' % _chk, flush=True)
    rad = np.hypot(pts[:, 0] - X4, pts[:, 2] - Z4); rows = {}
    for q4 in np.r_[np.arange(Q4S[0], Q4S[1] + 1e-9, 0.5), 87.0]:
        Q = _rz(pts, q4); gated = q4 <= Q4S[1] + 1e-9
        r_ = near('lid', Q, 10.0)
        for bi, (ya, yb) in enumerate(YB):
            m = (Q[:, 1] >= ya) & (Q[:, 1] < yb)
            if not m.any(): continue
            e = rows.setdefault(bi, dict(band=(round(ya, 1), round(yb, 1)), r_max_above_axis=0.0, r_min=round(float(rad[m].min()), 1), rear_x_in_lid_height=(999.0, None), rear_x_at_87=999.0, top_z_under_flat=(-99.0, None)))
            ab = m & (Q[:, 2] > Z4) & (Q[:, 0] > XA - 2.0)
            if ab.any(): e['r_max_above_axis'] = max(e['r_max_above_axis'], round(float(rad[ab].max()), 1))
            hb = m & (Q[:, 2] >= ZBAND[0]) & (Q[:, 2] <= ZBAND[1])
            if hb.any():
                xr = round(float(Q[hb, 0].min()), 2)
                if gated and xr < e['rear_x_in_lid_height'][0]: e['rear_x_in_lid_height'] = (xr, float(q4))
                if not gated: e['rear_x_at_87'] = min(e['rear_x_at_87'], xr)
            if XEDGE is not None and gated and yb <= Y0 + 1e-6:
                un = m & (Q[:, 0] >= XA - 2.0) & (Q[:, 0] <= XEDGE) & (Q[:, 2] < Z4 + RO)
                if un.any() and float(Q[un, 2].max()) > e['top_z_under_flat'][0]: e['top_z_under_flat'] = (round(float(Q[un, 2].max()), 2), float(q4))
        if r_ is not None:
            e2 = rows.setdefault('clear', dict(min=99.0, pose=None, at=None, lid_at=None, min_at_87=99.0))
            if gated and r_[0] < e2['min']: e2.update(min=round(r_[0], 2), pose=float(q4), at=r1(r_[1]), lid_at=r1(r_[2]))
            if not gated: e2['min_at_87'] = round(r_[0], 2)
    ENVR[nm] = rows
    cl = rows.get('clear', dict(min=99.0, pose=None))
    if cl['min'] < env_min[0]: env_min = (cl['min'], nm)
    for bi, e in rows.items():
        if bi == 'clear': continue
        if e['top_z_under_flat'][0] > env_zun[0]: env_zun = (e['top_z_under_flat'][0], nm)
        if e['band'][1] <= Y0 + 1e-6 and e['rear_x_in_lid_height'][0] < env_rear.get('x', (999.0,))[0]: env_rear['x'] = (e['rear_x_in_lid_height'][0], nm, e['band'])
        print('  ENVELOPE %s | y %s | radius about the pitch axis %.1f .. %.1f above the axis%s | rearmost x at lid height z %.1f..%.1f: %s (at +87: %s)%s%s' % (nm, e['band'], e['r_min'], e['r_max_above_axis'],
              ' (inside 38: %s)' % (e['r_max_above_axis'] <= 38.0), ZBAND[0], ZBAND[1], e['rear_x_in_lid_height'], e['rear_x_at_87'],
              '' if XEDGE is None or e['band'][1] > Y0 + 1e-6 else ' against the edge x %.1f: %.2f (need 2.0)' % (XEDGE, e['rear_x_in_lid_height'][0] - XEDGE),
              '' if XEDGE is None or e['band'][1] > Y0 + 1e-6 else ' | highest z under the closed flat: %s (limit %.1f)' % (e['top_z_under_flat'], ZU - 2.0)), flush=True)
    print('  ENVELOPE %s | clearance to the lid over q4 %s: %s | at +87 (margin row): %s' % (nm, Q4S, {k_: v_ for k_, v_ in cl.items() if k_ != 'min_at_87'}, cl.get('min_at_87')), flush=True)
if ENVB:
    G['envelope_bodies_clear_ge_2'] = bool(env_min[0] >= 2.0)
    if INB == 'A':
        G['envelope_under_inboard_flat_le_z332p6'] = bool(env_zun[0] <= ZU - 2.0 + 1e-6)
        G['envelope_rear_x_ge_edge_plus_2'] = bool(env_rear.get('x', (999.0,))[0] >= INB_X1 + 2.0 - 1e-6)
    if INB == 'B': G['envelope_inside_r38_or_clear'] = G['envelope_bodies_clear_ge_2']
    _ef = [k for k in G if k.startswith('envelope') and not G[k]]
    print('ENVELOPE GATE %s | lowest clearance %s (need 2.0) | highest z under the closed inboard flat %s (limit %.1f) | rearmost x at lid height, y < %.1f: %s (edge %s + 2)%s' % ('PASS' if not _ef else 'FAIL', env_min, env_zun, ZU - 2.0, Y0,
          env_rear.get('x'), XEDGE, '' if not _ef else '  <<<<<<<<<<  ENVELOPE GATE FAILS: %s. A fork-fixed body passes through / too near the lid. Do NOT print this lid for this keeper / plug data.' % _ef), flush=True)
else:
    NOTEVAL['envelope_bodies_clear_ge_2'] = 'no envelope body could be read'; print('ENVELOPE GATE NOT EVALUATED: no envelope body', flush=True)
RES['envelope'] = ENVR; dump()

# ---- cables. The loops of the wrist bay are being re-routed (arm session): the 12-13 loop files in v2_arm_r14/diag/loops are the OLD route. The cable gates are
# evaluated only when LOOPS names a folder with the new loop files; without it the rows are printed for the old route and the gates are NOT EVALUATED (never True).
CAB = {}; LOOPS = os.environ.get('LOOPS', '').strip(); DROPFIX = tuple(s_.strip() for s_ in os.environ.get('DROPFIX', '').split(',') if s_.strip())
cab_top = (-99.0, None)
try:
    src = open(os.path.join(HERE, 'cable_screen.py')).read(); src = src[:src.index('def gap(')]
    cs = {'__name__': 'cs', '__file__': os.path.join(HERE, 'cable_screen.py')}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'cable_screen_head', 'exec'), cs)
    items, QR, fk, allowed = list(cs['items']), cs['QR'], cs['fk'], cs['allowed']
    if DROPFIX: items = [it for it in items if not str(it[0]).startswith(DROPFIX)]; print('  cables: fixed runs left out (DROPFIX):', DROPFIX, flush=True)
    if LOOPS:
        _new = sorted(glob.glob(os.path.join(LOOPS, '*.npz'))); _nm = ['loop ' + os.path.basename(f_)[:-4] for f_ in _new]
        items = [it for it in items if str(it[0]) not in _nm]
        for f_, n_ in zip(_new, _nm):
            z_ = np.load(f_); j_ = int(z_['joint']); d_ = float(z_['d'])
            for q_, x_ in zip(z_['q'], z_['pts']):
                if q_ < QR[j_][0] - 0.1 or q_ > QR[j_][1] + 0.1: continue
                xs = np.asarray(x_, float); seg = [xs[:1]]
                for a_, b_ in zip(xs[:-1], xs[1:]): n2 = max(1, int(np.linalg.norm(b_ - a_) / 0.8)); seg.append(a_ + (b_ - a_) * (np.arange(n2)[:, None] + 1.0) / n2)
                items.append((n_, j_ - 1, d_, np.vstack(seg), {j_: float(q_)}))
            print('  cables: %s read from LOOPS %s md5 %s, %d shapes, d %.1f' % (n_, f_, fmd5(f_), len(z_['q']), d_), flush=True)
        if not _new: note('LOOPS %s holds no .npz file' % LOOPS)
    for n_, L_, dc, xc, own in items:
        n_ = str(n_)
        if L_ not in (3, 4, 5): continue
        js = [j for j in range(min(L_, 3) + 1, max(L_, 3) + 1) if j not in own]
        if len(js) > 2: continue
        grids = [np.unique(np.r_[0.0, np.linspace(QR[j][0], QR[j][1], 59 if j == 4 else 7)]) for j in js]; xc = np.asarray(xc, float); best = (99.0,)
        for combo in (itertools.product(*grids) if js else [()]):
            q = {int(a): float(b) for a, b in dict(own).items()}; q.update({int(j): float(v) for j, v in zip(js, combo)})
            if not allowed(q): continue
            Rc, tc = fk(L_, q); Rs, ts = fk(3, q); loc = (xc @ Rc.T + tc - ts) @ Rs                    # the cable in the forearm's frame = the home frame of the lid
            for tk in ('lid', 'screw'):
                r_ = near(tk, loc, 14.0)
                if r_ is not None and r_[0] - dc / 2.0 < best[0]: best = (round(r_[0] - dc / 2.0, 2), {k: round(v) for k, v in q.items()}, r1(r_[1]), r1(r_[2]), tk)
            if INB == 'A':
                un = (loc[:, 0] >= XA) & (loc[:, 0] <= INB_X1) & (loc[:, 1] >= YI - dc / 2.0) & (loc[:, 1] <= Y0 + dc / 2.0) & (loc[:, 2] < Z4 + RO)
                if un.any() and float(loc[un, 2].max()) + dc / 2.0 > cab_top[0]: cab_top = (round(float(loc[un, 2].max()) + dc / 2.0, 2), n_, {k: round(v) for k, v in q.items()})
        if best[0] < 20.0: CAB[n_] = dict(min=best[0], pose=best[1], at=best[2], lid_at=best[3], body=best[4], d=dc, link=L_)
    for k, v in sorted(CAB.items(), key=lambda kv: kv[1]['min']): print('  row cable', k, v, flush=True)
    _c = min(CAB.items(), key=lambda kv: kv[1]['min']) if CAB else ('none within 14', dict(min=99.0))
    _state = 'NEW route (LOOPS)' if LOOPS else 'OLD route (12-13 loops; LOOPS not given): NOT EVALUATED, printed only'
    print('row cables vs lid + screw (surface distance, every modelled run of links 3 / 4 / 5) | %s | min %s | need 3 | row would read %s' % (_state, _c, 'PASS' if _c[1]['min'] >= 3.0 else 'FAIL'), flush=True)
    if INB == 'A': print('row cables under the closed inboard flat (x %.1f..%.1f, y %.1f..%.1f): highest cable surface z %s | limit %.1f | %s | row would read %s' % (XA, INB_X1, YI, Y0, cab_top, ZU - 3.0, _state, 'PASS' if cab_top[0] <= ZU - 3.0 + 1e-6 else 'FAIL'), flush=True)
    if LOOPS:
        G['cables_ge_3'] = bool(_c[1]['min'] >= 3.0)
        if INB == 'A': G['cables_under_inboard_flat_le_z331p6'] = bool(cab_top[0] <= ZU - 3.0 + 1e-6)
    else:
        NOTEVAL['cables_ge_3'] = 'LOOPS not given: the new wrist-bay loop shapes do not exist yet; old-route value %s' % (_c[1]['min'],)
        if INB == 'A': NOTEVAL['cables_under_inboard_flat_le_z331p6'] = 'LOOPS not given; old-route value %s' % (cab_top[0],)
except Exception as e:
    NOTEVAL['cables_ge_3'] = 'cable row crashed: ' + repr(e)[:160]; note('cable row failed (NOT EVALUATED): ' + repr(e)[:160])
RES['cables'] = CAB; RES['cable_top_under_flat'] = cab_top

RES['gates'] = G; RES['not_evaluated'] = NOTEVAL; RES['notes'] = NOTES; dump()
print('PRINT: on its flat top, open side up (as a tray): the drum quarter rises from the bed as a curved wall; lips, rib, bridge, ear and the tongue riser stand up from the skin. SUPPORT from the build plate only, under'
      ' two small overhangs outside the skin: the tongue finger (%.1f x %.1f, 4.55 over the bed) and the outer end of the bridge with the ear (2.0 over the bed). The boss axis is horizontal (a d3.4 hole printed sideways:'
      ' ream with a 3.4 drill if tight). 0.20 Standard, PETG. Bed footprint about %.0f x %.0f.' % (ENG + 0.6, TOY[1] - TOY[0], X4 + RO - XA + ENG + 0.6, FO1 + GE + SEAT + (CB_H if CBORE else 0) - (YI if INB != 'C' else Y0)), flush=True)
print('VERDICT lid', G, flush=True)
print('NOT EVALUATED (count as open, not as passed):', NOTEVAL, flush=True)
print('all_true_lid', all(G.values()) and not NOTEVAL, '| False:', [k for k, v in G.items() if not v], '| not evaluated:', sorted(NOTEVAL), '| evaluated gates all true:', all(G.values()), flush=True)
print('done', round(time.time() - t0), 's', flush=True)
sys.exit(3 if not G['one_valid_solid'] else 0 if all(G.values()) and not NOTEVAL else 2)
