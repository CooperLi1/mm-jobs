"""Soap-bar UPPER-ARM cover CV2 (link 2), rev 14 (2026-12-17 night; user: SIMPLER covers; Astra's review of job 66 = rev 13 built, review/covers_1216_night/astra_66.md).
NOT RUN when written (py_compile + hand arithmetic; no CAD kernel on the Mac). Rev 13 text follows and holds where rev 14 is silent.
Rev 14 = material REMOVED and checks corrected; no new feature. (R5, the tongue relief, is OFF by default: see R5.) Each item has a switch that gives rev 13 back:
  R1 Fork trim plane YFK -38.2 -> -37.7 (0.3 inside the bar wall's outer face y -38; front lip not built). YFK_IN=-0.2 restores. Hand: sheet inner face y -41.0, moved
     1.16 towards the bar = -39.84; cut face -37.7: 2.14 (rev 13: -38.2 -> 1.64, job 66). Astra tested the cut on the job 66 STEP: about 45 mm3 off (0.5 x 0.8 x 85 of
     bottom skin + its edge round end), one valid solid, 2.140 at elbow -181.5 / -90 and 2.076 at -182.5 with the sheet displaced. The cover's bottom now ends 0.3 INSIDE
     the wall face seen from below (rev 13: 0.2 outside): no bare metal is added that is not behind the fork sheet.
  R2 The displaced-sheet check is gated at 2.0 (FRSS_NEED=1.5 restores; the key is fork_sheet_at_minus_rss_ge_2, with 1.5 it is ..._ge_1p5 again) and its rows take the
     two overshoot angles +6 and -182.5 besides the 21 angles -181.5 .. +5 (FRSS_OVER=0 restores). The fork keep-out (skin trim AND the riser that follows it) now holds
     the fork outline at +6 as well as at -181.5 / +5 (FORK_OVER=6; FORK_OVER= empty restores; FORK_OVER=6,-182.5 would add the fold end too, not asked for). Hand: the
     outline's rear edge above the elbow axis moves back 1 deg x (40 .. 60 mm from the axis) = 0.7 .. 1.05 mm; the riser moves back with it and the skin edge loses that
     strip. Astra 66 item 1: complete CV2_in to the sheet 2.200 at +5 but 1.422 at +6, at the riser corner (214.124, -43.2, 202.2); now the riser is MF 2.2 from the +6
     outline. T07 boss edge at +6: 6.956 - 4.75 = 2.206 (unchanged, not trimmed). At -182.5 the hand value is Astra's 2.076 (margin 0.076: say so, not widened).
  R3 Forward end of both top skins squared (SQ14=0 restores). The loop-J3 cut is a plane inclined 47.54 deg to the top skin (atan(23.5 / 21.5)): x 181.934 at the outer
     face z 209.2, 182.666 at the inner face z 208.4. One box x >= 181.934, z >= 208.39, y -36.5 .. 22.4 (the flat top + 0.3 into each edge round) takes the inner
     projection (a wedge 0.73 x 0.8 x 58.9 / 2 = 17 mm3). The outer edge line does not move. In the two edge rounds the cut stays the inclined plane (declared: a box there
     would step the visible edge line by 0.73).
  R4 Notch corners. Worked out (numpy on the outline): the only sharp corners of the notch that lie on the skin are the two at the hood mouth, (152.530, 197.741) and
     (135.250, 171.523), and they are INSIDE corners of the skin (84.3 / 82.6 deg of notch = 276 deg of skin). A chamfer or round there ADDS skin; the others are 117 deg or
     blunter, or cut away (TIP13), or above the form. So the relief is a d4 round hole edge: a cylinder r NREL14 2.0 centred 1.0 into the skin on the corner's bisector,
     through the 0.8 skin only (y -44.2 .. -41.9). It bites 1.14 along each edge; 1.26 of flat land stays between it and the hood's outer face (2.4 - 1.14); the R 2
     root replaces the sharp root. Area off: about 9.6 mm2 each. In a try / except with a valid + same-solid-count test; a refusal prints 'REV14 ... not used' and the
     sharp outline stays. NREL14=0 restores. NOTCH_ROUND stays off (its R 2 offset adds skin at these two corners).
  R5 Top-seam tongue relief: OFF BY DEFAULT (TONGREL 0; coordinator 12-17: the shrunk own-link gap already passes its rule, 1.0, and thinner plastic is not wanted
     for a gap that passes). The tongues are rev 13's: 0.6 thick, 5.5 reach. Own-link values therefore stay as job 66: nominal minimum 1.21 (CV2_in's tongue over the
     top web), shrunk 1.048 (CV2_out, tongue, about T04) and 1.061 (CV2_in, tongue, about T07); gate own_shrunk_ge_1p0 unchanged. The nominal rule 1.2 is met; Astra 66
     item 4 (1.2 not kept AFTER shrink) is answered by the rule, not by geometry.
     TRIAL switch only: TONGREL=0.2 thins the three top tongues from below to 0.4 and shortens them 0.2 (tip stays 0.3): hand 1.53 / 1.41 nominal, 1.247 / 1.260 shrunk
     at the tongues; CV2_in would then read about 1.05 .. 1.10 at the three holes round the bar's seam screw heads (sized in rev 3 for 1.0 after shrink), so 1.2 after
     shrink is not reachable by the tongues alone.
  R6 T07 tightening: START at T07START 0.15 N m (250 N at K 0.2 = 15.9 MPa on 15.70 mm2), low-range driver, not an L-key by feel; ceiling 0.2 N m (21.2 MPa; the
     gate still uses 0.2). Text only; no geometry.
  C1 CORRECTION (found while reading for rev 14): in rev 13 the gate floor_under_washer_supported was swallowed by a trailing comment on the line before it
     (job 66's VERDICT has no such key; the row itself read fraction 1.0 for T04 and T05). It is a verdict key again.
  C2 CHECK (Astra 66 item 7; coordinator 12-17): the elbow loops 'loop J3' and 'loop AB2' are run in their own stored shape at the overshoot -182.5 (in their npz since
     12-17: 15 poses). cable_fast.py drops stored shapes below the soft limit when it builds the model, and rev 13's S10 only reached FREE joint grids, so that shape was
     never run. The script reads it from the npz, adds it as an item (gated like every legal pose) and prints one 'cable OVERSHOOT row' per loop; new verdict key
     cables_overshoot_loop_shapes_evaluated. The bundle run 'AC1+USB to J3 tie' was moved by the arm owner the same night (expected 3.26 to CV2_out): no geometry here follows it.
  Hardware and install order unchanged (4 x M3 x 8 flanged, 2 M4 washers).
Rev 13 header:
Soap-bar UPPER-ARM cover CV2 (link 2), rev 13 (2026-12-16 / 17 night; user: 'simplify cover geometry' + Astra's review of job 61 = rev 12 built,
review/covers_1216_night/astra_61.md). NOT RUN when written (py_compile, numpy on the job 61 STL, hand arithmetic). Rev 12 text follows and holds where rev 13 is silent.
Rev 13 = DELETIONS and smaller seats only; no new pocket, dent or patch. Each item has a switch that gives rev 12 back:
  S1 CV2_out: no bottom rail and no bottom outer edge round (RAIL13=1 restores both, with the round ending at XRR2 201). The +y wall ends in ONE plain edge at z 122.6 along
     its whole length (x 52.2..197). With the rail the six bottom-seam tongues go (three were on the rail, three reached under it): CV2_in's bottom edge at y 16 is then a
     free edge (see the notes: the largest risk of this revision). Bare: the bar's bottom outer corner, y 16..29, x 52..243.5.
  S2 CV2_in, shoulder end: the pointed top corner of the lip under the hub cover is cut off square at x 57 (HORN13=1 restores). Everything cut lies inside r 72 about the
     shoulder axis, i.e. under the hub cover at every shoulder angle. The arc r 66.6 below it stays (yoke cheek r 66 on the slide path; the T06 locator pad sits on it).
  S3 CV2_in, elbow end: the shoe round the elbow ended in a horizontal cut through a wall inclined 56 deg (a knife edge). It now ends on a radial plane through the elbow
     axis (square edge; 0.45 mm shorter at the outside). SHOE13=1 restores. The side skin's front end (fork keep-out, T07 at its apex) cannot be squared: T07 is the clamp screw.
  S4 CV2_in, hood mouth: the notch outline's two corners at the mouth sat exactly on the hood's side faces, so the outline's R 2 corner round ran tangent into the hood's end
     round and left a feather of hood wall on both sides (0.0 .. 0.1 thick over 3 to 4 mm; job 61 STL). The corners now sit 2.4 outside the hood faces: the hood wall ends
     square on the straight mouth line (HOOD13=1 restores). Two thin triangles of flat skin beside the mouth are opened: about 55 mm2 together.
  S5 CV2_in, top strip at the notch: its pointed start (x 131..137.5, a 33 deg tip across the edge round) is cut square at x 137.5 (TIP13=1 restores). The CV2_out tongue
     at x 138..152 stays covered.
  S6 T06 locator pad: the open ring round the head recess ended in two feathers (0.07 / 0.20 radial at 140 / 260 deg, through the 1.34 recess depth; confirmed on the job 61
     STL: the recess arc ends at 140.52 / 258.59 deg). Both ends are cut back on radial lines 66 deg either side of the direction to the shoulder axis (133.6 / 265.6 deg), where
     the ring is 0.95 wide. The 0.86 floor under the head is not touched. T06BLUNT=0 restores. The probe now gates 0.84 on EVERY ray (no ring-end exemption, PR_HORN 0).
  S7 T07 (CV2_in's clamp screw at the elbow end): NO washer. Recess r 3.75 for the d6.9 flange (was r 4.8 for the washer), boss r 4.75, round (the flat is gone), floor 2.0
     under the flange so the head sits where it sat. Axis to the fork sheet's rear edge 7.181 at elbow +5: boss edge 2.431 (need 2.0; rev 12: 1.521); minimum over elbow
     -181.5..+5 is that 2.431 (8.08 - 4.75 = 3.33 at -181.5; 6.956 - 4.75 = 2.206 at the +6 overshoot). The fork keep-out MF is 2.2 (was 2.0), so the skin edge and the riser
     read 2.2, not 2.00. The 1.0 fork-sheet exemption is RETIRED: B3u / B3c are gated at 2.0 like every other moving neighbour. T07WASH=1 MF=2.0 restores rev 12.
     Bearing: flange minimum face dw 5.74 on da 3.6 = 15.70 mm2. At the 0.6 N m design torque (1000 N) that is 63.7 MPa: FAILS the 24 MPa limit. T07 is therefore SNUG ONLY:
     0.2 N m (333 N at K 0.2) = 21.2 MPa; the limit is reached at 0.226 N m. DECLARED EXCEPTION in the log. One M4 washer fewer per arm (2 on the band, was 3).
  S8 T05 washer recess d 9.3 (r 4.65; rev 12: d 10.1). ISO 7089 M4 washer OD 8.64..9.0: it can sit at most 0.15 (largest washer) .. 0.33 (smallest) off the recess centre.
     Hand: at 0.33 the smallest washer is 99.6 pct on the floor, 23.4 MPa at 1000 N (rev 12: 0.70 off, 96.4 pct, 24.2 MPa). New gate washer_displaced_supported: the displaced
     annulus in 8 directions on the built half (>= 98 pct and <= 24 MPa). The flange now always covers the washer bore (offset from the screw <= 0.56: 2.87 - 0.56 - 2.24 = 0.07).
     Radial room for the washer is 0.15, not the 0.30 of F-HEAD1: DECLARED EXCEPTION (a printed d 9.3 hole may need a pass with a knife). Ring round the recess 1.40. T05REC=5.05 restores.
  S9 Margins that read 2.000 in job 61 although ML was 2.2: the yoke plate row was the rail at y 24.9 = LP0 - 2.0 (a hard-coded 2.0, now LP0 - ML) and the cheek at x 50
     against XRBO 52 (now 52.2). The own-link minimum 1.210 is CV2_in's top-seam tongue over the top web (tongue 0.6 + play 0.32 in 2.13 of air), not the lip: unchanged, stated.
  S10 Cable gate: the elbow overshoot -182.5 is in the grid of every cable that moves with the elbow. Seat probe as S6.
  Hardware: 4 x M3 x 8 flanged as before; M4 washers 2 (T04, T05), was 3. Install: T07 snug only.
Soap-bar UPPER-ARM cover CV2 (link 2), rev 12 (2026-12-16 night, after the Astra + independent reviews of cloud job 60 = rev 11 built; rev 11 text follows and holds
where rev 12 is silent). NOT RUN when written (py_compile + numpy on the job 60 STL and the cable model). Rev 12, against rev 11 (b126d717):
  1 T04 (outboard middle clamp screw) wall towards the cable blister. Job 60's CV2_out.stl measured: the wall between the r 4.8 washer recess and the blister cavity is
    0.862 up to y 37.79 and 0.473 at y 37.81, 0.53 at 38.5, 0.65 at 39.0, 0.83 at 39.5 (the 0.39 liner ended at y 37.8 = YBL - 5, exactly where the cavity's R 4.2 end
    round begins; 15.072 - 9.8 - 4.8 = 0.472). The rev 11 probe sampled ONE height (0.5 above the floor) and could not see it. Now: the liner is a SLEEVE round the
    recess, r REC_R + T04W (5.70), from the skin to wherever the recess leaves the blister's outer form (intersected with that form), so the wall is T04W (0.90)
    radially at every depth; and the boss ring is cut back to the same r 5.70 on the half that faces the cable (it stays r 5.8 = 1.0 on the other half).
  2 Cable bundle in the blister (AC1 + USB, d 12.4). Segment distance by hand (numpy, centre line as segments, cover as a 0.03 grid): rev 11 was 2.99, not 3.06: the
    nearest cover point was the r 5.8 boss corner at y 29.1, not the liner, and the centre line passes 14.981 from the T04 axis, not 15.072 (it is 0.09 off the
    blister axis there). Budget: 14.981 - 6.2 (cable) - 4.8 (recess) = 3.981 for wall + air; 0.84 + 3.0 = 3.84, so 0.141 to share. T04W 0.90 -> wall + 0.06,
    cable 3.08 by hand (+ 0.08). The washer recess stays r 4.8 (washer OD max 9.0 + 0.6, F-HEAD1; a smaller or off-centre recess would eat the 0.15 the washer
    bore cover has left). The cable rows within 1.0 of their need are now measured EXACTLY (OCC distance from the centre line as a polygon wire to both halves and
    the screw heads, less the radius) and that value is gated against 3.0 + CAB_ERR (0.02: polygon chord sag of a 0.9 mm step on a bend radius >= 25 is 0.004, plus
    the kernel tolerance); rows further away keep the sampled value (sampling error stated in the log line).
  3 TWOLINE probe: every screw seat of both halves (T06 too), on the built solid, over the WHOLE recess depth (0.25 steps from the floor until the recess has left the
    solid) and in 72 directions: where plastic begins at the recess edge it must go on for 0.84 radially. Minimum per seat is printed with its place and gated.
  4 CAP75 default 0 (Astra 6): the cap disc over the seam screw head near the shoulder end is NOT built for the first print (0.35 nominal air, about 0.15 after a
    0.2 seat / print error; 0.6 cannot be shown). The d9 hole over that screw head shows again, as in rev 10. CAP75=1 builds it as rev 11.
  5 Text (Astra 8): T07 is the washered CLAMP screw in a round hole (0.6 N m design); only T06 is the locator in the open U-slot (to contact, no washer).
  6 DECLARED EXCEPTION, printed in its own log line: the forearm fork sheets are gated at 1.0 nominal / 1.5 with the sheet 1.16 nearer, not at the general 2.0 for
    parts that move against each other. At the T07 boss flat the gap is 1.52 (x-z plane, elbow at its +5 overshoot end only; over 2.0 for elbow angles under
    about +2). 2.0 is not possible there: axis to sheet edge 7.181 < 4.8 (recess) + 0.84 (wall) + 2.0 = 7.64. Author's exemption (lip design rev 3, 1.5 gate rev 9);
    no user decision is on file for it.
  Hardware unchanged (4 x M3 x 8 flanged, 3 M4 washers). Install order unchanged. Env: T04W (0.90) replaces BLINER.
rev 11 (2026-12-16 evening; rev 10 text follows and holds where rev 11 is silent).
rev 11 (user inspection findings 5 / 9 + Astra print item 3 = K-TWOLINE1; nothing of this rev has run when written: the numbers are hand numbers):
  B1 J2-loop notch on the -y top edge trimmed to what the loop model needs: rear edge t 16.5 -> NOTCH_T 14.6, and the notch ends at x NOTCH_X0 87.5 (it ran on to s 80).
     On the top edge it now runs x 87.5..132 (was 80.5..132). Hand (16 loop shapes, d 13.4): nearest remaining skin 3.93 (rev 10 outline: 4.57); need 3. The notch
     cannot be shorter than that: the loop leaves over the top edge at x 92..128, and the front edge is the hood mouth. Behind the notch CV2_in's top edge
     stays at z 204.2 as before (x 78..91); the slot between it and CV2_out's edge round is about 4 mm there (it was 7 with the round gone), 0.83 under the hub cover.
  B2 Bare strip between the halves behind the notch (top -y edge, x 48..88): the rev-3 'stray spike' cut took the whole edge round off there (y < -36.2). Now only
     what is proud of the lip plane goes (y < -40.0, the hub cover's side): CV2_out's top skin keeps its edge round down to y -40.0 (edge at z 207.1), 0.83 above
     CV2_in's lip top (206.27). Hand: hub cover mouth (y -42.8 in job 50) 2.8 (need 2), J2 can 5.3, wall / web corner 1.65 (need 1.2).
  B3 Open d9 hole over the bottom-seam screw head at x 75 (the only one of the three that shows): 0.8 cap disc r 5.3 on the lip's outer face, y -40.8..-40.0 (CAP75=0
     drops it). It is 2.0 from the hub cover mouth at y -42.8 (the hub edge passes over it only for q2 below about -2) and only 0.35 over the screw head top
     (y -39.65), which is the same link: that is UNDER the 1.2 own-link rule, on purpose, because 1.2 + 0.8 + 2.0 does not fit in the 3.15 there. The own gate
     exempts the cap against screws only, and the air is gated on its own: cap75_air_over_head_ge_0p3 (exact). It depends on the hub mouth staying at y <= -42.8.
  C  Seat walls (need 0.84 = two 0.42 lines): clamp bosses r 5.8 / 6.05 (were 5.7): ring round the washer recess 1.0 at T04 / T05 / T07 (were 0.9 / 0.65 / 0.9).
     T07 boss flat beside the fork sheet: flat set so that 0.86 of wall is left (was 0.68); the flat is then 1.52 from the fork outline at q3 +5 (was 1.70; gate 1.5).
     T04 blister liner BLINER 0.39 (was 0.25): wall between the recess and the +y blister cavity 0.86 (was 0.72); the bundle in the blister loses 0.14 (job 40: 3.2).
     T06 floor under the head SEAT6 0.86 (was 0.80): head 0.06 nearer the hub cover (hand 2.09 at a 0.2 high seat, need 2.0).
     Both the T07 and the T04 spot have only about 0.03 of slack between the two rules that meet there (see TWOLINE line); BLINER and T07W are env switches.
     New line TWOLINE + gate seat_walls_ge_0p84 (nominal values + a probe of each ring on the built halves).
  Print orientation unchanged (CV2_out top skin on the bed, CV2_in bottom skin on the bed); install order unchanged; hardware unchanged (4 x M3 x 8 flanged, 3 M4 washers).
rev 10 (2026-12-16, after cloud job 40 = rev 9 built: every gate True except fork_sheet_at_minus_rss_ge_1p5: CV2_in 0.0 at q3 -181.5).
NOT RUN: rev 10 is ast.parse + name scan + hand arithmetic only. Rev 10, against rev 9 (a8d45b04):
  The fork trim plane moves from y -40.0 (YL1, the old lip plane) to y -38.2 (YFK = bar wall face - 0.2) while the front lip is not built. Reproduced by hand: inside the
  fork sheet's outline (+ 2.0) the shell was cut away only for y < -40.0, so what is left there of CV2_in's bottom wall and its edge round (the shoe under J3, x about 218..303,
  z 115.2..122) ended in a cut face at y -40.0, 1.00 from the sheet face (y -41.0): job 33's row (1.0 at [235.1, -40.0, 123.3]). With the sheet 1.16 nearer it overlaps: 0.0.
  So item 4 of rev 9 below ('nothing of the cover should lie between the bar wall and the sheet; the y tolerance does not act') was WRONG for that cut face. Now: 2.80
  nominal, 1.64 at -RSS (hand; need 1.5). Only material is removed (own gaps cannot drop); the wall stays 0.8; its end face is a 0.8 cut edge, so no R 3 is possible there.
  Bare metal: none new seen from below (the bar is y >= -38.0; the cover's bottom now ends 0.2 outside it instead of 2.0). Not cut by this (hand): T07 / T06 bosses, both
  risers and the rear lip are joined on AFTER the trims; tongues are at the y +16 seam; the top ends at x 211, outside the outline (x >= 218). T07's boss rim is 1.5 beside
  the sheet edge at q3 +5 in the x-z plane, as in rev 7..9 (not a y gap; head row 3.77).
  Second, found by hand while checking the first: the T07 boss (r 5.7 since rev 8) stood 7.18 - 5.7 = 1.48 beside the fork sheet's rear edge at q3 +5 (x-z plane), which
  the new 1.5 gate would also read. Its rim is now cut flat 1.7 beside the fork outline: 0.68 of wall left round the r 4.8 recess over a 3 mm chord; the washer ring (r 4.32)
  is not touched. So TWO changes, both on CV2_in.
  FRONT_LIP=1 would put the lip back at y -40 and fail the new gate: do not use.
Rev 9 (2026-12-16, after cloud job 39 = rev 8 built: both halves 1 valid solid; cables_ge_3 False (2.84), notch round failed).
NOT RUN: rev 9 is ast.parse + name scan + hand arithmetic only. Rev 9, what changed against rev 8 (c790c241):
  1 BLINER 0.6 -> 0.25, patch r 6.2 -> 5.6 about T04. Job 39: 'AC1+USB to J3 tie' 2.84 (need 3; rev 7 3.2 at the same flank further along). The liner stood 0.6 into the blister
    cavity (hand: 3.0 to the bundle, read 2.84); the FINAL text of job 39 did not come back, so the cover point was not seen: the liner is the only rev 8 change inside that
    cavity. Now: wall left at the T04 recess 0.72 (was 1.07; 0.47 without a liner), bundle about 3.19 (hand, from 2.84 + 0.35).
  2 Notch corners: the R 2 edge fillet failed in the kernel (job 39). NOTCH_ROUND is now OFF by default (shape = rev 7). Worked by hand: of the notch polygon's 8 corners,
    5 lie above the top of the form, one is a 176 deg kink, and the last two are the hood-mouth corners st(6, -11.3) / st(6, 15.3), where a round ADDS skin 2.6 from the J2
    loop's 3 mm envelope: not done blind. The 'sharp flap corner beside the hood' of the review is therefore not a polygon corner I can name without a close-up render:
    OPEN, needs the picture. NOTCH_ROUND=1 = the outline rounded R 2 in 2D before the cut (offset -2 / +4 / -2), in a try / except, for a trial run only.
  3 T05 washer_fit prints accepted='reported only (main 12-16)'; it never was in all_true.
  4 CORRECTION of the rev 8 header: 'the -y skin 2.2 nominal / 1.04 at -RSS under the folded fork sheet' was WRONG arithmetic (43.2 - 41 is how far the skin's outer face
    lies BEYOND the sheet's inner face in y, not a gap). The skin is cut 2.0 clear of the fork outline in the x-z plane at both ends of q3 and in the box past J3, so with the
    front lip gone nothing of the cover should lie between the bar wall and the sheet; the y tolerance (+- 1.16 RSS) does not act on a gap that is sideways. New check,
    EXACT: B3c moved 1.16 towards the bar (+y) at 21 q3 angles against both halves; gate fork_sheet_at_minus_rss_ge_1p5. If a row is under 1.5 the run has found the place.
Rev 8 (2026-12-16, after cloud job 33 = rev 7 built, all_true True, and the adversarial review out/review_cv2r7_cv1r6.md: NOT READY to freeze).
NOT RUN: rev 8 is ast.parse + name scan + hand arithmetic only (no CadQuery on the Mac). Numbers marked (hand) must be confirmed by the cloud run (job 39). Not ready.
Rev 8, what changed (review findings F1..F8; everything not named here is rev 7):
  F1 / F2 DESIGN TORQUE 0.6 N m (a hand turn on a 2 mm L-key; main 12-16). Preload F = T / (K d) = 0.6 / (0.2 x 0.003) = 1000 N (K 0.2: dry steel thread, the usual upper-load value).
    PETG limit BEAR_LIM = 24 MPa = 0.6 x 40 MPa. 40 = tensile yield of PRINTED PETG (Prusament PETG V0 technical data sheet, printed specimens 39 +- 2 / 42 +- 1 MPa, ISO 527;
    the plain-PETG sheet could not be read, 47 from memory, not used). 0.6 = my knock-down for a sustained load: a choice, not a standard; no creep test exists (review asks for one).
    Under the flange alone (dw min 5.74, da 3.6) NO seat passes: T04 / T07 15.70 mm2 = 64 MPa, T05 13.28 = 75, T06 8.42 = 119. So:
    T04 / T07 / T05 (CLAMP screws): one ISO 7089 M4 A2 washer (Bolt Depot #4514, already a line of the arm order: OD 9.0, min 8.64; ID 4.3, max 4.48; 0.8 +- 0.1) under the flanged
      head. The floor under the washer is 1.2 (FLOOR; was 2.0 under the head), so the head sits where it sat in rev 7 (1.2 + 0.8) and every screw / head / tip number of job 33
      holds, + - 0.1 for the washer thickness (not in SEAT_TOL; margins: head 1.35 under the rim, tip >= 3.6 clear, engagement 5.41 available for 4.75).
      Bearing = washer annulus OD min 8.64 / ID max 4.48 = 42.87 mm2 on the solid floor: 23.3 MPa (hand), all three, at 0 and 0.4 pct shrink (the washer rides with the screw; the
      d4.0 hole of T05 is inside the washer bore). Gate screws_bearing_stress_le_limit. Margin 3 pct at worst case of everything; ISO 7093-1 M3 (OD 9, ID 3.2: 18 MPa) would be the
      better washer but is a new order line. Recess = washer OD 9.0 + 0.6 (F-HEAD1) + travel: r 4.8 (T04 / T07), r 5.05 (T05). Boss r 5.7 (was 4.5 / 5.0): ring 0.9 / 0.65; kept
      inside the declared r 6 seat zone (T05: 5.7 + 0.23 offset). The T04 recess (r 4.8) cuts 0.33 into the +y blister's flank (axis 15.07 from the tap, outer r 10.6): the
      blister wall gets a 0.6 liner on its inside within r 6.2 of the tap (BLINER), so 1.07 of wall is left there; the bundle inside (r 6.2) keeps 2.8 (need 1.2).
      WASHER FIT (ISO 7089: OD 9 -0.36, ID 4.3 +0.18; shank 3.0 -0.14): the recess centres the washer: T04 / T07 (d9.6): at most 0.48 off the screw, the flange's min ring
      (r 2.87) then still covers the bore (2.87 - 0.48 = 2.39 > 2.24). T05 (d10.1, screw up to 0.23 off the recess centre): up to 0.81 off (bore on the shank): a crescent of the
      bore up to 0.18 wide can show beside the flange over a 90 deg arc at the worst stack (reported, not gated: main 12-16); the flange still sits on steel over 270 deg, radial
      overlap 0 at the crescent to 1.44 opposite, contact about 10.5 mm2 (nominal 10.1). Row washer_fit.flange_on_washer. Rows washer_fit; gate washer_bore_covered_datums
      (T04 / T07). Eccentric load: the MEAN stress is gated; the linear edge peak (x 1.35 at 0.48, x 1.59 at 0.81: 31 / 37 MPa, under the 40 yield) is reported.
      The 1.2 floor under the washer lies flat on the wall (compression only): gate floor_under_washer_supported (>= 98 pct of the washer annulus is solid at the wall face).
    T06 = LOCATOR, NOT A CLAMP. No washer fits (pad edge 2.26 from the tap, 2.15 to the hub cover) and no closed hole fits either: the screw travels 0.59 towards J2 in the part
      (shrink about T07), so a closed slot would need its edge at r 66.63 against the pad trim at r 66.6 (the R 66 yoke cheek on the slide path): web 0.03. Swapping the datum to T06
      would move the 0.6 .. 0.95 travel to the J3 end where the half is concentric with the fork: not done. With a washer the best the pad could give is about 18 mm2 = 57 MPa.
      So: T06 keeps the open U-slot and the 0.8 floor; install rule = turn until the flange touches, then stop (NOT 0.6 N m). NO thread locker (main 12-16: none is a line of the
      order, and anaerobic lockers can craze PETG). A T06 that backs out meets the hub cover's rim after 2.15 = 4.3 turns (head r 65.4..72.3 about J2, hub rim r 71.2..72) and
      cannot leave its thread (7.2 = 14 turns needed): it would rub and be heard, not fall out. Row t06_backout. Paint-mark it on the first build. The half is clamped by T07 (0.6 N m) and held at the rear by the tongues into CV2_out (T05) and the
      trapped pad. If T06 is over-tightened the two prongs crush (119 MPa at 0.6 N m): a first-print finding to look for. Gates: t06_locator_trap_ok (the rev 6 / 7 area and
      covered-angle check, unchanged thresholds) and its stress is REPORTED, not gated.
  F3 T06 recess r 4.0 -> 4.05: flange 6.9 + 0.6 + the 0.591 travel (F-HEAD1; was 0.25 radial at the ends, now 0.30). New gate screws_recess_fhead1 (>= 0.30 radial, washer or flange).
  F4 TOLERANCE of the 3.00 wall-to-fork room (B2c outer face y -38 to B3c inner face y -41): it spans two bent boxes (B2c - B2u through the J3 motor - B3u - B3c); LESSONS
    S-AXCHAIN1 gives +- 0.82 RSS / +- 2.46 worst per 2-bend box, so the room is 3.00 +- 1.16 RSS (+- 4.9 worst): the FRONT lip (needs 1.2 + 0.8 + 1.0 = 3.00) cannot be held.
    The front lip under the fork sheet is DROPPED (FRONT_LIP=0; =1 restores rev 7). Its riser stays (2.0 beside the fork outline, not under it). The bar wall inside the fork
    outline is then bare but lies behind the fork sheet. The same chain applies to the -y skin (y -43.2) under the folded fork sheet (y -41): 2.2 nominal, 1.04 at -RSS: no change
    here, said in the report. The REAR lip (hub side) has no bend in its chain (B2c sits on the J2 output face; the hub sits on the cheek the motor is bolted to): kept.
  F5 Print orientation is now CHOSEN per half (RES['print']['chosen']); still not sliced.   F6 install notes say what must be off; without the front lip CV2_in slides on for
    every q3 > -30 (was a 10 deg window).   F7 own_plug_envelopes gate: prints its rows and is left out of the verdict, with a line, when link 2 has no envelope body (K-EMPTYROW1);
    the T06 head (flange max, high seat) gets EXACT rows against CV1_hub at 8 q2 angles; COVER_BOM table fixed.   F8 NOTCH_ROUND=1 tries an R 2 round on the -y skin's outline
    corners round the J2-loop notch (try / except: no change if the kernel refuses; the line 'notch corners' says what happened). Hood, blister and T07 boss are NOT blended (three
    functions, three radii; a common fairing is an Onshape styling job).
  Also: one 'SOLID <name> vol <mm3> bbox <6> valid <bool> solids <n>' line per part; RENDER_ONLY=1 = build + renders, no checks.
Rev 7 (2026-12-15, after cloud job 30 = rev 6 built, all_true True, and Astra's review out/astra_cv2_rev6.md: first print READY, port NOT: T06 bearing).
NOT RUN: rev 7 is ast.parse + name scan + hand arithmetic only (no CadQuery on the Mac). Numbers marked (hand) must be confirmed by the cloud run. Not ready.
Rev 7, what changed (only the four screws, their recesses and the two far bosses; everything else is rev 6):
  Finding (checked, numpy on the rev 6 geometry): rev 6 gated the head bearing with d5.7 = the ISO 7380-1 MAXIMUM head. With the minimum bearing face (dw 4.97, transition da 3.6,
  Boellhoff ISO 7380-1 A2 sheet) T06 has 6.25 mm2 at 0 % and 4.0 mm2 at 0.4 % shrink (need 7.40; job 30 logged 6.55 for a d5.4 disc), and T05 (d4.0 hole) 6.80: BOTH fail.
  T04 / T07 (d3.4) 9.22: pass.
  Fix: all FOUR band screws are the FLANGED ISO 7380-2 M3 x 8 A2 that is already in the order (McMaster 97654A675, forearm cover screw; COVER_BOM C1). ISO 7380-2 M3 (Westfield
  Fasteners table ScrewBolt-SHBtnFlg-M; fasten.it DIN_EN_ISO_7380-2): flange dc 6.32..6.9, bearing face dw min 5.74, dome dk 4.9..5.2, head height k 1.40..1.65 INCLUDING the
  flange, flange c 0.55..0.7, da max 3.6, hex 2, length 8 +-0.29. One screw type on the band (a plain head cannot be put in by mistake where the flange is needed).
  Min-case bearing (dw 5.74, da 3.6; hand): T06 10.99 / 8.42 mm2 at 0 / 0.4 % (51 %), T05 13.27, T04 / T07 15.70 (need 7.40).
  Dimensions that change (for the port): (1) head recess radius T04 / T07 3.3 -> 3.75 (flange max 3.45 + 0.30); T05 / T06 3.5 -> 4.0 (centred at mid travel as before: 0.32 /
  0.25 radial at either end); (2) T05 boss and T06 pad radius 4.5 -> 5.0, centred on the recess centre (mid travel: 0.23 / 0.30 from the tap, away from the datum) instead of
  on the tap: 1.0 ring round the recess (T04 / T07: d9 boss, 0.75 ring); the T06 pad keeps its trim at RLIP 66.6; (3) T06 screw M3 x 6 -> M3 x 8 on the same 0.8 seat: tip
  2.45 (1.96..2.94) past the wall's inner face (was 0.45; job 30: 7.38 to J2 from the M3 x 6 tip -> about 5.4; TAPS.md: 14.4 free behind T06). Not changed: slot, hole
  diameters, seats (2.0 / 0.8), head height (1.65 max as the plain head: T06 head top y -40.65 on the high seat, 2.15 to the hub mouth; the T06 recess is 1.2 deep, the flange
  0.7 sits inside it, the dome stands 0.45 / 0.65 proud as before), tool, service pose, order. Screw bodies in every check: d6.9 x 1.65 cylinders (max flange, full height).
  Gate: bearing area measured with the MINIMUM bearing face (annulus dw 5.74 minus da 3.6) at 0 and 0.4 % shrink, >= 7.40 mm2 (45 % of the d5.7 / d3.4 annulus, kept), covered
  angle on r 2.5 >= 200 deg; the max flange (d6.9) area is reported.
  Other scripts: soap_shoulder.py's T06 proxy head is still r 2.85 (not edited here: the axial gap to the hub mouth is unchanged; its radius should become 3.45).

Rev 6 (2026-12-15, after cloud job 27 = rev 5 built, all_true True, and its final review: READY after the listed small fixes).
Rev 6, what changed (only these; the rev 5 / 4 / 3 / 2 text below still holds except where this block says otherwise):
  1 T06 hole -> U-SLOT. Rev 5's d4.0 hole, set 0.296 away from T07, moved 0.268 towards J2: its centre is 68.593 from J2, its edge at 66.593, inside the pad trim at RLIP 66.6:
    a -0.007 web (job 27: rim_sectors_with_skin 12 of 16). Now a slot 3.4 wide along the T07 -> T06 line u = (-0.9948, 0.1015): round end r 1.7 about T06 - 0.2 u (SLOT_M), open
    through the pad edge on the J2 side (the edge is 2.51 from the tap along u; the slot walls meet it at 1.70 and 3.38, at about 65 deg: no web, no sliver; the cutter runs to
    3.6 u + r 1.7, all inside r 66.6 where CV2_in has nothing). The screw sits at the tap at 0 % shrink and 0.591 further along u at 0.4 %: 0.4 to the round end at 0 %, open
    beyond 0.4 %; 0.2 of play sideways as a d3.4 hole. A slot closed on the J2 side cannot exist: its far end would be at 0.591 + 0.2 + 1.7 = 2.49 of the 2.51.
  2 Head bearing MEASURED on the solid (was a formula): a 0.05 slab of the d5.7 head disc 0.01 under the seat plane, cut with the half: area in mm2, and the covered angle on the
    r 2.5 circle (720 points), with the head at the tap (0 %) and at the end of the shrink travel (0.4 %). Gate screws_head_bearing_ok: area >= BEAR_MIN = 45 % of the d5.7 / d3.4
    annulus (16.44 -> 7.40 mm2 = 333 N, the preload of 0.2 N m at K 0.2, at 45 MPa) and angle >= BEAR_ANG = 200 deg. Hand: T06 10.9 mm2 (66 %) / 267 deg at 0 %, 8.3 mm2
    (51 %) / 246 deg at 0.4 % (with a minimum d5.4 head 9.0 / 6.6 mm2: reported, not gated); T05 12.95 mm2 (79 %) / 360 deg at both ends. The 55 % the reviewer suggested is
    NOT reachable at T06's 0.4 % end with any slot open to the pad edge (rev 5's round hole: 57 %): the head overhangs the pad edge (2.26 from the axis, head r 2.85).
  3 Head recess r 3.3 -> 3.5 for T05 and T06 (REC_R; centred at mid travel as before): the head has 0.35 (T06) / 0.42 (T05) radial at either end of the travel (was 0.15 /
    0.22). Left around it: T05 d9 boss 0.77 thinnest (on the side away from T04), 1.23 opposite; T06 pad 0.70 towards the pad edge (cut away there anyway), 1.30 opposite.
    The recessed-head rim is now sampled about the recess centre at recess r + 0.2 .. + 1.1 (T04 / T07: 3.5..4.4 as before).
  4 Inside renders at half the scale (CV2_in 75, CV2_out 65) + two close-ups: CV2_in_T06_pad.png (from -y: pad, slot, recess) and CV2_out_T05_boss.png (from inside).
  5 Print / assembly notes: T06 and T05 snug only (0.2 N m); T06 is started by fingers before the 2 mm key (the cheek edge is 2.86 from the axis).
  Not changed: every other dimension, the gates, service poses, order.

Rev 5 (2026-12-15, after cloud job 25 = rev 4 built, all_true True, and its independent review: READY after small fixes, look weak).
Rev 5, what changed (the rev 4 / 3 / 2 text below still holds except where this block says otherwise):
  1 T06 (CV2_in's second screw, 147.8 from the datum T07): 0.4 % print shrink moves its hole 0.59 towards T07; a d3.4 hole has 0.2 of radial play. Through-hole d4.0 (HOLE_R),
    and its centre (hole + head recess) is set 0.30 AWAY from the datum (HOFF = half the travel): at 0 % the screw sits 0.30 off the hole centre on the datum side, at 0.4 % 0.29
    on the other side; 0.5 of radial play covers both with 0.2 to spare (a centred d4.0 hole would cover 0.34 % only). Bearing ring under the d5.7 head: 0.85 concentric, 0.55 on
    the thin side at either end of the travel (0.40 with a minimum d5.4 head): SNUG ONLY, <= 0.2 N m (assembly text). The T06 head is now gated against the hub cover on the
    HIGH seat (head top y -40.65; hub mouth y -42.8 in soap_shoulder.py rev 5: hand 2.15, need 2.0); every screw's sweep / cable points use the high-seat head.
    Tool access is checked with the real tool: T06 = 2 mm hex key, d2.5 shaft + 1.0 all round = a d4.5 cylinder (the d6 shaft of rev 4 grazed the R 66 cheek: axis 68.86 from
    J2, 2.86 to the cheek, d6 = -0.14, hidden under the 0.5 mm3 threshold; d4.5 leaves 0.61); T04 / T05 / T07 keep d6; any common volume > 0.01 mm3 blocks (was 0.5).
  2 Renders: each half ALONE (no arm) from inside, two angles each: CV2_in_inside_a / _b, CV2_out_inside_a / _b (rev 4's two inside views were hidden behind the link-2 metal).
  3 SPRING2_BAND default 0: the +y wall is closed (no spring band slot) and T05 (58.93, 23.9, 173.13) is CV2_out's second screw (M3 x 8, 2.0 seat, d9 boss to the skin, head
    1.35 under the rim as T04). T05 is 113.8 from the datum T04: 0.46 of shrink travel: d4.0 hole set 0.23 away from T04, as T06 (bearing 0.85 / 0.62 thin side). It runs through
    every screw check (ACTIVE). Under the closed wall (hand): the M4 button head h_PBTw at (106, 138.2), top y 26.1: 2.2 to the skin's inner face (need 1.2). The B1 lip corner
    (r 64.8 about J2) reaches the wall plane only at the two ends of q2 (bites at about (56, 130) and (54, 198), cut as before); it never passes angles -29.5..33.5 deg, T05 sits at
    10.5 +- 4.3 deg. B1o (y >= 33.2, x <= 50 / r 50) is 4.1 outboard of the skin and 2.0 beside it in x for the +y slide, as for the strip that was already there. The blister and
    the J3 bundle are not touched. With SPRING2_BAND=0 the spring-2 LINE check is reported, not gated (spring2_line_ge_15 absent from all_true, one line says so): the spring is
    withdrawn and an adopted one needs the cut in rev 4 (A). SPRING2_BAND=1 still builds rev 4's wall (T05 off, line gated).
  4 CV2_in's -y top strip now ends on the same plane as CV2_out's top (the LJ3 line: x 182 at the top face, 188.3 at z 202.2): one straight end across both halves. The strip
    x 182..211 only covered the top web's -y edge; no cable or head is under it (job 25: no cable row and no own row there). Top tongues unchanged (138..152 o, 158..172 i,
    174..180 o): all behind x 182.
  5 Tongue tips: 0.3 x 45 deg lead-in on the edge that meets the other half's skin (all nine tongues); 0.3 of the 0.6 is left at the tip. Material only removed.
  Not changed: loop notch, hood, post-B blister, service poses, order.

Rev 4 (2026-12-15, after cloud job 24 = rev 3 built: rc 0, all_true False).
Rev 4, what changed (job 24 numbers first; the rev 3 / rev 2 text below still holds except where this block says otherwise):
  A SPRING-2 KIT ON HOLD (arm owner 12-15): the STEPs in cloud_jobs/v2_arm_spring2/out are a withdrawn design and not in the order. Env SPRING2_KIT (default 0): the kit is NOT
    loaded, its two gates (own_spring2_kit_ge_1p2, neighbour_spring2_kit_ge_2) are absent from all_true and one line says so; SPRING2_KIT=1 = rev 3 behaviour (bodies in every
    check). Job 24's own_overlap (SB2 1868 mm3, post2_1 15.7), own_spring2_kit (0.06 / 0.15) and own_shrunk (CV2_out 0.07, to SB2) were the kit only: no other body was in those
    rows (CV2_in shrunk 1.061 to B2c). The +y wall stays as it is (SPRING2_BAND band cut unchanged). WHEN SPRING 2 IS ADOPTED (brackets from y 23.9, coil swept x 8.6..115.2,
    y 52.4..77.8, z 119.7..203.6, posts to y 75, side must stay reachable): CV2_out's +y wall is cut back to a top strip; not done here.
  1 slide_off CV2_in (q2 60 / q3 -90: B3c from step 2, CV3_in from step 4). What it was: at q3 -90 the fork ear points forward and covers the SHOE (r 46.2..47 about J3, angles
    -90..-34 deg): the fork outline's front edge is tangent to the r 44 disc at (q3 - 15.7) deg, so it covers r 47 from (q3 + 4.9) deg and the y -40..-36 edge round (r 45.1)
    from (q3 - 3.0) deg: the shoe is free only for q3 > -32. The LIP (ring r 45..46.4 behind J3 + the slivers under the fork outline at q3 +5 / -181.5) is free only when the
    ear's rear edge is clear of it: q3 < -66. No q3 frees both (sampled on job 24's CV2_in.step: lip under the ear for every q3 > -66, shoe under it for every q3 <= -30).
    Changed: service pose q2 60 / q3 QS3 = -24; the lip's top corner (about x 226..255, z 186..206.3) is cut away with the fork outline at q3 QS3L = -20 grown 1.0, so the lip is
    free for q3 <= about -19 and the shoe for q3 >= about -29 (window 10 deg round -24). q2 60 keeps the CP_J2S tail out of the rear lip's sector (job 24: no link-1 hit).
    NOT fixable here: the forearm inboard cover CV3_in wraps the fork disc (cheek rim r about 50 about (268.4, 162.2), y -52..-46) and shadows 22 000+ sample points of CV2_in at
    EVERY q3 (side face from r 46, lip ring, bottom, shoe). CV2_in can only come off along -y with CV3_in off. SERVICE now says so (off: CV1_hub, CV3_in). Main to decide.
  2 slide_off_cables CV2_out vs loop J3 (-6.17): real. At home the loop leaves the J3 tie up and back over the +y top edge: centres (214.7, 187.3), (206.9, 200.3), (200.8, 208.4),
    (197.8, 212.4) at y 32.4, d 12.4; rev 3 only cut the skin back for y > 22.7, so the top skin (y -29.5..22.7, x 190.6..211) lay inboard of the cable in its +y path.
    Changed: the LJ3 cut-back now runs through all of CV2_out's top (y >= YST): CV2_out's top ends at x 182 (was 211); CV2_in's -y top strip still runs to 211. Top tongues
    redone (the 178..192 and 197..209 ones had no seam left): 138..152 o, 158..172 i, 174..180 o. Cable to the new edge in x-z: 9.4 - 6.2 = 3.2 (need 1.4).
  2b slide_off CV2_out, two more hooks in job 24's log (hidden behind the kit rows): the bottom rail's rear end x 48..50 against the B1 lip / B1o (steps 3..20, to 10 mm3) and
    the rail's edge round at x 237..243.5, y 26.6..29.1 against CV3_out's cheek rim (step 20, 3.2 mm3). Changed: rail (y > 16) starts at XRBO 52 (lip x <= 50); the rail's edge
    round (y > 22.1) ends at XRR 233 (flat rail runs on to 243.5: 2.15 to the rim in x-z, the round 3.5).
  3 screws_heads_recessed T04 -3.85: a fault of the CHECK. -3.85 = 23.90 (B2u wall face = the boss's base face) - 27.75 (head top, high seat): one of the 16 sectors of the
    r 3.5..4.4 ring got no random sample on the y 29.1 skin face (1.4 mm2 a sector at 2 points / mm2: 6 % empty each, 62 % that one of 16 is) and fell back to the base face.
    Job 24's CV2_out.step has the y 29.1 face in all 16 sectors: the real value is 29.10 - 27.75 = 1.35. Changed: the ring is resampled locally at 0.2 mm, only points more than
    0.3 above the seat plane count, and head_ok needs skin in all 16 sectors (was 10).
  4 own_shrunk_ge_1p0: CV2_out 0.07 was SB2 (kit), see A.   5 own_overlap_none: kit only, see A.
  Also: slide-off steps are now <= 2 mm all the way (the CV3_out hook showed only at one 5 mm step).

Rev 3 (2026-12-15: checks brought up to soap_forearm.py rev 11 / soap_shoulder.py rev 4; job 14 ran rev 2's geometry clean).
Rev 3, what changed (the rev 2 text below still holds except where this block says otherwise):
  CHECKS (new or now gated; one VERDICT with `not_true` / `all_true`):
   1 Screws as bodies (ISO 7380-1 M3 x 8, T06 M3 x 6; length +-0.29, seat +-0.2): tip at the longest screw on the low seat against every body at the service pose (exact), its
     points join the cover cloud so the sweeps and the cable model see heads and tips; engagement at the shortest screw on the high seat (wall 4.75, need 4.5); head recess at
     the recess RIM; free d6 driver length along the axis at the service pose (need 50). T06's head is PROUD of its 2.0 pad by 0.45 by design (it sits under the hub cover):
     its gate is the head-to-hub-cover gap (>= 2.0 over q2, hand 2.05), not a recess. One 'screw' line per tap.
   2 Slide-off, stepwise (<= 1 mm to 6, <= 2 to 12, 5 after) along the removal direction, exact volume > 0.5 mm3 = hook, against metal, plug envelopes, the spring-2 kit, the
     other half and the neighbour covers that are on, plus a sampled gate against the cables in their service-pose shape (need 1.0 + 0.4 sampling).
     ASSEMBLY ORDER (rev 4): CV2_out any time, along -y, arm at home (hub and forearm covers may be on). CV2_in BEFORE the shoulder hub CV1_hub (the hub overlaps T06 and the rear lip)
     AND BEFORE the forearm inboard cover CV3_in, along +y with q2 60 / q3 -24 (rev 3 said q3 -90): at q2 0 its rear lip (r 66.6..74.4 about J2, x >= 66.6 below J2) would pass through the spare-port dummy plug's heat-shrink tail (CP_J2S,
     x 59.7..69.7, y -89.8..-84.3, z 148..159: hand) 44..51 mm into the slide; at q2 >= 40 the tail is outside the lip's sector. Removal = the reverse (hub off first).
   3 Differential shrink 0.996 about each half's datum hole (CV2_out T04, CV2_in T07): half-to-half overlap both ways (need 0) and own metal after shrink (need 1.0).
   4 Booleans for neighbours (need 2.0; fork sheets B3u / B3c 1.0 as before; exact distance replaces the cloud value for rows near their need), screw heads / tips against the
     neighbours, the spring-2 line, cables (need 3.0, all firmware-legal poses), with input records (md5 + bbox + mtime; a missing neighbour STEP = inputs_complete False).
     One firmware rule function fw_ok for every pose loop (links 3..6: a pose counts when some q2 allows it, so q2 186 is used); the wrist joints are now swept too
     (q4 7 values, q5 7, q6 7 on a 2.5 deg q3 grid, numpy FK validated against posed_one). Plug / cap envelopes (capenv) are in the own gate and in the sweeps.
   5 Per-solid print, exact distance for every own gap under 2.0, script md5, OWNONLY=1, colour map of the renders.   6 Print notes per half (RES['print'], not chosen).
  GEOMETRY (minimal, each forced by a check that fails by hand on rev 2; job 14 numbers):
   a Tongues 0.8 thick with 0.1 play -> 0.6 thick with play per seam (TPLAY). With one half shrunk 0.4 % about its datum the other half's skin closes on the tongue under it:
     top seam, CV2_in's tongue under CV2_out's skin (208.4 - 137.1) x 0.004 = 0.285; CV2_out's under CV2_in's (208.4 - 170.13) x 0.004 = 0.153; bottom seam 0.217 / 0.084.
     0.1 play overlapped in three of the four. Play 0.32 / 0.20 / 0.27 / 0.15; 0.6 thick keeps the web gap: 2.13 - play - 0.6 = 1.21 .. 1.38 (need 1.2), after shrink
     >= 1.05 (CV2_out top tongue: 1.33 - 0.285).
   b Butt face at x 88 (CV2_out's top strip behind XH against CV2_in): CV2_out shrunk moves it (166.9 - 88) x 0.004 = 0.32 into CV2_in: CV2_in starts 0.4 later there (XHG).
   c Holes in CV2_in's lip for the bottom-seam M3 heads (r 4.1, 1.25 to the head) and the post-B blister (1.3 round the head): CV2_in shrinks towards T07 (x 211.9), which
     moves the hole at x 75 by 0.55 and the blister by 0.40: own after shrink 0.70 / 0.9 (need 1.0). Each is opened just enough to keep 1.0 after its own shrink travel (holes r 4.5 / 4.2 / 4.1,
     blister cavity r + 0.2). Nominal gaps only grow.
  NOT changed, for main to decide: T06 keeps a round d3.4 hole although it is 148 from the datum T07 (0.59 of shrink; the forearm uses 3.4 x 4.6 slots for this); a slot
  under a d5.7 head on a 0.8 seat leaves 0.46 of bearing at its ends, so it wants the flanged ISO 7380-2 head and a d7.4 recess first.

What changed against rev 1 (cloud1: thin strips, CV2_in 3 solids, B1 0.06, B2c 0.03, B3c 0.72, CV3 1.68, cable 2.79, T06 head 0.35 from the hub cover):
  the skin is no longer trimmed away at the cables: it bulges over the fixed ones (hood on -y, blister on +y), tucks UNDER the hub cover and the
  fork sheet as a flat lip, and the two halves zip together with 0.8 tongues. Only moving loops and neighbours' swept zones are left open.

Form (ports 1:1 to Onshape): stadium bar (box + J3 cylinder, RE 7 soft edges) -> 0.8 shell (outer minus the same recipe inset) -> blisters -> trims ->
lips / risers -> bosses -> split -> tongues.   Frame: x forward, y outboard (left arm), z up, home. J2 (0, 162.2), J3 (264, 162.2).
Link-2 box: walls y -38 .. 23.9, webs z 162.2 +- 44.07. Bar: side faces 4.4 air off the walls (y -43.2 / +29.1), top / bottom 2.13 air off the webs
(z 162.2 +- 47.0) so a 0.8 tongue still keeps 1.23 to the web; RE 7 inner round keeps 1.75 to a sharp box corner (hand; rev 1 measured 1.66 at 2.03).
  -Y FACE  bar face y -43.2 between the hub keep-out and the fork keep-out. Inside both keep-outs the skin steps in (a 0.8 riser) to a flat LIP
           y -40.0 .. -39.2: 1.2 off the wall, 2.0 under the hub cover end (y -42), 1.0 under the fork sheet (inner face y -41.0). Room wall-to-fork
           is 3.00 mm: 1.2 + 0.8 + 1.0, zero margin (TLIP=0.6 would give 0.2). Front lip ends on r 45 about J3 (the fork disc r 44 always hides the
           rest), rear lip on r 66.6 about J2 (hub cover R 72 hides it; r 66 = yoke cheek, so the half still slides off along -y).
           HOOD over the J2-loop tie + the AB1 / AC1+USB run into the wall slot (r 13.3 capsule (142.2, 185.7) -> (164.5, 172.5), out to y -57.0), open
           mouth towards the loop. NOTCH (open): the moving J2 loop from the hood mouth up and back over the top edge (x 80..133 at the top); the
           loop swings out to y -110 there, so it cannot be hooded. Blister over the post-B head as rev 1. 3 x d8.2 holes for the bottom-seam M3 heads.
  +Y FACE  y 29.1 from x 52 (yoke cheek B1o) to x 197. BLISTER over the AC1+USB run out of the slot (r 10.6 capsule (169, 153.8) -> (197, 135.2), out
           to y 42.8), open at x 197 where the bundle goes on to the J3 tie. Past x 197 no skin: loop J3 (d 12.4, y 26.2..38.6), the J3 motor front
           (to y 40.9) and the fork sheet (40.9) leave no 0.8 + 3 + 1. SPRING2_BAND=1 (default): the +y skin is cut open over the approved second J2
           spring (hull of 30 mm wide strips A'(q2) -> B' over q2 -10..186): x 52..136, z 127..181 at x 52, 126..157 at B' (x 121).
  TOP      x 48 .. 211 (at q3 +5 the forearm cover's rear wall edge is at (213.8, 208.8): 2.5 above the web, needs 4.0). Notch at the -y edge for
           the J2 loop (above), cut-back at the +y front corner for loop J3.
  BOTTOM   x 68 (rail 52) .. round the J3 end as a shoe up to z 136.2 (under KP_J3B). A 0.65 groove x 170..187 clears the forearm cover's fork
           corner at park (rev 1: 1.68 at x 178.5 -> 2.2 hand).
  REAR     B1 lip (y 26.9..33.25, corners r 64.8 about J2): everything with y > 24.9 is cut by the lip rectangle at q2 -10 and q2 186, grown 2.
Pieces: CV2_out = top + the +y side + a bottom rail (y > 16); CV2_in = the -y side + bottom + shoe + the -y top edge. Seams: top y -29.5, bottom y 16,
both zipped with alternating 0.8 x 5.5 tongues (4 top, 6 bottom), so each half holds the other's edge down. Each half must be ONE solid (D22).
Fixings (existing taps only, TAPS.md): CV2_out T04 (+ T05 when SPRING2_BAND=0 or T05_EAR=1: T05 lies 9.7 from the spring line at q2 35, inside
the band); CV2_in T07 + T06. T06 sits under the hub cover: its seat is thinned to 0.8 (M3 x 6), head top y -40.45 = 1.55 from the hub cover end
-> the hub cover must end at y <= -42.45 (soap_shoulder.py YH1 -42.0 -> -42.5) for 2.0. USE_T06=0 drops it (the rear of CV2_in is then held by tongues only).
Fit: CV2_out slides on along -y at home; CV2_in along +y with the elbow near q3 -90 (fork leg forward) and the hub cover CV1_hub off.
Env: RENDER=0 skips renders; CQW = path of cadquery-workshop; CHECK=0 skips the sweeps; SLIDE=0 skips the slide-off check; SPRING2_BAND, T05_EAR,
USE_T06, TLIP; SPRING_POD=1 = old pod over the old spring-2 coil (fit NOT worked, off); OWNONLY=1 = build + STEPs + own / shrink / post-B block, exit 0 (json has pass_own_only, no 'verdict').
Run: python soap_upperarm.py
KEEPOUT_R8=1: loads ../../v2_arm_r14/diag/astra_triage/r8_postb_mount/r8_m4_heads_envelope.step (r8 / r9 mount study, NOT final) as a link-2 body and
reports its gap to both halves (need 0.5, VERDICT keepout_r8_ge_0p5; file missing = not run = False). No geometry is cut for it.
Out: out/soap/CV2_out.step, CV2_in.step, soap_upperarm.json, CV2_*.png
12-15 (arm owner, Astra r9 #11: "post B head to CV2_in 0.167, max head grown 0.25 touches, 0.14 mm3"): that was measured on out/cloud2/out/soap/CV2_in.step,
built on arm 9a45760c with the head top at y -47.45 (PBS .187). PBS .250 moved the head to -49.05 and the blister follows the head (it is sized from
P['h_PB']): cavity r 7.8, end y -51.1, inner corner round 2.2 about (r 5.6, y -48.9). Old STEP: corner centre y -47.3, head corner (r 6.635, y -49.05)
-> 2.2 - hypot(1.035, 1.75) = 0.167. This file (hand, cloud to confirm): model head r 6.5 -> 2.2 - hypot(0.9, 0.15) = 1.288 (cloud4 / 10 read 1.26);
max head dk 13.27 -> 1.154; max head grown 0.25 along -y -> 2.2 - hypot(1.035, 0.40) = 1.090 (need 0.5); axial 2.05 / 1.80, radial 1.165. No relief added.
The own gate (below) now has a VERDICT, exempts only the boss seats (not every cover point in line with a tap), and prints worst points + exact distances."""
import os, sys, json, math, time
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'soap'); os.makedirs(OUT, exist_ok=True)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
KIT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'cloud_jobs', 'v2_arm_spring2', 'out'))
SPRING_POD = int(os.environ.get('SPRING_POD', '0')); RENDER = int(os.environ.get('RENDER', '1')); CHECK = int(os.environ.get('CHECK', '1'))
SLIDE = int(os.environ.get('SLIDE', '1')); OWNONLY = int(os.environ.get('OWNONLY', '0'))
if OWNONLY: CHECK, RENDER = 1, 0
RENDER_ONLY = int(os.environ.get('RENDER_ONLY', '0'))         # rev 8: 1 = build the halves (STEPs are rewritten) + renders, no checks / sweeps (the STEPs cannot be reused without the build's trim bodies)
if RENDER_ONLY: CHECK, RENDER = 0, 1
RAIL13 = int(os.environ.get('RAIL13', '0')); HORN13 = int(os.environ.get('HORN13', '0')); SHOE13 = int(os.environ.get('SHOE13', '0')); HOOD13 = int(os.environ.get('HOOD13', '0')); TIP13 = int(os.environ.get('TIP13', '0'))   # rev 13 deletions (header S1..S5): 1 = keep the rev 12 feature
T06BLUNT = int(os.environ.get('T06BLUNT', '1')); T07WASH = int(os.environ.get('T07WASH', '0')); T05REC = float(os.environ.get('T05REC', '4.65'))   # rev 13 (S6 / S7 / S8): 0 / 1 / 5.05 = rev 12
YFK_IN = float(os.environ.get('YFK_IN', '0.3')); FORK_OVER = tuple(float(v_) for v_ in os.environ.get('FORK_OVER', '6').split(',') if v_.strip()); FRSS_NEED = float(os.environ.get('FRSS_NEED', '2.0')); FRSS_OVER = int(os.environ.get('FRSS_OVER', '1'))   # rev 14 (R1 / R2): fork trim plane this far inside the bar wall face (-0.2 = rev 13); overshoot elbow angles added to the fork keep-out (empty = rev 13); need of the displaced-sheet check (1.5 = rev 13); + the overshoot angles in its rows (0 = rev 13)
TT_ = 0.6; SQ14 = int(os.environ.get('SQ14', '1')); NREL14 = float(os.environ.get('NREL14', '2.0')); TONGREL = float(os.environ.get('TONGREL', '0')); T07START = float(os.environ.get('T07START', '0.15'))   # rev 14 (R3 / R4 / R5 / R6): square top-skin ends (0 = rev 13); relief radius at the two hood-mouth corners of the notch (0 = rev 13); top tongues thinned from below by this much: DEFAULT 0 = OFF = rev 13's 0.6 tongues (coordinator 12-17: the shrunk gap already passes its 1.0 rule; no thinner plastic for it). 0.2 is the trial value; T07 starting torque N m (text only)
FRSS_KEY = 'fork_sheet_at_minus_rss_ge_' + ('2' if abs(FRSS_NEED - 2.0) < 1e-9 else ('%g' % FRSS_NEED).replace('.', 'p'))
REV14 = {}
FRONT_LIP = int(os.environ.get('FRONT_LIP', '0'))             # rev 8 (F4): 0 = no lip under the fork sheet (the 3.00 room cannot be held: +- 1.16 RSS); 1 = rev 7
NOTCH_ROUND = int(os.environ.get('NOTCH_ROUND', '0'))         # rev 8 (F8): R 2 on the -y skin outline corners round the J2-loop notch, if the kernel takes it
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; GRIP_REAL = g['GRIP_REAL']
import hashlib; MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script soap_upperarm.py md5', SMD5, 'rev 14 (rev 13 + removals: fork trim y %+.1f, fork keep-out incl. elbow %s, square top-skin ends, notch corner relief, top tongues %s; displaced fork sheet gated at %g)' % (-38.0 + YFK_IN, list(FORK_OVER), ('%.1f thick as rev 13' % TT_) if TONGREL <= 0 else ('TRIAL %.1f thinner' % TONGREL), FRSS_NEED), flush=True)

# >>> pure geometry (numpy / math only: this block is exec'd alone for the hand checks, with g = {})
def gv(k, dflt):
    v = g.get(k, dflt); return float(v) if isinstance(v, (int, float)) else float(dflt)
SPRING2_BAND = int(os.environ.get('SPRING2_BAND', '0'))   # rev 5: default 0 = closed +y wall + T05 (spring 2 withdrawn). 1 = open zone on the +y face over the second J2 spring line (rev 2..4)
T05_EAR = int(os.environ.get('T05_EAR', '0'))             # with the band: keep T05 on a small ear reaching 10.5 into the band edge (needs the spring team's OK)
USE_T06 = int(os.environ.get('USE_T06', '1'))             # T06 with a 0.8 seat under the hub cover (hub cover must end at y <= -42.45)
Z2 = gv('Z2', 162.2); X3 = gv('X3', 264.0); J2 = (0.0, Z2); J3 = (X3, gv('Z3', Z2))
HB = gv('HB', 44.07); WI = gv('wi0', -38.0); WO = gv('wo1', 23.9)            # box half height, wall outer faces
FI1 = gv('fi1', -41.0); FO0 = gv('fo0', 40.9)                                # forearm fork sheets, inner faces
XWE = gv('XWE', 248.0)                                                       # bottom web end (arm team: 248 -> 243.5; always read from the arm)
R3 = gv('R3', 44.0); XB0 = gv('XB0', X3 - R3); KE = gv('KE', 70.0); Z4 = gv('Z4', 292.2); HF = gv('HF', 44.0)   # forearm wall outline (EAR hull)
LX1 = gv('LX1', 50.0); ZLP = gv('ZLP', 121.0); LP0 = gv('lp0', 26.9)         # B1 lip: half length, top, inner face
T = 0.8                        # wall
RE = 7.0                       # soft edge radius
AIR = 2.13                     # top / bottom air to the webs (0.8 tongue + 0.1 play + 1.23)
HZ = HB + AIR + T              # half height of the bar (47.0)
YO, YI = WO + 4.4 + T, WI - 4.4 - T      # outer side faces 29.1 / -43.2
LIPGAP = float(os.environ.get('LIPGAP', '1.4'))          # rev 12 (independent review 2): the lip stands 1.4 off the bar wall (rev 2..11: 1.2 = exactly the own-link need, 0.00 margin). The hub cover mouth is at y -42.8 (jobs 50 / 59): 2.6 left. LIPGAP=1.2 restores rev 11
TLIP = float(os.environ.get('TLIP', '0.8')); YL0 = WI - LIPGAP; YL1 = YL0 - TLIP   # lip under the hub cover / fork sheet: y -39.4 .. -40.2 (rev 11: -39.2 .. -40.0)
SEAT = 2.0; SEAT6 = float(os.environ.get('SEAT6', 0.86))   # rev 11 (C): T06 floor 0.86 (was 0.8: under two lines)
#      # boss thickness under the head: ISO 7380 M3 x 8 (tip 1.25 past the 4.75 wall); T06 0.8 (rev 7: also M3 x 8, tip 2.45 past the wall; was M3 x 6)
XA = 20.0                      # construction rear of the form
XRB = 48.0                     # rear end of the top (r 67 about J2 at the skin: clear of the yoke cheek r 66 / J2 can r 60 when a half slides off)
XRBI = 68.0                    # rear end of the bottom of CV2_in (yoke inboard cheek is straight x +-66 below J2)
XRBO = float(os.environ.get('XRBO', '52.2'))   # rear end of everything with y > 24.9 (outboard cheek B1o r 50 / x +-50). rev 13 (S9): 52.2 (52.0 read 2.000 to the cheek in job 61)
Q2 = (-10.0, 186.0); Q3 = (-181.5, 5.0)
RHUB = 72.0; YHUB = -42.0; MH = float(os.environ.get('MH', '2.2')); ML = float(os.environ.get('ML', '2.2'))   # rev 12 (independent review 2): keep-out margins 2.2 round the hub cover's sweep (MH) and the yoke plate / lip sweep (ML); rev 11: 2.0 = exactly the need, both rows read 2.00. Only material is removed
# shoulder hub cover CV1_hub: tombstone R 72 about J2, open end at y -42; keep-out margin
RLIP = 66.6                    # rear lip inner radius about J2
MF = float(os.environ.get('MF', '2.2')); RFL = 45.0   # fork sheet keep-out margin (lateral); front lip ends on this radius about J3. rev 13 (S7): 2.2 (2.0 = the need with 0.00 margin, as MH / ML were); only material is removed, the riser moves with it
YB1 = LP0 - ML                 # skin with y above this is cut by the B1 lip sweep. rev 13 (S9): LP0 - ML (was a hard-coded 2.0: the job 61 yoke row read 2.000 at y 24.9)
XTOP = 211.0; ZTOPE = Z2 + HZ - RE       # top end (CV3 rear wall edge at q3 +5: x 213.8, z 208.8)
XPY = 197.0                    # +y face / blister end (loop J3 from x 207, bundle to the J3 tie)
YSB = 16.0; YST = -29.5; YTR = YI + RE; XH = 88.0   # seams: bottom, top; behind XH the top of CV2_out runs to YTR (the hub keep-out leaves nothing of CV2_in there)
ZFR = Z2 - 26.0                # shoe front arc stops here (KP_J3B from z 139.5)
TIE = (150.0, 183.0); _B = (106.0, 212.0)                                      # J2 loop tie on the -y wall; where the loop crosses the top edge (cable model)
_L = math.hypot(_B[0] - TIE[0], _B[1] - TIE[1]); UL = ((_B[0] - TIE[0]) / _L, (_B[1] - TIE[1]) / _L); NL = (-UL[1], UL[0])
def st(s, t): return (TIE[0] + s * UL[0] + t * NL[0], TIE[1] + s * UL[1] + t * NL[1])    # loop frame: s along the loop from the tie, t across (+ = down / back)
RHD = 13.3; YHD = -57.0        # hood: outer radius, outer face (cable surface y -52.7, 3.5 air)
HOOD = (st(8.0, 2.0), (164.5, 172.5))
# notch for the moving J2 loop, loop frame (s, t): cable centres with y > -53.5 lie in t -18..+6 (s 7..55); +- 9.7 (r 6.7 + 3) and the hood width at s 6
NOTCH_T = float(os.environ.get('NOTCH_T', 14.6)); NOTCH_X0 = 87.5; NOTCH_Z0 = Z2 + HZ - 5.0   # rev 11 (B1): rear edge t (rev 10: 16.5; the loop keep-out at 3.0 reaches t 13.7). Rear end: the notch stops at x NOTCH_X0 (0.5 inside the x < XH top-edge cut, so no fin is left between them; rev 10: ran on to s 80 = x 80.5 on the top edge)
_sn = (NOTCH_Z0 - TIE[1] - NOTCH_T * NL[1]) / UL[1]; _p4 = st(50.0, -27.0)                    # where the rear edge reaches z 204.2 (CV2_in's top edge behind the notch): s 60.7, x 91.3
NOTCH = [st(6.0, 2.0 - RHD), st(28.0, -11.5), st(40.0, -18.0), _p4, (NOTCH_X0, _p4[1]), (NOTCH_X0, NOTCH_Z0), st(_sn, NOTCH_T), st(24.0, NOTCH_T), st(6.0, 2.0 + RHD)]
if not HOOD13: NOTCH = [st(6.0, 2.0 - RHD - 2.4), st(28.0, -11.5), st(40.0, -18.0), _p4, (NOTCH_X0, _p4[1]), (NOTCH_X0, NOTCH_Z0), st(_sn, NOTCH_T), st(30.0, NOTCH_T), st(6.0, 2.0 + RHD + 2.4)]   # rev 13 (S4): the two corners at the hood mouth (s 6) sit 2.4 OUTSIDE the hood's side faces (t 2 -+ 13.3), so the R 2 corner rounds of the outline lie in the flat skin beside the hood and the hood wall is cut by the straight s = 6 line alone (square end). rev 12: the corners sat ON the hood's faces: the R 2 round ran tangent into the hood's end round and left a feather of hood wall (0.0 .. 0.1 thick at s 6.4 .. 10 on both sides; job 61 STL: (134.4, -47.4, 175.1) and (150.2, -47.8, 196.5))
RBL = 10.6; YBL = 42.8         # +y blister: outer radius, outer face (bundle d 12.4 at y 32.4: surface 38.6, 3.4 air)
BLIS = ((169.0, 153.8), (197.0, 135.2))
LJ3 = [(199.5, 190.0), (178.0, 213.5), (270.0, 213.5), (270.0, 190.0)]; YLJ3 = 22.7   # loop J3 next to the +y top edge (centres x >= 207 - 0.9 (z - 192), y 32.4)
XRR2 = float(os.environ.get('XRR2', '201.0')); ZRR2 = 124.5; ZPB = Z2 - HZ + RE + 0.4; XHORN = 57.0; XTIP = 137.5   # rev 13: with RAIL13=1 the round ends at 201 (Astra 61: 'J3 tie to Y' 3.001 at elbow -182.5 with 202, 3.33 with 201). Default RAIL13=0: no rail, no round; the +y wall ends at ZPB 122.6 (0.4 above where the round began, 2.0 under the blister's lowest point). rev 12 text:   # rev 12: CV2_out's bottom outer edge round (y > 22.1, z 115.2 .. 122.2) ends at x 202, not 233: with the cable check's pose hole closed, the elbow cable loop ('loop J3', d 12.4) at elbow -181.5 was 1.18 INSIDE this round (x 206..233) and 'J3 tie to Y' 1.83 from it.
# numpy on the job 60 mesh with the strip removed: end at 206 -> 2.98 / 2.88; 203 -> 4.13 / 3.77; 200 -> 4.13 / 5.01 (the 4.13 is then the flat rail's edge at y 22.1, x 234); 202 chosen: both about 4.1 (sampled, need 3: margin about 1). At -165 the loop stays 6.5 clear.
# What shows: the bar's bottom outer corner (a 7 x 7 mm round strip of bare metal) from x 202 to 233, 31 mm more than rev 11 (which was bare from 233 to 243.5). No side skin stood above it there. Only material is removed. XRR2=233 restores rev 11.
XRR = 233.0                    # rev 4: CV2_out's bottom-rail edge round (y > YO - RE) ends here: CV3_out's cheek rim (r 50.4 about (268.4, 162.2)) is in its +y path further forward
QS3 = -24.0; QS3L = -20.0      # rev 4: CV2_in service pose q3; the front lip is cut clear of the fork outline at QS3L grown 1.0 (shoe free for q3 > -30, lip for q3 < QS3L + 1)
XG = (170.0, 187.0); GD = 0.65           # groove in the bottom for the forearm cover's fork corner at park (x 178.5)
SP_A = (-5.5, 181.4); SP_B = (121.0, 141.2); SP_W = 15.0                       # second J2 spring: post A' (link 1), post B' (link 2), half band width
TAPS = dict(T04=(166.9, WO, 137.1), T05=(58.93, WO, 173.13), T06=(64.93, WI, 185.13), T07=(211.93, WI, 170.13))
ACTIVE = ['T04', 'T07'] + (['T06'] if USE_T06 else []) + (['T05'] if (not SPRING2_BAND or T05_EAR) and not SPRING_POD else [])
TONG_TOP = [(138.0, 152.0, 'o'), (158.0, 172.0, 'i'), (174.0, 180.0, 'o')]                          # rev 4: CV2_out's top ends at x 182 (loop J3)     # x0, x1, whose tongue ('o' = CV2_out's tongue under CV2_in)
TONG_BOT = [] if not RAIL13 else [t_ for t_ in ((72.0, 86.0, 'i'), (96.0, 110.0, 'o'), (120.0, 134.0, 'i'), (144.0, 158.0, 'o'), (192.0, 206.0, 'i'), (216.0, 230.0, 'o')) if t_[1] <= XWE - 6.0]
def _hull(pts):
    pts = sorted(set((round(a, 4), round(b, 4)) for a, b in pts)); lo, hi = [], []
    cr = lambda o, a_, b_: (a_[0] - o[0]) * (b_[1] - o[1]) - (a_[1] - o[1]) * (b_[0] - o[0])
    for q in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], q) <= 0: hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]
def _arc(cx, cz, r, a0, a1, n): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
def rot2(p, c, a):
    """point p turned by a deg about c the way a joint about (0, -1, 0) turns it: +x goes towards +z"""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); x, z = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - z * sa, c[1] + x * sa + z * ca)
def fork_poly(m):
    """forearm wall (ear) outline at home grown by m: J3 disc + rear edge + front tangent edge; above the body bottom it is only a superset"""
    return _hull(_arc(J3[0], J3[1], R3 + m, 0, 360, 72)[:-1] + [(XB0 - m, Z4 + HF + 10.0), (X3 + KE + 1.5 * m, Z4 - HF - m), (X3 + KE + 1.5 * m, Z4 + HF + 10.0)])
def hub_poly(m):
    """shoulder hub cover outline in link 1 (tombstone R 72 about J2, straight sides down) grown by m"""
    return _arc(0.0, Z2, RHUB + m, 0, 180, 48) + [(-(RHUB + m), Z2 - 95.0), (RHUB + m, Z2 - 95.0)]
def lip_poly(m):
    """B1 lip outline in link 1 (x +-50, top z 121, down) grown by m"""
    return [(-(LX1 + m), ZLP + m), (LX1 + m, ZLP + m), (LX1 + m, Z2 - 120.0), (-(LX1 + m), Z2 - 120.0)]
def band_poly():
    """keep-out of the second J2 spring in the link-2 frame: hull of the 2 x SP_W wide strip A'(q2) -> B' over the q2 range (A' turns by -q2 about J2)"""
    r = (SP_W + 0.1) / math.cos(math.radians(5.0))                    # 36-gon round each post position, circumscribed
    pts = _arc(SP_B[0], SP_B[1], r, 0, 360, 36)[:-1]
    for q in np.arange(Q2[0], Q2[1] + 0.01, 4.0): pts += _arc(*rot2(SP_A, J2, -float(q)), r, 0, 360, 36)[:-1]
    return _hull(pts)
BANDP = band_poly()
# <<< pure geometry
SHR = 0.004; SHR_K = 1.0 - SHR; SEAT_TOL = 0.2           # rev 3: print shrink assumed for the tolerance checks (as soap_forearm.py); seat height tolerance of the screw columns
DATUM = dict(CV2_out='T04', CV2_in='T07')                 # the round hole each half shrinks about
TT = 0.6                                                  # tongue thickness (rev 2: 0.8)
TPLAY = dict(top_o=0.20, top_i=0.32, bot_o=0.27, bot_i=0.15)   # tongue-to-skin play: seam + whose tongue. Closure with the OTHER half shrunk: 0.153 / 0.285 / 0.217 / 0.084 (see header a)
XHG = 0.4                                                 # gap at the x = XH butt between CV2_out's rear top strip and CV2_in (0.32 of shrink travel)
WALL_T = gv('TL', 4.75); ENG_NEED = 4.5; TOOL_NEED = 50.0 # link-2 wall (.187); engagement 1.5 D; free driver length along the axis
SCREW = {k: dict(std='ISO 7380-2 M3 x 8 A2 flanged (McMaster 97654A675)', d=3.0, L=8.0, tol=0.29, head_d=6.9, head_h=1.65, bear_d=5.74, bear_di=3.6,   # rev 7: flange dc max (bodies) / k max incl. flange / bearing face dw min / da max
                
                 tool_d=4.5 if k == 'T06' else 6.0, tool='2 mm hex key: d2.5 shaft + 1.0 all round (the R 66 cheek is 2.86 from the axis)' if k == 'T06' else 'd6 driver shaft') for k in TAPS}
SERVICE = dict(CV2_out=dict(q={}, dy=1.0, off=()), CV2_in=dict(q={2: 60.0, 3: QS3}, dy=-1.0, off=('CV1_hub', 'CV3_in')))   # removal pose + direction (install = the opposite) + the neighbour covers that must be off; see header rev 4 (1)
def shr_travel(x, z, k): return SHR * math.hypot(x - TAPS[k][0], z - TAPS[k][2])
HOLE_R = dict(T05=2.0)                                    # rev 5: through-hole radius of the taps far from their half's datum (default 1.7 = d3.4). rev 6: T06 is a slot (SLOT)
SLOT = ('T06',); SLOT_R = 1.7; SLOT_M = 0.2; SLOT_L = 3.6 # rev 6 (1): U-slot 3.4 wide along datum -> tap, round end SLOT_M behind the tap, cutter to SLOT_L past it (pad edge at 2.51 / 3.38)
REC_R = dict(T04=4.8, T07=4.8 if T07WASH else 3.75, T05=T05REC, T06=4.05)   # rev 13: T07 flange only (6.9 + 0.6), T05 washer max OD 9.0 + 0.3. rev 12: 4.8 / 4.8 / 5.05 / 4.05        # rev 8: washer OD 9.0 + 0.6 (+ travel 0.455 on T05); T06 flange 6.9 + 0.6 + travel 0.591 (F-HEAD1). rev 7: 3.75 / 3.75 / 4.0 / 4.0
_REC_R7 = dict(T04=3.75, T07=3.75, T05=4.0, T06=4.0)        # rev 7: head recess radius for the d6.9 flange: 3.45 + 0.30 on the datums; 4.0 on the far taps (0.32 / 0.25 radial at either end of the travel). rev 6: 3.3 / 3.5
BOSS_R = dict(T04=5.8, T07=5.8 if T07WASH else 4.75, T05=6.05, T06=5.0)   # rev 13: T07 r 4.75 = 1.0 round the r 3.75 recess. rev 12:   # rev 11 (C): ring round the washer recess 1.0 / 1.0 / 1.0 (rev 8 / 10: r 5.7 = 0.9 / 0.9 / 0.65); T06 pad ring 0.95
SEAT_ZR = {k_: max(6.0, BOSS_R[k_] + 0.5) for k_ in BOSS_R}   # own-gate seat zone radius about the tap (T05's boss is centred 0.23 off its tap: 6.28 reach -> 6.55)
T07W = float(os.environ.get('T07W', 0.86))                # rev 11 (C): wall left between the T07 washer recess and the boss flat beside the fork sheet (rev 10: 0.68)
T04W = float(os.environ.get('T04W', 0.90))                # rev 12 (1 / 2): wall left round the T04 washer recess on the cable side, full depth (sleeve + boss ring). 0.86: wall + 0.02, cable about 3.12; 0.90: + 0.06 / 3.08
BLINER = None                                             # rev 12: the rev 8..11 liner (0.39 in rev 11) is replaced by the T04W sleeve; old text: rev 11 (C): liner inside the +y blister wall at the T04 recess: 0.39 -> 0.86 of wall (0.25 gave 0.72; 0.6 gave the bundle 2.84 in job 39)
CAP75 = int(os.environ.get('CAP75', '0'))                 # rev 12 (4): default OFF for the first print (Astra 6: 0.35 nominal air over the head, 0.6 cannot be shown). rev 11 (B3): cap disc over the bottom-seam screw hole at x 75, default was 1
_BOSS_R10 = dict(T04=5.7, T07=5.7, T05=5.7, T06=5.0)     # rev 10        # rev 8: clamp bosses r 5.7 (ring 0.9 / 0.65 round the washer recess; inside the r 6 seat zone)
_BOSS_R7 = dict(T05=5.0, T06=5.0)                           # rev 7: far taps: boss / pad radius, centred on the recess centre (default 4.5 on the tap)
BEAR_REF = math.pi * (2.85 ** 2 - 1.7 ** 2)               # 16.44 mm2: the d5.7 / d3.4 annulus the BEAR_MIN fraction refers to (threshold 7.40 mm2, kept from rev 6)
BEAR_MIN = 0.45; BEAR_ANG = 200.0; BEAR_RA = 2.5          # rev 6 (2): measured head bearing: area >= 45 % of the d5.7 / d3.4 annulus, covered angle on the r 2.5 circle >= 200 deg, at both ends of the travel
CLAMP = ('T04', 'T05', 'T07') if T07WASH else ('T04', 'T05'); SNUG = () if T07WASH else ('T07',); TORQUE_SNUG = 0.2   # rev 13 (S7): T07 on its flange alone, snug only (0.2 N m). rev 8: screws that clamp at the design torque, each on a washer; T06 is a locator
WASHER = dict(std='ISO 7089 M4 A2 washer (Bolt Depot #4514)', od_max=9.0, od_min=8.64, id_max=4.48, id_min=4.3, t=0.8, t_tol=0.1)
FLOOR = {k: SEAT - WASHER['t'] for k in CLAMP}            # printed floor under the washer (1.2): floor + washer = SEAT, so the head stays where rev 7 had it
TORQUE = 0.6; KNUT = 0.2; FPRE = TORQUE / (KNUT * 0.003); FSNUG = TORQUE_SNUG / (KNUT * 0.003)  # design torque N m, nut factor, preload N (1000); snug preload 333 N
PETG_YIELD = 40.0; BEAR_LIM = 0.6 * PETG_YIELD            # printed PETG tensile yield (Prusament PETG V0 TDS, printed specimens 39..42 MPa) x 0.6 for a sustained load = 24 MPa
for _k in CLAMP: SCREW[_k].update(bear_d=WASHER['od_min'], bear_di=WASHER['id_max'], rec_fit_d=WASHER['od_max'], washer=WASHER['std'])
FAR = ('T05', 'T06')                                      # taps far from their half's datum: hole / slot + recess allow for the shrink travel
def tap_u(k):
    """unit vector (x, z) from the half's datum tap to tap k: the way the screw moves in the printed part as it shrinks"""
    x, y, z = TAPS[k]; dk = DATUM['CV2_out' if y > 0 else 'CV2_in']; dx, dz = x - TAPS[dk][0], z - TAPS[dk][2]; L = math.hypot(dx, dz); return (dx / L, dz / L) if L > 0 else (1.0, 0.0)
HOFF = {k: shr_travel(TAPS[k][0], TAPS[k][2], DATUM['CV2_out' if TAPS[k][1] > 0 else 'CV2_in']) / 2.0 for k in FAR}   # hole + recess centre set this far AWAY from the datum (half the shrink travel): T06 0.30, T05 0.23
def hole_c(k):
    """centre (x, z) of tap k's round through-hole (T05) and head recess (T05, T06) in the printed part: mid shrink travel"""
    x, y, z = TAPS[k]
    if k not in HOFF: return x, z
    ux, uz = tap_u(k); return x + HOFF[k] * ux, z + HOFF[k] * uz
LEAD = 0.3                                                # rev 5: tongue tip lead-in (45 deg)
SPRING2_KIT = int(os.environ.get('SPRING2_KIT', '0'))    # rev 4 (A): 0 = the spring-2 kit (on hold, withdrawn STEPs) is not loaded and not gated; 1 = bodies in every check

def ybox(x0, x1, z0, z1, y0, y1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def ycyl(cx, cz, r, y0, y1): return cq.Workplane('XZ').center(cx, cz).circle(r).extrude(-(y1 - y0)).translate((0, y0, 0))
def yprism(pts, y0, y1): return cq.Workplane('XZ').polyline([(float(a), float(b)) for a, b in pts]).close().extrude(-(y1 - y0)).translate((0, y0, 0))
def capsule(p0, p1, r, y0, y1):
    """slot in x-z (true arcs, so its end face can be filleted) from y0 to y1"""
    (x0, z0), (x1, z1) = p0, p1; L = math.hypot(x1 - x0, z1 - z0); ux, uz = (x1 - x0) / L, (z1 - z0) / L; nx, nz = -uz, ux
    w = (cq.Workplane('XZ').moveTo(x0 + nx * r, z0 + nz * r).lineTo(x1 + nx * r, z1 + nz * r).threePointArc((x1 + ux * r, z1 + uz * r), (x1 - nx * r, z1 - nz * r))
         .lineTo(x0 - nx * r, z0 - nz * r).threePointArc((x0 - ux * r, z0 - uz * r), (x0 + nx * r, z0 + nz * r)).close())
    return w.extrude(-(y1 - y0)).translate((0, y0, 0))
def wp(shape): return cq.Workplane('XY').add(shape)
def l1(s, q2): return s.rotate((0, 0, Z2), (0, -1, Z2), -q2)            # a link-1 shape (drawn at home) seen from link 2 at q2
def nsol(s):
    try: return len(s.val().Solids())
    except Exception: return -1
BIG = 500.0
def body(d=0.0):
    """outer bar inset by d on every face"""
    hz = HZ - d; y0, y1 = YI + d, YO - d
    s = ybox(XA + d, J3[0], Z2 - hz, Z2 + hz, y0, y1).union(ycyl(J3[0], J3[1], hz, y0, y1))
    for sel in ('>Y', '<Y'):
        try: s = s.faces(sel).edges().fillet(RE - d)
        except Exception as e: print('  edge fillet failed', sel, d, e, flush=True)
    return s
def soft(o, i, sel, r):
    """round the end face of a blister (outer r, inner r - T); both or neither, so the wall stays 0.8"""
    try: return o.faces(sel).edges().fillet(r), i.faces(sel).edges().fillet(r - T)
    except Exception as e: print('  blister fillet failed', sel, e, flush=True); return o, i
def hubk(m, y0, y1):
    """hub cover swept over q2 (disc + the tombstone at both ends of the range), grown by m, as a y0..y1 slab in the link-2 frame"""
    s = ycyl(J2[0], J2[1], RHUB + m, y0, y1)
    for q2 in Q2: s = s.union(l1(yprism(hub_poly(m), y0, y1), q2))
    return s
def forkk(m, y0, y1):
    """fork sheet swept over q3 (the wall outline at both ends of the range; in between the leg only passes in front), grown by m"""
    s = ybox(X3 - 4.0, BIG, 0, BIG, y0, y1)
    for q3 in tuple(Q3) + FORK_OVER: s = s.union(wp(posed_one(yprism(fork_poly(m), y0, y1).val(), 3, {3: q3})))   # rev 14 (R2): + the overshoot angle(s) FORK_OVER (+6): the skin trim and the riser hold the outline there too
    return s
def cut14(name, sh, tool):
    """rev 14: one removal; kept only if the result is valid and has the same number of solids, else the rev 13 shape stays and a line says so"""
    try:
        r_ = sh.cut(tool); ok_ = bool(r_.val().isValid()) and nsol(r_) == nsol(sh); dv_ = sh.val().Volume() - r_.val().Volume()
        if ok_ and dv_ > -1e-6: REV14[name] = round(dv_, 2); print('REV14 %s ok: %.2f mm3 removed, valid, solids %d' % (name, dv_, nsol(r_)), flush=True); return r_
        REV14[name] = 'not used'; print('REV14 %s not used (valid %s, solids %d -> %d, removed %.2f): rev 13 shape kept' % (name, r_.val().isValid(), nsol(sh), nsol(r_), dv_), flush=True)
    except Exception as e: REV14[name] = 'failed'; print('REV14 %s failed (%s): rev 13 shape kept' % (name, str(e)[:100]), flush=True)
    return sh

outer = body(0.0); inner = body(T); print('forms', round(time.time() - t0), 's', outer.val().isValid(), inner.val().isValid(), flush=True)
shell = outer.cut(inner)

# ---- blisters (outer capsule joined on, inner capsule cut: the bar face under them opens)
hd_o = capsule(HOOD[0], HOOD[1], RHD, YHD, YI + T); hd_i = capsule(HOOD[0], HOOD[1], RHD - T, YHD + T, YI + T + 0.1)
hd_o, hd_i = soft(hd_o, hd_i, '<Y', 5.0)
bl_o = capsule(BLIS[0], BLIS[1], RBL, YO - T, YBL); bl_i = capsule(BLIS[0], BLIS[1], RBL - T, YO - T - 0.1, YBL - T)
bl_o, bl_i = soft(bl_o, bl_i, '>Y', 5.0)
_b = P['h_PB'][0].BoundingBox(); bx, bz, br, bt = (_b.xmin + _b.xmax) / 2, (_b.zmin + _b.zmax) / 2, (_b.xmax - _b.xmin) / 2, _b.ymin   # post-B shoulder-screw head on the -y face
yb = bt - 1.2 - 0.85 - T                                               # 1.3 air round the head, 2.05 over it
PBA = max(0.0, math.ceil((shr_travel(bx, bz, DATUM['CV2_in']) + 0.1 + 1.0 - 1.3) * 20 - 1e-6) / 20)   # rev 3 (c): the blister shrinks towards T07 with CV2_in (0.40 by hand): 1.0 + 0.1 must be left of the 1.3 -> + 0.2
pb_o = ycyl(bx, bz, br + 1.3 + PBA + T, yb, YI + T); pb_i = ycyl(bx, bz, br + 1.3 + PBA, yb + T, YI + T + 0.1)
pb_o, pb_i = soft(pb_o, pb_i, '<Y', 3.0)
shell = shell.union(hd_o).union(bl_o).union(pb_o).cut(hd_i).cut(bl_i).cut(pb_i)
print('blisters', round(time.time() - t0), 's solids', nsol(shell), 'post B head', [round(v, 2) for v in (bx, bz, br, bt)], flush=True)

if SPRING_POD:   # OLD option, fit not worked: plain pod over the old spring-2 coil envelope (x 8.6..115, y 52..78, z 120..204)
    def pod(d):
        hz = HZ - d; s = ybox(0.0, 118.0 - d, Z2 - hz, Z2 + hz, YO - 3.0 + d, 81.8 - d).union(ycyl(J2[0], J2[1], hz, YO - 3.0 + d, 81.8 - d))
        try: s = s.faces('>Y').edges().fillet(RE - d)
        except Exception as e: print('  pod fillet failed', d, e, flush=True)
        return s
    shell = shell.union(pod(0.0)).cut(pod(T)); YB1H = 51.0; print('  !! SPRING_POD=1: old option, not reworked for rev 2', flush=True)
else: YB1H = BIG

# ---- trims
shell = shell.cut(ybox(-BIG, XRB, 0, BIG, -BIG, YB1H))                              # REAR
shell = shell.cut(ybox(-BIG, XRBI, 0, Z2, -BIG, YSB))                               # REAR, bottom of CV2_in
shell = shell.cut(ybox(-BIG, XRBO, 0, Z2, YSB, BIG))                                # rev 4 (2b): REAR, bottom rail of CV2_out: x 48..52 hooked the B1 lip (x <= 50) on the way off
shell = shell.cut(ybox(XRR, BIG, 0, Z2, YO - RE, BIG))                              # rev 4 (2b): the rail's edge round ends at XRR (CV3_out's cheek rim)
if XRR2 < XRR: shell = shell.cut(ybox(XRR2, XRR + 0.01, 0, ZRR2, YO - RE, BIG))          # rev 12 (coordinator 12-16): the round ends at XRR2 202 for the elbow cable loop at full fold; only the corner strip below z 124.5 is taken
lipk = ybox(-BIG, XRBO, 0, BIG, YB1, YB1H)                                          # REAR, outboard: cheek B1o + the B1 lip at both ends of q2
for q2 in Q2: lipk = lipk.union(l1(yprism(lip_poly(ML), YB1, YB1H), q2))
shell = shell.cut(lipk)
shell = shell.cut(ybox(XTOP, BIG, ZTOPE - 0.01, BIG, -BIG, BIG))                    # TOPEND (top + its edge rounds)
shell = shell.cut(ybox(J3[0], BIG, ZFR, BIG, -BIG, BIG))                            # FRONT (shoe arc stops under the keeper)
SHOE_A = -math.degrees(math.asin((Z2 - ZFR) / (HZ - T)))                             # rev 13 (S3): the angle about J3 at which the shoe's INNER face (r 46.2) meets z ZFR: -34.25 deg
if not SHOE13: shell = shell.cut(yprism([J3, (J3[0] + 60.0 * math.cos(math.radians(SHOE_A)), J3[1] + 60.0 * math.sin(math.radians(SHOE_A))), (J3[0] + 60.0, J3[1])], -BIG, BIG))   # the shoe ends on the radial plane through that point: a square 0.8 edge (the horizontal cut alone left a 56 deg knife edge, 0.45 longer at r 47)
shell = shell.cut(ybox(XPY, BIG, Z2 - HZ + RE, BIG, YO - RE, BIG))                # +YEND: face and blister mouth (the bottom rail runs on)
shell = shell.cut(ybox(XWE, BIG, 0, BIG, YSB, BIG))                                 # past the web end the shoe is all CV2_in
shell = shell.cut(yprism([(LJ3[0][0] - (ZTOPE - 0.01 - LJ3[0][1]) * (LJ3[0][0] - LJ3[1][0]) / (LJ3[1][1] - LJ3[0][1]), ZTOPE - 0.01), LJ3[1], LJ3[2], (LJ3[3][0], ZTOPE - 0.01)], -BIG, YST + 0.01))   # rev 5 (4): CV2_in's top strip (top + its edge round) ends on the same plane
shell = shell.cut(yprism(LJ3, YST, BIG))                                            # loop J3 over the +y top-front corner. rev 4 (2): from the top seam (rev 3: y > YLJ3 only), so nothing of CV2_out lies inboard of the loop in its +y path
XSQ = LJ3[0][0] - (Z2 + HZ - LJ3[0][1]) * (LJ3[0][0] - LJ3[1][0]) / (LJ3[1][1] - LJ3[0][1])   # where the loop-J3 plane meets the top skin's OUTER face: 181.934
if SQ14: shell = cut14('top skin ends squared at x %.3f' % XSQ, shell, ybox(XSQ, BIG, Z2 + HZ - T - 0.01, BIG, YTR - 0.3, YO - RE + 0.3))   # rev 14 (R3): the inclined end face (47.5 deg; inner edge at x 182.666) is cut back to the outer edge over the flat top, both halves; 0.3 into each edge round so no box face lies on a tangent edge (the round is 0.006 lower there)
_notch = yprism(NOTCH, -BIG, YST)
if NOTCH_ROUND:                                                                     # rev 9: R 2 on every corner of the notch OUTLINE, made in 2D before the cut (the rev 8 edge fillet failed)
    try:
        _nr = cq.Workplane('XZ').polyline([(float(a), float(b)) for a, b in NOTCH]).close().offset2D(-2.0).offset2D(4.0).offset2D(-2.0).extrude(-(YST + BIG)).translate((0, -BIG, 0))
        _va, _vb = _notch.val().Volume(), _nr.val().Volume()
        if _nr.val().isValid() and nsol(_nr) == 1 and abs(_vb - _va) < 0.01 * _va: _notch = _nr; print('NOTCH_ROUND ok: outline rounded R 2 in 2D, prism volume %.0f -> %.0f mm3' % (_va, _vb), flush=True)
        else: print('NOTCH_ROUND not used (valid %s, solids %d, volume %.0f vs %.0f): rev 7 outline' % (_nr.val().isValid(), nsol(_nr), _vb, _va), flush=True)
    except Exception as e: print('NOTCH_ROUND failed (%s): rev 7 outline' % str(e)[:100], flush=True)
shell = shell.cut(_notch)                                         # J2 loop notch (also opens the hood mouth)
if not TIP13: shell = shell.cut(ybox(125.0, XTIP, 200.0, BIG, -BIG, YST))   # rev 13 (S5): CV2_in's top strip begins square at x XTIP (the notch's front edge crossed the edge round at 33 deg: a pointed start x 131..141). Below z 200 this box lies inside the notch
def _nrel(i_):
    """centre (x, z) of the relief circle at notch vertex i_: 1.0 from the vertex on the bisector, on the SKIN side (away from the notch)"""
    p_, q_, r_ = NOTCH[i_ - 1], NOTCH[i_], NOTCH[(i_ + 1) % len(NOTCH)]; a_ = math.hypot(p_[0] - q_[0], p_[1] - q_[1]); b_ = math.hypot(r_[0] - q_[0], r_[1] - q_[1])
    bx_, bz_ = (p_[0] - q_[0]) / a_ + (r_[0] - q_[0]) / b_, (p_[1] - q_[1]) / a_ + (r_[1] - q_[1]) / b_; n_ = math.hypot(bx_, bz_); return q_[0] - bx_ / n_, q_[1] - bz_ / n_
NREL_C = [_nrel(0), _nrel(len(NOTCH) - 1)] if (NREL14 > 0 and not HOOD13) else []   # rev 14 (R4): the two hood-mouth corners (inside corners of the skin). With HOOD13=1 they sit on the hood's faces: no relief
for _i, (_cx, _cz) in enumerate(NREL_C): shell = cut14('notch corner relief %d r %.1f at (%.2f, %.2f)' % (_i + 1, NREL14, _cx, _cz), shell, ycyl(_cx, _cz, NREL14, YI - 1.0, YI + T + 0.5))   # through the 0.8 skin only
shell = shell.cut(hubk(MH, -BIG, YL1))                                              # HUB: nothing proud of the lip plane inside the hub cover's sweep
YFK = YL1 if FRONT_LIP else WI + YFK_IN   # rev 14 (R1): -37.7 (2.14 with the sheet 1.16 nearer; rev 10..13: WI - 0.2 = -38.2, 1.64)
#   rev 10 text:                                                # rev 10: fork trim plane y -38.2 (2.80 from the sheet face; job 40: the y -40.0 cut face touched the sheet at -RSS)
shell = shell.cut(forkk(MF, -BIG, YFK))                                             # FORK, inboard sheet
shell = shell.cut(forkk(MF, FO0 - 1.0, BIG))                                        # FORK, outboard sheet (nothing reaches it; kept as a guard)
print('trims', round(time.time() - t0), 's solids', nsol(shell), flush=True)

# ---- lips under the hub cover / fork sheet + the risers that join them to the bar face (flat-face zone only)
zf0, zf1 = Z2 - (HZ - RE), Z2 + (HZ - RE)
lip_r = hubk(MH + 0.4, YL1, YL0).intersect(ybox(XRB, BIG, Z2 - HB, Z2 + HB, YL1, YL0)).cut(ycyl(J2[0], J2[1], RLIP, YL1 - 1, YL0 + 1)).cut(ybox(-BIG, RLIP, 0, Z2, YL1 - 1, YL0 + 1))
ris_r = hubk(MH + T, YI, YL0).cut(hubk(MH, YI - 1, YL0 + 1)).intersect(outer).intersect(ybox(XRB, BIG, zf0, zf1, YI, YL0))
lip_f = forkk(MF + 0.4, YL1, YL0).intersect(ybox(100.0, X3 - 2.0, Z2 - HB, Z2 + HB, YL1, YL0)).cut(ycyl(J3[0], J3[1], RFL, YL1 - 1, YL0 + 1))
ris_f = forkk(MF + T, YI, YL0).cut(forkk(MF, YI - 1, YL0 + 1)).intersect(outer).intersect(ybox(100.0, X3 - 30.0, zf0, zf1, YI, YL0))
lip_f = lip_f.cut(wp(posed_one(yprism(fork_poly(1.0), YL1 - 1, YL0 + 1).val(), 3, {3: QS3L})))   # rev 4 (1): the lip's top corner would sit under the fork sheet at the service pose
if not HORN13: lip_r = lip_r.cut(ybox(-BIG, XHORN, Z2, BIG, YL1 - 1, YL0 + 1))    # rev 13 (S2): the lip's top rear corner (r 66.6 arc meeting z 206.27 at 49 deg, x 49.9) is cut square at x 57: all of it is inside r 72 (hypot(57, 44.07) = 72.05)
shell = shell.union(lip_r).union(ris_r).union(ris_f)
if FRONT_LIP: shell = shell.union(lip_f)
print('front lip under the fork sheet:', 'built (rev 7)' if FRONT_LIP else 'NOT built (rev 8 F4: wall-to-fork room 3.00 +- 1.16 RSS over two bent boxes; the lip needs 3.00)', flush=True)
shell = shell.cut(ybox(-BIG, XH, Z2 + HZ - 5.0, BIG, -BIG, YL1))   # rev 11 (B2): only what is proud of the lip plane (rev 3..10: to YTR, which bared the wall top for x 48..88)
#                   # stray top-edge spike between the hub keep-out and the notch
CAPB = g.get('CAPB', (75.0, 150.0, 205.0)); ZSB = gv('ZSB', Z2 - HB + 19.0)
CAPR = {x: max(4.1, math.ceil((2.85 + 1.0 + shr_travel(x, ZSB, DATUM['CV2_in']) + 0.05) * 20 - 1e-6) / 20) for x in CAPB}   # rev 3 (c): head r 2.85 + 1.0 after its own shrink travel + 0.05: r 4.5 / 4.2 / 4.1 by hand (rev 2: 4.1)
for x in CAPB: shell = shell.cut(ycyl(x, ZSB, CAPR[x], YL1 - 1.0, WI))
CAP75_AIR = round(abs(YL1) - 39.65, 2)                                               # nominal air between the cap's inner face (the lip plane) and the seam screw head top (y -39.65): 0.35
if CAP75: shell = shell.union(ycyl(CAPB[0], ZSB, CAPR[CAPB[0]] + T, YL1 - T, YL1)); print('cap over the x %g seam screw hole: r %.2f, y %.2f..%.2f, nominal air over the head %.2f' % (CAPB[0], CAPR[CAPB[0]] + T, YL1 - T, YL1, CAP75_AIR), flush=True)
#                 # bottom-seam M3 heads (to y -39.65) stand through the lip plane
print('lips', round(time.time() - t0), 's solids', nsol(shell), flush=True)

# ---- second J2 spring: open band on the +y side
if SPRING2_BAND: shell = shell.cut(yprism(BANDP, WO + 0.1, BIG))

# ---- bosses on the existing taps: d9 post from the wall to the skin, d3.4 through, d6.6 recess down to the seat
_t7 = rot2((TAPS['T07'][0], TAPS['T07'][2]), J3, -Q3[1]); D7 = XB0 - _t7[0]             # T07 axis to the fork sheet's rear edge at q3 +5 (the edge is the line x = XB0 at home): 7.18
FM7 = round(D7 - REC_R['T07'] - T07W, 3) if T07WASH else MF                              # rev 13 (S7): no flat: the boss is trimmed like the skin (MF from the fork outline), which does not touch it (7.181 - 4.75 = 2.431). rev 12: flat margin that leaves T07W round the recess: 1.52
_ba, _bb = BLIS; _bl = math.hypot(_bb[0] - _ba[0], _bb[1] - _ba[1]); D4 = abs((TAPS['T04'][0] - _ba[0]) * (_bb[1] - _ba[1]) - (TAPS['T04'][2] - _ba[1]) * (_bb[0] - _ba[0])) / _bl   # T04 axis to the blister axis: 15.07
_t4f = ((TAPS['T04'][0] - _ba[0]) * (_bb[0] - _ba[0]) + (TAPS['T04'][2] - _ba[1]) * (_bb[1] - _ba[1])) / _bl; _f4 = (_ba[0] + _t4f * (_bb[0] - _ba[0]) / _bl, _ba[1] + _t4f * (_bb[1] - _ba[1]) / _bl)   # foot of the T04 axis on the blister axis
U4 = ((_f4[0] - TAPS['T04'][0]) / D4, (_f4[1] - TAPS['T04'][2]) / D4)                   # unit vector (x, z) from the T04 axis towards the blister axis = towards the cable bundle
R4S = REC_R['T04'] + T04W                                                               # rev 12: sleeve / cable-side ring radius about the T04 axis (5.70)
print('T07 %s: axis to fork edge at q3 %+g %.3f, boss trim margin FM7 %.3f (gate %s), flat wall parameter %.2f (used with T07WASH=1 only) | T04: axis to blister axis %.3f, cavity wall alone would leave %.3f; rev 12 sleeve r %.2f leaves T04W %.2f at every depth; sleeve stands %.3f into the cavity on the centre line' % ('flat' if T07WASH else 'round boss, no flat (rev 13)', Q3[1], D7, FM7, FRSS_KEY, T07W, D4, D4 - REC_R['T04'] - (RBL - T), R4S, T04W, max(0.0, R4S - (D4 - (RBL - T)))), flush=True)
_q3x = [q_ / 10.0 for q_ in range(0, int(Q3[1] * 10) + 1)]; _g7 = {q_: round(XB0 - rot2((TAPS['T07'][0], TAPS['T07'][2]), J3, -q_)[0] - ((REC_R['T07'] + T07W) if T07WASH else BOSS_R['T07']), 3) for q_ in _q3x}; _q2mm = max([q_ for q_ in _q3x if _g7[q_] >= 2.0] or [None], key=lambda v_: -1 if v_ is None else v_)
if not T07WASH:
    print('RETIRED in rev 13: the 1.0 / 1.5 fork-sheet exemption. T07 has no washer (recess r %.2f, round boss r %.2f, no flat): boss edge to the fork sheet edge %.3f at elbow %+g, %.3f at elbow 0 (hand, x-z plane; need 2.0); fork keep-out MF %.2f. B3u / B3c are gated at 2.0.' % (REC_R['T07'], BOSS_R['T07'], _g7[Q3[1]], Q3[1], _g7[0.0], MF), flush=True)
    print('DECLARED EXCEPTION (band, rev 13; proposed by the cover author after Astra 61 finding 2, coordinator message 12-16 night; not a user decision): T07 is tightened SNUG ONLY, %.1f N m (preload %d N at K %.1f), not the %.1f N m design torque: under the flange alone (dw 5.74 on da 3.6 = 15.70 mm2) %d N would be %.1f MPa against the %.0f MPa limit; %.1f N m gives %.1f MPa; the limit is reached at %.3f N m' % (TORQUE_SNUG, round(FSNUG), KNUT, TORQUE, round(FPRE), FPRE / 15.698, BEAR_LIM, TORQUE_SNUG, FSNUG / 15.698, BEAR_LIM * 15.698 * KNUT * 0.003), flush=True)
else: print('DECLARED EXCEPTION to the general 2 mm rule for parts that move against each other: the forearm fork sheets (B3u / B3c) are gated at 1.0 nominal (lip design, rev 3: wall-to-fork room 3.00 = 1.2 + 0.8 + 1.0) and at ' + ('%g' % FRSS_NEED) + ' with the sheet moved 1.16 towards the bar (rev 9 / 10: 1.5; rev 14: FRSS_NEED). At the T07 boss flat: %.3f at elbow %+g (hand, x-z plane), %.3f at elbow 0; 2.0 or more only for elbow <= %s deg. 2.0 at %+g is NOT possible: axis to sheet edge %.3f < recess %.1f + wall 0.84 + 2.0 = %.2f. Author exemption, no user decision on file.' % (FM7, Q3[1], _g7[0.0], _q2mm, Q3[1], D7, REC_R['T07'], REC_R['T07'] + 0.84 + 2.0), flush=True)
for k in ACTIVE:
    x, y, z = TAPS[k]; sg = 1 if y > 0 else -1; ysk = YO if sg > 0 else YI
    xb, zb_ = hole_c(k) if k in BOSS_R else (x, z); rb = BOSS_R.get(k, 4.5)   # rev 7: T05 / T06 r 5.0 about the recess centre; T04 / T07 r 4.5 about the tap
    if k == 'T06':                                                      # under the hub cover: pad in the lip plane only, trimmed to the lip's inner radius
        b = ycyl(xb, zb_, rb, YL1, y).cut(ycyl(J2[0], J2[1], RLIP, YL1 - 1, y + 1))
    else:
        y0, y1 = sorted((y, ysk)); b = ycyl(xb, zb_, rb, y0, y1)
        if k == 'T04':                                                  # rev 12 (2): on the half that faces the cable bundle the ring is T04W (r 5.70), not 1.0: the r 5.8 corner at y 29.1 was the bundle's nearest point (2.99)
            _px, _pz = -U4[1], U4[0]; _far = yprism([(x + 20 * _px, z + 20 * _pz), (x - 20 * _px, z - 20 * _pz), (x - 20 * _px + 20 * U4[0], z - 20 * _pz + 20 * U4[1]), (x + 20 * _px + 20 * U4[0], z + 20 * _pz + 20 * U4[1])], y0 - 1.0, y1 + 1.0)
            b = b.cut(_far).union(ycyl(x, z, R4S, y0, y1))
        b = b.intersect(outer)
        if k == 'T07' and T07WASH: b = b.cut(forkk(FM7, -BIG, y + 1.0))   # rev 13: no flat without the washer (round boss r 4.75, 2.431 from the sheet edge)   # rev 11: flat FM7 from the fork outline, so that T07W of wall is left (rev 10: 1.7 / 0.68)
#            # rev 10: boss rim flat 1.7 beside the fork outline at q3 +5 (r 5.7 left 1.48: under the new 1.5 gate); 0.68 of wall left round the recess there
        if k == 'T05' and SPRING2_BAND:                                 # ear: skin disc + neck up to the strip above the band
            b = b.union(ycyl(x, z, 7.5, YO - T, YO)).union(ybox(x - 7.5, x + 7.5, z, z + 18.0, YO - T, YO).intersect(outer)).cut(lipk)
    shell = shell.union(b)
# BLINER is set with the boss radii above (rev 11: 0.39; rev 9 / 10: 0.25)
#                                                             # rev 9: was 0.6 (job 39: bundle 2.84 < 3)
if 'T04' in ACTIVE:                                                         # rev 12 (1): SLEEVE round the T04 washer recess inside the +y blister: r R4S about the tap, from the skin up, inside the blister's outer form (its R 5 end round included), so T04W of wall is left at EVERY depth until the recess leaves the form (rev 8..11: a liner on the cavity wall that stopped at YBL - 5: 0.47 above it)
    _x4, _y4, _z4 = TAPS['T04']; shell = shell.union(ycyl(_x4, _z4, R4S, YO - T, YBL).intersect(bl_o))
for k in ACTIVE:
    x, y, z = TAPS[k]; sg = 1 if y > 0 else -1; seat = SEAT6 if k == 'T06' else SEAT
    xh, zh = hole_c(k)                                                  # rev 5 (1 / 3): T06 / T05 d4.0, centre pre-set against the shrink travel; T04 / T07 (datums) d3.4 on the tap
    y0, y1 = sorted((y - sg * 1.0, y + sg * 30.0))
    if k in SLOT: ux, uz = tap_u(k); shell = shell.cut(capsule((x - SLOT_M * ux, z - SLOT_M * uz), (x + SLOT_L * ux, z + SLOT_L * uz), SLOT_R, y0, y1))   # rev 6 (1): U-slot, open through the pad edge on the J2 side
    else: shell = shell.cut(ycyl(xh, zh, HOLE_R.get(k, 1.7), y0, y1))
    y0, y1 = sorted((y + sg * FLOOR.get(k, seat), y + sg * 30.0)); shell = shell.cut(ycyl(xh, zh, REC_R.get(k, 3.3), y0, y1))   # rev 8: clamp screws: down to the 1.2 floor under the washer   # rev 6 (3): r 3.5 for T05 / T06

if T06BLUNT and 'T06' in ACTIVE:                                            # rev 13 (S6): blunt the two ends of T06's open ring. Sector about the recess centre, 66 deg either side of the direction to J2, from the floor's top face outwards: one radial cut face at each end, where the ring is whole (0.95)
    _xc, _zc = hole_c('T06'); _aj = math.degrees(math.atan2(J2[1] - _zc, J2[0] - _xc)); T06_CUT = (round((_aj - 66.0) % 360.0, 2), round((_aj + 66.0) % 360.0, 2))
    shell = shell.cut(yprism([(_xc, _zc)] + [(_xc + 8.0 * math.cos(math.radians(_aj + a_)), _zc + 8.0 * math.sin(math.radians(_aj + a_))) for a_ in (-66.0, -44.0, -22.0, 0.0, 22.0, 44.0, 66.0)], YL1 - 1.0, TAPS['T06'][1] - SEAT6))
    print('T06 ring ends cut on radial lines at %s deg about the recess centre (direction to J2 %.2f deg); floor %.2f kept whole' % (T06_CUT, _aj % 360.0, SEAT6), flush=True)
else: T06_CUT = None
# ---- groove in the bottom at the forearm cover's fork corner (park): skin raised GD over XG, end walls keep it one sheet
zb = Z2 - HZ; yg0, yg1 = YTR - 3.0, YO - RE + 3.0
shell = shell.cut(ybox(XG[0], XG[1], 0, zb + GD, yg0, yg1))
shell = shell.union(ybox(XG[0] - T, XG[1] + T, zb + GD, zb + GD + T, yg0, yg1))
for x0 in (XG[0] - T, XG[1]): shell = shell.union(ybox(x0, x0 + T, zb, zb + GD + T, yg0, yg1))
if not RAIL13: shell = shell.cut(ybox(-BIG, BIG, 0, ZPB, YSB, BIG))   # rev 13 (S1): CV2_out's bottom rail and bottom outer edge round are gone, whole length: everything outboard of the bottom seam (y >= 16) below z ZPB. The +y wall ends in one plain edge at ZPB; CV2_in's bottom skin ends at y 16 (free edge, no tongues)
shell = shell.clean(); print('shell', round(time.time() - t0), 's valid', shell.val().isValid(), 'solids', nsol(shell), flush=True)

# ---- split: CV2_out = the +y side beyond the bottom seam + the top beyond the top seam; CV2_in = the rest
OREG = ybox(-BIG, BIG, 0, BIG, YSB, BIG).union(ybox(-BIG, BIG, Z2, BIG, YST, BIG)).union(ybox(-BIG, XH, Z2 + 30.0, BIG, YTR, BIG)).union(ybox(-BIG, XH, Z2 + HB + 0.3, BIG, YL1 - 0.01, YTR + 0.01))   # rev 11 (B2): + the edge round y -40..-36.2 above CV2_in's lip top (206.27)
half_o = shell.intersect(OREG); half_i = shell.cut(OREG)
zti, zbi = Z2 + HZ - T, Z2 - HZ + T                                     # skin inner faces, top / bottom
def tongue(x0, x1, ys, sgy, top, who):
    """TT tongue rooted in its own skin on the -sgy side of the seam ys, reaching 5.5 under the other half with TPLAY to that skin (rev 2: 0.8 thick, 0.1 play)"""
    p = TPLAY[('top_' if top else 'bot_') + who]
    rl = TONGREL if top else 0.0                                          # rev 14 (R5): top tongues only, thinned from BELOW (the face towards the top web); the tip is cut back by the same amount so it keeps 0.3 after the lead-in
    if top: zr, zt_ = (zti - p - TT + rl, zti + 0.1), (zti - p - TT + rl, zti - p)
    else: zr, zt_ = (zbi - 0.1, zbi + p + TT), (zbi + p, zbi + p + TT)
    r0, r1 = sorted((ys, ys - sgy * 3.0)); a0, a1 = sorted((ys - sgy * 0.1, ys + sgy * (5.5 - rl)))
    ye = ys + sgy * 5.5; zs, sz = (zt_[1], 1.0) if top else (zt_[0], -1.0)   # rev 5 (5): lead-in on the tip edge that meets the other half's skin (skin side: above a top tongue, below a bottom one)
    li = cq.Workplane('YZ').polyline([(ye - sgy * LEAD, zs + sz * 0.02), (ye + sgy * 0.02, zs + sz * 0.02), (ye + sgy * 0.02, zs - sz * LEAD)]).close().extrude(x1 - x0 + 0.2).translate((x0 - 0.1, 0, 0))
    return ybox(x0, x1, zr[0], zr[1], r0, r1).union(ybox(x0, x1, zt_[0], zt_[1], a0, a1).cut(li))
half_i = half_i.cut(ybox(XH, XH + XHG, Z2 + 30.0, BIG, YTR, YST)).cut(ybox(XH, XH + XHG, Z2 + HB + 0.3, BIG, YL1 - 0.5, YTR))   # rev 11: the butt gap also across the edge round
#       # rev 3 (b): butt gap at x XH
for (x0, x1, who), ys, top in [(t_, YST, True) for t_ in TONG_TOP] + [(t_, YSB, False) for t_ in TONG_BOT]:
    if who == 'o': half_o = half_o.union(tongue(x0, x1, ys, -1, top, who))   # CV2_out lies on the +y side of both seams: its tongue reaches towards -y
    else: half_i = half_i.union(tongue(x0, x1, ys, +1, top, who))
half_o = half_o.clean(); half_i = half_i.clean()

# rev 11 (C, K-TWOLINE1): every wall / ring / floor at a screw seat that this script sets, nominal mm. rev 12 (3, K-PROBEDEPTH1): the probe covers the whole recess depth, all directions, every seat
TWL = {}
for _k in ACTIVE:
    if _k in CLAMP: TWL[_k + ' ring round the washer recess'] = round(BOSS_R[_k] - REC_R[_k], 2); TWL[_k + ' floor under the washer'] = round(FLOOR[_k], 2)
    elif _k in SNUG: TWL[_k + ' ring round the flange recess'] = round(BOSS_R[_k] - REC_R[_k], 2); TWL[_k + ' floor under the flange'] = round(SEAT, 2)
    else: TWL[_k + ' pad ring round the head recess (open on the slot side)'] = round(BOSS_R[_k] - REC_R[_k], 2); TWL[_k + ' floor under the head'] = round(SEAT6, 2)
if 'T07' in ACTIVE and T07WASH: TWL['T07 ring at the flat beside the fork sheet'] = round(D7 - FM7 - REC_R['T07'], 2)   # rev 13: the flat is deleted with the washer; this row goes with it
if 'T04' in ACTIVE: TWL['T04 ring + sleeve on the cable side, every depth (T04W)'] = round(T04W, 2)
TW_NEED = 0.84; PR_DR = (0.05, 0.25, 0.45, 0.65, TW_NEED); PR_NDIR = 72; PR_DY = 0.25; PR_MAX = 24.0
PR_HORN = 0 if T06BLUNT else 2   # rev 13 (S6, Astra 61 finding 7): 0 = NO ring-end exemption, every thin ray is gated, and the last probe radius is 0.84 itself (was 0.835). rev 12:                                                        # a run of at most PR_HORN thin rays (10 deg) that touches an open ray is the pointed END of an open ring (slot side, scallop edge): reported, not gated
def seat_probe(k):
    """Radial wall round the recess of seat k on the built half: at every depth (PR_DY steps from 0.1 above the floor until two depths in a row have no plastic at the recess
    edge, at most PR_MAX) and in PR_NDIR directions, a ray that finds plastic 0.05 outside the recess edge must stay in plastic to 0.835 (TW_NEED - 0.005). Rays with no
    plastic at 0.05 are OPEN (slot side, scallop where the recess leaves the form): counted, not a wall. Thin rays are GATED unless they are a ring end (PR_HORN).
    The thinnest gated ray (or, with none, the thinnest ring-end ray) is then bisected to 0.005."""
    x_, y_, z_ = TAPS[k]; sg_ = 1 if y_ > 0 else -1; h_ = (half_o if sg_ > 0 else half_i).val(); xh_, zh_ = hole_c(k); r0 = REC_R.get(k, 3.3); fl_ = FLOOR.get(k, SEAT6 if k == 'T06' else SEAT)
    def ins(r_, yy, th): return bool(h_.isInside(cq.Vector(xh_ + r_ * math.cos(th), yy, zh_ + r_ * math.sin(th)), 1e-5))
    walls = 0; opens = 0; thin = []; horn = []; none = 0; dep = 0.1; dmax = 0.0; N = PR_NDIR
    while dep <= PR_MAX and none < 2:
        yy = y_ + sg_ * (fl_ + dep); st = []
        for i_ in range(N):
            th = 2 * math.pi * i_ / N
            if not ins(r0 + PR_DR[0], yy, th): st.append(None); continue
            st.append(next((d_ for d_ in PR_DR[1:] if not ins(r0 + d_, yy, th)), 0.0))          # 0.0 = full wall; else the first radius step that is outside
        nw = sum(1 for v_ in st if v_ is not None); walls += nw; opens += N - nw
        if nw: dmax = dep; none = 0
        else: none += 1
        for i_ in range(N):
            if not st[i_]: continue                                             # open (None) or full wall (0.0)
            a_ = i_; b_ = i_
            while st[(a_ - 1) % N] and (i_ - a_) < N: a_ -= 1
            while st[(b_ + 1) % N] and (b_ - i_) < N: b_ += 1
            is_horn = (b_ - a_ + 1) <= PR_HORN and (st[(a_ - 1) % N] is None or st[(b_ + 1) % N] is None)
            (horn if is_horn else thin).append((st[i_], round(dep, 2), round(360.0 * i_ / N), round(yy, 2)))
        dep += PR_DY
    def refine(t_):
        bad, dep_, deg_, yy = t_; th = math.radians(deg_); lo = max(d_ for d_ in PR_DR if d_ < bad); hi = bad
        for _ in range(8):
            mid = (lo + hi) / 2.0
            if ins(r0 + mid, yy, th): lo = mid
            else: hi = mid
        return round(lo, 3), dict(depth_above_floor=dep_, y=yy, direction_deg_from_x_towards_z=deg_)
    e = dict(recess_r=r0, floor=fl_, rays_with_wall=walls, rays_open=opens, wall_depth_to=round(dmax, 2), rays_under_need=len(thin), ring_end_rays_not_gated=len(horn), need=TW_NEED)
    if thin: e['min_wall'], e['min_at'] = refine(min(thin)); e['thin_depth_range'] = [min(t_[1] for t_ in thin), max(t_[1] for t_ in thin)]
    else: e['min_wall'] = '>= %.3f on every gated ray' % PR_DR[-1]
    if horn: e['ring_end_min'], e['ring_end_at'] = refine(min(horn))
    e['ok'] = bool(walls > 0 and not thin); return e
RINGP = {}; EXFB0 = []
for _k in ACTIVE:
    try: RINGP[_k] = seat_probe(_k)
    except Exception as e: RINGP[_k] = dict(ok=False, error='failed: %s' % str(e)[:60]); EXFB0.append('seat wall probe ' + _k)
    print('  TWOLINE probe', _k, RINGP[_k], flush=True)
RING_OK = bool(RINGP) and all(v_.get('ok') for v_ in RINGP.values())
TWL_OK = all(v_ >= TW_NEED - 1e-9 for v_ in TWL.values())
print('TWOLINE (need 0.84 = two 0.42 lines; nominal values of this script):', TWL, '| below 0.84:', {k_: v_ for k_, v_ in TWL.items() if v_ < TW_NEED - 1e-9}, '| ok', TWL_OK, flush=True)
print('TWOLINE probe on the built halves (rev 12: every seat incl. T06, whole recess depth in %.2f steps, %d directions; a ray with plastic at the recess edge must be plastic for %.3f; open rays = slot / scallop, no wall there): min wall per seat' % (PR_DY, PR_NDIR, PR_DR[-1]), {k_: v_.get('min_wall', v_.get('error')) for k_, v_ in RINGP.items()}, '| rays under 0.84', {k_: v_.get('rays_under_need') for k_, v_ in RINGP.items()}, '| ok', RING_OK, flush=True)
RHO = dict(PETG=1.27e-3, TPU=1.21e-3, TPU_foamed=0.75e-3)
RES = dict(arm=MD5, script_md5=SMD5, rev=14, fork_trim_plane_y=YFK, front_lip=bool(FRONT_LIP), washer=dict(WASHER, on=list(CLAMP), floor=FLOOR), design_torque=dict(N_m=TORQUE, K=KNUT, preload_N=round(FPRE), petg_limit_MPa=BEAR_LIM, petg_yield_MPa=PETG_YIELD, source='Prusament PETG V0 TDS, printed specimens 39..42 MPa (ISO 527); x 0.6 sustained-load knock-down (author choice)'), boss_r={k: BOSS_R.get(k, 4.5) for k in ACTIVE}, hole_d={k: ('U-slot %g wide, open to the pad edge' % (2 * SLOT_R)) if k in SLOT else 2 * HOLE_R.get(k, 1.7) for k in ACTIVE}, recess_d={k: 2 * REC_R.get(k, 3.3) for k in ACTIVE}, recess_centre_offset_from_tap={k: round(HOFF[k], 3) for k in ACTIVE if k in HOFF}, tongue_lead_in=LEAD, spring2_kit_loaded=SPRING2_KIT, service_q3=QS3, lip_cut_q3=QS3L, material='PETG', tongue=dict(thickness=TT, play=TPLAY), butt_gap_x88=XHG, cap_hole_r=CAPR, wall=T, spring_pod=SPRING_POD, spring2_band=SPRING2_BAND, t05_ear=T05_EAR, use_t06=USE_T06, XWE=XWE, taps={k: list(TAPS[k]) for k in ACTIVE},
           screw_text='4 x ISO 7380-2 flanged M3 x 8 A2 (McMaster 97654A675). %s: + 1 ISO 7089 M4 A2 washer each on a 1.2 floor, 0.6 N m.%s T06: no washer, 0.86 floor, locator: to contact only, no thread locker' % (' / '.join(CLAMP), ''.join(' %s: no washer, 2.0 floor, SNUG ONLY %.1f N m.' % (k_, TORQUE_SNUG) for k_ in SNUG)), fork_room=dict(tolerance='3.00 +- 1.16 RSS (two 2-bend boxes at +- 0.82 each, LESSONS S-AXCHAIN1); +- 4.9 worst case', wall=WI, fork_inner=FI1, room=round(WI - FI1, 2), lip=[YL0, YL1], lip_to_wall=round(WI - YL0, 2), lip_to_fork=round(YL1 - FI1, 2)), parts={})
RES['twoline'] = dict(nominal=TWL, ring_probe=RINGP, need=0.84); RES['rev11'] = dict(notch=dict(rear_t=NOTCH_T, rear_end_x=NOTCH_X0, outline_xz=[(round(a_, 2), round(b_, 2)) for a_, b_ in NOTCH]), top_strip='CV2_out keeps its edge round to y %g for x < %g' % (YL1, XH), cap75=dict(on=bool(CAP75), r=CAPR[CAPB[0]] + T, y=[YL1 - T, YL1], nominal_air_over_head=CAP75_AIR), boss_r=BOSS_R, t07=dict(axis_to_fork_edge=round(D7, 3), flat_margin=FM7, wall=T07W), bliner='replaced in rev 12 by the T04W sleeve', seat6=SEAT6)
DECL = [('fork sheets B3u / B3c against the band: need 1.0 nominal and 1.5 with the sheet 1.16 nearer, general rule 2.0 (origin: rev 3 lip design, rev 9 / 10 gate, author; see the DECLARED EXCEPTION line above)' if T07WASH else 'T07 SNUG ONLY at %.1f N m, no washer (rev 13, author after Astra 61; see the DECLARED EXCEPTION line above). The fork-sheet exemption of rev 3..12 is retired: nominal need 2.0; rev 14: the check with the sheet moved 1.16 nearer is gated at %g too (rev 9..13: 1.5), fork trim plane y %+.2f' % (TORQUE_SNUG, FRSS_NEED, YFK)),
        'screw seats against the part they are screwed to: exempt from the 1.2 own-link need inside the seat zone (origin: K-SEATBODY1, rev 3)',
        'own metal with a half shrunk 0.4 pct about its datum hole: need 1.0, not 1.2 (origin: K-SHRINK2, rev 3; the nominal need stays 1.2)',
        'T06 locator head stands proud of its pad under the hub cover: gated by its own gap to the hub cover (need 2.0), not by head-recessed (origin: rev 6)',
        ('T05 washer does not cover the print bore in every position: reported, accepted by main 12-16, not in all_true' if T05REC >= 5.0 else 'T05 washer recess d %.1f = washer OD max 9.0 + 0.3: 0.15 radial room, not the 0.30 of F-HEAD1 (rev 13, coordinator 12-16 night after Astra 61 finding 3); the bore is now covered in every position and that row is gated' % (2 * T05REC)),
        'slide-off against cables: need 1.0 + 0.4 sampling, not 3.0 (a hand movement, not a running clearance; origin: rev 9)',
        'cable bundle in the +y blister: gated at 3.0 + %.2f on the exact value; job 61 measured 3.076 on the model polyline and Astra 61 3.059 with a finer bend (rev 13: no deletion gives it room; unchanged), so the margin over the need is under 0.1: the 0.2 asked for is NOT reached (budget 14.981 - 6.2 - 4.8 = 3.981 for 0.84 of wall + 3.0 of air). rev 14: those numbers are for the run as it was in jobs 61 / 66; the arm owner moved its middle 1.0 inboard and 0.45 up on 12-17 (cable_fast.py 242d1f09), expected about 3.26 to CV2_out; the blister wall and the T04 sleeve are NOT changed for it' % 0.02] + (['cap disc over the x 75 seam screw (CAP75=1): 0.3 of air over a screw head of the same link instead of 1.2 (origin: rev 11, author)'] if CAP75 else [])
for _i, _d in enumerate(DECL): print('DECLARED EXCEPTION %d of %d (band; a need below the general rule, with its origin):' % (_i + 1, len(DECL)), _d, flush=True)
print('margins set in rev 12 (were 0.00 in job 60): lip off the bar wall LIPGAP %.2f (need 1.2), hub cover keep-out MH %.2f (need 2), yoke plate / lip keep-out ML %.2f (need 2)' % (LIPGAP, MH, ML), flush=True)
if RAIL13: print('RAIL13=1: bottom outer edge round of CV2_out ends at x %g (rev 11: %g); bare bar corner shows from there to 243.5' % (min(XRR2, XRR), XRR), flush=True); RES['rev12_edge_round_end_x'] = min(XRR2, XRR)
else: print('rev 13: CV2_out has NO bottom rail and NO bottom edge round: the +y wall ends in one plain edge at z %.1f; no bottom-seam tongues; the bar bottom outboard of y %g and its outer corner are bare' % (ZPB, YSB), flush=True)
RES['rev13'] = dict(rail=bool(RAIL13), wall_bottom_edge_z=None if RAIL13 else ZPB, horn_cut_x=None if HORN13 else XHORN, shoe_end_deg_about_J3=None if SHOE13 else round(SHOE_A, 2), hood_notch_outside_round=not HOOD13, top_strip_start_x=None if TIP13 else XTIP, t06_ring_cut_deg=T06_CUT, t07=dict(washer=bool(T07WASH), recess_r=REC_R['T07'], boss_r=BOSS_R['T07'], torque_N_m=TORQUE if T07WASH else TORQUE_SNUG, boss_to_fork_edge_by_elbow_deg={str(k_): v_ for k_, v_ in _g7.items() if abs(k_ - round(k_)) < 1e-9}), t05_recess_d=2 * T05REC, MF=MF, XRBO=XRBO, YB1=YB1, m4_washers=len(CLAMP))
print('TIGHTENING SPEC (band, rev 14; Astra 66 item 5): inboard bar screw at the elbow end (T07, no washer): START at %.2f N m (%d N at K %.1f = %.1f MPa on 15.70 mm2) with a low-range torque driver, not an L-key by feel; ceiling %.1f N m (%.1f MPa; limit %.0f MPa at %.3f N m). Locator screw T06: to contact only. T04 / T05 (washered): %.1f N m design. No geometry depends on this line.' % (T07START, round(T07START / (KNUT * 0.003)), KNUT, T07START / (KNUT * 0.003) / 15.698, TORQUE_SNUG, FSNUG / 15.698, BEAR_LIM, BEAR_LIM * 15.698 * KNUT * 0.003, TORQUE), flush=True)
RES['rev14'] = dict(fork_trim_plane_y=YFK, fork_trim_inside_wall_face=YFK_IN, fork_keepout_elbow_deg=list(Q3) + list(FORK_OVER), fork_sheet_displaced_need=FRSS_NEED, fork_sheet_displaced_key=FRSS_KEY, top_skin_end_square_x=round(XSQ, 3) if SQ14 else None, notch_corner_relief=dict(r=NREL14, centres_xz=[(round(a_, 2), round(b_, 2)) for a_, b_ in NREL_C]), top_tongue_relief=TONGREL, top_tongue_thickness=round(TT - TONGREL, 2), removals_mm3=REV14, t07_torque=dict(start_N_m=T07START, ceiling_N_m=TORQUE_SNUG, stress_at_start_MPa=round(T07START / (KNUT * 0.003) / 15.698, 1)))
RES['declared_exceptions'] = DECL; RES['rev12_margins'] = dict(LIPGAP=LIPGAP, MH=MH, ML=ML)
RES['rev12'] = dict(t04=dict(wall=T04W, sleeve_r=R4S, axis_to_blister_axis=round(D4, 3), towards_cable_xz=[round(U4[0], 4), round(U4[1], 4)]), cap75_default=0, cap75_built=bool(CAP75), fork_sheet_exception=dict(rule=('fork sheets B3u / B3c: 1.0 nominal, %g at -RSS; general rule 2.0 (T07WASH=1 = rev 12)' % FRSS_NEED) if T07WASH else 'RETIRED (rev 13 / 14): fork sheets gated at 2.0 nominal and at %g with the sheet 1.16 nearer; the numbers below are history' % FRSS_NEED, t07_flat_gap_by_elbow_deg={str(k_): v_ for k_, v_ in _g7.items() if abs(k_ - round(k_)) < 1e-9}, ge_2_up_to_elbow_deg=_q2mm, axis_to_sheet_edge=round(D7, 3), needed_for_2=round(REC_R['T07'] + 0.84 + 2.0, 2), decided_by='author (rev 3 lip design, rev 9 gate); no user decision on file'))
for nm, s_ in (('CV2_out', half_o), ('CV2_in', half_i)):
    v = s_.val(); v.exportStep(os.path.join(OUT, nm + '.step')); bb = v.BoundingBox()
    RES['parts'][nm] = dict(vol_cm3=round(v.Volume() / 1000, 1), solids=len(v.Solids()), valid=bool(v.isValid()), g={k: round(v.Volume() * r, 1) for k, r in RHO.items()},
                            bbox=[round(x, 1) for x in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
    print(nm, RES['parts'][nm], flush=True)
    print('SOLID %s vol %.1f bbox %.2f %.2f %.2f %.2f %.2f %.2f valid %s solids %d' % (nm, v.Volume(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, bool(v.isValid()), len(v.Solids())), flush=True)
    if len(v.Solids()) != 1:
        print('  !! %s is %d solids (must be 1: LESSONS D22)' % (nm, len(v.Solids())), flush=True)
        for so in sorted(v.Solids(), key=lambda s__: -s__.Volume()):
            b_ = so.BoundingBox(); print('     solid %.1f mm3 bbox' % so.Volume(), [round(x, 1) for x in (b_.xmin, b_.xmax, b_.ymin, b_.ymax, b_.zmin, b_.zmax)], flush=True)
try: RES['halves_overlap_mm3'] = round(half_o.val().intersect(half_i.val()).Volume(), 3)
except Exception as e: RES['halves_overlap_mm3'] = 'intersect failed: %s' % e
print('halves overlap mm3 (need 0)', RES['halves_overlap_mm3'], flush=True)
# print notes per half, checked against the geometry by hand; NOT sliced and NOT chosen (K-NOSUPPORT1: no 'no support' claim; main slices the candidates). Beds: P1P 256, H2S 340.
RES['print'] = dict(chosen=dict(CV2_out='a_top_on_bed', CV2_in='a_bottom_on_bed (H2S)', why='the long skins lie on the bed (no 200..250 tall 0.8 wall); the side wall prints upright', tongues='the tongues at the bed-side skin start one layer (0.15..0.32) over it: snug support interface, 0.2 top distance, peeled off; the far seam tongues (93 mm up) hang on tree support from the bed, as the far rail / strip does', not_claimed='no support-free claim (K-NOSUPPORT1); main slices both and looks before printing'), sliced=False, material='PETG', beds=dict(P1P=256, H2S=340),
    screws='All four: ISO 7380-2 FLANGED M3 x 8. T04 / T05 / T07: one ISO 7089 M4 washer under the head (it drops into the d9.6 / d10.1 recess), hand-tight with the 2 mm L-key (design 0.6 N m). T06 (under the hub cover, open U-slot, 0.8 floor): NO washer, NO thread locker; start by fingers, turn with the 2 mm L-key until the flange touches, then stop: it locates, it does not clamp',
    CV2_out=dict(shape='top skin + the +y side + a 13 mm bottom rail (a C section 195 long), 0.8 wall',
        a_top_on_bed='top skin (z 209.2 face) down. Fits both beds (196 x 79 footprint, 94 high). Needs support, by feature: the RE 7 edge round at the bed starts horizontal (first 2 mm under 45 deg); '
                     'the bottom rail is a horizontal sheet 93 mm up, cantilevered 13 from the side wall; the top tongues stand 0.2 / 0.32 off the skin and reach 5.5 past its edge over nothing; '
                     'the +y blister bulges 13.7 out of the upright wall (its lower half overhangs); the T04 counterbore roof. Scar side: outside of the top skin (bed face)',
        b_rear_end_on_bed='standing on its rear edge (x up), 196 high: every skin and tongue is an upright wall; needs a brim and probably a tie-off (0.8 wall, 196 tall); support: the blister underside '
                          '(a sideways bulge), the T04 boss and its counterbore (axis horizontal), the tongue undersides (0.6 ledges facing down the build). Fits P1P height 256',
        c_side_on_bed='+y face down: NOT flat on the bed, the blister stands 13.7 proud of the face: the whole face would hang on support. Not a candidate'),
    CV2_in=dict(shape='the -y side + bottom + shoe round J3 + the -y top edge strip, 251 long, 0.8 wall; hood and post-B blister stand 13.8 / 8.7 out of the -y face, lips sit 3.2 inside it',
        a_bottom_on_bed='bottom skin down. 251 x 79 footprint: fits H2S; on the P1P only diagonally (256 bed). Needs support, by feature: the groove panel (0.65 up, an 18 mm bridge); the shoe arc '
                        'round J3 leaves the bed tangentially (overhang until about 14 mm up); the hood and the blister bulge out of the upright -y wall (lower halves overhang); the top edge strip is a '
                        'horizontal sheet 94 mm up, 13.7 wide; lips are upright (none); tongues on the bottom skin stand 0.15 / 0.27 off it and reach 5.5 past the seam edge; bosses T07 / T06 have horizontal axes',
        b_rear_end_on_bed='standing on its rear edge (x up), 251 high: fits the P1P (256) only without margin, H2S yes. Skins upright; support: hood, blister, shoe (now a 47 mm overhanging cap at the '
                          'top of the print), tongue ledges, boss counterbores. Brim + tie-off',
        c_side_on_bed='-y face down: NOT flat on the bed (hood 13.8 proud, lips 3.2 recessed). Not a candidate'))
RES['print']['rev13'] = ('rev 13 changes to the notes above: ' + ('' if RAIL13 else 'CV2_out has no bottom rail (the horizontal sheet 93 mm up is gone): top skin + the +y side only, an L section; candidate a (top skin on the bed) is left with the edge round at the bed, the top tongues, the blister and the T04 counterbore. CV2_in has no tongues on its bottom skin. ') + 'Screws: T07 has NO washer and is tightened snug only (%.1f N m); washers on T04 and T05 only; T05 recess d %.1f. Orientation per half: TO BE SLICED (nothing sliced by this script).' % (TORQUE_SNUG, 2 * T05REC))
RES['print']['rev14'] = 'rev 14 changes to the notes above: %s; T07 starts at %.2f N m (ceiling %.1f). Nothing else changes for printing.' % ('top-seam tongues unchanged (0.6)' if TONGREL <= 0 else 'TRIAL TONGREL: the three top-seam tongues are %.1f thick and %.1f shorter' % (TT - TONGREL, TONGREL), T07START, TORQUE_SNUG)
print('print notes (not sliced, not chosen)', RES['print'], flush=True)
def dump(): json.dump(RES, open(os.path.join(OUT, 'soap_upperarm.json'), 'w'), indent=1, default=str)
dump()

# ------------------------------------------------ checks. Surfaces are sampled DENSELY (triangle fill), not by tessellation vertices only:
# flat skins / sheets have vertices only at their corners, so vertex-to-vertex distances overstate the gaps. Sampled values only FIND the place; exact OCC distances decide.
RNG = np.random.default_rng(1)
def dense(s, h=1.0, tol=0.3):
    v, tri = s.tessellate(tol, 0.3); V = np.array([[p.x, p.y, p.z] for p in v]); F = np.array(tri, int)
    if len(F) == 0: return V
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = np.minimum(np.ceil(ar / (h * h)).astype(int), 20000); idx = np.repeat(np.arange(len(F)), n)
    if len(idx) == 0: return V
    u = RNG.random(len(idx)); w = RNG.random(len(idx)); m = u + w > 1; u[m] = 1 - u[m]; w[m] = 1 - w[m]
    return np.vstack([V, a[idx] + u[:, None] * (b[idx] - a[idx]) + w[:, None] * (c[idx] - a[idx])])
def skip(k, kind): return (kind == 'cover' and k != 'CV_SH') or k.startswith('h_CVsk') or k == 'GRIP'   # rev 3: plug / cap envelopes (capenv) are no longer skipped (K-ENVSKIP1)
def xform(li, q):
    o = np.array(posed_one(cq.Vertex.makeVertex(0, 0, 0), li, q).Center().toTuple())
    R_ = np.column_stack([np.array(posed_one(cq.Vertex.makeVertex(*e), li, q).Center().toTuple()) - o for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))])
    return R_, o
def rod(a, deg):
    a = np.array(a, float); a = a / np.linalg.norm(a); t_ = math.radians(deg); K = np.array([[0.0, -a[2], a[1]], [a[2], 0.0, -a[0]], [-a[1], a[0], 0.0]])
    return np.eye(3) + math.sin(t_) * K + (1.0 - math.cos(t_)) * (K @ K)
def fkR(li, q):
    """numpy copy of arm_v2b.posed_one (highest joint first, each a right-hand turn about AXES[j]); validated against xform before use (as soap_shoulder.py)"""
    R_ = np.eye(3); o = np.zeros(3)
    for j in sorted(q, reverse=True):
        if q[j] and li >= j: p_, a_ = g['AXES'][j]; Rj = rod(a_, q[j]); p_ = np.array(p_, float); o = Rj @ (o - p_) + p_; R_ = Rj @ R_
    return R_, o
def worst(dct, n=14): return dict(sorted(dct.items(), key=lambda t: t[1][0] if isinstance(t[1], (list, tuple)) else t[1])[:n])
def fw_ok(q2, q3, q4, q5=0.0, q6=0.0):
    """firmware coupled limits (cad/arm_b/FIRMWARE_REQUIREMENTS.md; the same function as soap_shoulder.py): A9 (1), V2-FOLD, V2-FOLDWRIST, A11 (q4 and q5), wrist rule, V2-SS4.
    Used by EVERY pose loop below (K-FWRULES1). Links 3..6 against this link-2 cover do not depend on q2: a pose counts when some q2 allows it, so q2 = 186 is passed."""
    return not ((q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130) or (q3 < -140 and q4 < 30) or (q3 < -105 and (q4 < 0 or abs(q5) > 60)) or (abs(q5) >= 40 and q4 < -30) or (q5 < -88 and 75 <= q6 <= 110))
def fmd5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
def r1(p): return [round(float(c), 1) for c in p]
def r2(p): return [round(float(c), 2) for c in p]
def bbl(b): return [round(v_, 1) for v_ in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
def bbhit(a, b, tol=0.0): return not (a.xmax < b.xmin - tol or b.xmax < a.xmin - tol or a.ymax < b.ymin - tol or b.ymax < a.ymin - tol or a.zmax < b.zmin - tol or b.zmax < a.zmin - tol)
def shrunk(sh, k): x_, y_, z_ = TAPS[k]; return sh.translate(cq.Vector(-x_, -y_, -z_)).scale(SHR_K).translate(cq.Vector(x_, y_, z_))
def cylpts(x, z, r, ya, yb, h=0.6):
    a = np.arange(0, 2 * math.pi, h / max(r, 0.3)); ys_ = np.arange(min(ya, yb), max(ya, yb) + 1e-6, h); rr = np.arange(0, r + 1e-6, h)
    side = np.array([(x + r * math.cos(t), y_, z + r * math.sin(t)) for y_ in ys_ for t in a]); caps = np.array([(x + q_ * math.cos(t), y_, z + q_ * math.sin(t)) for y_ in (ya, yb) for q_ in rr for t in a])
    return np.vstack([side, caps])
EPS = 1e-3                                                             # numerical tolerance on >= comparisons of exact distances (two gaps are designed AT their need: lip 1.2, fork sheet 1.0)
INPUTS = {}; MISSING = []
def opt(name, path):
    """an input STEP with its record (md5, mtime, bbox); missing = listed + inputs_complete False (K-UNGATED1), never silently skipped"""
    if not os.path.exists(path): print('  !! MISSING input (verdict inputs_complete False):', name, path, flush=True); MISSING.append(name); INPUTS[name] = dict(path=path, missing=True); return None
    s_ = cq.importers.importStep(path).val(); INPUTS[name] = dict(path=path, md5=fmd5(path), mtime=time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(path))), bbox=bbl(s_.BoundingBox()))
    print('  input', name, INPUTS[name], flush=True); return s_
if CHECK:
    dist = g['dist']; cylS = g['cyl']; EXFB = []
    HALVES = (('CV2_out', half_o.val()), ('CV2_in', half_i.val())); HV = dict(HALVES)
    CLH = {nm_: dense(h_, 0.7) for nm_, h_ in HALVES}; SV = np.vstack([CLH['CV2_out'], CLH['CV2_in']]); tr = cKDTree(SV); print('cover samples', len(SV), flush=True)
    XP = {}                                                            # the approved second J2 spring kit (link-1 bracket SA2, link-2 bracket SB2, posts): bodies, not only the spring line
    if SPRING2_KIT:
        for nm_, f_, li_ in (('SA2', 'v2b_SA2.step', 1), ('SB2', 'v2b_SB2.step', 2)):
            s_ = opt(nm_, os.path.join(KIT, f_))
            if s_ is not None: XP[nm_] = (s_, li_, 'spring2kit')
        s_ = opt('posts2', os.path.join(KIT, 'v2b_posts2.step'))
        if s_ is not None:
            for i_, so in enumerate(s_.Solids()): XP['post2_%d' % i_] = (so, 1 if so.BoundingBox().xmax < 0 else 2, 'spring2kit')
    RES['spring2_kit'] = 'loaded as bodies (SPRING2_KIT=1)' if SPRING2_KIT else 'NOT loaded (SPRING2_KIT=0): the kit is on hold and its STEPs are a withdrawn design; own_spring2_kit_ge_1p2 and neighbour_spring2_kit_ge_2 are absent from the verdict. Only the spring LINE check (spring2_line_ge_15) still runs'
    print('spring-2 kit:', RES['spring2_kit'], flush=True)
    NBS = {}                                                           # the neighbour soap covers as built in THIS job (out/soap): the caller builds forearm + shoulder first
    for f, li in (('CV3_out', 3), ('CV3_in', 3), ('CV1_hub', 1), ('CV1_front', 1), ('CV1_rear', 1)):
        s_ = opt(f, os.path.join(OUT, f + '.step'))
        if s_ is not None: NBS[f] = (s_, li, 'nbcover')
    RES['inputs'] = INPUTS; RES['inputs_missing'] = MISSING
    BOD = {k: v for k, v in P.items() if not skip(k, v[2])}; BOD.update(XP)   # every body that counts: metal, screws, motors, plug envelopes, spring-2 kit
    KIND = {k: v[2] for k, v in list(BOD.items()) + list(NBS.items())}; KIND['GRIP_REAL'] = 'proxy'
    tapxz = np.array([(TAPS[k][0], TAPS[k][2]) for k in ACTIVE])
    # ---- own gate on the FINISHED halves (skin + bosses + lips + risers + tongues + blisters) against every link-2 body incl. plug envelopes and the spring-2 kit.
    # Seat = cover points within 6 (x-z) of a used tap, on the outer side of that tap's wall, exempt only against the part the boss sits on (K-SEATBODY1).
    # Every gap under 2.0 gets its worst points and the exact OCC distance in a local box; the exact value is the one gated (a value <= 0.05 = a seat inside the box: sampled value used).
    SEATP = dict(T04='B2u', T05='B2u', T06='B2c', T07='B2c'); OWN_NEED = 1.2
    def seat_mask(k, C):
        m_ = np.zeros(len(C), bool)
        for t_ in ACTIVE:
            if k is not None and SEATP[t_] != k: continue
            x, y, z = TAPS[t_]; sg = 1 if y > 0 else -1; a_ = sg * (C[:, 1] - y)
            m_ |= (np.hypot(C[:, 0] - x, C[:, 2] - z) <= SEAT_ZR.get(t_, 6.0)) & (a_ >= -0.2) & (a_ <= 6.5)
        if CAP75 and (k is None or KIND.get(k) == 'screw'):                # rev 11 (B3): the cap disc over the x 75 seam screw head, exempt against screws only; its air is gated apart
            m_ |= (np.hypot(C[:, 0] - CAPB[0], C[:, 2] - ZSB) <= CAPR[CAPB[0]] + T + 0.3) & (C[:, 1] <= YL1 + 0.05) & (C[:, 1] >= YL1 - T - 0.1)
        return m_
    def exact_local(s_, pc, pm, r=6.0, halves=HALVES):
        """exact OCC distance halves <-> one body inside a box of half-size r round the cloud's worst pair (so a seat elsewhere on the same part does not read 0)"""
        try:
            c_ = [(a_ + b_) / 2 for a_, b_ in zip(pc, pm)]; bx_ = cq.Solid.makeBox(2 * r, 2 * r, 2 * r, cq.Vector(c_[0] - r, c_[1] - r, c_[2] - r)); m_ = s_.intersect(bx_); best = None
            for nm_, h_ in halves:
                c2 = h_.intersect(bx_)
                if c2.Volume() < 1e-6: continue
                dd = dist(c2, m_)
                if dd >= 0 and (best is None or dd < best): best = dd
            return round(best, 3) if best is not None else 'nothing in the box'
        except Exception as e: EXFB.append('exact_local'); return 'failed: %s' % e
    def gated(sampled, exact): return float(exact) if isinstance(exact, float) and exact > 0.05 else float(sampled)
    own, own_skin, ovl, own_pts, ownv = {}, {}, {}, {}, {}; M2 = []; MPL = []; MNL = []
    for k, (s_, li, kind) in BOD.items():
        if li != 2: continue
        X = dense(s_, 1.2); M2.append(k); MPL.append(X); MNL.append(np.full(len(X), k)); d, i = tr.query(X); j = int(d.argmin()); own[k] = (round(float(d[j]), 2), r1(SV[i[j]]))
        ms = seat_mask(k, SV)
        if ms.any(): keep = np.flatnonzero(~ms); d2, i2 = cKDTree(SV[keep]).query(X); i2 = keep[i2]      # nearest NON-seat cover point of every body point
        else: d2, i2 = d, i
        jj = int(d2.argmin()); own_skin[k] = (round(float(d2[jj]), 2), r1(SV[i2[jj]])); ownv[k] = own_skin[k][0]
        if own_skin[k][0] < 2.0:
            pc, pm = r2(SV[i2[jj]]), r2(X[jj])
            own_pts[k] = dict(gap=own_skin[k][0], kind=kind, cover_pt=pc, metal_pt=pm, seat_points_exempt=int(ms.sum()), exact_local=exact_local(s_, pc, pm)); ownv[k] = round(gated(own_skin[k][0], own_pts[k]['exact_local']), 3)
        try:
            vv = half_o.val().intersect(s_).Volume() + half_i.val().intersect(s_).Volume()
            if vv > 1e-3: ovl[k] = round(vv, 3)
        except Exception as e: ovl[k] = 'intersect failed: %s' % e; EXFB.append('own overlap ' + k)
    RES['own_min_gap_all'] = worst(own); RES['own_min_gap_skin_away_from_seats'] = worst(own_skin); RES['own_overlap_mm3'] = ovl; RES['own_worst_points'] = own_pts; RES['own_gated_value'] = dict(sorted(ownv.items(), key=lambda t: t[1])[:14])
    print('own gap (incl. seats)', RES['own_min_gap_all'], '\nown gap, finished halves away from the boss seats (need >= 1.2; metal, plug envelopes and the spring-2 kit, by kind in the worst-point lines)', RES['own_min_gap_skin_away_from_seats'], '\nown exact overlap mm3 (need {})', ovl, flush=True)
    for k, e_ in sorted(own_pts.items(), key=lambda t: t[1]['gap']):
        print('  own worst points', k, e_['kind'], 'gap', e_['gap'], 'exact (local box)', e_['exact_local'], 'gated', ownv[k], 'cover', e_['cover_pt'], 'metal', e_['metal_pt'], 'seat points exempt', e_['seat_points_exempt'], flush=True)
    own_low = {k: v for k, v in ownv.items() if KIND[k] not in ('capenv', 'spring2kit') and v < OWN_NEED - EPS}; own_low_env = {k: v for k, v in ownv.items() if KIND[k] == 'capenv' and v < OWN_NEED - EPS}
    own_low_kit = {k: v for k, v in ownv.items() if KIND[k] == 'spring2kit' and v < OWN_NEED - EPS}
    print('own under %g: metal' % OWN_NEED, own_low, '| plug / cap envelopes', own_low_env, '| spring-2 kit', own_low_kit, flush=True)
    # ---- differential shrink (K-SHRINK2, as soap_forearm.py rev 10): each half scaled SHR_K about its datum hole, the other nominal: overlap must be 0;
    # own metal with each half shrunk (sampled to find the place, exact in a local box with the shrunk solid; seats exempt): need 1.0
    HOVS = {}; SHS = {}
    for nm_ in HV:
        try: SHS[nm_] = shrunk(HV[nm_], DATUM[nm_]); other = [n_ for n_ in HV if n_ != nm_][0]; HOVS['%s_shrunk_about_%s' % (nm_, DATUM[nm_])] = round(SHS[nm_].intersect(HV[other]).Volume(), 3)
        except Exception as e: HOVS['%s_shrunk_about_%s' % (nm_, DATUM[nm_])] = 'failed: %s' % str(e)[:60]; EXFB.append('differential shrink ' + nm_)
    print('halves overlap mm3 with one half shrunk %g about its datum hole (need 0)' % SHR_K, HOVS, flush=True)
    MT = cKDTree(np.vstack(MPL)); MPA = np.vstack(MPL); MNA = np.concatenate(MNL); own_shr = {}
    for nm_ in HV:
        C = CLH[nm_]; Xn = C[~seat_mask(None, C)]; c_ = np.array(TAPS[DATUM[nm_]], float); Xs = c_ + (Xn - c_) * SHR_K; d, i = MT.query(Xs); j = int(np.argmin(d)); pk = str(MNA[i[j]])
        e_ = dict(gap=round(float(d[j]), 2), part=pk, cover_pt_nominal=r1(Xn[j]), cover_pt_shrunk=r2(Xs[j]), metal_pt=r2(MPA[i[j]]), about=DATUM[nm_])
        if nm_ in SHS: e_['exact_local'] = exact_local(BOD[pk][0], r2(Xs[j]), r2(MPA[i[j]]), halves=((nm_, SHS[nm_]),))
        e_['gated'] = round(gated(e_['gap'], e_.get('exact_local')), 3); own_shr[nm_] = e_
    RES['differential_shrink'] = dict(factor=SHR_K, about=DATUM, overlap_mm3=HOVS); RES['own_shrunk'] = dict(by_half=own_shr, factor=SHR_K, need=1.0, note='nominal need stays %g' % OWN_NEED)
    print('own metal with each half shrunk about its datum (need 1.0)', own_shr, flush=True)
    # post-B shoulder screw (ISO 7379 d8 x 50): head dk max 13.27 (model 13.0), k 5.5; the shoulder may be 0.25 long, which moves the whole head 0.25 out along its axis (-y).
    PB_DK_MAX, PB_K, PB_GROW, PB_NEED = 13.27, 5.5, 0.25, 0.5; pbc = {}
    for tag, r_, gy in (('model_head', br, 0.0), ('max_dk', PB_DK_MAX / 2, 0.0), ('max_dk_grown_0p25', PB_DK_MAX / 2, PB_GROW)):
        try:
            hd_ = ycyl(bx, bz, r_, bt - gy, bt + PB_K).val()
            pbc[tag] = dict(gap={nm_: round(dist(hd_, h_), 3) for nm_, h_ in HALVES}, overlap_mm3=round(sum(hd_.intersect(h_).Volume() for nm_, h_ in HALVES), 4))
        except Exception as e: pbc[tag] = dict(gap='failed: %s' % e)
    _gg = pbc['max_dk_grown_0p25']; pb_ok = isinstance(_gg['gap'], dict) and min(_gg['gap'].values()) >= PB_NEED and _gg.get('overlap_mm3', 1.0) < 1e-4
    RES['postB_head'] = dict(axis_xz=[round(bx, 2), round(bz, 2)], head_y=[round(bt, 2), round(bt + PB_K, 2)], dk_max=PB_DK_MAX, grow=PB_GROW, need=PB_NEED, cases=pbc, ok=bool(pb_ok), blister_extra_radius=PBA)
    print('post B head, exact distance to the finished halves', pbc, flush=True)
    print('post B head grown 0.25 along its axis: gap >= 0.5', bool(pb_ok), _gg, flush=True)
    # optional keep-out of the r8 / r9 post-B mount study (not final: reported only, nothing is cut for it)
    KEEPOUT_R8 = int(os.environ.get('KEEPOUT_R8', '0')); KO8 = os.path.join(os.path.dirname(ARM), 'diag', 'astra_triage', 'r8_postb_mount', 'r8_m4_heads_envelope.step'); ko_ok = None
    if KEEPOUT_R8:
        if os.path.exists(KO8):
            try:
                ko = cq.importers.importStep(KO8).val(); kb = ko.BoundingBox(); Xk = dense(ko, 0.7); d, i = tr.query(Xk); j = int(d.argmin())
                RES['keepout_r8'] = dict(file=KO8, need=0.5, bbox=[round(v_, 2) for v_ in (kb.xmin, kb.xmax, kb.ymin, kb.ymax, kb.zmin, kb.zmax)], cloud_gap=round(float(d[j]), 2),
                                         cover_pt=r2(SV[i[j]]), body_pt=r2(Xk[j]),
                                         exact={nm_: round(dist(ko, h_), 3) for nm_, h_ in HALVES}, overlap_mm3=round(sum(ko.intersect(h_).Volume() for nm_, h_ in HALVES), 4))
                ko_ok = min(RES['keepout_r8']['exact'].values()) >= 0.5 and RES['keepout_r8']['overlap_mm3'] < 1e-4
            except Exception as e: RES['keepout_r8'] = 'not run: %s' % e; ko_ok = False
        else: RES['keepout_r8'] = 'not run: file missing %s' % KO8; ko_ok = False
        print('KEEPOUT_R8 r8 M4 heads envelope as a link-2 body (need >= 0.5; study, not final)', RES['keepout_r8'], flush=True)
    own_env_rows = {k: v for k, v in ownv.items() if KIND[k] == 'capenv'}; print('own plug / cap envelopes on link 2 (need >= 1.2):', own_env_rows or 'NONE on link 2', flush=True)
    EXFB.extend(EXFB0); cap_air = None                                    # rev 11 (B3): exact air between CV2_in (the cap) and the link-2 screws in a box round the x 75 hole
    if CAP75:
        try:
            _bx = cq.Solid.makeBox(14.0, 6.0, 14.0, cq.Vector(CAPB[0] - 7.0, YL1 - 2.0, ZSB - 7.0)); _c2 = HV['CV2_in'].intersect(_bx); _ds = []
            for k, (s_, li, kind) in BOD.items():
                if li != 2 or kind != 'screw': continue
                _m = s_.intersect(_bx)
                if _m.Volume() > 1e-6: _ds.append((round(dist(_c2, _m), 3), k))
            cap_air = min(_ds) if _ds else None
        except Exception as e: EXFB.append('cap75 air'); print('  cap75 air failed', str(e)[:100], flush=True)
        RES['cap75_air_over_head'] = dict(exact=cap_air, nominal=CAP75_AIR, need=0.3, note='this is the smaller of the axial air under the cap and the radial air round the head in the lip hole; same link, under the 1.2 own rule on purpose')
        print('cap over the x 75 seam screw: exact air to the screw (need >= 0.3; nominal %.2f axial):' % CAP75_AIR, cap_air, flush=True)
    V = dict(one_solid=all(p_['solids'] == 1 and p_['valid'] for p_ in RES['parts'].values()), halves_overlap_0=RES['halves_overlap_mm3'] == 0, seat_walls_ge_0p84=bool(TWL_OK and RING_OK),
             own_overlap_none=not ovl, own_ge_1p2_away_from_seats=bool(ownv) and not own_low, own_plug_envelopes_ge_1p2=not own_low_env, own_spring2_kit_ge_1p2=not own_low_kit,
             halves_clear_with_differential_shrink=bool(len(HOVS) == 2 and all(isinstance(v_, float) and v_ < 0.01 for v_ in HOVS.values())),
             own_shrunk_ge_1p0=bool(len(own_shr) == 2 and all(v_['gated'] >= 1.0 - EPS for v_ in own_shr.values())), postB_head_grown_0p25_ge_0p5=bool(pb_ok))
    if not own_env_rows: V.pop('own_plug_envelopes_ge_1p2'); print('own_plug_envelopes_ge_1p2: NOT in the verdict: link 2 carries no plug / cap envelope body, so there is nothing to gate (K-EMPTYROW1: an empty row is not a pass)', flush=True)
    if not SPRING2_KIT: V.pop('own_spring2_kit_ge_1p2')                  # rev 4 (A): not loaded = not a gate (said in the 'spring-2 kit:' line)
    if CAP75: V['cap75_air_over_head_ge_0p3'] = bool(cap_air is not None and cap_air[0] >= 0.3 - EPS)
    if ko_ok is not None: V['keepout_r8_ge_0p5'] = bool(ko_ok)
    RES['verdict_own'] = dict(V); print('VERDICT own', V, flush=True); dump()
    if OWNONLY:
        RES['own_only'] = True; RES['pass_own_only'] = dict(V); print('pass_own_only', V, '| not True now:', sorted(k for k, v_ in V.items() if not v_), flush=True); dump()
        print('done (OWNONLY=1: screws, slide-off, neighbour sweeps, cables and renders not run)', round(time.time() - t0), 's', flush=True); sys.exit(0)
    # ---- bodies at each half's service pose (removal pose; see header 2): everything of links 1..6 that counts, the neighbour covers that are on, the other half
    def at(s_, li, q): return posed_one(s_, li, q) if q else s_
    SBOD = {}
    for nm_ in HV:
        sv = SERVICE[nm_]; q = sv['q']; other = [n_ for n_ in HV if n_ != nm_][0]; L_ = []
        for k, (s_, li, kind) in list(BOD.items()) + list(NBS.items()):
            if li < 1 or k in sv['off']: continue
            L_.append((k, at(s_, li, q)))
        L_.append((other, at(HV[other], 2, q))); SBOD[nm_] = [(k, b_, b_.BoundingBox()) for k, b_ in L_]
    RES['service'] = {nm_: dict(pose={int(a_): b_ for a_, b_ in SERVICE[nm_]['q'].items()} or 'home', removal_dir_y=SERVICE[nm_]['dy'], neighbour_covers_off=list(SERVICE[nm_]['off'])) for nm_ in HV}
    RES['assembly_order'] = ['CV2_out: any time, slides on along -y with the arm at home (hub cover and forearm covers may be on); T04%s from +y, each with its M4 washer, hand-tight (0.6 N m design)' % (' and T05' if 'T05' in ACTIVE else ''),
                             'CV2_in: BEFORE the shoulder hub CV1_hub (the hub overlaps T06 and the rear lip) and BEFORE the forearm inboard cover CV3_in (its cheek rim wraps the fork disc and shadows CV2_in at every q3); slides on along +y at q2 60 / q3 %g (shoe free of the fork sheet for q3 > -30, lip for q3 < %g); then from -y: FIRST T07 (elbow end; round datum hole, M4 washer in its recess, CLAMPED: hand-tight, 0.6 N m design, as T04 / T05), then T06 (shoulder end; flanged M3 x 8 as all four, NO washer, in an open U-slot: a LOCATOR, turned until the flange touches and no further, no torque value; start it by fingers, then the short arm of the 2 mm hex key: the cheek edge is 2.86 from the axis, a d6 driver shaft does not pass)' % (QS3, QS3L + 1.0),
                             'CV1_hub and CV3_in after CV2_in. Removal is the reverse: hub cover and CV3_in off first']
    RES['assembly_order'].append('SERVICE NOTE (review F6): CV2_in cannot come off on its own: CV1_hub (2 screws) and CV3_in must be off first, the arm held at q2 60 with q3 anywhere above -30 (rev 8, no front lip; rev 7 needed q3 -19..-29). CV2_out comes off alone at home. T06 is reached with the short arm of the 2 mm L-key in the 38 mm slot between the cheek and the bar wall; the key swing is not modelled')
    print('service poses / assembly order', RES['service'], RES['assembly_order'], flush=True)
    # ---- cover screws as bodies (K-SCREWBODY1; as soap_forearm.py rev 8 / soap_shoulder.py rev 4). Columns: length L -+ 0.29, seat -+ SEAT_TOL.
    scr = {}; SCRP = []; SCRK = []; SCRS = {}
    for k in ACTIVE:
        x, y, z = TAPS[k]; sg = 1 if y > 0 else -1; seat = SEAT6 if k == 'T06' else SEAT; sc = SCREW[k]; hn = 'CV2_out' if sg > 0 else 'CV2_in'; q = SERVICE[hn]['q']; wk = SEATP[k]
        ys = y + sg * seat; yh = ys + sg * sc['head_h']; Ls, Ll = sc['L'] - sc['tol'], sc['L'] + sc['tol']; yi = y - sg * WALL_T; yt = y + sg * (seat - SEAT_TOL) - sg * Ll; past = Ll - (seat - SEAT_TOL) - WALL_T
        e = dict(cover=hn, screw=sc['std'], axis_xz=[x, z], wall=wk, seat_h=seat, seat_tol=SEAT_TOL, engagement=[round(min(Ls - seat - SEAT_TOL, WALL_T), 2), round(min(sc['L'] - seat, WALL_T), 2), round(min(Ll - seat + SEAT_TOL, WALL_T), 2)],
                 engagement_note='shortest screw on the high seat / nominal / longest on the low seat; wall %g' % WALL_T, tip_past_inner_face=[round(Ls - seat - SEAT_TOL - WALL_T, 2), round(sc['L'] - seat - WALL_T, 2), round(past, 2)],
                 tip_y_longest_seat_low=round(yt, 2), inner_face_y=round(yi, 2), tip_class='inside the wall' if past <= -0.5 else 'open behind the wall', head_top_y=[round(yh - sg * SEAT_TOL, 2), round(yh, 2), round(yh + sg * SEAT_TOL, 2)],
                 service_pose={int(a_): b_ for a_, b_ in q.items()} or 'home')
        try:
            tipb = at(cylS(sc['d'], (x, y, z), (x, yt, z)), 2, q); tb = tipb.BoundingBox(); cl, who = 1e9, None
            for kk, b_, bb in SBOD[hn]:
                if kk == wk or not bbhit(tb, bb, 8.0): continue
                d_ = dist(tipb, b_)
                if 0 <= d_ < cl: cl, who = d_, kk
            need_ = 0.5 if past <= -0.5 else 1.0; e.update(tip_clear=round(cl, 2) if who else '> 8', tip_clear_to=who, tip_need=need_, tip_ok=bool(cl >= need_ - EPS), engagement_ok=bool(e['engagement'][0] >= ENG_NEED - EPS))
            # recess RIM: per 22.5 deg sector the outermost skin point at r 3.5..4.4. rev 4 (3): resampled locally at 0.2 mm (the 0.7 mm cloud left sectors of the 1.4 mm2 rim face
            # empty, which then read the boss's base face on the wall: T04 -3.85 in job 24); only points more than 0.3 above the seat plane are rim; every sector must have some
            y0_, y1_ = sorted((y - sg * 1.0, y + sg * 9.0)); C_ = dense(HV[hn].intersect(cq.Solid.makeBox(12.0, y1_ - y0_, 12.0, cq.Vector(x - 6.0, y0_, z - 6.0))), 0.2, 0.05)
            xr_, zr_ = hole_c(k); rc_ = REC_R.get(k, 3.3)                # rev 6 (3): rim ring about the recess centre, recess r + 0.2 .. + 1.1 (T04 / T07: 3.5..4.4 about the tap, as before)
            rr_ = np.hypot(C_[:, 0] - xr_, C_[:, 2] - zr_); m_ = (rr_ >= rc_ + 0.2) & (rr_ <= rc_ + 1.1) & (sg * (C_[:, 1] - ys) > 0.3) & (sg * (C_[:, 1] - y) < 8.0)
            sec_ = np.floor((np.degrees(np.arctan2(C_[m_][:, 2] - zr_, C_[m_][:, 0] - xr_)) % 360.0) / 22.5).astype(int); rim = [float((sg * C_[m_][sec_ == i_][:, 1]).max()) for i_ in range(16) if (sec_ == i_).any()]
            rec_ = float(min(rim) - sg * (yh + sg * SEAT_TOL)) if len(rim) >= 10 else -9.0
            e.update(head_top_under_rim_seat_high=round(rec_, 2), rim_sectors_with_skin=len(rim), rim_points=int(m_.sum()), head_proud_by_design=bool(k == 'T06'), head_ok=bool(rec_ >= 0.3 - EPS and len(rim) == 16),
                     head_note='T06: head stands 0.45 (0.65 on the high seat) proud of its 2.0 pad under the hub cover (the 0.7 flange is inside the 1.2 recess); gated by t06_head_to_hub_cover_ge_2 instead' if k == 'T06' else 'recessed in the d%g counterbore' % (2 * REC_R.get(k, 3.3)))
            hd = at(cylS(sc['head_d'], (x, ys, z), (x, yh + sg * SEAT_TOL, z)), 2, q); hb = hd.BoundingBox(); ixs = {}; free = 0.0; blk = {}   # rev 5: head on the high seat
            for kk, b_, bb in SBOD[hn]:
                if not bbhit(hb, bb, 1.0): continue
                v_ = hd.intersect(b_).Volume()
                if v_ > 0.01: ixs[kk] = round(v_, 3)
            for L_ in (30.0, 40.0, 50.0, 60.0, 80.0, 120.0):       # longest free tool path (d6 driver; T06 d4.5 = 2 mm hex key + 1.0) from 0.2 over the high-seat head, at the service pose with what is on then
                acc = at(cylS(sc['tool_d'], (x, yh + sg * (SEAT_TOL + 0.2), z), (x, yh + sg * L_, z)), 2, q); ab = acc.BoundingBox(); hit = {}   # rev 5: the tool that is really used (T06: 2 mm hex key)
                for kk, b_, bb in SBOD[hn]:
                    if not bbhit(ab, bb): continue
                    v_ = acc.intersect(b_).Volume()
                    if v_ > 0.01: hit[kk] = round(v_, 2)        # rev 5: any contact blocks (0.5 mm3 hid the d6 shaft grazing the cheek at T06)
                if hit: blk = {'at_%g' % L_: hit}; break
                free = L_
            e.update(head_intersects_mm3=ixs, no_intersection=not ixs, driver_free_length=free, driver_blocked=blk, tool=sc['tool'], tool_cylinder_d=sc['tool_d'], tool_need=TOOL_NEED, tool_ok=bool(free >= TOOL_NEED),
                     hole=('U-slot %g wide, open to the pad edge' % (2 * SLOT_R)) if k in SLOT else 'd%g' % (2 * HOLE_R.get(k, 1.7)), recess_d=2 * REC_R.get(k, 3.3), recess_centre_offset=round(HOFF.get(k, 0.0), 3), shrink_travel=round(2 * HOFF.get(k, 0.0), 3),
                     head_radial_in_recess=round(REC_R.get(k, 3.3) - sc.get('rec_fit_d', sc['head_d']) / 2 - HOFF.get(k, 0.0), 3), recess_fits='washer OD %g' % sc['rec_fit_d'] if 'rec_fit_d' in sc else 'flange d%g' % sc['head_d'])
            # rev 6 (2): head bearing MEASURED on the solid: a 0.05 slab of the head disc just under the seat plane, cut with the half (area), and the points of the r BEAR_RA
            # circle that lie in the half (covered angle), with the head at the tap (0 % shrink) and at the end of the shrink travel (0.4 %: the screw is 2 HOFF further from the datum)
            ux_, uz_ = tap_u(k); trv_ = 2 * HOFF.get(k, 0.0); afull = BEAR_REF; br = {}   # rev 7: gated with the MINIMUM bearing face (annulus dw min .. da max); the max flange disc is reported
            for tag_, s__ in (('shrink_0', 0.0), ('shrink_0p4', trv_)):
                cx_, cz_ = x + s__ * ux_, z + s__ * uz_; a5 = {}
                yb_ = y + sg * FLOOR.get(k, seat)                         # rev 8: the plane the load lands on: the floor under the washer (clamp screws) or under the flange (T06)
                pa_, pb_ = (cx_, yb_ - sg * 0.06, cz_), (cx_, yb_ - sg * 0.01, cz_)
                a5['min'] = cylS(sc['bear_d'], pa_, pb_).cut(cylS(sc['bear_di'], (cx_, yb_ - sg * 0.2, cz_), (cx_, yb_ + sg * 0.2, cz_))).intersect(HV[hn]).Volume() / 0.05
                a5['max'] = cylS(sc.get('rec_fit_d', sc['head_d']), pa_, pb_).intersect(HV[hn]).Volume() / 0.05
                na_ = sum(1 for i_ in range(720) if HV[hn].isInside(cq.Vector(cx_ + BEAR_RA * math.cos(math.radians(i_ / 2.0)), yb_ - sg * 0.035, cz_ + BEAR_RA * math.sin(math.radians(i_ / 2.0))), 1e-4))
                br[tag_] = dict(area_mm2=round(a5['min'], 2), fraction_of_d3p4_annulus=round(a5['min'] / afull, 3), covered_deg_at_r2p5=round(na_ / 2.0, 1), area_mm2_max_flange_disc=round(a5['max'], 2))
            e.update(bearing_measured=br, bearing_face=dict(dw_min=sc['bear_d'], da_max=sc['bear_di'], flange_max=sc['head_d']), bearing_full_annulus_mm2=round(afull, 2), bearing_need=dict(area_mm2=round(BEAR_MIN * afull, 2), fraction=BEAR_MIN, covered_deg=BEAR_ANG),
                     bearing_ok=bool(all(v_['area_mm2'] >= BEAR_MIN * afull - EPS and v_['covered_deg_at_r2p5'] >= BEAR_ANG - EPS for v_ in br.values())),
                     bearing_note='measured on the solid at the seat plane with the MINIMUM bearing face (dw min minus da max), head at 0 % and at 0.4 % shrink' + ('; T06: locator, to contact only' if k == 'T06' else '; washer annulus OD min / ID max on the floor under it'))
            amin_ = min(v_['area_mm2'] for v_ in br.values()); role_ = 'clamp' if k in CLAMP else 'snug' if k in SNUG else 'locator'; fp_ = FSNUG if role_ == 'snug' else FPRE; st_ = fp_ / amin_ if amin_ > 0 else 1e9
            e.update(role=role_, washer=sc.get('washer', 'none'), floor_under_washer=FLOOR.get(k), bearing_area_min_mm2=round(amin_, 2), bearing_stress_MPa_at_design_torque=round(st_, 1), bearing_stress_MPa_at_0p6_N_m=round(FPRE / amin_, 1) if amin_ > 0 else None, torque_N_m=TORQUE_SNUG if role_ == 'snug' else TORQUE, bearing_limit_MPa=BEAR_LIM, preload_N=round(fp_),
                     bearing_stress_ok=bool(st_ <= BEAR_LIM + EPS) if role_ in ('clamp', 'snug') else None, bearing_stress_note='gated' if role_ == 'clamp' else ('gated at the SNUG torque %.1f N m (%d N), DECLARED EXCEPTION: at 0.6 N m the flange alone would exceed the limit' % (TORQUE_SNUG, round(FSNUG))) if role_ == 'snug' else 'REPORTED only: T06 is a locator (to contact, no torque); at 0.6 N m its prongs would crush',
                     recess_fhead1_ok=bool(e['head_radial_in_recess'] >= 0.3 - EPS) if not (k == 'T05' and T05REC < 5.0) else bool(REC_R[k] - WASHER['od_max'] / 2.0 >= 0.15 - EPS and REC_R[k] - WASHER['od_max'] / 2.0 + (WASHER['id_min'] - 3.0) / 2.0 - HOFF.get(k, 0.0) >= 0.3 - EPS),
                     recess_fhead1_note=None if not (k == 'T05' and T05REC < 5.0) else 'rev 13 DECLARED EXCEPTION: recess = washer OD max + 0.3 (0.15 radial about the recess centre, not 0.30 about the screw). The washer floats on the screw (bore 4.3 on d3.0: 0.65), so it still drops in at both ends of the 0.455 shrink travel: 0.15 + 0.65 - 0.23 = 0.57 >= 0.30')
            if k in CLAMP:                                               # rev 8: washer fit + the floor under the washer
                ecc_ = min((WASHER['id_max'] - 2.86) / 2.0, REC_R[k] - WASHER['od_min'] / 2.0 + HOFF.get(k, 0.0)); ro_, ri_ = WASHER['od_min'] / 2.0, WASHER['id_max'] / 2.0
                A_ = math.pi * (ro_ ** 2 - ri_ ** 2); I_ = math.pi / 4.0 * (ro_ ** 4 - ri_ ** 4); pk_ = 1.0 + ecc_ * ro_ * A_ / I_
                yw_ = y + sg * 0.03; af_ = cylS(sc['bear_d'], (x, yw_, z), (x, yw_ + sg * 0.05, z)).cut(cylS(sc['bear_di'], (x, y - sg * 0.2, z), (x, y + sg * 0.4, z))).intersect(HV[hn]).Volume() / 0.05
                e.update(washer_fit=dict(od=[WASHER['od_min'], WASHER['od_max']], id_max=WASHER['id_max'], recess_d=2 * REC_R[k], max_offset_from_screw=round(ecc_, 2), flange_min_ring_r=2.87,
                                         bore_cover_margin=round(2.87 - ecc_ - ri_, 2), bore_covered=bool(2.87 - ecc_ - ri_ >= 0.0), accepted=('gated' if (k in ('T04', 'T07') or T05REC < 5.0) else 'reported only, ACCEPTED (main 12-16): the steel washer bridges the crescent; not in all_true'), flange_on_washer=dict(bore_exposed_arc_deg=round(2 * math.degrees(math.acos(max(-1.0, min(1.0, (2.87 ** 2 - ecc_ ** 2 - ri_ ** 2) / (2 * ecc_ * ri_))))), 1) if ecc_ + ri_ > 2.87 else 0.0, radial_overlap_min=round(max(0.0, 2.87 - ecc_ - ri_), 2), radial_overlap_max=round(2.87 + ecc_ - ri_, 2)), edge_peak_factor=round(pk_, 2), edge_peak_MPa=round(st_ * pk_, 1), thickness='0.8 +- 0.1 (on top of seat_tol)'),
                         floor_under_washer=dict(thickness=FLOOR[k], solid_at_wall_face_mm2=round(af_, 2), fraction_of_washer_annulus=round(af_ / A_, 3), ok=bool(FLOOR[k] >= 1.0 and af_ / A_ >= 0.98)))
                # rev 13 (Astra 61 finding 3): the washer DISPLACED as far as the recess lets the smallest washer go (REC_R - od_min / 2 from the recess centre), 8 directions, on the built half
                ed_ = REC_R[k] - ro_; xr_, zr_ = hole_c(k); yb_ = y + sg * FLOOR[k]; dsp_ = {}
                for a_ in range(0, 360, 45):
                    cx_, cz_ = xr_ + ed_ * math.cos(math.radians(a_)), zr_ + ed_ * math.sin(math.radians(a_))
                    dsp_[a_] = round(cylS(2 * ro_, (cx_, yb_ - sg * 0.06, cz_), (cx_, yb_ - sg * 0.01, cz_)).cut(cylS(2 * ri_, (cx_, yb_ - sg * 0.2, cz_), (cx_, yb_ + sg * 0.2, cz_))).intersect(HV[hn]).Volume() / 0.05, 2)
                dmin_ = min(dsp_.values()); e['washer_displaced'] = dict(offset_from_recess_centre=round(ed_, 3), offset_largest_washer=round(REC_R[k] - WASHER['od_max'] / 2.0, 3), area_by_direction_deg=dsp_, min_area_mm2=dmin_, fraction_of_annulus=round(dmin_ / A_, 4), stress_MPa=round(FPRE / dmin_, 2) if dmin_ > 0 else None,
                                                   need=dict(fraction=0.98, stress_MPa=BEAR_LIM), ok=bool(dmin_ / A_ >= 0.98 and FPRE / max(dmin_, 1e-9) <= BEAR_LIM + EPS))
            elif k == 'T06': e.update(t06_backout=dict(gap_to_hub_rim_plane=2.15, turns_to_contact=round(2.15 / 0.5, 1), thread_left_then='full 4.75 wall', turns_to_leave_thread=round((sc['L'] - seat) / 0.5, 1), thread_locker='none', rule='turn until the head touches, then stop'))
            SCRS[k] = cylS(sc['head_d'], (x, ys, z), (x, yh + sg * SEAT_TOL, z))
        except Exception as ex: e.update(error=str(ex)[:120], tip_ok=False, engagement_ok=False, head_ok=False, tool_ok=False, no_intersection=False, bearing_ok=False, bearing_stress_ok=False, recess_fhead1_ok=False); EXFB.append('screw ' + k)
        scr[k] = e; pp = [cylpts(x, z, sc['head_d'] / 2, ys, yh + sg * SEAT_TOL)]   # rev 5: the sweeps, the cables and the T06-to-hub gate see the head on the HIGH seat
        if past > 0: pp.append(cylpts(x, z, sc['d'] / 2, yi, yt))
        pp = np.vstack(pp); SCRP.append(pp); SCRK += [k] * len(pp)
        print('  screw', k, e, flush=True)
    RES['screw_bodies'] = scr; RES['screw'] = {k: SCREW[k] for k in ACTIVE}
    RES['screw_rule'] = 'tip (longest screw, low seat) >= 0.5 inside the wall or >= 1.0 to anything behind it; engagement (shortest, high seat) >= %g; head >= 0.3 under the recess rim on the high seat in all 16 sectors (T06: proud by design, hub-cover gap instead); head bearing measured on the solid at 0 and 0.4 pct shrink: area >= 45 pct of the d5.7 / d3.4 annulus and >= 200 deg covered at r 2.5 (BEAR_MIN / BEAR_ANG / BEAR_RA); free d6 driver length >= %g; heads + tips join the cover cloud for the sweeps and the cables' % (ENG_NEED, TOOL_NEED)
    HD = np.vstack(SCRP); HDK = np.array(SCRK); trh = cKDTree(HD)
    SV = np.vstack([SV, HD]); tr = cKDTree(SV); SLO, SHI = SV.min(0), SV.max(0); print('cover + screw samples for the sweeps and cables', len(SV), flush=True); dump()
    # ---- slide-off (K-SLIDEOFF1 / A10): each half moved stepwise along its removal direction at its service pose against SBOD (metal, screws, plug envelopes, spring-2 kit,
    # the neighbour covers that are on, the other half), exact volume; > 0.5 mm3 = hook. Steps <= 1 to 6, 2 after.
    sl = {}
    if SLIDE:
        for nm_ in HV:
            sv = SERVICE[nm_]; q = sv['q']; dy = sv['dy']; sl[nm_] = {}
            for step in [0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0] + [float(v_) for v_ in range(8, 81, 2)]:   # rev 4: <= 2 mm all the way (job 24: the CV3_out hook showed at one 5 mm step only)
                mv = at(HV[nm_].translate(cq.Vector(0, dy * step, 0)), 2, q); bm = mv.BoundingBox()
                for k, b_, bb in SBOD[nm_]:
                    if not bbhit(bm, bb): continue
                    try:
                        ix = mv.intersect(b_); vv = ix.Volume()
                        if vv > 0.5: c_ = ix.BoundingBox(); sl[nm_].setdefault('%g' % step, {})[k] = (round(vv, 2), 'bbox (service pose)', bbl(c_))
                    except Exception as e: sl[nm_].setdefault('%g' % step, {})[k] = 'failed: %s' % str(e)[:60]; EXFB.append('slide-off %s %g %s' % (nm_, step, k))
            print('  slide-off', nm_, 'dy', dy, 'pose', q or 'home', 'neighbour covers off:', list(sv['off']) or 'none', sl[nm_], round(time.time() - t0), 's', flush=True)
    else: print('  !! slide-off NOT RUN (SLIDE=0): verdict slide_off False', flush=True)
    RES['slide_off_hooks_mm3'] = sl; print('slide-off hooks, mm3 by step (need {} for both)', sl, flush=True); dump()
    # ---- neighbours over every joint, in the link-2 home frame. Links 0 / 1 over q2; links 3..6 over q3 x q4 x q5 x q6 under fw_ok; + the other soap covers' STEPs + spring-2 kit.
    FKV = {2: 37.0, 3: -91.0, 4: 23.0, 5: -17.0, 6: 51.0}
    try: FK_OK = all(np.allclose(fkR(l_, FKV)[0], xform(l_, FKV)[0], atol=1e-6) and np.allclose(fkR(l_, FKV)[1], xform(l_, FKV)[1], atol=1e-4) for l_ in (1, 2, 3, 4, 5, 6))
    except Exception as e: FK_OK = False; print('  FK validation raised', e, flush=True)
    XF = fkR if FK_OK else xform; print('numpy FK matches posed_one:', FK_OK, '(False = the slow CAD transform is used)', flush=True)
    nb, nbh = {}, {}; NPOSE = dict(q2=0, link3=0, link4=0, link5=0, link6=0, forbidden_skipped=0)
    def sweep(name, X, C8, li, q, T2=None):
        R2, o2 = T2 if T2 is not None else XF(2, q); Rn, on = XF(li, q); c8 = ((C8 @ Rn.T + on) - o2) @ R2
        if (c8.min(0) > SHI + 30).any() or (c8.max(0) < SLO - 30).any(): return
        Xh = ((X @ Rn.T + on) - o2) @ R2
        d, i = tr.query(Xh, distance_upper_bound=30.0); j = int(d.argmin())
        if np.isfinite(d[j]) and d[j] < nb.get(name, (1e9,))[0]: nb[name] = (round(float(d[j]), 2), {int(a_): float(b_) for a_, b_ in q.items()}, r1(SV[i[j]]))
        d, i = trh.query(Xh, distance_upper_bound=30.0); j = int(d.argmin())
        if np.isfinite(d[j]) and d[j] < nbh.get((name, str(HDK[i[j]])), (1e9,))[0]: nbh[(name, str(HDK[i[j]]))] = (round(float(d[j]), 2), {int(a_): float(b_) for a_, b_ in q.items()})
    def c8of(X): lo, hi = X.min(0), X.max(0); return np.array([(a_, b_, c_) for a_ in (lo[0], hi[0]) for b_ in (lo[1], hi[1]) for c_ in (lo[2], hi[2])])
    NB = {}
    for k, (s_, li, kind) in list(BOD.items()) + list(NBS.items()):
        if li != 2: X = dense(s_, 1.0 if kind == 'nbcover' else 1.5); NB[k] = (X, c8of(X), li)
    X = dense(GRIP_REAL, 2.5); NB['GRIP_REAL'] = (X, c8of(X), 6)
    BYL = {l_: [k for k, v_ in NB.items() if v_[2] == l_] for l_ in range(7)}
    for q2 in np.arange(Q2[0], Q2[1] + 0.01, 2.0):
        q = {2: float(q2)}; T2 = XF(2, q); NPOSE['q2'] += 1                     # fw_ok(q2, 0, 0) is True for every q2 in range: links 0 / 1 against link 2 depend on q2 only
        for l_ in (0, 1):
            for k in BYL[l_]: sweep(k, NB[k][0], NB[k][1], l_, q, T2)
    print('q2 sweep', round(time.time() - t0), 's', flush=True)
    Q4S = (-88.0, -60.0, -30.0, 0.0, 30.0, 60.0, 85.0); Q5S = (-90.0, -60.0, -40.0, 0.0, 40.0, 60.0, 90.0); Q6S = (-135.0, -90.0, -45.0, 0.0, 45.0, 90.0, 135.0); T2H = (np.eye(3), np.zeros(3))
    for q3 in np.r_[np.arange(Q3[0], Q3[1] + 0.01, 2.5), Q3[1]]:
        q3 = float(q3); NPOSE['link3'] += 1
        for k in BYL[3]: sweep(k, NB[k][0], NB[k][1], 3, {3: q3}, T2H)        # link 3 depends on q3 only; every q3 in range is allowed for some q2 / q4
        for q4 in Q4S:
            if not fw_ok(186.0, q3, q4): NPOSE['forbidden_skipped'] += 1; continue
            NPOSE['link4'] += 1
            for k in BYL[4]: sweep(k, NB[k][0], NB[k][1], 4, {3: q3, 4: q4}, T2H)
            for q5 in Q5S:
                if not fw_ok(186.0, q3, q4, q5): NPOSE['forbidden_skipped'] += 1; continue
                NPOSE['link5'] += 1
                for k in BYL[5]: sweep(k, NB[k][0], NB[k][1], 5, {3: q3, 4: q4, 5: q5}, T2H)
                for q6 in Q6S:
                    if not fw_ok(186.0, q3, q4, q5, q6): NPOSE['forbidden_skipped'] += 1; continue
                    NPOSE['link6'] += 1
                    for k in BYL[6]: sweep(k, NB[k][0], NB[k][1], 6, {3: q3, 4: q4, 5: q5, 6: q6}, T2H)
    print('q3 x q4 x q5 x q6 sweep', NPOSE, round(time.time() - t0), 's', flush=True)
    NB_NEED = lambda k: 1.0 if (T07WASH and k in ('B3u', 'B3c')) else 2.0   # rev 13 (S7): the 1.0 fork-sheet exemption is RETIRED with the T07 washer; 2.0 for every moving neighbour. rev 12:                 # fork sheets pass 1.0 beside the lip by design (room wall-to-fork 3.00 = 1.2 + 0.8 + 1.0), everything else 2.0
    nbx = {}                                                                 # exact OCC distance for the rows within 1.0 of their need (K-GRIDREAD1): replaces the sampled value in the gate
    for k, v_ in sorted(nb.items(), key=lambda t: t[1][0] - NB_NEED(t[0]))[:14]:
        if v_[0] >= NB_NEED(k) + 1.0: continue
        try:
            s_, li = (GRIP_REAL, 6) if k == 'GRIP_REAL' else (BOD[k][0], BOD[k][1]) if k in BOD else (NBS[k][0], NBS[k][1]); b_ = posed_one(s_, li, v_[1])
            nbx[k] = dict(sampled=v_[0], q=v_[1], exact={nm_: round(dist(posed_one(h_, 2, v_[1]), b_), 3) for nm_, h_ in HALVES}, overlap_mm3=round(sum(posed_one(h_, 2, v_[1]).intersect(b_).Volume() for nm_, h_ in HALVES), 3))
        except Exception as e: nbx[k] = dict(sampled=v_[0], q=v_[1], exact='failed: %s' % str(e)[:60]); EXFB.append('neighbour exact ' + k)
        print('  neighbour exact', k, nbx[k], flush=True)
    frss = {}                                                                # rev 9: fork sheet B3c moved 1.16 (the -RSS of the wall-to-fork room) towards the bar, EXACT, 21 q3 angles
    try:
        _b3 = BOD['B3c'] if 'B3c' in BOD else NBS['B3c']
        _qf = [Q3[0] + (Q3[1] - Q3[0]) * i_ / 20.0 for i_ in range(21)] + ([6.0, -182.5] if FRSS_OVER else []); frss_o = {}   # rev 14 (R2): + the two overshoot angles (as covergap66.py's row A grid -182.5 .. 6)
        for q3_ in _qf:
            b_ = posed_one(_b3[0], _b3[1], {3: q3_}).translate(cq.Vector(0.0, 1.16, 0.0))
            for nm_, h_ in HALVES:
                d_ = dist(h_, b_)
                if nm_ not in frss or d_ < frss[nm_][0]: frss[nm_] = (round(d_, 3), round(q3_, 1))
                if q3_ in (6.0, -182.5) or abs(q3_ - Q3[0]) < 1e-9 or abs(q3_ - Q3[1]) < 1e-9: frss_o.setdefault(nm_, {})['%g' % q3_] = round(d_, 3)
        RES['fork_sheet_at_minus_rss'] = dict(shift_y=1.16, rows=frss, at_range_ends_and_overshoot=frss_o, angles=len(_qf), need=FRSS_NEED, note='gap, q3 of the minimum; B3c as modelled, moved +1.16 in y')
    except Exception as e: RES['fork_sheet_at_minus_rss'] = dict(error=str(e)[:120]); frss = {}; EXFB.append('fork sheet at -RSS')
    print('fork sheet B3c at -RSS (moved 1.16 towards the bar), exact min gap per half over %d q3 angles%s (need %g):' % (21 + (2 if FRSS_OVER else 0), ' incl. the overshoot +6 / -182.5' if FRSS_OVER else '', FRSS_NEED), RES['fork_sheet_at_minus_rss'], flush=True)
    def nbv(k):
        e_ = nbx.get(k)
        if e_ and isinstance(e_.get('exact'), dict): return 0.0 if e_.get('overlap_mm3', 0) > 0.01 else min(min(e_['exact'].values()), nb[k][0] + 0.5)   # the sampled row may sit on a screw point: never more than it + 0.5
        return nb[k][0]
    nb_low = {k: nbv(k) for k in nb if KIND.get(k) not in ('capenv', 'spring2kit') and nbv(k) < NB_NEED(k) - EPS}; nb_low_env = {k: nbv(k) for k in nb if KIND.get(k) == 'capenv' and nbv(k) < 2.0 - EPS}
    nb_low_kit = {k: nbv(k) for k in nb if KIND.get(k) == 'spring2kit' and nbv(k) < 2.0 - EPS}
    nbh_rows = {'%s | %s' % k: v_ for k, v_ in sorted(nbh.items(), key=lambda t: t[1][0])[:12]}; nbh_low = {'%s | %s' % k: v_[0] for k, v_ in nbh.items() if v_[0] < 2.0 - EPS}
    t06hub = min([v_[0] for k, v_ in nbh.items() if k == ('CV1_hub', 'T06')] or [None]) if 'T06' in ACTIVE else 'T06 not used'
    t06x = None                                                          # rev 8 (F7): EXACT T06 head (flange max, high seat) to the hub cover at 8 q2 angles; the gate takes the smaller of sampled / exact
    if 'T06' in ACTIVE and 'CV1_hub' in NBS and 'T06' in SCRS:
        try: t06x = {q2_: round(dist(posed_one(SCRS['T06'], 2, {2: q2_}), NBS['CV1_hub'][0]), 3) for q2_ in (-10.0, 0.0, 30.0, 60.0, 90.0, 130.0, 160.0, 186.0)}
        except Exception as e: t06x = None; EXFB.append('T06 head exact to CV1_hub'); print('  T06 head exact failed', str(e)[:80], flush=True)
        if t06x: t06hub = min([min(t06x.values())] + ([t06hub] if isinstance(t06hub, float) else []))
    RES['t06_head_to_hub_exact_by_q2'] = t06x; print('T06 head (flange d6.9, high seat) to CV1_hub, exact by q2 (need 2.0):', t06x, '| gated value', t06hub, flush=True)
    RES['neighbour_min_gap'] = worst(nb, 22); RES['neighbour_exact'] = nbx; RES['neighbour_under_need'] = dict(metal_and_covers=nb_low, plug_envelopes=nb_low_env, spring2_kit=nb_low_kit); RES['neighbour_poses'] = NPOSE
    RES['screw_min_gap'] = nbh_rows; RES['screw_under_2'] = nbh_low; RES['t06_head_to_hub_cover'] = t06hub
    print('neighbour min gap over the swings (need >= 2; fork sheets B3u / B3c >= 1): gap, pose, cover point', RES['neighbour_min_gap'], flush=True)
    print('neighbours under their need (exact where taken): metal + covers', nb_low, '| plug envelopes', nb_low_env, '| spring-2 kit', nb_low_kit, flush=True)
    print('screw heads / tips min gap to the neighbours (sampled, need >= 2)', nbh_rows, '| under 2:', nbh_low, '| T06 head (high seat) to CV1_hub (hand 2.15 with the hub mouth at y -42.8):', t06hub, flush=True); dump()
    # ---- second J2 spring: distance of every +y skin sample from the spring line A'(q2) -> B' (x-z), less the half band
    S_ = SV[SV[:, 1] > WO + 0.5][:, [0, 2]]; best = (1e9, None, None)
    for q in np.arange(Q2[0], Q2[1] + 0.01, 2.0):
        a = np.array(rot2(SP_A, J2, -float(q))); b = np.array(SP_B); ab = b - a; tt = np.clip(((S_ - a) @ ab) / (ab @ ab), 0, 1); d = np.linalg.norm(S_ - (a + tt[:, None] * ab), axis=1)
        j = int(d.argmin())
        if d[j] < best[0]: best = (float(d[j]), float(q), r1(S_[j]))
    RES['spring2_line_min_dist'] = dict(dist=round(best[0], 2), q2=best[1], at_xz=best[2], need=SP_W)
    print('second J2 spring: nearest +y skin (and T04 head) to the spring line (x-z; need >= %g, coil r 12.7)' % SP_W, RES['spring2_line_min_dist'], flush=True)
    if SPRING_POD:
        env = {}
        for f in ('envelope_coil_link2', 'envelope_anchor_link2'):
            p_ = os.path.join(KIT, f + '.step')
            if os.path.exists(p_): d, _ = tr.query(dense(cq.importers.importStep(p_).val(), 1.5)); env[f] = round(float(d.min()), 2)
        RES['spring_kit_min_gap'] = env; print('spring kit envelope gaps (coil / anchor envelope need >= 3)', env, flush=True)
    # ---- cables (s18 cable model: cable_screen.py's items / grids / fk): centre lines in the link-2 frame, pose by pose, under fw_ok (cable_screen.cloud_in only applies
    # V2-FOLDWRIST: K-FWRULES1). gap = distance to the cover + screw cloud - cable radius; need 3.0 for every cable. Forbidden-pose rows are reported apart, not gated.
    CAB_NEED = 3.0; CAB_ERR = 0.02; CAB_SAMP = 0.10; CAB_XWIN = 1.0; CABC = {}; cabe = {}   # rev 12 (2): rows sampled under need + CAB_XWIN are measured exactly (centre line as segments) and gated at need + CAB_ERR; the sampled value alone would need + CAB_SAMP
    CAB_REQ = ('loop J2', 'loop J3'); cab, cabx, cabh = {}, {}, {}; cab_err = None; slc = {}; slc_err = 'not run'; SLC_NEED, SLC_SAMP, SLC_MAX = 1.0, 0.4, 80.0; cposes = [0, 0]
    try:
        import io, contextlib, itertools
        src = open(os.path.join(HERE, 'cable_screen.py')).read(); src = src[:src.index('def gap(')]
        cs = {'__name__': 'cs', '__file__': os.path.join(HERE, 'cable_screen.py')}
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'cable_screen.py', 'exec'), cs)
        c_items, c_QR, c_fk = cs['items'], cs['QR'], cs['fk']; names = sorted(set(str(it[0]) for it in c_items)); print('cables in the model:', names, flush=True)
        miss = [n_ for n_ in CAB_REQ if n_ not in names]
        if miss: cab_err = 'cable model has no %s (v2_arm_r14/diag/loops/*.npz not in this checkout?)' % miss; print('  !!', cab_err, flush=True)
        # rev 14 (Astra 66 item 7; coordinator 12-17): the elbow loops' OWN shapes at the overshoot -182.5. The line above (S10) only adds -182.5 to FREE joint grids; 'loop J3' and 'loop AB2' carry
        # joint 3 in their stored shapes, and cable_fast.py drops every stored shape below the soft limit (q < QR[j][0] - 0.1), so their -182.5 shape (in the npz since 12-17) never became an item.
        # It is read here straight from the npz and added as an item of its own (same densifier, same diameter rule). Missing shape = OSL says so and the new verdict key is False.
        c_items = list(c_items); OSQ = -182.5; OSL = {}
        for nm_ in ('J3', 'AB2'):
            n_ = 'loop ' + nm_; f_ = os.path.join(os.path.dirname(ARM), 'diag', 'loops', nm_ + '.npz')
            if any(str(it[0]) == n_ and abs(float(it[4].get(3, 0.0)) - OSQ) < 0.05 for it in c_items): OSL[n_] = dict(shape='already an item of the cable model'); continue
            try:
                z_ = np.load(f_); k_ = [i_ for i_, v_ in enumerate(z_['q']) if abs(float(v_) - OSQ) < 0.05]
                if int(z_['joint']) != 3 or not k_: OSL[n_] = dict(shape='NO %g shape in %s (poses %s)' % (OSQ, os.path.basename(f_), [float(v_) for v_ in z_['q']][:3])); continue
                d_ = {'loop J2': 13.4, 'loop J3': 12.4}.get(n_, float(z_['d'])); c_items.append((n_, 2, d_, cs['CF']['dens'](np.asarray(z_['pts'][k_[0]], float)), {3: OSQ})); OSL[n_] = dict(shape='read from %s (%d poses, md5 %s), d %g' % (os.path.basename(f_), len(z_['q']), hashlib.md5(open(f_, 'rb').read()).hexdigest()[:8], d_))
            except Exception as e: OSL[n_] = dict(shape='FAILED to read %s: %s' % (os.path.basename(f_), str(e)[:80]))
        for n_, L_, dc, xc_, own_ in c_items:
            n_ = str(n_); js = [j for j in range(min(L_, 2) + 1, max(L_, 2) + 1) if j not in own_]
            if n_ in OSL and abs(float(own_.get(3, 0.0)) - OSQ) < 0.05: OSL[n_].update(evaluated=True, gap='not within 30 of the band')
            if len(js) > 2: continue
            grids = [np.unique(np.r_[0.0, np.linspace(*c_QR[j], 9), [-182.5] if j == 3 else []]) for j in js]; xc_ = np.asarray(xc_, float)   # rev 13 (S10, Astra 61 finding 6): + the elbow overshoot -182.5
            for combo in (itertools.product(*grids) if js else [()]):
                q = dict(own_); q.update({j: float(v_) for j, v_ in zip(js, combo)})
                if q.get(4, 0.0) > 85.0: continue                            # rev 12 (K-FEASIBLEQ4): cable_screen.allowed() is no longer used here: it reads a MISSING q4 as 0 and so dropped every elbow angle under -140 for cables that do not move with the wrist (loop J3's folded shapes, the link-3 fixed runs)
                q3_ = q.get(3, 0.0); legal = fw_ok(q.get(2, 186.0) if L_ <= 2 else 186.0, q3_, q.get(4, 30.0 if q3_ < -140.0 else 0.0), q.get(5, 0.0), q.get(6, 0.0)); cposes[0 if legal else 1] += 1   # a joint the cable does not depend on is set feasibly: q4 30 under elbow -140
                Rc, tc = c_fk(L_, q); Rs, ts = c_fk(2, q); loc = (xc_ @ Rc.T + tc - ts) @ Rs; m_ = np.all((loc > SLO - 30) & (loc < SHI + 30), axis=1)
                if not m_.any(): continue
                idx_ = np.flatnonzero(m_); loc = loc[m_]; d, i = tr.query(loc, distance_upper_bound=30.0); j = int(np.argmin(d))
                if not np.isfinite(d[j]): continue
                gv_ = round(float(d[j] - dc / 2), 2); tgt = cab if legal else cabx
                if n_ in OSL and abs(float(q.get(3, 0.0)) - OSQ) < 0.05: OSL[n_].update(gap=gv_, legal=bool(legal), need=CAB_NEED, sampled=True, cable_pt=r1(loc[j]), cover_pt=r1(SV[i[j]]), q={int(a_): float(b_) for a_, b_ in q.items()})
                if legal and gv_ < CAB_NEED + CAB_XWIN: CABC.setdefault(n_, []).append((gv_, loc.copy(), idx_.copy(), loc[j].copy(), float(dc), {int(a_): float(b_) for a_, b_ in q.items()}))
                if gv_ < tgt.get(n_, dict(gap=1e9))['gap']: tgt[n_] = dict(gap=gv_, d=dc, link=L_, q={int(a_): float(b_) for a_, b_ in q.items()}, cable_pt=r1(loc[j]), cover_pt=r1(SV[i[j]]))
                if legal:
                    d, i = trh.query(loc, distance_upper_bound=30.0); j = int(np.argmin(d))
                    if np.isfinite(d[j]) and d[j] - dc / 2 < cabh.get((n_, str(HDK[i[j]])), (1e9,))[0]: cabh[(n_, str(HDK[i[j]]))] = (round(float(d[j] - dc / 2), 2), {int(a_): float(b_) for a_, b_ in q.items()})
        try:                                                                 # slide-off against the cables in their service-pose shape (as soap_forearm.py rev 9): sampled
            for nm_ in HV:
                sv = SERVICE[nm_]; qs = sv['q']; dy = sv['dy']; Xh = CLH[nm_]; t2 = cKDTree(Xh[:, [0, 2]]); lo2, hi2 = Xh[:, [0, 2]].min(0), Xh[:, [0, 2]].max(0); e_ = {}; pick = {}
                for i_, it in enumerate(c_items):
                    a_ = sum(abs(float(v_) - qs.get(j, 0.0)) for j, v_ in it[4].items())
                    if str(it[0]) not in pick or a_ < pick[str(it[0])][0]: pick[str(it[0])] = (a_, i_)
                for n_, (a_, i_) in sorted(pick.items()):
                    _, L_, dc, xc_, own_ = c_items[i_]; q = {j: float(v_) for j, v_ in qs.items()}; q.update({j: float(v_) for j, v_ in own_.items()})
                    Rc, tc = c_fk(L_, q); Rs, ts = c_fk(2, q); loc = (np.asarray(xc_, float) @ Rc.T + tc - ts) @ Rs; r_ = dc / 2.0; bst = None
                    for c in loc[np.all((loc[:, [0, 2]] > lo2 - 12) & (loc[:, [0, 2]] < hi2 + 12), axis=1)]:
                        ii = t2.query_ball_point(c[[0, 2]], r_ + 6.0)
                        if not ii: continue
                        p = Xh[ii]; s0 = np.clip((c[1] - p[:, 1]) * dy, 0.0, SLC_MAX); dd = np.sqrt((p[:, 0] - c[0]) ** 2 + (p[:, 2] - c[2]) ** 2 + (p[:, 1] + dy * s0 - c[1]) ** 2) - r_; j = int(np.argmin(dd))
                        if bst is None or dd[j] < bst[0]: bst = (float(dd[j]), float(s0[j]), p[j], c, float(np.linalg.norm(p[j] - c) - r_))
                    if bst is not None and bst[0] < 6.0:
                        e_[n_] = dict(slide_min_gap=round(bst[0], 2), at_slide=round(bst[1], 1), cover_pt_installed=r1(bst[2]), cable_pt=r1(bst[3]), installed_gap_same_pair=round(bst[4], 2), d=dc,
                                      cable_shape_pose={int(a__): float(b__) for a__, b__ in q.items()}, ok=bool(bst[0] >= SLC_NEED + SLC_SAMP))
                slc[nm_] = dict(sorted(e_.items(), key=lambda t: t[1]['slide_min_gap']))
            slc_err = None
        except Exception as e: slc_err = str(e)[:200]
    except Exception as e: cab_err = 'not run: %s' % str(e)[:200]; print('cable check not run:', e, flush=True)
    # rev 12 (2): EXACT distance for every cable whose sampled gap is under need + CAB_XWIN: the centre line near the place as straight segments between consecutive model points
    # (a run is broken where points were dropped or lie more than 3 mm apart), OCC distance to both halves and the screw heads, less the cable radius. The 4 lowest poses per cable.
    for n_, L_ in CABC.items():
        try:
            best_ = None
            for gv_, loc_, idx_, pw_, dc_, q_ in sorted(L_, key=lambda t: t[0])[:4]:
                eds = []
                for a_ in range(len(loc_) - 1):
                    if idx_[a_ + 1] != idx_[a_] + 1: continue
                    pa_, pb_ = loc_[a_], loc_[a_ + 1]; l_ = float(np.linalg.norm(pb_ - pa_))
                    if l_ < 1e-6 or l_ > 3.0 or min(np.linalg.norm(pa_ - pw_), np.linalg.norm(pb_ - pw_)) > 25.0: continue
                    eds.append(cq.Edge.makeLine(cq.Vector(*[float(c_) for c_ in pa_]), cq.Vector(*[float(c_) for c_ in pb_])))
                if not eds: continue
                w_ = cq.Compound.makeCompound(eds); dd_ = {nm_: dist(w_, h_) for nm_, h_ in HALVES}; dd_.update({'screw ' + k_: dist(w_, s__) for k_, s__ in SCRS.items()})
                if min(dd_.values()) < 0: raise RuntimeError('distance not done')
                who_ = min(dd_, key=dd_.get); ex_ = round(float(dd_[who_]) - dc_ / 2.0, 3)
                if best_ is None or ex_ < best_['exact_gap']: best_ = dict(exact_gap=ex_, nearest=who_, sampled_gap_same_pose=gv_, q=q_, segments=len(eds), d=dc_)
            if best_ is None: raise RuntimeError('no segment near the place')
            best_.update(need=round(CAB_NEED + CAB_ERR, 3), margin_over_need=round(best_['exact_gap'] - CAB_NEED - CAB_ERR, 3), ok=bool(best_['exact_gap'] >= CAB_NEED + CAB_ERR - EPS)); cabe[n_] = best_
        except Exception as e: cabe[n_] = dict(error=str(e)[:100], ok=False); EXFB.append('cable exact ' + n_)
        print('  cable exact (segments to solid, less the radius; need %g + %g)' % (CAB_NEED, CAB_ERR), n_, cabe[n_], flush=True)
    def cabv(k):
        """the gated cable value and its need: exact + CAB_ERR where measured; else the sampled value, which is only trusted with CAB_SAMP on top"""
        e_ = cabe.get(k)
        if e_ and 'exact_gap' in e_: return e_['exact_gap'], CAB_NEED + CAB_ERR
        return cab[k]['gap'], CAB_NEED + CAB_SAMP
    RES['cable_exact'] = cabe; RES['cable_gate'] = dict(need=CAB_NEED, exact_error=CAB_ERR, sampled_error=CAB_SAMP, exact_window=CAB_XWIN, note='exact = OCC distance from the centre line (straight segments between model points; chord sag 0.004 at a 0.9 step on r 25) to both halves and the screw heads, less the cable radius; sampled = 0.7 mm cover cloud (tessellation 0.3) against the model points')
    cab = dict(sorted(cab.items(), key=lambda t: t[1]['gap'])); cab_low = {k: dict(v_, gated=cabv(k)[0], gated_need=round(cabv(k)[1], 3)) for k, v_ in cab.items() if cabv(k)[0] < cabv(k)[1] - EPS}; cabh_low = {'%s | %s' % k: v_ for k, v_ in cabh.items() if v_[0] < CAB_NEED - EPS}
    RES['cable_min_gap'] = cab; RES['cable_under_3'] = cab_low; RES['cable_to_screws_under_3'] = cabh_low; RES['cable_error'] = cab_err; RES['cable_poses'] = dict(legal=cposes[0], firmware_forbidden_not_gated=cposes[1])
    RES['cable_forbidden_pose_gap_under_3'] = {k: v_ for k, v_ in cabx.items() if v_['gap'] < CAB_NEED}
    RES['slide_off_cables'] = dict(by_half=slc, error=slc_err, need=SLC_NEED, sampling_allowance=SLC_SAMP, slide_mm=SLC_MAX, note='cable shapes at each half\'s service pose; sampled centre line to cover')
    print('cable gaps, SAMPLED (finds the place; need >= %g; gated: exact + %g where a row is under %g, else sampled + %g): gap, pose, cable point, cover point' % (CAB_NEED, CAB_ERR, CAB_NEED + CAB_XWIN, CAB_SAMP), {k: v_ for k, v_ in list(cab.items())[:10]}, flush=True)
    print('cable gaps GATED (value, need):', {k: (cabv(k)[0], round(cabv(k)[1], 3)) for k in list(cab)[:10]}, flush=True)
    for k, v_ in cab_low.items(): print('  CABLE UNDER %g:' % CAB_NEED, k, v_, flush=True)
    try: RES['cable_overshoot_loops'] = OSL
    except NameError: OSL = {}; RES['cable_overshoot_loops'] = OSL
    for k in ('loop J3', 'loop AB2'): print('  cable OVERSHOOT row, elbow -182.5 (the loop\'s own stored shape; sampled gap to the band + its screws, need %g; it is also inside the gated minimum of that cable):' % CAB_NEED, k, OSL.get(k, 'NOT EVALUATED'), flush=True)
    print('cable poses', RES['cable_poses'], '| under 3 only in firmware-forbidden poses (reported, NOT gated):', RES['cable_forbidden_pose_gap_under_3'], '| cables to screw heads / tips under 3:', cabh_low, '| error', cab_err, flush=True)
    print('slide-off vs cables at the service pose (sampled gap under 6 listed; need %g + %g sampling)' % (SLC_NEED, SLC_SAMP), slc, 'error', slc_err, flush=True)
    # ---- verdict: every check is a boolean; not run / missing input = False
    V.update(inputs_complete=not MISSING, exact_checks_no_fallback=not EXFB,
             screws_tip_ok=bool(scr) and all(v_.get('tip_ok') for v_ in scr.values()), screws_engagement_ok=bool(scr) and all(v_.get('engagement_ok') for v_ in scr.values()),
             screws_heads_recessed=bool(scr) and all(v_.get('head_ok') for k, v_ in scr.items() if k != 'T06'), screws_no_intersection=bool(scr) and all(v_.get('no_intersection') for v_ in scr.values()),
             screws_tool_access=bool(scr) and all(v_.get('tool_ok') for v_ in scr.values()), screws_head_bearing_ok=bool(scr) and all(v_.get('bearing_ok') for v_ in scr.values()),
             screws_bearing_stress_le_limit=bool(scr) and all(v_.get('bearing_stress_ok') for k, v_ in scr.items() if k in CLAMP + SNUG) and all(k in scr for k in CLAMP + SNUG if k in ACTIVE),
             washer_bore_covered_datums=all(scr.get(k, {}).get('washer_fit', {}).get('bore_covered') for k in CLAMP if k in ACTIVE and (k != 'T05' or T05REC < 5.0)), washer_displaced_supported=all(scr.get(k, {}).get('washer_displaced', {}).get('ok') for k in CLAMP if k in ACTIVE),   # rev 13: every washered screw (T05 too with the d9.3 recess); T07 has no washer
             floor_under_washer_supported=all(scr.get(k, {}).get('floor_under_washer', {}).get('ok') for k in CLAMP if k in ACTIVE),   # rev 14 (C1): this key had slid behind the comment above in rev 13 and was not in job 66's verdict
             t06_locator_trap_ok=bool('T06' not in ACTIVE or scr.get('T06', {}).get('bearing_ok')), screws_recess_fhead1=bool(scr) and all(v_.get('recess_fhead1_ok') for v_ in scr.values()),
             t06_head_to_hub_cover_ge_2=bool('T06' not in ACTIVE or (isinstance(t06hub, float) and t06hub >= 2.0 - EPS)),
             slide_off=bool(SLIDE) and len(sl) == 2 and not any(sl.values()), slide_off_cables=bool(slc_err is None and len(slc) == 2 and all(v_['ok'] for h_ in slc.values() for v_ in h_.values())),
             neighbours_ge_2=bool(nb) and not nb_low, neighbour_plug_envelopes_ge_2=not nb_low_env, neighbour_spring2_kit_ge_2=not nb_low_kit, screws_to_neighbours_ge_2=not nbh_low,
             spring2_line_ge_15=bool(best[0] >= SP_W - EPS), cables_model_run=cab_err is None, cables_ge_3=cab_err is None and not cab_low, cables_to_screws_ge_3=cab_err is None and not cabh_low)
    V['cables_overshoot_loop_shapes_evaluated'] = bool(all(OSL.get(k, {}).get('evaluated') for k in ('loop J3', 'loop AB2')))   # rev 14: the -182.5 shapes of both elbow loops were found and run
    V[FRSS_KEY] = bool(len(frss) == 2 and all(v_[0] >= FRSS_NEED - EPS for v_ in frss.values()))   # rev 14 (R2): need 2.0 (key fork_sheet_at_minus_rss_ge_2); FRSS_NEED=1.5 gives rev 13's key and need
    if not SPRING2_KIT: V.pop('neighbour_spring2_kit_ge_2')
    if not SPRING2_BAND:                                                 # rev 5 (3): closed wall = no second spring: the line distance is reported, not gated
        V.pop('spring2_line_ge_15'); print('spring-2 line: SPRING2_BAND=0 (closed +y wall, spring 2 withdrawn): spring2_line_ge_15 is NOT in the verdict; distance reported only:', RES['spring2_line_min_dist'], flush=True)
    V['not_true'] = sorted(k for k, v_ in V.items() if isinstance(v_, bool) and not v_); V['all_true'] = not V['not_true']
    RES['verdict'] = V; RES['exact_fallbacks'] = EXFB
    RES['verdict_notes'] = dict(t06_head_to_hub_cover_ge_2='False while CV1_hub.step is missing (the head cannot be checked) or under 2.0', inputs_complete='False while any neighbour STEP (or, with SPRING2_KIT=1, a spring-2 kit file) is missing: see inputs_missing',
                                all_true='every boolean above True; says nothing about the items in the header left for main (T06 hole, print orientation)')
    print('VERDICT', V, flush=True); print('all_true', V['all_true'], '| not True now:', V['not_true'], flush=True)
    dump()

# ------------------------------------------------ renders (white cover on the arm, as the pilot)
if RENDER:
    try:
        CQW = os.environ.get('CQW', '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop'); sys.path.insert(0, CQW)
        from cqw import render as R
        COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.55, 0.57, 0.6), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72),
                   bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24))
        NBC = []                                                         # the neighbouring soap covers, light grey, so the tucks under them show
        for f, li in (('CV3_out', 3), ('CV3_in', 3), ('CV1_hub', 1)):
            p_ = os.path.join(OUT, f + '.step')
            if os.path.exists(p_): NBC.append((cq.importers.importStep(p_).val(), li))
        def scene(q, parts, only2=False, nbc=True):
            it = []
            def add(s, col):
                Pp, Tt, _ = R._tris(s, 0.3); it.append((Pp, Tt, np.tile(col, (len(Tt), 1)), []))
            for k, (s_, li, kind) in P.items():
                if k == 'GRIP' or kind in ('capenv', 'cover') or k.startswith('h_CVsk') or (only2 and li != 2): continue
                add(posed_one(s_, li, q), COL.get(kind, (0.5, 0.5, 0.5)))
            if not only2: add(posed_one(GRIP_REAL, 6, q), COL['proxy'])
            if nbc and not only2:
                for s_, li in NBC: add(posed_one(s_, li, q), (0.8, 0.8, 0.82))
            for s_, col in parts: add(posed_one(s_, 2, q), col)
            return R._vtk_scene(it, (1500, 1050))
        def shot(vt, dvec, path, f, sc):
            vtk_, ren, w = vt; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.array(f, float); d = np.asarray(dvec, float); d /= np.linalg.norm(d)
            cam.SetFocalPoint(*f); cam.SetPosition(*(f + 3000 * d)); cam.SetViewUp(0, 0, 1); cam.SetParallelScale(sc); ren.ResetCameraClippingRange()
            light = vtk_.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(0.3, 0.6, 1); ren.RemoveAllLights(); ren.AddLight(light)
            w.Render(); f_ = vtk_.vtkWindowToImageFilter(); f_.SetInput(w); f_.ReadFrontBufferOff(); f_.Update()
            wr = vtk_.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f_.GetOutputPort()); wr.Write(); print('wrote', path, flush=True)
        W = (0.95, 0.95, 0.93); W2 = (0.9, 0.93, 0.97); both = [(half_o.val(), W), (half_i.val(), W)]
        RES['render_colours'] = dict(CV2_halves='white (0.95, 0.95, 0.93); in the CV2_halves_* views CV2_in is the bluish white (0.9, 0.93, 0.97)', neighbour_soap_covers_CV3_CV1_hub='light grey (0.8, 0.8, 0.82), only in the *_covers views and the pose views',
                                     arm_by_kind=COL, gripper='proxy colour (0.62, 0.66, 0.72)', not_drawn='plug / cap envelopes, arm_v2b cover placeholders, cables, spring-2 kit, CV1_front / CV1_rear',
                                     inside_views='CV2_in_inside_a / _b and CV2_in_T06_pad (close-up from -y): CV2_in ALONE, bluish white, no arm; CV2_out_inside_a / _b and CV2_out_T05_boss (close-up from inside): CV2_out ALONE, white, no arm')
        print('render colour map (K-RENDERCOLOR1)', RES['render_colours'], flush=True)
        VIEWS = (('iso_front', (1, -1.3, 0.8)), ('iso_out', (0.9, 1.3, 0.7)), ('side', (0.001, -1, 0.001)), ('side_out', (0.001, 1, 0.001)), ('below', (0.4, -0.6, -1)), ('top', (0.2, -0.5, 1)))
        vt = scene({}, both, nbc=False)                                  # cover on the bare arm
        for vn, d in VIEWS: shot(vt, d, os.path.join(OUT, f'CV2_home_{vn}.png'), (140, 0, 165), 190)
        vt = scene({}, both)                                             # with the forearm / hub covers
        for vn, d in VIEWS[:2]: shot(vt, d, os.path.join(OUT, f'CV2_home_{vn}_covers.png'), (140, 0, 165), 190)
        vt = scene({}, [(half_o.val(), W), (half_i.val(), W2)], only2=True)   # the two halves in two tints on the link-2 metal only: seams, tongues, lips
        for vn, d in VIEWS: shot(vt, d, os.path.join(OUT, f'CV2_halves_{vn}.png'), (160, 0, 165), 170)
        def alone(sh, col):                                              # rev 5 (2): one half with NOTHING else (rev 4's inside views were hidden behind the link-2 metal)
            Pp, Tt, _ = R._tris(sh, 0.2); return R._vtk_scene([(Pp, Tt, np.tile(col, (len(Tt), 1)), [])], (1500, 1050))
        vt = alone(half_i.val(), W2)                                     # CV2_in's inside faces +y and up: lips, risers, T07 boss, T06 pad, tongues, hood and blister cavities
        shot(vt, (0.45, 1.0, 0.7), os.path.join(OUT, 'CV2_in_inside_a.png'), (175, -15, 160), 75); shot(vt, (-0.7, 1.0, 0.45), os.path.join(OUT, 'CV2_in_inside_b.png'), (175, -15, 160), 75)   # rev 6 (4): half the scale
        shot(vt, (-0.3, -1.0, 0.35), os.path.join(OUT, 'CV2_in_T06_pad.png'), (TAPS['T06'][0], YL1, TAPS['T06'][2]), 12)   # rev 6 (4): close-up from -y: T06 pad, U-slot, recess
        vt = alone(half_o.val(), W)                                      # CV2_out's inside faces -y and down: T04 / T05 bosses, tongues, blister cavity, rail
        shot(vt, (0.45, -1.0, -0.6), os.path.join(OUT, 'CV2_out_inside_a.png'), (145, 5, 165), 65); shot(vt, (-0.7, -1.0, -0.35), os.path.join(OUT, 'CV2_out_inside_b.png'), (145, 5, 165), 65)   # rev 6 (4): half the scale
        shot(vt, (0.45, -1.0, -0.35), os.path.join(OUT, 'CV2_out_T05_boss.png'), (TAPS['T05'][0], YO - 2.5, TAPS['T05'][2]), 14)   # rev 6 (4): close-up from inside: T05 boss and hole
        vt = scene({}, [(half_o.val(), W), (half_i.val(), W2)], nbc=False)   # rev 11: close-ups of the trimmed notch, the covered top strip and the cap (CV2_in bluish white, no neighbour covers)
        shot(vt, (-0.25, -1.0, 0.55), os.path.join(OUT, 'CV2_notch_close.png'), (105, -40, 195), 48); shot(vt, (0.1, -0.35, 1.0), os.path.join(OUT, 'CV2_top_strip_close.png'), (85, -33, 209), 42)
        shot(vt, (0.15, -1.0, 0.1), os.path.join(OUT, 'CV2_cap75_close.png'), (CAPB[0], YL1, ZSB), 22)
        vt = scene({}, [(half_o.val(), W), (half_i.val(), W2)]); shot(vt, (-0.25, -1.0, 0.55), os.path.join(OUT, 'CV2_notch_close_covers.png'), (95, -40, 190), 70)   # the same with the hub cover on
        vt = scene({2: 60.0}, both); shot(vt, (1, -1.3, 0.8), os.path.join(OUT, 'CV2_q2_60_iso.png'), (80, 0, 250), 260)
        shot(vt, (0.9, 1.3, 0.7), os.path.join(OUT, 'CV2_q2_60_iso_out.png'), (80, 0, 250), 260)
        vt = scene({3: -90.0}, both); shot(vt, (1, -1.3, 0.8), os.path.join(OUT, 'CV2_q3_m90_iso.png'), (200, 0, 120), 260)
        vt = scene({2: 186.0, 3: -181.5, 4: 85.0}, both); shot(vt, (1, -1.3, 0.8), os.path.join(OUT, 'CV2_park_iso.png'), (-100, 0, 170), 300)
        shot(vt, (-0.9, 1.3, 0.7), os.path.join(OUT, 'CV2_park_iso_out.png'), (-100, 0, 170), 300)
    except Exception as e: print('renders skipped:', repr(e), flush=True)
print('done', round(time.time() - t0), 's')
