"""REV 11 (2026-12-16 late night, after the second-opinion review review/covers_1216_night/astra_59.md, both runs). NOT RUN: py_compile + numpy checks on the job 59 / 60 meshes, the
cable model and the r2 tray lid (cad/v2_arm_r14/out/lt_lid, LTLID_L.step c53cd702). Notes with every number: out/shoulder_turret_notes.md, section "Rev 11". What changed against rev 10
(776703ec), each with the switch that restores rev 10:
 1 bottom edge. Base halves z 54.2 (ZS0=53.7); hub apron z 55.1 (ZHB=53.7): the hub is the only part that can turn in its screw holes, 0.83 down at its +x corner (0.464 deg about
   hole 1, 90.5 away, + 0.1): 55.1 - 0.83 - 52.2 (lid inner band top) = 2.07. The tray lid LTLID_L + its bosses LTBOSS_L are link-0 bodies in every sweep and in the slide-off
   (NO_LTLID=1 leaves them out).
 2 hub mounting play (finding 2): gate hub_mounting_play_ge_2: 30 mounting positions (turn +-0.464 deg about hole 1, hole-1 play +-0.1 in x / z, rock +-0.148 deg about x) against
   the band halves and the T06 head over the pitch range, the lid / its bosses / the tray over the yaw range (need 2.0, exact at the 3 worst) and against its own-link neighbours
   CV1_front / CV1_rear / CV1_cheek (need 0.3, no overlap). Geometry for it: +x wall over the plinth bevel HBEVG 1.2 (0.5); mouth y -43.1 (YH1=-42.8); the mouth lip of the +x
   side wall stepped IN 0.8 over z 94 .. 168 (HUB_NECK=0): the band's inboard lip runs 2.0 outside that wall (x 74.0, to y -43.2) at pitch -10.
 3 tabs (finding 4 + the tab outlines of finding 12): the cap's face wall is whole again; each tab (y 41.6 .. 43.5) stands in a POCKET inside the cap, between two 1.6 cheeks 3 deep:
   bearing 1.9 x 1.7 instead of 0.6 x 1.7. Play each side 0.35 front / 0.55 rear (the rear tab is 71 from the cap's datum screw: 0.28 of relative shrink). Rows for nominal / half
   shrunk / cap shrunk / both shrunk; cheek-to-half pairs added to the shrink check (TAB_OLD=1).
 4 rear half past the four rising leads (finding 5): geometry kept (the T01 seat wall is at 0.90, need 0.84: the cut cannot grow). The 1.13 is real: the two upper leads are d 6.2,
   the cut was sized for d 6.9. New row slide_past_leads: the cable model's own centre lines and diameters, 0.5 steps, exact, need 1.0 (a DECLARED EXCEPTION against 3.0: install
   transit, leads held inboard by hand: out/COVER_INSTALL.md S1). Seam: each half ends 0.1 short of x 0 (SEAMG=0). Slide-off: 1 mm steps, overlap threshold 0.05 mm3 (was 2 / 0.5).
 5 needs (finding 9): routed cables fixed to the cover's link are gated at 3.0 (was 1.2); every weaker need prints a line DECLARED EXCEPTION with its reason; feature gates
   bridge_strip_built / cheek_foot_cone / tab_pockets_built / hub_neck_built; firmware filter no longer drops deep folds for a joint that is not in the pose (q4).
 6 rear look (brief item 8; numbers in the notes): hub side wall + arch on the open side from y -81 to -78.2 (HUBCUT_Y), below z 116 to y -75.9 (HUBLOW_Y) and down to the apron
   bottom (HUB_LOWWALL=0); the same lower wall on the +x side to y -75.2: the two 6 x 9 windows are closed. Arch edge x -54 -> -55 (HUBCUT_X). NOT built, swept as PROBE_ bodies
   (PROBES=0 = off; reported, never gated): a lead pilaster outside the four rising leads and a flared mouth ring over the shield's rim.
 7 cheek cap rim starts y 31.3 (YC0_OFF=2.15: 31.1): it was exactly 2.000 from the band's outer half.
Rev 10 header follows.

Soap-bar covers for link 1 (yoke, CV1_*) and, optional, link 0 (CV0_lid). Rev 10 (2026-12-16 night, 'turret': after the cover inspection review/cover_inspect_1216 and the user's
"why does the turret cover look weird like that"; shoulder rev N+1 of the task). NOT RUN: rev 10 is py_compile + numpy hand checks only (no CAD kernel on the Mac). ALL FOUR PARTS CHANGE.
Rev 10, what changed against rev 9 (43f4fbb2; notes: out/shoulder_turret_notes.md):
  1 BASE-HALF SKIRT. The base halves and the hub turn with the shoulder yaw (link 1); the loop tray is fixed (link 0). Measured on the new tray (LT_rim_L.stl, arm session 12-16):
    rim r 142 .. 144.5 and two flat chords (x 99.5, y 96.5), top z 51 all round, AND STILL the inner ring wall r 90 .. 92.5, z 24.5 .. 51, over the front / outboard half (-45 .. 135 deg).
    So the skirt cannot drop inside the rim: on that half the inner ring stands right under it, and on the other half the yaw cable loop lies under it (top lead centre z 47.2, r 3.1:
    top 50.3, r 76.5 .. 138 from the axis; needs 3.0 -> z 53.3). It cannot lap outside the inner ring either: the chords leave 4.5 (front) and 1.5 (outboard) between ring and rim.
    What is done: skirt bottom z 53.7 (was 54.2): 2.7 over the tray top (need 2.0), 3.4 over the loop (need 3.0; the cable gate reads up to 0.4 low on the 0.8 cover cloud); base radius
    92.5 (was 90.5) = FLUSH with the tray's inner ring wall, so on the front / outboard half the base stands on the ring with one 2.7 mm shadow line; the cone corner drops to z 66.3 on the
    SAME cone line, so only the ring r 90.5 .. 92.5 below z 66.3 is new skin. The hub's apron follows (same ZS0). The moat between base and rim on the rear / inboard half stays open:
    only a lid on the (printed) tray or a wide brim on the base could close it: both are options for main, not built (notes).
    The checks and the pictures now read LT_rim_L.step (LT_OLD=1 = the tray before it). New lines 'TRAY q1 sweep <part>' (cloud minimum over the yaw sweep + exact at that angle).
    CV0_lid (LID=1) no longer fits under the skirt (lid top z 52.0: 1.7): it stays an open item and is not built.
  2 HOOD BACK. The deck strip under the shoulder motor at the rear (x -61.5 .. 0, y -74.7 .. -59.15, with its end wall), deleted in rev 4, is back as part of the FRONT half (BRIDGE):
    the bare base plate no longer shows through the hub's open rear. The hub's rear opening itself is NOT made smaller: its arc edge is 4.23 from the shoulder cable loop (job 31, need
    3.0) and its side wall would have to pass through the four leads on the way on. The six holes in the outboard cheek's foot (seen from behind) are the M5 taps of the cheek plate
    screws (arm_v2b.py YKPH), 2.9 from the upper-arm bar's wall: no skin fits there.
  3 PROUD TABS. The base halves' tabs end 0.2 under the cheek cap's face (were 0.7 proud). The cheek cap's foot follows the base cone (0.5 over it): its two lower corners no
    longer hang up to 4.1 over the cone.
  4 TWO LINES (K-TWOLINE1). Cheek cap bosses r 6.0 (ring round the r 5.0 recess of the two slotted screws 1.00, was 0.70; datum screw 1.20); hub and front-half boss r 5.8 (ring 1.00,
    was 0.90); rear-half locator seat 1.2 higher (z 79.6): 0.90 beside its recess on the lead side (was 0.68), engagement 4.83 (need 4.5). New line TWOLINE (nominal + measured on the
    solid) and gate seat_walls_ge_0p84 (own-only and full verdict).
  5 hub_worst_float_band_ge_1p2 says 'not evaluated: ...' (a string, listed under 'NOT EVALUATED') when the band covers are not in out/soap, instead of False. The full run and any
    own-only run made AFTER soap_upperarm.py evaluate it. all_true is False while anything is not evaluated.
  Hardware: none. Same taps, same screws, same washers as rev 9. Fallbacks: the bridge strip and the cone-following cap foot each fall back to rev 9 if their boolean is not one valid
  solid, with a line starting 'NOTE'.
Rev 9 (2026-12-16, after cloud job 39 = rev 8 built with CHEEK=1: four parts, 1 valid solid each; four gates failed).
NOT RUN (rev 9 text, kept): rev 9 was ast.parse + name scan + hand arithmetic only. Rev 9, what changed against rev 8 (a0a9026e):
  1 T01 (CV1_rear) goes BACK to its rev 7 seat and screw (plain ISO 7380-1 M3 x 10, head seat z 78.4, recess r 3.3, boss r 4.5: as built and passed in jobs 26 / 31) and is
    now a LOCATOR, not a clamp. Why (job 39: bearing 40.25 mm2 = 24.8 MPa, floor 0.827 backed, recess rim open): the rear half must slide off along -x INSIDE the bend of the
    four drum-up leads (lead_shadow: bend centre y -43.8 / z 81.7, r 14.75 kept free). That shadow passes 2.7 from the T01 axis at the plate and 4.35 at the deck, so
    no r 4.3 washer ring and no r 4.8 recess can stand there at any height an M3 x 8 or x 10 reaches (hand: the job 39 numbers 0.827 and 40.25 reproduce exactly). The largest
    ring that fits (r 3.55) is 30 mm2 = 33 MPa even with a perfect washer. So: T01 = turn until the head touches, then stop; its stress at 0.6 N m (109 MPa on 9.2 mm2) is
    REPORTED, not gated. The rear half does not rely on T01's preload: lift is stopped by the hub rim and the cheek cap rim (0.5 over the deck), turning by its tab in the cap
    notch (new rows below), sliding off along -x by the T01 screw itself (shear). T02 (CV1_front) keeps the rev 8 flanged M3 x 8 + M4 washer (passed in job 39).
  2 Cheek cap 0.6 wider all round its tombstone (RCK 52.1 -> 52.7, inner 51.9): job 39 own_shrunk_ge_1p0 read 0.908 to B1o / 0.931 to B1 (the cap shrinks 0.39 towards
    T03 across 92 mm; B1's lip is at x -50.25, not -50). Now about 1.5 / 1.5 shrunk, 1.65 nominal to B1 (hand). The boss over the M6 heads is unchanged (h_CORE6 1.15 sampled:
    1.3 by design; it cannot grow outward: the spring-2 coil slab is 3.25 away, need 3.0).
  3 New rows + gate base_half_tab_ok (needs CHEEK=1): per tab EXACT play to each notch flank and to the notch top, tab present in its half, overlap 0, engagement height,
    the 10 N turn check (force at the tab, bearing stress on the cap wall, far-end travel). The cap's own slide-off row (along +y, both halves present) is the proof that it
    comes off with the halves in place.
Rev 8 (2026-12-16, after the adversarial review out/review_cv2r7_cv1r6.md, findings F9..F13; CHEEK kept).
NOT RUN: rev 8 is ast.parse + name scan + hand arithmetic only. ALL FOUR PARTS CHANGE (the base halves too: they are no longer equal to job 26 / the Onshape port).
Rev 8, what changed:
  F12 SCREWS, as the band rev 8 (soap_upperarm.py): design torque 0.6 N m = 1000 N (K 0.2); PETG limit 24 MPa = 0.6 x 40 (printed yield, Prusament PETG V0 TDS 39..42 MPa; the 0.6
    is the author's knock-down). A plain ISO 7380-1 head on a d3.4 hole (dw 4.97 / da 3.6: 9.2 mm2) is 109 MPa. So ALL cover screws here are now ISO 7380-2 flanged M3 x 8 on one
    ISO 7089 M4 A2 washer (Bolt Depot #4514; OD 9 -0.36, ID 4.3 +0.18, 0.8 +- 0.1): hub 2, base halves 2 (were plain M3 x 10), cheek cap 3. Under-head height 2.8 on every seat
    (2.0 printed floor + 0.8 washer): engagement 4.71 (need 4.5), longest tip 0.66 inside the .250 plate (need 0.5): the hub's rev 5 numbers, now also on the base halves (their head
    sits 0.68 lower: z 77.73). Recess r 4.8 (r 5.0 on the cheek's N1 / N2: 0.33 / 0.30 travel), boss r 5.7. Bearing measured on the solid: washer annulus OD min 8.64 / ID max 4.48
    = 42.87 mm2 = 23.3 MPa (hand). Gates screws_bearing_stress_le_limit, screws_floor_supported. T02: the d9.6 recess edge would be only 0.26 over the head top on a high seat where the plinth bevel crosses it (need 0.3): the T02 boss now stands to z 80.08 (PEYE, head top + 0.5)
    through the bevel: a crescent up to 0.8 proud of the bevel at x 58..63.7, under the hub (hub wall inner face x 71.2). T01: the r 5.7 boss is trimmed by the HOLD notch (x -61.5): 0.7 of wall there.
    Driver length is now stepped 30 / 40 / 50 / 52 / 55 / 60 so T02's margin over 50 shows (it read exactly 50 because the next step was 60).
  F9 HUB FLOAT. The two d3.4 holes let the hub turn in the cheek plane (about y), not yaw: +- 0.62 deg = the hub's J2 centre +- 0.8 sideways, so the RADIAL 2.0 to the band's
    rear lip / riser could drop to about 1.2; the T06 head's 2.15 is AXIAL and is not touched by that turn (the review's 1.4 took the wrong axis). The rock that does move the
    mouth in y is limited by the rev 6 rib: 0.3 over 116 = 0.33 at the crown. Changed: hole 1 (x -18.54) is now d3.2 (datum), hole 2 stays d3.4: float +- 0.46 deg = +- 0.6 at J2.
    No second remote locator: at 0.4 pct shrink any feature 60+ mm from the screws needs 0.3+ of extra gap and locates no better than the hole. New gate
    hub_worst_float_band_ge_1p2: the hub turned +- 0.47 deg about hole 1, EXACT to CV2_in, CV2_out and the T06 head at 6 q2 angles; need 1.2 (the 2.0 nominal gate stays).
  F10 h_T06 is the flanged head r 3.45 (was 2.85); job 39 builds the rev 8 band first; arm dbc24232.
  F11 ONE SCREW PER BASE HALF, 10 N at the far end (145 from the screw). Lift: 1.45 N m against 1000 N x 5.7 boss radius = 5.7 N m: holds (and the cap rim, 0.5 over the deck at
    94 from the screw, stops any lift at 0.8). Sideways: friction about the screw is about 0.3 x 1000 x 4.1 mm = 1.2 N m < 1.45: the half would turn until the lip slot stops it
    (1.5 play = 1.6 at the far end). No new tap (part-1 taps have landed). Changed: each half gets a TAB on its deck (2.3 x 2.2 x 2.2 high at x +-30, y 43.3..45.5) that stands
    in a 3.0 wide NOTCH in the bottom edge of the cheek cap's face wall: 0.35 play at 102 from the screw = 0.5 at the far end, both ways. Needs CHEEK=1; without the cap the tabs
    stand free and the half is held as in rev 6. Order: halves, then cap (the cap slides on along -y over the tabs); the halves cannot come off with the cap on.
  F13 The hub's lowered +x wall strip is cut square at z 75.30 (it followed the bevel plane across its 0.8 thickness: a 59 deg knife edge along its lower edge). I could not
    find another fin by arithmetic: the run must look at CV1_hub_inside_a again. HOLD notch tab: not changed (needs the picture). The -x side stays open: the J2 loop (r 72..195)
    sweeps it.
  Also: 'SOLID <name> vol <mm3> bbox <6> valid <bool> solids <n>' per part; RENDER_ONLY=1 = build + renders, no checks.
Rev 7 (2026-12-16: + CV1_cheek behind the switch CHEEK; with CHEEK=0, the default, the build was rev 6).
Rev 7, what was added (NOT RUN: ast.parse + name scan + hand arithmetic). User 12-15 night: close the gaps, new M3 taps in arm sheet metal are allowed (out/TAP_RULES.md).
  CHEEK=1 builds CV1_cheek: a cap over the outboard cheek plate B1o (flat .250, x +-50 / R 50 about J2, y co0 33.25 .. co1 39.6, bottom z 84.58). Nothing else changes.
  B1o as drilled (arm_v2b.py dbc24232 :146-150, :263-264, :770, :774; confirmed by the arm session on the order STEP f6ed984c): 6 x d5.5 at (+-43, 97), (+-43, 113),
  (+-27, 105) with M5 ISO 7380 heads (d9.5 x 2.75: top y 42.35); 6 x d6.4 on r 12.5 about J2 at 30 + 60 n deg with M6 ISO 4762 heads on ISO 7089 washers (washer 1.6, head d10
  x 6.0: top y 47.2, reach r 18.5); 2 x d6.6 spring-2 post holes (+-8.92, 178.98), empty; the cover tap T03 (41, 139.57). (My first note assumed an M6 ring on r 32: wrong,
  LESSONS K-HOLEMAP1.)
  Form: tombstone x +-52.1 / R 52.1 about J2 (1.3 round the plate edge + 0.8 wall), rim from y 31.1 (2.15 inboard of the plate: 2.0 beside the band's +y skin at y 29.1, at
  every q2) to a flat face y 44.0..44.8 (1.65 over the M5 heads), R 3 face edge, bottom rim z 84.4 (0.5 over the base halves' deck, as the hub), open bottom. In the middle
  a round boss r 27.6 about J2 out to y 49.3 over the six M6 heads (1.3 over them) and the two spring-2 post head positions (d13 heads at r 19.0: 1.3 round them), R 2.5 edge: the same round cap as the forearm cover has over J3.
  Screws (CHK table, the taps the checks use): T03 (41, 39.6, 139.57) EXISTING, N1 (-41, 39.6, 139.57) NEW, N2 (0, 39.6, 201.0) NEW: M3 taps in B1o, axis +y; flanged ISO 7380-2
  M3 x 8 (McMaster 97654A675, as the band) on a 2.8 seat: longest screw on a low seat ends 0.66 inside the 6.35 plate, engagement 4.71 (need 4.5); head top (high seat) y 44.25,
  0.55 under the face. T03 is the datum (d3.4 hole); N1 (82.0 from it: 0.33 of 0.4 % shrink) and N2 (73.8: 0.30) get d4.0 holes (0.5 radial play; min bearing face d5.74:
  13.3 mm2). d9 bosses from the plate face, d7.5 recesses. Tap rules by hand: N1 edge 9.0 (side x -50), webs to M5 (-43, 113) 22.6, M6 (-10.83, 155.95) 29.9; N2 edge 11.2
  (arc), webs to the spring-2 holes 18.6, to M6 (0, 174.7) 21.8; no bend (flat plate); nothing behind (lip top z 121). The run proves web / edge on the solid: a d15.3 disc
  (pilot r 1.3 + 1 t) through the plate at each new tap must be solid B1o (>= 0.999).
  Goes on along -y, removal +y; print face-down (y 44.8 face on the bed, boss in a pocket: NOT flat; or rim-down with the face up: rim on the bed, the face is a 104 wide roof:
  support). Neither is clean: print notes say so, main slices. K80: farthest point (52.1, 49.3): r 71.7.
  Checks it rides: own gate (seats: boss feet r 6 on B1o), shrink (datum T03), slide-off (+y, steps 2), screws (three more rows), K80, sweeps over q1 / q2 / fold with the
  other parts, cover to cover (cheek over the deck: 0.5, gate cheek_over_puck_ge_0p3). SPRING 2 (main 12-16, arm session's numbers): the old keep-out fan (y 19..60, plane 'not final') is replaced by the real
  coil slab y 52.55..77.95 about the post (-8.92, 178.98): gated for every link-1 cover, the cap top y 49.3 is 3.25 clear (need 3.0). The robot ships without the kit: the cap is a full
  closed cap. With the kit the cap is reprinted with a window: no boss / seat / screw lies in the window box x +-19, z 141..191 (gate cheek_no_feature_in_spring2_window); the
  variant (window + d13 post columns cut) is built and REPORTED as cheek_kit_variant, not gated. Renders: SH6_cap_* / SH6_nocap_* (shoulder from six sides), CV01_cheek_q2_-10 / _186. Renders: CV1_cheek_inside, CV01_cheek_iso, and ARM6_* = the whole arm with every cover STEP present, from six sides.
Rev 6 (2026-12-15, after cloud job 26 = rev 5 built, all_true True, and its final review: READY for a first print, one addition).
THIS REVISION HAS NOT RUN: ast.parse + name scan + hand arithmetic only (no CadQuery on the Mac). Every number marked (hand) is a hand value until the cloud run.
Rev 6, what changed. ONLY THE HUB's geometry changed: CV1_front / CV1_rear are built by the same lines with the same numbers as rev 5 / 4 (ported to Onshape; the job compares their STEPs with job 26's).
  1 LOCATING RIB (review finding 1: the hub hung on 2 bosses 37 apart in a flat 0.8 rear skin; under 1 N at the crown moved the mouth 2 mm towards CV2_in's T06 head, 2.15 away).
    The pad rib (x +-3) now also runs inboard of the cheek, from the rear skin (y -94.45, fused in) to HRIBG 0.3 off the cheek's inboard face (y -82.85), z 221 .. the skin (233.4),
    and above z 229.0 (HPADG over the cheek top) it runs on into the old pad (y -81.25..-77.5): ONE rib, L-shaped in the y-z plane. It faces the cheek over z 221..227.2 (below the
    1.0 edge break) x 6 wide. What it passes (arm_v2b.py :84 / :164 / :166 / :761, hand): the top J2 rear screw, M4 ISO 7380 at (0, 215.2) on PCD 106, head d7.6 to z 219.0,
    y -84.75..-82.55: 2.0 under the rib (need 1.2; 1.54 after 0.4 % shrink, need 1.0); the motor's rear cap d94 through the cheek hole, to z 209.2, y to -91.2: 11.8; the cheek
    is solid behind the face there (tap hole to z 217.3, hole d95 to z 209.7). Goes on along +y (the rib leads and stops 0.3 short of the face; over the cheek top it has the
    pad's 0.8). Print, rear face on the bed: the rib stands straight up from the rear skin and the old pad now sits on it: the pad shelf needs NO support any more.
    Checks: seat zone (exempt against B1 only) = the rib's last 1.3 + the join; 'CV1_hub rib' row in rest pads (exact 0.25..0.4, >= 0.25 after shrink, wall behind it,
    samples); hub_rib_after_shrink_ge_0p25 in the shrink booleans; the rib is in the hub solid for the slide-off.
    NOT added: the two low rests left / right of the screws. The failure found (mouth towards T06 = crown towards +y) is stopped by the top rib alone: it and the two bosses are
    three points 116 apart in z. Low rests would only stop the opposite rock (mouth away from the band). The cheek face below the screw line carries M4 heads at (0, 109.2) and
    (+-31.2, 119.3), the tie head, plugs and keepers, and what lies at z 75..100 cannot be located without the kernel: a 0.3 rest placed blind is not clean. Instead the run
    reports 'rest candidates' (two boxes at x +-40, z 86..96: exact distance to every link-1 body), not built, not gated.
  2 LOOK: the hub's +x side wall (x 71.2..72, outboard of the apron, y > -84.05) no longer stops at z 84.4: it runs down to HBEVG 0.5 (normal) over CV1_front's plinth bevel
    plane: bottom edge z 74.90 at x 72, 75.38 at x 71.2, one straight line from the apron to the mouth. Slide-on along +y: the bevel is a plane along y, the wall travels in
    its own plane (plinth face x 72 flush below it). Hub over puck: 0.50 nominal (was 8.232); hub shrunk about its screws: the wall foot moves 0.29 in / 0.12 up: about 0.45;
    front half shrunk about T02: about 0.53 (need 0.3). No new support: the strip stands on the apron part of the same wall. Nearest metal: base plate edge (66, 74.92) 5.2.
    Inside soap_upperarm.py's hub keep-out (hub_poly: R 72 tombstone down to z 67.2). The -x side is not touched (open for the J2 loop).
  3 Print note: the pad shelf text was stale (6 x 5.7; it was 6 wide x 4.4 high, 3.75 deep) and is gone with 1. Install note: square the hub by eye before tightening (d3.4
    holes allow about +-1.4 at the crown), snug only; CV2_in's T06 is behind the hub rim: band service = hub off.
  4 SPRING2_KIT (default 0, as soap_upperarm.py; K-WITHDRAWN1): the withdrawn spring-2 kit STEPs (SA2, SB2, posts, coil / bracket envelopes) are NOT loaded, are not MISSING
    inputs, and the two gates that only they feed ('coil', 'bracket') are absent from pass_own_only / VERDICT; one line says so. SPRING2_KIT=1 = rev 5 behaviour.
    WRIST_NB (default 0): the wrist covers CV4_* / CV5_* are not read as neighbours (soap_wrist.py is a different, unbuilt design now); one line says so; WRIST_NB=1 = rev 5.
  5 Renders: CV1_hub_inside_a / _b (hub ALONE, from the mouth side) and CV01_hub_front_junction (hub +x wall over the plinth bevel).
  6 K80 (arm session; covers_v2b.py :60-62 / :88-91): everything that turns with J1 stays within plan radius 124 of the J1 axis (x 0, y 0) for z 0..400 (LIFT_INTERFACE.md
    keep-clear r 125). Gate k80_j1_radius_ok for the three parts and their four screw heads (high seat) as bodies: common volume with the ring r 124..400, z -10..400 < 1e-3 mm3;
    max vertex / sample radius per part and anything below z 0 are printed. Hand: hub rear corners (+-72, -94.5) 118.8 as boxes, 116.8 with the R 5 edge round; crown (0, -94.5)
    94.5; lowered wall (72, -84.05) 110.7; rib 94.5; hub screw heads (+-21.4, -87.2) 89.8. Base halves: cone r 90.5, but the plinth's inboard corners (+-72, -74.7) reach
    103.7 as boxes, 101.7 with their R 5 (front half; the rear half ends at y -58.55 / x -61.5 by the notch: 90.5); puck screw heads 82.2. Nothing below z 54.2.
  Not changed: both base halves, the sharp cut corner, pad gap, floors, mouth, service order.
Rev 5 (2026-12-15, after Astra's second opinion on rev 4: out/astra_cv1_rev4.md, NOT READY, two hub changes).
Rev 5, what changed. ONLY THE HUB's geometry changed: CV1_front / CV1_rear are built by the same lines with the same numbers as rev 4 (job 21: 13.6 / 11.3 cm3; they are being ported).
  1 Hub cheek pad: its tip is 123.36 above the hub's screw datum (z 105.14 -> 228.5): 0.4 % print shrink = 0.49 > the 0.30 gap, so the pad would bind (-0.19). HUB pad gap alone
    0.30 -> 0.80 (HPADG; the two base-plate pads keep PADG 0.30: they are 0.3 above their own datum plane). Acceptance: nominal 0.75..0.90 exact, and >= 0.25 with the hub scaled
    0.996 about its screw datum (hand: 0.80 - 0.004 x 123.86 = 0.305).
  2 Hub screws: HFLOOR 2.50 -> 2.80. With a seat 0.2 low the longest M3 x 8 ended 0.36 inside the cheek's far face (J2 flange behind it; need 0.5): now 0.66; engagement at the
    shortest screw on a seat 0.2 high 7.71 - 3.00 = 4.71 (need 4.5). All four screws now carry seat -+0.2 columns (tip: longest screw, low seat; engagement: shortest, high seat;
    head: high seat). T01 / T02: engagement 6.03, tip 0.66 past the plate (open: need 1.0 to anything behind; job 21 2.31 nominal -> about 2.11).
    T02 head on the bevel: the recess edge (r 3.3) is lowest at x 61.3: 74.32 + 0.6 x (72 - 61.3) = 80.74; head top on the high seat 78.4 + 0.2 + 1.65 = 80.25: 0.49 under (need 0.3).
    Rev 4's check read 0.35 nominal (ring r 3.5..4.4 on a 0.4 grid): it would have read about 0.15 with the high seat. The rim is now measured at the recess edge itself (local
    0.2 mm samples, r 3.2..3.6, 36 sectors, all must have skin) and the bevel value is also computed analytically; both must hold.
  3 K-SHRINK2 gates (as soap_forearm.py / soap_upperarm.py): each part scaled 0.996 about its screw datum (hub: midpoint of the two CV_SH axes on the cheek face; halves: their tap
    on the plate top): own metal / plug envelopes / fixed cables after shrink (exact, need 1.0; Astra by hand: deck to head 1.197, hub to CP_J2S about 1.18), hub against the
    puck halves (>= 0.3, no overlap; nominal 8.232 / 24.461), half against half at the tongues (no overlap either way; 0.1 - 0.004 x 8.2 = 0.067 left by hand), hub pad (1).
    Booleans own_shrunk_ge_1p0, hub_puck_shrunk_ok, halves_clear_with_differential_shrink, hub_pad_after_shrink_ge_0p25, in VERDICT and pass_own_only.
  4 Hub mouth y -42.5 -> -42.8: CV2_in's T06 head top is y -40.45, -40.65 on a high seat: 1.85 from the mouth (need 2.0); now 2.15. What else the mouth plane feeds (checked):
    soap_upperarm.py's hub keep-out is radial only (RHUB 72 + MH 2.0 for everything inboard of its lip plane; its YHUB is not used in any cut), so CV2_in's 2.00 to the hub is
    radial and unchanged (its side face y -43.2 still laps the hub by 0.4); HUBCUT (x / y -81), the tie-head boxes (cheek faces) and HUB_CLIP_R (y -54.5) do not use it. A shorter
    hub only moves away from link 2. Cost: 0.3 more of the J2 can's end ring is bare. The T06 proxy body here now has the high-seat head (y -40.65).
  5 Slide-off: steps <= 2 mm over the whole travel for every part (rev 4: 3 mm, then up to 35), and the installed cover-screw heads (high seat) of the parts still fitted are
    bodies; the tie-head boxes and the T06 head already were.
  Not changed: the sharp cut corner, the look, both base halves.
Rev 4 (2026-12-15, after cloud job 17 on rev 3; rev 3 = after the independent review of job 11).
Rev 4 (job 17 not_true: cables_moving_ge_3, inputs_complete, one_solid, pads_ok, screws_heads_recessed, slide_off_cables), what changed. The rev 3 text below still holds except where
this block says otherwise (hub notch, rear half's inboard strip, removal sequence):
  1 one_solid: the stray solid of CV1_rear was the rear half's piece of the puck end wall BELOW the base plate (x -61.5..-49.7, y -74.7..-73.9, z 54.2..67.3, about 0.12 cm3): the plate
    opening cut it off the wall above, and the skirt it would join is inside the plinth cavity. It is gone with 4 (the rear half has nothing inboard of y -58.55). Every solid of a part
    with more than one is now printed with volume + bbox.
  2 pads_ok: hub pad wall_under_tip 0.969 = 0.5 mm3 missing of 16.05 = two 1.0 edge breaks on the cheek's top (2 x 0.3 x 0.3 / 2 x 6). Pad now starts 1.3 in from each face (HPY).
  3 screws_heads_recessed: the rev 3 CHECK was wrong, not the heads: it took the lowest cover point above the seat within 4.5 of the axis, which is the recess wall itself (seat 78.4 +
    grid = 79.2 -> -0.85). Heads: top z 80.05; T01 deck 83.9 (3.85 under), T02 lowest rim of the bevel at x 61.3: 80.74 (0.69 under); the hub rim is at 84.4. Now measured as the
    lowest RIM of the recess (highest skin point per 22.5 deg sector, r 3.5..4.4 from the axis) minus the head top. Nothing proud; seat and screw unchanged (M3 x 10, engagement 6.23).
    Driver: 50 free above the head (J2 can at 60): 2 mm L-key or a 1/4 in bit on a flat ratchet, not a screwdriver.
  4 slide_off_cables: with the arm wired the rear half must pass the 4 drum-up leads (surfaces x -65.35..-79.75) on its way off along -x. Blocked = everything of the rear half inside
    the leads' (y, z) shadow: the upper leads' bend (R 19 about y -43.8 / z 81.7, tube r 3.45: shadow outside r 15.55 of that point, z <= 81.7) and their risers (y < -59.35 above).
    Fix (option a, by deletion): the rear half is cut by that shadow + 0.8 (CORR): it now ends at y -58.55 at deck level, and the T01 boss loses a sliver on its inboard side below
    z 78.4 (0.68 left beside the head recess at the seat, 0.77 beside the screw hole at the plate: hand). The strip x -61.5..0, y -74.7..-58.55 (deck + end wall) is DELETED, not
    given to the front half: it would be a 61 mm long 0.8 strip held from x 58, and it only hides the plate top under the J2 can from someone looking through the open notch.
    Why not b (slot): the whole x extent of the rear half passes the leads, so a slot = this cut. Why not c (other direction): +-y is blocked by the lip in the deck slot (1.4 / 7.75
    of travel), +z by the J2 can and B1o over the deck. T01 stays the rear half's screw: its boss (x -60.5..-51.5) is 4.85 from the leads at rest and clears them on the slide.
    cab_rise is now 5 deg cylinder chains (rev 3: 15 deg boxes, which over-read the bend by up to 3 mm).
  5 cables_moving_ge_3: (i) loop J4a / J4b / J4u against CV1_front were NOT real: all three worst poses have q3 -181.5 with q2 0 / 0 / 39, which V2-FOLD / A9 forbid (q3 < -175 needs
    q2 >= 130). cable_screen.cloud_in only applies V2-FOLDWRIST; the cable poses are now filtered with the same fw_ok as the fold sweeps (numpy on the Mac: no legal pose under 8 for
    any of the three). (ii) loop J2 -6.56 against CV1_hub IS real: the J2 service loop (d 13.4) is anchored at (-72, -66, 125) and rises along x -72, y -66 = the hub's -x side wall
    plane, then swings out to x -195 / y -160 with q2 (at q2 -10 it lies over the hub's shoulder up to z 220). It cannot be enclosed (sweeps 120 mm out) and nothing can stand
    inside it (cheek at x -66), so the hub is cut away on that side: nothing at x < -54 outboard of y -81 (HUBCUT; rev 3: notch x < -61.5, y > -76.5, z < 132). numpy on the Mac with
    the s18 loop points: 3.8 at x < -55, 6.6 at x < -50 (need 3.0). The J2 can's -x side, the J2 plug and keeper and the loop stay bare: OPEN ITEM (or the loop is re-routed).
  6 LT_L: the turned tray cad/assembly/onshape_param/armv2p/ref/loops_fbfa5453/LT_L.step is used when present (else out_loops + the STALE flag as before).
REMOVAL SEQUENCE (arm wired, any q1, arm at home): 1 hub screws (2 x M3 x 8, from -y), hub off along -y. 2 T02 out, front half off along +x. 3 T01 out, rear half off along -x past
  the leads (0.8 beside the risers; the leads need not be touched). Install is the reverse. [CV0_lid only with LID=1.]

Recipe as soap_forearm.py: outer form minus the same form inset by the wall (0.8), then trims, bosses, pads, split. Material: PETG only.
  CV1_hub    inboard block over the inboard cheek + J2 motor. ONE constant tombstone section (R 72 about J2, sides x +-72) from y -94.5 to the mouth y -42.5,
             open bottom (apron to z 54.2 inboard of the cheek, rim at z 84.4 = 0.5 over the puck deck outboard of it). 2 x M3 x 8 into the 2 EXISTING CV_SH taps
             in the B1 cheek (+-18.54, y -82.55, z 105.14), one rest pad on the cheek top edge (0.3 off). No vent slots (VENTS=1 brings the 7 slots back: no
             thermal case for them was found in the cover docs).
  CV1_front / CV1_rear   base puck r 90.5, split at x 0, 31 deg cone to the deck (z 83.9). Plinth x +-72 (flush with the hub sides), y -74.7..-28, closed at its
             inboard end by a 0.8 wall with R 5 corners (RE_H; the wall is open where the base plate passes: |x| <= 67.3 below z 76.2), front top bevel as rev 2
             (same plane). One screw each (T02 front / T01 rear, M3 x 10), one d6 rest pad each on the base plate top at (+-50, 12), 0.3 off. Lapped seam: 2 tongues
             under the flat deck, 1.5 thick (rev 2: 0.7), 6 long, 0.1 under the other half's skin.
  CV0_lid    link 0 lid over the LT loop tray. OUT of the default build (LID=1 builds it): the 3 LT bosses it screws into (LB1..LB3) do not exist in
             v2_arm_r14/loops_v2b.py or anywhere else in the repo (grep 12-15), and it is 1.4 from the moving J1 loop (need 3). OPEN ITEM: needs bosses on the tray.
Review of rev 2 (job 11), what was done:
  B1 (blocker, reviewer right): rev 2's hub had a round neck R 63 from y -54.5 to the mouth, joined to the R 72 body by a 0.8 end wall at y -55.3..-54.5 whose only
     opening was r 62.2. That wall and the neck ring cannot pass the inboard cheek (tombstone R 66 / x +-66, y -82.55..-76.2, arm_v2b.py:136) when the hub slides on
     along +y, and the closed ring round the r 60 can blocks any other way on. Now no section is smaller than the metal inboard of it: inner section R 71.2 / +-71.2
     everywhere (cheek 66 + 5.2; keeper KP_J2 / KP_J2S walls to |x| 63.7; dummy-plug tail CP_J2S to x 69.72: 1.48 on the flat).
     Why the neck existed, and why the plain tombstone is taken back (hand): the forearm's B3c bottom edge passes 80.5 from the J2 axis at q3 -181.5 and is within
     108 of it only for q3 < -175.5; firmware V2-FOLD then needs q2 >= 130, which puts it at 52..108 deg about J2 (above the axis), over the R 72 arc: 8.5 radial.
     The tombstone's lower corners (r up to 106 from J2) are below the axis and are not reached by link 3 in any allowed pose (rev 2's corner hit came from the
     wrong 'feasible' filter of run 1: q2 about 45 with q3 -181.5, forbidden). Links 4..6 are not provable by hand: the fold sweeps decide. HUB_CLIP_R=<r> clips
     the hub outboard of y -54.5 to that radius about J2 if they hit (the opening then stays >= the cheek: use >= 74).
     New gate 'slide_off' (as soap_forearm.py): every part is moved stepwise along its removal direction against the own-link + adjacent bodies, exact volume.
  M1 neighbours: every input STEP is logged with md5 + bbox + mtime (json 'inputs'); a missing or stale input is a False in the verdict (inputs_complete).
     CV3_in rev 8 (bbox [216.8, 460.0, -76.0, 0.0, 111.9, 340.5]): its y -76 is the J3 dome, r 30 about the J3 axis: always >= 264 - 30 = 234 from J2, so it never
     comes near the hub (r <= 106) or the puck (J3 is never lower than z 116). Its side panel (y -52..-51.2, x <= 460) passes >= 101.8 from J2 at q3 -181.5 (hand).
  M2 cables: a cable on the SAME link as the cover (fixed to it) needs 1.2 like own metal; a cable that moves relative to the cover needs 3.0.
       drum leads / ramp (cab_drum, cab_ramp, link 1) and the 4 'drum up' leads in the HOLD notch (cab_rise, new, link 1): fixed for CV1_* -> 1.2 (puck to drum
       leads 2.61 exact in job 11: passes). For the lid they move -> 3.0.   J1 loop in the tray (cab_loop): moves against everything -> 3.0 (lid 1.4: FAILS; puck 4.4).
       Loop J1 / loop J2 / rise leads from the s18 cable model (cable_screen.cloud_in) are now checked too (need 3.0; 'drum up' 1.2); not run = False.
  M3 lid: see CV0_lid above.
  M4 fold: the old q2 x q3 x q4 grid stays; a fine screen is added over q2 (4), q3 (<= 20), q4 (<= 20), q5 (20), q6 (18) under ALL firmware rules (A9, V2-FOLD,
     V2-FOLDWRIST, A11 incl. |q5| <= 60, wrist rule, V2-SS4) on 5 mm voxel clouds with a numpy FK; every pose whose coarse gap is under 2.0 + 4.4 (voxel error bound)
     is then run at full density. Not all refined / time budget hit = False (fold_fine_complete). The render of the forbidden pose q2 56 / q3 -181.5 is gone.
  M5 looks: (a) plinth flush with the hub sides + closed end (above); (b) HOLD notch: the 4 J1 leads are final and stand OUTSIDE the cover planes (x -65.7..-79.75,
     y -73..-35.8, z up to 128; hub side and plinth wall are at x -72), so the notch cannot close without a 10 mm pilaster (not designed: OPEN ITEM). The hub's notch
     now starts at y -76.5 (was -89), 3.5 from the leads; it must stay open to the mouth because that wall would otherwise have to pass through the leads on the way
     on. Notch top z 132 = 4.0 over the lead ends (z 128). (c) vent slots deleted.
  M6: rest pads + thicker tongues (above). No second screw: TAPS.md has one unused tap on link 1, T03 on B1o (41, 39.6, 139.57), 56 above the deck, on the face
     left to the second J2 spring, and only on the +x side.
  Minors: the own gate runs on the FINISHED parts (bosses, pads, tongues), exempting only the declared seats, and uses the exact distance wherever the cloud reads
     under 2.0; plug / cap envelopes (capenv) are now measured (rev 2 skipped them: CP_J2S's tail was 0.17 INSIDE the hub's R 9.2 inner rear corner by hand; rear
     edge round 10 -> 5 gives 1.46); cover screws are bodies (tip at the longest screw, engagement at the shortest, head recess, driver path); print options per part.
INSTALL ORDER (removal is the reverse): [CV0_lid, only with LID=1: lowered along -z with J1 turned to about 115 (76..155), before anything else]; CV2_in (upper arm,
  needs the hub off); CV1_front along -x and CV1_rear along +x (either first), then T02 / T01 from above (2 mm hex key, 50 mm free under the J2 can: no long driver);
  CV1_hub last along +y, 2 x M3 x 8 from inboard. T01 / T02 are under the hub: the hub comes off first.
HOLD: see M5 (b). Second J2 spring (approved 12-14): keep-out fan sampled below (json 'spring2_keepout_gap'). No cover on the outboard cheek B1o.
FOLD classes per pose as rev 2: 'hit' (bare links 3..6 < 1.0 from bare link 0 / 1), 'margin' (1.0 .. FOLD_MARGIN), 'free'; 'margin_needed' = the bare gap the planner
  must keep for every cover to have 2 mm. STRICT=1 builds the rear half + hub only.
Env: RENDER=0, CHECK=0, STRICT=1, LID=1, VENTS=1, RE_H (5), HUB_CLIP_R (0 = off), SLIDE=0, FINE=0, FINE_BUDGET_S (1200), FOLD_REFINE (400), FOLD_MARGIN (7.0),
  CQW (cadquery-workshop path), OWNONLY=1 (build + STEPs + the own block + json, exit 0; json has 'own_only' and 'pass_own_only', no 'verdict').
Rev 3 notes follow.
Out: out/soap/CV1_*.step [CV0_lid.step, CV0_ref_LT_bosses.step with LID=1], soap_shoulder.json, CV01_*.png. Run: python soap_shoulder.py
Expected run time (hand): build 1 min, clouds 1, own + exact 4, slide-off 6, screws 1, q1 / q2 sweeps 4, old fold grid 5, fine screen 5..10 + refine <= 7: about 35 min."""
import os, sys, json, math, time, hashlib
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'soap'); os.makedirs(OUT, exist_ok=True)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py')); KIT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'cloud_jobs', 'v2_arm_spring2', 'out'))
LOOPS = os.path.join(os.path.dirname(ARM), 'out_loops')
RENDER = int(os.environ.get('RENDER', '1')); CHECK = int(os.environ.get('CHECK', '1')); STRICT = int(os.environ.get('STRICT', '0'))
OWNONLY = int(os.environ.get('OWNONLY', '0'))                   # 1: own-metal / own-cable / seat block only (with worst points), json, exit 0
if OWNONLY: CHECK, RENDER = 1, 0
RENDER_ONLY = int(os.environ.get('RENDER_ONLY', '0'))           # rev 8: 1 = build (STEPs rewritten) + renders, no checks / sweeps
if RENDER_ONLY: CHECK, RENDER = 0, 1
SPRING2_KIT = int(os.environ.get('SPRING2_KIT', '0'))           # rev 6 (4): 0 = the withdrawn spring-2 kit STEPs are not loaded and their two gates (coil, bracket) are not in the verdict
WRIST_NB = int(os.environ.get('WRIST_NB', '0'))                 # rev 6 (4): 0 = the wrist covers CV4_* / CV5_* are not read as neighbours (unbuilt redesign)
CHEEK = int(os.environ.get('CHEEK', '0'))                       # rev 7: 1 = also build CV1_cheek (cap over the outboard cheek plate B1o; needs the new taps N1 / N2)
LID = int(os.environ.get('LID', '0'))                           # 1: also build CV0_lid (open item: its LT bosses do not exist)
VENTS = int(os.environ.get('VENTS', '0'))                       # 1: the 7 slots of rev 2 over the J2 can
SLIDE = int(os.environ.get('SLIDE', '1')); FINE = int(os.environ.get('FINE', '1'))
FINE_BUDGET_S = float(os.environ.get('FINE_BUDGET_S', '1200')); FOLD_REFINE = int(os.environ.get('FOLD_REFINE', '400'))
FOLD_MARGIN = float(os.environ.get('FOLD_MARGIN', '7.0'))
CQW = os.environ.get('CQW', '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop')
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; GRIP_REAL = g['GRIP_REAL']; Z2 = g['Z2']; zb1 = g['zb1']; zb0 = g['zb0']; ci0 = g['ci0']; ci1 = g['ci1']; dist = g['dist']; cylS = g['cyl']; AX = g['AXES']
MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
T = 0.8
RE_H = float(os.environ.get('RE_H', '5.0'))  # hub rear edge round and the plinth's two inboard corners (rev 2: 10). 10 puts the R 9.2 inner corner (centre x 62.0, y -84.5) 0.17 INTO the
                                          # dummy-plug tail CP_J2S (arm_v2b KCAPS: x to 69.72, y -89.81..-84.31, z 148.1..159.1): 9.2 - hypot(7.72, 5.31). 5: 4.2 - hypot(2.72, 0.31) = 1.46 (hand)
RH = 72.0; YH0, YH1 = -94.5, float(os.environ.get('YH1', '-43.1'))   # rev 11: mouth -43.1 (rev 10 -42.8): T06 head 2.45, 2.25 with the 0.2 rock at its height
#       # hub tombstone: cheek R 66, keeper walls to |x| 63.7, plug tail to x 69.72 (y -90..-84); motor rear to y -91.2. Mouth: rev 5 -42.8 (was -42.5): 2.15 from the T06 head top on a high seat (y -40.65)
RCH = 66.0                                # inboard cheek radius about J2 (arm_v2b.py:136 tomb(-66, 66, zb0, Z2, 66))
ZS0, ZS1 = float(os.environ.get('ZS0', '54.2')), 83.9   # rev 11: 54.2 = tray lid inner band top 52.2 + 2.0 (the halves sit on the base plate: no play in z). rev 10: 53.7
ZHB = float(os.environ.get('ZHB', '55.1'))                      # rev 11: hub apron bottom: 52.2 + 2.0 + 0.83 (drop of its +x corner at full mounting play) = 55.03
RP = 92.5                                 # rev 10: flush with the tray's inner ring wall (r 90 .. 92.5, LT_rim_L.stl); was 90.5. puck: LD drum r 73, J1 leads on it to r 86.7 (cable_fast 'drum up': r 83.6 + 3.1), top z 65.8
ZC = 66.3; NX, NZ = 15.0 / math.hypot(15.0, 25.0), 25.0 / math.hypot(15.0, 25.0)     # cone / bevel line from (RP, ZC), rising 0.6 per mm towards the axis; unit normal. rev 10: (92.5, 66.3) lies on the SAME cone line as rev 9's (90.5, 67.5): only the ring r 90.5 .. 92.5 under it is new
PHI = math.degrees(math.atan2(NX, NZ))    # 30.96 deg
RE2 = 4.0                                 # soft radius on the two cone edges
XPF = RH                                  # rev 3: plinth front face flush with the hub side (rev 2: 68.2); the base plate edge (x 66) is now 5.2 inside it, as at the rear
ZPF = 76.6 - (XPF - 68.2) * 15.0 / 25.0   # 74.32: the SAME bevel plane as rev 2 (through x 68.2 / z 76.6): inner face 1.77 over the plate's top front edge (66, 74.92), job 11 exact
YP1 = -28.0                               # plinth outboard face: the base plate edge x 66 is at r > 71.7 inboard of y -28 and would poke through the cone
ZHUB = ZS1 + 0.5                          # hub bottom rim over the deck (rev 2: 0.3; two prints at +-0.2 each)
CVSH = [(-18.54, 105.14), (18.54, 105.14)]                      # existing M3 taps in the inboard cheek, axis -y
T12 = dict(T01=(-56.0, -54.2), T02=(58.0, -54.2))               # TAPS.md, axis +z, plate top zb1
HOLD = (-200.0, -61.5, -89.0, -36.0, 0.0, 132.0)                # x0, x1, y0, y1, z0, z1: open notch in the PUCK. The 4 'drum up' leads (cable_fast.py, link 1, final) leave the drum at
                                                                # y -35.8 (x -69.6 / -76.3), bend up to y -62.8 / -69.5 and rise to z 128: surfaces x -65.7..-79.75, OUTSIDE the plinth wall (x -72)
HUBCUT = (float(os.environ.get('HUBCUT_X', '-55.0')), float(os.environ.get('HUBCUT_Y', '-78.2')))   # rev 11 (was -54 / -81): nothing of the HUB at x < HUBCUT_X outboard of HUBCUT_Y above z HUBLOW[0]. numpy on the cable model, 16 pitch poses of the J2 service loop (d 13.4):
                                                                # side wall to y -78.2: 3.76 (to -78.0: 3.59, -77: 2.73); arch edge at x -55.2: 3.69 (-56: 3.26, -58: 2.07); need 3.0 + 0.4 sampling
HUBLOW = (float(os.environ.get('HUBLOW_Z', '116.0')), float(os.environ.get('HUBLOW_Y', '-75.9')))   # rev 11: below z 116 (the loop starts at z 125 - 6.7) the cut starts at y -75.9: USB lead (-69.6, -69.5, r 3.0) 3.6, AB1 3.8
HUB_LOWWALL = int(os.environ.get('HUB_LOWWALL', '1'))            # rev 11: the hub's two side walls run down to ZHB between the apron (y -84.05) and y HUBLOW_Y (-x) / the plinth end - 0.5 (+x)
HUB_NECK = float(os.environ.get('HUB_NECK', '0.8')); NECK_Y = (-49.0, -46.5); NECK_Z = (94.0, Z2 + 6.0)   # rev 11: +x wall's mouth lip stepped in by HUB_NECK (45 deg ramps y -49 .. -46.5): band lip at x 74.0 -> 2.8, 2.3 at full play
SEAMG = float(os.environ.get('SEAMG', '0.1'))                    # rev 11: each base half ends this far short of x 0 (they touched: 0.1 of float overlapped 6.7 mm3)
PROBES = int(os.environ.get('PROBES', '1'))                      # rev 11: 1 = the two NOT-built closing candidates are swept as PROBE_ bodies (reported only)
                                                                # wall plane, swinging to x -195 with q2) needs 3.0. Also clears the 4 leads (y >= -72.95). Open to the mouth: the hub goes on along +y
LEADC = (-43.8, 81.7, 19.0, 3.45); CORR = 0.8                   # upper drum-up leads: bend centre y / z, bend radius, tube radius (AB1 d 6.9); slide clearance of the rear half past them
ALT_LT = os.path.normpath(os.path.join(HERE, '..', '..', 'assembly', 'onshape_param', 'armv2p', 'ref', 'loops_fbfa5453', 'LT_L.step'))   # the turned (ROT 102) tray
NEW_LT = os.path.normpath(os.path.join(HERE, '..', '..', 'assembly', 'onshape_param', 'armv2p', 'out', 'LT_rim_L.step'))               # rev 10: the tray with the rim all round (arm session 12-16: outer r 144.5, top z 51, chords x 99.5 / y 96.5); LT_OLD=1 = the tray before it
LT_OLD = int(os.environ.get('LT_OLD', '0'))
def lt_path():
    if not LT_OLD and os.path.exists(NEW_LT): return NEW_LT
    return ALT_LT if os.path.exists(ALT_LT) else os.path.join(LOOPS, 'LT_L.step')
YN = -54.5; HUB_CLIP_R = float(os.environ.get('HUB_CLIP_R', '0'))   # optional: outboard of YN nothing of the hub beyond this radius about J2 (only if the fold sweeps ask for it)
YA1 = ci0 - 1.5                                                 # hub apron: inboard of the cheek (y < -84.05) the hub runs down to the skirt bottom; the puck starts outboard of the cheek
YQ0 = ci0 + 7.85                                                # puck inboard end y -74.7 (cheek outboard face -76.2 + 1.5), now a closed wall
TUN = (67.3, zb1 + 1.28)                                        # the base plate (|x| <= 66, zb0..zb1) passes the puck's end wall through this opening: 1.3 beside / under it, 1.28 over it (the inner
                                                                # bevel is at z 76.207 at x 67.3: the opening stops just under it)
PADG, PAD_R = 0.3, 3.0                                          # rest pads: tip 0.3 off the metal (a nominal touch cannot be printed, soap_forearm.py pads_rule), d6
PADS_P = dict(CV1_front=(50.0, 12.0), CV1_rear=(-50.0, 12.0))   # on the base plate top (solid there: LD screw (+-56, 4) 10 away, DBL edge r 40 11.4 away, lip notch from y 19.95)
HPADG = 0.8                                                     # rev 5 (1): the HUB pad's gap (PADG 0.3 would close by 0.49 when the hub shrinks 0.4 % about its screws, 123.4 below the tip)
HPAD = 3.0; HPY = 1.3                                           # hub pad: rib x +-3, y ci0 + 1.3 .. ci1 - 1.3 (the cheek's top edges are broken 1.0: job 17), on the cheek's top (z 228.2)
HRIBG = 0.3; HRIBZ0 = 221.0                                     # rev 6 (1): locating rib inboard of the cheek: 0.3 off the cheek's inboard face (y ci0), from z 221 (top J2 rear M4 head to z 219.0) up to the skin
HBEVG = float(os.environ.get('HBEVG', '1.2'))                    # rev 11: 1.2 (rev 10 0.5: +0.25 deg of hub play left 0.097): wall end moves 0.87 at full play
#                                                    # rev 6 (2): the hub's +x side wall ends this far (normal) over CV1_front's plinth bevel plane
K80_R = 124.0                                                   # rev 6 (6): everything on link 1 stays within this plan radius of the J1 axis for z 0..400
co0 = g['co0']; co1 = g['co1']                                  # outboard cheek plate B1o: y 33.25 .. 39.6
CHK = dict(T03=(41.0, 139.57), N1=(-41.0, 139.57), N2=(0.0, 201.0)); CHK_NEW = ('N1', 'N2'); CHK_DATUM = 'T03'   # rev 7: cheek cap taps (x, z) on B1o's outer face y co1, axis +y. N1 / N2 are REQUESTED taps (12-16)
CK_BOSS = 6.0; CK_SEAT = 6.3                                     # rev 10 (K-TWOLINE1): cheek cap boss r 6.0 (was BOSSR 5.7: ring 0.70 round the r 5.0 recess of N1 / N2, now 1.00; T03 1.20); its declared seat zone r 6.3
CKG = 1.9                                                       # rev 9: cap to B1o / B1 lip, was 1.3 (job 39: 0.908 after shrink)
RCK = 50.0 + CKG + T; YC0 = co0 - float(os.environ.get('YC0_OFF', '1.95')); YCF = co1 + 5.2; RE_C = 3.0       # cap: R 52.1 / x +-52.1; rim from y 31.1; flat face outer y 44.8 (M5 heads to co1 + 2.75); face edge round
RDK = 18.97 + 6.5 + 1.3 + T; YCD = co1 + 1.6 + 6.0 + 1.3 + T; RE_D = 2.5  # round boss over the 6 M6 heads + washers (reach r 18.5, top y 47.2) AND the two spring-2 post heads if fitted (ISO 7379 d8: head d13 x 5.5 at r 18.97, top y 45.1): outer r 27.57, top y 49.3
CFLOOR = 2.8; CK_REC = dict(T03=4.8, N1=5.0, N2=5.0); CK_HOLE = dict(T03=1.7, N1=2.0, N2=2.0)      # boss floor under the head (as the hub); recess r for the d6.9 flange; through-holes (datum d3.4, the others d4.0)
TT = 1.5                                                        # tongue thickness (plate top 74.92 and DBL top 79.67 are >= 1.7 below it: room down to z 76.1 by hand)
SEAT_R = 6.0                                                    # declared boss seat zone round a tap axis
_FL = dict(std='ISO 7380-2 M3 x 8 A2 flanged (McMaster 97654A675) + 1 ISO 7089 M4 A2 washer (Bolt Depot #4514)', d=3.0, L=8.0, tol=0.29, head_d=6.9, head_h=1.65)
SCREW = dict(cheek=dict(_FL), CV1_hub=dict(_FL), puck=dict(_FL), puck_T01=dict(std='ISO 7380-1 M3 x 10 A2 (Bolt Depot #7220), NO washer: locator', d=3.0, L=10.0, tol=0.29, head_d=5.7, head_h=1.65))   # rev 8 (F12): every cover screw flanged on an M4 washer (was plain M3 x 8 / M3 x 10 on hub / base halves)
WASHER = dict(od_max=9.0, od_min=8.64, id_max=4.48, t=0.8, t_tol=0.1); WT = WASHER['t']; PREC = 4.8; BOSSR = 5.8     # washer; recess r (OD 9 + 0.6, F-HEAD1); boss r (rev 10, K-TWOLINE1: 5.8, was 5.7: ring round the washer recess 1.00, was 0.90: hub x 2, T02)
TORQUE = 0.6; KNUT = 0.2; FPRE = TORQUE / (KNUT * 0.003); PETG_YIELD = 40.0; BEAR_LIM = 0.6 * PETG_YIELD              # 1000 N; 24 MPa (see header F12)
HUB_HOLE_R = (1.6, 1.7)                                         # rev 8 (F9): hole 1 d3.2 (datum), hole 2 d3.4
TAB_OLD = int(os.environ.get('TAB_OLD', '0'))                    # 1 = rev 10 tabs (through notches in the cap's face wall)
KEYX, KEYW, KEYY, KEYH, KEYG = 30.0, 2.3, ((43.3, 44.6) if TAB_OLD else (41.6, 43.5)), 2.2, 0.35   # rev 11: the tab stands INSIDE the cap (face wall inner face y 44.0), M5 heads of the cheek plate start at z 92.25 (tab top 86.1)
KEYGS = {1.0: 0.35, -1.0: 0.35 if TAB_OLD else 0.55}             # rev 11: play each side, front / rear half. Cap shrunk 0.4 % about its datum screw (x 41): the rear pocket (x -30) moves 0.28, the front one 0.04
KCW, KCT, KCY0 = 1.6, 1.0, 41.0                                 # rev 11: pocket cheeks: width each side, roof over the pocket, start y (B1o outer face 39.6: 1.4)
PKY = (YCF - T, YCF + 1.0) if TAB_OLD else (KCY0, YCF - T)      # y range in which the cap bears on the tab's flanks
HFLOOR = 2.8                                                    # hub boss floor under the head. rev 5 (2): 2.8 (was 2.5): longest screw on a seat 0.2 low ends 0.66 inside the cheek's far face (2.5: 0.36; need 0.5); engagement 4.71 at the shortest on a high seat
SEAT_TOL = 0.2                                                  # rev 5 (2): seat height tolerance of every cover-screw column
PSEAT = zb1 + 2.8                                               # rev 8: under-head z 77.73 (2.0 floor + 0.8 washer over the plate), as HFLOOR; rev 7: ZS1 - 5.5 = 78.4
PK = dict(T01=dict(seat=ZS1 - 4.3, rec=3.3, boss=4.5, washer=False, sc=SCREW['puck_T01']), T02=dict(seat=PSEAT, rec=PREC, boss=BOSSR, washer=True, sc=SCREW['puck']))   # rev 9: T01 = rev 7 seat (locator), T02 = rev 8. rev 10 (K-TWOLINE1): T01 seat z 79.6 (was 78.4): the lead shadow leaves 0.90 beside the r 3.3 recess there (was 0.68); engagement 4.83 (need 4.5)
PEYE = PSEAT + 0.2 + 1.65 + 0.5                                  # rev 8: T02 boss top: 0.5 over the head top on a high seat (z 80.08)
_PSEAT7 = ZS1 - 5.5                                               # puck head seat z 78.4 (3.48 over the plate)
WALL_T = 6.35; ENG_NEED = 4.5; TOOL_NEED = 50.0                 # B1 .250; engagement 1.5 D in aluminium (LESSONS F7); free driver length asked along the screw axis (2 mm hex key, long arm 50)
LID_R0, LID_R1, LID_Z, LID_RC, LID_RIM = 93.0, 145.7, 52.0, 2.0, 49.0     # LT fold wall r 142..144.5, top z 51; loop leads in the tray to z 49.8
LID_T0, LID_T1 = 120.0, 306.0                                   # LT (ROT 102): link wall 122..142, fold wall 142..292, floor to 306
CUP_Z = 47.0                                                    # boss top = underside of the lid cups
pol = lambda r, t: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
LTB = [dict(name='LB1', kind='pilaster', theta=152.0, r=149.0), dict(name='LB2', kind='pilaster', theta=222.0, r=149.0), dict(name='LB3', kind='floor post', theta=301.0, r=112.0)]
for b_ in LTB: b_['xy'] = [round(v, 2) for v in pol(b_['r'], b_['theta'])]
def ybox(x0, x1, z0, z1, y0, y1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def ycyl(cx, cz, r, y0, y1): return cq.Workplane('XZ').center(cx, cz).circle(r).extrude(-(y1 - y0)).translate((0, y0, 0))
def zcyl(cx, cy, r, z0, z1): return cq.Workplane('XY').center(cx, cy).circle(r).extrude(z1 - z0).translate((0, 0, z0))
def sector(r0, r1, a0, a1, z0, z1):
    n = max(6, int((a1 - a0) / 3)); o = [pol(r1, a0 + (a1 - a0) * k / n) for k in range(n + 1)]; i = [pol(r0, a1 - (a1 - a0) * k / n) for k in range(n + 1)]
    return cq.Workplane('XY').polyline(o + i).close().extrude(z1 - z0).translate((0, 0, z0))
FILLET_FAIL = []
def tryf(s, fn, tag):
    try:
        r = fn(s)
        if not r.val().isValid(): raise ValueError('invalid result')
        return r
    except Exception as e: print('  fillet failed', tag, e, flush=True); FILLET_FAIL.append(tag); return s
def above_bevel(d=0.0):
    """half space above the plinth's front bevel: a plane through (XPF, ZPF) with the cone's slope, all y, moved d inwards"""
    return cq.Workplane('XY').box(300, 500, 150, centered=(True, True, False)).rotate((0, 0, 0), (0, 1, 0), PHI).translate((XPF - d * NX, 0, ZPF - d * NZ))
def hub(d=0.0):
    """one tombstone section from the rear face to past the mouth (cut at YH1): nothing narrower than the cheek outboard of the cheek"""
    s = ycyl(0, Z2, RH - d, YH0 + d, YH1 + 5.0).union(ybox(-RH + d, RH - d, 40.0, Z2, YH0 + d, YH1 + 5.0)).clean()
    return tryf(s, lambda s_: s_.faces('<Y').edges().fillet(RE_H - d), 'hub')
def puck(d=0.0, down=0.0):
    c = NX * RP + NZ * ZC - d; r1 = RP - d; z1 = (c - NX * r1) / NZ; zt = ZS1 - d; r2 = (c - NZ * zt) / NX; zb = ZS0 - down
    p = cq.Workplane('XZ').polyline([(0.0, zb), (r1, zb), (r1, z1), (r2, zt), (0.0, zt)]).close().revolve(360.0, (0, 0, 0), (0, 1, 0))
    p = tryf(p, lambda s_: s_.edges('%CIRCLE').edges(cq.selectors.BoxSelector((-300, -300, ZS0 + 4.0), (300, 300, 200))).fillet(RE2 - d), 'puck cone edges')
    b = ybox(-RH + d, XPF - d, zb, zt, YQ0 + d, YP1 - d)                                                       # plinth, closed at its inboard end (rev 2: open, cut at YQ0)
    b = tryf(b, lambda s_: s_.edges('|Z').edges(cq.selectors.BoxSelector((-300, YQ0 + d - 1.0, -300), (300, YQ0 + d + 1.0, 300))).fillet(RE_H - d), 'plinth inboard corners')
    return p.union(b.cut(above_bevel(d)))
def puck_rev(d=0.0):
    """rev 10: the puck's deck + cone as a plain solid of revolution GROWN by d (no plinth, no edge rounds): the cheek cap's foot is cut to it"""
    c = NX * RP + NZ * ZC + d; r1 = RP + d; z1 = (c - NX * r1) / NZ; zt = ZS1 + d; r2 = (c - NZ * zt) / NX
    return cq.Workplane('XZ').polyline([(0.0, 20.0), (r1, 20.0), (r1, z1), (r2, zt), (0.0, zt)]).close().revolve(360.0, (0, 0, 0), (0, 1, 0))
hold = ybox(HOLD[0], HOLD[1], HOLD[4], HOLD[5], HOLD[2], HOLD[3]); hold_h = [ybox(-300.0, HUBCUT[0], HUBLOW[0] - 0.01, 400.0, HUBCUT[1], 200.0), ybox(-300.0, HUBCUT[0], 0.0, HUBLOW[0], HUBLOW[1], 200.0)]
# ------------------------------------------------ CV1_hub
hub_o = hub(0.0); hub_s = hub_o.cut(hub(T))
_wallx = ybox(RH - T, 300, ZPF + (XPF - (RH - T)) * 15.0 / 25.0 + HBEVG, ZHUB + 1.0, YA1 - 1.0, 201).intersect(above_bevel(-HBEVG))   # rev 6 (2): kept: the +x side wall down to HBEVG over the plinth bevel plane (z 74.90 at x 72)
_open = ybox(-200, 200, 0, ZHUB, YA1, 200).cut(_wallx)
if HUB_LOWWALL:                                                  # rev 11: kept: both side walls below the deck line between the apron and the plinth end (the two '6 x 9 windows')
    _open = _open.cut(ybox(-RH - 1.0, -RH + T, ZHB, ZHUB + 1.0, YA1 - 1.0, HUBLOW[1])).cut(ybox(RH - T, RH + 1.0, ZHB, ZHUB + 1.0, YA1 - 1.0, YQ0 - 0.5))
hub_s = hub_s.cut(_open).cut(ybox(-200, 200, 0, ZHB, -200, 200)).cut(ybox(-200, 200, 0, 400, YH1, 200))   # open bottom (apron to ZHB inboard of the cheek), open mouth
if VENTS:
    for a in range(30, 151, 20): hub_s = hub_s.cut(ybox(-1.5, 1.5, Z2 + RH - 8, Z2 + RH + 3, -76.0, -58.0).rotate((0, 0, Z2), (0, 1, Z2), 90.0 - a))
for h_ in hold_h: hub_s = hub_s.cut(h_)
if HUB_CLIP_R > 0: hub_s = hub_s.cut(ybox(-300, 300, 0, 400, YN, 200).cut(ycyl(0, Z2, HUB_CLIP_R, YN - 1.0, 201.0)))
for x, z in CVSH: hub_s = hub_s.union(ycyl(x, z, BOSSR, YH0 + 0.05, ci0).intersect(hub_o))                       # boss from the cheek face to the skin
hub_s = hub_s.union(ybox(-HPAD, HPAD, Z2 + RCH + HPADG, Z2 + RH, ci0 + HPY, ci1 - HPY).intersect(hub_o))        # rest pad: rib from the skin down to HPADG (0.8) over the cheek's top edge
hub_s = hub_s.union(ybox(-HPAD, HPAD, HRIBZ0, Z2 + RH, YH0 + 0.05, ci0 - HRIBG).union(ybox(-HPAD, HPAD, Z2 + RCH + HPADG, Z2 + RH, ci0 - HRIBG - 0.05, ci0 + HPY + 0.05)).intersect(hub_o))   # rev 6 (1): locating rib from the rear skin to HRIBG off the cheek face + its run over the cheek top into the pad
for (x, z), hr_ in zip(CVSH, HUB_HOLE_R): hub_s = hub_s.cut(ycyl(x, z, hr_, YH0 - 1, ci0 + 1)).cut(ycyl(x, z, PREC, YH0 - 1, ci0 - HFLOOR + WT))   # rev 8: d3.2 / d3.4, d9.6 washer recess down to the 2.0 floor   # d3.4 through, d6.6 recess, HFLOOR floor (M3 x 8)
NECK = 0
if HUB_NECK > 0:                                                 # rev 11 (finding 2): the +x wall's last 3.4 mm before the mouth sits HUB_NECK further in; ramps at 45 deg so it prints mouth-up without a shelf
    try:
        n_ = HUB_NECK; xi_ = RH - T
        _slab = cq.Workplane('XY').polyline([(xi_ + 0.05, NECK_Y[0]), (xi_ - n_, NECK_Y[0] + n_ + 0.05), (xi_ - n_, YH1), (xi_ + 0.05, YH1)]).close().extrude(NECK_Z[1] - NECK_Z[0] + 3.0).translate((0, 0, NECK_Z[0] - 1.5))
        _cutn = cq.Workplane('XY').polyline([(RH + 0.05, NECK_Y[1] - n_ - 0.05), (RH - n_, NECK_Y[1]), (RH - n_, YH1 + 1.0), (RH + 1.0, YH1 + 1.0), (RH + 1.0, NECK_Y[1] - n_ - 0.05)]).close().extrude(NECK_Z[1] - NECK_Z[0]).translate((0, 0, NECK_Z[0]))
        _h2 = hub_s.cut(_cutn).union(_slab).clean(); _v2 = _h2.val()
        if _v2.isValid() and len(_v2.Solids()) == 1: hub_s = _h2; NECK = 1
        else: print('NOTE hub neck: rejected (valid %s, solids %d): +x wall as rev 10' % (_v2.isValid(), len(_v2.Solids())), flush=True)
    except Exception as e: print('NOTE hub neck: failed (%s): +x wall as rev 10' % str(e)[:100], flush=True)
hub_s = hub_s.clean()
# ------------------------------------------------ CV1_front / CV1_rear
pk_o = puck(0.0); pk = pk_o.cut(puck(T, down=6.0))
pk = pk.cut(ybox(-300, 300, 0, 300, -300, YQ0))                                                               # nothing inboard of the end wall
pk = pk.cut(ybox(-TUN[0], TUN[0], zb0 - 1.3, TUN[1], YQ0 - 0.1, YQ0 + T + RE_H))                                      # the base plate passes the end wall (and the corner rounds' fill) here
pk = pk.cut(ybox(-51.5, 51.5, ZS1 - 8, ZS1 + 1, 25.5, 41.0))                                                  # slot for the lip (x +-50, y 26.9..33.25; B1o starts above the deck)
pk = pk.cut(hold)
for k, (x, y) in T12.items(): pk = pk.union(zcyl(x, y, PK[k]['boss'], zb1, ZS1 - 0.05).intersect(pk_o))
pk = pk.union(zcyl(T12['T02'][0], T12['T02'][1], BOSSR, zb1, PEYE))                                          # rev 8: T02 rim raised through the plinth bevel (under the hub)
pk = pk.cut(hold)                                                                                             # rev 8: the r 5.7 T01 boss would stand 0.2 into the HOLD notch
for sx_ in (-1.0, 1.0): pk = pk.union(ybox(sx_ * KEYX - KEYW / 2, sx_ * KEYX + KEYW / 2, ZS1 - 0.05, ZS1 + KEYH, KEYY[0], KEYY[1]))   # rev 8 (F11): tabs for the cheek cap's notches
for k, (x, y) in PADS_P.items(): pk = pk.union(zcyl(x, y, PAD_R, zb1 + PADG, ZS1 - 0.05).intersect(pk_o))     # rest pads from the deck down to 0.3 over the plate
for k, (x, y) in T12.items(): pk = pk.cut(zcyl(x, y, 1.7, zb1 - 1, ZS1 + 1)).cut(zcyl(x, y, PK[k]['rec'], PK[k]['seat'] - (WT if PK[k]['washer'] else 0.0), ZS1 + 1))       # 3.48 boss under the head (seat z 78.4, under the T02 bevel): M3 x 10
pk = pk.clean()
pk_f = pk.intersect(ybox(SEAMG, 300, 0, 300, -300, 300)); pk_r = pk.intersect(ybox(-300, -SEAMG, 0, 300, -300, 300))   # rev 11: SEAMG each side of x 0
# rev 4: the rear half comes off along -x past the 4 drum-up leads with the arm wired: nothing of it may lie in the leads' (y, z) shadow + CORR, at any x.
# Shadow of the upper leads (the lower ones bend about the same point with R 25.7 and lie inside it): outside r (R - tube - CORR) of the bend centre for z <= its z, and
# inboard of the riser face (y < yc - (R - tube) + CORR) above it.
_ra = LEADC[2] - LEADC[3] - CORR
lead_shadow = (ybox(-300, 300, 0.0, LEADC[1], -300.0, LEADC[0]).cut(cq.Workplane('YZ').center(LEADC[0], LEADC[1]).circle(_ra).extrude(600.0).translate((-300.0, 0, 0)))
               .union(ybox(-300, 300, LEADC[1], 300.0, -300.0, LEADC[0] - _ra)))
pk_r = pk_r.cut(lead_shadow)
# rev 10 (hood back): the deck strip under the shoulder motor at the rear, x -61.5 .. 0, y -74.7 .. -59.15 (deck skin + the end wall above the base plate), was deleted in rev 4 so the
# rear half can come off past the leads; through the hub's open rear one looked onto the bare base plate there. It now belongs to the FRONT half (BRIDGE): it is the same deck and
# end wall the front half already has at x > 0, carried on 61.5 further; the front half goes on along -x and comes off along +x, so the strip never passes the leads (its tip stays
# at x -61.5; lead surfaces from x -66.15 at that height). 0.6 beside the rear half's cut edge (y -58.55). Falls back to rev 9 (no strip) if the union is not one valid solid.
BRX0, BRY1 = HOLD[1], LEADC[0] - _ra - 0.6; BRIDGE = 0
try:
    _br = pk.intersect(ybox(BRX0, SEAMG + 0.05, TUN[1], ZS1 + 1.0, YQ0 - 0.1, BRY1)); _pf = pk_f.union(_br).clean(); _bv = _br.val().Volume()
    if 600.0 < _bv < 1800.0 and _pf.val().isValid() and len(_pf.val().Solids()) == 1: pk_f = _pf; BRIDGE = 1
    else: print('NOTE bridge strip: rejected (strip %.1f mm3, valid %s, solids %d): front half as rev 9' % (_bv, _pf.val().isValid(), len(_pf.val().Solids())), flush=True)
except Exception as e: print('NOTE bridge strip: failed (%s): front half as rev 9' % str(e)[:100], flush=True)
# lapped seam at x 0: a tongue is the layer right under the skin; root (4 mm, fused 0.05 into its own half) + tip (6 mm, 0.1 under the other half's skin), TT thick.
# Only under the flat deck, one each way (so neither seam edge can lift or drop against the other), and both halves still slide on along x (LESSONS A10).
lay_root = puck(T - 0.05).cut(puck(T + 0.1 + TT, down=6.0)); lay_tip = puck(T + 0.1).cut(puck(T + 0.1 + TT, down=6.0))
SEAM = [dict(name='deck inboard', frm='rear', y=(-57.0, -44.0), z=(78.0, 90.0)), dict(name='deck outboard', frm='front', y=(44.0, 59.0), z=(78.0, 90.0))]
def tongue(sd):
    sg = 1.0 if sd['frm'] == 'rear' else -1.0; (y0, y1), (z0, z1) = sd['y'], sd['z']
    root = lay_root.intersect(ybox(*sorted((0.0, -sg * 4.0)), z0, z1, y0, y1)); tip = lay_tip.intersect(ybox(*sorted((0.0, sg * 6.0)), z0, z1, y0, y1))
    return root.union(tip)
for sd in SEAM:
    if sd['frm'] == 'rear': pk_r = pk_r.union(tongue(sd))
    else: pk_f = pk_f.union(tongue(sd))
pk_f = pk_f.clean(); pk_r = pk_r.clean()
PARTS = dict(CV1_hub=(hub_s, 1), CV1_front=(pk_f, 1), CV1_rear=(pk_r, 1)); CK_FOOT = 'flat'
# ------------------------------------------------ CV1_cheek (rev 7, CHEEK=1): cap over the outboard cheek plate B1o
def cheek(d=0.0):
    """tombstone cap body (flat face at YCF, R RE_C face edge) + the round boss over the M6 heads, inset by d"""
    s = ycyl(0, Z2, RCK - d, YC0 - 5.0, YCF - d).union(ybox(-RCK + d, RCK - d, 60.0, Z2, YC0 - 5.0, YCF - d)).clean()
    s = tryf(s, lambda s_: s_.faces('>Y').edges().fillet(RE_C - d), 'cheek face edge')
    b = tryf(ycyl(0, Z2, RDK - d, YC0, YCD - d), lambda s_: s_.faces('>Y').edges().fillet(RE_D - d), 'cheek boss edge')
    return s.union(b)
POCKET = 0
if CHEEK:
    ck_o = cheek(0.0); _cksh = ck_o.cut(cheek(T)).cut(ybox(-300, 300, 0, 400, -300, YC0)); ck = _cksh.cut(ybox(-300, 300, 0, ZHUB, -300, 300))   # open towards the arm (rim from YC0), open bottom at ZHUB (0.5 over the deck)
    # rev 10: the cap's foot follows the base cone. The deck is flat only to r 63.2; the cap's two lower corners reach r 69.2 and hung up to 4.1 over the cone (flat cut at ZHUB).
    # Now the shell runs down to 0.5 (normal) over the deck AND the cone: cut by the puck's solid of revolution grown 0.5. The cap still goes on along -y: every point of it moves
    # towards the J1 axis (y > 0), where the cone only rises, so the 0.5 is reached at the end of the travel and never before. Falls back to the flat foot if the cut is not one valid solid.
    try:
        _ckc = _cksh.cut(ybox(-300, 300, 0, ZS1 - 8.0, -300, 300)).cut(puck_rev(ZHUB - ZS1)).clean(); _v0, _v1 = ck.val(), _ckc.val()
        if _v1.isValid() and len(_v1.Solids()) == 1 and _v0.Volume() < _v1.Volume() < _v0.Volume() + 400.0: ck = _ckc; CK_FOOT = 'cone'
        else: print('NOTE cheek foot: cone-following cut rejected (valid %s, solids %d, vol %.1f against flat %.1f): FLAT foot kept (rev 9)' % (_v1.isValid(), len(_v1.Solids()), _v1.Volume(), _v0.Volume()), flush=True)
    except Exception as e: print('NOTE cheek foot: cone-following cut failed (%s): FLAT foot kept (rev 9)' % str(e)[:100], flush=True)
    for k, (x, z) in CHK.items(): ck = ck.union(ycyl(x, z, CK_BOSS, co1, YCF - 0.05).intersect(ck_o))                               # rev 10: d12 boss (was d11.4) from the plate face to the face skin
    for k, (x, z) in CHK.items(): ck = ck.cut(ycyl(x, z, CK_HOLE[k], co1 - 1, YCD + 1)).cut(ycyl(x, z, CK_REC[k], co1 + CFLOOR - WT, YCD + 1))
    for sx_ in (-1.0, 1.0):                                       # rev 8 (F11): notches for the base halves' tabs. rev 11: pockets INSIDE the cap, face wall whole
        xa_, xb_ = sx_ * KEYX - KEYW / 2 - KEYGS[sx_], sx_ * KEYX + KEYW / 2 + KEYGS[sx_]
        if TAB_OLD: ck = ck.cut(ybox(xa_, xb_, ZHUB - 1.0, ZS1 + KEYH + 0.5, YCF - T - 1.0, YCF + 1.0)); continue
        try:
            _c2 = ck.union(ybox(xa_ - KCW, xb_ + KCW, ZHUB, ZS1 + KEYH + 0.5 + KCT, KCY0, YCF - T + 0.05)).cut(ybox(xa_, xb_, ZHUB - 1.0, ZS1 + KEYH + 0.5, KCY0 - 1.0, YCF - T)).clean(); _v2 = _c2.val()
            if _v2.isValid() and len(_v2.Solids()) == 1: ck = _c2; POCKET += 1
            else: print('NOTE cheek tab pocket x %g: rejected (valid %s, solids %d): NO pocket on that side (gate tab_pockets_built False)' % (sx_ * KEYX, _v2.isValid(), len(_v2.Solids())), flush=True)
        except Exception as e: print('NOTE cheek tab pocket x %g: failed (%s): NO pocket on that side (gate tab_pockets_built False)' % (sx_ * KEYX, str(e)[:100]), flush=True)
    PARTS['CV1_cheek'] = (ck.clean(), 1)
# ------------------------------------------------ CV0_lid (link 0) + the bosses it would need on LT: only with LID=1 (open item)
ltb = None
if LID:
    ro, zt, rc = LID_R1, LID_Z, LID_RC
    prof = (cq.Workplane('XZ').moveTo(LID_R0, zt - T).lineTo(LID_R0, zt).lineTo(ro - rc, zt).threePointArc((ro - rc + rc * 0.7071, zt - rc + rc * 0.7071), (ro, zt - rc))
            .lineTo(ro, LID_RIM).lineTo(ro - T, LID_RIM).lineTo(ro - T, zt - rc).threePointArc((ro - rc + (rc - T) * 0.7071, zt - rc + (rc - T) * 0.7071), (ro - rc, zt - T)).close())
    lid = prof.revolve(LID_T1 - LID_T0, (0, 0, 0), (0, 1, 0))
    c = lid.val().Center(); lid = lid.rotate((0, 0, 0), (0, 0, 1), (LID_T0 + LID_T1) / 2 - math.degrees(math.atan2(c.y, c.x)))   # turn the sector onto the fold wall whatever the revolve sense
    for b_ in LTB:                                                                                             # ear (pilasters stand outside the rim) + cup down to the boss top
        x, y = b_['xy']; lid = lid.union(zcyl(x, y, 5.0, zt - T, zt)).union(zcyl(x, y, 4.1, CUP_Z, zt))
    for b_ in LTB:
        x, y = b_['xy']; lid = lid.cut(zcyl(x, y, 3.3, CUP_Z + 1.6, zt + 1)).cut(zcyl(x, y, 1.7, CUP_Z - 1, zt + 1))   # d6.6 recess, 1.6 floor, d3.4 through
    lid = lid.clean()
    for b_ in LTB:                                                                                             # reference geometry for the LT owner: these bosses do NOT exist yet
        x, y = b_['xy']
        if b_['kind'] == 'pilaster': s_ = zcyl(x, y, 3.5, 35.0, CUP_Z).union(ybox(-3.5, 3.5, 35.0, CUP_Z, 143.5, b_['r']).rotate((0, 0, 0), (0, 0, 1), b_['theta'] - 90.0))
        else: s_ = zcyl(x, y, 4.0, 24.5, CUP_Z)
        s_ = s_.cut(zcyl(x, y, 1.25, CUP_Z - 10.0, CUP_Z + 1)); ltb = s_ if ltb is None else ltb.union(s_)
    ltb.val().exportStep(os.path.join(OUT, 'CV0_ref_LT_bosses.step'))
    PARTS['CV0_lid'] = (lid, 0)
if STRICT:
    for k in ('CV1_front', 'CV0_lid'): PARTS.pop(k, None)
    print('STRICT=1: CV1_front and CV0_lid are not built (they cannot keep 2 mm in poses where the bare arm is 1 mm from the leads / the tray)', flush=True)
L1C = [nm for nm, (s_, li) in PARTS.items() if li == 1]; L0C = [nm for nm, (s_, li) in PARTS.items() if li == 0]
RHO = dict(PETG=1.27e-3)                                         # PETG only (review): no TPU option for parts that are screwed and carry pads
ORDER = ['CV0_lid: only with LID=1, first, lowered along -z with J1 at about 115 deg (76..155)', 'CV2_in (upper arm cover: needs the hub off, soap_upperarm.py)',
         'CV1_rear along +x past the 4 drum-up leads (0.8 beside the risers), CV1_front along -x (either first), then T02: flanged M3 x 8 + M4 washer (0.6 N m design) and T01: plain M3 x 10, NO washer, turn until the head touches then stop (locator); both from above with a 2 mm L-key or a 1/4 in bit on a flat ratchet (50 mm free under the J2 can: no screwdriver)',
         'CV1_hub last, along +y, then 2 x flanged M3 x 8 + M4 washer from inboard (-y side), the x -18.54 screw (d3.2 hole, the datum) first; hand-tight (0.6 N m design). CV1_cheek after the base halves (its notches go over their tabs along -y); it must come off before a base half can. Removal is the reverse: the hub comes off first (T01 / T02 are under it)',
         'Band service: CV2_in\'s T06 screw is behind the hub rim: hub off first',
         'rev 8 FULL ORDER. On: CV2_in (band, hub must be off), CV1_rear + CV1_front (hub AND cheek cap must be off), CV1_cheek (needs nothing off; along -y over the halves\' tabs), CV1_hub (needs nothing off). Cap and hub in either order. '
         'Off: CV1_hub and CV1_cheek come off at any time, each alone; a base half only after BOTH hub and cap are off; CV2_in only after the hub (and CV3_in, see soap_upperarm.py). No circular dependency: the cap never needs a half off, the hub never needs the cap off',
         'rev 10: same order, same directions. The front base half now carries the bridge strip (61.5 long, under the shoulder motor at the rear): it still goes on along -x, strip first, under the motor can, 0.6 beside the rear half\'s end; '
         'the strip tip stops 4.65 short of the four drum-up leads, so the front half goes on and off with the arm wired. Either half first, as before',
         'rev 11: same order and directions, all at HOME yaw (the r2 tray lid has flush screws: nothing stands over its top z 53.4; the base halves pass 0.8 over it, the hub 1.7). Before the rear base half goes on or comes off: hold the two upper rising leads (the ones that bend up nearest the cover edge) inboard by hand, the half passes 1.1 from them for about 17 mm of travel (out/COVER_INSTALL.md S1). Cheek cap: its two pockets go over the halves\' tabs along -y; nothing shows on its face any more']
REMOVE = dict(CV1_cheek=(0.0, 1.0, 0.0), CV1_hub=(0.0, -1.0, 0.0), CV1_front=(1.0, 0.0, 0.0), CV1_rear=(-1.0, 0.0, 0.0), CV0_lid=(0.0, 0.0, 1.0))      # removal direction; install is the opposite
RES = dict(arm=MD5, rev=11, rev11=dict(base_bottom_z=ZS0, hub_apron_bottom_z=ZHB, hub_mouth_y=YH1, hub_cut_x_y=list(HUBCUT), hub_low_cut_z_y=list(HUBLOW), hub_low_walls=bool(HUB_LOWWALL), hub_neck=HUB_NECK, hub_neck_built=bool(NECK), hub_neck_y_z=[list(NECK_Y), list(NECK_Z)], hub_wall_over_bevel=HBEVG, seam_gap_each_side=SEAMG, tab_old=bool(TAB_OLD), tab_play_front_rear=[KEYGS[1.0], KEYGS[-1.0]], tab_pockets_built=POCKET, pocket_cheek=[KCW, KCT, KCY0], cap_rim_y=YC0, probes=bool(PROBES)), rev10=dict(skirt_bottom_z=ZS0, base_radius=RP, cone_corner_z=ZC, bridge_strip_built=bool(BRIDGE), bridge_strip_box=[BRX0, 0.0, YQ0, BRY1, TUN[1], ZS1], cheek_foot=CK_FOOT, tab_y=list(KEYY), boss_r=BOSSR, cheek_boss_r=CK_BOSS, t01_seat_z=PK['T01']['seat'], tray=lt_path()), design_torque=dict(N_m=TORQUE, K=KNUT, preload_N=round(FPRE), petg_limit_MPa=BEAR_LIM, petg_yield_MPa=PETG_YIELD), washer=WASHER, hub_holes_d=[2 * v for v in HUB_HOLE_R], base_half_key=dict(x=KEYX, w=KEYW, y=KEYY, h=KEYH, play=KEYG), cheek_built=bool(CHEEK), cheek_taps=dict(part='B1o', face_y=co1, axis='+y', xz=CHK, new=list(CHK_NEW), existing=['T03'], screw=SCREW['cheek']['std'], seat=CFLOOR, hole_d={k: 2 * v for k, v in CK_HOLE.items()}) if CHEEK else None, spring2_kit_loaded=SPRING2_KIT, wrist_neighbours_loaded=WRIST_NB, hub_rib=dict(x=[-HPAD, HPAD], y=[YH0 + T, ci0 - HRIBG], z_from=HRIBZ0, gap_to_cheek_face=HRIBG, joins_pad_above_z=Z2 + RCH + HPADG), hub_plus_x_wall_over_bevel=HBEVG, k80_radius=K80_R, script_md5=hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8], hub_mouth_y=YH1, hub_floor=HFLOOR, seat_tol=SEAT_TOL, wall=T, strict=STRICT, lid_built=bool(LID), vents=bool(VENTS), re_h=RE_H, hub_clip_r=HUB_CLIP_R, fold_margin=FOLD_MARGIN, material='PETG', parts={}, fillet_failures=FILLET_FAIL,
           note='rev 11 (after the Astra 59 review: see the file header) on rev 10 (turret): skirt z 53.7 / r 92.5 flush with the tray inner ring, bridge strip on the front half, tabs flush, cap foot on the cone, two-line rings; see the file header and out/shoulder_turret_notes.md', install_order=ORDER, removal_direction={k: list(v) for k, v in REMOVE.items() if k in PARTS},
           hold_notch=dict(puck_box=list(HOLD), hub_cut='x < %g for y > %g, any z (J2 service loop + leads)' % HUBCUT, rear_half_lead_shadow=dict(bend_centre_y_z=LEADC[:2], kept_radius=LEADC[2] - LEADC[3] - CORR, slide_clearance=CORR), lead_ends_z=128.0, notch_top_over_lead_ends=HOLD[5] - 128.0,
                           why='the 4 drum-up leads (final) stand outside the cover planes: x -65.7..-79.75 against hub side / plinth wall at x -72. Closing it needs a pilaster about 10 proud: not designed'),
           open_items=['hub is open on its -x side outboard of y ' + str(HUBCUT[1]) + ' (x < ' + str(HUBCUT[0]) + '; rev 11): the J2 service loop runs along that wall plane and sweeps out with q2; J2 can side, J2 plug + keeper and the loop stay bare unless the loop is re-routed (arm / cable owner)',
                       'rear puck half ends at y -58.55 (so it can come off past the leads with the arm wired); rev 10: the deck strip x -61.5..0, y -74.7..-59.15 under the J2 can is now carried by the FRONT half (bridge strip)' if BRIDGE else 'rear puck half ends at y -58.55: the deck strip x -61.5..0, y -74.7..-58.55 under the J2 can is deleted (the rev 10 bridge strip was NOT built: see the NOTE line)',
                       'rev 10: the moat between the base (r 92.5) and the tray rim (r 142) on the rear / inboard half stays open (yaw cable loop inside): closing it needs a lid on the tray or a brim on the base (notes: options, not built)',
                       'HOLD notch stays open over the 4 drum-up leads (rear inboard yoke corner): closing it needs a lead pilaster to about x -82, y -76..-36, z 54..132 (a new form: main to decide)',
                       'CV0_lid is not built by default: the 3 LT bosses it needs (LB1..LB3) do not exist on the tray (loops_v2b.py), it is 1.4 from the moving J1 loop (need 3) and covers theta 120..306 only',
                       ('rev 11: CLOSED by the hub\'s lower side walls: ' if HUB_LOWWALL else '') + 'two 6 x 9 windows between the hub apron (y < -84.05) and the puck end wall (y -74.7) at x +-66..72 show the cheek edge',
                       'lift carriage / other arm against the hub rear (y -94.5) are not in arm_v2b: not checked here',
                       'no second screw per puck half: the only unused link-1 tap is T03 on B1o (41, 39.6, 139.57), 56 above the deck, +x side only, on the second-spring face'],
           stays_bare=['rear inboard yoke corner inside the HOLD boxes (4 J1 leads, drum, base plate corner, J2 can side below z 132)', 'outboard cheek B1o and the lip (second J2 spring zone)',
                       'inboard cheek edges x 66..72 at y -84..-74.7', 'J1 leads / drum between the tray top and the skirt bottom (z %g): a 2.7 slit; from above nothing shows through it (line of sight over the rim needs under 3 deg)' % ZS0, 'LT tray (no lid by default)', 'J2 can end ring y %g..-38.5 at the hub mouth' % YH1,
                       'J2 can underside between the hub sides, y -76..-42.5, seen from below the deck line only where the puck deck does not reach'],
           seam=SEAM, tongue_thickness=TT, pads=dict(gap=PADG, hub_gap=HPADG, d=2 * PAD_R, puck=PADS_P, hub='rib x +-%g on the cheek top edge, %g off' % (HPAD, HPADG)),
           screws=['CV1_hub: 2 x %s (-y side) into the existing CV_SH taps in B1' % SCREW['CV1_hub']['std'], 'CV1_front: 1 x %s into T02' % SCREW['puck']['std'], 'CV1_rear: 1 x %s into T01' % SCREW['puck_T01']['std']])
if LID: RES.update(lt_bosses=LTB, lt_boss_ref='CV0_ref_LT_bosses.step (reference only: these bosses do not exist on LT)')
BEDS = dict(P1P=(256.0, 256.0, 256.0), H2S=(340.0, 320.0, 340.0))  # bed x, bed y, height (H2S: 340 class, y / z taken as 320 / 340: check against the slicer profile)
# rev 11 (Astra 59 finding 10): one CHOSEN orientation per part + the support it needs. Nothing is sliced: 'to be sliced'. Contact areas are Astra's measurements of the rev 10 CAD.
# Deck-down for the base halves is NOT possible and cannot be made possible with a tab: the cap slides on parallel to the deck, so whatever keys a half to the cap stands above
# the deck plane (2.2 here; the deck would start 11 layers up on the tab tip, 2.99 mm2).
PRINT_CHOSEN = dict(CV1_front='-y down: the plinth / bridge-strip end wall (y -74.7) on the bed, about 1145 mm2 of flat contact; the part stands 167 tall',
                    CV1_rear='-y down: on its rear cut edge (y -58.55), about 52 mm2 of contact only: 8 mm brim + support; THE RISKIEST PRINT of the five',
                    CV1_hub='rear face (y -94.5) on the bed, mouth up: about 21 400 mm2 of contact', CV1_cheek='rim (y 31.3) on the bed, face up: about 256 mm2 of contact + brim',
                    CV0_lid='flat, top face on the bed')
PRINT_NOTE = dict(CV1_front=dict(supports='tree support inside the top third (the skirt and cone close over like a lying half cylinder past y 65) and under the lip slot roof; the T02 recess is a horizontal d 9.6 hole: bridge, inspect; hold the 61 mm bridge strip when breaking support off',
                                 not_chosen='deck down: starts on the tab tip, the deck 2.2 above the bed (Astra: 2.99 mm2). Seam face down: the tongue stands 6 past it and the bridge strip 61.5'),
                  CV1_rear=dict(supports='8 mm brim; support under the skirt past 45 deg and under the deck edge; the T01 recess is horizontal: bridge; inspect the 0.9 wall beside it (two lines)',
                                not_chosen='deck down: tab tip only, as the front half. Seam down: starts on the tongue, 19.5 mm2',
                                fallback='if -y down does not hold: deck down on a full 2.2 mm support raft under the deck (the deck then carries support marks; it is hidden under the motor only at the rear)'),
                  CV1_hub=dict(supports='only under the two washer-recess roofs and the first 2 mm of the R 5 edge round (under 45 deg); the neck ramps at the mouth are 45 deg: none. Show rear face = bed texture',
                               not_chosen='standing on the bottom rim: 127 mm2 under a 180 tall shell, arch as a 144 wide bridge'),
                  CV1_cheek=dict(supports='inside: under the flat face (a 104 wide roof 13 up), under the three boss feet and under the two tab pockets (they start 10 above the bed); brim',
                                 not_chosen='upright: starts on two corner tips, 1.26 mm2. Face down: the round boss stands 4.5 proud of the face'),
                  CV0_lid=dict(supports='none'))
for nm, (s_, li) in PARTS.items():
    v = s_.val(); v.exportStep(os.path.join(OUT, nm + '.step')); bb = v.BoundingBox(); dm = (bb.xlen, bb.ylen, bb.zlen)
    fit = {}
    for ax_, an in enumerate('xyz'):                              # each axis as the build direction: footprint = the other two
        fp = sorted(dm[i_] for i_ in range(3) if i_ != ax_); fit['build_along_' + an] = dict(footprint=[round(f_, 1) for f_ in fp], height=round(dm[ax_], 1),
                                                                                           fits={b_: bool(fp[1] <= max(B_[0], B_[1]) - 10 and fp[0] <= min(B_[0], B_[1]) - 10 and dm[ax_] <= B_[2] - 5) for b_, B_ in BEDS.items()})
    RES['parts'][nm] = dict(link=li, valid=bool(v.isValid()), solids=len(v.Solids()), vol_cm3=round(v.Volume() / 1000, 1), g={k: round(v.Volume() * r, 1) for k, r in RHO.items()},
                            bbox=[round(x, 1) for x in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                            print=dict(chosen=PRINT_CHOSEN.get(nm, 'NOT chosen'), status='to be sliced (nothing was sliced for rev 11)', bed_fit_5mm_margin_each_side=fit, options=PRINT_NOTE.get(nm)))
    print(nm, RES['parts'][nm], flush=True)
    if nm == 'CV1_front': print('BRIDGE strip on the front half:', 'built' if BRIDGE else 'NOT built (rev 9 front half)', '| box x %g..0, y %g..%g, z %g..%g' % (BRX0, YQ0, BRY1, TUN[1], ZS1), flush=True)
    if nm == 'CV1_cheek': print('CHEEK foot:', CK_FOOT, '(cone = 0.5 over the base cone at the two lower corners; flat = rev 9)', flush=True)
    print('SOLID %s vol %.1f bbox %.2f %.2f %.2f %.2f %.2f %.2f valid %s solids %d' % (nm, v.Volume(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, bool(v.isValid()), len(v.Solids())), flush=True)
    if len(v.Solids()) > 1:
        RES['parts'][nm]['solids_list'] = [dict(vol_mm3=round(so.Volume(), 1), bbox=[round(x, 1) for x in (so.BoundingBox().xmin, so.BoundingBox().xmax, so.BoundingBox().ymin, so.BoundingBox().ymax, so.BoundingBox().zmin, so.BoundingBox().zmax)]) for so in v.Solids()]
        for e_ in RES['parts'][nm]['solids_list']: print('  !! more than one solid:', nm, e_, flush=True)
def dump(): json.dump(RES, open(os.path.join(OUT, 'soap_shoulder.json'), 'w'), indent=1, default=str)
dump()

# ------------------------------------------------ checks
def pts(s, h=1.5):
    """dense surface cloud: tessellation vertices + points inside every triangle, about h apart, rounded to an h / 2 grid (reads up to ~0.3 low: K-GRIDREAD1; exact distances decide)"""
    vs, ts = s.tessellate(0.3, 0.3); v = np.array([(p.x, p.y, p.z) for p in vs]); out = [v]
    for a, b, c_ in ts:
        A, B_, C_ = v[a], v[b], v[c_]; n = int(max(np.linalg.norm(A - B_), np.linalg.norm(B_ - C_), np.linalg.norm(A - C_)) / h) + 1
        if n < 2: continue
        i, j = np.meshgrid(range(n + 1), range(n + 1)); m = i + j <= n; i, j = i[m] / n, j[m] / n
        out.append(A + i[:, None] * (B_ - A) + j[:, None] * (C_ - A))
    o = np.vstack(out); return np.unique(np.round(o / (h / 2)), axis=0) * (h / 2)
def xform(li, q):
    o = np.array(posed_one(cq.Vertex.makeVertex(0, 0, 0), li, q).Center().toTuple())
    R_ = np.column_stack([np.array(posed_one(cq.Vertex.makeVertex(*e), li, q).Center().toTuple()) - o for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))])
    return R_, o
def rod(a, deg):
    a = np.array(a, float); a = a / np.linalg.norm(a); t_ = math.radians(deg); K = np.array([[0.0, -a[2], a[1]], [a[2], 0.0, -a[0]], [-a[1], a[0], 0.0]])
    return np.eye(3) + math.sin(t_) * K + (1.0 - math.cos(t_)) * (K @ K)
def fkR(li, q):
    """numpy copy of arm_v2b.posed_one (highest joint first, each a right-hand turn about AXES[j]); validated against xform below, else xform is used"""
    R_ = np.eye(3); o = np.zeros(3)
    for j in sorted(q, reverse=True):
        if q[j] and li >= j: p_, a_ = AX[j]; Rj = rod(a_, q[j]); p_ = np.array(p_, float); o = Rj @ (o - p_) + p_; R_ = Rj @ R_
    return R_, o
def rz(a):
    c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c_, -s_, 0.0], [s_, c_, 0.0], [0.0, 0.0, 1.0]])
imp = lambda p: cq.importers.importStep(p).val()
def cap(d): return round(min(float(d), 99.0), 2)
def r2(p): return [round(float(v), 2) for v in p]
def fmd5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
def bbhit(a, b, tol=0.0): return not (a.xmax < b.xmin - tol or b.xmax < a.xmin - tol or a.ymax < b.ymin - tol or b.ymax < a.ymin - tol or a.zmax < b.zmin - tol or b.zmax < a.zmin - tol)
def fw_ok(q2, q3, q4, q5=0.0, q6=0.0):
    """firmware coupled limits for the V2 arm (cad/arm_b/FIRMWARE_REQUIREMENTS.md): A9 (1), V2-FOLD, V2-FOLDWRIST, A11 (q4 and q5), wrist rule, V2-SS4. Forbidden poses are not swept."""
    return not ((q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130) or (q3 < -140 and q4 < 30) or (q3 < -105 and (q4 < 0 or abs(q5) > 60)) or (abs(q5) >= 40 and q4 < -30) or (q5 < -88 and 75 <= q6 <= 110))
if CHECK:
    S = {}                                                         # name -> (solid, link, group); group: metal (bare, solid) / capenv (plug + cap envelopes) / cable (proxy) / cover
    INPUTS = {}; MISSING = []; STALE = []; DECL = []
    def declare(gate, value, rule_need, used_need, reason):       # rev 11 (finding 9): every need weaker than the rule (1.2 own link, 2.0 moving neighbour, 3.0 cable) is printed, with its reason
        DECL.append(dict(gate=gate, value=value, rule_need=rule_need, gated_at=used_need, reason=reason)); print('DECLARED EXCEPTION | %s | value %s | rule %s | gated at %s | %s' % (gate, value, rule_need, used_need, reason), flush=True)
    for k, (s_, li, kind) in P.items():
        if k.startswith('h_CVsk'): continue                        # arm_v2b's placeholder cover-skin screws: these covers replace them
        S[k] = (GRIP_REAL if k == 'GRIP' else s_, li, 'capenv' if kind == 'capenv' else 'metal')
    def opt(name, path, li, gp, fix=None):
        if not os.path.exists(path): print('  !! MISSING input (verdict inputs_complete False):', name, path, flush=True); MISSING.append(name); INPUTS[name] = dict(path=path, missing=True); return
        s_ = imp(path); bb = s_.BoundingBox(); INPUTS[name] = dict(path=path, md5=fmd5(path), mtime=time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(path))), link=li,
                                                                   bbox=[round(v_, 1) for v_ in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
        print('  input', name, INPUTS[name], flush=True); S[name] = (fix(s_) if fix else s_, li, gp)
    def lt_fix(s_):                                                # out_loops/LT_L.step from before 12-14 is the ROT 0 tray (x max 136); the tray is now turned 102 deg
        if s_.BoundingBox().xmax > 110.0:
            print('  !! STALE input: LT_L.step is the ROT 0 tray: turned 102 deg about J1 for the check (walls right, floor details not)', flush=True); STALE.append('LT_L (ROT 0 file turned by the check)')
            return s_.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 102.0)
        return s_
    if SPRING2_KIT: opt('SA2', os.path.join(KIT, 'v2b_SA2.step'), 1, 'metal'); opt('SB2', os.path.join(KIT, 'v2b_SB2.step'), 2, 'metal')
    else: print('spring-2 kit: SPRING2_KIT=0: the withdrawn kit STEPs (SA2, SB2, posts, coil / bracket envelopes) are NOT loaded and are not inputs; the gates coil / bracket are NOT in the verdict (K-WITHDRAWN1)', flush=True)
    if not SPRING2_KIT: pass
    elif os.path.exists(os.path.join(KIT, 'v2b_posts2.step')):
        INPUTS['posts2'] = dict(path=os.path.join(KIT, 'v2b_posts2.step'), md5=fmd5(os.path.join(KIT, 'v2b_posts2.step')))
        for i, s_ in enumerate(imp(os.path.join(KIT, 'v2b_posts2.step')).Solids()): S[f'post{i}'] = (s_, 1 if s_.BoundingBox().xmax < 0 else 2, 'metal')
    else: print('  !! MISSING input: spring-2 posts', flush=True); MISSING.append('posts2')
    LT_PATH = lt_path()                                                                                          # rev 10: LT_rim_L.step (rim all round) when present; else the turned tray; else out_loops (ROT 0 file: turned by lt_fix + STALE)
    print('TRAY input:', LT_PATH, '| new rim tray' if LT_PATH == NEW_LT else '| OLD tray (LT_rim_L.step absent or LT_OLD=1)', flush=True)
    opt('LT_L', LT_PATH, 0, 'metal', lt_fix); opt('LD_L', os.path.join(LOOPS, 'LD_L.step'), 1, 'metal')
    LIDP = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'out', 'lt_lid'))                      # rev 11: the tray lid (arm session, r2: flush ISO 7380 M3 heads, top z 53.35 under the lid top 53.4) and its bosses on the tray
    if not int(os.environ.get('NO_LTLID', '0')): opt('LT_LID', os.path.join(LIDP, 'LTLID_L.step'), 0, 'metal'); opt('LT_BOSS', os.path.join(LIDP, 'LTBOSS_L.step'), 0, 'metal')
    else: print('tray lid: NO_LTLID=1: LTLID_L / LTBOSS_L are NOT loaded (rev 10 scene)', flush=True)
    NBCOV = (('CV2_in', 2), ('CV2_out', 2), ('CV3_in', 3), ('CV3_out', 3), ('CV4_in', 4), ('CV4_out', 4), ('CV4_kt', 4), ('CV4_kb', 4), ('CV5_L', 5), ('CV5_R', 5))
    if not WRIST_NB:
        NBCOV = tuple(t_ for t_ in NBCOV if t_[1] < 4); print('wrist neighbours: WRIST_NB=0: CV4_* / CV5_* are NOT read (unbuilt redesign): the sweeps see the bare wrist metal and the gripper only', flush=True)
    for f, li in NBCOV: opt(f, os.path.join(OUT, f + '.step'), li, 'cover')   # the other soap covers, as built in THIS job (out/soap): the caller must build them first; md5 / bbox are in 'inputs'
    # cable proxies (cable_fast.py / loops_v2b.py numbers of 12-14; the J1 leads are final)
    S['h_T06'] = (ycyl(64.93, 185.13, 3.45, -40.45 - SEAT_TOL, -38.8).val(), 2, 'metal')   # rev 8 (F10): flanged head d6.9 (was r 2.85)                         # CV2_in's T06 button head: seat y -38.8 (SEAT6 0.8 on the wall y -38), head 1.65, + 0.2 high seat (rev 5) (soap_upperarm.py;
                                                                                                                 # rev 2 of this file still had the old 2.0 pad: y -41.65..-40)
    S['cab_drum'] = (zcyl(0, 0, 86.7, 52.9, 65.8).cut(zcyl(0, 0, 73.2, 50, 70)).val(), 1, 'cable')            # 2 x 2 leads wrapped on the drum, r 77 / 83.6, z 56 / 62.7, d 6.2
    S['cab_ramp'] = (sector(73.2, 86.7, 285.0, 369.0, 24.7, 53.0).val(), 1, 'cable')                           # ramp from the drum tie up to the band
    S['cab_loop'] = (sector(73.5, 142.0, 142.0, 292.0, 24.5, 49.8).val(), 0, 'cable')                          # J1 loop in the tray (anywhere in the fold sector), top z 49.8: MOVES against every cover
    _rs = []                                                                                                   # the 4 'drum up' leads (cable_fast.py LT_ROT 102 branch), all taken r 3.45 (AB1 d 6.9), as cylinder chains:
    for xc, bxx in ((-69.6, -68.8), (-76.3, -75.5)):                                                           # run at z zb from y -35.8 to -43.8, bend R Rb up (5 deg steps) to y -43.8 - Rb, riser to z 100, over to bxx by z 112, up to 128
        for zb_, Rb in ((56.0, 25.7), (62.7, 19.0)):
            pp = [(xc, -35.8, zb_)] + [(xc, -43.8 - Rb * math.sin(math.radians(f_)), zb_ + Rb * (1 - math.cos(math.radians(f_)))) for f_ in range(0, 91, 5)] + [(xc, -43.8 - Rb, 100.0), (bxx, -43.8 - Rb, 112.0), (bxx, -43.8 - Rb, 128.0)]
            _rs += [cylS(6.9, pa, pb) for pa, pb in zip(pp[:-1], pp[1:])]
    S['cab_rise'] = (cq.Compound.makeCompound(_rs), 1, 'cable')
    # K-UNMODELLED1 (arm owner, 12-15): the J2-loop cable tie through the hole in the B1 inboard cheek at (x -54.9, z 123) is not in arm_v2b 6868748c: 2.5 mm tie, head about 5 x 6 x 4 on the
    # cheek's outer face, tail trimmed flush. Conservative box x / z +-3.0, 4.0 proud. 'Outer face' of the inboard cheek (y ci0..ci1) is read as its -y face (away from the arm); the head
    # fits on the +y face too (7.5 from the J2 can r 60), so BOTH are bodies. Hand: -y box to the hub's rear inner face (y -93.7) 7.15, to the side wall (x -71.2) 13.3; +y box 14.1 to the
    # side wall's end at y -81 (the hub has nothing at x < -54 outboard of y -81). Owner's wish 5 clear: met by hand on both sides. (2) spring-2 A' post: nothing proud of B1o: no body.
    TIE_XZ = (-54.9, 123.0); TIE_HW = 3.0; TIE_PROUD = 4.0; TIE_NEED = OWN_TIE_NEED = 1.2; TIE_WISH = 5.0
    S['tie_J2loop_head_my'] = (ybox(TIE_XZ[0] - TIE_HW, TIE_XZ[0] + TIE_HW, TIE_XZ[1] - TIE_HW, TIE_XZ[1] + TIE_HW, ci0 - TIE_PROUD, ci0).val(), 1, 'metal')
    S['tie_J2loop_head_py'] = (ybox(TIE_XZ[0] - TIE_HW, TIE_XZ[0] + TIE_HW, TIE_XZ[1] - TIE_HW, TIE_XZ[1] + TIE_HW, ci1, ci1 + TIE_PROUD).val(), 1, 'metal')
    if LID: S['LT_bosses'] = (ltb.val(), 0, 'metal')                                                           # the 3 bosses the lid asks of LT (they do not exist)
    for nm, (s_, li) in PARTS.items(): S[nm] = (s_.val(), li, 'cover')
    RES['inputs'] = INPUTS; RES['inputs_missing'] = MISSING; RES['inputs_stale'] = STALE
    GP = {k: v[2] for k, v in S.items()}; LK = {k: v[1] for k, v in S.items()}
    X = {k: (pts(s_, 0.8 if k in PARTS else 1.5), li, gp) for k, (s_, li, gp) in S.items()}
    print('clouds', sum(len(v[0]) for v in X.values()), round(time.time() - t0), 's', flush=True)
    ENV = {}
    for k, f in ((('coil_L1', 'envelope_coil_link1.step'), ('brk_L1', 'envelope_bracket_link1.step')) if SPRING2_KIT else ()):
        if os.path.exists(os.path.join(KIT, f)): ENV[k] = pts(imp(os.path.join(KIT, f)), 1.0); INPUTS[k] = dict(path=os.path.join(KIT, f), md5=fmd5(os.path.join(KIT, f)))
        else: print('  !! MISSING input:', f, '(old spring-2 kit envelope)', flush=True); MISSING.append(k)
    BT = {li: cKDTree(np.vstack([Y for k, (Y, lk, gp) in X.items() if lk == li and gp != 'cover'])) for li in (0, 1)}      # bare link 0 / link 1
    # ---- own gate on the FINISHED parts. Declared seats (only these cover points are exempt, and only against the part they sit on):
    #   hub bosses on the cheek (r SEAT_R about the 2 CV_SH axes, y ci0 - 12.5 .. ci0 + 1), hub pad tip (last 1.3 over the cheek top), puck bosses on the plate (r SEAT_R about T01 / T02,
    #   z zb1 - 1 .. zb1 + 9.5), puck pad tips (r PAD_R + 0.3, last 1.3). The lid's seat on the tray is reported apart (whole LT_L / LT_bosses: lid is an open item).
    SEATB = dict(CV1_hub=('B1',), CV1_front=('B1',), CV1_rear=('B1',), CV1_cheek=('B1o',)); SEATW = dict(CV0_lid=('LT_L', 'LT_bosses')); OWN_NEED = 1.2; CAB_MOVE_NEED = 3.0; CAB_FIX_NEED = 3.0
    MOVING = ('cab_loop',)                                         # cable proxies that move relative to a cover on their own link (the J1 loop lies in the tray but follows link 1)
    HXL = (ci0 + HPY, ci1 - HPY, Z2 + RCH + HPADG)                 # hub pad: y0, y1, tip z
    HRL = (ci0 - HRIBG - 1.3, ci0 + HPY, HRIBZ0 - 0.3, Z2 + RCH + HPADG + 1.3)   # rev 6 (1): rib seat zone y0, y1, z0, z1 (x as the pad): tip 0.3 off the cheek face + the join 0.8 over the top edge
    def seat_mask(nm, C):
        m_ = np.zeros(len(C), bool)
        if nm == 'CV1_hub':
            for x, z in CVSH: m_ |= (np.hypot(C[:, 0] - x, C[:, 2] - z) <= SEAT_R) & (C[:, 1] >= ci0 - 12.5) & (C[:, 1] <= ci0 + 1.0)
            m_ |= (np.abs(C[:, 0]) <= HPAD + 0.3) & (C[:, 1] >= HXL[0] - 0.3) & (C[:, 1] <= HXL[1] + 0.3) & (C[:, 2] >= Z2 + RCH - 1.0) & (C[:, 2] <= HXL[2] + 1.3)
            m_ |= (np.abs(C[:, 0]) <= HPAD + 0.3) & (C[:, 1] >= HRL[0]) & (C[:, 1] <= HRL[1]) & (C[:, 2] >= HRL[2]) & (C[:, 2] <= HRL[3])   # rev 6 (1): the rib's last 1.3 before the cheek face + its run over the cheek top edge
        elif nm == 'CV1_cheek':                                    # rev 7: boss feet on B1o's outer face (r SEAT_R about the 3 taps, the first 1.3 off the face)
            for x, z in CHK.values(): m_ |= (np.hypot(C[:, 0] - x, C[:, 2] - z) <= CK_SEAT) & (C[:, 1] >= co1 - 0.5) & (C[:, 1] <= co1 + 1.3)
        elif nm in PADS_P:
            x, y = T12['T02' if nm == 'CV1_front' else 'T01']; m_ |= (np.hypot(C[:, 0] - x, C[:, 1] - y) <= SEAT_R) & (C[:, 2] >= zb1 - 1.0) & (C[:, 2] <= zb1 + 9.5)
            x, y = PADS_P[nm]; m_ |= (np.hypot(C[:, 0] - x, C[:, 1] - y) <= PAD_R + 0.3) & (C[:, 2] >= zb1 - 1.0) & (C[:, 2] <= zb1 + PADG + 1.3)
        return m_
    def seat_vol(nm):
        if nm == 'CV1_hub':
            v_ = ybox(-HPAD - 0.3, HPAD + 0.3, Z2 + RCH - 1.0, HXL[2] + 1.3, HXL[0] - 0.3, HXL[1] + 0.3)
            v_ = v_.union(ybox(-HPAD - 0.3, HPAD + 0.3, HRL[2], HRL[3], HRL[0], HRL[1]))
            for x, z in CVSH: v_ = v_.union(ycyl(x, z, SEAT_R, ci0 - 12.5, ci0 + 1.0))
            return v_
        if nm == 'CV1_cheek':
            v_ = None
            for x, z in CHK.values(): c_ = ycyl(x, z, CK_SEAT, co1 - 0.5, co1 + 1.3); v_ = c_ if v_ is None else v_.union(c_)
            return v_
        x, y = T12['T02' if nm == 'CV1_front' else 'T01']; v_ = zcyl(x, y, SEAT_R, zb1 - 1.0, zb1 + 9.5); x, y = PADS_P[nm]; return v_.union(zcyl(x, y, PAD_R + 0.3, zb1 - 1.0, zb1 + PADG + 1.3))
    CL = {nm: X[nm][0] for nm in PARTS}; TRF = {nm: cKDTree(CL[nm]) for nm in PARTS}; NSI = {}; TRN = {}; PNS = {}
    for nm in PARTS:
        if nm not in SEATB: continue
        ms = seat_mask(nm, CL[nm]); NSI[nm] = np.flatnonzero(~ms); TRN[nm] = cKDTree(CL[nm][NSI[nm]])
        try: PNS[nm] = PARTS[nm][0].cut(seat_vol(nm)).val()
        except Exception as e: print('  seat cut failed', nm, e, flush=True)
        print('  seats', nm, 'cover points exempt against', SEATB[nm], int(ms.sum()), 'of', len(ms), flush=True)
    def worst(nm, k, Y):
        """cloud min gap + where (cover point, other point); against a seat part only the non-seat cover points count"""
        if k in SEATB.get(nm, ()) and nm in TRN: d_, i_ = TRN[nm].query(Y); j_ = int(np.argmin(d_)); return cap(d_[j_]), r2(CL[nm][NSI[nm][i_[j_]]]), r2(Y[j_])
        d_, i_ = TRF[nm].query(Y); j_ = int(np.argmin(d_)); return cap(d_[j_]), r2(CL[nm][i_[j_]]), r2(Y[j_])
    own, seat, owncab, env, ownw, owncap, ownv = {}, {}, {}, {}, {}, {}, {}
    for nm in PARTS:
        li = PARTS[nm][1]; pv = PARTS[nm][0].val()
        W_ = {k: worst(nm, k, Y) + (gp,) for k, (Y, lk, gp) in X.items() if lk == li and gp in ('metal', 'cable', 'capenv')}       # every bare body of the cover's own link
        ownw[nm] = []; ownv[nm] = {}
        for k, (d_, pc, pm, gp) in sorted(W_.items(), key=lambda t: t[1][0]):
            val = d_
            if d_ < 2.0:                                           # K-GRIDREAD1: under 2.0 the exact OCC distance decides (seat volumes cut out of the part for a seat body)
                e_ = dict(part=k, group='seat' if k in SEATW.get(nm, ()) else gp, gap=d_, cover_pt=pc, metal_pt=pm, seats_exempt=k in SEATB.get(nm, ()))
                try:
                    ex_ = dist(PNS[nm] if (k in SEATB.get(nm, ()) and nm in PNS) else pv, S[k][0])
                    if ex_ >= 0: e_['exact'] = round(ex_, 3); val = round(ex_, 2)
                    else: e_['exact'] = 'failed'
                except Exception as e: e_['exact'] = 'failed: %s' % e
                ownw[nm].append(e_)
            ownv[nm][k] = val
        own[nm] = sorted((ownv[nm][k], k) for k, v in W_.items() if v[3] == 'metal' and k not in SEATW.get(nm, ()))[:8]
        seat[nm] = {k: ownv[nm][k] for k in SEATW.get(nm, ()) if k in W_}
        owncab[nm] = {k: ownv[nm][k] for k, v in W_.items() if v[3] == 'cable'}
        owncap[nm] = {k: ownv[nm][k] for k, v in W_.items() if v[3] == 'capenv'}
        if li == 1 and ENV: env[nm] = {k: cap(TRF[nm].query(Y)[0].min()) for k, Y in ENV.items()}
    for nm, v_ in owncab.items():                                 # rev 11: the three over-size proxies stay gated at 1.2 / 3.0 as before; under 3.0 they are declared (the routed leads are gated at 3.0 in the cable-model rows)
        for k_, d_ in sorted(v_.items()):
            if k_ not in MOVING and d_ < CAB_FIX_NEED: declare('own_cable %s | %s' % (nm, k_), d_, CAB_FIX_NEED, OWN_NEED, 'over-size PROXY of cables fixed to this link (all four rising leads taken at r 3.45, the drum wrap as a full ring): the routed leads of the cable model are gated at 3.0 in cable_model rows')
    # rev 5 (3): K-SHRINK2. Each part scaled SHR_K about its screw datum (hub: midpoint of the two CV_SH axes on the cheek face it is clamped to; halves: their tap on the plate top)
    SHR = 0.004; SHR_K = 1.0 - SHR; SHR_NEED = 1.0; HPAD_SHR_NEED = 0.25
    DATUMP = dict(CV1_cheek=(CHK[CHK_DATUM][0], co1, CHK[CHK_DATUM][1]), CV1_hub=(0.0, ci0, CVSH[0][1]), CV1_front=(T12['T02'][0], T12['T02'][1], zb1), CV1_rear=(T12['T01'][0], T12['T01'][1], zb1))
    def shrunk(sh, c): return sh.translate(cq.Vector(-c[0], -c[1], -c[2])).scale(SHR_K).translate(cq.Vector(c[0], c[1], c[2]))
    # rest pads (as soap_forearm.py pads_ok): exact tip-to-metal 0.25..0.4 (hub, rev 5: 0.75..0.9 and >= 0.25 after shrink), the whole tip over solid metal, and the pad present in the part
    pads = {}
    for nm, (x, y) in PADS_P.items():
        if nm not in PARTS: continue
        try:
            d_ = dist(zcyl(x, y, PAD_R, zb1 + PADG, zb1 + PADG + 1.0).val(), S['B1'][0]); fr = zcyl(x, y, PAD_R, zb1 - 0.5, zb1).val().intersect(S['B1'][0]).Volume() / (math.pi * PAD_R ** 2 * 0.5)
            n_ = int(((np.hypot(CL[nm][:, 0] - x, CL[nm][:, 1] - y) <= PAD_R + 0.3) & (CL[nm][:, 2] <= zb1 + PADG + 1.3)).sum())
            pads[nm + ' pad (%g, %g) on the base plate' % (x, y)] = dict(exact_tip_to_metal=round(d_, 2), wall_under_tip=round(fr, 3), cover_samples_in_zone=n_, ok=bool(PADG - 0.05 <= d_ <= PADG + 0.1 and fr > 0.98 and n_ > 20))
        except Exception as e: pads[nm + ' pad'] = dict(error=str(e)[:100], ok=False)
    if 'CV1_hub' in PARTS:
        try:
            _tipb = ybox(-HPAD, HPAD, HXL[2], HXL[2] + 1.0, HXL[0], HXL[1]).val(); d_ = dist(_tipb, S['B1'][0]); ds_ = dist(shrunk(_tipb, DATUMP['CV1_hub']), S['B1'][0])
            fr = ybox(-HPAD, HPAD, Z2 + RCH - 1.0, Z2 + RCH - 0.5, HXL[0], HXL[1]).val().intersect(S['B1'][0]).Volume() / (2 * HPAD * (HXL[1] - HXL[0]) * 0.5)
            C_ = CL['CV1_hub']; n_ = int(((np.abs(C_[:, 0]) <= HPAD + 0.3) & (C_[:, 1] >= HXL[0] - 0.3) & (C_[:, 1] <= HXL[1] + 0.3) & (C_[:, 2] >= Z2 + RCH) & (C_[:, 2] <= HXL[2] + 1.3)).sum())
            pads['CV1_hub pad on the cheek top edge'] = dict(exact_tip_to_metal=round(d_, 2), nominal=HPADG, exact_after_shrink=round(ds_, 3), after_shrink_need=HPAD_SHR_NEED, after_shrink_hand=round(HPADG - SHR * (HXL[2] - DATUMP['CV1_hub'][2]), 3),
                                                             wall_under_tip=round(fr, 3), cover_samples_in_zone=n_, after_shrink_ok=bool(ds_ >= HPAD_SHR_NEED), ok=bool(HPADG - 0.05 <= d_ <= HPADG + 0.1 and ds_ >= HPAD_SHR_NEED and fr > 0.98 and n_ > 20))
        except Exception as e: pads['CV1_hub pad'] = dict(error=str(e)[:100], ok=False)
    if 'CV1_hub' in PARTS:                                         # rev 6 (1): locating rib against the cheek's inboard face (below the 1.0 edge break: z HRIBZ0 .. Z2 + RCH - 1.0)
        try:
            _zr1 = Z2 + RCH - 1.0; _ribt = ybox(-HPAD, HPAD, HRIBZ0, _zr1, ci0 - HRIBG - 1.0, ci0 - HRIBG).val(); d_ = dist(_ribt, S['B1'][0]); ds_ = dist(shrunk(_ribt, DATUMP['CV1_hub']), S['B1'][0])
            fr = ybox(-HPAD, HPAD, HRIBZ0, _zr1, ci0 + 0.5, ci0 + 1.0).val().intersect(S['B1'][0]).Volume() / (2 * HPAD * (_zr1 - HRIBZ0) * 0.5)
            inpart = _ribt.intersect(PARTS['CV1_hub'][0].val()).Volume() / _ribt.Volume()
            C_ = CL['CV1_hub']; n_ = int(((np.abs(C_[:, 0]) <= HPAD + 0.3) & (C_[:, 1] >= ci0 - HRIBG - 1.3) & (C_[:, 1] <= ci0 - HRIBG + 0.1) & (C_[:, 2] >= HRIBZ0 - 0.3) & (C_[:, 2] <= _zr1)).sum())
            _hd = {k: round(dist(PARTS['CV1_hub'][0].val(), S[k][0]), 3) for k in ('h_J2rear', 'J2') if k in S}
            pads['CV1_hub rib on the cheek inboard face'] = dict(exact_tip_to_metal=round(d_, 3), nominal=HRIBG, exact_after_shrink=round(ds_, 3), after_shrink_need=HPAD_SHR_NEED, wall_behind_face=round(fr, 3), tip_in_part=round(inpart, 3),
                                                                 cover_samples_in_zone=n_, hub_to_J2_rear_screws_and_motor_exact=_hd, after_shrink_ok=bool(ds_ >= HPAD_SHR_NEED),
                                                                 ok=bool(HRIBG - 0.05 <= d_ <= HRIBG + 0.1 and ds_ >= HPAD_SHR_NEED and fr > 0.98 and inpart > 0.98 and n_ > 20))
        except Exception as e: pads['CV1_hub rib'] = dict(error=str(e)[:100], ok=False)
    RES['pads_check'] = pads; print('rest pads', pads, flush=True)
    # rev 6 (1): two LOW rests were asked for and NOT built (see header). Report only: what a rest box x +-40 (6 wide), z 86..96, from the rear skin to 0.3 off the cheek face would meet
    rc_ = {}
    for x0 in (-40.0, 40.0):
        try:
            b_ = ybox(x0 - 3.0, x0 + 3.0, 86.0, 96.0, YH0 + T, ci0 - HRIBG).val(); bb_ = b_.BoundingBox()
            rc_['x %g' % x0] = dict(sorted(((k, round(dist(b_, s_), 2)) for k, (s_, li, gp) in S.items() if li == 1 and gp in ('metal', 'cable', 'capenv') and bbhit(bb_, s_.BoundingBox(), 12.0)), key=lambda t_: t_[1])[:8])
        except Exception as e: rc_['x %g' % x0] = 'failed: %s' % str(e)[:80]
    RES['rest_candidates_not_built'] = rc_; print('rest candidates (NOT built, NOT gated: box x0 +-3, z 86..96, y rear skin .. 0.3 off the cheek face; exact distance to the link-1 bodies within 12)', rc_, flush=True)
    # rev 6 (6): K80: plan radius about the J1 axis <= K80_R for z 0..400, parts + their screw heads (high seat) as bodies
    k80 = {}
    try:
        _ring = zcyl(0, 0, 400.0, -10.0, 400.0).cut(zcyl(0, 0, K80_R, -11.0, 401.0)).val(); _kb = {nm: PARTS[nm][0].val() for nm in PARTS if PARTS[nm][1] == 1}
        if 'CV1_hub' in PARTS:
            for x, z in CVSH: _kb['scr_CVSH_%g' % x] = cylS(SCREW['CV1_hub']['head_d'], (x, ci0 - HFLOOR, z), (x, ci0 - HFLOOR - SEAT_TOL - SCREW['CV1_hub']['head_h'], z))
        for nm_, tk in (('CV1_front', 'T02'), ('CV1_rear', 'T01')):
            if nm_ in PARTS: _kb['scr_' + tk] = cylS(PK[tk]['sc']['head_d'], (T12[tk][0], T12[tk][1], PK[tk]['seat']), (T12[tk][0], T12[tk][1], PK[tk]['seat'] + SEAT_TOL + PK[tk]['sc']['head_h']))
        if 'CV1_cheek' in PARTS:
            for tk, (x, z) in CHK.items(): _kb['scr_' + tk] = cylS(SCREW['cheek']['head_d'], (x, co1 + CFLOOR, z), (x, co1 + CFLOOR + SEAT_TOL + SCREW['cheek']['head_h'], z))
        for k, b_ in _kb.items():
            vx = np.array([v_.toTuple() for v_ in b_.Vertices()]); cl_ = CL[k] if k in CL else pts(b_, 0.5); bb_ = b_.BoundingBox(); v_ = b_.intersect(_ring).Volume()
            k80[k] = dict(outside_mm3=round(v_, 4), max_vertex_r=round(float(np.hypot(vx[:, 0], vx[:, 1]).max()), 2), max_sample_r=round(float(np.hypot(cl_[:, 0], cl_[:, 1]).max()), 2), z_min=round(bb_.zmin, 2), z_max=round(bb_.zmax, 2),
                          below_z0=bool(bb_.zmin < 0.0), above_z400=bool(bb_.zmax > 400.0), ok=bool(v_ < 1e-3))
    except Exception as e: k80['error'] = dict(error=str(e)[:120], ok=False)
    RES['k80_j1_radius'] = dict(radius=K80_R, z=[0.0, 400.0], bodies=k80, rule='hypot(x, y) <= %g about the J1 axis for z 0..400 (LIFT_INTERFACE.md keep-clear r 125); below z 0 is outside the rule and reported' % K80_R)
    print('K80 J1 radius (need outside_mm3 < 1e-3 beyond r %g; below_z0 / above_z400 are outside the rule: reported)' % K80_R, k80, flush=True)
    taprule = {}                                                   # rev 7: requested taps on B1o: a disc r (pilot 1.3 + 1 t) through the plate must be solid plate: web >= 1 t to every hole, edge >= 7.65 (rule 4.5)
    if 'CV1_cheek' in PARTS:
        for tk in CHK:
            try:
                x, z = CHK[tk]; rr_ = 1.3 + WALL_T; dsc = ycyl(x, z, rr_, co0 + 0.2, co1 - 0.2).val(); fr = dsc.intersect(S['B1o'][0]).Volume() / dsc.Volume(); pil = ycyl(x, z, 1.3, co0 + 0.2, co1 - 0.2).val(); fp = pil.intersect(S['B1o'][0]).Volume() / pil.Volume()
                taprule[tk] = dict(part='B1o', xyz=[x, co1, z], new=tk in CHK_NEW, solid_fraction_r_pilot_plus_1t=round(fr, 4), pilot_in_solid_fraction=round(fp, 4), r_from_J2=round(math.hypot(x, z - Z2), 2), nearest_plate_bbox_edge_x=round(50.0 - abs(x), 2),
                                   ok=bool(fr >= 0.999) if tk in CHK_NEW else None, note='new tap: must be solid plate all round' if tk in CHK_NEW else 'existing tap T03: reported (the model may carry its d2.5 pre-tap: fraction then about 0.97)')
            except Exception as e: taprule[tk] = dict(error=str(e)[:100], ok=False)
        RES['cheek_tap_rule'] = taprule; print('cheek taps on B1o (new taps need solid_fraction >= 0.999 = web >= 1 t to every hole and edge >= 7.65)', taprule, flush=True)
        # spring-2 KIT variant of the cap (REPORTED, not gated; the robot ships without the kit and the cap is then a full closed cap): the SA2 plate window (provisional x +-19, z 141..191, from
        # y co1 outward) and the two A' post columns (d13 at (+-8.92, 178.98), y 45.95..76; both hands) cut out of the cap. Nothing of the cap's bosses / seats / screws may lie in the window box.
        try:
            _win = ybox(-19.0, 19.0, 141.0, 191.0, co1, 120.0); _cols = ycyl(-8.92, 178.98, 6.5, co1 + 6.35, 76.0).union(ycyl(8.92, 178.98, 6.5, co1 + 6.35, 76.0)); _plate = ybox(-19.0, 19.0, 141.0, 191.0, co1, co1 + 6.35)
            _ck = PARTS['CV1_cheek'][0]; _var = _ck.cut(_win).cut(_cols).val(); _vb = _var.BoundingBox(); _feat = None
            for tk, (x, z) in CHK.items(): c_ = ycyl(x, z, CK_SEAT, co1 - 0.5, YCD + 1.0); _feat = c_ if _feat is None else _feat.union(c_)
            _fin = _feat.intersect(_win).val().Volume(); _slab = ybox(-200.0, 200.0, 0.0, 400.0, 52.55, 77.95).val()
            RES['cheek_kit_variant'] = dict(note='REPORTED only: cap with the SA2 window + post columns cut (spring 2 ON HOLD, plate not designed, window provisional)', solids=len(_var.Solids()), valid=bool(_var.isValid()), vol_cm3=round(_var.Volume() / 1000.0, 2),
                                            vol_closed_cm3=round(_ck.val().Volume() / 1000.0, 2), bbox=[round(v_, 1) for v_ in (_vb.xmin, _vb.xmax, _vb.ymin, _vb.ymax, _vb.zmin, _vb.zmax)], boss_or_seat_volume_in_window_mm3=round(_fin, 3), no_feature_in_window=bool(_fin < 0.01),
                                            closed_cap_to_coil_slab_y=round(dist(_ck.val(), _slab), 3), variant_to_coil_slab_y=round(dist(_var, _slab), 3), variant_to_plate=round(dist(_var, _plate.val()), 3), variant_to_post_columns=round(dist(_var, _cols.val()), 3),
                                            window_edge_note='the window is cut to the plate outline itself (0 to the plate): the variant needs its own edge clearance when the plate is designed')
        except Exception as e: RES['cheek_kit_variant'] = dict(error=str(e)[:120])
        print('cheek cap, spring-2 kit variant (reported, not gated)', RES['cheek_kit_variant'], flush=True)
    flt = {}; PLAY = {}                                            # rev 11 (Astra 59 finding 2): the hub at EVERY extreme of its mounting play, not only the turn about hole 1
    if 'CV1_hub' in PARTS:
        try:
            th_ = math.degrees(math.atan((0.1 + 0.2) / (CVSH[1][0] - CVSH[0][0]))); rk_ = math.degrees(math.atan(HRIBG / 116.0)); hv_ = PARTS['CV1_hub'][0].val()
            p0_ = np.array((CVSH[0][0], 0.0, CVSH[0][1])); pr_ = np.array((0.0, ci0, CVSH[0][1])); HC_ = X['CV1_hub'][0]
            VAR = [(sg_ * th_, dx_, dz_, rs_ * rk_) for sg_ in (-1.0, 1.0) for dx_, dz_ in ((0.0, 0.0), (0.1, 0.0), (-0.1, 0.0), (0.0, 0.1), (0.0, -0.1)) for rs_ in (-1.0, 0.0, 1.0)]
            def hub_pts(C, v):                                     # turn v[0] about hole 1 (axis y), rock v[3] about the x line through the screw row on the cheek face, then the hole-1 play
                Ry = rod((0.0, 1.0, 0.0), v[0]); Rx = rod((1.0, 0.0, 0.0), v[3]); return ((C - p0_) @ Ry.T + p0_ - pr_) @ Rx.T + pr_ + np.array((v[1], 0.0, v[2]))
            def hub_solid(v):
                s_ = hv_.rotate(cq.Vector(*[float(c_) for c_ in p0_]), cq.Vector(float(p0_[0]), 1.0, float(p0_[2])), v[0]).rotate(cq.Vector(*[float(c_) for c_ in pr_]), cq.Vector(float(pr_[0]) + 1.0, float(pr_[1]), float(pr_[2])), v[3])
                return s_.translate(cq.Vector(v[1], 0.0, v[2]))
            NBL = [(nb_, 2.0, 2, [float(v_) for v_ in np.r_[np.arange(-10.0, 186.1, 7.0), 0.0, 186.0]]) for nb_ in ('CV2_in', 'CV2_out', 'h_T06') if nb_ in X]
            NBL += [(nb_, 2.0, 0, [float(v_) for v_ in np.arange(-90.0, 155.1, 5.0)]) for nb_ in ('LT_LID', 'LT_BOSS', 'LT_L') if nb_ in X]
            NBL += [(nb_, 0.3, 1, [0.0]) for nb_ in ('CV1_front', 'CV1_rear', 'CV1_cheek') if nb_ in X]
            lo_, hi_ = HC_.min(0) - 12.0, HC_.max(0) + 12.0; TV = [cKDTree(hub_pts(HC_, v_)) for v_ in VAR]
            for nb_, need_, lk_, poses in NBL:
                cand = []
                for qv in poses:
                    if lk_ == 2: R_, o_ = xform(2, {2: qv}); Z_ = X[nb_][0] @ R_.T + o_
                    elif lk_ == 0: Z_ = X[nb_][0] @ rz(qv)           # link-0 points seen from link 1 at yaw qv
                    else: Z_ = X[nb_][0]
                    Z_ = Z_[np.all((Z_ >= lo_) & (Z_ <= hi_), axis=1)]
                    if not len(Z_): continue
                    for i_, tr_ in enumerate(TV):
                        d_ = float(tr_.query(Z_, distance_upper_bound=12.0)[0].min())
                        if np.isfinite(d_): cand.append((d_, i_, qv))
                cand.sort(); row = dict(need=need_, link=lk_, poses=len(poses), positions=len(VAR), cloud_min=round(cand[0][0], 2) if cand else None); ex_ = []
                for d_, i_, qv in cand[:3]:                        # exact at the three worst (position, pose) pairs the clouds found
                    hs_ = hub_solid(VAR[i_]); ns_ = S[nb_][0]
                    ns_ = posed_one(ns_, 2, {2: qv}) if lk_ == 2 else ns_.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -qv) if lk_ == 0 else ns_
                    e_ = float(dist(hs_, ns_)); ov_ = float(hs_.intersect(ns_).Volume()) if e_ < 0.05 else 0.0
                    ex_.append(dict(exact=round(e_, 3), overlap_mm3=round(ov_, 3), pose_deg=qv, turn_deg=round(VAR[i_][0], 3), dx=VAR[i_][1], dz=VAR[i_][2], rock_deg=round(VAR[i_][3], 3), cloud=round(d_, 2)))
                row.update(exact=min(e_['exact'] for e_ in ex_) if ex_ else 99.0, rows=ex_, note=None if ex_ else 'further than 12 at every pose and position')
                row['ok'] = bool(row['exact'] >= need_ - 1e-6 and all(e_['overlap_mm3'] < 0.01 for e_ in ex_)); PLAY[nb_] = row; flt[nb_] = (row['exact'], need_)
                print('  hub mounting play (float) row', nb_, 'need', need_, 'exact min', row['exact'], 'ok', row['ok'], '|', ex_, flush=True)
            RES['hub_worst_float'] = dict(turn_deg=round(th_, 3), about='hole 1 axis (x %g, z %g)' % CVSH[0], hole1_play=0.1, rock_deg=round(rk_, 3), rock_about='x line at y %g, z %g' % (ci0, CVSH[0][1]), positions=len(VAR), rows=PLAY, need_moving=2.0, need_own_link=0.3,
                                          hand='turn 0.464 deg: +x bottom corner (90.5 from hole 1) 0.73 down + 0.1 = 0.83; mouth lip at z 152 moves 0.38 + 0.1 in x; wall end over the bevel 0.87; rock 0.148 deg: 0.33 in y at the crown, 0.2 at the T06 head')
        except Exception as e: RES['hub_worst_float'] = dict(error=str(e)[:160]); flt = {}; PLAY = {}; print('  !! hub mounting play check FAILED:', e, flush=True)
        print('hub at mounting play (float): %d positions; moving neighbours need 2.0, own-link covers 0.3' % (len(PLAY) and RES['hub_worst_float'].get('positions', 0)), {k_: (v_['exact'], v_['ok']) for k_, v_ in PLAY.items()}, flush=True)
    tie = {}                                                       # tie head boxes (both faces) against every finished cover part: exact distance, need 1.2; the owner's 5 mm wish is stated apart
    for tk in ('tie_J2loop_head_my', 'tie_J2loop_head_py'):
        for nm in PARTS:
            if PARTS[nm][1] != 1: continue
            try: d_ = round(dist(PARTS[nm][0].val(), S[tk][0]), 2); v_ = round(PARTS[nm][0].val().intersect(S[tk][0]).Volume(), 3); tie[tk + ' | ' + nm] = dict(exact=d_, overlap_mm3=v_, ok=bool(d_ >= TIE_NEED and v_ < 0.01), meets_5mm_wish=bool(d_ >= TIE_WISH))
            except Exception as e: tie[tk + ' | ' + nm] = dict(error=str(e)[:100], ok=False)
    RES['tie_head'] = dict(box=dict(x=[TIE_XZ[0] - TIE_HW, TIE_XZ[0] + TIE_HW], z=[TIE_XZ[1] - TIE_HW, TIE_XZ[1] + TIE_HW], proud=TIE_PROUD, faces='both cheek faces modelled (y %g side and y %g side)' % (ci0, ci1)), need=TIE_NEED, owner_wish=TIE_WISH, gaps=tie)
    print('tie head (J2-loop tie in the inboard cheek hole; need %g, owner wish %g)' % (TIE_NEED, TIE_WISH), tie, flush=True)
    # cover to cover on the same link (hub rim over the puck deck 0.5 by design; halves 0.1 at the tongues)
    c2c = {}
    for a_, b_ in (('CV1_hub', 'CV1_front'), ('CV1_hub', 'CV1_rear'), ('CV1_front', 'CV1_rear'), ('CV1_cheek', 'CV1_front'), ('CV1_cheek', 'CV1_rear'), ('CV1_cheek', 'CV1_hub')):
        if a_ in PARTS and b_ in PARTS:
            try: c2c[a_ + ' | ' + b_] = dict(exact=round(dist(PARTS[a_][0].val(), PARTS[b_][0].val()), 3), overlap_mm3=round(PARTS[a_][0].val().intersect(PARTS[b_][0].val()).Volume(), 3))
            except Exception as e: c2c[a_ + ' | ' + b_] = dict(error=str(e)[:100])
    tabr = {}                                                      # rev 9: base-half tabs in the cheek cap's notches (F11), exact
    if 'CV1_cheek' in PARTS:
        _ckv = PARTS['CV1_cheek'][0].val(); _clip = lambda x0, x1, h=14.0: _ckv.intersect(cq.Solid.makeBox(x1 - x0, 24.0 if TAB_OLD else 12.0 - T - 0.02, h, cq.Vector(x0, YCF - 12.0, ZHUB - 2.0)))
        for nm_, sx_ in (('CV1_front', 1.0), ('CV1_rear', -1.0)):
            try:
                xc_ = sx_ * KEYX; g_ = KEYGS[sx_]; tb_ = cq.Solid.makeBox(KEYW, KEYY[1] - KEYY[0], KEYH, cq.Vector(xc_ - KEYW / 2, KEYY[0], ZS1)); hv_ = PARTS[nm_][0].val()
                hz_ = 14.0 if TAB_OLD else ZS1 + KEYH - ZHUB + 2.0 - 0.02; lo_ = dist(tb_, _clip(xc_ - 8.0, xc_ - KEYW / 2 + 0.05, hz_)); hi_ = dist(tb_, _clip(xc_ + KEYW / 2 - 0.05, xc_ + 8.0, hz_));   # rev 11: flank clips stop under the pocket roof and before the face wall
                top_ = dist(tb_, _clip(xc_ - 0.5, xc_ + 0.5))
                eng_ = ZS1 + KEYH - ZHUB; ft_ = 10.0 * 145.0 / math.hypot(xc_ - T12['T02' if sx_ > 0 else 'T01'][0], (KEYY[0] + KEYY[1]) / 2 - T12['T01'][1]); dep_ = min(KEYY[1], PKY[1]) - max(KEYY[0], PKY[0]); st_ = ft_ / (eng_ * dep_)
                tabr[nm_] = dict(tab_x=xc_, play_minus_x=round(lo_, 3), play_plus_x=round(hi_, 3), notch_top_over_tab=round(top_, 3), tab_in_half_fraction=round(hv_.intersect(tb_).Volume() / tb_.Volume(), 3),
                                 overlap_with_cap_mm3=round(_ckv.intersect(hv_).Volume(), 3), engagement_height=round(eng_, 2), bearing_depth=round(dep_, 2), design_play=g_, turn_10N_at_far_end=dict(force_at_tab_N=round(ft_, 1), bearing_on_cap_wall_MPa=round(st_, 1), limit_MPa=BEAR_LIM,
                                 far_end_travel_mm=round(max(lo_, hi_) * 145.0 / 102.5, 2), friction_ignored=True))
                cases = {}; dh_ = np.array(DATUMP[nm_], float); dc_ = np.array(DATUMP['CV1_cheek'], float)   # rev 11 (finding 4): the same numbers with the half, the cap, or both shrunk 0.4 % about their datum screws
                for cn_, (s1_, s2_) in (('nominal', (0, 0)), ('half_shrunk', (1, 0)), ('cap_shrunk', (0, 1)), ('both_shrunk', (1, 1))):
                    ta_ = dh_ + (np.array((xc_ - KEYW / 2, KEYY[0], ZS1)) - dh_) * (SHR_K if s1_ else 1.0); tb2_ = dh_ + (np.array((xc_ + KEYW / 2, KEYY[1], ZS1 + KEYH)) - dh_) * (SHR_K if s1_ else 1.0)
                    ca_ = dc_ + (np.array((xc_ - KEYW / 2 - g_, PKY[0], ZHUB)) - dc_) * (SHR_K if s2_ else 1.0); cb_ = dc_ + (np.array((xc_ + KEYW / 2 + g_, PKY[1], ZS1 + KEYH + 0.5)) - dc_) * (SHR_K if s2_ else 1.0)
                    d2_ = float(min(tb2_[1], cb_[1]) - max(ta_[1], ca_[1])); h2_ = float(min(tb2_[2], cb_[2]) - max(ta_[2], ca_[2])); a2_ = max(d2_, 0.0) * max(h2_, 0.0)
                    cases[cn_] = dict(play_minus_x=round(float(ta_[0] - ca_[0]), 3), play_plus_x=round(float(cb_[0] - tb2_[0]), 3), end_gap_y=round(float(cb_[1] - tb2_[1]), 3) if not TAB_OLD else None, top_gap=round(float(cb_[2] - tb2_[2]), 3),
                                      bearing_depth=round(d2_, 3), bearing_height=round(h2_, 3), bearing_MPa=round(ft_ / a2_, 1) if a2_ > 0 else None)
                    cases[cn_]['ok'] = bool(cases[cn_]['play_minus_x'] >= 0.05 and cases[cn_]['play_plus_x'] >= 0.05 and (TAB_OLD or cases[cn_]['end_gap_y'] >= 0.05) and cases[cn_]['top_gap'] >= 0.1 and a2_ > 0 and ft_ / a2_ <= BEAR_LIM)
                    print('  tab case', nm_, cn_, cases[cn_], flush=True)
                tabr[nm_]['shrink_cases'] = cases; tabr[nm_]['shrink_cases_ok'] = all(c_['ok'] for c_ in cases.values())
                tabr[nm_]['ok'] = bool(abs(lo_ - g_) <= 0.06 and abs(hi_ - g_) <= 0.06 and top_ >= 0.3 and tabr[nm_]['tab_in_half_fraction'] >= 0.99 and tabr[nm_]['overlap_with_cap_mm3'] < 0.01 and eng_ >= 1.5 and st_ <= BEAR_LIM and tabr[nm_]['shrink_cases_ok'])
            except Exception as e: tabr[nm_] = dict(error=str(e)[:120], ok=False)
        print('base-half tabs in the cheek cap notches (rev 11: play each side = design +-0.06 (front 0.35, rear 0.55), top >= 0.3, engagement >= 1.5, bearing on the pocket cheeks <= 24 MPa in all four shrink cases; 10 N turn check):', tabr, flush=True)
        print('  cap off with the halves in place: see the slide-off row of CV1_cheek (along +y, CV1_front + CV1_rear present): {} = proven', flush=True)
    else: print('base-half tabs: CHEEK=0: no cap, the tabs stand free; the halves are held as in rev 6 (one screw each)', flush=True)
    RES['base_half_tabs'] = tabr
    RES['cover_to_cover'] = c2c; print('cover to cover (hub over the puck: need >= 0.3, design 0.5; halves: need overlap 0, design 0.1 at the tongues)', c2c, flush=True)
    SHS = {}; shr = dict(factor=SHR_K, datum=DATUMP, need_own=SHR_NEED, own={}, cover_to_cover={}, errors=[])
    for nm in PARTS:
        if nm not in DATUMP: continue
        try: SHS[nm] = shrunk(PARTS[nm][0].val(), DATUMP[nm]); pns = shrunk(PNS[nm], DATUMP[nm]) if nm in PNS else None
        except Exception as e: shr['errors'].append('%s: %s' % (nm, str(e)[:80])); continue
        c_ = np.array(DATUMP[nm], float); tA = cKDTree(c_ + (CL[nm] - c_) * SHR_K); tN = cKDTree(c_ + (CL[nm][NSI[nm]] - c_) * SHR_K) if nm in NSI else tA; rows = {}
        for k, (Y, lk, gp) in X.items():                           # every bare body of the part's own link but the moving loop: cloud finds the ones under 2.0, the exact distance of the SHRUNK solid decides
            if lk != PARTS[nm][1] or gp not in ('metal', 'cable', 'capenv') or k in MOVING or k in SEATW.get(nm, ()): continue
            seatb = k in SEATB.get(nm, ()); d_ = float((tN if seatb else tA).query(Y)[0].min())
            if d_ >= 2.0: continue
            try: rows[k] = dict(cloud=round(d_, 2), exact=round(dist(pns if (seatb and pns is not None) else SHS[nm], S[k][0]), 3), group=gp, seats_exempt=bool(seatb))
            except Exception as e: rows[k] = dict(cloud=round(d_, 2), exact='failed: %s' % str(e)[:60]); shr['errors'].append('%s | %s' % (nm, k))
        shr['own'][nm] = rows
    _prs = [(a_, b_) for a_, b_ in (('CV1_hub', 'CV1_front'), ('CV1_hub', 'CV1_rear'), ('CV1_front', 'CV1_rear'), ('CV1_cheek', 'CV1_front'), ('CV1_cheek', 'CV1_rear')) if a_ in PARTS and b_ in PARTS]   # rev 11: + the cap against each half (tab in its pocket)
    for a_, b_ in _prs:
        for who, other in ((a_, b_), (b_, a_)):
            try: shr['cover_to_cover']['%s shrunk | %s' % (who, other)] = dict(exact=round(dist(SHS[who], PARTS[other][0].val()), 3), overlap_mm3=round(SHS[who].intersect(PARTS[other][0].val()).Volume(), 3))
            except Exception as e: shr['cover_to_cover']['%s shrunk | %s' % (who, other)] = dict(error=str(e)[:100]); shr['errors'].append('%s shrunk | %s' % (who, other))
    for a_, b_ in _prs:                                            # rev 11: both parts of the pair shrunk
        try: shr['cover_to_cover']['%s shrunk | %s shrunk' % (a_, b_)] = dict(exact=round(dist(SHS[a_], SHS[b_]), 3), overlap_mm3=round(SHS[a_].intersect(SHS[b_]).Volume(), 3))
        except Exception as e: shr['cover_to_cover']['%s shrunk | %s shrunk' % (a_, b_)] = dict(error=str(e)[:100]); shr['errors'].append('%s shrunk | %s shrunk' % (a_, b_))
    _own_low = {nm + ' | ' + k: v_['exact'] for nm, r_ in shr['own'].items() for k, v_ in r_.items() if not (isinstance(v_['exact'], float) and v_['exact'] >= SHR_NEED - 1e-3)}
    _hp = [v_ for k, v_ in shr['cover_to_cover'].items() if 'CV1_hub' in k]; _hh = [v_ for k, v_ in shr['cover_to_cover'].items() if 'CV1_hub' not in k]
    shr['own_under_need'] = _own_low
    shr['ok'] = dict(own_shrunk_ge_1p0=bool(not shr['errors'] and len(shr['own']) == len([n_ for n_ in PARTS if n_ in DATUMP]) and not _own_low),
                     hub_puck_shrunk_ok=bool(len(_hp) == 3 * len([p_ for p_ in _prs if 'CV1_hub' in p_]) and all(isinstance(v_.get('exact'), float) and v_['exact'] >= 0.3 and v_.get('overlap_mm3', 1.0) < 0.01 for v_ in _hp)),
                     halves_clear_with_differential_shrink=bool(len(_hh) == 3 * len([p_ for p_ in _prs if 'CV1_hub' not in p_]) and all(v_.get('overlap_mm3', 1.0) < 0.01 for v_ in _hh)),
                     hub_pad_after_shrink_ge_0p25=bool('CV1_hub' not in PARTS or pads.get('CV1_hub pad on the cheek top edge', {}).get('after_shrink_ok')),
                     hub_rib_after_shrink_ge_0p25=bool('CV1_hub' not in PARTS or pads.get('CV1_hub rib on the cheek inboard face', {}).get('after_shrink_ok')))
    RES['shrink'] = shr
    print('shrink %g about each part\'s screw datum: own metal / envelopes / fixed cables under 2.0 after shrink (exact, need %g)' % (SHR_K, SHR_NEED), shr['own'], '| under need', _own_low, flush=True)
    for nm, r_ in shr['own'].items():                              # rev 11: after-shrink rows between the gate (1.0) and the own-link rule (1.2) are declared
        for k_, v_ in r_.items():
            if isinstance(v_.get('exact'), float) and SHR_NEED - 1e-3 <= v_['exact'] < OWN_NEED: declare('shrink own %s | %s' % (nm, k_), v_['exact'], OWN_NEED, SHR_NEED, 'static pair on the same link with the part at its smallest (0.4 % shrink about its screw): a tolerance case of a gap that is >= 1.2 as designed; 1.0 kept')
    print('shrink: cover to cover with one part shrunk (hub rows need >= 0.3 and overlap 0; half rows need overlap 0)', shr['cover_to_cover'], '| errors', shr['errors'], '|', shr['ok'], flush=True)
    # second J2 spring. rev 7 (main 12-16, arm session: diag/spring2/r3_study/bolts.py l.3-16): the old fan (post (-5.5, 181.4), y 19..60, 'plane not final') is REPLACED by the real coil slab:
    # post A' on link 1 at (-8.92, z 178.98), coil (OD 25.4, loop plane y 65.25) to the link-2 post (121, z 141.2) at home, swinging with q2: slab y S2Y0 52.55 .. S2Y1 77.95, +-15 wide.
    # The slab is gated for every link-1 cover whether or not the kit is fitted (need 3.0). The kit's post column and SA2 plate exist only with the kit: see cheek_kit_variant (reported).
    A2 = np.array([-8.92, 178.98]); fan = []; S2Y0, S2Y1 = 52.55, 77.95
    for q2 in np.arange(-10.0, 186.1, 4.0):
        a = math.radians(q2); v = np.array([121.0, 141.2 - Z2]); B2 = np.array([v[0] * math.cos(a) - v[1] * math.sin(a), Z2 + v[0] * math.sin(a) + v[1] * math.cos(a)])
        u = (B2 - A2) / np.linalg.norm(B2 - A2); n_ = np.array([-u[1], u[0]])
        for s_ in np.linspace(-0.12, 1.0, 46):                    # from 15 mm behind the post (post + hook) to the link-2 post
            for w in (-15.0, -7.5, 0.0, 7.5, 15.0):
                p_ = A2 + s_ * (B2 - A2) + w * n_; fan += [(p_[0], y, p_[1]) for y in np.linspace(S2Y0, S2Y1, 9)]
    fan = np.array(fan); RES['spring2_keepout_gap'] = {nm: cap(TRF[nm].query(fan)[0].min()) for nm in L1C}
    RES['own_min_gap'] = own; RES['own_seat_gap'] = seat; RES['own_cable_gap'] = owncab; RES['own_plug_envelope_gap'] = owncap; RES['envelope_gap'] = env; RES['own_worst_points'] = ownw
    RES['own_rule'] = ('finished parts; exact distance wherever the cloud reads under 2.0; seats exempt only as declared (boss r %g, pad tips); need %g for metal, plug envelopes and cables fixed to the '
                       'cover\'s own link, %g for a cable that moves against the cover (%s)' % (SEAT_R, OWN_NEED, CAB_MOVE_NEED, ', '.join(MOVING)))
    for k in ('own_min_gap', 'own_seat_gap', 'own_cable_gap', 'own_plug_envelope_gap', 'envelope_gap', 'spring2_keepout_gap'): print(k, RES[k], flush=True)
    print('own worst points (cover x y z / metal x y z, every own entry under 2.0; the gate uses the exact value)', flush=True)
    for nm, v in ownw.items():
        for e_ in v: print('  own worst points', nm, e_['part'], e_['group'], 'gap', e_['gap'], 'exact', e_['exact'], 'cover', e_['cover_pt'], 'metal', e_['metal_pt'], flush=True)
    # rev 10 (K-TWOLINE1): every ring / wall at a screw seat is two extrusion lines (0.84 at a 0.4 nozzle) or more. NOMINAL from this script's numbers and MEASURED on the solid:
    # from the recess (or hole) radius outwards in 72 directions at 2 heights, 0.03 steps, the last step still inside the part = the wall there (a lower bound, capped at 1.5).
    TW_NEED = 0.84; _t01y = LEADC[0] - math.sqrt(max(_ra ** 2 - (LEADC[1] - PK['T01']['seat']) ** 2, 0.0)); _t01p = LEADC[0] - math.sqrt(max(_ra ** 2 - (LEADC[1] - zb1) ** 2, 0.0))
    TWL = {'CV1_hub CVSH1 ring round the washer recess': BOSSR - PREC, 'CV1_hub CVSH2 ring round the washer recess': BOSSR - PREC, 'CV1_hub floor under the washer': HFLOOR - WT,
           'CV1_front T02 ring round the washer recess': BOSSR - PREC, 'CV1_front T02 floor under the washer': PSEAT - WT - zb1,
           'CV1_rear T01 ring round the head recess (full side)': PK['T01']['boss'] - PK['T01']['rec'], 'CV1_rear T01 ring on the lead-shadow side, at the seat': (T12['T01'][1] - PK['T01']['rec']) - _t01y,
           'CV1_rear T01 wall beside the screw hole on the lead-shadow side, at the plate': (T12['T01'][1] - 1.7) - _t01p, 'CV1_rear T01 ring towards the HOLD notch': min(PK['T01']['boss'] - PK['T01']['rec'], (T12['T01'][0] - PK['T01']['rec']) - HOLD[1]), 'CV1_rear T01 column under the head': PK['T01']['seat'] - zb1}
    if 'CV1_cheek' in PARTS: TWL.update({'CV1_cheek %s ring round the washer recess' % k_: CK_BOSS - CK_REC[k_] for k_ in CHK}); TWL['CV1_cheek floor under the washer'] = CFLOOR - WT
    TWL = {k_: round(v_, 3) for k_, v_ in TWL.items() if k_.split()[0] in PARTS}
    def ring_meas(nm, c, ax, r0, hs):
        so = PARTS[nm][0].val(); c = np.array(c, float); ax = np.array(ax, float); u_ = np.cross(ax, (1.0, 0.0, 0.0) if abs(ax[0]) < 0.9 else (0.0, 1.0, 0.0)); u_ /= np.linalg.norm(u_); w_ = np.cross(ax, u_); worst = (9.0, None)
        for h_ in hs:
            for t_ in range(0, 360, 5):
                dv = math.cos(math.radians(t_)) * u_ + math.sin(math.radians(t_)) * w_; n_ = 0.0
                for s_ in np.arange(0.03, 1.5001, 0.03):
                    p_ = c + ax * h_ + dv * (r0 + s_)
                    if not so.isInside((float(p_[0]), float(p_[1]), float(p_[2])), 1e-6): break
                    n_ = float(s_)
                if n_ < worst[0]: worst = (round(n_, 2), dict(height=round(float(h_), 2), deg=t_, at=r2(c + ax * h_ + dv * (r0 + n_))))
        return worst
    TWM = {}; _tws = []
    if 'CV1_hub' in PARTS: _tws += [('CV1_hub CVSH%d ring' % (n_ + 1), 'CV1_hub', (x, ci0 - HFLOOR + WT, z), (0.0, -1.0, 0.0), PREC, (0.4, 3.0)) for n_, (x, z) in enumerate(CVSH)]
    if 'CV1_front' in PARTS: _tws.append(('CV1_front T02 ring', 'CV1_front', (T12['T02'][0], T12['T02'][1], PSEAT - WT), (0.0, 0.0, 1.0), PREC, (0.4, 2.4)))
    if 'CV1_rear' in PARTS: _tws += [('CV1_rear T01 ring', 'CV1_rear', (T12['T01'][0], T12['T01'][1], PK['T01']['seat']), (0.0, 0.0, 1.0), PK['T01']['rec'], (0.2, 2.5)), ('CV1_rear T01 wall beside the screw hole', 'CV1_rear', (T12['T01'][0], T12['T01'][1], zb1), (0.0, 0.0, 1.0), 1.7, (0.25, 2.5))]
    if 'CV1_cheek' in PARTS: _tws += [('CV1_cheek %s ring' % k_, 'CV1_cheek', (x, co1 + CFLOOR - WT, z), (0.0, 1.0, 0.0), CK_REC[k_], (0.4, 2.0)) for k_, (x, z) in CHK.items()]
    for k_, nm_, c_, ax_, r0_, hs_ in _tws:
        try: TWM[k_] = ring_meas(nm_, c_, ax_, r0_, hs_)
        except Exception as e: TWM[k_] = ('failed: %s' % str(e)[:80], None)
    _twlow = {k_: v_ for k_, v_ in TWL.items() if v_ < TW_NEED - 1e-9}; _twmlow = {k_: v_[0] for k_, v_ in TWM.items() if not (isinstance(v_[0], float) and v_[0] >= TW_NEED - 1e-9)}
    TWL_OK = bool(TWL) and not _twlow and bool(TWM) and not _twmlow
    RES['twoline'] = dict(need=TW_NEED, nominal=TWL, measured={k_: dict(min_wall=v_[0], where=v_[1]) for k_, v_ in TWM.items()}, nominal_below=_twlow, measured_below=_twmlow, ok=TWL_OK,
                          note='measured = last 0.03 step still inside the solid, from the recess / hole radius outwards, 72 directions x 2 heights, capped at 1.5: a lower bound of the wall')
    print('TWOLINE (need %g = two 0.42 lines) nominal:' % TW_NEED, TWL, '| measured on the solid (min wall, where):', {k_: v_[0] for k_, v_ in TWM.items()}, '| nominal below:', _twlow, '| measured below:', _twmlow, '| ok', TWL_OK, flush=True)
    for k_, v_ in TWM.items(): print('  TWOLINE measured', k_, v_, flush=True)
    def own_pass():
        d_ = _own_pass(); d_['k80_j1_radius_ok'] = bool(k80) and all(v_.get('ok') for v_ in k80.values()); d_['seat_walls_ge_0p84'] = TWL_OK
        if 'CV1_hub' in PARTS:                                     # rev 10: the band covers are built AFTER the shoulder's first (own-only) step: absent inputs = 'not evaluated', never False; the step that has them evaluates it
            _fa = [k_ for k_ in ('CV2_in', 'CV2_out') if k_ not in S]
            if _fa: d_['hub_mounting_play_ge_2'] = 'not evaluated: %s absent (upper-arm band covers not built before this step); re-run with out/soap/CV2_in.step + CV2_out.step present' % ' + '.join(_fa)
            else: d_['hub_mounting_play_ge_2'] = bool(PLAY and all(k_ in PLAY for k_ in ('CV2_in', 'CV2_out', 'h_T06', 'CV1_front', 'CV1_rear')) and ('LT_LID' in PLAY or 'LT_LID' not in S) and all(v_.get('ok') for v_ in PLAY.values()))
            d_['hub_neck_built'] = bool(NECK or HUB_NECK <= 0)
        if 'CV1_front' in PARTS: d_['bridge_strip_built'] = bool(BRIDGE)   # rev 11 (finding 9): a boolean that silently fell back to rev 9 geometry is now a gate
        if 'CV1_cheek' in PARTS:
            d_['base_half_tab_ok'] = bool(len(tabr) == 2 and all(v_.get('ok') for v_ in tabr.values())); d_['cheek_foot_cone'] = bool(CK_FOOT == 'cone'); d_['tab_pockets_built'] = bool(TAB_OLD or POCKET == 2)
            d_['cheek_no_feature_in_spring2_window'] = bool(RES.get('cheek_kit_variant', {}).get('no_feature_in_window'))
            d_['cheek_taps_ok'] = bool(taprule) and all(v_.get('ok') is not False for v_ in taprule.values())
            d_['cheek_over_puck_ge_0p3'] = all(isinstance(v_.get('exact'), float) and v_['exact'] >= 0.3 and v_.get('overlap_mm3', 1.0) < 0.01 for k_, v_ in c2c.items() if 'cheek' in k_)
        if not SPRING2_KIT: d_.pop('coil'); d_.pop('bracket')      # rev 6 (4): fed by the kit envelopes only: not loaded = not a gate (said in the 'spring-2 kit:' line)
        return d_
    _own_pass = lambda: dict(own=all(v[0][0] >= OWN_NEED for v in own.values() if v),
                            own_cable=all(d >= (CAB_MOVE_NEED if k in MOVING else OWN_NEED) for v in owncab.values() for k, d in v.items()),
                            own_plug_envelopes=all(d >= OWN_NEED for v in owncap.values() for d in v.values()),
                            coil=all(e.get('coil_L1', 99) >= 3.0 for e in env.values()), bracket=all(e.get('brk_L1', 99) >= 2.0 for e in env.values()),
                            spring2=all(d >= 3.0 for d in RES['spring2_keepout_gap'].values()), pads_ok=bool(pads) and all(v.get('ok') for v in pads.values()), tie_head_clear=bool(tie) and all(v.get('ok') for v in tie.values()),
                            **shr['ok'],
                            hub_over_puck_ge_0p3=all(isinstance(v.get('exact'), float) and (v['exact'] >= 0.3 or 'hub' not in k) and v.get('overlap_mm3', 1.0) < 0.01 for k, v in c2c.items()))
    dump()
    if OWNONLY:                                                    # quick cloud check: no slide-off, screws, neighbour sweeps, renders (so no 'verdict' either)
        RES['own_only'] = True; RES['pass_own_only'] = own_pass(); print('pass_own_only', RES['pass_own_only'], flush=True)
        _ne = {k_: v_ for k_, v_ in RES['pass_own_only'].items() if not isinstance(v_, bool)}; _nf = sorted(k_ for k_, v_ in RES['pass_own_only'].items() if v_ is False); RES['own_only_not_evaluated'] = _ne; RES['own_only_false'] = _nf
        print('pass_own_only summary | False:', _nf, '| NOT EVALUATED (inputs absent, not a pass):', sorted(_ne), flush=True)
        dump(); print('done (OWNONLY=1: slide-off, screws, neighbour sweeps and renders not run)', round(time.time() - t0), 's', flush=True); sys.exit(0)
    # ---- slide-off (LESSONS A10, as soap_forearm.py): each part moved stepwise along its removal direction against the own-link + adjacent bodies, exact volume; > 0.5 mm3 = hook.
    # Bodies: every bare body / plug envelope / cable proxy of links 0..2 at home, the upper-arm covers, and the shoulder parts still fitted at that step of the removal order
    # (hub first: both puck halves present; a puck half: the other half present, hub off; lid last, J1 at 115 deg, everything else fitted). Steps are under the thinnest metal passed.
    sl = {}; SLPOSE = {}
    if SLIDE:
        SL_VOL = 0.05; SLMIN = {}                                      # rev 11 (finding 5): 1 mm steps over the first 60, overlap threshold 0.05 mm3 (was 2 mm / 0.5 mm3)
        STEPS = dict(CV1_hub=[0.5] + [float(v_) for v_ in range(1, 61)] + [float(v_) for v_ in range(62, 121, 2)], CV0_lid=[1.0] + [float(v_) for v_ in range(2, 201, 2)])   # rev 5 (5): <= 2 mm over the whole travel (K-SLIDESTEP1)
        SCRB = {}                                                  # rev 5 (5): installed cover-screw heads (high seat) of the parts still fitted at that step
        for x, z in CVSH: SCRB['scr_CVSH_%g' % x] = ('CV1_hub', cylS(SCREW['CV1_hub']['head_d'], (x, ci0 - HFLOOR, z), (x, ci0 - HFLOOR - SEAT_TOL - SCREW['CV1_hub']['head_h'], z)))
        for nm_, tk in (('CV1_front', 'T02'), ('CV1_rear', 'T01')): SCRB['scr_' + tk] = (nm_, cylS(PK[tk]['sc']['head_d'], (T12[tk][0], T12[tk][1], PK[tk]['seat']), (T12[tk][0], T12[tk][1], PK[tk]['seat'] + SEAT_TOL + PK[tk]['sc']['head_h'])))
        for tk, (x, z) in (CHK.items() if 'CV1_cheek' in PARTS else ()): SCRB['scr_' + tk] = ('CV1_cheek', cylS(SCREW['cheek']['head_d'], (x, co1 + CFLOOR, z), (x, co1 + CFLOOR + SEAT_TOL + SCREW['cheek']['head_h'], z)))
        PRESENT = dict(CV1_hub=('CV1_front', 'CV1_rear', 'CV0_lid', 'CV1_cheek'), CV1_front=('CV1_rear', 'CV0_lid'), CV1_rear=('CV1_front', 'CV0_lid'), CV0_lid=('CV1_front', 'CV1_rear', 'CV1_hub', 'CV1_cheek'), CV1_cheek=('CV1_front', 'CV1_rear', 'CV1_hub', 'CV0_lid'))   # rev 8: the cap comes off at any time, but the base halves only with the cap OFF (their tabs stand in its notches)
        for nm in PARTS:
            dv = REMOVE[nm]; qs = {1: 115.0} if nm == 'CV0_lid' else {}; SLPOSE[nm] = 'J1 115 deg, rest home' if qs else 'home (q1..q6 = 0)'; sl[nm] = {}
            bodies = [(k, posed_one(s_, li, qs) if (qs and li >= 1) else s_) for k, (s_, li, gp) in S.items()
                      if k != nm and li in (0, 1, 2) and (gp != 'cover' or k.startswith('CV2_') or k in PRESENT[nm])]
            bodies += [(k, posed_one(b_, 1, qs) if qs else b_) for k, (own_, b_) in SCRB.items() if own_ in PARTS and own_ in PRESENT[nm]]
            bbs = [(k, b_, b_.BoundingBox()) for k, b_ in bodies]; pv = PARTS[nm][0].val()
            SLMIN[nm] = {}
            for step in STEPS.get(nm, [0.5] + [float(v_) for v_ in range(1, 61)] + [float(v_) for v_ in range(62, 131, 2)]):
                mv = pv.translate(cq.Vector(dv[0] * step, dv[1] * step, dv[2] * step)); bm = mv.BoundingBox()
                for k, b_, bb in bbs:
                    if not bbhit(bm, bb): continue
                    try:
                        ix = mv.intersect(b_); vv = ix.Volume()
                        if vv > SL_VOL: c_ = ix.BoundingBox(); sl[nm].setdefault('%g' % step, {})[k] = (round(vv, 2), 'bbox', [round(v_, 1) for v_ in (c_.xmin, c_.xmax, c_.ymin, c_.ymax, c_.zmin, c_.zmax)])
                    except Exception as e: sl[nm].setdefault('%g' % step, {})[k] = 'failed: %s' % str(e)[:60]
                if step == 0.5 or step % 2 == 0:                   # rev 11: exact distance to the tray lid and its bosses while the part passes over them (need 0.5)
                    for lk_ in ('LT_LID', 'LT_BOSS'):
                        if lk_ in S and nm in L1C and bbhit(bm, S[lk_][0].BoundingBox(), 3.0):
                            try: SLMIN[nm][lk_] = min(SLMIN[nm].get(lk_, 99.0), round(float(dist(mv, S[lk_][0])), 3))
                            except Exception as e: SLMIN[nm][lk_] = -1.0
            print('  slide-off', nm, 'along', dv, SLPOSE[nm], sl[nm], '| min to the tray lid / its bosses during the slide (need 0.5):', SLMIN[nm], round(time.time() - t0), 's', flush=True)
    else: print('  !! slide-off NOT RUN (SLIDE=0): verdict slide_off_solid / slide_off_cables False', flush=True)
    sl_cab = sorted(set((nm, k) for nm, v in sl.items() for st in v.values() for k in st if GP.get(k) == 'cable')); sl_solid = sorted(set((nm, k) for nm, v in sl.items() for st in v.values() for k in st if GP.get(k) != 'cable'))
    RES['slide_off_hooks_solid'] = sl_solid; RES['slide_off_hooks_cables'] = sl_cab        # cables: the part cannot go on / come off with those leads dressed (they are box envelopes: read the volume)
    RES['slide_off_hooks_mm3'] = sl; RES['slide_off_pose'] = SLPOSE; print('slide-off hooks, mm3 by step (need {} for every part)', sl, flush=True); dump()
    SL_LID_OK = bool(SLIDE) and bool(sl) and all(d_ >= 0.5 for v_ in (SLMIN if SLIDE else {}).values() for d_ in v_.values()) and ('LT_LID' not in S or all('LT_LID' in (SLMIN if SLIDE else {}).get(nm_, {}) for nm_ in ('CV1_hub', 'CV1_front', 'CV1_rear') if nm_ in PARTS))
    RES['slide_off_min_to_lid'] = SLMIN if SLIDE else {}; print('slide-off over the tray lid at HOME yaw: min distance per part', RES['slide_off_min_to_lid'], '| need 0.5 | ok', SL_LID_OK, flush=True)
    # ---- cover screws as bodies (as soap_forearm.py rev 8): tip at the LONGEST screw against every own-link body but its own wall (exact; >= 0.5 if the tip stays >= 0.5 inside the wall,
    # else it is in the open behind the wall and needs >= 1.0), engagement at the SHORTEST screw (>= 1.5 D), head under the outer face, free driver length along the axis (d6) at home with
    # the parts fitted at that step of the install order (puck screws: hub off). Head and tip points join the cover clouds for the sweeps.
    scr = {}; SCRP = {nm: [] for nm in PARTS}
    def cylp(p0, ax, r, L, h=0.6):
        p0 = np.array(p0, float); ax = np.array(ax, float); u_ = np.array((0.0, 0.0, 1.0)) if abs(ax[2]) < 0.9 else np.array((1.0, 0.0, 0.0)); u_ = np.cross(ax, u_); u_ /= np.linalg.norm(u_); w_ = np.cross(ax, u_)
        return np.array([p0 + ax * s_ + r * f_ * (math.cos(t_) * u_ + math.sin(t_) * w_) for s_ in np.arange(0.0, L + 1e-6, h) for f_ in (0.0, 0.5, 1.0) for t_ in np.arange(0, 2 * math.pi, 0.5)])
    SCL = []
    if 'CV1_hub' in PARTS: SCL += [('CV1_hub', 'CVSH%d' % (n_ + 1), (x, ci0 - HFLOOR, z), (0.0, -1.0, 0.0), HFLOOR, SCREW['CV1_hub'], YH0, ('CV1_front', 'CV1_rear', 'CV0_lid')) for n_, (x, z) in enumerate(CVSH)]
    for nm_, tk in (('CV1_front', 'T02'), ('CV1_rear', 'T01')):
        if nm_ in PARTS: SCL.append((nm_, tk, (T12[tk][0], T12[tk][1], PK[tk]['seat']), (0.0, 0.0, 1.0), PK[tk]['seat'] - zb1, PK[tk]['sc'], None, ('CV1_front', 'CV1_rear', 'CV0_lid')))
    if 'CV1_cheek' in PARTS: SCL += [('CV1_cheek', tk, (x, co1 + CFLOOR, z), (0.0, 1.0, 0.0), CFLOOR, SCREW['cheek'], YCF, ('CV1_front', 'CV1_rear', 'CV1_hub', 'CV0_lid')) for tk, (x, z) in CHK.items()]
    for nm, key, seatp, ax, sh, sc, yface, present in SCL:
        # rev 5 (2): seat -+SEAT_TOL columns: tip = longest screw on the LOW seat, engagement = shortest screw on the HIGH seat, head top on the HIGH seat
        ax = np.array(ax); seatp = np.array(seatp, float); Ls, Ll = sc['L'] - sc['tol'], sc['L'] + sc['tol']; tip = seatp - ax * (Ll + SEAT_TOL); head = seatp + ax * (sc['head_h'] + SEAT_TOL); past = Ll - (sh - SEAT_TOL) - WALL_T
        e = dict(cover=nm, screw=sc['std'], seat=r2(seatp), axis_out=[float(v_) for v_ in ax], seat_over_wall=round(sh, 2), seat_tol=SEAT_TOL,
                 engagement=[round(min(Ls - sh - SEAT_TOL, WALL_T), 2), round(min(sc['L'] - sh, WALL_T), 2), round(min(Ll - sh + SEAT_TOL, WALL_T), 2)],
                 tip_past_far_face=[round(Ls - sh - SEAT_TOL - WALL_T, 2), round(sc['L'] - sh - WALL_T, 2), round(past, 2)], columns='shortest screw on the high seat / nominal / longest screw on the low seat',
                 tip_class='inside the wall' if past <= -0.5 else 'open behind the wall (or less than 0.5 inside it)')
        try:
            tipb = cylS(sc['d'], tuple(seatp - ax * sh), tuple(tip)); tb = tipb.BoundingBox(); cl, who = 1e9, None
            for kk, (s_, li, gp) in S.items():
                if li != 1 or kk == ('B1o' if nm == 'CV1_cheek' else 'B1') or gp == 'cover' or not bbhit(tb, s_.BoundingBox(), 8.0): continue
                d_ = dist(tipb, s_)
                if 0 <= d_ < cl: cl, who = d_, kk
            need_ = 0.5 if past <= -0.5 else 1.0; e.update(tip_clear=round(cl, 2) if who else '> 8', tip_clear_to=who, tip_need=need_, tip_ok=bool(cl >= need_), engagement_ok=bool(Ls - sh - SEAT_TOL >= ENG_NEED))
            if yface is not None: rec_ = float(abs(yface - head[1])); rim_ok = True      # head top (high seat) under the hub's rear face / the cheek cap's flat face
            else:
                # puck: lowest RIM of the recess. rev 5 (2): measured AT the recess edge (r 3.3): local 0.2 mm samples of the part (not the 0.4 grid cloud, which read T02 0.35 for a
                # true 0.69), r 3.2..3.6, per 10 deg sector the highest point = the rim there; every sector must have skin. For T02 the bevel value is also computed analytically.
                _lb = PARTS[nm][0].val().intersect(cq.Solid.makeBox(12.0, 12.0, 12.0, cq.Vector(seatp[0] - 6.0, seatp[1] - 6.0, seatp[2] - 1.0))); vs_, ts_ = _lb.tessellate(0.02, 0.1); v_ = np.array([(p_.x, p_.y, p_.z) for p_ in vs_]); o_ = [v_]
                for a_, b_, c_ in ts_:
                    A_, B_, C__ = v_[a_], v_[b_], v_[c_]; n_ = min(int(max(np.linalg.norm(A_ - B_), np.linalg.norm(B_ - C__), np.linalg.norm(A_ - C__)) / 0.2) + 1, 80)
                    i_, j_ = np.meshgrid(range(n_ + 1), range(n_ + 1)); m_ = i_ + j_ <= n_; i_, j_ = i_[m_] / n_, j_[m_] / n_; o_.append(A_ + i_[:, None] * (B_ - A_) + j_[:, None] * (C__ - A_))
                C_ = np.vstack(o_); rr_ = np.hypot(C_[:, 0] - seatp[0], C_[:, 1] - seatp[1]); m_ = (rr_ >= PK[key]['rec'] - 0.1) & (rr_ <= PK[key]['rec'] + 0.3) & (C_[:, 2] > seatp[2] + 0.3)   # rev 8: at the d9.6 recess edge (was r 3.2..3.6 at the d6.6 one)
                sec_ = np.floor((np.degrees(np.arctan2(C_[m_][:, 1] - seatp[1], C_[m_][:, 0] - seatp[0])) % 360.0) / 10.0).astype(int); zt_ = [float(C_[m_][sec_ == i_][:, 2].max()) for i_ in range(36) if (sec_ == i_).any()]
                rec_ = float(min(zt_) - head[2]) if zt_ else -9.0; rim_ok = len(zt_) == 36; e.update(rim_sectors_with_skin=len(zt_), rim_sectors=36, rim_lowest_z=round(min(zt_), 3) if zt_ else None)
                if seatp[0] > 0:                                   # front half: the plinth's bevel plane (through XPF / ZPF, 0.6 up per mm towards the axis) under the deck; lowest at the recess edge x + 3.3
                    za_ = max(min(ZS1, ZPF + (XPF - (seatp[0] + PREC)) * 15.0 / 25.0), min(ZS1, PEYE))   # rev 8: the boss stands to PEYE through the bevel; e.update(recess_edge_z_analytic=round(za_, 3), head_top_under_recess_edge_analytic=round(za_ - head[2], 3)); rim_ok = rim_ok and bool(za_ - head[2] >= 0.3)
            e.update(head_top_under_face=round(rec_, 2), head_top_y_or_z_high_seat=round(float(head[1] if yface is not None else head[2]), 2), head_ok=bool(rec_ >= 0.3 and rim_ok)); free = 0.0; blk = {}
            if key == 'T01':                                       # rev 9: locator, no washer: plain head (dw min 4.97) on the d3.4 hole's edge (da 3.6): reported, not gated
                A1_ = math.pi / 4.0 * (4.97 ** 2 - 3.6 ** 2)
                e.update(role='locator', washer='none', bearing_area_min_mm2=round(A1_, 2), bearing_stress_MPa_at_design_torque=round(FPRE / A1_, 1), preload_at_limit_N=round(BEAR_LIM * A1_), bearing_stress_ok=None, floor_ok=None,
                         rule='turn until the head touches, then stop; not counted as a clamp (lead_shadow leaves no room for a washer ring: see header rev 9 (1))')
            _wsh = key != 'T01'
            pf_ = seatp - ax * WT; ro_, ri_ = WASHER['od_min'] / 2.0, WASHER['id_max'] / 2.0; A_ = math.pi * (ro_ ** 2 - ri_ ** 2); pv_ = PARTS[nm][0].val()   # rev 8 (F12): washer annulus on the floor, measured on the solid
            ab_ = cylS(2 * ro_, tuple(pf_ - ax * 0.06), tuple(pf_ - ax * 0.01)).cut(cylS(2 * ri_, tuple(pf_ - ax * 0.4), tuple(pf_ + ax * 0.4))).intersect(pv_).Volume() / 0.05
            pw_ = seatp - ax * sh; af_ = cylS(2 * ro_, tuple(pw_ + ax * 0.03), tuple(pw_ + ax * 0.08)).cut(cylS(2 * ri_, tuple(pw_ - ax * 0.4), tuple(pw_ + ax * 0.4))).intersect(pv_).Volume() / 0.05
            st_ = FPRE / ab_ if ab_ > 0 else 1e9
            if _wsh: e.update(role='clamp', washer='ISO 7089 M4, OD %g..%g, ID max %g' % (WASHER['od_min'], WASHER['od_max'], WASHER['id_max']), floor_under_washer=round(sh - WT, 2), bearing_area_min_mm2=round(ab_, 2), bearing_full_annulus_mm2=round(A_, 2),
                     bearing_stress_MPa_at_design_torque=round(st_, 1), bearing_limit_MPa=BEAR_LIM, preload_N=round(FPRE), bearing_stress_ok=bool(st_ <= BEAR_LIM + 1e-3),
                     floor_solid_at_wall_face_fraction=round(af_ / A_, 3), floor_ok=bool(sh - WT >= 1.0 and af_ / A_ >= 0.98))
            for L_ in (30.0, 40.0, 50.0, 52.0, 55.0, 60.0, 80.0, 120.0):       # longest free d6 driver path from 0.2 over the head (rev 8: 52 / 55 added)
                acc = cylS(6.0, tuple(head + ax * 0.2), tuple(head + ax * L_)); ab = acc.BoundingBox(); hit = {}
                for kk, (s_, li, gp) in S.items():
                    if li not in (0, 1, 2) or (gp == 'cover' and not (kk.startswith('CV2_') or kk in present or kk == nm)) or not bbhit(ab, s_.BoundingBox()): continue
                    v_ = acc.intersect(s_).Volume()
                    if v_ > 0.5: hit[kk] = round(v_, 1)
                if hit: blk = {'at_%g' % L_: hit}; break
                free = L_
            e.update(driver_free_length=free, driver_blocked=blk, tool_ok=bool(free >= TOOL_NEED), tool_need=TOOL_NEED)
        except Exception as ex: e.update(error=str(ex)[:120], tip_ok=False, engagement_ok=False, head_ok=False, tool_ok=False, bearing_stress_ok=False, floor_ok=False)
        scr[key] = e; SCRP[nm].append(cylp(seatp, ax, sc['head_d'] / 2, sc['head_h'] + SEAT_TOL))
        if past > 0: SCRP[nm].append(cylp(seatp - ax * (sh + WALL_T), -ax, sc['d'] / 2, past))
        print('  screw', key, e, flush=True)
    RES['screw_bodies'] = scr; RES['screw'] = SCREW; RES['screw_rule'] = 'seat -+0.2: tip_need 0.5 inside the wall / 1.0 in the open at the longest screw on the low seat; engagement >= %g at the shortest screw on the high seat; head (high seat) >= 0.3 under the face / the recess edge; free d6 driver length >= %g (hub screws from the -y side: the other arm / lift are not in this model)' % (ENG_NEED, TOOL_NEED)
    dump()
    # ---- cover + screw clouds for the sweeps
    for nm in PARTS:
        if SCRP[nm]: X[nm] = (np.vstack([X[nm][0]] + SCRP[nm]), X[nm][1], X[nm][2])
    CV = {nm: (cKDTree(X[nm][0]), li) for nm, (s_, li) in PARTS.items()}
    PROBE = {}                                                     # rev 11 (brief item 8): closing candidates that are NOT built: swept like covers, reported in 'probes', never gated
    if PROBES:
        try:
            PROBE['PROBE_pilaster'] = ybox(-85.3, -84.5, ZS0, 115.0, -76.0, -27.0).union(ybox(-85.3, -72.0, ZS0, 115.0, -76.8, -76.0)).union(ybox(-85.3, -72.0, ZS0, 115.0, -27.0, -26.2)).val()   # skin 3.0 outside the four rising leads (surfaces to x -81.5), on the rear half
            PROBE['PROBE_mouth_flare'] = ycyl(0, Z2, 77.4, YH1, -35.5).cut(ycyl(0, Z2, 76.6, YH1 - 1.0, -34.5)).cut(ybox(-200, 200, 0, Z2, -200, 200)).cut(ybox(-300, HUBCUT[0], 0, 400, -200, 200)).val()   # ring 2.6 outside the shield rim (r 74), from the mouth to past the shield plate
            for pn_, ps_ in PROBE.items():
                X[pn_] = (pts(ps_, 0.8), 1, 'cover'); CV[pn_] = (cKDTree(X[pn_][0]), 1)
                PROBE[pn_] = dict(solid=ps_, own_link_exact=dict(sorted(((k_, round(float(dist(ps_, s_)), 2)) for k_, (s_, li_, gp_) in S.items() if li_ == 1 and gp_ != 'cover' and bbhit(ps_.BoundingBox(), s_.BoundingBox(), 10.0)), key=lambda t_: t_[1])[:8]))
                print('  PROBE', pn_, 'own link (exact, within 10):', PROBE[pn_]['own_link_exact'], flush=True)
        except Exception as e: print('  !! probes failed (reported only):', e, flush=True); PROBE = {}; CV = {k_: v_ for k_, v_ in CV.items() if not k_.startswith('PROBE_')}
    # ---- cables from the s18 model (cable_screen's items / fk: loops + fixed runs in the cover link's frame over the joints between). Need: 1.2 if the cable is fixed to the cover's link
    # ('drum up' on link 1, 'rise' on link 0), else 3.0. Not run = False.
    cabm = {}; cab_ok = dict(run=False, fixed=False, moving=False); FIXN = {1: ('drum up',), 0: ('rise',)}; cs = None; names_all = set(); npose = [0, 0]
    try:
        import io, contextlib
        src = open(os.path.join(HERE, 'cable_screen.py')).read(); src = src[:src.index('def gap(')]
        cs = {'__name__': 'cs', '__file__': os.path.join(HERE, 'cable_screen.py')}
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'cable_screen.py', 'exec'), cs)
        low_f, low_m = [], []; cabm = {nm: {} for nm in CV}; cabx = {nm: {} for nm in CV}
        import itertools
        for n_, L_, dc, xc_, own_ in cs['items']:                   # as cable_screen.cloud_in (same grids, same fk), but pose by pose and with the FULL firmware rule set (fw_ok) for joints 2..6:
            names_all.add(str(n_))                                 # cloud_in only applies V2-FOLDWRIST, so it put the wrist loops beside the puck at q3 -181.5 / q2 0, which V2-FOLD forbids
            for Ls in sorted(set(li for s_, li in PARTS.values())):
                js = [j for j in range(min(L_, Ls) + 1, max(L_, Ls) + 1) if j not in own_]
                if len(js) > 2: continue
                grids = [np.unique(np.r_[0.0, np.linspace(*cs['QR'][j], 9)]) for j in js]
                fixed = str(n_).startswith(FIXN.get(Ls, ())) and L_ == Ls; need_ = CAB_FIX_NEED if fixed else CAB_MOVE_NEED   # rev 11: 3.0 for routed cables fixed to the cover's link too (was 1.2)
                for combo in (itertools.product(*grids) if js else [()]):
                    q = dict(own_); q.update({j: float(v_) for j, v_ in zip(js, combo)})
                    if not cs['allowed'](q): continue
                    _q3 = q.get(3, 0.0); legal = fw_ok(q.get(2, 186.0 if _q3 < -155 else 0.0), _q3, q.get(4, 85.0 if _q3 < -140 else 0.0), q.get(5, 0.0), q.get(6, 0.0));   # rev 11 (K-FEASIBLEQ4): a joint that is NOT in the pose takes a value the firmware allows there, not 0
                    npose[0 if legal else 1] += 1
                    Rc, tc = cs['fk'](L_, q); Rs, ts = cs['fk'](Ls, q); loc = (xc_ @ Rc.T + tc - ts) @ Rs
                    for nm, (tr, li) in CV.items():
                        if li != Ls: continue
                        lo_, hi_ = X[nm][0].min(0) - 30.0, X[nm][0].max(0) + 30.0; m_ = np.all((loc >= lo_) & (loc <= hi_), axis=1)
                        if not m_.any(): continue
                        d_, i_ = tr.query(loc[m_], distance_upper_bound=30.0); j_ = int(np.argmin(d_))
                        if not np.isfinite(d_[j_]): continue
                        gv_ = round(float(d_[j_] - dc / 2), 2); tgt = cabm if legal else cabx
                        if gv_ < tgt[nm].get(str(n_), dict(gap=1e9))['gap']:
                            tgt[nm][str(n_)] = dict(gap=gv_, need=need_, fixed_to_cover_link=bool(fixed), q={int(a_): float(b_) for a_, b_ in q.items()}, cable_pt=r2(loc[m_][j_]), cover_pt=r2(X[nm][0][i_[j_]]))
        for nm in [n_ for n_ in cabm if not n_.startswith('PROBE_')]:
            for n_, e_ in cabm[nm].items():
                if e_['gap'] < e_['need']: (low_f if e_['fixed_to_cover_link'] else low_m).append((nm, n_, e_['gap'], e_['q']))
        RES['cable_model_forbidden_pose_gap'] = {nm: {n_: e_ for n_, e_ in v_.items() if e_['gap'] < e_['need']} for nm, v_ in cabx.items()}; RES['cable_model_poses'] = dict(legal=npose[0], firmware_forbidden_not_gated=npose[1])
        print('cable model: poses', RES['cable_model_poses'], '| under need only in firmware-forbidden poses (reported, NOT gated):', RES['cable_model_forbidden_pose_gap'], flush=True)
        miss = [n_ for n_ in ('loop J1', 'loop J2') if n_ not in names_all]
        if miss: print('  !! cable model has no', miss, '(v2_arm_r14/diag/loops/*.npz not in this checkout?): NOT checked -> cables False', flush=True)
        _norow = [nm for nm in ('CV1_hub', 'CV1_front', 'CV1_rear') if nm in PARTS and not cabm.get(nm)]   # rev 11 (finding 9): an empty row is a pass only with the inputs and the pose count behind it; these three parts ARE beside cables
        cab_ok = dict(run=bool(not miss and npose[0] > 0 and not _norow), fixed=not low_f and not miss, moving=not low_m and not miss, under_need=low_f + low_m, missing_loops=miss, legal_poses=npose[0], parts_without_a_row=_norow, items=len(names_all))
    except Exception as e: cabm = 'not run: %s' % e; print('  !! cable model check NOT RUN:', e, flush=True)
    RES['cable_model_gap'] = cabm; RES['cable_model_ok'] = cab_ok; print('cable model gaps (fixed to the cover link need %g, moving need %g)' % (CAB_FIX_NEED, CAB_MOVE_NEED), {k_: v_ for k_, v_ in cabm.items() if not k_.startswith('PROBE_')} if isinstance(cabm, dict) else cabm, cab_ok, flush=True); dump()
    # rev 11: (a) the tray lid against the yaw loop and the rise leads: NOT gated here (the cable owner declares the lid a cable RESTRAINT); (b) each link-1 part slid off / on past the
    # four rising leads with the cable model's own centre lines and diameters, 0.5 mm steps, exact at the 4 worst steps (finding 5)
    lidcab = {}; lead_sl = {}; LEAD_SL_NEED = 1.0; LEAD_OK = False
    try:
        if cs is None: raise RuntimeError('cable model not loaded')
        if 'LT_LID' in X:
            lt_ = cKDTree(X['LT_LID'][0])
            for n_, L_, dc, xc_, own_ in cs['items']:
                if L_ != 0: continue
                d_ = lt_.query(np.asarray(xc_, float), distance_upper_bound=30.0)[0]
                if np.isfinite(d_).any(): k_ = str(n_).split(' q')[0]; lidcab[k_] = min(lidcab.get(k_, 99.0), round(float(d_.min() - dc / 2), 2))
            for k_, d_ in sorted(lidcab.items()):
                if d_ < CAB_MOVE_NEED: declare('tray lid | %s (cloud, reads up to 0.4 low)' % k_, d_, CAB_MOVE_NEED, 'not gated', 'owner: arm session 12-16: the lid is a cable RESTRAINT (guide face of the tray; its rule is no interference, 0.75 to the top lead by design). The 3 mm rule stays between cables and the turning covers')
        for nm in [n_ for n_ in ('CV1_rear', 'CV1_front', 'CV1_hub') if n_ in PARTS]:
            dv = np.array(REMOVE[nm], float); pv = PARTS[nm][0].val(); C_ = CL[nm]; lead_sl[nm] = {}
            for n_, L_, dc, xc_, own_ in cs['items']:
                if L_ != 1 or not str(n_).startswith('drum up'): continue
                xc_ = np.asarray(xc_, float); todo = []
                for step in np.arange(0.0, 60.01, 0.5):
                    Q = xc_ - dv * step; m_ = np.all((Q >= C_.min(0) - 8.0) & (Q <= C_.max(0) + 8.0), axis=1)
                    if not m_.any(): continue
                    d_, i_ = TRF[nm].query(Q[m_], distance_upper_bound=8.0); j_ = int(np.argmin(d_))
                    if np.isfinite(d_[j_]): todo.append((float(d_[j_] - dc / 2), float(step), Q[m_][j_] + dv * step))
                todo.sort(key=lambda t_: t_[0]); ex_ = []
                for g_, step, p_ in todo[:4]:
                    mv = pv.translate(cq.Vector(*[float(c_) for c_ in dv * step])); nr_ = xc_[np.linalg.norm(xc_ - p_, axis=1) <= 6.0]
                    e_ = min(float(dist(mv, cq.Vertex.makeVertex(float(a_), float(b_), float(c_)))) for a_, b_, c_ in nr_) - dc / 2; ex_.append(dict(travel=step, cloud=round(g_, 2), exact=round(e_, 3), centre_points=len(nr_)))
                lead_sl[nm][str(n_)] = dict(d=dc, exact_min=min(e_['exact'] for e_ in ex_) if ex_ else 99.0, rows=ex_, steps=121)
                print('  slide past leads', nm, 'along', list(dv), '|', n_, 'd', dc, '| exact min', lead_sl[nm][str(n_)]['exact_min'], '| need', LEAD_SL_NEED, '|', ex_, flush=True)
                if lead_sl[nm][str(n_)]['exact_min'] < CAB_MOVE_NEED: declare('slide past leads %s | %s' % (nm, n_), lead_sl[nm][str(n_)]['exact_min'], CAB_MOVE_NEED, LEAD_SL_NEED, 'install / removal transit only, not a running clearance: the builder holds the two upper leads inboard while the half passes (out/COVER_INSTALL.md S1); the cut cannot grow (T01 seat wall 0.90, need 0.84)')
        LEAD_OK = bool(lead_sl) and all(len(v_) == 4 for v_ in lead_sl.values()) and all(e_['exact_min'] >= LEAD_SL_NEED for v_ in lead_sl.values() for e_ in v_.values())
    except Exception as e: print('  !! lid-cable rows / slide past leads NOT RUN (gate slide_past_leads_ge_1p0 False):', e, flush=True)
    RES['lid_to_cables_not_gated'] = lidcab; RES['slide_past_leads'] = dict(need=LEAD_SL_NEED, rows=lead_sl, ok=LEAD_OK, rule='every one of the 4 rising leads against each link-1 part over 60 mm of its removal travel in 0.5 steps')
    print('slide past the four rising leads (true diameters; need %g): ok %s | tray lid to its cables (declared, not gated): %s' % (LEAD_SL_NEED, LEAD_OK, lidcab), flush=True); dump()
    # ---- neighbour sweeps. NBB: rows further than this are not recorded (only rows under 12 are reported, 2.0 / 3.0 gated)
    NBB = 16.0; Q1S = tuple(float(v_) for v_ in np.arange(-170.0, 170.1, 20.0)) if L0C else (-170.0, -120.0, -60.0, 0.0, 60.0, 120.0, 170.0)   # link-0 covers are tried at every q1 of Q1S (20 deg with the lid)
    RZ = {a: rz(a) for a in Q1S}
    nb = {}; need = {}; bare = []
    def rec(nm, cls, k, d, q, mb):
        key = (nm, cls, k)
        if d < nb.get(key, (1e9,))[0]: nb[key] = (cap(d), {a: float(b) for a, b in q.items()}, cap(mb))
        if cls.endswith('margin') and d < 2.0 and not nm.startswith('PROBE_'): need[nm] = max(need.get(nm, 0.0), cap(mb))
    def pose_gaps(q, links, tag, classify):
        """q without joint 1. Link-1 frame = world at q1 0; link-0 frame = that turned by q1 (covers on link 0 are tried at every q1 of Q1S)."""
        mb1 = 99.0; mb0 = {a: 99.0 for a in Q1S}; loc1 = []; loc0 = []; xf = {}
        for k, (Y, lk, gp) in X.items():
            if lk not in links: continue
            if lk not in xf: xf[lk] = xform(lk, q)
            R_, o = xf[lk]; Y1 = Y @ R_.T + o
            m = (np.abs(Y1[:, 0]) < 135) & (np.abs(Y1[:, 1]) < 135) & (Y1[:, 2] > 15) & (Y1[:, 2] < 270)
            if m.any():
                Z1 = Y1[m]
                if classify and gp != 'cover': mb1 = min(mb1, float(BT[1].query(Z1, distance_upper_bound=30)[0].min()))
                loc1 += [(nm, k, float(tr.query(Z1, distance_upper_bound=NBB)[0].min())) for nm, (tr, li) in CV.items() if li == 1]
            m = (Y1[:, 2] < 80) & (np.hypot(Y1[:, 0], Y1[:, 1]) < 185)
            if m.any() and (L0C or classify):
                for a in Q1S:
                    Z0 = Y1[m] @ RZ[a].T
                    if classify and gp != 'cover': mb0[a] = min(mb0[a], float(BT[0].query(Z0, distance_upper_bound=30)[0].min()))
                    loc0 += [(nm, k, float(tr.query(Z0, distance_upper_bound=NBB)[0].min()), a) for nm, (tr, li) in CV.items() if li == 0]
        cls_of = lambda mb: tag if not classify else tag + ('_hit' if mb < 1.0 else '_margin' if mb < FOLD_MARGIN else '_free')
        m1 = min(mb1, max(mb0.values()))                            # link-1 covers: the pose counts at the q1 that suits it best
        for nm, k, d in loc1: rec(nm, cls_of(m1), k, d, q, m1)
        for nm, k, d, a in loc0: rec(nm, cls_of(min(mb1, mb0[a])), k, d, {1: a, **q}, min(mb1, mb0[a]))
        if classify and min(mb1, min(mb0.values())) < 30: bare.append(dict(q={a: float(b) for a, b in q.items()}, bare_to_link1=cap(mb1), bare_to_link0_best_q1=cap(max(mb0.values())), bare_to_link0_worst_q1=cap(min(mb0.values()))))
    # q1: link 1 against link 0 (incl. the puck against the lid). A turn about z keeps z and the radius: bodies are cut to the cover's z / r band + NBB first
    def zr_band(C): r_ = np.hypot(C[:, 0], C[:, 1]); return float(C[:, 2].min()), float(C[:, 2].max()), float(r_.min()), float(r_.max())
    def zr_cut(Y, b):
        r_ = np.hypot(Y[:, 0], Y[:, 1]); return Y[(Y[:, 2] > b[0] - NBB) & (Y[:, 2] < b[1] + NBB) & (r_ > b[2] - NBB) & (r_ < b[3] + NBB)]
    ZRB = {nm: zr_band(X[nm][0]) for nm in CV}; PRE = {}
    for k, (Y, lk, gp) in X.items():
        for nm, (tr, li) in CV.items():
            if k == nm or lk > 1 or lk == li: continue
            Yc = zr_cut(Y, ZRB[nm])
            if len(Yc): PRE[(k, nm)] = Yc
    for q1 in np.arange(-170.0, 170.1, 5.0):
        Rq = rz(q1)
        for (k, nm), Yc in PRE.items():
            tr, li = CV[nm]; Z = Yc @ Rq.T if li == 0 else Yc @ Rq     # link-1 points seen from link 0 / link-0 points seen from link 1
            rec(nm, 'q1', k, float(tr.query(Z, distance_upper_bound=NBB)[0].min()), {1: float(q1)}, 99.0)
    print('q1 sweep', round(time.time() - t0), 's', flush=True)
    for q2 in np.arange(-10.0, 186.1, 2.0): pose_gaps({2: float(q2)}, (2,), 'q2', False)
    print('q2 sweep', round(time.time() - t0), 's', flush=True)
    # old fold grid (rev 2, kept): q2 x q3 x q4 at q5 = q6 = 0, full density
    for q3 in (5.0, -30.0, -60.0, -90.0, -105.0, -120.0, -140.0, -150.0, -155.0, -165.0, -175.0, -181.5):
        for q4 in ((85.0, 30.0) if q3 < -140 else (85.0, 0.0, -88.0)):
            for q2 in np.r_[np.arange(-10.0, 186.1, 4.0), 120.0, 130.0, 186.0]:
                if fw_ok(float(q2), q3, q4): pose_gaps({2: float(q2), 3: q3, 4: q4}, (3, 4, 5, 6), 'fold', True)
        print('fold sweep q3', q3, round(time.time() - t0), 's', flush=True)
    # fine fold screen (rev 3, M4): every joint the firmware leaves free on a <= 20 deg grid, on 5 mm voxel clouds (covering radius 4.33: true gap >= coarse - 4.4) with the numpy FK;
    # every pose with a coarse gap under 2.0 + 4.4 is then run through pose_gaps at full density (same classes as above). Poses pruned by the wrist's reach from J4.
    fine = dict(run=False, complete=False)
    if FINE:
        try:
            tf = time.time(); _qt = {2: 37.0, 3: -91.0, 4: 23.0, 5: -17.0, 6: 51.0}
            FK_OK = all(np.allclose(fkR(l_, _qt)[0], xform(l_, _qt)[0], atol=1e-6) and np.allclose(fkR(l_, _qt)[1], xform(l_, _qt)[1], atol=1e-4) for l_ in (2, 3, 4, 5, 6)); XF = fkR if FK_OK else xform
            if not FK_OK: print('  !! numpy FK does not match posed_one: the fine screen uses the slow CAD transform', flush=True)
            SLK = 4.4; CB = 2.0 + SLK + 0.1; vox = lambda Y: np.unique(np.round(Y / 5.0), axis=0) * 5.0
            VL = {l_: vox(np.vstack([Y for k, (Y, lk, gp) in X.items() if lk == l_])) for l_ in (3, 4, 5, 6)}
            TC1 = cKDTree(np.vstack([X[nm][0] for nm in L1C])); TC0 = cKDTree(np.vstack([X[nm][0] for nm in L0C])) if L0C else None
            Q1F = tuple(float(v_) for v_ in np.arange(-170.0, 170.1, 20.0)); RZF = {a: rz(a) for a in Q1F}
            ALLC = np.vstack([X[nm][0] for nm in PARTS]); CC = np.array((0.0, 0.0, float((ALLC[:, 2].min() + ALLC[:, 2].max()) / 2))); RC_ = float(np.linalg.norm(ALLC - CC, axis=1).max())   # centre on the J1 axis: holds at any q1
            p4 = np.array(AX[4][0], float); RW = 0.0
            for q4 in (-88.0, 0.0, 85.0):
                for q5 in (-90.0, 0.0, 90.0):
                    for q6 in (-135.0, -45.0, 45.0, 135.0):
                        for l_ in (4, 5, 6): R_, o = XF(l_, {4: q4, 5: q5, 6: q6}); RW = max(RW, float(np.linalg.norm(VL[l_] @ R_.T + o - p4, axis=1).max()))
            RW += 10.0
            def cgap(l_, q):
                R_, o = XF(l_, q); Z = VL[l_] @ R_.T + o; d_ = float(TC1.query(Z, distance_upper_bound=CB)[0].min())
                if TC0 is not None:
                    m_ = Z[:, 2] < LID_Z + CB
                    if m_.any():
                        for a in Q1F: d_ = min(d_, float(TC0.query(Z[m_] @ RZF[a].T, distance_upper_bound=CB)[0].min()))
                return d_
            Q3F = (5.0, -10.0, -30.0, -50.0, -70.0, -90.0, -105.0, -120.0, -140.0, -150.0, -155.0, -165.0, -175.0, -181.5); Q2F = [float(v_) for v_ in np.r_[np.arange(-10.0, 186.1, 4.0), 120.0, 130.0, 186.0]]
            Q4F = (-88.0, -70.0, -50.0, -30.0, -10.0, 0.0, 10.0, 30.0, 50.0, 70.0, 85.0); Q5F = (-90.0, -70.0, -60.0, -40.0, -20.0, 0.0, 20.0, 40.0, 60.0, 70.0, 90.0); Q6F = tuple(float(v_) for v_ in np.arange(-135.0, 135.1, 18.0))
            cand = {}; npose = 0; nwrist = 0; over = False
            def note(key, d_):
                if d_ < CB and d_ < cand.get(key, 1e9): cand[key] = d_
            for q3 in Q3F:
                for q2 in Q2F:
                    if (q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130): continue
                    q4d = 85.0 if q3 < -140 else 0.0; npose += 1; note((q2, q3, q4d, 0.0, 0.0), cgap(3, {2: q2, 3: q3}))
                    R_, o = XF(3, {2: q2, 3: q3})
                    if float(np.linalg.norm(R_ @ p4 + o - CC)) > RW + RC_ + CB: continue      # the wrist cannot reach any cover from here
                    nwrist += 1
                    for q4 in Q4F:
                        if not fw_ok(q2, q3, q4): continue
                        note((q2, q3, q4, 0.0, 0.0), cgap(4, {2: q2, 3: q3, 4: q4}))
                        for q5 in Q5F:
                            if not fw_ok(q2, q3, q4, q5): continue
                            note((q2, q3, q4, q5, 0.0), cgap(5, {2: q2, 3: q3, 4: q4, 5: q5}))
                            for q6 in Q6F:
                                if fw_ok(q2, q3, q4, q5, q6): note((q2, q3, q4, q5, q6), cgap(6, {2: q2, 3: q3, 4: q4, 5: q5, 6: q6}))
                    if time.time() - tf > FINE_BUDGET_S: over = True; break
                if over: break
            todo = sorted(cand.items(), key=lambda t: t[1]); nref = 0
            for (q2, q3, q4, q5, q6), d_ in todo[:FOLD_REFINE]:
                pose_gaps({2: q2, 3: q3, 4: q4, 5: q5, 6: q6}, (3, 4, 5, 6), 'fold', True); nref += 1
            fine = dict(run=True, complete=bool(not over and len(todo) <= FOLD_REFINE), fk_numpy=bool(FK_OK), q2_q3_poses=npose, with_wrist_in_reach=nwrist, wrist_reach_from_J4=round(RW, 1), candidates_under=round(CB, 2), candidates=len(todo),
                        refined_full_density=nref, budget_hit=bool(over), worst_coarse=[(list(k), round(v_, 2)) for k, v_ in todo[:12]], seconds=round(time.time() - tf),
                        grids=dict(q2='-10..186 step 4', q3=list(Q3F), q4=list(Q4F), q5=list(Q5F), q6=list(Q6F), q1_for_link0_covers=list(Q1F)))
        except Exception as e: fine = dict(run=False, complete=False, error=str(e)[:200]); print('  !! fine fold screen failed:', e, flush=True)
    else: print('  !! fine fold screen NOT RUN (FINE=0): verdict fold_fine_complete False', flush=True)
    RES['fold_fine_screen'] = fine; print('fine fold screen', fine, round(time.time() - t0), 's', flush=True)
    rows_all = [dict(cover=k[0], sweep=k[1], part=k[2], gap=v[0], q=v[1], bare_gap=v[2], need=CAB_MOVE_NEED if GP.get(k[2]) == 'cable' else 2.0, group=GP.get(k[2])) for k, v in sorted(nb.items(), key=lambda t: t[1][0])]
    rows = [r for r in rows_all if not r['cover'].startswith('PROBE_')]; RES['probes'] = {pn_: dict(own_link_exact=PROBE[pn_]['own_link_exact'], sweep_rows=[r for r in rows_all if r['cover'] == pn_][:10], cables=(cabm.get(pn_) if isinstance(cabm, dict) else None)) for pn_ in PROBE}
    RES['neighbour_min_gap'] = [r for r in rows if r['gap'] < 12.0][:160]
    RES['margin_needed'] = need                                    # largest bare gap among 'margin' poses in which that cover has < 2 mm: the planner has to keep more than this
    lim = {}                                                       # bare fold limit per (q3, q4): smallest swept q2 from which the bare arm stays >= 1.0 / >= FOLD_MARGIN off link 1
    for b_ in bare:
        q = b_['q']; key = '%g/%g' % (q[3], q[4]); e = lim.setdefault(key, dict(q2_hit_max=None, q2_margin_max=None))
        if b_['bare_to_link1'] < 1.0: e['q2_hit_max'] = max(q[2], e['q2_hit_max'] if e['q2_hit_max'] is not None else -99)
        if b_['bare_to_link1'] < FOLD_MARGIN: e['q2_margin_max'] = max(q[2], e['q2_margin_max'] if e['q2_margin_max'] is not None else -99)
    RES['bare_fold_limit_q3_q4'] = lim; RES['bare_gap_rows'] = sorted(bare, key=lambda b_: b_['bare_to_link1'])[:80]
    # exact OCC distance for the worst rows that count (LESSONS K24 / K32: a point cloud only finds the pose); the exact value replaces the cloud value in the gate
    ex = []; EXV = {}
    for r in [r for r in rows if not r['sweep'].endswith('_hit')][:20]:
        try:
            q = {int(a): b for a, b in r['q'].items()}; a_ = posed_one(S[r['cover']][0], S[r['cover']][1], q); b_ = posed_one(S[r['part']][0], S[r['part']][1], q)
            ex.append(dict(r, exact=round(dist(a_, b_), 3), common_mm3=round(a_.intersect(b_).Volume(), 2))); EXV[(r['cover'], r['sweep'], r['part'])] = ex[-1]['exact'] if ex[-1]['common_mm3'] < 0.01 else 0.0
        except Exception as e: ex.append(dict(r, exact='failed: %s' % e))
        print('  exact', ex[-1], flush=True)
    RES['exact'] = ex
    def nbval(k, v): return EXV[k] if isinstance(EXV.get(k), float) else v[0]
    def ok(sel, grp):                                              # every row of these sweep classes and part groups keeps its need (cables 3.0, everything else 2.0)
        return all(nbval(k, v) >= (CAB_MOVE_NEED if GP.get(k[2]) == 'cable' else 2.0) for k, v in nb.items() if sel(k[1]) and grp(GP.get(k[2])) and not k[0].startswith('PROBE_'))
    solid = lambda gp_: gp_ in ('metal', 'cover'); allg = lambda gp_: True
    V = dict(own_pass())
    V.update(one_solid=all(p_['solids'] == 1 and p_['valid'] for p_ in RES['parts'].values()), fillets_ok=not FILLET_FAIL,
             inputs_complete=not MISSING and not STALE, slide_off_solid=bool(SLIDE) and bool(sl) and not sl_solid, slide_off_cables=bool(SLIDE) and bool(sl) and not sl_cab, slide_over_tray_lid_ge_0p5=SL_LID_OK, slide_past_leads_ge_1p0=LEAD_OK, tray_lid_loaded=bool('LT_LID' in S and 'LT_BOSS' in S),
             screws_tip_ok=bool(scr) and all(v.get('tip_ok') for v in scr.values()), screws_engagement_ok=bool(scr) and all(v.get('engagement_ok') for v in scr.values()),
             screws_heads_recessed=bool(scr) and all(v.get('head_ok') for v in scr.values()), screws_bearing_stress_le_limit=bool(scr) and all(v.get('role') == 'locator' or v.get('bearing_stress_ok') for v in scr.values()), screws_floor_supported=bool(scr) and all(v.get('role') == 'locator' or v.get('floor_ok') for v in scr.values()), screws_tool_access=bool(scr) and all(v.get('tool_ok') for v in scr.values()),
             cables_model_run=bool(cab_ok.get('run')), cables_fixed_ge_3=bool(cab_ok.get('fixed')), cables_moving_ge_3=bool(cab_ok.get('moving')),
             neighbours_q1_q2=ok(lambda c: c in ('q1', 'q2'), solid), neighbours_fold_free=ok(lambda c: c == 'fold_free', solid), neighbours_fold_margin=ok(lambda c: c == 'fold_margin', solid),
             cable_proxies_ge_3=ok(lambda c: not c.endswith('_hit'), lambda gp_: gp_ == 'cable'), plug_envelopes_neighbours_ge_2=ok(lambda c: not c.endswith('_hit'), lambda gp_: gp_ == 'capenv'),
             margin_needed_empty=not need, fold_fine_complete=bool(fine.get('complete')), lid_not_built=not LID)
    V['not_evaluated'] = sorted(k for k, v in V.items() if isinstance(v, str))                                   # rev 10: a gate whose inputs are absent is a string, not False; it still blocks all_true
    V['not_true'] = sorted(k for k, v in V.items() if isinstance(v, bool) and not v); V['all_true'] = not V['not_true'] and not V['not_evaluated']
    RES['verdict'] = V; RES['pass'] = {k: v for k, v in V.items() if isinstance(v, bool)}
    RES['verdict_notes'] = dict(lid_not_built='True = default build. LID=1 makes it False: the lid is an open item (no bosses on the tray, 1.4 to the moving J1 loop)',
                                inputs_complete='False while any neighbour STEP / kit file is missing or stale: see inputs, inputs_missing, inputs_stale', all_true='summary: every boolean above True; says nothing about the open_items')
    for k in ('margin_needed', 'bare_fold_limit_q3_q4'): print(k, RES[k], flush=True)
    for r in RES['neighbour_min_gap'][:30]: print(' ', r, flush=True)
    # rev 10: the yaw sweep of every shoulder part against the tray, one line per part: cloud minimum over q1 -170 .. 170 (the joint's range is -90 .. 155) and the exact distance at that q1
    trayq = {}
    for (nm_, cls_, k_), v_ in sorted(nb.items()):
        if k_ != 'LT_L' or cls_ != 'q1': continue
        e_ = dict(cloud_min=v_[0], q1=v_[1].get(1), need=2.0)
        try: e_['exact_at_that_q1'] = round(dist(posed_one(S[nm_][0], 1, {1: v_[1].get(1)}), S['LT_L'][0]), 3)
        except Exception as e: e_['exact_at_that_q1'] = 'failed: %s' % str(e)[:60]
        trayq[nm_] = e_; print('  TRAY q1 sweep', nm_, e_, flush=True)
    for nm_ in PARTS:
        if PARTS[nm_][1] == 1 and nm_ not in trayq: print('  TRAY q1 sweep', nm_, 'no row: more than %g from the tray at every q1' % NBB, flush=True)
    RES['tray_q1_sweep'] = dict(tray=INPUTS.get('LT_L'), rows=trayq, skirt_bottom_z=ZS0, base_radius=RP)
    for pn_, e_ in RES.get('probes', {}).items():                  # rev 11: what each NOT-built closing candidate would meet (decides brief item 8 b / the shield crescent)
        print('  PROBE result', pn_, '| own link', e_['own_link_exact'], flush=True)
        for r in e_['sweep_rows']: print('  PROBE row', pn_, r['sweep'], r['part'], 'gap', r['gap'], 'need', r['need'], 'q', r['q'], flush=True)
        for k_, c_ in (e_['cables'] or {}).items(): print('  PROBE cable', pn_, k_, 'gap', c_['gap'], 'need', c_['need'], 'q', c_['q'], flush=True)
    RES['declared_exceptions'] = DECL; print('DECLARED EXCEPTIONS: %d (each printed above with its reason; none of them is a pass of the rule it names)' % len(DECL), flush=True)
    print('VERDICT', V, flush=True); print('all_true', V['all_true'], '| not True now:', V['not_true'], '| not evaluated:', V['not_evaluated'], '| open items:', len(RES['open_items']), flush=True)
    dump()

# ------------------------------------------------ renders
if RENDER:
    try:
        sys.path.insert(0, CQW); from cqw import render as R
    except Exception as e: print('renders skipped: cqw not importable from', CQW, e, flush=True); R = None
if RENDER and R is not None:
    COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.55, 0.57, 0.6), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72),
               bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24))
    W = (0.95, 0.95, 0.93); LTC = (0.9, 0.45, 0.15)
    EXTRA = []                                                     # the tray (+ with LID=1 the bosses asked of it)
    _ltp = lt_path()
    if os.path.exists(_ltp):
        s_ = imp(_ltp); _lidp = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'out', 'lt_lid', 'LTLID_L.step'))
        if os.path.exists(_lidp): EXTRA.append((imp(_lidp), 0, (0.93, 0.93, 0.9)))
        EXTRA.append((s_.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 102.0) if s_.BoundingBox().xmax > 110.0 else s_, 0, LTC))
    if ltb is not None: EXTRA.append((ltb.val(), 0, (0.9, 0.2, 0.2)))
    def scene(q, hide=()):
        it = []
        def add(s, col):
            Pp, Tt, _ = R._tris(s, 0.3); it.append((Pp, Tt, np.tile(col, (len(Tt), 1)), []))
        for k, (s_, li, kind) in P.items():
            if k == 'GRIP' or kind == 'capenv' or k.startswith('h_CVsk'): continue
            add(posed_one(s_, li, q), COL.get(kind, (0.6, 0.6, 0.6)))
        add(posed_one(GRIP_REAL, 6, q), COL['proxy'])
        for s_, li, col in EXTRA: add(posed_one(s_, li, q), col)
        for nm, (s_, li) in PARTS.items():
            if nm not in hide: add(posed_one(s_.val(), li, q), W)
        return R._vtk_scene(it, (1500, 1050))
    def shot(vt, dvec, path, f, sc):
        vtk_, ren, w = vt; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.array(f, float); d = np.asarray(dvec, float); d /= np.linalg.norm(d)
        cam.SetFocalPoint(*f); cam.SetPosition(*(f + 3000 * d)); cam.SetViewUp(0, 0, 1); cam.SetParallelScale(sc); ren.ResetCameraClippingRange()
        light = vtk_.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(0.3, 0.6, 1); ren.RemoveAllLights(); ren.AddLight(light)
        w.Render(); f_ = vtk_.vtkWindowToImageFilter(); f_.SetInput(w); f_.ReadFrontBufferOff(); f_.Update()
        wr = vtk_.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f_.GetOutputPort()); wr.Write(); print('wrote', path, flush=True)
    for f_old in ('CV01_fold_q2_56_side.png',):                    # rev 2 rendered q2 56 / q3 -181.5, a pose the firmware forbids (V2-FOLD): removed so it is not read as 'clears'
        if os.path.exists(os.path.join(OUT, f_old)): os.remove(os.path.join(OUT, f_old)); print('removed', f_old, '(firmware-forbidden pose)', flush=True)
    vt = scene({})
    for vn, d in (('iso_front', (1, -1.3, 0.8)), ('iso_out', (0.9, 1.3, 0.7)), ('iso_back', (-1, -1.2, 0.8)), ('side', (0.001, -1, 0.001)), ('front', (1, 0.001, 0.15)), ('top', (0.001, 0.001, 1))):
        shot(vt, d, os.path.join(OUT, f'CV01_home_{vn}.png'), (20, -20, 140) if vn != 'top' else (0, -10, 60), 190)
    shot(vt, (-0.6, -1, 0.5), os.path.join(OUT, 'CV01_hold_notch.png'), (-60, -70, 95), 80)                    # the open HOLD notch + the T01 boss beside it
    shot(vt, (0.7, -1, 0.5), os.path.join(OUT, 'CV01_plinth_front.png'), (60, -70, 80), 80)                    # the plinth corner flush with the hub side, closed end
    shot(vt, (-0.5, -1, 0.9), os.path.join(OUT, 'CV01_base_top.png'), (-60, -60, 45), 150)
    shot(scene({}, hide=('CV1_front',)), (1, -0.4, 0.9), os.path.join(OUT, 'CV01_seam.png'), (0, -20, 80), 110)   # rear half alone: its tongue at x 0
    shot(scene({}, hide=('CV1_hub',)), (-0.3, -1, 0.6), os.path.join(OUT, 'CV01_puck_without_hub.png'), (0, -40, 90), 120)   # install step: puck halves on, hub off
    shot(scene({2: 60}), (1, -1.3, 0.8), os.path.join(OUT, 'CV01_q2_60_iso.png'), (20, -20, 170), 240)
    shot(vt, (1, -0.25, 0.12), os.path.join(OUT, 'CV01_hub_front_junction.png'), (72, -62, 80), 28)                # rev 6 (5): the hub's +x wall over CV1_front's plinth bevel, close
    if 'CV1_hub' in PARTS:                                         # rev 6 (5): the hub ALONE (white, nothing else), seen from the mouth side into the shell: bosses, locating rib + pad, apron, lowered +x wall
        Pp, Tt, _ = R._tris(PARTS['CV1_hub'][0].val(), 0.2); vh = R._vtk_scene([(Pp, Tt, np.tile(W, (len(Tt), 1)), [])], (1500, 1050))
        shot(vh, (0.35, 1.0, 0.25), os.path.join(OUT, 'CV1_hub_inside_a.png'), (0, -70, 150), 95); shot(vh, (-0.3, 1.0, -0.45), os.path.join(OUT, 'CV1_hub_inside_b.png'), (0, -75, 190), 55)
    if 'CV1_cheek' in PARTS:                                       # rev 7: the cheek cap alone from inside (bosses, rim, round boss cavity) and on the arm
        Pp, Tt, _ = R._tris(PARTS['CV1_cheek'][0].val(), 0.2); vc = R._vtk_scene([(Pp, Tt, np.tile(W, (len(Tt), 1)), [])], (1500, 1050))
        shot(vc, (0.4, -1.0, 0.35), os.path.join(OUT, 'CV1_cheek_inside.png'), (0, 40, 150), 80); shot(vt, (0.6, 1.0, 0.45), os.path.join(OUT, 'CV01_cheek_iso.png'), (0, 40, 150), 110)
    if 'CV1_cheek' in PARTS:                                       # rev 7: whole shoulder from 6 sides with and without the cap; q2 travel ends with the cap
        try:
            vw = scene({}, hide=('CV1_cheek',))
            for vn, d in (('px', (1, 0.001, 0.001)), ('mx', (-1, 0.001, 0.001)), ('py', (0.001, 1, 0.001)), ('my', (0.001, -1, 0.001)), ('pz', (0.001, 0.001, 1)), ('mz', (0.001, 0.001, -1))):
                shot(vt, d, os.path.join(OUT, 'SH6_cap_%s.png' % vn), (0, -20, 140), 170); shot(vw, d, os.path.join(OUT, 'SH6_nocap_%s.png' % vn), (0, -20, 140), 170)
            for q2_ in (-10.0, 186.0):
                ve = scene({2: q2_}); shot(ve, (0.5, 1.0, 0.4), os.path.join(OUT, 'CV01_cheek_q2_%g.png' % q2_), (0, 30, 150), 150); shot(ve, (0.001, 1, 0.001), os.path.join(OUT, 'CV01_cheek_q2_%g_side.png' % q2_), (0, 30, 150), 150)
        except Exception as e: print('SH6 / q2-end renders skipped:', repr(e), flush=True)
    def scene_all(q):                                              # rev 7: the whole arm with EVERY cover: this script's parts + the neighbour cover STEPs that were read (light grey)
        it = []
        def add(s, col):
            Pp, Tt, _ = R._tris(s, 0.3); it.append((Pp, Tt, np.tile(col, (len(Tt), 1)), []))
        for k, (s_, li, kind) in P.items():
            if k == 'GRIP' or kind == 'capenv' or k.startswith('h_CVsk'): continue
            add(posed_one(s_, li, q), COL.get(kind, (0.6, 0.6, 0.6)))
        add(posed_one(GRIP_REAL, 6, q), COL['proxy'])
        for s_, li, col in EXTRA: add(posed_one(s_, li, q), col)
        for nm, (s_, li) in PARTS.items(): add(posed_one(s_.val(), li, q), W)
        if CHECK:
            for k, (s_, li, gp) in S.items():
                if gp == 'cover' and k not in PARTS: add(posed_one(s_, li, q), (0.8, 0.8, 0.82))
        return R._vtk_scene(it, (1500, 1050))
    try:
        va = scene_all({})
        for vn, d in (('px', (1, 0.001, 0.001)), ('mx', (-1, 0.001, 0.001)), ('py', (0.001, 1, 0.001)), ('my', (0.001, -1, 0.001)), ('pz', (0.001, 0.001, 1)), ('mz', (0.001, 0.001, -1))):
            shot(va, d, os.path.join(OUT, 'ARM6_%s.png' % vn), (260, 0, 190), 330)
    except Exception as e: print('ARM6 renders skipped:', repr(e), flush=True)
    print('render colour map (K-RENDERCOLOR1): the covers of this script white; ARM6_* (whole arm from +x -x +y -y +z -z): neighbour covers light grey (0.8, 0.8, 0.82); covers white (0.95, 0.95, 0.93); CV1_hub_inside_a / _b: the hub ALONE, no arm; CV01_hub_front_junction: all parts on the arm, close-up', flush=True)
    shot(scene({2: 130, 3: -181.5, 4: 85}), (0.001, -1, 0.001), os.path.join(OUT, 'CV01_fold_q2_130_side.png'), (0, 0, 200), 220)   # the lowest q2 the firmware allows at full fold (V2-FOLD)
    shot(scene({2: 186, 3: -181.5, 4: 85}), (1, -1.3, 0.8), os.path.join(OUT, 'CV01_park_iso.png'), (-60, 0, 190), 300)
print('done', round(time.time() - t0), 's')
