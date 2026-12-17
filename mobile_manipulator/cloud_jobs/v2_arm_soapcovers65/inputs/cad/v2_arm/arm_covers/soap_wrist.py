"""REAL CAD of the soap-bar WRIST covers (link 5 head CV5_L / CV5_R + link 4 cheek plates CV4_out / CV4_in), V2 arm, left arm, home frame (x forward, y outboard, z up).  rev 15 (2026-12-16; NEVER RUN: written without a CAD kernel, numpy hand checks only; rev 14 ran once, cloud job 52).
rev 17 (2026-12-16 night; NEVER RUN, written without a CAD kernel: py_compile, numpy on the job 62 STLs, hand arithmetic) on rev 16a (cc96ae5a, ran as job 62), after the
Astra review review/covers_1216_night/astra_62.md (its numbering). Notes: out/wrist_rev14_notes.md, section rev 17. Each geometry change has a switch back to rev 16a:
  1 Fork-leg screw bosses r 4.0 -> 4.3 (BOSSR=4.0): ring round the d6.6 head recess 1.0 (was 0.70, K-TWOLINE1). The ring is in the TWOLINE line, and every recessed seat
    (W1 .. W4, top tie) is probed on the BUILT solid: 72 directions, every 0.25 of depth, wall >= 0.835 (K-PROBEDEPTH1); the lap lands / seats are probed along z.
  6 Rear lap: the L nut block's rear -y corner is relieved to radius LAPREL_R about the yaw axis above z ZF + 2.6 (LAPRELIEF=0): the R half keeps a lip of its curved
    wall above the pocket cutter top (z ZF + 3.0, from r 28.631); the block corner stood at r 28.657 = 0.021 of interference. Now 0.29 clear. Overlap gates print the
    volume with 6 decimals and gate at 0.001 mm3 (halves, differential shrink, clamp approach, exact home pairs; the nut crush is excluded by name).
  5 Lap stacks: front land 1.0 (FRONTLAND=0: 0.85): the tongue is no longer trimmed 0.35 over the flat R floor, it runs 0.2 over it like the rear one; nut, seat and screw
    do not move. Rear: the whole nut stack and the screw seat sit 0.25 lower (REARDROP=0): pocket 0.55, pad 0.65 under the floor, seat still 0.9, land 1.0. Reason: with the
    0.2 gap between the halves CLOSED by the screw the tip came to 0.86 from the B5 plate at worst case (need 1.0); now 1.11. STACKTOL rows per lap: gap closed / open,
    print errors of pad / pocket / land +-0.1 each (the pocket error only counts when the gap is closed), nut height range, slot clearance at the start.
  7 Floor slot: the keeper tongue is measured in a slab over the floor thickness only (z ZF - 0.2 .. ZF + T + 0.2); an implausible box fails the gate floor_slot_measured;
    gates per edge (>= 1.2), corner, opening size, area. FLOORSLOT=16a: the rev 16a hand box (631.0 .. 636.5); FLOORSLOT=old: the 17.5 x 20 slot (size gate then False).
  3 / 9 Every weaker or self-defined need is printed as a 'DECLARED EXCEPTION' line (list DEX). GATES line + json gate_units per part for the aggregate (agg17.py).
  10 Fork roof look: WRITTEN BUT OFF by default (user 12-16 night: 'simplify cover geometry'); ROOFBLEND=1 builds it: the riser's outer face leans out from the pod's top edge to 0.6 inside the slab edge (gusset); the strap's top falls 1.0 from the
    notch (y 50) to the inboard end (3.2 -> 2.2 thick, material only removed); the two skirts get 0.6 chamfers on their exposed lower outside edges. Prisms and plane
    cuts only; a step that does not give one valid solid is skipped with a NOTE (line ROOFBLEND). No skirt goes further inboard.
  FORKROOF=0 (new, comparison only): the outboard fork-leg cover as a plain pod, without the roof strap / riser / feet / skirts / rib. Default 1.
  2 Cables: NO geometry change. LOOPS_DIR=<folder> reads the loop clouds from there; the excluded loop rows are DECLARED EXCEPTION lines; new boolean
    cables_ge_3_incl_excluded_loops (information, not in all_true).
  Arm: written against arm_v2b.py e79c6f31 (KP_J5 rev A: no T4u plate / riser); the three T4u numbers are legacy-only and no longer needed. Sweep parts A5a / A5b.
rev 16 (2026-12-16; NEVER RUN, written without a CAD kernel) on rev 15a (a94cb845, passed jobs 53 / 54), from the 12-16 inspection and the Astra print review:
  A1 Head floor slot: was 17.5 x 20 (x XR6 - 2.75 .. + 14.75, |y| 10) "for the bottom keeper's tongue and a J6 bottom lead". No modelled cable passes it (cable_fast has no bottom
     lead: the J6 lead is the TOP plug tail); only the bottom keeper's tie tongue (x 631.0 .. 636.5, |y| 7, down to z 233.5) goes through. Now 8.1 x 16.6 = the tongue + 1.3,
     corners R1 (R3 would leave 0.6 at the tongue's corners). The floor is closed under the bottom plug envelope (4.8 over the floor). FLOORSLOT=old restores the old slot.
  A2 Rear floor captive nut (K-TWOLINE1; Astra print 4): land 0.70, 0.55 after the clip, 0.28 where the R floor curves up (the block stands in the rear bottom radius from x 575
     back). Fixed length budget of the M3 x 6: head seat to nut underside <= 2.11. Now: a flat POCKET 0.3 deep in the R floor under the tongue (floor there ZF - 0.4 .. ZF + 0.5
     = 0.9 under the head, on a rectangular 0.4 pad instead of the d8 one), the tongue runs 0.2 over the pocket floor and is NOT clipped there: land 1.0 flat under the whole nut.
     0.9 + 0.2 + 1.0 = 2.1: head seat, nut height, screw (M3 x 6), thread past the nut and block top are all as rev 15. Front lap unchanged (land 1.0, 0.85 after the clip).
     New line TWOLINE + gate seat_walls_ge_0p84 (every land / seat / roof / side wall at a screw or nut that the script knows; nominal, not measured on the mesh).
  A3 Fork roof: see ROOFSK below (skirts under the roof slab on the outer half). A4 is in the export script (healed STEPs), not here.
rev 15 (2026-12-16; ran as jobs 53 / 54) after the first cloud run of rev 14 (job 52: every part 1 valid solid, three failures):
  Z1 COLLISION: the fork roof's rear edge (x 540) stood in the path of the forearm's own sheet metal: the outboard forearm wall and its top sheet (y -41 .. 45.65) sweep
     a radius of 42.4 .. 54 about the wrist-pitch axis and reach x 549 at roof height at q4 86 (row CV4 vs link 3: B3u 0.02 at q4 78). The rev 14 hand check had swept the
     forearm COVERS only (K-SWEEPMETAL1). The roof plan now has a notch: inside y < 50 its rear edge is x 553.0 (numpy, wall + top sheet as prisms: 3.93 at q4 86, 3.41 at
     the swept end 87, 2.70 with the roof 0.3 rearward and the sheet 0.3 fat; 1.58 at q4 90). Outboard of y 50 (beside the forearm wall, 4.35 in y) it still starts at 540.
  Z2 cavity_walls_ge_0p45: the outboard cover's rim cavity (1.4 over the leg face) ran under the R3 round of the rear step at x 502: a slit about 0.3 wide into the cavity
     along the whole step, and the rear skin's own rounded front edge ended there too. Now the cover is SOLID on the leg face for the first 3.0 in front of the step
     (x 502 .. 505, like the rear skin; the hub pocket is kept), the rear skin runs 3.0 under it (its rounded front edge is buried at x 505), and both rim gates are taken
     against the union of the two closed forms.
  Z3 plate_screws_ok: sub-check head_ok = distance of the screw head to every arm body >= 1.0, which includes the fork leg the screw goes into, so it reads the seat
     thickness + 0.05 (0.87 with the rev 14 seat of 0.82). Seat 1.00 now (TP 0.98 + 0.02): head 1.05, thread in the leg 4.51 (need 4.5), head 0.15 under the face at
     worst case, tip 0.76 inside the leg. The gate is unchanged. With M3 x 6 the seat window that passes both rows is 0.95 .. 1.01.
  Z4 SOLIDTOL 0.1768 on both fork-leg covers: leg_form() fused a cylinder with a prism whose side faces are exactly TANGENT to it (the classic loose-tolerance boolean).
     It is now ONE extruded wire (lines + arc), same outline, checked against the analytic volume, with the old construction as fallback (LEGW=0 forces the old one).
     TOLSTAGE lines print the max tolerance after each step of each fork-leg cover, so the next log names the step if this was not it. Mesh volume stays the volume of record.
  Z5 SWEEPS: the pose rows are cut into UNITS (row, cover trees, part of the swept range) and SWEEPS=<part> runs that part's units: A1 .. A7, B1 .. B5 (table SWPARTS;
     SWUNITS="..." overrides the table). Sweep parts skip the exact home overlaps (they are in the OWNONLY run). A row split over parts: its minimum = the lowest of its parts.
rev 14: After the first pictures and two reviews of rev 13 (out/final_review_50.md, out/astra_final50.md; LESSONS K-GOALGATE1, K-CORNERCUT1, K-NUTPROJ1, K-STACKTOL1, K-KERNELVOL1):
  Y1 Inboard bearing bump: the square cavity cut through the R 5.8 corners (4 openings). The cavity is now a rounded box with concentric corners (R 5.0 / 2.8). New gate
     cavity_walls_ge_0p45: every cavity, grown 0.45 (square), must stay inside the closed outer form (a breach or a wall under 0.45 .. 0.64 gives volume outside).
     That gate also found a 0.39 wall on the inboard pod's bottom skirt (rev 12 cut the skirt to 0.8 BEFORE the R3): the flat cut is now made AFTER the R3 (wall 0.72).
     No cap over the shoulder-screw head: loop J6u's cloud passes 2.4 from the head end (numpy), a cap needs 2.0 moving gap + 0.8 wall.
     It also shows a slit along the FRONT edge of both fork-leg cover faces in rev 13 (face cavity 0.8 from the front face, under the R3: STL ray test, no material at
     x front - 0.9): the face cavity now ends 3.0 inside the front face. The rim cavity's open front mouth (last 3.5 mm, R3 lip) is not gated.
  Y2 Fork-leg covers reach back: each carries a 0.8 brim at its skirt end, r 46.5 (inboard) / 36.5 (outboard) about the wrist-pitch axis (forearm cover end is r 49.0:
     numpy 2.81 over q4 -89 .. 86). The outboard cover now covers the whole leg disc: behind x 502 a 0.8 skin lies ON the leg face (y 69.8, declared seat) with a skirt round
     the disc edge (R 1.2 top edge; loop J6u +0.41 numpy), the hub cap stands on a ring on the leg face.
  Y3 Fork roof: the separate bridge part CV4_top is GONE. The outboard cover carries a 3.2 roof (z 330.05 .. 333.25, 1.35 over the keeper screw heads) from x 540 to 559.7
     between the legs and forward over the tab to x 587 (16 from the riser exit, USB run 4.4 numpy), two feet on the web top; the inboard cover carries the tunnel over the
     fixed USB run as a ramp + flat (the old arch without its +y wall), ending over the roof's end. Each is screwed with its cover (W1/W2, W3/W4): nothing loose, either
     cover comes off alone along y. Loop J5u lies on the roof (lifted 3.05 numpy, approved <= 13): free_loops_contact_fraction_ok no longer counts loop J5u (it is carried
     by the roof; its share is printed), hood_j5u_lift_le_13 stays.
  Y4 Head: front fairing from the tower's front top edge down to the vault crown at x 672 over the tie saddle (d7.4 driver hole in its -y wall). The rear two thirds of
     the head cannot be closed by the head cover: the cup top is 2.2 under CAP5 (link 4, r 30.4 from z 308 up to the tab) and the tab is above; the tower's width is the
     tab-sweep limit and its height is the top keeper + 1.4.
  Y5 Fasteners at project thresholds, worst case: fork-leg seat 0.8 (was 1.2): engagement 4.69 (need 4.5), head 0.33 under the face, tip 0.68 inside the leg.
     Floor nut lands 0.7 (rear) / 1.0 (front): thread past the nut 1.01 / 1.11 (need 1.0). Top tie M3 x 10 (was x 8): 2.11. Rear floor nut stays plain (plate 7.65 over
     the seat: no room for a nyloc or a longer screw): thread-locker on the screw, kept off the PETG.
  Y6 Gates: COVERAGE per link and view (printed), combined-tolerance rows, slide_off_cables with the camera loop LIFTED BY HAND to a stated shape (need 1.4, no -13),
     SOLIDTOL line per part (max tolerance + fine-mesh volume).
rev 13 (2026-12-16; ran as jobs 48 / 49 / 50). GEOMETRY AND GATES IDENTICAL TO rev 12. Job 45 (rev 12, half A) stalled after the third "row pts" line: that block
  asked the cover k-d tree for the nearest point of EVERY sample point of each body with no distance bound; for a body far from the cover (the fourth and later entries
  of the row, gap 99 / prefilter bound) that is a near-full tree walk per point. Now: box prefilter + bounded query (gap + 1.5), far entries are skipped with a line.
  Wall time is printed at the start and end of every row, per cover tree inside the one-joint sweeps, and around the row-pts block.
rev 12 (2026-12-16; ran as jobs 45 (stalled) / 46 (all_true_B True)). Jobs 43 / 44 (rev 11): solids valid, half B all rows pass, 4 gates False:
  X1 CV4_in against CV3_in 1.966 at q4 -89 = the pod's bottom skirt flat (z 244.6, from x 541 forward) turned to face the forearm inboard skin end at x 460 (49 from J4;
     hand: 49 cos 1 - 47.6 + 32 sin 1 = 1.95). The inboard pod's bottom skirt is now 0.8 thick (was 1.2): underside z 245.0. Hand: about 2.33. The row prints points.
  X2 CV5_R shrunk overlapped CV5_L 0.224 mm3: (by reasoning, the job gave no place) the nut hood of the tie saddle on CV5_R started at x 648.45, face to face with the
     roof front wall of CV5_L, and moves 0.08 back when its half shrinks. The hood now starts 0.3 further forward. The line prints the overlap bbox.
  X3 Loop J5u ran 2.47 into the hood's FRONT edge (numpy model of the slab: -2.48 at loop point (563.1, 23.5, 328.7), q5 -90; the loop surface reaches back to x 560.0).
     Hood slab front edge 562.5 -> 559.7 (slab 6.2 wide): numpy +0.31, no loop point inside. The web top is bare from 559.7 to 561.35. Arch unchanged.
  X4 slide_off_cables: loop J5u (free, rests on the head roof under the approved allowance) may be pushed up to its approved lift (13) by a half that slides off;
     every other cable keeps 1.0 + 0.4. GATE DEFINITION CHANGED for that one loop.
rev 11 (2026-12-16; ran as jobs 43 / 44). Job 41 (rev 10) hit its time limit: 5 valid single solids, OWNONLY done, no final verdict.
  U1 Outboard pod overlapped the fork-hub M4 heads (24.3 mm3): three of the six heads lie behind / across the rear cut x 502 and the strip behind the cut was solid.
     Now a round hub cap r 20.3 to y 72.8 (R3 top edge) over ALL six heads, pocket r 17.2 from the rim cavity up to y 72.0; no cone. numpy: loop J6u +0.9 to the cap.
  U2 Roof underside 1.4 over the top keeper (was 1.2: each half shrunk about its clamp pad read 0.91, need 1.0).
  U3 Hood could drop: B4 has NO metal under the hood ends (the bend relief notch x 548..568, |y| beyond 59.9 / -46.1, down to z 309). Each pod now carries a ledge under the
     hood tongue between its two stop ribs (0.25 under the tongue). The rev 10 seat declarations on "the leg top" there were wrong (no metal) and are removed.
  U4 Inboard cap hole round the shoulder screw + 2.7 (was + 2.3; job 41 link-3 row 1.97, body not named: if it is not the spacer under the screw head this does not fix it).
  U5 SWEEPS=A / B splits the pose rows over two jobs; W5 dropped for good (code path kept, never run).
rev 10 (2026-12-16; ran only partly, job 41)
rev 10, after job 38 (rev 9 ran clean: 5 valid single solids; not True: cables_ge_3, cv4_m4_dome_ge_0p8, neighbours, tab_wedge, W5 tap gate). Only the coordinator's summary was seen.
  T1 Loop J6u -1.36 = the OUTBOARD POD's rear (numpy model of the pod gives -1.35 at cover pt (483.1, 71.9, 308.4)): a real penetration. The outboard pod is cut back to
     x >= X4 - 7 (502; numpy +1.58): the leg disc behind it is bare again (a skin there needs y 71.0, the loop surface is at 70.6). Inboard cap: box only to 1.2 over the flange-screw
     heads (y -67.61) with R5.8 corners + a round boss r 15 over the housing (numpy: -1.06 -> +0.32 before the corner rounding). New gate free_loops_no_penetration (>= 0;
     loop J5u on the hood: lift <= 13, gate hood_j5u_lift_le_13).
  T2 USB tunnel 3.6 nominal (2.58 sampled at 3.0). T3 hub pocket r 17.2 (the 0.6 was the pocket's side wall to the head rims at r 16.3), cap top r 18.2.
  T4 Shoulder screw head (link 3, turns in the cap hole): hole r + 2.3 (was + 1.5 = the 1.5 neighbour row). T5 tab_wedge: the gate asked for head points on EVERY part, the
     link-4 parts have none: gate bug, now the two head halves only. T6 Hood without W5 by default (W5=1: strap + boss + screw): tongues 554 .. 559.5 under the pod top skirts
     between two stop ribs in each pod (x both ways, 0.3), legs beside the skirt ends (y, 0.3), 0.25 up / down. Gate hood_keyed_0p45 (hood moved 0.45 in 6 directions must run
     into a pod or B4). Hood first, then the pods; off: one pod off, lift that end, draw the hood out sideways.
rev 9 (coordinator + arm session 12-16: loop J5u may REST on a fork-top hood; W5 approved, W6 dropped). On top of rev 8:
  S1 CV4_top (HOOD=0: none), ONE piece on W5 (584, 24.5, tab top; ISO 7380 M3 x 6, head 1.5 deep in its boss):
     bridge slab x 553.5 .. 562.5 over the web top from leg to leg, 3.2 thick, underside 1.2 over the KP_J5 strip top, top long edges R3;
     arch over the fixed USB run x 554.1 .. 566.4 (3.0 round the cable, wall 3.2, outer edges R3, open front and rear: the USB goes on to the riser, loop J4u arrives from behind);
     strap y 20.5 .. 28.5 on the tab top to the W5 boss; at each end a leg beside the pod skirt end (0.3: keys y) and a tongue 0.9 under the pod's top skirt (0.25 play: the
     screwed pod holds the hood end down). Assembly: hood first (W5), then the pods. Without W5: z up held by the two tongues only, x by nothing positive.
     WHAT LIMITS IT (hand numbers): >= 15 from the riser exit (603, 10); no-pinch 13 to the head roof / keeper sweep (its rear corner comes to (578.9, +-33.1) at q5 +-90: the
     arch ends at x 566.4, no skin in front of x 562.5 except the strap); loop J4u (surface to x 551) keeps the T4u tie plate's rear half open. So the hood closes the web top
     and 12 mm of the USB; the KP_J5 strip, the J5 rear screw heads and the USB from x 566 to the riser stay visible.
  S2 Roof: lid rear corners R3 in plan; loop J5u against the roof is moved to the contact-allowance block (gate roof_corner_no_pinch_13 against link 4 at that pose).
rev 8 (coordinator 12-16). On top of rev 7:
  R1 Head roof over KP_J6T, part of the CV5 halves (ROOF=0: none): a turret in the top slot, plan tapered inside the B4 tab limit (half-width 16.1 at x 628 to 20.5 at the slot
     front), closed front wall and lid 1.2 over the keeper top, OPEN to the rear (a rear wall would stand inside the B4 tab sweep r 31.3 about J5), d12.4 hole in the lid on the
     split plane for the fixed J6 plug-tail cable (the halves close round it). Walls start on the vault only at the front; beside them the old slot leaves a wedge 4.4 .. 0 open.
     numpy: free loop J5u cuts 1.8 into the lid's rear -y corner at q5 +90 (cable pt 631.2, -17.8, 352.3): expect cables_ge_3 False there; reported, not hidden.
  R2 Hub cap: the pod face is 3.0 off the leg (y 72.0); over the 6 M4 heads one shallow cap r 17.3, 0.8 high, cone flank out to r 21 (wall 0.8, 0.8 over the heads, top y 72.8
     = 2.04 under the gripper plane; gates cv4_m4_dome_ge_0p8 and dome_under_gripper_plane_2). Go to a 1.2 wall if the real camera-lead routing leaves room.
  R3 W6 dropped, W5 (584, 24.5, 324.05) approved (arm session): in the tap table, used by nothing here.
  NOT built: fork-top hood CV4_top. Loop J5u (free) lies 2 .. 10 over the tab top at q5 -90 (surface z 326 .. 334 over x 558 .. 576, y -12 .. 36; z 331 .. 347 over the fixed
  USB run, whose top is z 337): a hood that keeps 3 round the USB (top >= 340.8) stands 7 .. 13 inside that loop's swept cloud. Only x 578 .. 600, y -8 .. 24 is free.
rev 7 (coordinator + arm session 12-15 night: free loops J6 / J6u / J5u may TOUCH a smooth link-4 cover face; M4-head dome at 0.8 own clearance). On top of rev 6:
  Q1 CV4_out / CV4_in are closed PODS over the whole leg (CV4_PODS=0: the rev 6 flat plates): outer face PODH 3.8 off the leg face (outboard y 72.8 = 2.04 under the gripper
     plane yg), skirt 1.2 thick round the leg rims (1.4 off them, ends 1.15 short of the leg inner face), no skirt on the web front (the head passes there), outer edge R3.
     Outboard: closed over the 6 M4 heads (0.8 over the heads, own gate cv4_m4_dome_ge_0p8; wall 0.8: the 1.2 wall the arm session asked for does not fit under the gripper plane,
     HUB_OPEN=1 gives the r 17.7 opening instead). Inboard: box cap over the KFL08 (1.2 over housing / flange-screw heads), d16 hole for the shoulder screw head.
     Same taps W1 .. W4, same M3 x 6, heads in d6.6 recesses on 1.2 bosses; 2 rear posts per pod on the leg face.
  Q2 Cable gate in two rows: fixed runs / clamp ends and every cable against CV5 >= 3; FREE loops against the link-4 pods = contact allowance: reported min gap per loop, contact
     zone bbox, fraction of loop points whose surface is inside the cover surface zone (gate <= BRUSH_FRAC). Gates: brush zone clear of screw recesses / the shoulder-screw hole,
     outer edges R3 made, and NO PINCH: in the zone a free loop can touch, every link-5 / link-6 body and the head stay >= 13 from the pod at the loop's poses.
  Q3 The J6 AC2 plug tail (d6.2, straight up on link 5 from (640.2, 0, 366.2) to z 385, arm session) is a body of the checks.
  Q4 Exact OCC distance at the worst pose also for the CV4 rows.
  NOT in rev 7 (open_items): tab-top hood (W6 lies 1.5 from the USB run: no screw can stand there; one screw W5 alone holds no hood), head roof / fin (B5 has no tap: no fixing
  for a separate screwed piece), any change at J4.
rev 6 (user 12-15: "why are there still so many gaps", new tapped holes in the arm metal allowed for covers). On top of rev 5:
  P1 CV4_out / CV4_in: flat 1.2 plates on the B4 leg outer faces, each on 2 x ISO 7380 M3 x 6 into NEW M3 taps in the leg (table TAPS: W1 .. W4; W5 / W6 on the tab are requested
     for a later hood and used by nothing here). The taps are NOT in arm_v2b yet: they are requested positions, gated here against the B4 solid (edge, web to every hole / cut,
     bend, J4 bolt circle, J5 ring) and the screw tips stay inside the plate. Outboard plate: from x X4 - 5 forward (loop J6u passes 1.6 from the bare leg further back), round
     opening over the 6 M4 heads (the gripper passes at y yg: a dome does not fit). Inboard plate: in front of the KFL08 flange only.
     CV4_PLATES=0 leaves them out. Rows: CV4 own, CV4 (with screw envelopes, group CV4S) against links 3, 5, 6, park, park approach, cables (both clouds).
  P2 Head front end carried forward to 2.2 behind the gripper hat G0 (XE_EXT=0: rev 5 front end, 2.04 behind x_l6). Job 32: nothing of link 6 within 12.37 of the rev 5 head.
  P3 Floor 0.1 lower (1.3 under the KP_J6B screw heads): job 32 read 1.187 there against 1.2.
  NOT done in rev 6 (said in open_items): no roof over the top slot / KP_J6T, no hood over the B4 tab top, nothing on the B4 web front, the leg rims or the KFL08.
rev 5 (12-16), after the independent review of job 28 (out/wrist_rev4_review.md: rev 4 built clean, all 27 keys True, and was NOT READY). Everything in the review is done here;
where a number of the review did not hold the right one is used and said so (marked DEPARTS):
  M1 Clamp closes on the flange, not on itself (K-CLAMPSOLID1): every skin edge and both tie faces stand SPL = 0.3 back from y 0 (split 0.6 open with the pads in contact).
     DEPARTS (review: 0.1 skin / 0.2 tie): with +-0.2 per half and a flange 0.1 narrow the halves come 0.5 closer, so 0.1 / 0.2 close on themselves first; 0.3 leaves 0.1.
     Because the halves' y position now follows the flange: R floor holes are slots d3.4 x +-0.5 (the nuts sit in L), fences 0.9 off the slot mouths (was 0.4).
     Gate clamp_pads_before_faces: the halves moved together by 0.5 must not meet anywhere (exact).
  M2 Keyed on B5, per half: fork ribs 0.2 off the J6-flange rear and front faces (x both ways), a ledge 0.2 over the B5 plate top (z down, roll). Declared seats.
     Gate keyed_on_B5_x_and_z_down (each half moved 0.35: must run into B5). Upward z is not keyed tight: open item.
  M3 Nuts stay before CV5_R is on: two 0.15 crush ribs per slot (5.4 for a 5.5 AF nut). Gate nuts_retained_before_CV5_R (rib / nut overlap 0.05 .. 0.5 mm3).
  M4 No wall under 0.8, no knife edge: turret and vents are gone; tie recess wall 1.1 (BW 4.4), block end wall 1.0, land / under-head 1.2; crescent webs end flat.
  M5 The link-6 row computed nothing in job 28 (nothing of link 6 within 8.4 of the cover at any q6, so the prefilter passed no point and every value was the 99.0 sentinel).
     Now such a body gets the prefilter's exact (radius, axial) lower bound instead of 99.0; every row prints ran / entries / poses / new queries / min; a row of 99.0 only
     gets a far-field figure; rows that did not run make inputs_complete (and sweep_rows_ran) False (K-EMPTYROW1).
  Restyle: R1 no turret, no notch, no tab wedge cut: ONE top slot x 627.5 .. 647.65, |y| <= 20.5, front corners R3; the keeper and its tie stand bare in it. Gate tab_wedge_clear.
     R2 HW2 = HW1 = 31.45 (no cone), no vents. R3 flanks vertical to ZC behind x 627.5, vault only in front, step corner R4. R4 RB5 8 kept.
     R5 tie = one low saddle: BW 4.4, to y 8.69, end wall 1.0, +y corners R2, -x / +y top edges R1.5, +x top 45 deg x 2.5; hood 1.6 thick over the whole L block.
     DEPARTS: the head (-y) end keeps sharp upright corners and R1.0 on top (R2 / R1.5 there break into / leave 0.48 over the d6.6 head recess).
     R6 (optional, move XE forward): NOT done, nothing shows yet what stands at x_l6.
  Hardware unchanged (bought): tie + front lap ISO 7380-1 M3 x 8, rear lap M3 x 6, 2 nylocs + 1 plain nut. Tie stack: under-head 1.2, gap 0.6, land 1.2, nut 4.0, 1.0 past
     (rev 4: 1.2; 0.51 .. 1.49 over screw / seat tolerance like the front lap, 0.11 at the far end of the clamp gap as well).
  Cables (K-STALECLOUD1): loops J5 / J5u / J6 / J6u (clouds older than the SH5 shim) are screened as stored AND shifted -TSH5 along the link-4 frame z; the lower gap is gated
     and the log says which. Install order: floor screws first, tie last; nyloc collars away from the screw heads.
  Renders: the rev 4 set from the same cameras + closer inside views of each half (pad / fork ribs / ledge, nut slots, tie block), the pair alone (rear seam, split, saddle).
rev 4 (12-15 evening), the wrist brought to the standard of soap_forearm.py rev 11 / soap_shoulder.py rev 5 / soap_upperarm.py rev 5. Decision and reasons (notes: out/wrist_redesign_notes.md):
  A The wrist set is the HEAD ONLY: CV5_L + CV5_R. The cheeks CV4_in / CV4_out (+ CV4_kt / CV4_kb and the KP_J5 extension) are WITHDRAWN; the B4 clevis stays bare metal.
    Why (numbers from cloud jobs 8 / 21, arm 6868748c for 21): 1 both cheeks fail the cable rule and cannot pass it: the camera USB loop J6u passes 1.6 mm from the bare outboard leg
    disc and 3.8 from the BRG4 housing (cable model, q5 / q6 swept), a skin needs 0.8 + 1.2 + 3.0 = 5.0 there (job 21: -1.5 CV4_out, job 8: -0.7 CV4_in); 2 own gap 1.1 < 1.2 on
    both lips; 3 no accepted fixing: TAPS.md has no tap on B4, the clamp blocks CV4_kt / CV4_kb are loose nut-less blocks with thread in the print, and CV4_in needs a change to
    the arm's keeper KP_J5 plus thread in the print. The old cheek code is still below for reference; it only runs with CV4_LEGACY=1 and then the verdict can never be all_true.
  B CV5 no longer touches the keeper KP_J6T: the two front M3 x 8 into its printed pilots are gone (thread in print, and a keeper change). No arm part is changed by this script.
    The head is a clamshell CLAMPED on the B5 J6-flange side edges (metal, no hole): one pad per half on the flange edges y +-30 (x 627..630, 16 high, face
    line-to-line with the edge), closed by a TOP TIE in front of the turret (1 x ISO 7380 M3 x 8 along y from the -y side through a boss on CV5_R into a captive M3 nyloc in a
    block on CV5_L: the nut drops into a slot from above before the halves close, a hood on CV5_R then covers the slot mouth) and the two floor laps of rev 3 (captive nuts in the
    L lap blocks, fence on the R floor). 3 screws, all from outside, no thread in any print, no insert, no new hole.
  C Turret front wall 1.4 off the keeper front face (was 0.2 + two seat pads): the keeper is no seat any more, so the wall keeps the 1.2 own rule like the sides.
  D Rear floor lap moved 2.2 back (x X5 - 21.7, was - 19.5): its nut block (top 0.4 above the B5-to-J5 head bottoms) had the head at (X5 - 13.5, 0) in its way when CV5_L slides
    off along +y (0.9 x 0.4 mm of overlap in the slide corridor; found by hand for the new slide-off gate). At - 21.7 the block passes 1.3 beside that head in x at every y.
    The R fence is clipped to the outer form and the R pad follows the skin (both now reach the bottom radius).
  E Laps stay 0.35 (was 0.15; flat floor was 0.2) above the R half's inner floor / bottom radius: 0.4 % shrink of R about its clamp pad lifts that surface up to 0.24 along its
    normal. The land under each nut is 1.45 (was 1.6) and closes 0.35 onto the R floor when its screw is tightened; nut heights and screw lengths are unchanged.
  CHECKS (new or now gated; one VERDICT dict with `not_true` / `all_true`, the old per-row lines stay as `verdict row`):
   1 Inputs through opt(): CV3_out / CV3_in from out/soap as built in the SAME job (md5, mtime, bbox printed; missing = inputs_complete False). Nothing assumes a forearm end shape.
   2 One firmware rule function fw_ok for EVERY pose loop (A9 (1), V2-FOLD, V2-FOLDWRIST, A11, wrist rule, V2-SS4; K-FWRULES1); forbidden poses are counted and reported apart.
   3 Own gate: every link-5 body incl. plug envelopes (CP_J6T / CP_J6B) and the ASSUMED J6-top tie strap / head; every gap under 2.0 prints both points and the exact OCC distance
     in a local box, and the exact value is gated (K-GRIDREAD1). Seats are the declared features only (SEATF); the keeper front is no seat any more.
   4 Shrink 0.996 of each half about its clamp pad: half-to-half overlap both ways (need 0) and own metal after shrink (need 1.0) (K-SHRINK2).
   5 Screws and nuts as bodies (K-SCREWBODY1): length +-0.29, seat +-0.2: thread past the nut, tip against everything behind, head under the recess rim (tie) or proud by design
     (lap heads under the floor: in the sweeps), free d6 driver length, nut inside its slot and captive with the halves closed.
   6 Slide-off per half at 0.5 / 1 / 2 ... 50 mm (2 mm steps) at the service pose (home, gripper on, forearm covers on): CV5_R off first along -y, then CV5_L along +y; against
     metal, heads, plug envelopes, assumed tie bodies, the forearm covers, the other half where it is still on; and against the cables in their home shape (K-SLIDEOFF1 / K-SLIDEPOSE1 / K-SLIDESTEP1).
   7 Screw heads / tips are in the cover cloud of every neighbour sweep and of the cable check; rows within 1.0 of their need get an exact OCC distance at the worst pose.
   8 Script md5, per-solid print, OWNONLY=1 (build + STEPs + own / shrink / overlaps / screws / nuts, then exit 0 with `pass_own_only`), render colour map, each half alone from
     inside and outside, home / pose views with the forearm cover.
  NOT done here, said plainly: no slice (print orientation is a note, K-NOSUPPORT1); the tie strap on the KP_J6T tie tongue is an ASSUMED body (harness owner to confirm,
  K-UNMODELLED1); the cup's rear seam above the floor has no lap (0.8 skin edge to edge); the rear lap nut is a plain hex nut (no room for a nyloc).
rev 3 (2026-12-15, after the adversarial review of cloud run 3)
rev 3 (12-15), what changed and why:
  1 CV4=0 builds / checks / exports / renders no CV4_* part and no KP_J5 extension (the wrist cheeks may be dropped, the head kept); CV4_OUT=0 drops only CV4_out + CV4_kt + CV4_kb.
  2 Turret: 0.2 off the KP_J6T front face (it touched it), inner corner radius 1.1 (was 1.7: bit the keeper's sharp front corners, 0.033 mm3 per half); it seats on two
    d7 pads round the keeper screws. Sides were and stay 1.4 off the keeper.
  3 Turret top rear corners cut back (14 along x, 12 down, R3 corners in the wall plane): the camera USB loop J5u climbs past the outboard one to its tape point T6 (-1.7 in run 3).
    The review asked for 6 mm; the s18 cable cloud against a plain model of the turret wall reads -0.2 with 6 x 6 and about 4.0 with 14 x 12, so 14 x 12 it is. Both sides, symmetric.
  4 Cable gaps are now VERDICT lines (cables CV4 / CV5 / EXT >= 3; FAIL names the cable, gap, cover and point; cable model not loaded = FAIL not run).
  5 Own-metal rule: B4 / KP_J5_ext / B5 / KP_J6T are no longer exempt as whole bodies. Only cover points within 6 mm of a declared seat feature (SEATF below) are; every other
    cover point must keep 1.2 to them, and the worst non-seat point is printed with its coordinates.
  6 CV5 clamshell screws: captive M3 hex nuts in side slots of the L lap blocks (no thread in the print, LESSONS F5); see LINK 5 below. The two keeper screws are an open item.
  7 q4 is swept 1 deg past the soft limits (-89 .. +86) wherever it is swept. No threshold changed.
  8 Park approach added (q2 x q3 x q4 grid, firmware-forbidden poses skipped) for CV4 / CV5 against links 0-2.
rev 3a (12-15, after cloud run 5):
  a Rear lap nut block moved from y -4.6 to y -8.6 (same x): at -4.6 its +x / y 0 corner stood in the head of the B5-to-J5 screw at (X5 - 13.5, 0) (h_B5j5: 6 x M3 ISO 7380 on
    PCD 27 about J5, heads d5.7 x 1.65 under the B5 plate; 0.517 mm3). The full-height block now ends at y -4.1 (1.7 to that head); between it and the L half the tongue is only
    thickened to 1.5 under the head bottoms. The gap of each block to the six heads is computed and gated with the lap-nut verdict.
  b The arch over the B5 J6-flange's R30 top edge is declared a seat patch (SEATF): it is the flank slip fit (0.65) carried round the same flange edge, and it cannot be given 1.2
    (a 0.55 larger arch would be 1.65 off the B4 web front at q5 +-90, need 2). Only the 4.75-wide arc strip is declared, not the flange.
  c KP_J5 extension: the arm end beside the 'USB T4u to C4b' run is rounded R1.2 (top edge and the two upright corners). 'cables EXT' needs 1.0, not 3: the arm owner accepts
    1.2 between that static, same-link, tied run and the extension (arm session, 12-15). CV4 / CV5 stay at 3.
Same recipe as soap_forearm.py (ports 1:1 to Onshape): outline solid -> soft fillets -> 0.8 shell = outer minus the same recipe inset by T ->
openings, bosses -> split. No hole in any metal part; arm_v2b.py is exec'd (LIB), not edited.
Arm numbers are read from the loaded arm (globals + part bounding boxes) into A[...]; the literal values in A are only the NOARM fallback
(arm_v2b.py 07a13bdb: SH5 shim 0.762 under J5, BRG4b heads 3.3 taller). The json lists what was derived and what fell back.

LINK 4 (B4 clevis)
  CV4_out  outboard cheek: dish over the leg outer face, lip round the leg edge (ends 1.35 off the J4 rotor), web-front wing
           (seated on the web front; the web centre |y| < 45 is swept by the link-5 head and stays bare behind it).
           2-piece clamp round the sheet: 2 x M3 x 12 from outside pass ABOVE / BELOW the leg edges into the printed blocks CV4_kt / CV4_kb,
           which hook behind the leg. Top screw at x 547.5: B4's tab-bend relief notch removes the leg top from x 548.05 forward (run 1 had the
           top block over that notch). 3 seat posts on the leg face.
           The dish face is the LOWER of (J4 output M4 heads + 1.2 + wall) and (gripper reach at |q5| 90 - 2.2). When the gripper wins, the six
           M4 heads get d10 openings in the skin (CV4_CLOSED=1: closed dish over the heads, gripper ignored).
  CV4_in   inboard cheek: dish over BRG4 (1.3) and its flange-screw heads (2.0). The link-3 shoulder screw head (turns with the forearm) is
           covered by a dome only if dome + 2.2 fits under the gripper reach; otherwise it gets a round opening (2.2 round the head).
           Lip runs to the leg's inner face (the forearm cover has no inboard skin where this leg passes), cut back to y -54 below
           z_rel -43 where the forearm skin can still be. 1 x M3 x 16 from outside, above the leg top edge, into a block on an EXTENSION of
           the printed keeper KP_J5 (CV4_ref_KP_J5_ext.step = the change to that keeper).
LINK 5 (B5 + J6)
  CV5_L / CV5_R  head, clamshell split at y 0: cup round the J5 can (2.15) up to 2.2 under CAP5 / the J5 plug, flanks on the B5 plate edges,
           arch over the J6 can (1.4), front end 2 mm short of link 6, U turret round KP_J6T (open top / rear), slot under KP_J6B, 6 vent
           slots per side. Above the B4 tab underside - 2.3 the arch / turret keep 2.3 off the tab's outboard edge at q5 +-90 (notches).
           Screws: 2 x M3 x 8 from the front through the turret wall into the KP_J6T pilots (made through: keeper change; thread-in-print there
           is an open item for the keeper's owner), 2 x M3 from below through the R floor (d8 pad 0.4, d3.4) into captive M3 hex nuts (5.5 AF) in the L lap
           blocks: each nut slides in from -y into a slot over the L tongue before the halves close, a fence on the R floor then stands in front of the
           slot mouth. Rear block (x 575.5, y -8.6, 4.9 high under the B5 disc, clear of the B5-to-J5 screw heads): plain nut 2.4, M3 x 6.
           Front block (x 656, y -4.6, 6.7 high): nyloc 4.0, M3 x 8. No inserts, no pilots.
Out: out/soap/CV5_L.step, CV5_R.step, soap_wrist.json, CV5_*.png (45).   (rev 3 text above about CV4 / the keeper screws describes the withdrawn design.)
Run: python soap_wrist.py   (NOARM=1: covers only from the fallback numbers, no arm / checks / renders; RENDER=0: no renders; OWNONLY=1: see rev 4 (8); SLIDE=0: no slide-off
     (verdict slide_off False); CQW=<folder of the cqw package>; EXACT=0: skip the exact home overlaps (verdict False); OUTSUB=<name>: write to out/soap/<name>;
     CV4_LEGACY=1: also build the withdrawn rev 3a cheeks with their old checks (verdict cv4_legacy_not_built False); then CV4_OUT=0 / CV4_CLOSED=1 as before)"""
import os, sys, json, math, time, itertools, hashlib, glob
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(HERE, 'out', 'soap')
OUTSUB = os.environ.get('OUTSUB', ''); OUT = os.path.join(BASE, OUTSUB) if OUTSUB else BASE; os.makedirs(OUT, exist_ok=True)   # OUTSUB=closed -> out/soap/closed (CV3 STEPs are always read from out/soap)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
NOARM = bool(os.environ.get('NOARM')); RENDER = os.environ.get('RENDER', '1') != '0'; EXACT = os.environ.get('EXACT', '1') != '0'
CLOSED = bool(os.environ.get('CV4_CLOSED')); t0 = time.time()
B_CV4 = os.environ.get('CV4_LEGACY', '0') == '1'; B_OUT = B_CV4 and os.environ.get('CV4_OUT', '1') != '0'   # rev 4: the cheeks are withdrawn (header A); CV4_LEGACY=1 builds the old ones
OWNONLY = os.environ.get('OWNONLY', '0') == '1'; SLIDE = os.environ.get('SLIDE', '1') != '0'
SWEEPS = os.environ.get('SWEEPS', '').upper(); SKIPROWS = []     # rev 11: A = CV4 vs link 3, CV4 vs link 5, slide-off, cables; B = every other pose row (no slide-off, no cables, no renders)
# rev 15 (Z5): UNIT = row key [@tree+tree] [#i/n]: the row, on these cover trees only, over the i-th of n equal parts of its swept range (one-joint rows only).
# CAB = slide-off + cables + contact blocks. Measured on a 2-core runner (job 52): L3 CV4_out 41 min, L3 CV4_in 26 min, L6 7 min; the others are not known.
SWROWS = dict(L3='CV4 vs link 3', L5='CV4 vs link 5', L6='CV4 vs link 6', H4='CV5 vs link 4', H6='CV5 vs link 6', H3='CV5 vs link 3', PK4='CV4 vs links 0-2', PK5='CV5 vs links 0-', EXT='EXT ')
SWFRAC = ('L3', 'L5', 'H4', 'H6', 'EXT')
SWPARTS = dict(A1='L3@CV4_out#1/2,L6', A2='L3@CV4_out#2/2', A3='L3@CV4_in+CV4_screws', A4='L5@CV4_out#1/2', A5='L5@CV4_out#2/2', A5a='L5@CV4_out#3/4', A5b='L5@CV4_out#4/4', A6='L5@CV4_in+CV4_screws', A7='CAB,PK4',
               B1='H4#1/4', B2='H4#2/4', B3='H4#3/4', B4='H4#4/4', B5='H6,H3,PK5')
def _units(spec):
    out = []
    for u_ in [x_.strip() for x_ in spec.split(',') if x_.strip()]:
        fr_ = None; tr_ = None
        if '#' in u_:
            u_, f_ = u_.split('#'); fr_ = tuple(int(x_) for x_ in f_.split('/')); assert len(fr_) == 2 and 1 <= fr_[0] <= fr_[1], f_
        if '@' in u_:
            u_, t_ = u_.split('@'); tr_ = tuple(t_.split('+'))
        assert u_ == 'CAB' or u_ in SWROWS, 'unknown sweep unit %r' % u_
        assert fr_ is None or u_ in SWFRAC, 'no range split for unit %s' % u_
        assert u_ != 'CAB' or (fr_ is None and tr_ is None), 'CAB takes no tree / range'
        out.append((u_, tr_, fr_))
    return out
SWSPEC = (os.environ.get('SWUNITS', '') or SWPARTS.get(SWEEPS, '')) if SWEEPS else ''
assert not SWEEPS or SWSPEC, 'SWEEPS=%s is not one of %s (or give SWUNITS)' % (SWEEPS, sorted(SWPARTS))
MYUNITS = _units(SWSPEC); CABPART = (not SWEEPS) or any(u_[0] == 'CAB' for u_ in MYUNITS); UNITHIT = set(); _USEL = dict(trees=None, frac=None)
assert len(set(u_[0] for u_ in MYUNITS)) == len(MYUNITS), 'one unit per row in a part'
def unit_of(name):
    for u_ in MYUNITS:
        if u_[0] != 'CAB' and name.startswith(SWROWS[u_[0]]): return u_
    return None
def _gt(gk): return tuple(t_ for t_ in GROUP[gk] if _USEL['trees'] is None or t_ in _USEL['trees'])
def _fr(rng):
    f_ = _USEL['frac']
    if not f_: return rng
    w_ = (rng[1] - rng[0]) / f_[1]; return (rng[0] + (f_[0] - 1) * w_, rng[0] + f_[0] * w_)
if SWEEPS: print('SWEEPS part', SWEEPS, '| units', MYUNITS, '| slide-off and cables in this part:', CABPART, flush=True)
if OWNONLY: RENDER = False
RENDER_ONLY = os.environ.get('RENDER_ONLY', '0') == '1'      # rev 9b: BUILD + RENDER, no sweeps: the parts are rebuilt (the STEPs in out/soap are not reused: the render scene needs the
if SWEEPS: EXACT = False; RENDER = False                # rev 15: the exact home overlaps are in the OWNONLY run (8 min on a 2-core runner)
if SWEEPS and not CABPART: SLIDE = False
if RENDER_ONLY: EXACT = False; SLIDE = False; RENDER = True; OWNONLY = False   # arm, screws and nuts as live solids); neighbour sweeps, cables, exact overlaps and slide-off are skipped. Its verdict is NOT a result.
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script soap_wrist.py md5', SMD5, flush=True)
def log(*a): print(*a, round(time.time() - t0), 's', flush=True)
if NOARM:
    import cadquery as cq; P = {}; g = {}; MD5 = 'noarm'
else:
    os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}
    try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
    except SystemExit: pass
    cq = g['cq']; P = g['P']; posed_one = g['posed_one']; GRIP_REAL = g['GRIP_REAL']
    MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]
log('arm', MD5)
BS = cq.selectors.BoxSelector
T = 0.8                       # wall
Q4 = (-88.0, 85.0); Q5 = (-90.0, 90.0); Q6 = (-135.0, 135.0)     # soft limits (coordinator 12-14: q4 -88 / +85)
Q4S = (Q4[0] - 1.0, Q4[1] + 1.0)                                 # q4 as swept in the checks: 1 deg of overshoot past each soft limit
def fw_all(q2, q3, q4, q5=0.0, q6=0.0):
    """firmware coupled limits (cad/arm_b/FIRMWARE_REQUIREMENTS.md; the same expression as soap_shoulder.py / soap_upperarm.py fw_ok): A9 (1), V2-FOLD, V2-FOLDWRIST,
    A11 (q4 and q5), wrist rule, V2-SS4"""
    return not ((q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130) or (q3 < -140 and q4 < 30) or (q3 < -105 and (q4 < 0 or abs(q5) > 60)) or (abs(q5) >= 40 and q4 < -30) or (q5 < -88 and 75 <= q6 <= 110))
NFW = dict(legal=0, forbidden=0)
def fw_ok(q):
    """rev 4 (K-FWRULES1): the ONE rule function of every pose loop in this file (sweeps, park, park approach, cables). q = {joint: deg}; a joint that is not in q is 0,
    except q2: links 3..6 against a link-4 / link-5 cover do not depend on q2, so a pose counts when some q2 allows it (186 is passed, as soap_upperarm.py)."""
    ok = fw_all(q.get(2, 186.0), q.get(3, 0.0), q.get(4, 0.0), q.get(5, 0.0), q.get(6, 0.0)); NFW['legal' if ok else 'forbidden'] += 1
    if ok and len(_ROWQ) < 60000: _ROWQ.append(dict(q))                 # rev 5 (K-EMPTYROW1): the legal poses of the row that is running (run() clears it)
    return ok
_ROWQ = []; _PRE = {}

def sample(s, sp, tol=0.1, ang=0.2):
    """points on the surface, spacing <= sp (tessellation vertices + a barycentric grid on every triangle)"""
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

# ------------------------------------------------ arm numbers. Literals = NOARM fallback (arm_v2b.py 07a13bdb); overwritten from the loaded arm below.
A = dict(X4=509.0, Z4=292.2, X5=595.0, TSH5=0.762, T4=6.35, T5=4.75,
         il0=-55.11, wb1=69.0, legz0=247.2, zf1=324.05, legr=30.0, webf=561.35, fi0=-45.75,          # B4 legs / web / tab, forearm inboard wall outer face
         y_j4rot=62.65, y_b4j4=71.2, y_brg4=-67.11, y_brg4b=-65.61, y_ss4=-76.25, r_ss4=6.5, r_m4=3.8,   # J4 rotor end face, head tops, BRG4 housing end
         xr6=631.25, r_j5=28.5, r_j6=28.5, b5_hw=30.0, z_b5=255.688, z_j6bk=250.538, z_cap5=309.438, z_cpj5=309.538,
         k6t_hw=14.0, z_k6t=341.438, z_k6s=335.438, y_k6s=10.0, x_l6=669.84, x_g0=680.17, x_brg4f=522.5,
         z_t4u0=324.05, z_t4u1=326.4, y_t4u=-38.0,                                                    # KP_J5's T4u plate over the web top (link 4: NOT moved by the SH5 shim): underside, top, -y edge
         yg=74.84, yg_body=82.77,                                                                    # gripper reach planes at |q5| 90 (with / without the camera-lead placeholder stub)
         tab_p0=(577.0, 29.5), tab_p1=(570.65, 56.7),                                                # B4 tab outboard edge (the segment the head passes at q5 90)
         j4_out=[(509.0 + 12.5 * math.cos(math.radians(60 * k)), 292.2 + 12.5 * math.sin(math.radians(60 * k))) for k in range(6)])
A_SRC = {k: 'fallback' for k in A}; A_ERR = []; GRIP_NOTE = {}
GR = None; GPT = {}
if not NOARM:
    def bx(k): return P[k][0].BoundingBox()
    def der(name, fn):
        try:
            v = fn(); v = round(float(v), 3) if isinstance(v, (int, float, np.floating)) else v
            if isinstance(A[name], float) and abs(v - A[name]) > 0.02: print(f'  arm number {name}: fallback {A[name]} -> arm {v}', flush=True)
            A[name] = v; A_SRC[name] = 'arm'
        except Exception as e: A_ERR.append(f'{name}: {str(e)[:80]}'); print('  ARM NUMBER NOT DERIVED (fallback kept):', name, str(e)[:80], flush=True)
    for nm in ('X4', 'Z4', 'X5', 'T4', 'T5', 'xr6', 'fi0'): der(nm, lambda nm=nm: g[nm])
    der('TSH5', lambda: g.get('TSH5', 0.0))
    der('il0', lambda: bx('B4').ymin); der('wb1', lambda: bx('B4').ymax); der('legz0', lambda: bx('B4').zmin); der('zf1', lambda: bx('B4').zmax)
    der('legr', lambda: g['X4'] - bx('B4').xmin); der('webf', lambda: g['X4'] + g['XW'] + g['T4'])
    der('y_j4rot', lambda: bx('J4rot').ymax); der('y_b4j4', lambda: bx('h_B4j4').ymax); der('y_brg4', lambda: bx('BRG4').ymin)
    der('y_brg4b', lambda: bx('h_BRG4b').ymin); der('y_ss4', lambda: bx('h_SS4').ymin); der('r_ss4', lambda: g['HD']['SS8'][0] / 2); der('r_m4', lambda: g['HD']['M4'][0] / 2)
    der('r_j5', lambda: bx('J5').xlen / 2); der('r_j6', lambda: bx('J6').ylen / 2); der('b5_hw', lambda: bx('B5').ymax); der('z_b5', lambda: bx('B5').zmin)
    der('z_j6bk', lambda: bx('h_h_J6Bk').zmin); der('z_cap5', lambda: bx('CAP5').zmin); der('z_cpj5', lambda: bx('CP_J5').zmin)
    der('k6t_hw', lambda: bx('KP_J6T').ymax); der('z_k6t', lambda: bx('KP_J6T').zmax)
    der('z_k6s', lambda: g['K6S'][0][1] - g.get('TSH5', 0.0)); der('y_k6s', lambda: abs(g['K6S'][0][0]))
    def _t4u():   # the T4u plate of the real KP_J5, cut out with a probe box beside its -y edge (clear of the USB riser / tie features further +y)
        b = P['KP_J5'][0].intersect(cq.Solid.makeBox(8.0, 13.0, 30.0, cq.Vector(g['X4'] + 40.0, -43.0, bx('B4').zmax - 10.0))).BoundingBox(); return b
    try:                                                                       # rev 17: KP_J5 rev A (arm e79c6f31) has no T4u plate. These three numbers only place the withdrawn KP_J5 extension (CV4_LEGACY=1)
        _tb4 = _t4u(); _ok4 = (_tb4.zmax - _tb4.zmin) > 0.5 and abs(_tb4.zmin - bx('B4').zmax) < 1.0
    except Exception as e: _ok4 = False
    if _ok4: der('z_t4u0', lambda: _t4u().zmin); der('z_t4u1', lambda: _t4u().zmax); der('y_t4u', lambda: _t4u().ymin)
    else:
        for nm in ('z_t4u0', 'z_t4u1', 'y_t4u'): A_SRC[nm] = 'fallback: no T4u plate on this arm (KP_J5 rev A); used by the withdrawn legacy extension only'
        print('  NOTE arm: KP_J5 has no T4u plate (rev A keeper): z_t4u0 / z_t4u1 / y_t4u keep their fallback values (legacy extension only, not built)', flush=True)
    der('tab_p0', lambda: (round(g['_kx'], 3), round(g['_ky'], 3))); der('tab_p1', lambda: (round(g['_tx'] + g['_rd4'] - 4.0, 3), round(g['wb1'] - g['_rd4'] + 1.0, 3)))
    der('j4_out', lambda: [(round(x, 3), round(z, 3)) for x, z in g['G']['B4']['j4_out']])
    if abs(A['fi0'] - bx('B3c').ymin) > 0.02: print('  WARNING fi0', A['fi0'], 'vs B3c ymin', round(bx('B3c').ymin, 3), flush=True)
    # the real gripper: arm_v2b keeps GRIP_REAL from before its SH5 shift (only P[...] is moved). Move it here when it is still unshifted.
    GR = GRIP_REAL
    try:
        dz = bx('GRIP').zmin - GRIP_REAL.BoundingBox().zmin; GRIP_NOTE['dz_envelope_minus_real'] = round(dz, 3)
        if A['TSH5'] and abs(dz + A['TSH5']) < 0.08: GR = cq.Shape.cast(GRIP_REAL.moved(cq.Location(cq.Vector(0, 0, -A['TSH5']))).wrapped); GRIP_NOTE['shifted_here_by'] = -A['TSH5']
        elif abs(dz) > 0.08: GRIP_NOTE['WARNING'] = 'GRIP_REAL z does not match the shifted envelope or the unshifted one'
    except Exception as e: GRIP_NOTE['error'] = str(e)[:100]
    # the camera lead is a straight d6 x 40 placeholder cylinder in the gripper STEP (LESSONS K-FOLDRULE1): sampled and reported apart from the body
    GS = list(GR.Solids()); stub_i = [i for i, s_ in enumerate(GS) if len(s_.Faces()) == 3 and abs(s_.Volume() - math.pi * 9.0 * 40.0) < 25.0]
    if len(stub_i) != 1: GRIP_NOTE['stub'] = f'{len(stub_i)} candidates: not separated'; stub_i = []
    GPT['GRIP_REAL'] = np.vstack([sample(s_, 1.2, 0.2, 0.3) for i, s_ in enumerate(GS) if i not in stub_i])
    if stub_i: GPT['GRIP_camlead_stub'] = sample(GS[stub_i[0]], 0.6, 0.05, 0.1); GRIP_NOTE['stub'] = 'camera-lead placeholder: ' + str([round(v, 2) for v in GS[stub_i[0]].BoundingBox().center.toTuple()])
    der('x_l6', lambda: min([bx(k).xmin for k, v in P.items() if v[1] == 6 and k != 'GRIP'] + [float(v[:, 0].min()) for v in GPT.values()]))
    der('x_g0', lambda: min(bx(k).xmin for k in ('G0', 'G0b') if k in P)); der('x_brg4f', lambda: bx('BRG4').xmax)      # rev 6: gripper hat rear face; KFL08 flange front edge
    log('arm numbers', {k: v for k, v in A.items() if k != 'j4_out'}, GRIP_NOTE)
X4, Z4, X5 = A['X4'], A['Z4'], A['X5']; J4 = (X4, Z4); Z6 = Z4 - A['TSH5']
WEBF = A['webf']; LEGO, LEGI = A['wb1'], A['il0']; WB0, IL1 = A['wb1'] - A['T4'], A['il0'] + A['T4']     # leg outer faces / inner faces
LZ0, LZ1 = A['legz0'], A['zf1']; TABZ0 = LZ1 - A['T4']; XR6 = A['xr6']

def ybox(x0, x1, z0, z1, y0, y1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def ycyl(cx, cz, r, y0, y1): return cq.Workplane('XZ').center(cx, cz).circle(r).extrude(-(y1 - y0)).translate((0, y0, 0))
def zcyl(cx, cy, r, z0, z1): return cq.Workplane('XY').center(cx, cy).circle(r).extrude(z1 - z0).translate((0, 0, z0))
def xcyl(cy, cz, r, x0, x1): return cq.Workplane('YZ').center(cy, cz).circle(r).extrude(x1 - x0).translate((x0, 0, 0))
FAILS = []; STRAY = {}; NOTES = []
INFO_GATES = ('cables_ge_3_incl_excluded_loops',)                          # rev 17: printed, never in all_true (expected False with the 12-14 clouds: loop J5u -3.06 / -1.64, loop J6u 0.39)
DEX = []                                                                      # rev 17 (Astra 3 / 9): every need that is weaker than the project rule, or defined by this script
def dex(name, rule, used, value, reason):
    DEX.append(dict(name=name, rule=rule, used=used, value=value, reason=reason))
def print_dex():
    for e_ in DEX: print('DECLARED EXCEPTION | %s | rule: %s | used here: %s | value now: %s | why: %s' % (e_['name'], e_['rule'], e_['used'], e_['value'], e_['reason']), flush=True)
    print('DECLARED EXCEPTION count', len(DEX), flush=True)
def tryf(fn, what, fallback):
    try: return fn()
    except Exception as e: print('  FILLET FAILED', what, str(e)[:80], flush=True); FAILS.append(what); return fallback
def one_solid(nm, wp):
    """LESSONS D22: every part ONE solid. If not, print every solid (bbox, volume) so the stray pieces can be found; the run goes on and ends with rc 3."""
    ss = wp.val().Solids()
    if len(ss) != 1:
        STRAY[nm] = []
        for s_ in sorted(ss, key=lambda s_: -s_.Volume()):
            b = s_.BoundingBox(); r = dict(vol_mm3=round(s_.Volume(), 2), bbox=[round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]); STRAY[nm].append(r)
            print(f'  D22 FAIL {nm}: solid', r, flush=True)
    return len(ss)

# ------------------------------------------------ gripper reach at |q5| = 90: the smallest (x - X5) of the link-6 points whose radius about the J6 axis lands on a cheek
CR = A['legr'] + 0.5 + T                    # cheek circle about J4 (leg r 30 + 0.5 slip + 0.8)
CXR, CXF = WEBF - A['T4'] - 14.0 - 1.3, WEBF + T   # outline rear (leg hull rear point x 541 - 1.3) / front (front wall seated on the web front face)
CZ0, CZ1 = LZ0 - 8.5, LZ1 + 8.45            # outline bottom / top: 8.5 beyond the leg edges = room for the clamp screws outside the sheet
def reach(Pts):
    rho = np.hypot(Pts[:, 1], Pts[:, 2] - Z6); m = (rho > X5 - CXF - 3.0) & (rho < X5 - (X4 - CR) + 3.0)
    return round(float(Pts[m, 0].min() - X5), 3) if m.any() else 999.0
if GPT:
    A['yg_body'] = reach(GPT['GRIP_REAL']); A_SRC['yg_body'] = 'arm'
    A['yg'] = min([reach(v) for v in GPT.values()] + [reach(sample(P[k][0], 1.0)) for k, v in P.items() if v[1] == 6 and k != 'GRIP']); A_SRC['yg'] = 'arm'
    log('gripper reach planes at |q5| 90: all', A['yg'], 'body only', A['yg_body'])
GC = 2.2                                    # design gap to the gripper reach plane (check needs 2.0)

# ================================================= LINK 4: cheeks
LO = A['y_j4rot'] + 1.35                    # outboard lip end: 1.35 off the J4 rotor end face (own link, need 1.2; run 1: 0.35)
LI0 = -54.0                                 # inboard lip end where the forearm skin (outer face y -52, soap_forearm.py YF) can still be: 2.0 to it
LI = min(IL1, A['fi0'] - 2.2)               # inboard lip end elsewhere: the leg's inner face (3.0 to the forearm wall, need 2)
ZS = 47.0 - 2.0 - math.sin(math.radians(2.0)) * (CXF - X4)   # |z_rel| limit of the deep lip: soap_forearm.py removes the inboard skin over a +-47 box swept -90..90; 2 mm inside it at q4 +-88
FO_C = A['y_b4j4'] + 1.2 + T                # dish outer face that still covers the six M4 heads (1.2 under the skin)
FO = FO_C if CLOSED else min(FO_C, A['yg'] - GC)
HEAD_PORTS = FO - T < A['y_b4j4'] + 1.2 - 0.01
FI = min(A['y_brg4'] - 1.3, A['y_brg4b'] - 2.0) - T      # inboard dish outer face: 1.3 over the BRG4 housing, 2.0 over the BRG4b flange-screw heads
DR, DY = 16.0, A['y_ss4'] - 2.0 - T         # dome over the link-3 shoulder screw head (turns with the forearm: 2.0 all round)
SS4_PORT = (not CLOSED) and (-DY > A['yg'] - GC)
if -FI > A['yg'] - GC: NOTES.append(f'CV4_in dish face {FI:.2f} is closer than {GC} to the gripper reach plane {A["yg"]}'); print('  WARNING', NOTES[-1], flush=True)
RE4 = {1: min(6.0, round(FO - T - LEGO + T - 0.1, 1)), -1: 6.0}   # dish edge radius: the inner fillet (RE - T) must start above the leg face
RC4 = 8.0                                   # outline corner radius
WING = 45.0                                 # web wings start at |y| 45 (the head flank is 30.7 wide there at q5 +-90: 2.15 to the wing)
REC = 2.0                                   # M3 button head recess depth (d6.6)
def _tan(px, pz, r, s):
    vx, vz = px - J4[0], pz - J4[1]; dd = math.hypot(vx, vz); a = math.atan2(vz, vx) + s * math.acos(r / dd)
    return (J4[0] + r * math.cos(a), J4[1] + r * math.sin(a))
def outline(d, y0, y1, tag=''):
    """cheek outline (leg outline + ears) inset by d, as a prism y0..y1 with its corner radii"""
    r = CR - d; xr, xf, z0, z1 = CXR + d, CXF - d, CZ0 + d, CZ1 - d
    pts = [_tan(xr, z1, r, +1), (xr, z1), (xf, z1), (xf, z0), (xr, z0), _tan(xr, z0, r, -1), J4]
    s = cq.Workplane('XZ').polyline(pts).close().extrude(-(y1 - y0)).translate((0, y0, 0))
    for x, z, rc in ((xr, z1, RC4), (xf, z1, RC4), (xf, z0, RC4), (xr, z0, RC4)):         # corner radius must stay above the dish edge radius or the edge fillet cannot run round it
        s = tryf(lambda: s.edges(BS((x - 1, y0 - 1, z - 1), (x + 1, y1 + 1, z + 1))).fillet(rc - d), f'cheek corner {tag} {d} {(x, z)}', s)
    return s.union(ycyl(J4[0], J4[1], r, y0, y1))
def cheek(d, sg, inner=False):
    """cheek solid inset by d; sg +1 outboard / -1 inboard; inner=True: open at the lip end (runs 2 past it)"""
    if sg > 0: y0, y1 = LO - (2.0 if inner else 0.0), FO - d
    else: y0, y1 = FI + d, LI + (2.0 if inner else 0.0)
    s = outline(d, y0, y1, sg)
    s = tryf(lambda: s.faces('>Y' if sg > 0 else '<Y').edges().fillet(RE4[sg] - d), f'cheek edge {sg} {d}', s)
    return s
PADS = ((X4 - 22.0, Z4), (WEBF - 13.35, Z4 - 24.2), (WEBF - 13.35, Z4 + 12.8))   # seat posts d6 on the leg face (clear of the M4 heads r < 16.3, the BRG4 flange and the relief notch z > 309)
KSC = ((WEBF - 13.85, LZ1 + 3.85), (WEBF - 10.85, LZ0 - 3.8))                    # outboard clamp screws: above the leg top edge at x 547.5 (leg top is flat only x 541..548.05) / below the bottom edge at x 550.5
def build_cheek(sg):
    outer = cheek(0.0, sg); sh = outer.cut(cheek(T, sg, inner=True))
    if sg < 0 and LI > LI0: sh = sh.cut(ybox(X4, CXF + 5.0, CZ0 - 5.0, Z4 - ZS, LI0, LI + 5.0))      # deep lip only where the forearm cover is always cut away
    # the tab corner (z 317.7..324.05) comes through the front wall next to the leg
    sh = sh.cut(ybox(WEBF - 0.9, WEBF + 2.5, TABZ0 - 0.5, LZ1 + 0.5, *((LO - 1, LEGO + 0.6) if sg > 0 else (LEGI - 0.6, LI0 + 1))))
    # web-front wing, seated on the web, up to just under the tab
    sh = sh.union(ybox(WEBF, WEBF + T, LZ0, TABZ0 - 0.4, *((WING, LO + 0.5) if sg > 0 else (LI0 - 0.5, -WING))))
    for x, z in PADS:
        sh = sh.union(ycyl(x, z, 3.0, *((LEGO, FO - 0.4) if sg > 0 else (FI + 0.4, LEGI))).intersect(outer))
    return outer, sh
BYH, BYE = WB0 - 0.3, LEGO - 0.5            # hook face 0.3 off the leg inner face; block outer face 0.5 under the screw bosses
BY0 = 57.0
BXT = (KSC[0][0] - 4.0, KSC[0][0] + 4.0); BXB = (KSC[1][0] - 4.0, KSC[1][0] + 4.0)
o4 = cv4_out = cv4_kt = cv4_kb = i4 = cv4_in = kp5_ext = None          # stay None when switched off (CV4=0 / CV4_OUT=0)
if B_OUT:
    o4, cv4_out = build_cheek(+1)
    for x, z in KSC: cv4_out = cv4_out.union(ycyl(x, z, 3.75, LEGO, FO).intersect(o4))                    # screw bosses (stand 0.5 off the block)
    for x, z in KSC: cv4_out = cv4_out.cut(ycyl(x, z, 1.7, 60.0, 80.0)).cut(ycyl(x, z, 3.3, FO - REC, 80.0))   # d3.4 through, d6.6 x 2.0 recess for the M3 button head
    if HEAD_PORTS:
        for x, z in A['j4_out']: cv4_out = cv4_out.cut(ycyl(x, z, A['r_m4'] + 1.2, FO - T - 1.0, FO + 1.0))   # the skin cannot cover the M4 heads and keep 2 to the gripper: d10 openings (1.2 round each head)
    cv4_out = cv4_out.clean(); log('CV4_out valid', cv4_out.val().isValid(), 'dish face', round(FO, 2), 'head openings', HEAD_PORTS)
    # clamp blocks behind the outboard leg (PETG): part beside the leg edge + hook behind the leg, M3 self-tapping pilot d2.5 x 10
    cv4_kt = ybox(*BXT, LZ1 + 0.5, CZ1 - T - 0.5, BY0, BYE).union(ybox(*BXT, LZ1 - 6.05, LZ1 + 0.5, BY0, BYH)).cut(ycyl(KSC[0][0], KSC[0][1], 1.25, BYE - 10.0, BYE + 1)).clean()   # hook from z 318: r >= 43 about J4 (2.2 off the forearm cover's motor ring r 40.8)
    cv4_kb = ybox(*BXB, CZ0 + T + 0.55, LZ0 - 0.5, BY0, BYE).union(ybox(*BXB, LZ0 - 0.5, LZ0 + 7.8, BY0, BYH)).cut(ycyl(KSC[1][0], KSC[1][1], 1.25, BYE - 10.0, BYE + 1)).clean()
else: log('CV4_out / CV4_kt / CV4_kb NOT BUILT (CV4=0)' if not B_CV4 else 'CV4_out / CV4_kt / CV4_kb NOT BUILT (CV4_OUT=0)')
# inboard cheek
# fixing: no room behind the inboard leg, so the top clamp block is part of the printed keeper KP_J5 (extension below); same screw place as outboard, mirrored:
# 1 x M3 x 16 along y from outside, above the leg top edge, into the block pilot
KIN = KSC[0]; KBY0, KBY1 = -60.0, A['fi0'] - 2.05          # block: from inside the dish to 2.05 off the forearm inboard wall (run 1: y -47 = 1.25 off it, unchecked)
KAIR = 0.3                                                 # arm team 12-14: the extension must not bear on B4 anywhere (the leg top is only a bend-relief notch edge there)
ZK0 = max(A['z_t4u0'], LZ1) + KAIR                         # extension underside: 0.3 above the B4 top face (= KP_J5 plate underside, from the real KP_J5 bbox), so 0.3 air to the leg top edge and faces
ZK1 = ZK0 + 4.0                                            # arm 4.0 thick (plate is 2.35): stiff enough to carry the block from the plate alone
KBX = (KIN[0] - 4.0, WEBF - 5.35); KBZ1 = CZ1 - T - 0.5   # block x 543.5..556 (556 keeps it inside the cheek's R8 corner), top 0.5 under the lip
SCREW_IN = 16.0
EXT_R = 1.2                                                # radius on the extension arm's end edges beside the USB run (arm owner 12-15: >= R1)
# the change to the printed keeper KP_J5 (one printed piece with it): an arm 6 x 4 from its T4u plate (laps 4 mm into / over the plate, -y edge at y -38) out to y -60,
# and a block beside it over the inboard leg top with a d2.5 pilot along y for the inboard cheek screw. Self-supporting from the plate: everything is >= 0.3 above B4.
# Arm only at x >= 553: further back it would cross the forearm inboard wall (y -45.75..-41) at q4 > 76. Arm front x 559: inside the cheek's R8 corner at its top z.
KSX = (WEBF - 8.35, WEBF - 2.35); KSY1 = A['y_t4u'] + 4.0
ENG_IN = round(min(KBY1, FI + REC + SCREW_IN) - KBY0, 2)   # thread engagement of the M3 x 16 in the block
if B_CV4:
    i4, cv4_in = build_cheek(-1)
    if SS4_PORT:
        cv4_in = cv4_in.cut(ycyl(J4[0], J4[1], A['r_ss4'] + 2.2, FI - 1.0, FI + T + 1.0))                 # the shoulder screw head stands through the dish (2.2 round it)
    else:
        dome_o = ycyl(J4[0], J4[1], DR, DY, FI + T); dome_o = tryf(lambda: dome_o.faces('<Y').edges().fillet(7.0), 'dome o', dome_o)
        dome_i = ycyl(J4[0], J4[1], DR - T, DY + T, FI + 2.4); dome_i = tryf(lambda: dome_i.faces('<Y').edges().fillet(7.0 - T), 'dome i', dome_i)
        cv4_in = cv4_in.union(dome_o).cut(dome_i)
    # cover boss stops 0.2 short of the block: the screw clamps boss on block (closed load path in the print), the arm to the plate only has to take the 0.2 mm take-up and pull-off loads
    cv4_in = cv4_in.union(ycyl(KIN[0], KIN[1], 3.75, FI, KBY0 - 0.2).intersect(i4)).cut(ycyl(KIN[0], KIN[1], 1.7, -90.0, KBY0 + 1.0)).cut(ycyl(KIN[0], KIN[1], 3.3, -90.0, FI + REC)).clean()
    log('CV4_in valid', cv4_in.val().isValid(), 'dish face', round(FI, 2), 'lip', round(LI, 2), 'SS4 opening' if SS4_PORT else f'dome to {DY:.2f}')
    kp5_ext = ybox(*KSX, ZK0, ZK1, KBY0, KSY1).union(ybox(*KBX, ZK0, KBZ1, KBY0, KBY1)).cut(ycyl(KIN[0], KIN[1], 1.25, KBY0 - 1, KBY1 + 1)).clean()
    # arm owner 12-15: the 'USB T4u to C4b' run passes the arm's +y end (cable pt 552.8, -30.3, 330.5 against the end's top rear corner 553, -34, 328.35) at 1.2: accepted, but
    # the edges facing the cable are rounded >= R1. R1.2 on the end face's top edge and its two upright corners (the bottom edge lies in the lap with the T4u plate: left sharp).
    kp5_ext = tryf(lambda: kp5_ext.edges(BS((KSX[0] - 0.1, KSY1 - 0.1, ZK0 + 0.5), (KSX[1] + 0.1, KSY1 + 0.1, ZK1 + 0.1))).fillet(EXT_R), f'KP_J5 extension cable-side edges R{EXT_R}', kp5_ext)
else: log('CV4_in / KP_J5 extension NOT BUILT (CV4=0)')

# ================================================= rev 6 (P1): LINK 4 cheek plates on NEW M3 taps in the B4 legs
B_PL = (not B_CV4) and os.environ.get('CV4_PLATES', '1') != '0'
TP, PGAP = 0.98, 0.02                   # plate thickness; 0.02 off the leg face (no coincident faces in the exact checks)
PINS, PFR = 0.4, 0.3                    # outline 0.4 inside the leg outline; front edge 0.3 behind the web front face (the head passes 2.2 in front of that face at q5 +-90)
XLR = WEBF - A['T4'] - 14.0             # 541.0: arm_v2b leg() = hull of the circle r legr about J4 and the rectangle from here to the web front
RPCD = math.hypot(A['j4_out'][0][0] - X4, A['j4_out'][0][1] - Z4)
HUBR = RPCD + A['r_m4'] + 1.4           # 17.7: opening round the 6 M4 heads (1.4 to each head). A dome over them would stand at y y_b4j4 + 2.0 = 1.64 under the gripper plane yg
XC0 = X4 - 5.0                          # 504: outboard plate rear edge. numpy on the cable clouds (both shifts): loop J6u 4.2 off the plate here, 2.1 at X4 - 9, 1.45 at X4 - 11
XCI = A['x_brg4f'] + 1.6                # 524.1: inboard plate rear edge = 1.6 in front of the KFL08 flange (strips beside the flange would be 4 wide: left out)
PL_M3L = 6.0                            # ISO 7380-1 M3 x 6 (bought)
# 12-16: W5 / W6 moved from x 579 to x 584 (shop bend rule; coordinator: bend 22.1, edge 4.8, web 6.48 on the order STEP). Still used by nothing here (hood = rev 8).
# TAP REQUEST TABLE (sent to the arm session 12-15; NOT in arm_v2b yet). p = hole centre on the face the screw enters, n = outward face normal. Right arm: mirror y.
TAPS = [dict(id='W1', part='B4 outboard leg', p=(X4 + 22.0, LEGO, Z4 + 18.8), n=(0.0, 1.0, 0.0), cover='CV4_out', used=True),
        dict(id='W2', part='B4 outboard leg', p=(X4 + 22.0, LEGO, Z4 - 23.2), n=(0.0, 1.0, 0.0), cover='CV4_out', used=True),
        dict(id='W3', part='B4 inboard leg', p=(X4 + 22.0, LEGI, Z4 + 18.8), n=(0.0, -1.0, 0.0), cover='CV4_in', used=True),
        dict(id='W4', part='B4 inboard leg', p=(X4 + 22.0, LEGI, Z4 - 23.2), n=(0.0, -1.0, 0.0), cover='CV4_in', used=True),
        dict(id='W5', part='B4 tab', p=(X5 - 11.0, 24.5, LZ1), n=(0.0, 0.0, 1.0), cover='CV4_top', used=os.environ.get('W5', '0') == '1'),
        ]   # W6 dropped 12-16 (web 5.19 to the J5 rear hole); W5 approved, in the metal order
def _tanpt(px, pz, r, sg):
    d_ = math.hypot(px - X4, pz - Z4); a_ = math.atan2(pz - Z4, px - X4) + sg * math.acos(r / d_); return (X4 + r * math.cos(a_), Z4 + r * math.sin(a_))
LEGW = os.environ.get('LEGW', '1') != '0'; LEGWN = dict(wire=0, fused=0)     # rev 15 (Z4)
def _tolof(wp):
    try:
        from OCP.BRep import BRep_Tool as _BT_
        v_ = wp.val() if hasattr(wp, 'val') else wp
        return round(max([_BT_.Tolerance_s(x_.wrapped) for x_ in v_.Vertices()] + [_BT_.Tolerance_s(x_.wrapped) for x_ in v_.Edges()]), 6)
    except Exception as e: return 'failed: %s' % str(e)[:40]
def _tstage(name, stage, wp): print('TOLSTAGE', name, '|', stage, '| max tol (v, e)', _tolof(wp), flush=True)
def leg_form(y0, y1, ins=None, xf=None):
    """the leg outline moved in by PINS, as a prism y0 .. y1: circle about J4 + the quad between its tangent points and the web front"""
    ins = PINS if ins is None else ins; xf = (WEBF - PFR) if xf is None else xf
    r = A['legr'] - ins; zt, zb = LZ1 - ins, LZ0 + ins
    quad = [_tanpt(XLR, zt, r, 1), (XLR, zt), (xf, zt), (xf, zb), (XLR, zb), _tanpt(XLR, zb, r, -1)]
    if LEGW:                                                                 # rev 15 (Z4): one wire (lines + the rear arc through (X4 - r, Z4)): no tangent boolean
        try:
            a1_ = math.atan2(quad[0][1] - Z4, quad[0][0] - X4); a2_ = math.atan2(quad[-1][1] - Z4, quad[-1][0] - X4); th_ = (a2_ - a1_) % (2 * math.pi)
            ar_ = abs(sum(quad[i_][0] * quad[(i_ + 1) % 6][1] - quad[(i_ + 1) % 6][0] * quad[i_][1] for i_ in range(6))) / 2.0 + r * r / 2.0 * (th_ - math.sin(th_))
            w_ = cq.Workplane('XZ').polyline(quad).threePointArc((X4 - r, Z4), quad[0]).close().extrude(-(y1 - y0)).translate((0, y0, 0))
            v_ = float(w_.val().Volume()); ve_ = ar_ * abs(y1 - y0)
            if w_.val().isValid() and len(w_.val().Solids()) == 1 and abs(v_ - ve_) <= 2e-4 * ve_: LEGWN['wire'] += 1; return w_
            print('  NOTE leg_form wire rejected (volume %.3f, expected %.3f): fused form used' % (v_, ve_), flush=True)
        except Exception as e: print('  NOTE leg_form wire failed (%s): fused form used' % str(e)[:60], flush=True)
    LEGWN['fused'] += 1
    return ycyl(X4, Z4, r, y0, y1).union(cq.Workplane('XZ').polyline(quad).close().extrude(-(y1 - y0)).translate((0, y0, 0)))
def _soft(wp, sel, what):
    """0.4 chamfer on the outer face's edges; a failure is noted, not gated (the plate works with square edges)"""
    try:
        r = wp.faces(sel).edges().chamfer(0.4)
        if r.val().isValid() and len(r.val().Solids()) == 1: return r
        raise ValueError('invalid result')
    except Exception as e: NOTES.append('%s: outer edge chamfer not made (%s): square edges' % (what, str(e)[:60])); print('  NOTE', NOTES[-1], flush=True); return wp
PLY = {}
W5ON = os.environ.get('W5', '0') == '1'; TGX = (WEBF - 7.35, WEBF - 1.85); XCUT = X4 - 7.0     # rev 10: W5 screw optional; hood tongue x range; outboard pod rear cut
B_POD = B_PL and os.environ.get('CV4_PODS', '1') != '0'; HUB_OPEN = os.environ.get('HUB_OPEN', '0') == '1'
DOME_T = float(os.environ.get('DOME_T', 0.8))                    # wall over the M4 heads. Arm session asked 1.2: DOME_T=1.2 moves the OUTBOARD face out by 0.4 (y 73.2 = 1.64 under the gripper plane yg) and thickens the hub disc inside
PODH, SK_CL, SK_T, POD_R, SK_END = 3.0, 1.4, 1.2, 3.0, 1.15
BOSS_R = float(os.environ.get('BOSSR', 4.3)); REC_R4 = 3.3      # rev 17 (Astra 1, K-TWOLINE1): fork-leg screw boss radius (rev 16a: 4.0 = a 0.70 ring round the d6.6 head recess); BOSSR=4.0 restores it
DOME_H, DOME_R1, DOME_R0, DOME_RI = 0.8, 17.3, 20.3, 17.2          # rev 8: hub cap height over the pod face, top radius, foot radius (cone flank), pocket radius (M4 heads reach r 16.3)      # pod outer face over the leg face; skirt clearance to the rims / thickness; outer edge radius; skirt end short of the leg inner face
POD_FIN = 0.4                                                   # face cavity outline: 0.4 inside the leg outline = 3.0 inside the pod outline, so the square cavity stays 0.8 under the R3 edge
RIMZ = 1.4                                                      # the rim cavity goes 1.4 over the leg face and is open to the front (no wall within 1.2 of the web side face)
POSTS = [(-1.5, 24.0), (-1.5, -24.0)]; POSTS_IN = [(-22.0, 10.0), (-22.0, -10.0)]   # outboard: in front of the rear cut, outside the hub pocket; inboard: behind the KFL08 cap                         # rear posts (x, z from J4): r 24.2, between the M4 heads (r <= 16.3) and the disc edge; clear of the KFL08 flange inboard
CAPX, CAPZ, CAP_CL = 16.7, 25.8, 1.2                            # inboard cap inner half sizes about J4 (KFL08 envelope 13.5 x 24, housing d26); clearance over the housing end
PODR = {}
def _rnd(wp, sel, r, what):
    """outer edge radius on the face sel; falls back to a chamfer, then to square edges; what was made is recorded (gate brush_edges_r3)"""
    for kind, fn in (('fillet', lambda: wp.faces(sel).edges().fillet(r)), ('chamfer', lambda: wp.faces(sel).edges().chamfer(r * 0.6))):
        try:
            o = fn()
            if o.val().isValid() and len(o.val().Solids()) == 1: PODR[what] = kind; return o
        except Exception as e: print('  NOTE %s: %s %g failed (%s)' % (what, kind, r, str(e)[:60]), flush=True)
    PODR[what] = 'square'; NOTES.append('%s: outer edge radius not made' % what); return wp
BRIM_R = {1: 36.5, -1: 46.5}; BRIM_T = T; RSK_R = 1.2            # rev 14 (Y2): brim radius about J4 (outboard / inboard), thickness; top edge radius of the rear skirt
CAVW = {}; CAVW_W = 0.45
def cavwall(what, outer, grown):
    """rev 14 (K-CORNERCUT1): a cavity grown by CAVW_W on its closed sides (square) must stay inside the closed outer form. Volume outside = a breach, or a wall
    under CAVW_W (flat) .. 0.64 (corner). 0.8 walls pass, the rev 13 openings and 0.39 skirt do not."""
    try:
        d_ = grown.cut(outer); v_ = float(sum(x_.Volume() for x_ in d_.val().Solids())) if d_.vals() else 0.0; e_ = dict(outside_mm3=round(v_, 3))
        if v_ > 0.02: bb_ = d_.val().BoundingBox(); e_['bbox'] = [round(c_, 1) for c_ in (bb_.xmin, bb_.xmax, bb_.ymin, bb_.ymax, bb_.zmin, bb_.zmax)]
    except Exception as e: e_ = dict(error=str(e)[:100])
    CAVW[what] = e_; print('CAVWALL', what, e_, flush=True)
def pod(sg, name):
    yf = LEGO if sg > 0 else LEGI; yo = yf + sg * PODH; yr = (WB0 + SK_END) if sg > 0 else (IL1 - SK_END); sel = '>Y' if sg > 0 else '<Y'; xf = WEBF - PFR
    def span(a_, b_): return tuple(sorted((a_, b_)))
    o = leg_form(*span(yr, yo), -(SK_CL + SK_T), xf)
    if sg > 0: o = o.intersect(ybox(XCUT, 700.0, 200.0, 400.0, yr - 1.0, yo + 1.0))                     # rev 10 (T1): outboard rear cut (chord), R3 like the other outer edges
    _tstage(name, 'form', o); o = _rnd(o, sel, POD_R, name + ' pod'); _tstage(name, 'R3 round', o)
    if sg > 0 and not HUB_OPEN: o = o.union(_rnd(ycyl(X4, Z4, DOME_R0, yr, yo + DOME_H), '>Y', POD_R, name + ' hub cap'))      # rev 11 (U1): round cap over all six M4 heads, also behind the rear cut
    if sg < 0: o = o.intersect(ybox(400.0, 700.0, LZ0 - SK_CL - T, 400.0, yo - 1.0, yr + 1.0))               # rev 14 (Y1): flat bottom cut AFTER the R3 (rev 12 cut first: 0.39 wall at the skirt corner under the R3)
    ot = o                                                                                         # rev 14: the closed outer form (cavity wall gate)
    orf = None; otg = ot
    if sg > 0:                                                                                     # rev 15 (Z2): the rear skin's closed form, 3.0 UNDER the pod (rev 14: 0.5, and its rounded front edge met the pod's rounded step)
        orf = _rnd(leg_form(yr, yf + T, -(SK_CL + SK_T), xf).intersect(ybox(400.0, XCUT + POD_R, 200.0, 400.0, yr - 1.0, yo + 1.0)), '>Y', RSK_R, name + ' rear')
        otg = ot.union(orf)                                                                        # the gate's closed outer form: pod + rear skin
    sh = o.cut(leg_form(*span(yr - sg * 1.0, yf + sg * RIMZ), -SK_CL, WEBF + 5.0)).cut(leg_form(*span(yf + sg * (RIMZ - 0.1), yo - sg * T), POD_FIN, xf - POD_R))
    inner = leg_form(*span(yf + sg * PGAP, yo - sg * 0.4), POD_FIN, xf - POD_R)                       # bosses / posts live inside the face cavity
    if sg > 0:                                                                                    # rev 15 (Z2): behind the chord + 3 the pod is solid down to the LEG FACE (rev 14: down to the rim cavity, which then ran under the R3 of the step: a slit)
        rimc = leg_form(yr - 1.0, yf + PGAP, -SK_CL, WEBF + 5.0).union(leg_form(yf, yf + RIMZ, -SK_CL, WEBF + 5.0).intersect(ybox(XCUT + POD_R, 700.0, 200.0, 400.0, yf - 1.0, yo)))
        if not HUB_OPEN: rimc = rimc.union(ycyl(X4, Z4, DOME_RI, yf, yf + RIMZ))                       # the hub pocket still starts at the leg face
        sh = o.cut(rimc).cut(leg_form(*span(yf + sg * (RIMZ - 0.1), yo - sg * T), POD_FIN, xf - POD_R).intersect(ybox(XCUT + POD_R, 700.0, 200.0, 400.0, yf, yo)))
        inner = inner.intersect(ybox(XCUT + POD_R, 700.0, 200.0, 400.0, yf, yo))
    W_ = CAVW_W; xc_ = XCUT if sg > 0 else 400.0                                                   # rev 14 (K-CORNERCUT1): each cavity grown W_ must stay inside the closed outer form
    _tstage(name, 'cavities cut', sh)
    if sg > 0:
        rg_ = leg_form(yr, yf + PGAP + W_, -(SK_CL + W_), xf).intersect(ybox(XCUT, xf - POD_R - 0.5, 200.0, 400.0, yr, yo + 5.0))
        rg_ = rg_.union(leg_form(yf, yf + RIMZ + W_, -(SK_CL + W_), xf).intersect(ybox(XCUT + POD_R - W_, xf - POD_R - 0.5, 200.0, 400.0, yf - 1.0, yo + 5.0)))
        if not HUB_OPEN: rg_ = rg_.union(ycyl(X4, Z4, DOME_RI + W_, yf, yf + RIMZ))
        cavwall(name + ' rim cavity', otg, rg_)
    else: cavwall(name + ' rim cavity', ot, leg_form(*span(yr, yf + sg * (RIMZ + W_)), -(SK_CL + W_), xf).intersect(ybox(xc_, xf - POD_R - 0.5, 200.0, 400.0, *span(yr, yo + sg * 5.0))))
    fc_ = leg_form(*span(yf + sg * (RIMZ - 0.1), yo - sg * (T - W_)), POD_FIN - W_, xf - POD_R + W_)
    if sg > 0: fc_ = fc_.intersect(ybox(XCUT + POD_R - W_, 700.0, 200.0, 400.0, yf, yo + 1.0))
    cavwall(name + ' face cavity', ot, fc_)
    if sg > 0 and not HUB_OPEN: cavwall(name + ' hub pocket', ot, ycyl(X4, Z4, DOME_RI + W_, yf + RIMZ - 0.1, yo + DOME_H - T + W_))
    for t_ in TAPS:
        if t_['used'] and t_['cover'] == name: sh = sh.union(ycyl(t_['p'][0], t_['p'][2], BOSS_R, *span(yf + sg * PGAP, yo - sg * 0.4)).intersect(inner))
    for dx, dz in (POSTS if sg > 0 else POSTS_IN): sh = sh.union(ycyl(X4 + dx, Z4 + dz, 3.0, *span(yf + sg * PGAP, yo - sg * 0.4)).intersect(inner))
    if sg > 0:                                                                                       # rev 8 (R2): shallow cap over the M4 heads, cone flank blended into the face
        if not HUB_OPEN: sh = sh.cut(ycyl(X4, Z4, DOME_RI, yf + RIMZ - 0.1, yo + DOME_H - T))            # pocket: 0.9 round the head rims, 0.8 over the head tops, from the rim cavity up
    if sg > 0 and HUB_OPEN: sh = sh.cut(ycyl(X4, Z4, HUBR, yf, yo + 1.0))
    if sg < 0:
        ycapH = A['y_brg4'] - CAP_CL - T; ycap = min(A['y_brg4b'] - CAP_CL - T, yo - 4.0)            # rev 10 (T1): boss face over the housing; box face over the flange-screw heads
        co = ybox(X4 - CAPX - T, X4 + CAPX + T, Z4 - CAPZ - T, Z4 + CAPZ + T, ycap, yo + 0.4)
        co = tryf(lambda: co.edges('|Y').fillet(5.8), 'KFL08 cap corners', co); co = _rnd(co, '<Y', POD_R, name + ' cap')
        def _rb(hx, hz, r, y0, y1):                                                                # rounded box about J4 without a fillet: 2 boxes + 4 corner cylinders
            b_ = ybox(X4 - hx + r, X4 + hx - r, Z4 - hz, Z4 + hz, y0, y1).union(ybox(X4 - hx, X4 + hx, Z4 - hz + r, Z4 + hz - r, y0, y1))
            for sx_ in (-1, 1):
                for sz_ in (-1, 1): b_ = b_.union(ycyl(X4 + sx_ * (hx - r), Z4 + sz_ * (hz - r), r, y0, y1))
            return b_
        # rev 14 (Y1): cavity corners R 5.0 / 2.8, concentric with the outer R 5.8 (rev 13: square cavity = 4 openings through the corners, K-CORNERCUT1)
        ci = _rb(CAPX, CAPZ, 5.0, ycap + 3.0, yo + T + 0.5).union(_rb(CAPX - 2.2, CAPZ - 2.2, 2.8, ycap + T, ycap + 3.1))
        cavwall(name + ' bearing cap cavity', ot.union(co), _rb(CAPX + W_, CAPZ + W_, 5.0 + W_, ycap + 3.0 - W_, yo + T + 0.5).union(_rb(CAPX - 2.2 + W_, CAPZ - 2.2 + W_, 2.8 + W_, ycap + T - W_, ycap + 3.1)))
        sh = sh.union(co).cut(ci)
        if ycapH < ycap - 0.05: sh = sh.union(ycyl(X4, Z4, 15.0, ycapH, ycap + 0.4)).cut(ycyl(X4, Z4, 14.2, ycapH + T, ycap + T + 0.1))
        sh = sh.cut(ycyl(X4, Z4, A['r_ss4'] + 2.7, min(ycapH, ycap) - 1.0, ycap + T + 1.0))
    if sg > 0:                                                                                     # rev 14 (Y2): the leg disc behind the chord: skin ON the leg face + skirt round the disc edge
        orr = orf                                                                                  # rev 15: built above (x <= step + 3.0)
        if not HUB_OPEN: orr = orr.union(ycyl(X4, Z4, DOME_R0, yf, yf + RIMZ + 0.2))                    # ring on the leg face under the hub cap wall
        cavwall(name + ' rear rim cavity', orr.union(ot), leg_form(yr, yf + PGAP + W_, -(SK_CL + W_), WEBF + 5.0).intersect(ybox(400.0, XCUT + 0.5, 200.0, 400.0, yr, yo + 1.0)).cut(ycyl(X4, Z4, DOME_R0 if not HUB_OPEN else 0.1, yf - 0.5, yo + 1.0)))
        orr = orr.cut(leg_form(yr - 1.0, yf + PGAP, -SK_CL, WEBF + 5.0)).cut(ycyl(X4, Z4, HUBR if HUB_OPEN else DOME_RI, yr - 1.0, yo + 1.0))
        sh = sh.union(orr)
    _tstage(name, 'cap / rear skin', sh)
    zb_ = (LZ0 - SK_CL - SK_T) if sg > 0 else (LZ0 - SK_CL - T); yb_ = span(yr, yr + sg * BRIM_T)            # rev 14 (Y2): brim at the skirt end, towards the forearm cover
    sh = sh.union(ycyl(X4, Z4, BRIM_R[sg], *yb_).intersect(ybox(400.0, 700.0, zb_, LZ1 + SK_CL + SK_T, yb_[0] - 1.0, yb_[1] + 1.0)).cut(leg_form(yb_[0] - 1.0, yb_[1] + 1.0, -SK_CL, WEBF + 5.0)))
    seat = yf + sg * (PGAP + TP)
    for t_ in TAPS:
        if t_['used'] and t_['cover'] == name: sh = sh.cut(ycyl(t_['p'][0], t_['p'][2], REC_R4, *span(seat, yo + sg * 1.0))).cut(ycyl(t_['p'][0], t_['p'][2], 1.7, *span(yf - sg * 1.0, yo + sg * 1.0)))
    _tstage(name, 'before clean', sh); sh = sh.clean(); _tstage(name, 'after clean', sh)
    return sh
if B_POD:
    PLY['CV4_out'] = (LEGO + PGAP, LEGO + PGAP + TP); PLY['CV4_in'] = (LEGI - PGAP - TP, LEGI - PGAP)      # the boss seats (screw seat = their outer face), as the rev 6 plates
    if LEGO + PODH + DOME_H > A['yg'] - 2.0: NOTES.append('outboard pod face %.2f is less than 2 under the gripper plane %.2f' % (LEGO + PODH, A['yg'])); print('  WARNING', NOTES[-1], flush=True)
    pl_o = pod(1, 'CV4_out'); pl_i = pod(-1, 'CV4_in'); log('CV4 pods valid', pl_o.val().isValid(), pl_i.val().isValid(), 'solids', len(pl_o.val().Solids()), len(pl_i.val().Solids()), 'edges', PODR, 'hub open', HUB_OPEN, '| leg_form', LEGWN)
    PSCR = {t_['id']: dict(cover=t_['cover'], seat=(t_['p'][0], PLY[t_['cover']][1] if t_['n'][1] > 0 else PLY[t_['cover']][0], t_['p'][2]), dir=(0.0, -t_['n'][1], 0.0), L=PL_M3L, tap=t_) for t_ in TAPS if t_['used'] and t_['cover'] in PLY}
elif B_PL:
    PLY['CV4_out'] = (LEGO + PGAP, LEGO + PGAP + TP); PLY['CV4_in'] = (LEGI - PGAP - TP, LEGI - PGAP)
    pl_o = leg_form(*PLY['CV4_out']).intersect(ybox(XC0, WEBF, LZ0 - 1.0, LZ1 + 1.0, PLY['CV4_out'][0] - 1.0, PLY['CV4_out'][1] + 1.0)).cut(ycyl(X4, Z4, HUBR, PLY['CV4_out'][0] - 1.0, PLY['CV4_out'][1] + 1.0))
    pl_o = _soft(pl_o, '>Y', 'CV4_out')
    pl_i = leg_form(*PLY['CV4_in']).intersect(ybox(XCI, WEBF, LZ0 - 1.0, LZ1 + 1.0, PLY['CV4_in'][0] - 1.0, PLY['CV4_in'][1] + 1.0))
    pl_i = _soft(pl_i, '<Y', 'CV4_in')
    for t_ in TAPS:
        if not t_['used']: continue
        if t_['cover'] == 'CV4_out': pl_o = pl_o.cut(ycyl(t_['p'][0], t_['p'][2], 1.7, PLY['CV4_out'][0] - 1.0, PLY['CV4_out'][1] + 1.0))
        elif t_['cover'] == 'CV4_in': pl_i = pl_i.cut(ycyl(t_['p'][0], t_['p'][2], 1.7, PLY['CV4_in'][0] - 1.0, PLY['CV4_in'][1] + 1.0))
    pl_o = pl_o.clean(); pl_i = pl_i.clean(); log('CV4 plates valid', pl_o.val().isValid(), pl_i.val().isValid(), 'rear edges', XC0, round(XCI, 2), 'hub opening r', round(HUBR, 2))
    # plate screws: seat = the plate's outer face at the tap; dir = into the metal
    PSCR = {t_['id']: dict(cover=t_['cover'], seat=(t_['p'][0], PLY[t_['cover']][1] if t_['n'][1] > 0 else PLY[t_['cover']][0], t_['p'][2]), dir=(0.0, -t_['n'][1], 0.0), L=PL_M3L, tap=t_) for t_ in TAPS if t_['used'] and t_['cover'] in PLY}
else:
    PSCR = {}; log('CV4 plates NOT BUILT (CV4_PLATES=0 or CV4_LEGACY=1)')

# ================================================= rev 9 (S1): fork-top hood CV4_top on W5 + tongues under the pods' top skirts
HOOD = False; HOODR = {}                                 # rev 14: no separate fork-top part (CV4_top is gone; the env switch HOOD is ignored)
RISER = (603.0, 10.0, 341.0); RISER_NEED = 15.0          # C4b riser exit (arm_v2b _C4c), arm session: hood >= 15 horizontally
HZ0 = LZ1 + 4.2; HZ1 = HZ0 + 3.2                         # slab underside 1.2 over the KP_J5 strip top (tab top + 3.0); top
HX0, HX1 = WEBF - 7.85, WEBF - 1.65                      # 553.5 .. 559.7 (rev 12; was 562.5: loop J5u's surface reaches back to x 560.0)
UY, UC = (-33.7, -27.3), 3.6                             # fixed USB surface over x 553 .. 567 (centre y -30.6 .. -29.3, z 330.7 .. 332.2, d6.2); clearance
AY = (UY[0] - UC - 3.2, UY[1] + UC + 0.9 + 3.2)          # arch outer y -39.9 .. -20.0 (inner -36.7 .. -23.2; the +y side has 0.9 more for the run turning towards +y)
AX = (HX0 + 0.6, 566.4); AZI = 336.8 + UC; AZO = AZI + 3.2   # arch x; inner top 3.0 over the cable top; outer top 343.0
W5P = (X5 - 11.0, 24.5)
def _hf(wp, fn, what, tag):
    try:
        o = fn(wp)
        if o.val().isValid() and len(o.val().Solids()) == 1: HOODR[what] = tag; return o
        raise ValueError('invalid')
    except Exception as e: HOODR[what] = 'square'; NOTES.append('hood %s: radius not made (%s)' % (what, str(e)[:50])); print('  NOTE', NOTES[-1], flush=True); return wp
ROOF4 = B_POD and os.environ.get('ROOF4', '1') != '0'     # rev 14 (Y3): the fork roof is part of the two fork-leg covers: nothing loose, each cover comes off alone along y
RZ0 = LZ1 + 6.0; RZ1 = RZ0 + 3.2                         # underside 1.35 over the keeper screw heads on the tab top (tab top + 3.0 + 1.65); top 333.25
RXR, RXS, RXF, RYI, RYF, RYO = 540.0, HX1, 587.0, -20.0, 18.0, LEGO + PODH      # rear edge (forearm end r 46 + 2.7 at this height), slab front 559.7, plate front (16 from the riser exit), y limits
RXN, RYN = 553.0, 50.0                                   # rev 15 (Z1): notch for the forearm's own outboard wall + top sheet (y <= 45.65, x 549 at this height at q4 86): 3.41 at q4 87 (numpy)
RPOLY = [(RXR, RYO), (RXR, RYN), (RXN, RYN), (RXN, RYI), (RXS + 2.3, RYI), (RXF, 4.0), (RXF, RYF), (RXS, RYF), (RXS, RYO)]     # plan; the diagonal keeps 4.4 (numpy) to the fixed USB run
RFEET = ((24.0, 30.0), (44.0, 50.0)); RFX = (WEBF - 5.85, WEBF - 1.85)                        # two feet on the free web top (0.2 over it)
AWX = (556.0, AX[1]); AWY1 = -17.0                       # inboard tunnel: x 556 .. 566.4 (forearm cover at q4 86: 2.41 numpy, square edges), +y end over the roof's end (y -20)
AWP = [(LEGI - PODH, LZ1 + 2.0), (LEGI - PODH, LZ1 + 3.95), (AY[0] - 1.6, AZO), (AWY1, AZO), (AWY1, AZI), (AY[0] - 0.3, AZI), (IL1 - SK_END, LZ1 + 7.35), (IL1 - SK_END, LZ1 + 2.0)]   # (y, z) section: root on the pod top rim, ramp 3.2 thick, flat 3.6 over the cable top
# rev 17 (user 12-16 night, 'simplify cover geometry'): FORKROOF=0 builds the outboard fork-leg cover WITHOUT the roof strap, its riser, feet, skirts and rib (plain pod), for
# comparison in part C. Default 1. (The coordinator asked for the name ROOF=0: ROOF is already the HEAD roof switch of this script since rev 12, so the new one is FORKROOF.)
FORKROOF = ROOF4 and os.environ.get('FORKROOF', '1') != '0'
ROOFSK = FORKROOF and os.environ.get('ROOFSK', '1') != '0'; RSK_Y, RSK_T = 52.5, 1.2
ROOFBLEND = FORKROOF and os.environ.get('ROOFBLEND', '0') == '1'; ROOF_TAPER = 1.0; BLENDR = {}       # rev 17 (Astra 10): written, then switched OFF by default ('simplify cover geometry'); ROOFBLEND=1 builds it
def _rb17(wp, fn, what):
    try:
        o = fn(wp).clean()
        if o.val().isValid() and len(o.val().Solids()) == 1: BLENDR[what] = 'made'; return o
        raise ValueError('invalid or more than one solid')
    except Exception as e: BLENDR[what] = 'NOT made (%s)' % str(e)[:50]; NOTES.append('roof blend %s: not made, rev 16a shape kept there' % what); print('  NOTE', NOTES[-1], flush=True); return wp
# rev 16 (A3): inspection 12-16: the roof reads as a floating bracket. What limits a full plate over the outer half (numpy, 12-12 clouds, job 53 / 54 meshes, the lid model):
#   front: the camera loop at the head (loop J5u) comes back to x 560.0 at roof height for y 24 .. 42 (0.5 .. 0.8 to the existing feet's front face), 1.7 at y 42 .. 48, 3.1 from y 48 out
#   rear: the forearm's outboard wall stands at x 551 .. 553 behind the cross-plate (x 555) at pitch +86 for y <= 45.65; the lid's screw boss (y <= 50.0) passes 2.0 from y 52.0
# So only the outer end (y 50 / 52.5 out to the leg cover) is closed under the slab; from y 50 inboard the slab stays a strap 6 over the web top with its two feet.
ROOF4D = dict(built=ROOF4, strap_on_the_outboard_cover=FORKROOF, skirts=dict(built=ROOFSK, front_rib_y=[50.0, 'riser'], rear_and_side_from_y=RSK_Y, wall=RSK_T, hand=dict(lid_boss=2.5, forearm_wall=6.5, fork_leg_top=2.05, camera_loop=3.1)), on='CV4_out (roof) and CV4_in (tunnel over the fixed USB run): no separate part', roof_z=[round(RZ0, 2), round(RZ1, 2)], roof_plan_xy=RPOLY, forearm_notch=dict(rear_edge_x_inside=RXN, inside_y_below=RYN, forearm_sheet_y_max=45.65, hand_gap_q4_86_87=(3.93, 3.41)), feet_y=list(RFEET), feet_x=[round(v_, 2) for v_ in RFX],
              tunnel_x=list(AWX), tunnel_section_yz=[[round(a_, 2), round(b_, 2)] for a_, b_ in AWP], assembly='outboard cover on along -y (roof slides over the tab top), inboard cover on along +y (tunnel passes over the cable); either comes off alone')
if ROOF4:
    if FORKROOF:                                                                                     # rev 17: FORKROOF=0 = plain outboard pod, no strap / riser / feet / skirts / rib (the inboard tunnel stays)
        roof4 = cq.Workplane('XY').polyline(RPOLY).close().extrude(RZ1 - RZ0).translate((0, 0, RZ0))
        roof4 = _hf(roof4, lambda w: w.edges('|Z').fillet(5.0), 'roof upright corners', 'R5')
        roof4 = _hf(roof4, lambda w: w.faces('>Z').edges().fillet(3.0), 'roof top edges', 'R3')
        roof4 = roof4.union(ybox(RXR + 1.5, RXS - 1.5, LZ1 + 2.0, RZ0 + 0.1, WB0 + SK_END, RYO - 1.5))          # riser from the pod's top rim to the roof
        for a_, b_ in RFEET: roof4 = roof4.union(ybox(RFX[0], RFX[1], LZ1 + 0.2, RZ0 + 0.1, a_, b_))
        if ROOFSK:                                                                                       # rev 16 (A3): the outer end of the roof closed underneath: front rib, rear skirt, inboard side skirt
            roof4 = roof4.union(ybox(RFX[0], RFX[1], LZ1 + 0.2, RZ0 + 0.1, RFEET[1][1] - 0.1, WB0 + SK_END + 0.1))          # front rib on the web top, from the second foot to the riser
            roof4 = roof4.union(ybox(RXR + 1.5, RXR + 1.5 + RSK_T, LZ1 + 2.0, RZ0 + 0.1, RSK_Y, WB0 + SK_END + 0.1))          # rear skirt, in line with the riser's rear face
            roof4 = roof4.union(ybox(RXR + 1.5, RFX[0] + 0.1, LZ1 + 2.0, RZ0 + 0.1, RSK_Y, RSK_Y + RSK_T))                      # inboard side skirt, rear skirt to rib
        if ROOFBLEND:                                                                                    # rev 17 (Astra 10): look only; prisms / plane cuts, each kept only if the result is one valid solid
            _yg = RYO - 0.6; _zb = LZ1 + 2.0
            # a) gusset: the riser's outer face leans out from the pod's top edge (pod outline top LZ1 + 2.6, R3 edge: surface at LZ1 + 1.4 where y = RYO - 0.6) to 0.6 inside the slab edge;
            #    plan corners cut 1.6 so that it stays inside the slab's R5 corners. Stays outside the rim cavity (y <= LEGO + 1.4) and above the face cavity (z <= LZ1 - 0.4).
            _gp = cq.Workplane('YZ').polyline([(RYO - 1.6, _zb), (_yg, LZ1 + 1.2), (_yg, RZ0 + 0.1), (RYO - 1.6, RZ0 + 0.1)]).close().extrude(RXS - RXR - 3.0).translate((RXR + 1.5, 0, 0))
            _gq = cq.Workplane('XY').polyline([(RXR + 1.5, RYO - 3.0), (RXR + 1.5, RYO - 2.2), (RXR + 3.1, _yg), (RXS - 3.1, _yg), (RXS - 1.5, RYO - 2.2), (RXS - 1.5, RYO - 3.0)]).close().extrude(RZ0 - LZ1 + 2.0).translate((0, 0, LZ1 - 1.0))
            roof4 = _rb17(roof4, lambda w: w.union(_gp.intersect(_gq)), 'roof riser gusset to the slab edge')
            # b) strap: the top falls ROOF_TAPER from y RYN (the notch) to the inboard end y RYI: 3.2 thick at the pod, 2.2 at the tip. Material is only removed.
            _tp = cq.Workplane('YZ').polyline([(RYN, RZ1), (RYI - 1.0, RZ1 - ROOF_TAPER * (RYN - RYI + 1.0) / (RYN - RYI)), (RYI - 1.0, RZ1 + 2.0), (RYN, RZ1 + 2.0)]).close().extrude(RXF - RXR + 20.0).translate((RXR - 10.0, 0, 0))
            roof4 = _rb17(roof4, lambda w: w.cut(_tp), 'roof strap taper (top falls %.1f to the inboard end)' % ROOF_TAPER)
            if ROOFSK:                                                                                   # c) 0.6 chamfers on the exposed lower outside edges of the two skirts (1.2 walls: 0.6 flat left)
                _c1 = cq.Workplane('YZ').polyline([(RSK_Y - 0.01, _zb - 0.01), (RSK_Y + 0.6, _zb - 0.01), (RSK_Y - 0.01, _zb + 0.6)]).close().extrude(RFX[0] - 0.05 - RXR - 1.4).translate((RXR + 1.4, 0, 0))
                _c2 = cq.Workplane('XZ').polyline([(RXR + 1.49, _zb - 0.01), (RXR + 2.1, _zb - 0.01), (RXR + 1.49, _zb + 0.6)]).close().extrude(-(WB0 + SK_END - RSK_Y + 0.1)).translate((0, RSK_Y - 0.1, 0))
                roof4 = _rb17(roof4, lambda w: w.cut(_c1), 'roof side skirt lower edge chamfer 0.6'); roof4 = _rb17(roof4, lambda w: w.cut(_c2), 'roof rear skirt lower edge chamfer 0.6')
        pl_o = pl_o.union(roof4).clean(); _tstage('CV4_out', 'roof joined', pl_o)
    awn0 = cq.Workplane('YZ').polyline(AWP).close().extrude(AWX[1] - AWX[0]).translate((AWX[0], 0, 0))
    awn = _hf(awn0, lambda w: w.faces('>Z').edges().fillet(3.0), 'tunnel top edges', 'R3')
    if HOODR.get('tunnel top edges') == 'square': NOTES.pop(); awn = _hf(awn0, lambda w: w.edges('|X').edges('>Z').fillet(3.0), 'tunnel top edges', 'R3 (the two long edges only)')
    pl_i = pl_i.union(awn).clean(); _tstage('CV4_in', 'tunnel joined', pl_i)
    ROOF4D['blend_rev17'] = dict(on=ROOFBLEND, steps=BLENDR, taper=ROOF_TAPER if ROOFBLEND else 0.0)
    log('CV4 roof / tunnel valid', pl_o.val().isValid(), pl_i.val().isValid(), 'solids', len(pl_o.val().Solids()), len(pl_i.val().Solids()), 'edges', HOODR, ROOF4D); print('ROOFBLEND (rev 17, look only) on %s steps %s' % (ROOFBLEND, BLENDR), flush=True)
print('MINWALL design: CV5 0.8 | pods skin 0.8, skirt 1.2 (inboard bottom 0.8), hub cap 0.8, brims 0.8, rear skin 0.8 | roof 3.2, tunnel 3.2 | head roof walls / lid / fairing 0.8; cavity gate: CAVWALL lines', flush=True)

# ================================================= LINK 5: head
ZF = A['z_j6bk'] - 1.3 - T     # floor underside (KP_J6B screw heads 1.3 over the floor; rev 6: 1.2 read 1.187 exact in job 32)
ZC = min(A['z_cap5'], A['z_cpj5']) - 2.2    # cup / rear flank top (2.2 under CAP5 / the J5 plug envelope, both link 4)
RCUP = A['r_j5'] + 2.15 + T    # cup outer radius: 2.15 to the J5 can (run 1: 2.0 nominal read 1.86)
HW1 = HW2 = RCUP               # rev 5 (R2): ONE half-width 31.45 from the cup to the front end. The cone down to r_j6 + 1.4 + T = 30.7 was for the withdrawn cheek wings (K-LEFTOVER1);
                               # J6 can to skin 2.15 (was 1.4); B4 web front at q5 +-90: X5 - WEBF - HW1 = 2.2 over the whole length (was 2.2 at the cup, 2.95 in front)
if X5 - WEBF - RCUP < 2.15: NOTES.append(f'cup to the B4 web front only {X5 - WEBF - RCUP:.2f}'); print('  WARNING', NOTES[-1], flush=True)
XE_EXT = os.environ.get('XE_EXT', '1') != '0'
XA, XE = XR6 - 1.25, ((A['x_g0'] - 2.2) if XE_EXT else (A['x_l6'] - 2.04))   # rev 6 (P2): front end 2.2 behind the gripper hat G0 (job 32: G0 is the nearest link-6 body, 12.37 off the rev 5 end). Rev 5 text: XA: the flank is on the straight flange edge up to here (clamp pad end); front end 2 mm short of link 6 (review R6 'move XE forward' NOT done:
                                        # x_l6 is the smallest x of every link-6 body and of the gripper cloud, and job 28 could not show what stands there, see the link-6 row)
XT0 = XR6 - A['T5'] + 1.0      # 627.5: the vault starts here (1 in front of the B5 flange rear face); behind it the flanks stand straight up to ZC and the top is open
XTF, KCL = XR6 + 15.0, 1.4     # KP_J6T front face; slot front edge 1.4 in front of it (own rule 1.2)
XSF = XTF + KCL                # 647.65 top slot front edge
SLOT_HW, SLOT_R = 20.5, 3.0    # rev 5 (R1): ONE top slot x XT0 .. XSF, |y| <= 20.5, front corners R3: the keeper KP_J6T (|y| <= 14, top z_k6t) and its harness tie stand BARE in it.
                               # No turret / hood, no notch, no tab wedge cut: the vault left beside the slot tops out at z Z6 + sqrt(HW2^2 - 20.5^2) = 315.29 < NZ0 = 315.4
STEP_R = 4.0                   # rev 5 (R3): radius of the flank wall's step corner (XT0, ZC) in the wall plane
RB5 = 8.0                      # bottom edge radius (R10 would leave 1.01 over the KP_J6B heads)
TABC = 2.3                     # design gap to the B4 tab edge at q5 +-90 (check needs 2.0; run 1: 0.35)
(_ax, _ay), (_bx, _by) = A['tab_p0'], A['tab_p1']; _L = math.hypot(_bx - _ax, _by - _ay); _nx, _ny = (_by - _ay) / _L, -(_bx - _ax) / _L   # normal of the tab edge, away from the tab
def tab_y(x): return (X5 - _ax) - (TABC - _ny * ((x - X5) - _ay)) / _nx        # largest |y| a head point at x may have (z >= tab underside - 2.3) to keep TABC at q5 +-90
NZ0 = TABZ0 - TABC                                                                   # from 2.3 under the tab underside up the head must stay inside tab_y (gated below: tab_wedge_clear)
_zs = Z6 + math.sqrt(HW2 ** 2 - SLOT_HW ** 2); _yc = math.sqrt(max(HW2 ** 2 - (NZ0 - Z6) ** 2, 0.0))
TABD = dict(vault_top_beside_slot_z=round(_zs, 2), limit_z=round(NZ0, 2), vault_half_width_at_limit_z=round(_yc, 2), tab_y_at_slot_front=round(tab_y(XSF), 2), slot_half_width=SLOT_HW)
if _zs > NZ0 or _yc > tab_y(XSF) or SLOT_HW > tab_y(XSF): NOTES.append(f'top slot / vault against the tab limit: {TABD}'); print('  WARNING', NOTES[-1], flush=True)
def head(d, inner=False):
    """rev 5 form: cup + straight box to the front end (bottom edges RB5), flanks vertical to ZC behind XT0 (step corner STEP_R), half-round vault r HW about the J6 axis in front"""
    e = 2.0 if inner else 0.0; h = HW1 - d
    low = zcyl(X5, 0, RCUP - d, ZF + d, ZC + e).union(ybox(X5, XE - d, ZF + d, Z6, -h, h))
    low = tryf(lambda: low.faces('<Z').edges().fillet(RB5 - d), f'head bottom {d}', low)
    rear = ybox(X5, XT0 - (T if inner else 0.0), Z6 - 1.0, ZC + e, -h, h)               # inner ends T short: a crescent web closes the step between the flank and the vault
    if not inner: rear = tryf(lambda: rear.edges(BS((XT0 - 0.1, -h - 1.0, ZC - 0.1), (XT0 + 0.1, h + 1.0, ZC + 0.1))).fillet(STEP_R), 'rear flank step corner', rear)
    arch = xcyl(0, Z6, h, X5 if inner else XT0, XE - d)
    return low.union(rear).union(arch)
h_o = head(0.0); h_i = head(T, inner=True); log('head forms', h_o.val().isValid(), h_i.val().isValid())
cv5 = h_o.cut(h_i)
cv5 = cv5.cut(ybox(XT0 - T - 1.0, XT0, ZC - STEP_R, ZC + 5.0, -(HW1 - T), HW1 - T))    # the crescent webs end flat at ZC - 4 (the step round would leave them a feather edge); the flank walls keep the round
_sl = ybox(XT0 - 6.0, XSF, Z6 + 12.0, 400.0, -SLOT_HW, SLOT_HW)
cv5 = cv5.cut(tryf(lambda: _sl.edges('|Z').edges('>X').fillet(SLOT_R), 'top slot front corners', _sl))   # the ONE top slot (open to the rear)
cv5 = cv5.cut(xcyl(0, Z6, HW2 - T, XE - T, XE + 3.0))                              # J6 can through the front wall (chin wall stays under the can)
FLOORSLOT_OLD = os.environ.get('FLOORSLOT', '') == 'old'; FLOORSLOT_16A = os.environ.get('FLOORSLOT', '') == '16a'
# rev 17 (Astra 7, K-SLOTBBOX1): the tongue is measured in a slab that spans the floor thickness only (rev 16 / 16a boxed 10 mm above the floor and caught the keeper plate;
# only the fallback saved job 62). Hand numbers (job 62 arm mesh sectioned at z 248.5 / 248.8 / 249.1, and Astra): x 631.25 .. 636.20, |y| 7.00.
FTG_HAND = (631.0, 636.5, -7.0, 7.0) if FLOORSLOT_16A else (631.25, 636.2, -7.0, 7.0); FTG_MEAS = None; FTG_OK = None
if NOARM or FLOORSLOT_16A: FTG = FTG_HAND
else:
    try:
        _tb = P['KP_J6B'][0].intersect(cq.Solid.makeBox(60.0, 60.0, T + 0.4, cq.Vector(XR6 - 20.0, -30.0, ZF - 0.2))).BoundingBox(); FTG_MEAS = (_tb.xmin, _tb.xmax, _tb.ymin, _tb.ymax)
        FTG_OK = bool(4.0 <= FTG_MEAS[1] - FTG_MEAS[0] <= 6.5 and 12.0 <= FTG_MEAS[3] - FTG_MEAS[2] <= 15.5 and 629.0 <= FTG_MEAS[0] <= 633.0 and abs(FTG_MEAS[2] + FTG_MEAS[3]) <= 1.0)
    except Exception as e: FTG_OK = False; print('  NOTE floor slot: keeper tongue not measured (%s)' % str(e)[:60], flush=True)
    if FTG_OK: FTG = FTG_MEAS
    else: FTG = FTG_HAND; print('FLOORSLOT MEASUREMENT IMPLAUSIBLE: slab box %s is not the tie tongue (about 4.95 x 14 at x 631.25): the hand numbers are built and the gate floor_slot_measured is False' % (None if FTG_MEAS is None else tuple(round(v_, 2) for v_ in FTG_MEAS),), flush=True)
FSC = 1.3; FS_RC = 3.0 if FLOORSLOT_OLD else 1.0                                    # rev 16 (A1): own clearance to the tongue (gate 1.2; job 32 read 1.187 on a nominal 1.2); corner radius of the opening
FSL = (XR6 - 2.75, XR6 + 14.75, -10.0, 10.0) if FLOORSLOT_OLD else (FTG[0] - FSC, FTG[1] + FSC, FTG[2] - FSC, FTG[3] + FSC)
FS_EDGE = dict(rear=round(FTG[0] - FSL[0], 3), front=round(FSL[1] - FTG[1], 3), minus_y=round(FTG[2] - FSL[2], 3), plus_y=round(FSL[3] - FTG[3], 3))
def _fsc(cx_, cy_):                                                                 # a tongue corner to the rounded corner of the opening
    dx_, dy_ = cx_ - FS_RC, cy_ - FS_RC
    return min(cx_, cy_) if (dx_ >= 0 or dy_ >= 0) else FS_RC - math.hypot(dx_, dy_)
FS_CORNER = round(min(_fsc(FS_EDGE[a_], FS_EDGE[b_]) for a_ in ('rear', 'front') for b_ in ('minus_y', 'plus_y')), 3)
FS_SIZE = (round(FSL[1] - FSL[0], 2), round(FSL[3] - FSL[2], 2)); FS_AREA = FS_SIZE[0] * FS_SIZE[1]
FS_G = dict(floor_slot_measured=bool(FTG_OK) if not (NOARM or FLOORSLOT_16A) else False, floor_slot_edges_ge_1p2=bool(min(FS_EDGE.values()) >= 1.2 - 1e-6 and FS_CORNER >= 1.2 - 1e-6),
            floor_slot_size_ok=bool(FS_SIZE[0] <= (FTG[1] - FTG[0]) + 3.0 + 1e-6 and FS_SIZE[1] <= (FTG[3] - FTG[2]) + 3.0 + 1e-6 and 6.5 <= FS_SIZE[0] <= 9.6 and 14.5 <= FS_SIZE[1] <= 18.6), floor_slot_small=bool(FS_AREA <= 140.0))
FLOORSLOT_SMALL = FS_G['floor_slot_small']
print('FLOORSLOT x %.2f .. %.2f, y %.2f .. %.2f (%s) | keeper tongue at the floor x %.2f .. %.2f, y %.2f .. %.2f' % (FSL + ('old 17.5 x 20' if FLOORSLOT_OLD else 'tongue + %.1f, corners R1' % FSC,) + tuple(FTG)), '| measured in the floor slab z %.2f .. %.2f:' % (ZF - 0.2, ZF + T + 0.2), None if FTG_MEAS is None else tuple(round(v_, 2) for v_ in FTG_MEAS), '| plausible', FTG_OK, flush=True)
print('FLOORSLOT edges: clearance to the tongue per edge %s corner %.2f (need 1.2 each) | opening %.2f x %.2f (need <= tongue + 3.0 each way) | area %.1f mm2 (need <= 140) | gates %s' % (FS_EDGE, FS_CORNER, FS_SIZE[0], FS_SIZE[1], FS_AREA, FS_G), flush=True)
_bo = ybox(FSL[0], FSL[1], ZF - 9.0, ZF + 3.7, FSL[2], FSL[3]); cv5 = cv5.cut(tryf(lambda: _bo.edges('|Z').fillet(FS_RC), 'bottom slot', _bo))   # the bottom keeper's tie tongue (rev 16: no lead passes here)
# rev 5 (R2): NO vents (the open cup top, the 2.15 annulus round the J6 can, the top slot and the floor slot are the air path; the other covers have none)
ROOF = os.environ.get('ROOF', '1') != '0'
RF_X0, RF_X1 = XT0 + 0.5, XSF + T                       # 628.0 (2.6 radially outside CAP5's r 30.4 about J5) .. 648.45 (= the saddle's rear face)
RF_W0, RF_W1 = A['k6t_hw'] + 1.3 + T, SLOT_HW           # outer half-width 16.1 at the rear (tab limit tab_y 16.45 there), 20.5 at the front
RF_ZI = A['z_k6t'] + 1.4; RF_Z1 = RF_ZI + T             # lid underside 1.2 over the keeper top; lid top
RF_TAIL = (640.2, 0.0, 6.2)                             # fixed J6 plug-tail cable (arm session): hole r = 3.1 + 3 + 0.1
ROOFD = dict(built=ROOF, x=[round(RF_X0, 2), round(RF_X1, 2)], half_width=[round(RF_W0, 2), RF_W1], lid_z=[round(RF_ZI, 2), round(RF_Z1, 2)], tail_hole=RF_TAIL, rear='open',
             tab_limit_at_rear=round(tab_y(RF_X0), 2), open_wedge_beside_walls=[round(SLOT_HW - RF_W0, 2), 0.0])
if ROOF:
    if RF_W0 > tab_y(RF_X0) or RF_W1 > tab_y(RF_X1): NOTES.append('roof wider than the tab limit: %s' % ROOFD); print('  WARNING', NOTES[-1], flush=True)
    def _trap(x0, x1, w0, w1, z0, z1): return cq.Workplane('XY').polyline([(x0, -w0), (x1, -w1), (x1, w1), (x0, w0)]).close().extrude(z1 - z0).translate((0, 0, z0))
    _k = (RF_W1 - RF_W0) / (RF_X1 - RF_X0)
    _lid = _trap(RF_X0, RF_X1, RF_W0, RF_W1, RF_ZI, RF_Z1); _lid = tryf(lambda: _lid.edges('|Z').edges('<X').fillet(3.0), 'roof lid rear corners R3', _lid)
    tur = _trap(RF_X0, RF_X1, RF_W0, RF_W1, Z6 + 8.0, RF_ZI + 0.01).cut(_trap(RF_X0 - 1.0, XSF, RF_W0 - _k - T - 0.02, RF_W1 - _k * T - T - 0.02, Z6, RF_ZI + 1.0)).union(_lid)
    tur = tur.cut(xcyl(0, Z6, HW2 - T / 2, RF_X0 - 2.0, RF_X1 + 2.0)).cut(zcyl(RF_TAIL[0], RF_TAIL[1], RF_TAIL[2], RF_ZI - 1.0, RF_Z1 + 1.0))   # nothing inside the vault; walls lap 0.4 into the vault skin where it exists
    tur = tryf(lambda: tur.faces('>Z').edges('not(<X)').chamfer(0.5), 'roof lid top edges', tur)
    cv5 = cv5.union(tur)
cv5 = cv5.clean(); log('head shell valid', cv5.val().isValid(), 'solids', len(cv5.val().Solids()), 'roof', ROOFD)
# rev 5 (M1, K-CLAMPSOLID1): the halves do NOT meet at y 0. Every skin edge and the tie faces stand SPL back from the split plane, so the pads close on the B5 flange first.
# The review asked 0.1 (skin) / 0.2 (tie); that does not hold: with each half's pad-to-split size + 0.2 (CLAMP_TOL) and the flange 0.1 narrow the halves come 0.5 closer than
# nominal, 0.1 each gives 0.2 - 0.5 < 0 (skin closes first). SPL 0.3 each: split gap 0.6 nominal, 0.1 worst, 1.0 at the other end.
SPL, CLAMP_TOL, B5W_TOL = 0.3, 0.2, 0.1
APPR_MAX = 2 * CLAMP_TOL + B5W_TOL                                                   # 0.5: how much closer than nominal the halves can come before the pads bear
CLAMP = dict(split_setback_each=SPL, split_gap_pads_in_contact=dict(nominal=round(2 * SPL, 2), both_halves_plus_tol_flange_narrow=round(2 * SPL - APPR_MAX, 2), both_halves_minus_tol=round(2 * SPL + 2 * CLAMP_TOL, 2)),
             tol=dict(per_half_pad_to_split=CLAMP_TOL, flange_width=B5W_TOL), review_asked='0.1 skin / 0.2 tie faces: 0.2 - 0.5 = -0.3 / 0.4 - 0.5 = -0.1 at the tolerance end, so 0.3 each is used')
cv5_L = cv5.intersect(ybox(500, 700, 200, 400, SPL, 100)); cv5_R = cv5.intersect(ybox(500, 700, 200, 400, -100, -SPL))
# ---- rev 4 (header B): clamp pads + top tie. ISO 7380-1 M3: head d5.7 x 1.65, length js15 = +-0.29 (6..10 long); seat height +-0.2 (print); 0.4 % shrink for the tolerance checks
SCR_D, SCR_HD, SCR_HK, SCR_TOL, SEAT_TOL, SHR_K = 3.0, 5.7, 1.65, 0.29, 0.2, 0.996
def hexy(cx, cz, af, y0, y1):
    """hex nut body, axis y, flats at x = cx +- af / 2 (corners up / down)"""
    r_ = af / math.cos(math.radians(30)) / 2
    return cq.Workplane('XZ').polyline([(cx + r_ * math.sin(math.radians(60 * k)), cz + r_ * math.cos(math.radians(60 * k))) for k in range(6)]).close().extrude(-(y1 - y0)).translate((0, y0, 0))
def hexz(cx, cy, af, z0, z1):
    """hex nut body, axis z, flats at x = cx +- af / 2 (corners towards +-y, as the lap slots hold it)"""
    r_ = af / math.cos(math.radians(30)) / 2
    return cq.Workplane('XY').polyline([(cx + r_ * math.sin(math.radians(60 * k)), cy + r_ * math.cos(math.radians(60 * k))) for k in range(6)]).close().extrude(z1 - z0).translate((0, 0, z0))
# clamp pads: one per half on the B5 J6-flange side edge (y +-b5_hw, x xr6 - T5 .. xr6, straight from the plate up to the J6 axis). Face line-to-line with the edge (PADC 0);
# rev 5: the split stands open 2 * SPL with the pads in contact, so the tie always closes the pads on the flange (gate clamp_pads_before_faces).
PADC = 0.0; PADX = (XR6 - A['T5'] + 0.5, XA); PADZ = (Z6 - 22.0, Z6 - 6.0)             # x 627.0 .. 630.0, 16 high
PADP = {'CV5_L': ((PADX[0] + PADX[1]) / 2, A['b5_hw'] + PADC, (PADZ[0] + PADZ[1]) / 2), 'CV5_R': ((PADX[0] + PADX[1]) / 2, -A['b5_hw'] - PADC, (PADZ[0] + PADZ[1]) / 2)}   # pad face centres = the shrink datum of each half
# rev 5 (M2): the head is KEYED on B5, per half:
#   fork on the J6-flange edge: a rib 0.2 behind the flange rear face and one 0.2 in front of its front face, both reaching in to |y| RIBY (1.5 over the edge). The front rib
#   only z Z6 - 22 .. Z6 - 14.44 (the J6 can r 28.5 is at |y| <= 24.6 there: 3.4 to the rib tip). Keys x both ways.
#   ledge 0.2 above the B5 plate top, x 612 .. 622 (33.2 from the J5 axis at its inner corner: 4.7 to the J5 can), reaching in to |y| RIBY: keys z downward and, with the other
#   half's ledge, rotation about the J6 axis. Upward the head is only stopped by the rear lap block (1.25 under the B5 disc) and the pad friction: open item.
RIBY, RIBG, RIBT = A['b5_hw'] - 1.5, 0.2, 1.25
RIB_R = (XR6 - A['T5'] - RIBG - RIBT - 0.05, XR6 - A['T5'] - RIBG)                     # x 625.0 .. 626.3
RIB_F = (XR6 + RIBG, XR6 + RIBG + RIBT)                                                # x 631.45 .. 632.7
RIB_FZ = (PADZ[0], Z6 - math.sqrt(A['r_j6'] ** 2 - 24.57 ** 2))                        # z 269.44 .. 277.0
LEDX = (X5 + 17.0, X5 + 27.0); LEDZ = (A['z_b5'] + A['T5'] + RIBG, A['z_b5'] + A['T5'] + RIBG + 1.6)   # x 612 .. 622, z 260.64 .. 262.24
for _hn, _sg in (('L', 1), ('R', -1)):
    _yy = (RIBY, HW1 - T + 0.3) if _sg > 0 else (-(HW1 - T + 0.3), -RIBY); _yp = (A['b5_hw'] + PADC, HW1 - T + 0.3) if _sg > 0 else (-(HW1 - T + 0.3), -A['b5_hw'] - PADC)
    _add = ybox(PADX[0], PADX[1], PADZ[0], PADZ[1], *_yp).union(ybox(RIB_R[0], RIB_R[1], PADZ[0], PADZ[1], *_yy)).union(ybox(RIB_F[0], RIB_F[1], RIB_FZ[0], RIB_FZ[1], *_yy)).union(ybox(LEDX[0], LEDX[1], LEDZ[0], LEDZ[1], *_yy))
    if _sg > 0: cv5_L = cv5_L.union(_add)
    else: cv5_R = cv5_R.union(_add)
KEYS = dict(fork_rib_rear_x=[round(v, 2) for v in RIB_R], fork_rib_front_x=[round(v, 2) for v in RIB_F], fork_rib_front_z=[round(v, 2) for v in RIB_FZ], rib_gap_to_flange_faces=RIBG, ribs_reach_in_to_abs_y=RIBY,
            ledge_x=list(LEDX), ledge_z=[round(v, 2) for v in LEDZ], ledge_gap_over_plate_top=RIBG, keys='x both ways (fork), z down and roll about J6 (ledges); z up: rear lap block 1.25 under the B5 disc + pad friction')
# top tie = ONE low saddle on the vault crown, in front of the top slot (rev 5 R5). Cable clouds: > 25 mm away; link 6 starts 12 further forward; at q5 +-90 the saddle (|y| <= 8.7)
# is 12 inside the B4 tab limit tab_y.
#   Envelope: x XS0 .. XS0 + 2 BW (BW 4.4), y TIE_Y0 .. TIE_Y1, up to TIE_ZH: +y corners R2, -x top edge R1.5, +x top edge 45 deg x TIE_CH, +y top edge R1.5.
#   NOT as the review asked, with reason: the -y (head) end keeps SHARP upright corners (R2 would leave a 4.8 wide flat for the d6.6 recess: 2.4 < 3.3, it breaks out), and its top
#   edge is R1.0 (R1.5 leaves 0.48 over the recess; R1.0 leaves 0.98).
#   CV5_R: boss y TIE_Y0 .. -SPL with the d6.6 x TIE_REC recess (walls: 1.1 in x, 0.98 above, crown below) and 1.2 under the head; + the hood over the whole L block.
#   CV5_L: block y SPL .. TIE_Y1 under the hood: land 1.2, nut slot (5.7 wide in x, open to +z, two 0.15 crush ribs), M3 nyloc 4.0; blind d3.4 hole, end wall 1.0.
#   Screw ISO 7380 M3 x 8 (bought): 1.0 past the nut nominal, 0.51 .. 1.49 over length and seat tolerance, 0.11 .. 1.89 with the clamp gap anywhere in its +-0.4.
BW = 4.4; LBW = 5.7 / 2 + 1.2; NCR = 5.5 / math.cos(math.radians(30)) / 2 + 0.1        # saddle half-width (review); lap block half-width (as rev 4); nut half corner-to-corner + 0.1
CRUSH, CRW = 0.15, 0.6                                                                 # rev 5 (M3): crush ribs, two per nut slot, on the slot sides: 5.7 - 2 x 0.15 = 5.4 for the 5.5 AF nut
XS0 = XSF + T                                                                          # saddle rear face (0.8 of vault skin between it and the slot edge)
ZAT = Z6 + HW2                                                                         # vault crown (outer)
TIE_X, TIE_Z = XS0 + BW, ZAT + 0.4 + NCR                                               # screw axis
TIE_REC, TIE_UH, TIE_LAND, TIE_NT, TIE_L, TIE_SLIP, TIE_CH = 2.2, 1.2, 1.2, 4.0, 10.0, 0.25, 2.5     # rev 14 (Y5): M3 x 10 (x 8 left 0.11 past the nyloc at worst case)
TIE_SEAT = -SPL - TIE_UH; TIE_Y0 = TIE_SEAT - TIE_REC                                  # head seat plane y -1.5; R boss outer face y -3.7
TIE_NY = (SPL + TIE_LAND, SPL + TIE_LAND + TIE_NT)                                     # nut y 1.5 .. 5.5
TIE_TIP = TIE_SEAT + TIE_L                                                             # nominal tip y 6.5
TIE_HOLE = TIE_TIP + SCR_TOL + SEAT_TOL + 2 * CLAMP_TOL + 0.3                          # blind hole end y 7.69: 0.3 past the longest tip with the halves 0.4 closer
TIE_Y1 = TIE_HOLE + 1.0                                                                # saddle end y 8.69 (end wall 1.0)
TIE_ZT = TIE_Z + NCR; HOODG, HOODT = 0.4, 1.6                                          # L block top = nut top corner + 0.1; hood 0.4 above it, 1.6 thick (R1.5 on its end edge)
TIE_ZH = TIE_ZT + HOODG + HOODT
def saddle():
    x0, x1, zb = XS0, XS0 + 2 * BW, ZAT - 4.0
    p1 = ybox(x0, x1, zb, TIE_ZH, TIE_Y0, TIE_Y1); p1 = tryf(lambda: p1.edges('|Z').edges('>Y').fillet(2.0), 'saddle +y corners R2', p1)
    p2 = ybox(x0, x1, zb, TIE_ZH, TIE_Y0 - 1.0, TIE_Y1 + 1.0)
    p2a = tryf(lambda: p2.edges(BS((x0 - 0.1, -50, TIE_ZH - 0.1), (x0 + 0.1, 50, TIE_ZH + 0.1))).fillet(1.5), 'saddle -x top edge R1.5', p2)
    p2b = tryf(lambda: p2a.edges(BS((x1 - 0.1, -50, TIE_ZH - 0.1), (x1 + 0.1, 50, TIE_ZH + 0.1))).chamfer(TIE_CH), 'saddle +x chamfer', p2a)
    p3 = ybox(x0 - 1.0, x1 + 1.0, zb, TIE_ZH, TIE_Y0, TIE_Y1)
    p3a = tryf(lambda: p3.edges(BS((x0 - 2, TIE_Y1 - 0.1, TIE_ZH - 0.1), (x1 + 2, TIE_Y1 + 0.1, TIE_ZH + 0.1))).fillet(1.5), 'saddle +y top edge R1.5', p3)
    p3b = tryf(lambda: p3a.edges(BS((x0 - 2, TIE_Y0 - 0.1, TIE_ZH - 0.1), (x1 + 2, TIE_Y0 + 0.1, TIE_ZH + 0.1))).fillet(1.0), 'saddle -y top edge R1.0', p3a)
    return p1.intersect(p2b).intersect(p3b)
_sd = saddle().cut(h_i)                                                                 # the part inside the cavity removed: the saddle stands on the vault skin
_xa, _xb = XS0 - 1.0, XS0 + 2 * BW + 1.0
_tl = _sd.intersect(ybox(_xa, _xb, ZAT - 5.0, TIE_ZT, SPL, TIE_Y1 + 1.0))               # L block
_tl = _tl.cut(ybox(TIE_X - 5.7 / 2, TIE_X + 5.7 / 2, TIE_Z - NCR, TIE_ZT + 5.0, TIE_NY[0], TIE_NY[1] + TIE_SLIP))          # nut slot, open to the top
_tl = _tl.cut(ycyl(TIE_X, TIE_Z, 1.7, SPL - 1.0, TIE_HOLE))                            # d3.4 through the land, blind past the nut
CRIBS = []                                                                             # rev 17: the crush ribs as boxes (0.25 added all round): the STL wall probe (export65.py) reads them 0.6 wide; they are not walls
for _sg in (1, -1):                                                                    # crush ribs on the slot sides, along the insertion direction (z), at the nut's mid length
    _x = (TIE_X + 5.7 / 2 - CRUSH, TIE_X + 5.7 / 2 + 0.3) if _sg > 0 else (TIE_X - 5.7 / 2 - 0.3, TIE_X - 5.7 / 2 + CRUSH)
    CRIBS.append([round(v_, 3) for v_ in (_x[0] - 0.25, _x[1] + 0.25, (TIE_NY[0] + TIE_NY[1] - CRW) / 2 - 0.25, (TIE_NY[0] + TIE_NY[1] + CRW) / 2 + 0.25, TIE_Z - 1.75, TIE_Z + 1.75)])
    _tl = _tl.union(ybox(_x[0], _x[1], TIE_Z - 1.5, TIE_Z + 1.5, (TIE_NY[0] + TIE_NY[1] - CRW) / 2, (TIE_NY[0] + TIE_NY[1] + CRW) / 2))
_tr = _sd.intersect(ybox(_xa, _xb, ZAT - 5.0, TIE_ZH + 1.0, TIE_Y0 - 1.0, -SPL)).union(_sd.intersect(ybox(XS0 + 0.3, _xb, TIE_ZT + HOODG, TIE_ZH + 1.0, -SPL - 0.1, TIE_Y1 + 1.0)))   # R boss + hood
_tr = _tr.cut(ycyl(TIE_X, TIE_Z, 1.7, TIE_Y0 - 1.0, 1.0)).cut(ycyl(TIE_X, TIE_Z, 3.3, TIE_Y0 - 1.0, TIE_SEAT))            # d3.4 through, d6.6 recess for the button head
FAIR = ROOF and os.environ.get('FAIR', '1') != '0'; FAIRD = dict(built=False)          # rev 14 (Y4): front fairing from the tower's front top edge down to the vault crown, over the saddle
if FAIR:
    try:
        _fx0, _fx1 = RF_X1 - 0.4, 672.0; _fs = (RF_Z1 - (ZAT + T)) / (_fx1 - _fx0); _fv = T * math.sqrt(1.0 + _fs ** 2)
        def _fz(x): return RF_Z1 - _fs * (x - _fx0)
        _fo = cq.Workplane('XZ').polyline([(_fx0, Z6 + 8.0), (_fx0, RF_Z1), (_fx1, ZAT + T), (_fx1, Z6 + 8.0)]).close().extrude(-2 * RF_W1).translate((0, -RF_W1, 0))
        _fi = cq.Workplane('XZ').polyline([(_fx0 - 1.0, Z6), (_fx0 - 1.0, _fz(_fx0 - 1.0) - _fv), (_fx1 - T, _fz(_fx1 - T) - _fv), (_fx1 - T, Z6)]).close().extrude(-2 * (RF_W1 - T)).translate((0, -(RF_W1 - T), 0))
        _fa = _fo.cut(_fi).cut(xcyl(0, Z6, HW2 - T / 2, _fx0 - 2.0, _fx1 + 2.0)).cut(ycyl(TIE_X, TIE_Z, 3.7, -RF_W1 - 1.0, -RF_W1 + T + 1.0))      # shell 0.8; nothing inside the vault; d7.4 hole for the tie driver
        _fL = _fa.intersect(ybox(500, 700, 200, 400, SPL, 100)); _fR = _fa.intersect(ybox(500, 700, 200, 400, -100, -SPL))
        if not (_fL.val().isValid() and _fR.val().isValid()): raise ValueError('fairing half not valid')
        cv5_L = cv5_L.union(_fL); cv5_R = cv5_R.union(_fR)
        FAIRD = dict(built=True, x=[round(_fx0, 2), _fx1], half_width=RF_W1, top_z=[round(RF_Z1, 2), round(ZAT + T, 2)], slope_deg=round(math.degrees(math.atan(_fs)), 1), driver_hole='d7.4 in the -y wall on the tie axis',
                     room_over_the_saddle=round(_fz(XS0 + 2 * BW + 1.0) - _fv - (TIE_ZH + 1.0), 2), tab_limit_at_start=round(tab_y(_fx0), 2))
    except Exception as e: NOTES.append('front fairing not built (%s)' % str(e)[:80]); print('  NOTE', NOTES[-1], flush=True)
cv5_L = cv5_L.union(_tl); cv5_R = cv5_R.union(_tr)
_tp = [round(TIE_TIP - SCR_TOL - SEAT_TOL - TIE_NY[1], 2), round(TIE_TIP - TIE_NY[1], 2), round(TIE_TIP + SCR_TOL + SEAT_TOL - TIE_NY[1], 2)]
TIE = dict(axis_xz=[round(TIE_X, 2), round(TIE_Z, 2)], screw='ISO 7380 M3 x %g, along +y from the -y side' % TIE_L, head_seat_y=TIE_SEAT, recess=TIE_REC, boss_outer_face_y=TIE_Y0, under_head=TIE_UH, land=TIE_LAND,
           nut='M3 nyloc (DIN 985, 5.5 AF x 4.0), collar away from the screw head (towards +y)', nut_y=list(TIE_NY), slot='5.7 wide (x) x %.2f (y), open to +z, floor z %.2f = 0.4 above the vault crown; 2 crush ribs %.2f' % (TIE_NT + TIE_SLIP, TIE_Z - NCR, CRUSH),
           tip_y_nominal=TIE_TIP, thread_past_nut=_tp, thread_past_nut_with_clamp_gap_tol=[round(_tp[0] - 2 * CLAMP_TOL, 2), _tp[1], round(_tp[2] + 2 * CLAMP_TOL, 2)], blind_hole_end_y=round(TIE_HOLE, 2),
           saddle=[round(v, 2) for v in (XS0, XS0 + 2 * BW, TIE_Y0, TIE_Y1, ZAT, TIE_ZH)], saddle_edges='+y corners R2, -x top R1.5, +x top 45 deg x %.1f, +y top R1.5, -y top R1.0, -y corners sharp (recess)' % TIE_CH,
           faces_y=[-SPL, SPL], walls=dict(recess_x=round(BW - 3.3, 2), recess_top_at_face=round(TIE_ZH - 1.0 - (TIE_Z + 3.3), 2), slot_x=round(BW - 5.7 / 2, 2), end=1.0, land=TIE_LAND, under_head=TIE_UH),
           hood=dict(y_to=round(TIE_Y1, 2), gap_over_L_block=HOODG, thick=HOODT, note='CV5_R owns it: once the halves are closed the nut can rise %.1f at most' % (HOODG + 0.1)),
           clamp_pads=dict(x=[round(v, 2) for v in PADX], z=[round(v, 2) for v in PADZ], face_y=A['b5_hw'] + PADC, clearance_to_flange_edge=PADC), clamp=CLAMP, keys=KEYS)
# floor laps: an L tongue reaches over the R floor (0.2 above it) and carries a nut block; M3 from below through the R floor (pad d8, d3.4) into a captive M3 hex nut.
# Run 1: the tongue started at y 0, 0.2 above the floor, so it touched nothing of L (2 stray solids). It starts 5 mm inside L with a foot fused into the L floor.
# 12-15 (LESSONS F5, user: no thread in the print, no inserts): the d2.5 pilot is gone. The nut (5.5 AF) lies on the tongue (1.6 land: the screw pulls it down onto the land,
# which closes on the R floor) in a slot 5.7 wide with its flats along y, slid in from -y (the open side of the L half) before the halves close; a roof over the slot keeps it
# down while the screw starts, and a fence on the R floor stands 0.4 in front of the slot mouth once the halves are closed. Nyloc (4.0) where the block is high enough, else plain (2.4).
# Screw axis y: front -4.6, rear -8.6 (were both -6.5 with round bosses; the rear had to leave the head at (X5 - 13.5, 0), see below).
REARDROP = os.environ.get('REARDROP', '1') != '0'; FRONTLAND = os.environ.get('FRONTLAND', '1') != '0'; LAPREL = os.environ.get('LAPRELIEF', '1') != '0'   # rev 17 switches (0 = rev 16a)
# rev 17 (Astra 5): REARDROP: pocket 0.55 (was 0.3) and pad 0.65 under the floor (was 0.4): the rear nut stack and its screw sit 0.25 lower, seat 0.9 / gap 0.2 / land 1.0 as before.
#   FRONTLAND: the front tongue is not trimmed to 0.35 over the flat R floor: it runs 0.2 over it (land 1.0, was 0.85); seat, nut and screw unchanged.
# rev 17 (Astra 6): LAPREL: the rear block's rear -y corner is cut back to LAPREL_R about the yaw axis from 0.4 under the pocket cutter top upward. The R half's lip above that
#   top starts at r (RCUP - RB5) + sqrt((RB5 - T)^2 - (RB5 - 3.0)^2) = 28.631; the block corner stood at r 28.657. 0.29 keeps the slot side wall 0.848 at the mouth.
LAPREL_GAP = 0.29; LAPREL_R = (RCUP - RB5) + math.sqrt((RB5 - T) ** 2 - (RB5 - 3.0) ** 2) - LAPREL_GAP
NAF, NSL, NLAND = 5.7, 0.25, 1.6; NLANDS = (1.0, 1.0); NDROP = (0.55 if REARDROP else 0.3, 0.0); NCLG = 0.2; PADTS = (0.65 if REARDROP else 0.4, 0.4); NOCLIP = (True, FRONTLAND)   # rev 16 (A2): rear land 1.0 in a 0.3 pocket of the R floor, 0.2 over the pocket floor;   # rev 14 (Y5): land per lap, rear / front (1.6 left the screws 0.11 / 0.51 past the nuts at worst case)
#                                                     # slot width (5.5 AF + 0.2), height slip over the nut, land under the nut (= the tongue)
PADT = 0.4                                                                            # d8 pad under the R floor (was 0.8): with 0.8 the rear M3 x 6 ends only 0.2 past its nut and an M3 x 8 would reach the B5 disc
# NCR (nut half corner-to-corner 3.18 + 0.1: slot end behind the axis) and LBW (lap block half-width, 1.2 walls beside the slot) are set above with the top tie (same values as rev 3 / 4)
FENG = 0.4 + APPR_MAX                                                                  # rev 5: fence 0.9 in front of the slot mouth (was 0.4): the halves can come 0.5 closer than nominal before the pads bear
RSLOT = APPR_MAX                                                                       # rev 5: the R floor holes are slots d3.4 x +-0.5 along y: the nut sits in CV5_L, and the halves' y position follows the flange
# the B5-to-J5 screws (arm fset 'B5j5' = h_B5j5): 6 x M3 ISO 7380 from below on PCD 27 about J5, heads (HD['M3']: d5.7 x 1.65) under the B5 plate. Run 5: the rear block at
# y -4.6 stood in the head at (X5 - 13.5, 0). Everything of a lap higher than 1.5 under the head bottoms now keeps HEADC from every head in plan.
J5O_ = [(float(x), float(y)) for x, y in g['J5O']] if 'J5O' in g else [(X5 + 13.5 * math.cos(math.radians(60 * k)), 13.5 * math.sin(math.radians(60 * k))) for k in range(6)]
HD_D, HD_H = (g['HD']['M3'][0], g['HD']['M3'][1]) if 'HD' in g else (5.7, 1.65)
ZHB = A['z_b5'] - HD_H; HEADC = 1.5                                                    # head bottoms; design gap to the heads (check needs 1.2)
def head_gap(x0, x1, y0, y1): return round(min(math.hypot(max(x0 - hx, 0.0, hx - x1), max(y0 - hy, 0.0, hy - y1)) for hx, hy in J5O_) - HD_D / 2, 2)   # plan gap of a box to the nearest head
LAP = ((X5 - 21.7, A['z_b5'] - 1.25, -8.6), (XR6 + 24.75, ZF + T + 6.9, -4.6))        # x, block top, screw axis y (rear: 1.25 under the B5 disc, y -8.6; rev 4 (D): x X5 - 21.7 (was - 19.5) so that
                                                                                      # the block passes 1.3 beside the B5j5 head at (X5 - 13.5, 0) when CV5_L slides off along +y; front: under the J6 can)
_clip = h_i.translate((0, 0, 0.35))                                                   # rev 4 (E): the laps stay 0.35 (was 0.15) above the R half's inner floor / bottom radius (flat floor: 0.2)
NUTS = []; NUTB = {}; SCREWS = {}
for (xk, zt, yk), NLAND, ND, PADT, NOC in zip(LAP, NLANDS, NDROP, PADTS, NOCLIP):
    z0 = ZF + T + 0.2 - ND; zn = z0 + NLAND; room = zt - zn; nyl = room >= 4.0 + NSL + 0.6; nt = 4.0 if nyl else 2.4; roof = room - nt - NSL
    ym, ye = yk - NCR - 0.7, min(yk + NCR + 1.2, 0.0)                                                # slot mouth y (the nut lies 0.7 inside it); +y end of the full-height block (1.2 wall behind the nut)
    seat = ZF - PADT; fit = [L_ for L_ in (6, 8, 10, 12) if zn + nt + 1.0 + SCR_TOL + SEAT_TOL - 1e-6 <= seat + L_ <= zt]            # head seat = pad underside; tip at least 0.5 through the nut and not above the block top
    sl = fit[0] if fit else max([L_ for L_ in (6, 8, 10, 12) if seat + L_ <= zt] or [6]); thru = round(seat + sl - (zn + nt), 2)
    hg = head_gap(xk - LBW, xk + LBW, ym, ye) if zt > ZHB - HEADC else 99.0                              # the full-height block against the B5j5 heads
    zw = zt if (ye >= 0.0 or head_gap(xk - LBW, xk + LBW, ye, 0.0) >= HEADC) else max(zn, min(zt, ZHB - HEADC))   # web from the block to the L half (y ye .. 0): full height only where no head is over it
    NUTS.append(dict(x=round(xk, 2), y=yk, nut='M3 nyloc (DIN 985, 5.5 AF x 4.0)' if nyl else 'M3 plain hex (ISO 4032, 5.5 AF x 2.4): no room for a nyloc', nut_z=[round(zn, 2), round(zn + nt, 2)],
                     block_height=round(zt - z0, 2), block_y=[round(ym, 2), round(ye, 2)], web_to_L_top_z=round(zw, 2), slot=f'{NAF} wide x {nt + NSL:.2f} high, open to -y at y {ym:.2f}', roof=round(roof, 2),
                     land=NLAND, land_left_by_the_clip=round(NLAND if NOC else NLAND - 0.15, 2), gap_tongue_to_R_floor=NCLG if NOC else 0.35, R_floor_pocket=ND, seat_under_head=round(T - ND + PADT, 2), slot_side_wall=round(LBW - NAF / 2, 2), pad_under_floor=PADT, crush_ribs='2 x %.2f on the slot sides' % CRUSH, R_floor_hole='d3.4 slot +-%.1f along y' % RSLOT, fence_gap=FENG, screw=f'ISO 7380 M3 x {sl}', thread_through_nut=thru, plan_gap_to_B5j5_heads=hg, head_bottom_z=round(ZHB, 2),
                     ok=bool(roof >= 0.55 and thru >= 1.0 + SCR_TOL + SEAT_TOL - 1e-6 and hg >= 1.2)))
    if roof < 0.55 or thru < 1.0 + SCR_TOL + SEAT_TOL - 1e-6 or hg < 1.2: NOTES.append(f'CV5 lap nut at x {xk:.1f}: roof {roof:.2f} (want 0.6), M3 x {sl} ends {thru} past the nut (want 1.49 = 1.0 at worst case), block to the B5j5 heads {hg} (need 1.2)'); print('  WARNING', NOTES[-1], flush=True)
    lap = ybox(xk - LBW, xk + LBW, z0, zn, ym, 5.0).union(ybox(xk - LBW, xk + LBW, z0, zt, ym, ye))                        # tongue (land) + nut block
    if ye < 0.0 and zw > zn: lap = lap.union(ybox(xk - LBW, xk + LBW, z0, zw, ye - 0.1, 0.0))                            # web
    lap = lap.intersect(_clip.union(ybox(xk - LBW - 0.01, xk + LBW + 0.01, z0 - 0.01, (zt + 1.0) if ND else (z0 + 0.5), ym - 0.01, -SPL)) if NOC else _clip)   # rev 16 (A2): no clip trim over the pocket; rev 17: nor under the front lap (flat floor, 0.2 over it; its lowest 0.5 only)
    if ND and LAPREL:                                                                                                    # rev 17 (Astra 6): corner relief, see LAPREL_R
        lap = lap.intersect(zcyl(X5, 0.0, LAPREL_R, z0 - 1.0, zt + 2.0).union(ybox(xk - LBW - 0.01, xk + LBW + 0.01, z0 - 0.01, ZF + 3.0 - 0.4, ym - 0.01, 5.1)))
        _xc = X5 - math.sqrt(max(LAPREL_R ** 2 - ym ** 2, 0.0)); NUTS[-1].update(corner_relief=dict(radius_about_the_yaw_axis=round(LAPREL_R, 3), from_z=round(ZF + 2.6, 3), R_lip_from_r=round(LAPREL_R + LAPREL_GAP, 3), gap_to_the_R_lip=LAPREL_GAP,
                                 block_corner_r_before=round(math.hypot(X5 - (xk - LBW), ym), 3)), slot_side_wall_at_the_relieved_mouth_corner=round((xk - NAF / 2) - max(xk - LBW, _xc), 3))
    lap = lap.cut(ybox(xk - NAF / 2, xk + NAF / 2, zn, zn + nt + NSL, ym - 1.0, yk + NCR)).cut(zcyl(xk, yk, 1.7, ZF, zt + 1))   # nut slot from -y; d3.4 through land and roof
    for _sg in (1, -1):                                                                                                 # rev 5 (M3): two crush ribs per slot, along the insertion direction (y), at the nut's mid height
        _x = (xk + NAF / 2 - CRUSH, xk + NAF / 2 + 0.3) if _sg > 0 else (xk - NAF / 2 - 0.3, xk - NAF / 2 + CRUSH)
        lap = lap.union(ybox(_x[0], _x[1], zn + nt / 2 - CRW / 2, zn + nt / 2 + CRW / 2, yk - 1.5, yk + 1.5))
        CRIBS.append([round(v_, 3) for v_ in (_x[0] - 0.25, _x[1] + 0.25, yk - 1.75, yk + 1.75, zn + nt / 2 - CRW / 2 - 0.25, zn + nt / 2 + CRW / 2 + 0.25)])
    cv5_L = cv5_L.union(lap).union(ybox(xk - LBW, xk + LBW, ZF + 0.4, ZF + T + 0.5, SPL, 5.0))   # foot (top + 0.5: the clip starts the tongue 0.35 above the floor); rev 5: from the L skin edge y SPL
    _pad = (ybox(xk - LBW - 1.3, xk + LBW + 1.3, ZF - PADT, ZF + 3.0, ym - 1.8, -SPL) if ND else zcyl(xk, yk, 4.0, ZF - PADT, ZF + 3.0)).cut(h_i)        # rev 16 (A2): rear = a rectangular pad under the whole pocket
    cv5_R = cv5_R.union(_pad)
    if ND: cv5_R = cv5_R.cut(ybox(xk - LBW - 0.3, xk + LBW + 0.3, ZF + T - ND, ZF + 3.0, ym - 0.8, 0.1))                                                # the pocket: flat floor ZF + T - ND, 0.3 beside the tongue, open to the seam
    cv5_R = cv5_R.cut(zcyl(xk, yk - RSLOT, 1.7, ZF - 2, ZF + T + 0.1)).cut(zcyl(xk, yk + RSLOT, 1.7, ZF - 2, ZF + T + 0.1)).cut(ybox(xk - 1.7, xk + 1.7, ZF - 2, ZF + T + 0.1, yk - RSLOT, yk + RSLOT))   # rev 4 (D): the pad follows the skin up the bottom radius (column cut by the inner form; was a 0.9 disc)
    cv5_R = cv5_R.union(ybox(xk - 2.5, xk + 2.5, ZF + T - 0.1, zn + nt, ym - FENG - 1.2, ym - FENG).intersect(h_o))            # fence on the R floor in front of the slot mouth: the nut cannot leave once the halves are closed (rev 4 (D): clipped to the outer form)
    _nm = 'lap_rear' if xk < X5 else 'lap_front'
    NUTB[_nm] = dict(solid=hexz(xk, yk, 5.5, zn + 0.02, zn + nt).val(), half='CV5_L', exit=(0.0, -1.0, 0.0), exit_len=round(yk + NCR - ym + FENG + 0.6, 2), kind='nyloc' if nyl else 'plain')
    SCREWS[_nm] = dict(half='CV5_R', std='ISO 7380 M3 x %d' % sl, L=float(sl), seat=(xk, yk, ZF - PADT), dir=(0.0, 0.0, 1.0), nut=(zn - (ZF - PADT), zn + nt - (ZF - PADT)), nut_half='CV5_L',
                       recess=None, note='head proud under the floor pad by design (pad %.1f under the floor): it is in the neighbour sweeps and the cable check' % PADT)
NUTB['tie'] = dict(solid=hexy(TIE_X, TIE_Z, 5.5, TIE_NY[0] + 0.02, TIE_NY[1]).val(), half='CV5_L', exit=(0.0, 0.0, 1.0), exit_len=round(2 * NCR + 1.0, 2), kind='nyloc')
SCREWS['tie'] = dict(half='CV5_R', std='ISO 7380 M3 x %g' % TIE_L, L=TIE_L, seat=(TIE_X, TIE_SEAT, TIE_Z), dir=(0.0, 1.0, 0.0), nut=(TIE_NY[0] - TIE_SEAT, TIE_NY[1] - TIE_SEAT), nut_half='CV5_L',
                     recess=TIE_REC, gap_var=2 * CLAMP_TOL, note='head in the d6.6 recess of the R boss; nut position +-%.1f with the clamp gap' % (2 * CLAMP_TOL))
TWL = {}                                                                              # rev 16 (K-TWOLINE1): every wall / land / seat at a screw or nut that this script sets, nominal mm
for n_ in NUTS:
    _k = 'head lap x %.1f' % n_['x']; TWL[_k + ' land under the nut'] = n_['land_left_by_the_clip']; TWL[_k + ' seat under the screw head (R floor + pad)'] = n_['seat_under_head']
    TWL[_k + ' roof over the nut'] = n_['roof']; TWL[_k + ' wall beside the nut slot'] = n_['slot_side_wall']
    if 'slot_side_wall_at_the_relieved_mouth_corner' in n_: TWL[_k + ' wall beside the nut slot at the relieved mouth corner (no nut contact there)'] = n_['slot_side_wall_at_the_relieved_mouth_corner']
TWL['head top tie: under the screw head'] = TIE_UH; TWL['head top tie: land under the nut'] = TIE_LAND
if 'TP' in globals(): TWL['fork-leg plates: seat under the four screw heads'] = round(float(globals()['TP']), 2)
if 'BOSS_R' in globals() and B_POD: TWL['fork-leg plates: ring round the head recess (boss r %g - recess r %g)' % (BOSS_R, REC_R4)] = round(BOSS_R - REC_R4, 2)      # rev 17 (Astra 1): the wall rev 16a did not count (0.70)
TWL_OK = all(v_ >= 0.84 - 1e-9 for v_ in TWL.values())
print('TWOLINE (need 0.84 = two 0.42 lines; nominal values of this script, the mesh is not measured):', TWL, '| below 0.84:', {k_: v_ for k_, v_ in TWL.items() if v_ < 0.84 - 1e-9}, '| ok', TWL_OK, flush=True)
cv5_L = cv5_L.clean(); cv5_R = cv5_R.clean(); log('CV5 halves valid', cv5_L.val().isValid(), cv5_R.val().isValid(), 'lap nuts', NUTS, 'top tie', TIE)
# rev 17 (K-PROBEDEPTH1, as soap_upperarm.py rev 12): the wall round every recessed screw seat, probed on the BUILT solids: 72 directions, every 0.25 of depth from 0.1 above
# the seat until the recess has left the solid; a ray with plastic 0.05 outside the recess edge must stay in plastic to 0.835. Lap lands / seats: thickness along z at 12 points.
PROBE = os.environ.get('PROBE', '1') != '0' and not SWEEPS and not RENDER_ONLY
TW_NEED = 0.84; PR_DR = (0.05, 0.25, 0.45, 0.65, TW_NEED - 0.005); PR_NDIR = 72; PR_DY = 0.25
def seat_probe(sol, c, u, r0, dmax=6.0):
    c = np.array(c, float); u = np.array(u, float); e1 = np.cross(u, (0.0, 0.0, 1.0))
    if np.linalg.norm(e1) < 0.5: e1 = np.cross(u, (1.0, 0.0, 0.0))
    e1 = e1 / np.linalg.norm(e1); e2 = np.cross(u, e1)
    def ins(r_, dep, th):
        p_ = c + u * dep + (e1 * math.cos(th) + e2 * math.sin(th)) * r_; return bool(sol.isInside(cq.Vector(float(p_[0]), float(p_[1]), float(p_[2])), 1e-5))
    walls = 0; opens = 0; thin = []; none = 0; dep = 0.1; dtop = 0.0
    while dep <= dmax and none < 2:
        nw = 0
        for i_ in range(PR_NDIR):
            th = 2 * math.pi * i_ / PR_NDIR
            if not ins(r0 + PR_DR[0], dep, th): opens += 1; continue
            nw += 1; bad = next((d_ for d_ in PR_DR[1:] if not ins(r0 + d_, dep, th)), None)
            if bad is not None: thin.append((bad, round(dep, 2), i_))
        walls += nw
        if nw: dtop = dep; none = 0
        else: none += 1
        dep += PR_DY
    e = dict(recess_r=r0, rays_with_wall=walls, rays_open=opens, wall_depth_to=round(dtop, 2), rays_under_need=len(thin), need=TW_NEED)
    if thin:
        bad, dep_, i_ = min(thin); th = 2 * math.pi * i_ / PR_NDIR; lo = max(d_ for d_ in PR_DR if d_ < bad); hi = bad
        for _ in range(8):
            mid = (lo + hi) / 2.0
            if ins(r0 + mid, dep_, th): lo = mid
            else: hi = mid
        e['min_wall'] = round(lo, 3); e['min_at'] = dict(depth_above_seat=dep_, direction_deg=round(360.0 * i_ / PR_NDIR)); e['thin_depth_range'] = [min(t_[1] for t_ in thin), max(t_[1] for t_ in thin)]
    else: e['min_wall'] = '>= %.3f on every ray with a wall' % PR_DR[-1]
    e['ok'] = bool(walls > 0 and not thin); return e
def z_thick(sol, x_, y_, z_, sg_, zmax=3.0, st=0.02):
    """plastic along z from the face at z_ (start 0.01 inside), direction sg_; counted in 0.02 steps, so it reads up to 0.02 low"""
    n_ = 0
    while n_ * st < zmax and sol.isInside(cq.Vector(float(x_), float(y_), float(z_ + sg_ * (0.01 + n_ * st))), 1e-5): n_ += 1
    return round(n_ * st, 2)
RINGP = {}; EXFB0 = []
if PROBE:
    _pj = []
    if B_POD: _pj += [('fork-leg seat ' + k_, (pl_o if v_['cover'] == 'CV4_out' else pl_i).val(), v_['seat'], tuple(-c_ for c_ in v_['dir']), REC_R4) for k_, v_ in PSCR.items()]
    _pj += [('head top tie seat', cv5_R.val(), (TIE_X, TIE_SEAT, TIE_Z), (0.0, -1.0, 0.0), 3.3)]
    for _k, _s, _c, _u, _r in _pj:
        try: RINGP[_k] = seat_probe(_s, _c, _u, _r)
        except Exception as e: RINGP[_k] = dict(ok=False, error='failed: %s' % str(e)[:60]); EXFB0.append('seat wall probe ' + _k)
        print('  TWOLINE probe', _k, RINGP[_k], flush=True)
    for n_, (_nm, sc_) in zip(NUTS, [(k_, v_) for k_, v_ in SCREWS.items() if k_.startswith('lap_')]):
        try:
            xk_, yk_, zs_ = sc_['seat']; zn_ = n_['nut_z'][0]; _an = [2 * math.pi * i_ / 12 for i_ in range(12)]
            ld_ = [z_thick(cv5_L.val(), xk_ + 2.3 * math.cos(a_), yk_ + 2.3 * math.sin(a_), ZF + T + 0.2 - n_['R_floor_pocket'] + n_['land'], -1) for a_ in _an]      # from the nut seat down, r 2.3 (inside the 5.5 AF hexagon, outside the d3.4 hole)
            st_ = [z_thick(cv5_R.val(), xk_ + 2.5 * math.cos(a_), yk_ + 2.5 * math.sin(a_), zs_, +1) for a_ in _an]                                                 # from the head seat up, r 2.5 (under the d5.7 head, outside the slotted hole)
            RINGP['%s land under the nut (z, 12 points)' % _nm] = dict(min_wall=min(ld_), max=max(ld_), nominal=n_['land_left_by_the_clip'], need=TW_NEED, ok=bool(min(ld_) >= TW_NEED - 1e-9))
            RINGP['%s seat under the screw head (z, 12 points)' % _nm] = dict(min_wall=min(st_), max=max(st_), nominal=n_['seat_under_head'], need=TW_NEED, ok=bool(min(st_) >= TW_NEED - 1e-9))
        except Exception as e: RINGP['%s land / seat' % _nm] = dict(ok=False, error='failed: %s' % str(e)[:60]); EXFB0.append('lap z probe ' + _nm)
    for k_, v_ in RINGP.items():
        if ' (z, ' in k_ or 'land / seat' in k_: print('  TWOLINE probe', k_, v_, flush=True)
RING_OK = bool(RINGP) and all(v_.get('ok') for v_ in RINGP.values())
print('TWOLINE probe on the built solids (rev 17; %d directions, every %.2f of depth, wall >= %.3f; lap lands / seats along z in 0.02 steps): ran %s | min wall per seat' % (PR_NDIR, PR_DY, PR_DR[-1], PROBE), {k_: v_.get('min_wall', v_.get('error')) for k_, v_ in RINGP.items()}, '| ok', RING_OK if PROBE else 'not evaluated here (part C runs it)', flush=True)

def gate_units(kind, gates, notev):
    """rev 17 (Astra 9): what THIS job was assigned and what it evaluated, for agg17.py. One GATES line per job."""
    ev_ = sorted(k_ for k_, v_ in gates.items() if isinstance(v_, bool) and k_ not in notev)
    RES['gate_units'] = dict(rev=17, kind=kind, part=SWEEPS or ('C' if OWNONLY else 'FULL'), spec=SWSPEC, assigned_units=[u_[0] + ('@' + '+'.join(u_[1]) if u_[1] else '') + ('#%d/%d' % u_[2] if u_[2] else '') for u_ in MYUNITS],
                             units_hit=sorted(UNITHIT), cables_in_this_part=bool(CABPART and not OWNONLY), gates_evaluated=ev_, gates_not_evaluated_here=sorted(notev), gates_false=sorted(k_ for k_ in ev_ if not gates[k_] and k_ not in INFO_GATES), information_only={k_: gates.get(k_) for k_ in INFO_GATES if k_ in gates}, declared_exceptions=DEX)
    print('GATES part %s | assigned units %s | units that ran %s | evaluated %d | NOT evaluated here %d: %s | False: %s' % (RES['gate_units']['part'], RES['gate_units']['assigned_units'], RES['gate_units']['units_hit'], len(ev_), len(notev), sorted(notev), RES['gate_units']['gates_false']), flush=True)
def dump(): json.dump(RES, open(os.path.join(OUT, 'soap_wrist.json'), 'w'), indent=1, default=str)
PARTS = {}
if B_OUT: PARTS.update(CV4_out=(cv4_out, 4), CV4_kt=(cv4_kt, 4), CV4_kb=(cv4_kb, 4))
if B_CV4: PARTS.update(CV4_in=(cv4_in, 4))
PARTS.update(CV5_L=(cv5_L, 5), CV5_R=(cv5_R, 5))
if B_PL: PARTS.update(CV4_out=(pl_o, 4), CV4_in=(pl_i, 4))
if HOOD: PARTS.update(CV4_top=(hood, 4))
if B_PL: pass   # after the head: the exact-overlap time limit takes the head pairs first
RHO = dict(PETG=1.27e-3, TPU=1.21e-3, TPU_foamed=0.75e-3)
RES = dict(arm=MD5, script_md5=SMD5, rev=17, SWEEPS=SWEEPS, sweep_units=SWSPEC, W5=W5ON, outboard_pod_rear_cut_x=XCUT, hood=dict(built=False, note='rev 14: no CV4_top part; the fork roof is part of the two fork-leg covers'), fork_roof=ROOF4D, head_fairing=FAIRD, brims=dict(radius_about_J4=BRIM_R, thick=BRIM_T), roof=ROOFD, wall=T, q_ranges=dict(q4=Q4, q5=Q5, q6=Q6, q4_swept_in_checks=Q4S), fillet_failures=FAILS, notes=NOTES, parts={})
RES['build'] = dict(CV4_LEGACY=B_CV4, CV4_OUT_LEGACY=B_OUT, CV4_PLATES=B_PL, CV4_PODS=B_POD, HUB_OPEN=HUB_OPEN, pod=dict(face_over_leg=PODH, skirt_clear=SK_CL, skirt_t=SK_T, edge_r=POD_R, edges_made=PODR, dome_wall=T, dome=dict(height=DOME_H, top_r=DOME_R1, foot_r=DOME_R0, top_y=round(LEGO + PODH + DOME_H, 2), gripper_plane=A['yg'])), XE_EXT=XE_EXT, legacy_not_built=[n for n, on in (('CV4_out', B_OUT), ('CV4_kt', B_OUT), ('CV4_kb', B_OUT), ('CV4_in', B_CV4), ('KP_J5_ext', B_CV4)) if not on])
RES['tap_requests'] = [dict(id=t_['id'], part=t_['part'], hand='both (right arm: mirror y)', xyz=[round(v_, 2) for v_ in t_['p']], face_normal=list(t_['n']), hole='M3 tap', screw='ISO 7380 M3 x %g' % PL_M3L, cover=t_['cover'], used_in_rev6=t_['used']) for t_ in TAPS]
RES['arm_numbers'] = dict(values=A, source=A_SRC, not_derived=A_ERR, gripper=GRIP_NOTE)
RES['design'] = dict(CV4_CLOSED=CLOSED, outboard_dish_face_y=round(FO, 3), outboard_head_openings=HEAD_PORTS, inboard_dish_face_y=round(FI, 3), ss4_opening=SS4_PORT, ss4_dome_y=None if SS4_PORT else round(DY, 3),
                     lip_end_out=round(LO, 3), lip_end_in=round(LI, 3), lip_end_in_low_ear=LI0, floor_z=round(ZF, 3), cup_top_z=round(ZC, 3), cup_r=round(RCUP, 3), arch_r=round(HW2, 3),
                     front_x=round(XE, 3), half_width=round(HW1, 3), vault_from_x=round(XT0, 3), top_slot=dict(x=[round(XT0, 3), round(XSF, 3)], half_width=SLOT_HW, front_corner_r=SLOT_R, gap_to_keeper_front=KCL,
                                                                                                      gap_to_keeper_sides=round(SLOT_HW - A['k6t_hw'], 3)), step_corner_r=STEP_R, vents='none (rev 5)', turret='none (rev 5)',
                     tab_limit=TABD, tab_limit_from_z=round(NZ0, 3), cv5_lap_nuts=NUTS, cv5_top_tie=TIE, lap_clip_above_R_floor=0.35, split=CLAMP, keys_on_B5=KEYS)
for nm, (s_, li) in PARTS.items():
    v = s_.val(); v.exportStep(os.path.join(OUT, nm + '.step')); bb = v.BoundingBox(); ns = one_solid(nm, s_)
    RES['parts'][nm] = dict(link=li, vol_cm3=round(v.Volume() / 1000, 2), solids=ns, valid=bool(v.isValid()), g={k: round(v.Volume() * r, 1) for k, r in RHO.items()},
                            bbox=[round(x, 1) for x in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
    print(nm, RES['parts'][nm], flush=True)
    print('SOLID %s vol %.1f bbox %s valid %s solids %d' % (nm, v.Volume(), ' '.join('%.2f' % x for x in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)), bool(v.isValid()), ns), flush=True)
    try:                                                                     # rev 14 (K-KERNELVOL1): max tolerance of the solid + fine-mesh volume (the volume of record when the tolerance is loose)
        from OCP.BRep import BRep_Tool as _BT
        _tol = max([_BT.Tolerance_s(x_.wrapped) for x_ in v.Vertices()] + [_BT.Tolerance_s(x_.wrapped) for x_ in v.Edges()] + [_BT.Tolerance_s(x_.wrapped) for x_ in v.Faces()])
        _vs, _ts = v.tessellate(0.005, 0.05); _va = np.array([(p_.x, p_.y, p_.z) for p_ in _vs], float); _ta = np.array(_ts, int)
        _mv = float(np.einsum('ij,ij->i', _va[_ta[:, 0]], np.cross(_va[_ta[:, 1]], _va[_ta[:, 2]])).sum() / 6.0)
        RES['parts'][nm].update(tol_max=round(_tol, 6), vol_mesh_mm3=round(_mv, 3), vol_kernel_mm3=round(v.Volume(), 3))
        print('SOLIDTOL %s tol(v,e,f) max %.6f %s | vol mesh %.3f mm3 (0.005 mesh; the volume of record) | vol kernel %.3f' % (nm, _tol, 'LOOSE (> 0.01): kernel volume and bbox not trusted' if _tol > 0.01 else 'ok', _mv, v.Volume()), flush=True)
    except Exception as e: print('SOLIDTOL %s failed: %s' % (nm, str(e)[:100]), flush=True)
if B_CV4: one_solid('KP_J5_ext', kp5_ext); kp5_ext.val().exportStep(os.path.join(OUT, 'CV4_ref_KP_J5_ext.step'))
RES['stray_solids'] = STRAY
RES['screws'] = (['CV4_out (WITHDRAWN, CV4_LEGACY=1): 2 x ISO 7380 M3 x 12 (y, from outside) into CV4_kt / CV4_kb pilots d2.5 (thread in print: not accepted)'] if B_OUT else []) + \
                ([f'CV4_in (WITHDRAWN, CV4_LEGACY=1): 1 x ISO 7380 M3 x {SCREW_IN:.0f} into the KP_J5 extension block pilot d2.5 (thread in print: not accepted)'] if B_CV4 else []) + \
                [f'CV5: 1 x {TIE["screw"]} through the CV5_R saddle boss -> captive {TIE["nut"]} in the CV5_L block under the hood ({TIE["thread_past_nut"][1]} past the nut)'] + \
                [f'CV5: 1 x {n_["screw"]} (z, from below) R floor -> captive {n_["nut"]} in the L lap block at x {n_["x"]} ({n_["thread_through_nut"]} through the nut)' for n_ in NUTS]
RES['screws'] += ['%s: ISO 7380 M3 x %g from outside into NEW tap %s in the %s at %s' % (v_['cover'], PL_M3L, k_, v_['tap']['part'], [round(c_, 2) for c_ in v_['tap']['p']]) for k_, v_ in PSCR.items()]
RES['fastening'] = ('3 screws, all from outside, all into captive steel nuts held in CV5_L (carrier = the other cover half, itself screwed on and wrapped round B5 / J6); no thread in any print, '
                    'no insert, no hole or tap in metal, nothing of the arm mounted on the cover, no keeper changed. Location: clamp pads on the B5 J6-flange side edges (split open 2 x %.1f), fork ribs on the flange faces (x), ledges on the B5 plate top (z down, roll).' % SPL)
RES['open_items'] = ['K-UNMODELLED1, harness owner to confirm: the tie on the KP_J6T tie tongue (slots at y +-4.9, 4.4 .. 7.6 under the tongue top) is modelled here as an ASSUMED strap ring and an '
                     'ASSUMED head box behind the tongue (EXTRA below). Both stand bare in the top slot (front edge x %.2f, half-width %.1f).' % (XSF, SLOT_HW),
                     'Rear floor lap: plain M3 hex nut (ISO 4032, 2.4): no room for a nyloc under the B5 disc (3.3 of 4.85). The tie and the front lap have nylocs. Accept, or main decides on a thin lock nut.',
                     'Cup rear seam (x %.1f, y 0, z %.1f .. %.1f): the two 0.8 skins meet edge to edge with no lap; only the rear floor lap ties them. A lap inside would leave 1.2 to the J5 can exactly '
                     '(2.15 - 0.8 - 0.15): not added. Look at the seam in CV5_home_rear_seam.png / on the first print.' % (X5 - RCUP, ZF, ZC),
                     'Clamp: pads line-to-line with the B5 flange edges, split open %.1f nominal (%.1f .. %.1f over +-%.1f per half and a flange %.1f narrow): learn from print 1 whether the seam gap is acceptable to look at.' % (2 * SPL, 2 * SPL - APPR_MAX, 2 * SPL + 2 * CLAMP_TOL, CLAMP_TOL, B5W_TOL),
                     'Upward (z) the head is not keyed tight: the ledges stop it going down, the rear lap block (1.25 under the B5 disc) limits it going up, the pads hold it by friction. A lip under the B5 plate edge would close it; not asked, not added.',
                     'Crush ribs (0.15 x 2 per nut slot, 0.05 interference per side on a 5.5 AF nut): size is a first guess for PETG; adjust CRUSH after print 1.',
                     'No vents (review): J6 case temperature under the closed vault is not known; look at it on the first build.',
                     'Print orientation not sliced (K-NOSUPPORT1): no orientation is claimed. Intended: plates flat, outer face down (no support); halves as rev 5.',
                     'rev 8 roof: open to the rear (B5 top tab rear face and the assumed tie head show), wedge 4.4 .. 0 open beside each wall, walls carried only by the front wall and lid (20 mm cantilever, 0.8): stiffness is a print-1 question. '
                     'numpy: loop J5u 1.8 INSIDE the lid rear -y corner at q5 +90; plug tail 12.2, USB 6.3. '
                     'Hood CV4_top NOT built: loop J5u lies on the tab top at q5 -90 (see header); only x 578 .. 600, y -8 .. 24 is free of it. A J5u re-route would be needed. rev 14: the roof on the outboard fork-leg cover carries that loop (lift about 3, approved <= 13). '
                     'Pods: hub cap wall 0.8 (go to 1.2 if the real camera-lead routing leaves room). The free-loop row is a CONTACT ALLOWANCE, not a clearance. '
                     'B5 has no tap. J4: the forearm end x 460 .. 553 between the legs stays bare (forearm metal r 44, web sweep r 46).',
                     'rev 6 NOT covered: top slot / KP_J6T keeper (no roof: a hood wider than the slot breaks the B4 tab limit at q5 +-90, and the USB / J5u loops enter there); B4 tab top in front of x 587 and round the riser (rev 14 roof ends 16 from the riser exit); '
                     'B4 web front outside the head (the head sweeps 2.2 from it); rear of the outboard leg disc behind x %.0f (loop J6u 1.6 from the bare leg); the 6 M4 heads (gripper plane); KFL08 + shoulder screw and the inboard leg behind x %.1f; the leg rims.' % (XC0, XCI),
                     'Plates: the taps W1 .. W4 are requests, not yet in arm_v2b / the order STEP; bend distances were taken from arm_v2b (sharp bends), not from the folded STEP. The plate lies over the real bend radius in front of x ~548 (air under it there).',
                     'Plates: CV4 neighbour rows are sampled only (no exact OCC distance at the worst pose as for CV5); plates are 1.2 flat PETG on 2 screws each, no lip: edge lift is a print-1 question.']
RES['open_items'] += [f'CV5 lap nut at x {n_["x"]}: {n_["screw"]} ends only {n_["thread_through_nut"]} past the nut (roof {n_["roof"]}); a longer screw would stand above the block top. '
                      'Change the block height / pad or accept.' for n_ in NUTS if not n_['ok']]
if B_CV4: RES['open_items'].append('CV4_LEGACY=1: the withdrawn cheeks are built with their rev 3a checks only (no screw bodies, no slide-off, no shrink): never a result to act on.')
# ---- keeper changes and what the arm team asked to be checked (the solid checks are added below when the arm is loaded)
POCKET = (556.9, 561.9, -19.4, -17.3, 309.5, 322.9)          # KP_J5's existing B4-bend relief pocket (arm team; arm_v2b.py cuts 556.86..561.89, -19.44..-17.29, 309.5..322.87)
KCH = {}
if B_CV4:
  _eb = kp5_ext.val().BoundingBox()
  KCH['KP_J5'] = dict(
    change=f'arm x {KSX[0]:.2f}..{KSX[1]:.2f}, y {KBY0:.2f}..{KSY1:.2f}, z {ZK0:.2f}..{ZK1:.2f} (laps 4 mm into the T4u plate, {KAIR} above B4) + block x {KBX[0]:.2f}..{KBX[1]:.2f}, '
           f'y {KBY0:.2f}..{KBY1:.2f}, z {ZK0:.2f}..{KBZ1:.2f} over the inboard leg top, not touching it; carried by the plate only (CV4_ref_KP_J5_ext.step)',
    z_source=dict(plate_underside=A['z_t4u0'], plate_top=A['z_t4u1'], plate_edge_y=A['y_t4u'], b4_top=LZ1, source=A_SRC['z_t4u0'], note='KP_J5 and B4 are link 4: not moved by the SH5 shim'),
    ext_bbox=[round(v, 2) for v in (_eb.xmin, _eb.xmax, _eb.ymin, _eb.ymax, _eb.zmin, _eb.zmax)],
    pilot=dict(dia=2.5, axis_point=[round(KIN[0], 2), KBY0, round(KIN[1], 2)], axis_dir=[0, 1, 0], y_from=KBY0, y_to=round(KBY1, 2), depth=round(KBY1 - KBY0, 2), through=True,
               screw=f'M3 x {SCREW_IN:.0f}, head seat y {FI + REC:.2f}, tip y {FI + REC + SCREW_IN:.2f}', engagement=ENG_IN, need=7.5, ok=bool(ENG_IN >= 7.5),
               min_wall=round(min(KIN[0] - KBX[0], KBX[1] - KIN[0], KIN[1] - ZK0, KBZ1 - KIN[1]) - 1.25, 2)),
    relief_pocket=POCKET, gap_to_relief_pocket_bbox=round(max(POCKET[2] - _eb.ymax, _eb.zmin - POCKET[5], 0.0), 2),
    gap_to_forearm_wall_y=round(A['fi0'] - KBY1, 2))
RES['keeper_changes'] = KCH if KCH else 'none (rev 5): no keeper, bracket or screw of the arm is changed by the wrist cover'
dump()
if NOARM: log('done (NOARM)'); sys.exit(3 if STRAY else 0)

# ================================================= checks
dist = g['dist']; AXES = g['AXES']; cylS = g['cyl']; EXFB = []; EPS = 1e-3
OV_MAX = 0.001                                                                # rev 17 (Astra 6): every overlap gate. rev 16a rounded to 3 decimals and accepted up to 0.01 mm3: the 0.021 rear lap sliver
def vol_common(a, b):                                                         # (0.004 mm3 shrunk, 0.001 .. 0.007 in the clamp approach) went through. Volumes are now kept with 6 decimals.
    try: return round(float(a.intersect(b).Volume()), 6)
    except Exception as e: EXFB.append('vol_common'); return 'failed: ' + str(e)[:60]
def fmd5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
def r1(p): return [round(float(c), 1) for c in p]
def r2(p): return [round(float(c), 2) for c in p]
def bbl(b): return [round(v_, 1) for v_ in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
def bbhit(a, b, tol=0.0): return not (a.xmax < b.xmin - tol or b.xmax < a.xmin - tol or a.ymax < b.ymin - tol or b.ymax < a.ymin - tol or a.zmax < b.zmin - tol or b.zmax < a.zmin - tol)
def vadd(p, u, k_): return (p[0] + u[0] * k_, p[1] + u[1] * k_, p[2] + u[2] * k_)
INPUTS = {}; MISSING = []
def opt(name, path):
    """an input STEP with its record (md5, mtime, bbox); missing = listed + inputs_complete False (K-UNGATED1), never silently skipped (as soap_upperarm.py)"""
    if not os.path.exists(path): print('  !! MISSING input (verdict inputs_complete False):', name, path, flush=True); MISSING.append(name); INPUTS[name] = dict(path=path, missing=True); return None
    s_ = cq.importers.importStep(path).val(); INPUTS[name] = dict(path=path, md5=fmd5(path), mtime=time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(path))), bbox=bbl(s_.BoundingBox()))
    print('  input', name, INPUTS[name], flush=True); return s_
# keeper checks on the solids
try:
  if B_CV4:
    k5 = P['KP_J5'][0]; ext = kp5_ext.val(); pk = cq.Solid.makeBox(POCKET[1] - POCKET[0], POCKET[3] - POCKET[2], POCKET[5] - POCKET[4], cq.Vector(POCKET[0], POCKET[2], POCKET[4]))
    _kb = k5.BoundingBox(); KCH['KP_J5'].update(kp_j5_bbox=[round(v, 3) for v in (_kb.xmin, _kb.xmax, _kb.ymin, _kb.ymax, _kb.zmin, _kb.zmax)], air_to_B4=round(dist(ext, P['B4'][0]), 3), air_need=KAIR,
                        joint_with_KP_J5_mm3=vol_common(ext, k5))
    KCH['KP_J5'].update(gap_to_relief_pocket=round(dist(ext, pk), 2), gap_to_plug_envelope_CP_J5=round(dist(ext, P['CP_J5'][0]), 2), gap_to_CAP5=round(dist(ext, P['CAP5'][0]), 2),
                        overlap_mm3=dict(KP_J5=vol_common(ext, k5), B4=vol_common(ext, P['B4'][0]), BRG4=vol_common(ext, P['BRG4'][0]), CV4_in=vol_common(ext, cv4_in.val())),
                        touches_KP_J5=bool(dist(ext, k5) < 0.01))
except Exception as e: KCH['check_error_KP_J5'] = str(e)[:200]; print('keeper checks (KP_J5) failed', e, flush=True)
print('keeper changes', json.dumps(RES['keeper_changes']), flush=True)

_XF = {}
def xform(li, q):
    key = (li, tuple(sorted((j, round(v, 4)) for j, v in q.items() if v)))
    if key not in _XF:
        o = np.array(posed_one(cq.Vertex.makeVertex(0, 0, 0), li, q).Center().toTuple())
        R_ = np.column_stack([np.array(posed_one(cq.Vertex.makeVertex(*e), li, q).Center().toTuple()) - o for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))])
        if len(_XF) > 20000: _XF.clear()
        _XF[key] = (R_, o)
    return _XF[key]
SKIP = lambda k, kind: k == 'GRIP' or k.startswith('h_CVsk')
NB = {}                                                             # name -> (points at home, link, kind)
for k, (s_, li, kind) in P.items():
    if SKIP(k, kind): continue
    NB[k] = (sample(s_, 1.0 if li >= 3 else 2.0), li, kind)
for k, v in GPT.items(): NB[k] = (v, 6, 'proxy' if k == 'GRIP_REAL' else 'placeholder')
CV3 = {}                                                            # rev 4 (1): the forearm cover as built in THIS job (out/soap), through opt(): nothing here assumes its end shape
for nm in ('CV3_out', 'CV3_in'):
    s_ = opt(nm, os.path.join(BASE, nm + '.step'))
    if s_ is not None: CV3[nm] = s_; NB[nm] = (sample(s_, 1.0, 0.05, 0.1), 3, 'cover')
RES['twoline'] = TWL; RES['twoline_probe'] = RINGP; RES['crush_rib_boxes'] = dict(CV5_L=CRIBS, order='xmin xmax ymin ymax zmin zmax', note='0.15 x 0.6 ribs; not walls'); RES['floor_slot'] = dict(x=[round(FSL[0], 2), round(FSL[1], 2)], y=[round(FSL[2], 2), round(FSL[3], 2)], tongue=[round(v_, 2) for v_ in FTG], tongue_measured=None if FTG_MEAS is None else [round(v_, 2) for v_ in FTG_MEAS], measured_plausible=FTG_OK, edge_clearance=FS_EDGE, corner_clearance=FS_CORNER, opening=FS_SIZE, area=round(FS_AREA, 1), gates=FS_G, old=FLOORSLOT_OLD, hand_16a=FLOORSLOT_16A); RES['inputs'] = INPUTS; RES['inputs_missing'] = MISSING
RES['input_status'] = dict(CV3_out='soap_forearm.py rev 11 built with T14=1 by the same job (current forearm cover, main 12-15); K-WITHDRAWN1: no other workstream file is read', CV3_in='as CV3_out')
if len(CV3) < 2: NOTES.append('CV3 STEPs missing in out/soap: the forearm cover is NOT in the checks'); print('  WARNING', NOTES[-1], flush=True)
if B_CV4: NB['KP_J5_ext'] = (sample(kp5_ext.val(), 0.6), 4, 'print')
# K-UNMODELLED1: what sits on / in the covered link-5 surfaces but is no body in arm_v2b. ASSUMED until the harness owner confirms (open item): the tie on the KP_J6T tie tongue
# (arm_v2b _t6t: tongue x xr6 .. xr6 + 4.95, y +-7, slots at y +-4.9 from 7.6 to 4.4 under the tongue top = keeper bbox top; the J6 top lead stands in the channel in front of it).
_ztt = A['z_k6t']
EXTRA = {'tie_J6T_strap_ASSUMED': (ybox(XR6 - 1.3, XR6 + 11.5, _ztt - 7.8, _ztt - 4.2, -7.0, 7.0).val(), 5, 'assumed'),      # strap ring 2.5 x 1.1 round the tongue and a d6 lead in the channel
         'tie_J6T_head_ASSUMED': (ybox(XR6 - 6.5, XR6 - 1.3, _ztt - 8.5, _ztt - 3.5, -2.5, 2.5).val(), 5, 'assumed')}       # head 5 x 5 x 5 BEHIND the tongue (over the B5 tongue top)
EXTRA['J6_AC2_plug_tail'] = (cylS(6.2, (640.2, 0.0, 366.2 - A['TSH5']), (640.2, 0.0, 385.0)), 5, 'assumed')   # rev 7 (arm session): fixed d6.2 cable standing on link 5 (cable_fast.py l.104), USB taped to it
for k, (s_, li, kind) in EXTRA.items(): NB[k] = (sample(s_, 0.6), li, kind)
RES['assumed_bodies'] = {k: dict(bbox=bbl(v[0].BoundingBox()), link=v[1], status='ASSUMED, harness owner to confirm (K-UNMODELLED1)') for k, v in EXTRA.items()}
print('assumed bodies (K-UNMODELLED1, not in arm_v2b):', RES['assumed_bodies'], flush=True)
CP = {nm: sample(s_.val(), 0.5, 0.03, 0.1) for nm, (s_, li) in PARTS.items()}
for nm, (s_, li) in PARTS.items(): NB[nm] = (CP[nm], li, 'cover')
# K-SCREWBODY1: the three cover screws as solids. Envelope for the sweeps / cables = head on a 0.2 high seat + shank to the longest tip on a 0.2 low seat
SCRS = {}; SCRE = {}
for k, sc in SCREWS.items():
    p, u = sc['seat'], sc['dir']
    SCRS[k] = cylS(SCR_HD, vadd(p, u, -SCR_HK), vadd(p, u, -0.02)).fuse(cylS(SCR_D, vadd(p, u, -0.03), vadd(p, u, sc['L'])))             # nominal (head 0.02 off its seat: no coincident faces in the exact checks)
    SCRE[k] = cylS(SCR_HD, vadd(p, u, -SCR_HK - SEAT_TOL), vadd(p, u, SEAT_TOL)).fuse(cylS(SCR_D, vadd(p, u, -SEAT_TOL), vadd(p, u, sc['L'] + SCR_TOL + SEAT_TOL)))
NB['CV5_screws'] = (np.vstack([sample(s_, 0.5, 0.03, 0.1) for s_ in SCRE.values()]), 5, 'screw')
PSS = {}; PSE = {}                                                    # rev 6: the plate screws (nominal / envelope), as the CV5 ones
for k, sc in PSCR.items():
    p, u = sc['seat'], sc['dir']
    PSS[k] = cylS(SCR_HD, vadd(p, u, -SCR_HK), vadd(p, u, -0.02)).fuse(cylS(SCR_D, vadd(p, u, -0.03), vadd(p, u, sc['L'])))
    PSE[k] = cylS(SCR_HD, vadd(p, u, -SCR_HK - SEAT_TOL), vadd(p, u, SEAT_TOL)).fuse(cylS(SCR_D, vadd(p, u, -SEAT_TOL), vadd(p, u, sc['L'] + SCR_TOL + SEAT_TOL)))
if PSE: NB['CV4_screws'] = (np.vstack([sample(s_, 0.5, 0.03, 0.1) for s_ in PSE.values()]), 4, 'screw')
log('sampled', {k: len(v) for k, v in CP.items()}, 'neighbour points', sum(len(v[0]) for v in NB.values()))
# trees: the two cheeks apart (their common bbox would take in the whole forearm end between them), the head halves together
TREES = dict(CV4_out=('CV4_out', 'CV4_kt', 'CV4_kb') if B_OUT else ('CV4_out',), CV4_in=('CV4_in',), CV4_top=('CV4_top',), CV4_screws=('CV4_screws',), CV5=('CV5_L', 'CV5_R'), CV5_screws=('CV5_screws',), KP_J5_ext=('KP_J5_ext',))
TREES = {tk: ns for tk, ns in TREES.items() if all(n in NB for n in ns)}                # the trees of the parts that were not built do not exist
TL = dict(CV4_top=4, CV4_out=4, CV4_in=4, CV4_screws=4, CV5=5, CV5_screws=5, KP_J5_ext=4)
GROUP = dict(CV4=('CV4_out', 'CV4_in', 'CV4_top'), CV4S=('CV4_out', 'CV4_in', 'CV4_top', 'CV4_screws'), CV5=('CV5',), CV5S=('CV5', 'CV5_screws'), EXT=('KP_J5_ext',))   # CV5 = the skin (own gate); CV5S = skin + screw envelopes (every sweep, cables)
GROUP = {gk: tuple(t for t in ts if t in TREES) for gk, ts in GROUP.items()}; GROUP = {gk: ts for gk, ts in GROUP.items() if ts}
EXTN = ['KP_J5_ext'] if 'KP_J5_ext' in NB else []; CV4N = [n for tk in ('CV4_out', 'CV4_in', 'CV4_top', 'CV4_screws') for n in TREES.get(tk, ())]   # neighbour names that exist only when built
CPT = {tk: np.vstack([NB[n][0] for n in ns]) for tk, ns in TREES.items()}
TREE = {tk: cKDTree(v) for tk, v in CPT.items()}; BBX = {tk: (v.min(0), v.max(0)) for tk, v in CPT.items()}
# rev 14 (K-GOALGATE1): the look goal as numbers: share of each wrist link's silhouette that a cover hides, per view, at home (1.5 mm cells; a cover cell counts when it is
# in front of the link's front-most point in that cell). Printed, not gated: the pictures decide, these lines say how far a revision moved.
COVG = {}
try:
    _cov = np.vstack([v_[0] for k_, v_ in NB.items() if v_[2] == 'cover'])
    for ln_, tag_ in ((4, 'wrist fork (link 4)'), (5, 'wrist head (link 5)')):
        _met = [v_[0] for k_, v_ in NB.items() if v_[1] == ln_ and v_[2] not in ('cover', 'screw', 'capenv', 'assumed', 'placeholder', 'proxy') and k_ not in PARTS]
        if not _met: continue
        _met = np.vstack(_met); COVG[tag_] = {}
        for vw_, (a_, s_) in dict(top=(2, 1), below=(2, -1), outer=(1, 1), inner=(1, -1), front=(0, 1), rear=(0, -1)).items():
            uv = [i_ for i_ in range(3) if i_ != a_]; lo = _met[:, uv].min(0) - 3.0; shp = tuple(int(c_) for c_ in np.ceil((_met[:, uv].max(0) + 3.0 - lo) / 1.5).astype(int) + 1)
            def _dm(P_):
                ij = np.floor((P_[:, uv] - lo) / 1.5).astype(int); ok = np.all((ij >= 0) & (ij < np.array(shp)), axis=1); M_ = np.full(shp, -1e9); np.maximum.at(M_, (ij[ok, 0], ij[ok, 1]), s_ * P_[ok, a_]); return M_
            Mm, Mc = _dm(_met), _dm(_cov); has = Mm > -1e8; COVG[tag_][vw_] = round(100.0 * float(((Mc >= Mm - 0.3) & has).sum()) / max(int(has.sum()), 1), 1)
except Exception as e: COVG['error'] = str(e)[:120]
RES['coverage_percent'] = COVG
for k_, v_ in COVG.items(): print('COVERAGE %s: %s' % (k_, v_ if isinstance(v_, str) else ' | '.join('%s %.0f %%' % (a_, b_) for a_, b_ in v_.items())), flush=True)
print('COVERAGE rev 13 (review 12-16, its own method): fork top 29 below 22 outer 70 inner 76 front 14 rear 19 | head top 43 below 85 outer 83 inner 83 front 45 rear 65', flush=True)
UB = 8.0                                                            # gaps above this are reported as 99.0
NQ = [0]
def dmin(tk, X, ln, q, ub=UB):
    """min distance from the points X (home, link ln) to cover tree tk at pose q, in the cover's link frame; 99.0 = above ub"""
    NQ[0] += 1
    if len(X) == 0: return 99.0
    Rc, oc = xform(TL[tk], q); Rn, on = xform(ln, q); Xh = (X @ Rn.T + on - oc) @ Rc; lo, hi = BBX[tk]
    m = np.all((Xh > lo - ub) & (Xh < hi + ub), axis=1)
    if not m.any(): return 99.0
    d = float(TREE[tk].query(Xh[m], distance_upper_bound=ub, workers=-1)[0].min())
    return round(d, 3) if np.isfinite(d) else 99.0
def cyl2(X, j):
    """(radius, axial) of home points about the home axis of joint j"""
    p, a = np.array(AXES[j][0], float), np.array(AXES[j][1], float); v = X - p; ax = v @ a
    return np.column_stack([np.linalg.norm(v - ax[:, None] * a, axis=1), ax])
_FOOT = {}
def near1(tk, X, j, ub=UB):
    """mask of the points that can come within ub of cover tk at ANY angle of joint j (the only joint between them): a rotation about the axis
    keeps (radius, axial), so the 3D gap is never below the gap in that half plane. Exact pre-filter, removes nothing closer than ub."""
    if (tk, j) not in _FOOT:
        F = np.unique(np.round(cyl2(CPT[tk], j) / 0.25), axis=0) * 0.25; _FOOT[(tk, j)] = (cKDTree(F), F.min(0), F.max(0))
    ft, lo, hi = _FOOT[(tk, j)]; c = cyl2(X, j); u = ub + 0.4                                   # 0.4: the 0.25 footprint grid
    m = np.all((c > lo - u) & (c < hi + u), axis=1)
    if m.any(): mi = np.flatnonzero(m); m[mi[~np.isfinite(ft.query(c[mi], distance_upper_bound=u, workers=-1)[0])]] = False
    return m
def pre_min(tk, X, j):
    """rev 5 (M5, K-EMPTYROW1): when near1 lets NO point of a body through, this is the smallest (radius, axial) distance of the body to the cover's footprint about joint j:
    a lower bound of the 3D gap at EVERY angle of j (minus 0.18 for the 0.25 footprint grid). It replaces the 99.0 sentinel of such a body."""
    if len(X) == 0: return 99.0
    near1(tk, X[:1], j); d = _FOOT[(tk, j)][0].query(cyl2(X, j), workers=-1)[0]
    return round(float(d.min()) - 0.18, 2)
def _put(res, k, d, q, tk):
    if k not in res or d < res[k][0]: res[k] = (round(d, 2), {j: round(v, 2) for j, v in q.items()}, tk)
def names_of(*ls): return [k for k, (X, ln, kind) in NB.items() if ln in ls and k not in PARTS and k not in ('KP_J5_ext', 'CV5_screws', 'CV4_screws')]
PROF = {}
def sweep1(gk, names, j, rng, need, step=2.0, prof=()):
    """one joint: exact pre-filter, then every `step` deg incl. both ends, then +-step/2, /4 ... down to 0.06 deg round each part's minimum when it is below need + 1.5"""
    rng = _fr(rng); qs = np.linspace(rng[0], rng[1], int(math.ceil((rng[1] - rng[0]) / step)) + 1); res = {}
    for tk in _gt(gk):
        for k in names:
            X, ln, kind = NB[k]; Xs = X[near1(tk, X, j)]; best = (99.0, float(qs[0])); pr = []
            if len(Xs):
                for qv in qs:
                    if not fw_ok({j: float(qv)}): continue
                    d = dmin(tk, Xs, ln, {j: float(qv)}); pr.append((round(float(qv), 2), d))
                    if d < best[0]: best = (d, float(qv))
                st = step / 2
                while best[0] < need + 1.5 and st > 0.06:
                    for qv in (best[1] - st, best[1] + st):
                        if rng[0] <= qv <= rng[1] and fw_ok({j: float(qv)}):
                            d = dmin(tk, Xs, ln, {j: qv})
                            if d < best[0]: best = (d, qv)
                    st /= 2
            else: best = (pre_min(tk, X, j), float(qs[0])); _PRE[(tk, k)] = best[0]      # nothing within ub + 0.4 at any angle: exact lower bound, no pose needed
            if (tk, k) in prof: PROF[f'{tk} vs {k} over q{j}'] = pr
            _put(res, k, best[0], {j: best[1]}, tk)
        print('    sweep1', gk, '| tree', tk, 'done | q%d' % j, '| t', round(time.time() - t0), 's', flush=True)
    return dict(sorted(res.items(), key=lambda t: t[1][0]))
def sweep2(gk, names, js, grids, need, ub=UB):
    """two joints: grid (ends and the firmware keep-out edges included, blocked poses skipped), then a pattern search (step halved down to 0.1 deg) from the
    3 lowest grid poses of every part that is below need + 3"""
    res = {}; lo = [g_[0] for g_ in grids]; hi = [g_[-1] for g_ in grids]
    for tk in _gt(gk):
        for k in names:
            X, ln, kind = NB[k]; tab = []
            for qa in grids[0]:
                for qb in grids[1]:
                    q = {js[0]: float(qa), js[1]: float(qb)}
                    if fw_ok(q): tab.append((dmin(tk, X, ln, q, ub), float(qa), float(qb)))
            if not tab: continue                                           # every grid pose firmware-forbidden
            tab.sort(); best = tab[0]
            if best[0] < need + 3.0:
                for d0, qa, qb in tab[:3]:
                    cur = (d0, qa, qb); st = [(grids[i][1] - grids[i][0]) / 2 for i in (0, 1)]
                    while max(st) > 0.1:
                        cand = []
                        for da, db in itertools.product((-1, 0, 1), repeat=2):
                            if da == 0 and db == 0: continue
                            qa2 = min(max(cur[1] + da * st[0], lo[0]), hi[0]); qb2 = min(max(cur[2] + db * st[1], lo[1]), hi[1]); q = {js[0]: qa2, js[1]: qb2}
                            if fw_ok(q): cand.append((dmin(tk, X, ln, q, ub), qa2, qb2))
                        c = min(cand) if cand else cur
                        if c[0] < cur[0] - 1e-4: cur = c
                        else: st = [s / 2 for s in st]
                    if cur[0] < best[0]: best = cur
            _put(res, k, best[0], {js[0]: best[1], js[1]: best[2]}, tk)
    return dict(sorted(res.items(), key=lambda t: t[1][0]))
def at(gk, names, qs, ub=UB):
    res = {}
    for tk in _gt(gk):
        for k in names:
            X, ln, kind = NB[k]
            for q in qs:
                if fw_ok(q): _put(res, k, dmin(tk, X, ln, q, ub), q, tk)
    return dict(sorted(res.items(), key=lambda t: t[1][0]))
def grid(rng, n, extra=()): return sorted(set(float(v) for v in np.linspace(rng[0], rng[1], n)) | {float(v) for v in extra})
PARK = {2: 186.0, 3: -181.5, 4: 85.0}
APPR = [{2: a_, 3: b_, 4: c_} for a_ in (150.0, 165.0, 175.0, 186.0) for b_ in (-150.0, -165.0, -175.0, -181.5) for c_ in (30.0, 60.0, 85.0)]   # park approach grid; at() skips what fw_ok forbids (rev 4: the one rule function)
Q5P = (-90.0, -60.0, 0.0, 60.0, 90.0)                              # q5 at park / on the approach: A11 forbids |q5| > 60 there, so +-90 is skipped by fw_ok and +-60 is the widest legal
RES['park_approach'] = dict(grid_poses=len(APPR), q2=(150.0, 165.0, 175.0, 186.0), q3=(-150.0, -165.0, -175.0, -181.5), q4=(30.0, 60.0, 85.0), q5=Q5P, note='poses forbidden by fw_ok are skipped inside at(); counts in pose_counts')
# ---- own-link rule (12-15): B4 / KP_J5_ext / B5 / KP_J6T are the bodies the covers sit on. They are NOT exempt as bodies any more: only cover points within SEAT_R of a
# declared seat feature are. The features are the ones this script builds, at their own coordinates (sampled as points, cover link frame = home):
SEAT = dict(CV4=('B4', 'KP_J5_ext'), CV5=('B5',), EXT=())                   # the seat BODIES (rev 4: KP_J6T is none); every cover point further than SEAT_R from all SEATF points must keep 1.2 to them too
SEAT_R = 6.0
def _span(a_, b_, st=1.5): return np.linspace(a_, b_, max(2, int(math.ceil(abs(b_ - a_) / st)) + 1))
def _pgrid(xs, ys, zs): return np.array([(x_, y_, z_) for x_ in xs for y_ in ys for z_ in zs], float)
def _ydisc(x, z, r, y): return np.array([(x + rr * math.cos(t_), y, z + rr * math.sin(t_)) for rr in (0.0, r / 2, r) for t_ in np.linspace(0, 2 * math.pi, 13)[:-1]], float)
def _lip_arc(ys):
    """the lip's inner face where it runs round the leg end: radius CR - T about J4, between the two tangent points of the cheek outline, the long way round the rear"""
    r = CR - T; pu = _tan(CXR + T, CZ1 - T, r, +1); pl = _tan(CXR + T, CZ0 + T, r, -1)
    au = math.atan2(pu[1] - Z4, pu[0] - X4); al = math.atan2(pl[1] - Z4, pl[0] - X4)
    if al < au: al += 2 * math.pi
    return np.array([(X4 + r * math.cos(t_), y_, Z4 + r * math.sin(t_)) for t_ in np.linspace(au, al, 121) for y_ in ys], float)
SEATF = {'CV4': {}, 'CV5': {}}
if B_OUT:
    for i_, (x, z) in enumerate(PADS): SEATF['CV4'][f'out post {i_} on the leg face'] = _ydisc(x, z, 3.0, LEGO)
    SEATF['CV4']['out lip round the leg end (0.5 slip)'] = _lip_arc(_span(LO, LEGO, 1.0))
    SEATF['CV4']['out front wall / wing on the web front, tab corner pass-through'] = _pgrid([WEBF], _span(WING, LEGO + 0.6), _span(LZ0, LZ1 + 0.5))
    SEATF['CV4']['out clamp block top (hook behind the leg)'] = _pgrid(_span(*BXT), _span(BY0, BYE), _span(LZ1 - 6.05, CZ1 - T - 0.5))
    SEATF['CV4']['out clamp block bottom (hook behind the leg)'] = _pgrid(_span(*BXB), _span(BY0, BYE), _span(CZ0 + T + 0.55, LZ0 + 7.8))
    for i_, (x, z) in enumerate(KSC): SEATF['CV4'][f'out clamp screw boss {i_} beside the leg edge'] = _ydisc(x, z, 3.75, LEGO)
if B_CV4:
    for i_, (x, z) in enumerate(PADS): SEATF['CV4'][f'in post {i_} on the leg face'] = _ydisc(x, z, 3.0, LEGI)
    SEATF['CV4']['in lip round the leg end (0.5 slip)'] = _lip_arc(_span(LEGI, LI, 1.0))
    SEATF['CV4']['in front wall / wing on the web front, tab corner pass-through'] = _pgrid([WEBF], _span(LEGI - 0.6, -WING), _span(LZ0, LZ1 + 0.5))
    SEATF['CV4']['in screw boss end on the KP_J5 extension block'] = _ydisc(KIN[0], KIN[1], 3.75, KBY0 - 0.2)
    SEATF['CV4']['in KP_J5 extension block (the cheek screws to it, 0.5 under the lip)'] = _pgrid(_span(*KBX), _span(KBY0, KBY1), _span(ZK0, KBZ1))
# rev 4: the KP_J6T front face is NO seat any more (rev 5: the top slot edge is 1.4 off it and held to the 1.2 rule). The clamp pads lie inside the flange-edge seat below.
for sg_ in (1, -1):
    SEATF['CV5'][f'flank on the B5 plate edge y {sg_ * A["b5_hw"]:+.1f}'] = _pgrid(_span(X5, XR6), [sg_ * A['b5_hw']], _span(A['z_b5'], A['z_b5'] + A['T5']))
    SEATF['CV5'][f'flank on the B5 J6-flange edge y {sg_ * A["b5_hw"]:+.1f}'] = _pgrid(_span(XR6 - A['T5'], XR6), [sg_ * A['b5_hw']], _span(A['z_b5'], Z6))
SEATF['CV5']['cup round the B5 disc rim (rear half, r b5_hw about J5)'] = np.array([(X5 + A['b5_hw'] * math.cos(t_), A['b5_hw'] * math.sin(t_), z_) for t_ in np.linspace(math.pi / 2, 3 * math.pi / 2, 61)
                                                                                   for z_ in _span(A['z_b5'], A['z_b5'] + A['T5'])], float)
# run 5: B5 0.54 at cover pt (631.3, 16.9, 316.8) = the arch's inner face (radius HW1 - T = b5_hw + 0.65 about the J6 axis) over the flange's R30 tombstone edge. Same slip fit as the
# flanks on the straight flange edges below the axis, carried round the same edge; the arch cannot grow (HW1 is 2.2 off the B4 web front at q5 +-90). Declared as the arc strip only.
SEATF['CV5']['arch on the B5 J6-flange R30 top edge (flank slip fit carried round, about the J6 axis)'] = np.array([(x_, A['b5_hw'] * math.cos(t_), Z6 + A['b5_hw'] * math.sin(t_)) for t_ in np.linspace(0.0, math.pi, 64)
                                                                                                                   for x_ in _span(XR6 - A['T5'], XR6)], float)
for sg_ in (1, -1):                                                         # rev 5 (M2): the keys are declared seats (K-SEATBODY1): the flange faces under the fork ribs, the plate top under the ledge
    SEATF['CV5'][f'fork ribs on the B5 J6-flange rear / front face, y {sg_ * RIBY:+.1f} .. {sg_ * A["b5_hw"]:+.1f}'] = _pgrid([XR6 - A['T5'], XR6], _span(sg_ * RIBY, sg_ * A['b5_hw'], 0.75), _span(PADZ[0], PADZ[1]))
    SEATF['CV5'][f'ledge on the B5 plate top, y {sg_ * RIBY:+.1f} .. {sg_ * A["b5_hw"]:+.1f}'] = _pgrid(_span(LEDX[0], LEDX[1]), _span(sg_ * RIBY, sg_ * A['b5_hw'], 0.75), [A['z_b5'] + A['T5']])
if B_POD:                                                                   # rev 7: only the bosses and posts are seats; the skin and the skirt are held to 1.2 against B4
    for sg_, yf_, nm_ in ((1, LEGO, 'CV4_out'), (-1, LEGI, 'CV4_in')):
        for t_ in TAPS:
            if t_['used'] and t_['cover'] == nm_: SEATF['CV4']['%s boss %s on the leg face' % (nm_, t_['id'])] = _ydisc(t_['p'][0], t_['p'][2], BOSS_R, yf_)
        for i_, (dx_, dz_) in enumerate(POSTS if sg_ > 0 else POSTS_IN): SEATF['CV4']['%s post %d on the leg face' % (nm_, i_)] = _ydisc(X4 + dx_, Z4 + dz_, 3.0, yf_)
if B_POD:                                                                   # rev 14: the outboard rear skin and the hub-cap foot lie on the leg face; the roof feet stand on the web top
    SEATF['CV4']['out rear skin + hub-cap foot on the leg face'] = np.array([(X4 + r_ * math.cos(t_), LEGO, Z4 + r_ * math.sin(t_)) for r_ in np.arange(17.0, 30.1, 2.6) for t_ in np.linspace(0, 2 * math.pi, 49)[:-1]], float)
    if FORKROOF:
        for i_, (a_, b_) in enumerate(RFEET): SEATF['CV4']['roof foot %d on the web top' % i_] = _pgrid(_span(RFX[0], RFX[1]), _span(a_, b_), [LZ1])
        if ROOFSK: SEATF['CV4']['roof front rib on the web top (rev 16)'] = _pgrid(_span(RFX[0], RFX[1]), _span(RFEET[1][1], WB0 + SK_END + 0.1), [LZ1])
if HOOD:                                                                    # rev 9: the hood sits on its W5 boss and on its two tongues / legs over the leg tops
    if W5ON: SEATF['CV4']['hood W5 boss on the tab top'] = np.array([(W5P[0] + r_ * math.cos(t_), W5P[1] + r_ * math.sin(t_), LZ1) for r_ in (0.0, 2.2, 4.5) for t_ in np.linspace(0, 2 * math.pi, 13)[:-1]], float)
if B_POD: pass
elif B_PL:                                                                  # rev 6: the plates lie on the leg outer faces (0.02 off): the faces under them are their seats
    SEATF['CV4']['out plate on the B4 outboard leg outer face'] = _pgrid(_span(XC0, WEBF), [LEGO], _span(LZ0, LZ1))
    SEATF['CV4']['in plate on the B4 inboard leg outer face'] = _pgrid(_span(XCI, WEBF), [LEGI], _span(LZ0, LZ1))
SEATF = {gk: v for gk, v in SEATF.items() if v and gk in GROUP}
RES['own_seats'] = dict(rule=f'cover points within {SEAT_R} mm of a seat feature are exempt from the 1.2 own-link rule against the seat bodies {SEAT}; all other cover points are held to it',
                        features={gk: {n: [round(float(c), 2) for c in np.r_[v.min(0), v.max(0)]] for n, v in fs.items()} for gk, fs in SEATF.items()}, feature_bbox_order='xmin ymin zmin xmax ymax zmax')
_NS = {}; OWN_AT = {}
def own(gk, names):
    """own-link gaps at home (cover and part share the link frame). Seat bodies are measured against the NON-seat cover points only; everything else against all cover points."""
    res = {}; S = SEATF.get(gk); st = cKDTree(np.vstack(list(S.values()))) if S else None; OWN_AT[gk] = {}
    for tk in GROUP[gk]:
        C = CPT[tk]
        if tk not in _NS:
            ns = ~np.isfinite(st.query(C, distance_upper_bound=SEAT_R, workers=-1)[0]) if st is not None else np.ones(len(C), bool)
            _NS[tk] = (C[ns], cKDTree(C[ns]) if ns.any() else None, int(len(C) - ns.sum()))
        Cn, tn, nseat = _NS[tk]; lo, hi = BBX[tk]
        for k in names:
            X = NB[k][0]; m = np.all((X > lo - UB) & (X < hi + UB), axis=1); d = 99.0; d_all = 99.0; cpt = apt = None
            if m.any():
                Xm = X[m]; da, ia = TREE[tk].query(Xm, distance_upper_bound=UB, workers=-1); j = int(np.argmin(da))
                if np.isfinite(da[j]): d_all = round(float(da[j]), 3)
                if k in SEAT[gk]:
                    if tn is not None:
                        dn, i_n = tn.query(Xm, distance_upper_bound=UB, workers=-1); j = int(np.argmin(dn))
                        if np.isfinite(dn[j]): d = round(float(dn[j]), 3); cpt, apt = Cn[i_n[j]], Xm[j]
                elif d_all < 99.0: d = d_all; cpt, apt = C[ia[j]], Xm[j]
            _put(res, k, d, {}, tk)
            if res[k][2] == tk:                                            # this cover piece now holds the part's minimum (each piece / part pair is visited once)
                OWN_AT[gk][k] = dict(gap=round(d, 2), cover=tk, seat_body=k in SEAT[gk], lowest_incl_seat_points=d_all, cover_pt=None if cpt is None else [round(float(c), 2) for c in cpt],
                                     part_pt=None if apt is None else [round(float(c), 2) for c in apt], seat_points_exempt_on_this_cover=nseat)
    for k in SEAT[gk]:
        if k in OWN_AT[gk]: print(f'own {gk}: worst NON-seat cover point against {k}:', OWN_AT[gk][k], flush=True)
    return dict(sorted(res.items(), key=lambda t: t[1][0]))
CHK = {}; POSES = {}; ROWS = {}
def far_fill(gk, names, qs, ub=80.0, npose=24):
    """a row whose every value is the 99.0 sentinel (nothing within its ub at any pose): one finite far-field figure, at npose of its legal poses, every 10th point"""
    sel = [qs[i] for i in sorted(set(int(v_) for v_ in np.linspace(0, len(qs) - 1, min(npose, len(qs)))))]; best = (ub, None, None)
    for q in sel:
        for tk in GROUP[gk]:
            for k in names:
                X, ln, kind = NB[k]; d = dmin(tk, X[::10], ln, q, ub)
                if d < best[0]: best = (d, k, q)
    return dict(value=best[0], body=best[1], pose=best[2], poses_sampled=len(sel), points='every 10th', within=ub, note='nothing within %g at the sampled poses' % ub if best[1] is None else 'sampled far-field gap (reported; the gate uses the swept rows)')
def run(name, fn, gk=None, names=()):
    """one check row set + how many poses fw_ok allowed / forbade inside it (K-FWRULES1: forbidden poses are counted, never gated).
    rev 5 (M5, K-EMPTYROW1): a row RAN only if it has entries and either evaluated legal poses with new distance queries, or every entry is an exact prefilter lower bound;
    a row whose values are all 99.0 gets a finite far-field figure. Rows that did not run make inputs_complete False."""
    _USEL['trees'] = None; _USEL['frac'] = None
    if SWEEPS and 'own' not in name:
        u_ = unit_of(name)
        if u_ is None: SKIPROWS.append(name); print('  row', name, '| NOT IN THIS JOB (SWEEPS=%s): another part runs it' % SWEEPS, flush=True); return
        _USEL['trees'] = u_[1]; _USEL['frac'] = u_[2]; UNITHIT.add(u_[0])
        print('  row unit', name, '| cover trees', list(u_[1]) if u_[1] else 'all', '| part of the swept range', ('%d/%d' % u_[2]) if u_[2] else 'all', flush=True)
    if RENDER_ONLY and 'own' not in name:
        CHK[name] = {}; POSES[name] = dict(legal=0, forbidden=0); ROWS[name] = dict(ran=False, entries=0, poses=POSES[name], queries=0, row_min=None, prefilter_bound_only=[], prefilter_min=None, far=None); print('  row', name, '| SKIPPED (RENDER_ONLY)', flush=True); return
    print('  row START', name, '| t', round(time.time() - t0), 's', flush=True)
    a_ = dict(NFW); q0 = NQ[0]; _ROWQ.clear(); _PRE.clear(); r = fn(); _USEL['trees'] = None; _USEL['frac'] = None; CHK[name] = r; POSES[name] = {k_: NFW[k_] - a_[k_] for k_ in NFW}; dq = NQ[0] - q0
    vals = [v[0] for v in r.values()]; mn = min(vals) if vals else None; pre = sorted(set(k for (tk, k) in _PRE)); own_row = 'own' in name; far = None
    if own_row: ran = bool(vals) and mn < 99.0
    else:
        swept = POSES[name]['legal'] > 0 and dq > 0; pre_all = bool(vals) and all(k in pre for k in r)
        if swept and mn is not None and mn >= 99.0 and gk is not None:
            try: far = far_fill(gk, list(names), list(_ROWQ))
            except Exception as e: far = dict(value=None, note='far fill failed: %s' % str(e)[:80])
        ran = bool(vals) and (swept or pre_all) and (mn < 99.0 or (far is not None and far.get('value') is not None))
    ROWS[name] = dict(ran=bool(ran), entries=len(vals), poses=POSES[name], queries=dq, row_min=mn, prefilter_bound_only=pre, prefilter_min=min(_PRE.values()) if _PRE else None, far=far)
    print('  row', name, '| ran', bool(ran), '| entries', len(vals), '| poses', POSES[name], '| new queries', dq, '| min', mn, '| prefilter lower bounds (no point within 8.4 at any angle):', {k: v for (tk, k), v in sorted(_PRE.items(), key=lambda t: t[1])[:6]}, '| far', far, round(time.time() - t0), 's', flush=True)
OWN4, OWN5 = 'CV4 own (link 4), need 1.2 except seats', 'CV5 own (link 5), need 1.2 except seats'
if 'CV4' in GROUP: run(OWN4, lambda: own('CV4', names_of(4) + EXTN))
run(OWN5, lambda: own('CV5', names_of(5)))
RES['own_seats']['worst'] = OWN_AT
# ---- solids by name (exact checks, slide-off, renders)
SOL = {k: (v[0], v[1]) for k, v in P.items() if not SKIP(k, v[2])}; KIND = {k: v[2] for k, v in P.items()}
SOL['GRIP_REAL'] = (GR, 6); KIND['GRIP_REAL'] = 'proxy'
if stub_i: SOL['GRIP_camlead_stub'] = (GS[stub_i[0]], 6); KIND['GRIP_camlead_stub'] = 'placeholder'
for k, v in CV3.items(): SOL[k] = (v, 3); KIND[k] = 'nbcover'
for k, v in EXTRA.items(): SOL[k] = (v[0], v[1]); KIND[k] = v[2]
if B_CV4: SOL['KP_J5_ext'] = (kp5_ext.val(), 4); KIND['KP_J5_ext'] = 'print'
HV = {'CV5_L': cv5_L.val(), 'CV5_R': cv5_R.val()}
def exact_local(s_, pc, pm, r=3.0, halves=None):
    """exact OCC distance cover <-> one body inside a box of half-size r round the cloud's worst pair (as soap_upperarm.py; r 3 here: non-seat points are >= 6 from every seat feature)"""
    try:
        c_ = [(a_ + b_) / 2 for a_, b_ in zip(pc, pm)]; bx_ = cq.Solid.makeBox(2 * r, 2 * r, 2 * r, cq.Vector(c_[0] - r, c_[1] - r, c_[2] - r)); m_ = s_.intersect(bx_); best = None
        for nm_, h_ in (halves or tuple(HV.items())):
            c2 = h_.intersect(bx_)
            if c2.Volume() < 1e-6: continue
            dd = dist(c2, m_)
            if dd >= 0 and (best is None or dd < best): best = dd
        return round(best, 3) if best is not None else 'nothing in the box'
    except Exception as e: EXFB.append('exact_local'); return 'failed: %s' % str(e)[:60]
def gated(sampled, exact):
    """the exact value is the one gated; the sampled one stands when the exact one is not a number, is a contact (<= 0.05 = a seat inside the box) or reads more than 0.6
    under the sampled one (the sampling can only read HIGH by about 0.5: a lower exact value then belongs to seat-exempt cover inside the box)"""
    return float(exact) if isinstance(exact, float) and exact > 0.05 and exact >= float(sampled) - 0.6 else float(sampled)
OWN_NEED = 1.2; OWNX = {}; OWNG = {}
for k, e_ in OWN_AT.get('CV5', {}).items():
    OWNG[k] = float(CHK[OWN5][k][0])
    if OWNG[k] < 2.0 and e_['cover_pt'] is not None and k in SOL:
        ex = exact_local(SOL[k][0], e_['cover_pt'], e_['part_pt']); gv = round(gated(OWNG[k], ex), 3)
        OWNX[k] = dict(kind=KIND.get(k), gap=OWNG[k], exact_local=ex, gated=gv, exact_used=bool(isinstance(ex, float) and abs(gv - ex) < 1e-9), cover_pt=e_['cover_pt'], metal_pt=e_['part_pt'],
                       seat_body=e_['seat_body'], seat_points_exempt=e_['seat_points_exempt_on_this_cover']); OWNG[k] = gv
for k, e_ in sorted(OWNX.items(), key=lambda t: t[1]['gated']):
    print('  own worst points', k, e_['kind'], 'gap', e_['gap'], 'exact (local box)', e_['exact_local'], 'gated', e_['gated'], 'cover', e_['cover_pt'], 'metal', e_['metal_pt'], 'seat body', e_['seat_body'], 'seat points exempt', e_['seat_points_exempt'], flush=True)
own_low = {k: v for k, v in OWNG.items() if KIND.get(k) not in ('capenv', 'assumed') and v < OWN_NEED - EPS}; own_low_env = {k: v for k, v in OWNG.items() if KIND.get(k) == 'capenv' and v < OWN_NEED - EPS}
own_low_asm = {k: v for k, v in OWNG.items() if KIND.get(k) == 'assumed' and v < OWN_NEED - EPS}
RES['own_worst_points'] = OWNX; RES['own_gated_value'] = dict(sorted(OWNG.items(), key=lambda t: t[1])[:16])
print('own gated (need >= %g away from the declared seats)' % OWN_NEED, RES['own_gated_value'], flush=True)
print('own under %g: metal / motors / prints / heads' % OWN_NEED, own_low, '| plug envelopes (K-ENVSKIP1)', own_low_env, '| assumed tie bodies (K-UNMODELLED1)', own_low_asm, flush=True)
# ---- halves, differential shrink (K-SHRINK2): each half scaled 0.996 about its clamp-pad face centre (where it is held), the other nominal: overlap must be 0;
# own metal with each half shrunk (sampled to find the place, exact in a local box with the shrunk solid; declared seats exempt): need 1.0
RES['halves_overlap_mm3'] = vol_common(HV['CV5_L'], HV['CV5_R']); print('halves overlap mm3 (6 decimals; need <= %g)' % OV_MAX, RES['halves_overlap_mm3'], flush=True)
def shrunk(sh, c): return sh.translate(cq.Vector(-c[0], -c[1], -c[2])).scale(SHR_K).translate(cq.Vector(c[0], c[1], c[2]))
HOVS = {}; SHS = {}; HOVB = {}
for nm_ in HV:
    other = [n_ for n_ in HV if n_ != nm_][0]
    try:
        SHS[nm_] = shrunk(HV[nm_], PADP[nm_]); ix_ = SHS[nm_].intersect(HV[other]); HOVS['%s_shrunk_about_its_pad' % nm_] = round(float(ix_.Volume()), 6)
        if HOVS['%s_shrunk_about_its_pad' % nm_] > 0: HOVB[nm_] = bbl(ix_.BoundingBox())
    except Exception as e: HOVS['%s_shrunk_about_its_pad' % nm_] = 'failed: %s' % str(e)[:60]; EXFB.append('differential shrink ' + nm_)
print('halves overlap mm3 with one half shrunk %g about its clamp pad (6 decimals; need <= %g)' % (SHR_K, OV_MAX), HOVS, 'datum', {k: r2(v) for k, v in PADP.items()}, '| overlap bbox (where)', HOVB, flush=True)
M5N = names_of(5); MPA = np.vstack([NB[k][0] for k in M5N]); MNA = np.concatenate([np.full(len(NB[k][0]), k) for k in M5N]); MT = cKDTree(MPA); own_shr = {}
_sft = cKDTree(np.vstack(list(SEATF['CV5'].values())))
for nm_ in HV:
    C = CP[nm_]; Xn = C[~np.isfinite(_sft.query(C, distance_upper_bound=SEAT_R, workers=-1)[0])]; c_ = np.array(PADP[nm_], float); Xs = c_ + (Xn - c_) * SHR_K
    d, i = MT.query(Xs, workers=-1); j = int(np.argmin(d)); pk = str(MNA[i[j]])
    e_ = dict(gap=round(float(d[j]), 2), part=pk, kind=KIND.get(pk), cover_pt_nominal=r2(Xn[j]), cover_pt_shrunk=r2(Xs[j]), metal_pt=r2(MPA[i[j]]), about=r2(PADP[nm_]))
    if nm_ in SHS and pk in SOL: e_['exact_local'] = exact_local(SOL[pk][0], r2(Xs[j]), r2(MPA[i[j]]), halves=((nm_, SHS[nm_]),))
    e_['gated'] = round(gated(e_['gap'], e_.get('exact_local')), 3); own_shr[nm_] = e_
# rev 17 (Astra 6, K-CLIPEXEMPT1): the rear nut block's relieved corner against the R half's wall above the pocket cutter top: exact distance, nominal and with either half shrunk
LAPC = {}
try:
    _cb = cq.Solid.makeBox(3.4, 3.0, 3.6, cq.Vector(LAP[0][0] - LBW - 0.9, LAP[0][0] * 0 + LAP[0][2] - NCR - 0.7 - 1.0, ZF + 3.05))
    for _tg, _l, _r in (('nominal', HV['CV5_L'], HV['CV5_R']), ('CV5_R shrunk', HV['CV5_L'], SHS.get('CV5_R')), ('CV5_L shrunk', SHS.get('CV5_L'), HV['CV5_R'])):
        if _l is None or _r is None: LAPC[_tg] = 'not made'; continue
        LAPC[_tg] = round(float(dist(_l.intersect(_cb), _r.intersect(cq.Solid.makeBox(9.0, 9.0, 6.0, cq.Vector(LAP[0][0] - LBW - 4.0, LAP[0][2] - NCR - 0.7 - 4.0, ZF + 2.0))))), 3)
except Exception as e: LAPC['error'] = str(e)[:100]
print('LAPCORNER rear nut block corner to the R wall above the pocket (hand: 0.29 nominal, about 0.11 with CV5_R shrunk; rev 16a: -0.021; relief on %s):' % LAPREL, LAPC, flush=True)
RES['rear_lap_corner_gap'] = LAPC
RES['differential_shrink'] = dict(factor=SHR_K, about=PADP, overlap_mm3=HOVS); RES['own_shrunk'] = dict(by_half=own_shr, factor=SHR_K, need=1.0, note='nominal need stays %g' % OWN_NEED)
print('own metal with each half shrunk about its clamp pad (need 1.0)', own_shr, flush=True)
# ---- exact overlaps at home (LESSONS K22 / P24): every cover piece (and the legacy keeper extension) against every arm body of links 3..6 whose bbox meets it, the forearm
# covers, the assumed tie bodies, the nominal screws and nuts, and against each other
EX = {}; CRX = {}; npair = 0; skipped = 0
if EXACT:
    te = time.time()
    solids = {nm: s_.val() for nm, (s_, li) in PARTS.items()}
    if B_CV4: solids['KP_J5_ext'] = kp5_ext.val()
    others = {k: v[0] for k, v in SOL.items() if v[1] >= 3 and k != 'KP_J5_ext'}
    others.update({'screw_' + k: v for k, v in SCRS.items()}); others.update({'nut_' + k: v['solid'] for k, v in NUTB.items()})
    def meets(a, b): return not (a.xmin > b.xmax or b.xmin > a.xmax or a.ymin > b.ymax or b.ymin > a.ymax or a.zmin > b.zmax or b.zmin > a.zmax)
    NUT_CRUSH = tuple('nut_' + k for k in NUTB)                                                       # rev 17: nut_lap_rear, nut_lap_front, nut_tie: the only pairs that may overlap (crush ribs, <= 0.5 mm3, against CV5_L)
    pairs = [(a, b, solids[a], others[b]) for a in solids for b in others] + [(a, b, solids[a], solids[b]) for a, b in itertools.combinations(solids, 2)]
    for a, b, sa, sb in pairs:
        if not meets(sa.BoundingBox(), sb.BoundingBox()): continue
        if (a, b) == ('KP_J5_ext', 'KP_J5'): continue                     # legacy: the extension is fused into KP_J5
        if time.time() - te > 480: skipped += 1; continue
        v = vol_common(sa, sb); npair += 1
        if a == 'CV5_L' and b in NUT_CRUSH and isinstance(v, float) and v <= 0.5: CRX[b] = v; continue           # crush ribs biting the nut (gated in the nut block); rev 17: excluded BY NAME
        if not isinstance(v, float) or v > OV_MAX: EX[f'{a} | {b}'] = v
    print('exact home overlaps: gate %g mm3 per pair (rev 16a: 0.01); excluded by name (nut crush <= 0.5 against CV5_L): %s -> read %s' % (OV_MAX, NUT_CRUSH, CRX), flush=True)
    RES['exact_home_overlap_mm3'] = dict(gate_mm3=OV_MAX, excluded_by_name=list(NUT_CRUSH), pairs_checked=npair, pairs_skipped_time_limit=skipped, overlaps=EX, nut_crush_not_counted=CRX)
    print('exact home overlaps (covers vs arm, forearm covers, assumed bodies, nominal screws and nuts)', RES['exact_home_overlap_mm3'], flush=True); log('exact')
else: print('  !! exact home overlaps NOT RUN (EXACT=0): verdict exact_home_overlap_none False', flush=True)
# ---- service poses and order (K-SLIDEPOSE1): both halves come off at HOME with the gripper and the forearm covers on. CV5_R first, along -y; then CV5_L along +y.
SERVICE = dict(CV5_R=dict(q={}, d=(0.0, -1.0, 0.0), off=()), CV5_L=dict(q={}, d=(0.0, 1.0, 0.0), off=('CV5_R',)))
RES['service'] = {nm_: dict(pose='home', removal_dir=list(sv['d']), covers_off=list(sv['off']) or 'none (CV3_out / CV3_in, gripper and CV5_L stay on)' if nm_ == 'CV5_R' else list(sv['off'])) for nm_, sv in SERVICE.items()}
RES['assembly_order'] = ['1 nuts, pressed past the crush ribs so they stay: M3 nyloc into the top slot of the CV5_L block (from above, under the front fairing, 10 mm room: tweezers; collar towards +y = away from the screw head), M3 plain into the rear lap slot and M3 nyloc (collar up = away from the head) into the front lap slot of CV5_L (from -y)',
                         '2 CV5_L on along -y at home (its laps pass under the B5 plate, the rear block 1.3 beside the B5-to-J5 head at (X5 - 13.5, 0); its fork ribs take the flange edge between them, its ledge lies on the plate top)',
                         '3 CV5_R on along +y: its floor goes under the L tongues, its hood over the L block, its fences in front of the lap slot mouths, its fork ribs / ledge onto the other flange edge',
                         '4 start all three screws; SNUG THE TWO FLOOR SCREWS FIRST (from below), THEN the top tie (from -y) until the pads bear on the flange edges: the split stays open about %.1f (tie first would splay the bottom). Off: the reverse, CV5_R first' % (2 * SPL),
                         'neighbour covers: none has to be off (the forearm sleeve ends at x 460 / the T08 ear at x 488; the head starts at x %.1f)' % (X5 - RCUP)]
print('service poses / assembly order', RES['service'], RES['assembly_order'], flush=True)
# ---- cover screws as bodies (K-SCREWBODY1). Columns: length L -+ 0.29 (js15), seat -+ 0.2. All at home (= the service pose).
ALLB = [(k, v[0], v[0].BoundingBox()) for k, v in SOL.items()]                # every arm body that counts, the forearm covers, the assumed tie bodies; at home
TOOL_NEED, TOOL_D = 50.0, 6.0; scr = {}
for k, sc in SCREWS.items():
    p, u = sc['seat'], sc['dir']; gvr = sc.get('gap_var', 0.0); Ls, Ll = sc['L'] - SCR_TOL - gvr, sc['L'] + SCR_TOL + gvr; n0, n1 = sc['nut']   # gvr: the tie's nut moves +-0.4 with the clamp gap; folded into the length limits
    e = dict(head_side=sc['half'], nut_in=sc['nut_half'], screw=sc['std'], seat=r2(p), dir=list(u), nut_from_seat=[round(n0, 2), round(n1, 2)], seat_tol=SEAT_TOL, length_tol=SCR_TOL, clamp_gap_tol=gvr,
             thread_past_nut=[round(Ls - SEAT_TOL - n1, 2), round(sc['L'] - n1, 2), round(Ll + SEAT_TOL - n1, 2)], past_note='shortest screw on the high seat (and widest clamp gap) / nominal / longest on the low seat (and narrowest clamp gap)',
             engagement_in_nut=[round(min(n1, Ls - SEAT_TOL) - n0, 2), round(min(n1, sc['L']) - n0, 2), round(min(n1, Ll + SEAT_TOL) - n0, 2)], nut=NUTB[k]['kind'], note=sc['note'], service_pose='home')
    e['engagement_ok'] = bool(e['thread_past_nut'][0] >= 1.0 - EPS)             # rev 14 (K-NUTPROJ1): >= 1.0 past the nut with the shortest screw on a high seat (and the widest clamp gap)
    try:
        tipb = cylS(SCR_D, vadd(p, u, n1), vadd(p, u, Ll + SEAT_TOL)); tb = tipb.BoundingBox(); cl, who = 1e9, None      # the thread that stands past the nut, longest case
        for kk, b_, bb in ALLB:
            if not bbhit(tb, bb, 8.0): continue
            d_ = dist(tipb, b_)
            if 0 <= d_ < cl: cl, who = d_, kk
        cov = {nm_: round(dist(tipb, h_), 3) for nm_, h_ in HV.items()}
        e.update(tip_clear=round(cl, 2) if who else '> 8', tip_clear_to=who, tip_need=1.0, tip_ok=bool(cl >= 1.0 - EPS), tip_to_cover_halves=cov, tip_cuts_cover_mm3=round(sum(float(tipb.intersect(h_).Volume()) for h_ in HV.values()), 4))
        e['tip_ok'] = bool(e['tip_ok'] and e['tip_cuts_cover_mm3'] < 0.01)
        hd = cylS(SCR_HD, vadd(p, u, -SCR_HK - SEAT_TOL), vadd(p, u, -0.02)); hb = hd.BoundingBox(); ixs = {}; free = 0.0; blk = {}    # head on the high seat
        for kk, b_, bb in ALLB + [(nm_, h_, h_.BoundingBox()) for nm_, h_ in HV.items()]:
            if not bbhit(hb, bb, 1.0): continue
            v_ = float(hd.intersect(b_).Volume())
            if v_ > 0.01: ixs[kk] = round(v_, 3)
        for L_ in (30.0, 40.0, 50.0, 60.0, 80.0, 120.0):                          # longest free d6 driver path from 0.2 over the high-seat head, at home with everything on
            acc = cylS(TOOL_D, vadd(p, u, -SCR_HK - SEAT_TOL - 0.2), vadd(p, u, -SCR_HK - SEAT_TOL - L_)); ab = acc.BoundingBox(); hit = {}
            for kk, b_, bb in ALLB + [(nm_, h_, h_.BoundingBox()) for nm_, h_ in HV.items()]:
                if not bbhit(ab, bb): continue
                v_ = float(acc.intersect(b_).Volume())
                if v_ > 0.01: hit[kk] = round(v_, 2)
            if hit: blk = {'at_%g' % L_: hit}; break
            free = L_
        e.update(head_intersects_mm3=ixs, no_intersection=not ixs, driver_free_length=free, driver_blocked=blk, tool='d6 driver shaft (2 mm hex)', tool_need=TOOL_NEED, tool_ok=bool(free >= TOOL_NEED))
        if sc['recess'] is not None:
            # recess RIM (K-RIMSAMPLE1): the boss outer face round the d6.6 recess, resampled locally at 0.2 mm; per 22.5 deg sector the outermost skin point at r 3.35 .. 3.95 that is
            # more than 0.3 above the seat plane; every sector must have points. Axis y, head on the -y side.
            x_, y_, z_ = p; C_ = sample(HV[sc['half']].intersect(cq.Solid.makeBox(12.0, 6.0, 12.0, cq.Vector(x_ - 6.0, y_ - 5.0, z_ - 6.0))), 0.2, 0.03, 0.1)
            rr_ = np.hypot(C_[:, 0] - x_, C_[:, 2] - z_); m_ = (rr_ >= 3.35) & (rr_ <= 3.95) & (C_[:, 1] < y_ - 0.3)
            sec_ = np.floor((np.degrees(np.arctan2(C_[m_][:, 2] - z_, C_[m_][:, 0] - x_)) % 360.0) / 22.5).astype(int); rim = [float(C_[m_][sec_ == i_][:, 1].min()) for i_ in range(16) if (sec_ == i_).any()]
            htop = y_ - SCR_HK - SEAT_TOL; rec_ = float(htop - max(rim)) if len(rim) >= 10 else -9.0
            e.update(head_top_under_rim_seat_high=round(rec_, 2), rim_sectors_with_skin=len(rim), rim_points=int(m_.sum()), head_ok=bool(rec_ >= 0.3 - EPS and len(rim) == 16), head_note='recessed in the d6.6 counterbore of the CV5_R boss')
        else: e.update(head_proud_by_design=True, head_ok=True, head_note='ISO 7380 head stands %.2f (%.2f on a high seat) under the d8 floor pad by design: gated by the neighbour sweeps and the cable check, which carry it' % (SCR_HK, SCR_HK + SEAT_TOL))
    except Exception as ex: e.update(error=str(ex)[:120], tip_ok=False, head_ok=False, tool_ok=False, no_intersection=False); EXFB.append('screw ' + k)
    scr[k] = e; print('  screw', k, e, flush=True)
RES['screw_bodies'] = scr
RES['screw_rule'] = ('thread past the nut >= 1.0 with the shortest screw on the high seat and the widest clamp gap (thread_past_nut[0], K-NUTPROJ1); thread past the nut (longest, low seat) >= 1.0 to every body and not in cover material; '
                     'tie head >= 0.3 under the recess rim on the high seat in all 16 sectors (lap heads proud under the floor by design); head cuts nothing; free d6 driver length >= %g; '
                     'screw envelopes are in the cover cloud of every sweep and of the cable check' % TOOL_NEED)
# ---- nuts as bodies: inside the slot (no overlap with either half), on the land, and CAPTIVE with the halves closed: moved out along the slot in 0.5 mm steps the nut must
# run into cover material (the fence / hood of CV5_R, or the slot end) before it is out
nut = {}
for k, nb_ in NUTB.items():
    e = dict(kind=nb_['kind'], in_half=nb_['half'], exit_dir=list(nb_['exit']), exit_len=nb_['exit_len'], bbox=bbl(nb_['solid'].BoundingBox()))
    try:
        e['overlap_mm3'] = {nm_: round(float(nb_['solid'].intersect(h_).Volume()), 4) for nm_, h_ in HV.items()}; e['gap_to_halves'] = {nm_: round(dist(nb_['solid'], h_), 3) for nm_, h_ in HV.items()}
        stop = None
        for st_ in np.arange(0.5, nb_['exit_len'] + 1e-6, 0.5):
            mv = nb_['solid'].translate(cq.Vector(*[c * float(st_) for c in nb_['exit']])); hit = {nm_: round(float(mv.intersect(h_).Volume()), 2) for nm_, h_ in HV.items()}
            if max(hit.values()) > 0.5: stop = dict(at_mm=float(st_), hits=hit); break            # 0.5 (rev 4: 0.2): the crush ribs alone give about 0.2
        other = [n_ for n_ in HV if n_ != nb_['half']][0]
        cr_ = e['overlap_mm3'][nb_['half']]                                                          # rev 5 (M3): the only overlap allowed is the two crush ribs (2 x 0.05 x 0.6 x about 3 = about 0.18 mm3)
        e.update(stopped=stop, crush_overlap_mm3=cr_, retained_before_CV5_R=bool(0.05 <= cr_ <= 0.5), fits=bool(cr_ <= 0.5 and e['overlap_mm3'][other] < 0.01), captive=bool(stop is not None), stopped_by_other_half=bool(stop is not None and stop['hits'][other] > 0.2),
                 metal_gap=min([round(dist(nb_['solid'], b_), 2) for kk, b_, bb in ALLB if bbhit(nb_['solid'].BoundingBox(), bb, 6.0)] or [99.0]))
        e['ok'] = bool(e['fits'] and e['captive'] and e['retained_before_CV5_R'] and e['metal_gap'] >= 0.5)
    except Exception as ex: e.update(error=str(ex)[:120], ok=False); EXFB.append('nut ' + k)
    nut[k] = e; print('  nut', k, e, flush=True)
RES['nut_bodies'] = nut
# ---- rev 5 (M1, K-CLAMPSOLID1): pads before faces. The halves are moved towards each other by ap (each ap / 2 along y) = what happens when both prints are oversize / the
# flange is narrow and the tie pulls the pads onto the flange. Nothing of the two halves may meet up to APPR_MAX. The first approach that gives contact and where is printed.
CLK = {}
try:
    for ap in (0.2, 0.4, APPR_MAX, 0.7, 0.9, 1.1):
        ix = HV['CV5_L'].translate(cq.Vector(0, -ap / 2, 0)).intersect(HV['CV5_R'].translate(cq.Vector(0, ap / 2, 0))); vv = float(ix.Volume())
        CLK['%g' % ap] = dict(overlap_mm3=round(vv, 6), where=bbl(ix.BoundingBox()) if vv > 0 else None)
except Exception as e: CLK['error'] = str(e)[:120]; EXFB.append('clamp approach')
clamp_ok = bool('error' not in CLK and all(CLK['%g' % ap]['overlap_mm3'] <= OV_MAX for ap in (0.2, 0.4, APPR_MAX)))
RES['clamp_check'] = dict(approach_mm_to_overlap=CLK, allowed_approach=APPR_MAX, split=CLAMP, pads_before_faces=clamp_ok)
print('clamp (K-CLAMPSOLID1): split gap with the pads in contact', CLAMP['split_gap_pads_in_contact'], '| halves moved together by ap -> overlap mm3 (6 decimals; need <= %g up to ap %g)' % (OV_MAX, APPR_MAX), CLK, '| pads_before_faces', clamp_ok, flush=True)
# ---- rev 5 (M2): keyed on B5. Each half moved KEYT along +x / -x / -z must run into B5 (fork ribs 0.2 off the flange faces, ledge 0.2 over the plate top); +z is reported.
KEYT = 0.35; KEYC = {}
try:
    _b5 = SOL['B5'][0]
    for nm_, h_ in HV.items():
        KEYC[nm_] = {tag: round(float(h_.translate(cq.Vector(*d_)).intersect(_b5).Volume()), 3) for tag, d_ in (('+x', (KEYT, 0, 0)), ('-x', (-KEYT, 0, 0)), ('-z', (0, 0, -KEYT)), ('+z', (0, 0, KEYT)), ('+z 1.4', (0, 0, 1.4)))}
except Exception as e: KEYC['error'] = str(e)[:120]; EXFB.append('key check')
keyed_ok = bool('error' not in KEYC and all(KEYC[nm_][tag] > 0.01 for nm_ in HV for tag in ('+x', '-x', '-z')))
RES['key_check'] = dict(moved_by=KEYT, overlap_with_B5_mm3=KEYC, keyed_x_and_z_down=keyed_ok, keys=KEYS, note='+z: 0 expected at 0.35 (not keyed tight upward), > 0 at 1.4 (rear lap block under the B5 disc)')
print('keys on B5 (each half moved %g: overlap with B5 mm3, need > 0 for +x, -x, -z):' % KEYT, KEYC, '| keyed', keyed_ok, flush=True)
# ---- rev 5: tab wedge assert (the cut is gone): every cover point at z >= NZ0 from the vault start on must be inside tab_y(x) (= TABC 2.3 off the B4 tab edge at q5 +-90)
TABW = {}
for nm_, C in CP.items():
    if nm_ not in ('CV5_L', 'CV5_R'): continue                      # rev 10 (T5): link-5 halves only (job 38: the link-4 parts have no such points and failed the gate)
    m_ = (C[:, 2] >= NZ0) & (C[:, 0] >= XT0 - 5.0)
    if m_.any():
        mg = tab_y(C[m_][:, 0]) - np.abs(C[m_][:, 1]); j = int(np.argmin(mg)); TABW[nm_] = dict(points=int(m_.sum()), min_margin=round(float(mg[j]), 2), at=r2(C[m_][j]))
    else: TABW[nm_] = dict(points=0, min_margin=None, at=None)
tab_ok = bool(TABW) and all(v_['points'] > 0 and v_['min_margin'] >= -EPS for v_ in TABW.values())
RES['tab_wedge'] = dict(by_half=TABW, limit_from_z=round(NZ0, 2), design=TABD, ok=tab_ok)
print('tab wedge (cover points at z >= %.2f: margin inside tab_y, need >= 0 = %.1f off the B4 tab edge at q5 +-90):' % (NZ0, TABC), TABW, '| design', TABD, '| ok', tab_ok, flush=True)
# ---- rev 6: the requested taps against the B4 solid, and the plate screws (K-SCREWBODY1). The taps are not in arm_v2b: every figure is for the REQUESTED position.
TAPG = {}; PSC = {}; TAP_EDGE, TAP_BEND, TAP_R = 4.5, 14.1, 1.3
if B_PL or TAPS:
    B4s = SOL['B4'][0]; T4_ = A['T4']
    j5h = [(x_, y_, 1.7) for x_, y_ in g.get('J5R', [])] + [(t_[0], t_[1], 1.25) for t_ in g.get('KP5T', [])] + ([(g['C5S'][0], g['C5S'][1], 1.25)] if 'C5S' in g else [])
    for t_ in TAPS:
        p, n = t_['p'], t_['n']; e = dict(part=t_['part'], xyz=[round(v_, 2) for v_ in p], used=t_['used'])
        try:
            def frac(d_):
                c_ = cylS(d_, vadd(p, n, -0.15), vadd(p, n, -(T4_ - 0.15))); return round(float(vol_common(c_, B4s)) / float(c_.Volume()), 4)
            e['solid_within_edge_rule_r4p5'] = frac(2 * TAP_EDGE); e['solid_within_r_tap_plus_t'] = frac(2 * (TAP_R + T4_))      # 1.0 = no edge, hole or cut inside that radius, through the thickness
        except Exception as ex: e['error'] = str(ex)[:80]; EXFB.append('tap ' + t_['id'])
        if abs(n[1]) > 0.5:                                                    # leg tap
            e['to_web_inner_face'] = round((WEBF - T4_) - p[0], 2); e['r_from_J4'] = round(math.hypot(p[0] - X4, p[2] - Z4), 2); e['j4_bolt_circle_r_plus_3'] = round(RPCD + 2.25 + 3.0, 2)
            e['ok'] = bool(e.get('solid_within_r_tap_plus_t', 0) >= 0.999 and e['to_web_inner_face'] >= TAP_BEND and e['r_from_J4'] >= e['j4_bolt_circle_r_plus_3'] + TAP_R)
        else:                                                                  # tab tap
            e['to_web_front_face'] = round(p[0] - WEBF, 2); e['r_from_J5'] = round(math.hypot(p[0] - X5, p[1]), 2)
            e['web_to_tab_holes'] = round(min([math.hypot(p[0] - h_[0], p[1] - h_[1]) - h_[2] - TAP_R for h_ in j5h] or [99.0]), 2)
            e['ok'] = bool(e.get('solid_within_edge_rule_r4p5', 0) >= 0.999 and e['to_web_front_face'] >= TAP_BEND and e['r_from_J5'] > 28.0 and e['web_to_tab_holes'] >= T4_)
        TAPG[t_['id']] = e
    for k, sc in PSCR.items():
        p, u = sc['seat'], sc['dir']; in_metal = TP + PGAP
        e = dict(cover=sc['cover'], screw='ISO 7380 M3 x %g' % sc['L'], seat=r2(p), dir=list(u), thread_in_plate=[round(sc['L'] - SCR_TOL - SEAT_TOL - in_metal, 2), round(sc['L'] - in_metal, 2), round(sc['L'] + SCR_TOL + SEAT_TOL - in_metal, 2)],
                 tip_inside_plate_by=round(A['T4'] - (sc['L'] + SCR_TOL + SEAT_TOL - in_metal), 2))
        e['engagement_ok'] = bool(e['thread_in_plate'][0] >= 4.5 - EPS); e['tip_ok'] = bool(e['tip_inside_plate_by'] >= 0.5)             # rev 14 (K-NUTPROJ1): 4.5 in the aluminium at worst case (was 3.0)
        e['head_under_face_worst'] = round(PODH - in_metal - SCR_HK - SEAT_TOL, 2); e['head_sunk_ok'] = bool(e['head_under_face_worst'] >= 0.0)
        try:
            hit = {}; hb = PSS[k].BoundingBox()
            for kk, b_, bb in ALLB + [(nm_, s_.val(), s_.val().BoundingBox()) for nm_, (s_, li_) in PARTS.items()]:
                if kk == 'B4' or not bbhit(hb, bb, 0.5): continue                # B4: the tap hole is not modelled, the shank stands in solid metal there
                v_ = float(PSS[k].intersect(b_).Volume())
                if v_ > 0.01: hit[kk] = round(v_, 3)
            e['intersects'] = hit; e['no_intersection'] = not hit
            head = cylS(SCR_HD, vadd(p, u, -SCR_HK - SEAT_TOL), vadd(p, u, -0.05)); tool = cylS(TOOL_D, vadd(p, u, -SCR_HK - SEAT_TOL - 0.5), vadd(p, u, -SCR_HK - SEAT_TOL - TOOL_NEED)); hcl, tcl = (1e9, None), (1e9, None); tb = tool.BoundingBox(); hb2 = head.BoundingBox()
            for kk, b_, bb in ALLB:
                if bbhit(hb2, bb, 6.0):
                    d_ = dist(head, b_)
                    if d_ < hcl[0]: hcl = (d_, kk)
                if bbhit(tb, bb, 2.0):
                    d_ = dist(tool, b_)
                    if d_ < tcl[0]: tcl = (d_, kk)
            e.update(head_clear=round(hcl[0], 2) if hcl[1] else '> 6', head_clear_to=hcl[1], tool='2 mm hex key, d%g x %g cylinder along the screw axis at home' % (TOOL_D, TOOL_NEED), tool_clear=round(tcl[0], 2) if tcl[1] else '> 2', tool_clear_to=tcl[1])
            e['head_ok'] = bool(hcl[0] >= 1.0 - EPS); e['tool_ok'] = bool(tcl[0] >= 0.5 - EPS)
        except Exception as ex: e['error'] = str(ex)[:80]; EXFB.append('plate screw ' + k)
        PSC[k] = e
    HKEY = {}
    if HOOD:
        try:
            hs_ = hood.val(); oth_ = [pl_o.val(), pl_i.val(), P['B4'][0]]
            for tag_, d_ in (('+x', (1, 0, 0)), ('-x', (-1, 0, 0)), ('+y', (0, 1, 0)), ('-y', (0, -1, 0)), ('+z', (0, 0, 1)), ('-z', (0, 0, -1))):
                m_ = hs_.moved(cq.Location(cq.Vector(*[c_ * 0.45 for c_ in d_]))); HKEY[tag_] = round(sum(float(m_.intersect(o_).Volume()) for o_ in oth_), 3)
            HKEY['nominal'] = round(sum(float(hs_.intersect(o_).Volume()) for o_ in oth_), 3)
        except Exception as ex: HKEY['error'] = str(ex)[:100]; EXFB.append('hood key')
        RES['hood_key'] = dict(overlap_mm3_moved_0p45=HKEY, W5=W5ON, need='> 0 in all six directions, 0 nominal'); print('hood key (moved 0.45: overlap with the pods / B4, mm3; need > 0 each, nominal 0)', HKEY, '| W5 screw', W5ON, flush=True)
    RES['tap_gate'] = dict(rules=dict(edge=TAP_EDGE, web_to_holes='>= t', bend_from_flange_inner_face=TAP_BEND, j5_ring_r=28.0, measured_on='arm_v2b B4 solid (sharp bends), NOT the folded order STEP'), taps=TAPG); RES['plate_screws'] = PSC
    print('tap gate (requested positions, B4 solid of arm_v2b)', TAPG, flush=True); print('plate screws', PSC, flush=True)
VO = dict(one_solid=bool(not STRAY and all(p_['solids'] == 1 and p_['valid'] for p_ in RES['parts'].values())), fillets_ok=not FAILS, arm_numbers_derived=not A_ERR, cv4_legacy_not_built=not B_CV4,
          halves_overlap_0=bool(isinstance(RES['halves_overlap_mm3'], float) and RES['halves_overlap_mm3'] <= OV_MAX), exact_home_overlap_none=bool(EXACT and not EX and not skipped),
          own_ge_1p2_away_from_seats=bool(OWNG) and not own_low, own_plug_envelopes_ge_1p2=not own_low_env, own_assumed_tie_bodies_ge_1p2=not own_low_asm,
          halves_clear_with_differential_shrink=bool(len(HOVS) == 2 and all(isinstance(v_, float) and v_ <= OV_MAX for v_ in HOVS.values())),
          own_shrunk_ge_1p0=bool(len(own_shr) == 2 and all(v_['gated'] >= 1.0 - EPS for v_ in own_shr.values())),
          lap_nut_blocks_ok=all(n_['ok'] for n_ in NUTS), seat_walls_ge_0p84=TWL_OK, seat_wall_probe_ok=bool(PROBE and RING_OK), **FS_G, clamp_pads_before_faces=clamp_ok, keyed_on_B5_x_and_z_down=keyed_ok, tab_wedge_clear=tab_ok,
          screws_engagement_ok=bool(scr) and all(v_.get('engagement_ok') for v_ in scr.values()), screws_tip_ok=bool(scr) and all(v_.get('tip_ok') for v_ in scr.values()),
          screws_heads_ok=bool(scr) and all(v_.get('head_ok') for v_ in scr.values()), screws_no_intersection=bool(scr) and all(v_.get('no_intersection') for v_ in scr.values()),
          screws_tool_access=bool(scr) and all(v_.get('tool_ok') for v_ in scr.values()), nuts_fit_and_captive=bool(nut) and all(v_.get('ok') for v_ in nut.values()), nuts_retained_before_CV5_R=bool(nut) and all(v_.get('retained_before_CV5_R') for v_ in nut.values()))
STK = {}                                                                     # rev 14 (K-STACKTOL1): the thin margins with their co-occurring tolerances in ONE row each: (value, need)
try:
    _im = TP + PGAP
    if B_POD:
        STK['fork-leg screw thread in the leg: screw -0.29, seat +0.2'] = (round(PL_M3L - SCR_TOL - SEAT_TOL - _im, 2), 4.5)
        STK['fork-leg screw tip inside the leg: screw +0.29, seat -0.2, leg 0.10 thin'] = (round(A['T4'] - 0.10 - (PL_M3L + SCR_TOL - _im + SEAT_TOL), 2), 0.3)
        STK['fork-leg screw head under the cover face: seat +0.2'] = (round(PODH - _im - SCR_HK - SEAT_TOL, 2), 0.0)
        STK['inboard brim to the forearm cover end (r 49.0): brim +0.2, forearm cover 0.2 long'] = (round(49.0 - BRIM_R[-1] - 0.4, 2), 2.0)
        if FORKROOF: STK['roof underside over the keeper screw heads: roof 0.2 low'] = (round(RZ0 - (LZ1 + 3.0 + SCR_HK) - 0.2, 2), 1.0)
    for k_, e_ in scr.items():
        STK['%s thread past the nut: screw -0.29, seat +0.2%s' % (k_, ', clamp gap +0.4' if e_.get('clamp_gap_tol') else '')] = (e_['thread_past_nut'][0], 1.0)
        if e_.get('tip_clear') is not None and e_['tip_clear'] < 5.0: STK['%s tip to %s: screw +0.29, seat -0.2' % (k_, e_.get('tip_clear_to'))] = (e_['tip_clear'], 1.0)
    # rev 17 (Astra 5, K-STACKTOL1): the two floor (lap) screws with the print errors of their own stack. D = head seat to nut seat. Gap between the halves OPEN (as modelled):
    # D = seat + gap + land, errors: pad underside and land top (+-PE each; the pocket floor does not enter). Gap CLOSED by the screw (nothing stops it: the R floor is pulled up
    # to the tongue): D = seat + land, errors: pad, pocket floor, land (+-PE each). Linear sums are gated; the RSS values are printed. Nut heights: ISO 4032 M3 2.15 .. 2.40,
    # DIN 985 M3 3.70 .. 4.00. CV5_L is taken at its nominal height on the link (each 0.1 it sits high costs the tip row 0.1; the head is not keyed upward: open item).
    PE = 0.1; NUT_H = dict(plain=(2.15, 2.40), nyloc=(3.70, 4.00)); STKL = {}
    for n_ in NUTS:
        k_ = 'lap_rear' if n_['x'] < X5 else 'lap_front'; e_ = scr[k_]; L_ = float(SCREWS[k_]['L']); st_, gp_, ld_ = n_['seat_under_head'], n_['gap_tongue_to_R_floor'], n_['land_left_by_the_clip']; h0_, h1_ = NUT_H[e_['nut']]
        _op = L_ - SCR_TOL - (st_ + gp_ + ld_ + 2 * PE) - h1_; _cl = L_ - SCR_TOL - (st_ + ld_ + 3 * PE) - h1_
        STK['%s thread past the nut, gap between the halves OPEN %.2f: screw -%.2f, pad +%.1f, land +%.1f, nut %.2f high' % (k_, gp_, SCR_TOL, PE, PE, h1_)] = (round(_op, 2), 1.0)
        STK['%s thread past the nut, gap CLOSED by the screw: screw -%.2f, pad / pocket / land +%.1f each, nut %.2f high' % (k_, SCR_TOL, PE, h1_)] = (round(_cl, 2), 1.0)
        STK['%s thread into the nut at the start (halves apart by the gap, nut lifted by the slot clearance %.2f): screw -%.2f, pad +%.1f, land +%.1f' % (k_, NSL, SCR_TOL, PE, PE)] = (round(L_ - SCR_TOL - (st_ + gp_ + ld_ + 2 * PE) - NSL, 2), 1.5)
        _tc = e_.get('tip_clear'); _tcl = None
        if isinstance(_tc, float):
            _tcl = round(_tc + SEAT_TOL - gp_ - 3 * PE, 2)
            if _tc < 8.0: STK['%s tip to %s, gap CLOSED (seat pulled up %.2f): screw +%.2f, pad / pocket / land %.1f each' % (k_, e_.get('tip_clear_to'), gp_, SCR_TOL, PE)] = (_tcl, 1.0)
        STKL[k_] = dict(stack_nominal=dict(seat_under_head=st_, gap=gp_, land=ld_, nut=[h0_, h1_], screw=L_, screw_tol=SCR_TOL, print_error_each=PE, slot_clearance_over_the_nut=NSL),
                        thread_past_nut=dict(open_nominal=round(L_ - (st_ + gp_ + ld_) - h1_, 2), open_worst_linear=round(_op, 2), open_worst_rss=round(L_ - (st_ + gp_ + ld_) - h1_ - math.sqrt(SCR_TOL ** 2 + 2 * PE ** 2), 2),
                                             closed_nominal=round(L_ - (st_ + ld_) - h1_, 2), closed_worst_linear=round(_cl, 2), closed_worst_rss=round(L_ - (st_ + ld_) - h1_ - math.sqrt(SCR_TOL ** 2 + 3 * PE ** 2), 2), thin_nut_adds=round(h1_ - h0_, 2)),
                        tip_clear=dict(to=e_.get('tip_clear_to'), open_longest_screw_low_seat=_tc, closed_worst_linear=_tcl, note='distance of the longest thread end to the nearest body; CV5_L at its nominal height'),
                        nut_top_to_the_slot_roof=dict(thick_nut=round(NSL, 2), thin_nut=round(NSL + h1_ - h0_, 2)))
        print('STACKLAP %s' % k_, STKL[k_], flush=True)
    RES['lap_stacks_rev17'] = STKL
except Exception as e: STK['error'] = (str(e)[:100], 0.0)
RES['combined_tolerance_rows'] = STK; RES['cavity_walls'] = dict(grown=CAVW_W, rows=CAVW)
for k_, (a_, b_) in STK.items(): print('STACKTOL %s: %s (need %s) %s' % (k_, a_, b_, 'ok' if isinstance(a_, float) and a_ >= b_ - EPS else 'LOW'), flush=True)
VO.update(combined_tolerance_rows_ok=bool(STK) and all(isinstance(a_, float) and a_ >= b_ - EPS for a_, b_ in STK.values()))
if B_POD: VO.update(cavity_walls_ge_0p45=bool(CAVW) and all(v_.get('outside_mm3', 99.0) <= 0.02 for v_ in CAVW.values()))
if HOOD: VO.update(hood_keyed_0p45=bool('error' not in HKEY and len(HKEY) == 7 and HKEY['nominal'] < 0.01 and all(HKEY[k_] > 0.01 for k_ in ('+x', '-x', '+y', '-y', '+z', '-z'))))
if B_PL: VO.update(taps_used_gate_ok=bool(TAPG) and all(v_.get('ok') for v_ in TAPG.values() if v_['used']),
                   plate_screws_ok=bool(len(PSC) == len(PSCR) and all(v_.get('engagement_ok') and v_.get('tip_ok') and v_.get('no_intersection') and v_.get('head_ok') and v_.get('tool_ok') and v_.get('head_sunk_ok') for v_ in PSC.values())))
RES['verdict_own'] = dict(VO); print('VERDICT own', VO, flush=True); dump()
# rev 17 (Astra 3 / 9): the needs this script sets below the project rule, or defines itself. One line each in every job; the measured value where this job has it.
try:
    _nex = {tk_: v_[2] for tk_, v_ in _NS.items()}
    # how far the exempt points really are from the seat bodies (sampled arm points, 1.0 grid: reads up to 0.5 high): points that neither touch (<= 0.6) nor keep 1.2
    _band = {}
    for gk_, bods_ in SEAT.items():
        S_ = SEATF.get(gk_)
        if not S_ or gk_ not in GROUP: continue
        st_ = cKDTree(np.vstack(list(S_.values()))); Xb_ = [NB[b_][0] for b_ in bods_ if b_ in NB]
        if not Xb_: continue
        tb_ = cKDTree(np.vstack(Xb_))
        for tk_ in GROUP[gk_]:
            C_ = CPT[tk_]; ex_ = np.isfinite(st_.query(C_, distance_upper_bound=SEAT_R, workers=-1)[0])
            if not ex_.any(): continue
            d_ = tb_.query(C_[ex_], distance_upper_bound=3.0, workers=-1)[0]; m_ = (d_ > 0.6) & (d_ < 1.2)
            _band[tk_] = dict(exempt_points=int(ex_.sum()), of=int(len(C_)), sampled_0p6_to_1p2_from_the_seat_bodies=int(m_.sum()), lowest_of_those=round(float(d_[m_].min()), 2) if m_.any() else None, at=r1(C_[ex_][m_][int(np.argmin(d_[m_]))]) if m_.any() else None)
    RES['seat_exemption_rev17'] = _band; print('SEATEXEMPT (rev 17, information): cover points within %g of a declared seat feature are not held to 1.2 against the seat bodies; per piece' % SEAT_R, _band, flush=True)
except Exception as e: _nex = 'not counted: %s' % str(e)[:60]; _band = {}; print('  NOTE SEATEXEMPT not made:', str(e)[:80], flush=True)
dex('own-link rule near the seats', 'every cover point >= 1.2 from its own link', 'cover points within %g mm of a declared seat feature are exempt against the seat bodies %s (not narrowed in rev 17: no kernel to prove a smaller radius)' % (SEAT_R, SEAT),
    'exempt points per piece %s; SEATEXEMPT line: how many of them are 0.6 .. 1.2 from the seat bodies' % (_nex,), 'the covers sit ON these bodies (plates on the leg faces, clamp pads, feet); a radius is used because the contact features are sampled')
dex('own link after 0.4 % differential shrink', 'own link >= 1.2', 'own_shrunk_ge_1p0: >= 1.0 with one half shrunk about its clamp pad', {k_: v_.get('gated') for k_, v_ in own_shr.items()}, 'the nominal 1.2 already holds; the shrunk case is a tolerance case (a need set by this script, rev 14)')
_dx_dome = dict(name='M4 heads of the J4 hub under the outboard fork-leg cover dome', rule='own link >= 1.2', used='0.8 (DOME_NEED), read with a 0.05 allowance (0.75 passes)', value='read in the sweep parts / full run (row CV4 own, h_B4j4)', reason='static heads under a 0.8 dome; arm session + coordinator 12-15; DOME_T=1.2 would move the outboard face out 0.4')
DEX.append(_dx_dome)
dex('fork-leg cover own rows read with an allowance', 'own link >= 1.2', '>= 1.15 passes for the CV4 own rows (0.05 allowance, rev 7); the head rows use the exact distance and 0.001', 'see the CV4 own row', 'sampled surfaces; the rows under 2.0 are re-read exactly')
dex('overlap gates', 'no overlap (0)', '<= %g mm3 per pair, 6 decimals printed (rev 16a: 0.01, 3 decimals)' % OV_MAX, dict(halves=RES.get('halves_overlap_mm3'), shrunk=HOVS, clamp={k_: (v_.get('overlap_mm3') if isinstance(v_, dict) else v_) for k_, v_ in CLK.items()}), 'kernel noise of boolean volumes; a real sliver (0.004 mm3 in job 62) is above it')
dex('nut crush ribs', 'no overlap', 'pairs CV5_L | nut_lap_rear, nut_lap_front, nut_tie may overlap <= 0.5 mm3 (by name); gated in nuts_fit_and_captive / nuts_retained_before_CV5_R (0.05 .. 0.5)', (RES.get('exact_home_overlap_mm3') or {}).get('nut_crush_not_counted'), 'the ribs are made to bite the nut flats')
dex('seat wall probe', 'walls at screws >= 0.84 (two 0.42 lines)', 'probe passes at %.3f radially (5 radii per ray) and reads the lap lands / seats in 0.02 steps along z' % PR_DR[-1], {k_: v_.get('min_wall', v_.get('error')) for k_, v_ in RINGP.items()} if PROBE else 'not run in this job (part C runs it)', 'sampling step of the probe')
dex('fork-leg screw tip inside the leg', 'tip >= 1.0 from every body', '>= 0.3 short of the leg inner face (STACKTOL row)', 'see the STACKTOL row', 'blind tapped hole in the 4 mm leg: the tip stays inside the leg, there is no body behind it within the hole')
dex('fork-leg screw thread in the leg', '(none in the project rules)', '>= 4.5 in the tapped leg (STACKTOL row)', 'see the STACKTOL row', 'need set by this script: 1.5 d')
dex('lap screw start engagement', '(none in the project rules)', '>= 1.5 of thread into the nut before the gap closes (STACKTOL row)', 'see the STACKTOL rows', 'need set by this script: 3 turns to start the nut')
dex('lap stacks print error', '(none in the project rules)', '+-0.1 per printed face (pad, pocket floor, land), linear sum; CV5_L at nominal height on the link', 'see the STACKLAP lines', 'assumed FDM z error at 0.20 layers; not measured (no print yet)')
dex('floor (lap) screw heads proud', 'screw heads recessed in the covers', 'button heads stand 1.65 under the floor pads (rear pad %.2f, front %.2f under the floor)' % PADTS, 'in the neighbour sweeps and the cable check as bodies', 'no room for a recess under a 0.8 floor; accepted since rev 5')
if ROOF4 and not FORKROOF: dex('variant: FORKROOF=0', 'rev 17 default has the fork roof strap', 'outboard fork-leg cover built as a plain pod (no strap, riser, feet, skirts, rib)', 'comparison build only (part C): no sweeps, no cable rows for it', 'user 12-16: simplify cover geometry; to compare')
if FORKROOF: dex('fork roof gates written for the old J5 keeper', 'roof / tunnel sized on the arm as it is', 'hood_riser_exit_ge_15 measures to the point %s = the C4b riser exit of the keeper before rev A; the inboard tunnel covers the fixed USB run of that keeper' % (RISER,),
               'arm %s: KP_J5 rev A has no riser and the USB is re-tied at the web rear' % MD5[:8], 'no geometry change in rev 17 (cable route not final): the number still shows the roof did not move; it is no evidence about the new route')
if not FS_G['floor_slot_measured']: dex('floor slot on hand numbers', 'the slot follows the measured keeper tongue', 'tongue %s by hand (%s)' % (tuple(FTG), 'FLOORSLOT=16a' if FLOORSLOT_16A else 'NOARM' if NOARM else 'measurement implausible: gate floor_slot_measured False'), FS_EDGE, 'fallback only so that the build goes on')
if FLOORSLOT_OLD: dex('floor slot old size', 'opening <= tongue + 1.5 each side, area <= 140', 'FLOORSLOT=old: 17.5 x 20', FS_SIZE, 'fallback switch; floor_slot_size_ok / floor_slot_small are False')
for _sw, _on in (('BOSSR=%g' % BOSS_R, BOSS_R != 4.3), ('REARDROP=0', not REARDROP), ('FRONTLAND=0', not FRONTLAND), ('LAPRELIEF=0', not LAPREL), ('ROOFBLEND=1 (roof look patches, off by default)', bool(ROOFBLEND)), ('PROBE=0', os.environ.get('PROBE', '1') == '0')):
    if _on: dex('rev 16a switch set: ' + _sw, 'rev 17 geometry / checks', _sw, 'this run is NOT rev 17 as designed', 'fallback switch')
if OWNONLY:
    gate_units('C (OWNONLY)', VO, []); print_dex()
    RES['own_only'] = True; RES['pass_own_only'] = dict(VO); print('pass_own_only', VO, '| not True now:', sorted(k for k, v_ in VO.items() if not v_), flush=True); dump()
    print('done (OWNONLY=1: slide-off, neighbour sweeps, cables and renders not run)', round(time.time() - t0), 's', flush=True); sys.exit(0)
# ---- slide-off (K-SLIDEOFF1 / K-SLIDESTEP1): each half moved along its removal direction at home against every body, the forearm covers, the assumed tie bodies, the other
# half while it is still on and (for CV5_R) the nuts that stay in CV5_L; exact volume, > 0.5 mm3 = hook. 0.5, 1, then every 2 mm to 50 (the L tongues are out from under B5 at 43).
sl = {}; STEPS = [0.5, 1.0] + [float(v_) for v_ in range(2, 51, 2)]
if SLIDE:
    for nm_, sv in SERVICE.items():
        sl[nm_] = {}; bod = list(ALLB) + [(o_, HV[o_], HV[o_].BoundingBox()) for o_ in HV if o_ != nm_ and o_ not in sv['off']]
        if nm_ == 'CV5_R': bod += [('nut_' + k, nb_['solid'], nb_['solid'].BoundingBox()) for k, nb_ in NUTB.items()]
        for step in STEPS:
            mv = HV[nm_].translate(cq.Vector(*[c * step for c in sv['d']])); bm = mv.BoundingBox()
            for k, b_, bb in bod:
                if not bbhit(bm, bb): continue
                try:
                    ix = mv.intersect(b_); vv = float(ix.Volume())
                    if vv > 0.5: sl[nm_].setdefault('%g' % step, {})[k] = (round(vv, 2), 'bbox', bbl(ix.BoundingBox()))
                except Exception as e: sl[nm_].setdefault('%g' % step, {})[k] = 'failed: %s' % str(e)[:60]; EXFB.append('slide-off %s %g %s' % (nm_, step, k))
        print('  slide-off', nm_, 'dir', sv['d'], 'pose home', 'covers off:', list(sv['off']) or 'none', 'steps', STEPS[0], STEPS[1], '2..50 by 2', sl[nm_], round(time.time() - t0), 's', flush=True)
else: print('  !! slide-off NOT RUN (SLIDE=0): verdict slide_off False', flush=True)
RES['slide_off_hooks_mm3'] = sl; print('slide-off hooks, mm3 by step (need {} for both; every body of a row is listed, K-HIDDENROWS1)', sl, flush=True); dump()
# ---- neighbour sweeps. Cover cloud = skin + screw envelopes (CV5S). Every pose loop goes through fw_ok.
G4S = 'CV4S' if 'CV4S' in GROUP and 'CV4_screws' in GROUP['CV4S'] else 'CV4'      # rev 6: plates + their screw envelopes; legacy cheeks: the cheeks only
if 'CV4' in GROUP:
    run('CV4 vs link 3 + CV3 over q4, need 2', lambda: sweep1(G4S, names_of(3), 4, Q4S, 2.0, prof=(('CV4_in', 'B3c'), ('CV4_in', 'B3u'))), G4S, names_of(3))
    print('  row pts START | t', round(time.time() - t0), 's', flush=True)
    for k_, v_ in list(CHK.get('CV4 vs link 3 + CV3 over q4, need 2', {}).items())[:8]:                # rev 12 (X1) / rev 13: the points of the lowest eight, BOUNDED search (rev 12's unbounded one stalled job 45)
        try:
            if v_[0] >= 90.0: print('  row pts CV4 vs link 3 |', k_, '| gap', v_[0], '| far: no points looked up', flush=True); continue
            q_ = {int(j_): float(a_) for j_, a_ in v_[1].items()}; X_, ln_, _kd = NB[k_]; Rc_, oc_ = xform(TL[v_[2]], q_); Rn_, on_ = xform(ln_, q_); Xh_ = (X_ @ Rn_.T + on_ - oc_) @ Rc_
            ub_ = float(v_[0]) + 1.5; lo_, hi_ = BBX[v_[2]]; ix_ = np.nonzero(np.all((Xh_ > lo_ - ub_) & (Xh_ < hi_ + ub_), axis=1))[0]
            if len(ix_) == 0: print('  row pts CV4 vs link 3 |', k_, '| gap', v_[0], '| q', q_, '| no body point within', round(ub_, 2), 'of the cover box at that pose', flush=True); continue
            d_, i_ = TREE[v_[2]].query(Xh_[ix_], distance_upper_bound=ub_, workers=-1); j_ = int(np.argmin(d_))
            if not np.isfinite(d_[j_]): print('  row pts CV4 vs link 3 |', k_, '| gap', v_[0], '| q', q_, '| no point pair within', round(ub_, 2), flush=True); continue
            print('  row pts CV4 vs link 3 |', k_, '| gap', v_[0], '| q', q_, '| cover', v_[2], '| cover_pt (link-4 frame = home)', r2(TREE[v_[2]].data[i_[j_]]), '| body_pt at home', r2(X_[ix_[j_]]), '| body_pt in the link-4 frame at that pose', r2(Xh_[ix_[j_]]), '| resampled', round(float(d_[j_]), 3), '| t', round(time.time() - t0), 's', flush=True)
        except Exception as ex_: print('  row pts CV4 vs link 3 |', k_, v_, '| points failed:', str(ex_)[:80], flush=True)
    print('  row pts END | t', round(time.time() - t0), 's', flush=True)
    if 'EXT' in GROUP: run('EXT KP_J5 extension vs link 3 + CV3 over q4, need 2', lambda: sweep1('EXT', names_of(3), 4, Q4S, 2.0))
    run('CV4 vs link 5 + CV5 over q5, need 2', lambda: sweep1(G4S, names_of(5) + list(TREES['CV5']) + ['CV5_screws'], 5, Q5, 2.0), G4S, names_of(5) + list(TREES['CV5']) + ['CV5_screws'])
    run('CV4 vs link 6 over q5 x q6, need 2', lambda: sweep2(G4S, names_of(6), (5, 6), (grid(Q5, 13, (-88.0,)), grid(Q6, 19, (74.9, 110.1))), 2.0), G4S, names_of(6))
run('CV5 vs link 4 + CV4 over q5, need 2', lambda: sweep1('CV5S', names_of(4) + EXTN + CV4N, 5, Q5, 2.0), 'CV5S', names_of(4) + EXTN + CV4N)
run('CV5 vs link 6 over q6, need 2', lambda: sweep1('CV5S', names_of(6), 6, Q6, 2.0), 'CV5S', names_of(6))
run('CV5 vs link 3 + CV3 over q4 x q5, need 2', lambda: sweep2('CV5S', names_of(3), (4, 5), (grid(Q4S, 13, Q4 + (-30.0,)), grid(Q5, 9, (-39.9, 39.9))), 2.0, ub=12.0), 'CV5S', names_of(3))
if 'CV4' in GROUP: run('CV4 vs links 0-2 at park, need 2', lambda: at(G4S, names_of(0, 1, 2), [PARK], ub=25.0), G4S, names_of(0, 1, 2))
run('CV5 vs links 0-3 at park (q5 -90 .. 90), need 2', lambda: at('CV5S', names_of(0, 1, 2, 3), [{**PARK, 5: v} for v in Q5P], ub=25.0), 'CV5S', names_of(0, 1, 2, 3))
if 'CV4' in GROUP: run('CV4 vs links 0-2 on the park approach (q2 x q3 x q4), need 2', lambda: at(G4S, names_of(0, 1, 2), APPR, ub=25.0), G4S, names_of(0, 1, 2))
run('CV5 vs links 0-2 on the park approach (q2 x q3 x q4 x q5), need 2', lambda: at('CV5S', names_of(0, 1, 2), [{**q, 5: v} for q in APPR for v in Q5P], ub=25.0), 'CV5S', names_of(0, 1, 2))
RES['pose_counts'] = POSES; print('pose counts per check (legal / firmware-forbidden and skipped)', POSES, flush=True)
RES['rows'] = ROWS; ROWS_NOT_RUN = sorted(k for k, v in ROWS.items() if not v['ran'])
print('sweep rows that did NOT run (K-EMPTYROW1; need []):', ROWS_NOT_RUN, '| row minima', {k: (v['row_min'], 'far %s' % v['far']['value'] if v['far'] else None) for k, v in ROWS.items()}, flush=True)
# exact OCC distance at the worst pose for the rows within 1.0 of their need (K-GRIDREAD1): the exact value is gated, never more than sampled + 0.5
NBX = {}; _rows = sorted([(v[0], ck, k, v) for ck, r in CHK.items() if 'own' not in ck for k, v in r.items() if v[0] < 3.0 and v[2] in ('CV5', 'CV5_screws') and k in SOL], key=lambda t: t[0])[:10]
SCRC = None
for s_ in SCRE.values(): SCRC = s_ if SCRC is None else SCRC.fuse(s_)
PSC_ = None
for s_ in PSE.values(): PSC_ = s_ if PSC_ is None else PSC_.fuse(s_)
_rows += sorted([(v[0], ck, k, v) for ck, r in CHK.items() if 'own' not in ck for k, v in r.items() if v[0] < 3.0 and v[2] in ('CV4_out', 'CV4_in', 'CV4_top', 'CV4_screws') and k in SOL], key=lambda t: t[0])[:8]   # rev 7 (Q4)
for gv, ck, k, v in _rows:
    try:
        q = {int(j): float(a_) for j, a_ in v[1].items()}; b_ = posed_one(SOL[k][0], SOL[k][1], q)
        if v[2] in ('CV4_out', 'CV4_in', 'CV4_top'): cov = [posed_one(PARTS[v[2]][0].val(), 4, q)]
        elif v[2] == 'CV4_screws': cov = [posed_one(PSC_, 4, q)]
        else: cov = [posed_one(h_, 5, q) for h_ in HV.values()] if v[2] == 'CV5' else [posed_one(SCRC, 5, q)]
        NBX[(ck, k)] = dict(sampled=gv, q=q, cover=v[2], exact=round(min(dist(c_, b_) for c_ in cov), 3), overlap_mm3=round(sum(float(c_.intersect(b_).Volume()) for c_ in cov), 3))
    except Exception as e: NBX[(ck, k)] = dict(sampled=gv, q=v[1], cover=v[2], exact='failed: %s' % str(e)[:60]); EXFB.append('neighbour exact ' + k)
    print('  neighbour exact', ck, '|', k, NBX[(ck, k)], flush=True)
def nbv(ck, k, v):
    e_ = NBX.get((ck, k))
    if e_ and isinstance(e_.get('exact'), float): return 0.0 if e_.get('overlap_mm3', 0) > 0.01 else min(e_['exact'], v[0] + 0.5)
    return v[0]
RES['neighbour_exact'] = {'%s | %s' % k: v for k, v in NBX.items()}
DOME_NEED = {'h_B4j4': 0.8}                                             # rev 7 (coordinator + arm session): static heads under the outboard pod; everything else keeps 1.2
VERD = {}; NBLOW = {}
for k, r in CHK.items():
    is_own = 'own' in k; need = 1.2 if is_own else 2.0; gk = k[:3]
    if k == OWN5: bad = {n: (OWNG.get(n, v[0]),) + tuple(v[1:]) for n, v in r.items() if OWNG.get(n, v[0]) < need - EPS}
    elif is_own:
        if 'h_B4j4' in r: _dx_dome['value'] = r['h_B4j4'][0]
        bad = {n: v for n, v in r.items() if v[0] < (DOME_NEED.get(n, need) if B_POD else need) - 0.05}   # CV4 rows; rev 7: the M4 heads under the dome have their own named need
    else: bad = {n: (nbv(k, n, v),) + tuple(v[1:]) for n, v in r.items() if nbv(k, n, v) < need - EPS}; NBLOW.update({'%s | %s' % (k, n): v[0] for n, v in bad.items()})
    VERD[k] = 'PASS' if not bad else 'FAIL ' + ', '.join(f'{n} {v[0]}' + (f' at cover pt {OWN_AT[gk][n]["cover_pt"]} ({v[2]})' if is_own and n in OWN_AT.get(gk, {}) else f' at {v[1]} ({v[2]})') for n, v in list(bad.items())[:8])
    print(k, '->', VERD[k], '| lowest:', list(r.items())[:8], flush=True)
print('neighbours under their need (exact where taken; need 2)', NBLOW, flush=True)
RES['gaps'] = {k: dict(list(r.items())[:14]) for k, r in CHK.items()}; RES['verdict_rows'] = VERD
RES['gap_method'] = ('point-sampled surfaces (covers 0.5 mm on a 0.03 tessellation, screw envelopes 0.5, arm 1.0 mm on 0.1, gripper 1.2 on 0.2): a sampled gap can read up to ~0.5 high. Own rows under 2.0 and '
                     f'neighbour rows under 3.0 (10 lowest) get the exact OCC distance, which is the gated value. Gaps above {UB} (12 for CV5 vs link 3, 25 at park) are written 99.0. q4 is swept {Q4S[0]} .. {Q4S[1]} '
                     '(1 deg past the soft limits). One-joint sweeps: every 2 deg incl. both ends after an exact (radius, axial) pre-filter, refined to 0.06 deg round each minimum below need + 1.5. '
                     'Two-joint sweeps: grid, then a pattern search to 0.1 deg from the 3 lowest grid poses of each part below need + 3. EVERY pose goes through fw_ok (A9 (1), V2-FOLD, V2-FOLDWRIST, A11, '
                     'wrist rule, V2-SS4); forbidden poses are skipped and counted (pose_counts). Each entry: [gap, pose, cover piece]; cover piece CV5_screws = a screw head / tip envelope.')
RES['placeholder_parts'] = 'GRIP_camlead_stub = the straight d6 x 40 camera-lead placeholder of the gripper STEP (not the routed lead); it is held to the same 2 mm but listed apart from GRIP_REAL'
if 'CV4' in GROUP:
    _c43 = CHK.get('CV4 vs link 3 + CV3 over q4, need 2', {})
    RES['cv4_in_vs_forearm_metal_over_q4'] = dict(lowest_any_cheek={k: _c43[k] for k in ('B3c', 'B3u') if k in _c43}, cv4_in_profile={k: dict(min=min(v, key=lambda t: t[1]), every_10_deg=v[::5]) for k, v in PROF.items() if v})
dump(); log('gap checks written')
if B_CV4: VERD['legacy keeper KP_J5 pilot'] = 'PASS' if (KCH.get('KP_J5', {}).get('pilot', {}).get('ok') and KCH['KP_J5'].get('gap_to_relief_pocket', 0) > 1.0 and KCH['KP_J5'].get('air_to_B4', 0) >= KAIR - 0.01) else 'FAIL see keeper_changes'
# ---- cables (s18 model: cable_screen.py's items / grids / fk): centre lines in the cover's link frame, pose by pose, under fw_ok (cable_screen.cloud_in only applies
# V2-FOLDWRIST and q4 <= 85: K-FWRULES1). gap = distance to the cover + screw cloud - cable radius. Need 3.0 (legacy EXT 1.0). Forbidden-pose rows are reported apart, not gated.
CSHIFT = ('loop J5', 'loop J5u', 'loop J6', 'loop J6u'); CABV = {}
FREE_LOOPS = ('loop J6', 'loop J5u'); BRUSH = {}; BRPT = {}; BRUSH_FRAC, PINCH_NEED, FEAT_NEED = 0.02, 13.0, 6.0     # rev 7: 'loop J6' also matches loop J6u
CAB_NEEDS = dict(CV4=3.0, CV5=3.0, EXT=1.0); CABG = (('CV4', 4, 'CV4S' if 'CV4S' in GROUP else 'CV4'), ('CV5', 5, 'CV5S'), ('EXT', 4, 'EXT')); cab_err = None; CAB = {}; CABX = {}; cposes = [0, 0]; slc = {}; slc_err = 'not run'
SLC_NEED, SLC_SAMP, SLC_MAX = 1.0, 0.4, 50.0; SLC_LIFT = {'loop J5u': 13.0} if ROOF else {}; SLC_K = 0.5   # rev 14: the free camera loop is LIFTED BY HAND before a half slides: every point of its centre line raised along +z by min(13, 0.5 x its length along the cable to the nearer fixed end); then it must clear the sliding half by 1.0 + 0.4 like every cable (rev 12 / 13 allowed -13 = always true)
#    # rev 12 (X4): the free loop that rests on the head roof may be pushed up to its approved lift
try:
    import io, contextlib
    if RENDER_ONLY: raise RuntimeError('RENDER_ONLY=1: cables skipped')
    if SWEEPS and not CABPART: raise RuntimeError('SWEEPS=%s: cables are in the part with the CAB unit' % SWEEPS)
    src = open(os.path.join(HERE, 'cable_screen.py')).read(); src = src[:src.index('def gap(')].replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = {HERE!r}')
    # rev 17 (Astra 2): LOOPS_DIR=<folder with the loop *.npz>: the loop clouds are read from there instead of v2_arm_r14/diag/loops. CABLE_FAST=<file>: another cable_fast.py (fixed runs).
    _cf0 = "src = open(os.path.join(AR, 'cable_fast.py')).read(); src = src[:src.index('R = {}; SC = {}')]"; _gl0 = "glob.glob(os.path.join(H, 'diag', 'loops', '*.npz'))"
    LOOPS_DIR = os.environ.get('LOOPS_DIR', ''); CABLE_FAST = os.environ.get('CABLE_FAST', '') or os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'cable_fast.py'))
    _ldir = os.path.abspath(LOOPS_DIR) if LOOPS_DIR else os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'diag', 'loops'))
    assert src.count(_cf0) == 1 and open(CABLE_FAST).read().count(_gl0) == 1, 'cable_screen.py / cable_fast.py do not read the loops the way rev 17 expects: LOOPS_DIR cannot be applied'
    assert os.path.isdir(_ldir) and glob.glob(os.path.join(_ldir, '*.npz')), 'no loop clouds in %s' % _ldir
    src = src.replace(_cf0, 'src = open(%r).read(); src = src[:src.index(%r)].replace(%r, %r)' % (CABLE_FAST, 'R = {}; SC = {}', _gl0, 'glob.glob(%r)' % os.path.join(_ldir, '*.npz')))
    LOOPF = {os.path.basename(f_): hashlib.md5(open(f_, 'rb').read()).hexdigest()[:8] for f_ in sorted(glob.glob(os.path.join(_ldir, '*.npz')))}
    RES['cable_inputs'] = dict(loops_dir=_ldir, loops_dir_from_env=bool(LOOPS_DIR), loop_files_md5=LOOPF, cable_fast=CABLE_FAST, cable_fast_md5=hashlib.md5(open(CABLE_FAST, 'rb').read()).hexdigest()[:8])
    print('CABLE INPUTS loops from %s (%s) md5 %s | cable_fast %s %s' % (_ldir, 'LOOPS_DIR' if LOOPS_DIR else 'default', LOOPF, CABLE_FAST, RES['cable_inputs']['cable_fast_md5']), flush=True)
    cs = {'__name__': 'cs'}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'cable_screen_part', 'exec'), cs)
    c_items, c_QR, c_fk = cs['items'], cs['QR'], cs['fk']; cnames = sorted(set(str(it[0]) for it in c_items)); print('cables in the model:', cnames, flush=True)
    if not any(n_.startswith('loop J5') for n_ in cnames) or not any(n_.startswith('loop J6') for n_ in cnames): cab_err = 'cable model has no J5 / J6 loops (v2_arm_r14/diag/loops/*.npz not in this checkout?)'; print('  !!', cab_err, flush=True)
    for gk, li, gg in CABG:
        if gk not in GROUP: continue
        CAB[gk] = {}; CABX[gk] = {}
        for n_, L_, dc, xc_, own_ in c_items:
            n_ = str(n_); js = [j for j in range(min(L_, li) + 1, max(L_, li) + 1) if j not in own_]
            if len(js) > 2: continue                                           # as cable_fast.py: only the joints next to the cable's link
            grids = [np.unique(np.r_[0.0, np.linspace(*c_QR[j], 9)]) for j in js]; xc_ = np.asarray(xc_, float)
            for combo in (itertools.product(*grids) if js else [()]):
                q = {int(a_): float(b_) for a_, b_ in dict(own_).items()}; q.update({int(j): float(v_) for j, v_ in zip(js, combo)})
                if not cs['allowed'](q): continue                              # the cable model's own range (q4 <= 85)
                legal = fw_ok(q); cposes[0 if legal else 1] += 1
                Rc, tc = c_fk(L_, q); Rs, ts = c_fk(li, q); R4, t4 = c_fk(4, q); tgt = CAB[gk] if legal else CABX[gk]
                for vn_, dz_ in ((('unshifted', 0.0), ('shifted -TSH5 along link-4 z', -A['TSH5'])) if n_ in CSHIFT else (('unshifted', 0.0),)):
                    loc = (xc_ @ Rc.T + tc + R4[:, 2] * dz_ - ts) @ Rs                       # K-STALECLOUD1: the cloud as stored, and moved with link 5+ by the SH5 shim
                    if n_ in CSHIFT and legal and gk == 'CV5': CABV.setdefault(n_, {}).setdefault(vn_, 99.0)
                    if gk == 'CV4' and legal and B_POD and n_.startswith(FREE_LOOPS):           # rev 7 (Q2): contact statistics of the free loops against the pod skins (not the screws)
                        br = BRUSH.setdefault(n_, dict(points=0, surface_inside_cover_zone=0, within_3=0, min_gap=99.0, zone=None)); br['points'] += len(loc)
                        for tk in GROUP['CV4']:
                            d_, i_ = TREE[tk].query(loc, distance_upper_bound=dc / 2 + 3.0, workers=-1); m3 = np.isfinite(d_)
                            if not m3.any(): continue
                            g_ = d_[m3] - dc / 2; cp_ = CPT[tk][i_[m3]]; br['within_3'] += int(m3.sum()); br['surface_inside_cover_zone'] += int((g_ < 0).sum()); br['min_gap'] = min(br['min_gap'], round(float(g_.min()), 2))
                            lo_, hi_ = cp_.min(0), cp_.max(0); br['zone'] = (lo_, hi_) if br['zone'] is None else (np.minimum(br['zone'][0], lo_), np.maximum(br['zone'][1], hi_))
                            key_ = tuple(sorted(q.items())); BRPT.setdefault(key_, []).append(cp_[::3])
                    for tk in GROUP[gg]:
                        lo, hi = BBX[tk]; m_ = np.all((loc > lo - 20) & (loc < hi + 20), axis=1)
                        if not m_.any(): continue
                        d, i = TREE[tk].query(loc[m_], distance_upper_bound=20.0, workers=-1); j = int(np.argmin(d))
                        if not np.isfinite(d[j]): continue
                        gv_ = round(float(d[j] - dc / 2), 2)
                        if n_ in CSHIFT and legal and gk == 'CV5': CABV[n_][vn_] = min(CABV[n_][vn_], gv_)
                        if gv_ < tgt.get(n_, dict(gap=1e9))['gap']: tgt[n_] = dict(gap=gv_, d=dc, link=L_, q=q, cover=tk, cloud=vn_, cable_pt=r1(loc[m_][j]), cover_pt=r1(CPT[tk][i[j]]))
        CAB[gk] = dict(sorted(CAB[gk].items(), key=lambda t: t[1]['gap'])); CABX[gk] = {k: v for k, v in CABX[gk].items() if v['gap'] < CAB_NEEDS[gk]}
        print('cable gaps %s (need >= %g): gap, pose, cover piece, cable point, cover point' % (gk, CAB_NEEDS[gk]), dict(list(CAB[gk].items())[:8]), flush=True)
        for k, v_ in CAB[gk].items():
            if v_['gap'] < CAB_NEEDS[gk] - EPS: print('  CABLE UNDER %g:' % CAB_NEEDS[gk], gk, k, v_, flush=True)
    print('cable clouds (K-STALECLOUD1): loop files ref/loops_fbfa5453 (12-14) predate the SH5 shim; arm now', MD5, '-> loops J5 / J5u / J6 / J6u screened BOTH as stored and shifted %.3f along the link-4 frame z; the lower gap is gated.' % -A['TSH5'],
          'min gap per cloud (legal poses; 99.0 = nothing within 20):', CABV, '| gated cloud per loop:', {k: min(v_, key=v_.get) for k, v_ in CABV.items()}, flush=True)
    print('cable poses', dict(legal=cposes[0], firmware_forbidden_not_gated=cposes[1]), '| under the need only in firmware-forbidden poses (reported, NOT gated):', CABX, '| error', cab_err, flush=True)
    try:                                                                       # slide-off against the cables in their home shape (as soap_upperarm.py): sampled, along +-y
        for nm_, sv in SERVICE.items():
            dy = sv['d'][1]; Xh = CP[nm_]; t2 = cKDTree(Xh[:, [0, 2]]); lo2, hi2 = Xh[:, [0, 2]].min(0), Xh[:, [0, 2]].max(0); e_ = {}; pick = {}
            for i_, it in enumerate(c_items):
                a_ = sum(abs(float(v_)) for j, v_ in dict(it[4]).items())          # the stored shape nearest to home
                if str(it[0]) not in pick or a_ < pick[str(it[0])][0]: pick[str(it[0])] = (a_, i_)
            for n_, (a_, i_) in sorted(pick.items()):
                _, L_, dc, xc_, own_ = c_items[i_]; q = {int(j): float(v_) for j, v_ in dict(own_).items()}
                Rc, tc = c_fk(L_, q); Rs, ts = c_fk(5, q); R4, t4 = c_fk(4, q); loc = (np.asarray(xc_, float) @ Rc.T + tc - ts) @ Rs; r_ = dc / 2.0; bst = None; lift_ = None
                if n_ in SLC_LIFT and len(loc) > 2:
                    s_ = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(loc, axis=0), axis=1))]; lift_ = np.minimum(SLC_LIFT[n_], SLC_K * np.minimum(s_, s_[-1] - s_)); loc = loc + np.outer(lift_, (0.0, 0.0, 1.0))
                if n_ in CSHIFT: loc = np.vstack([loc, loc + (R4[:, 2] * -A['TSH5']) @ Rs])      # both clouds (K-STALECLOUD1)
                for c in loc[np.all((loc[:, [0, 2]] > lo2 - 12) & (loc[:, [0, 2]] < hi2 + 12), axis=1)]:
                    ii = t2.query_ball_point(c[[0, 2]], r_ + 6.0)
                    if not ii: continue
                    p = Xh[ii]; s0 = np.clip((c[1] - p[:, 1]) * dy, 0.0, SLC_MAX); dd = np.sqrt((p[:, 0] - c[0]) ** 2 + (p[:, 2] - c[2]) ** 2 + (p[:, 1] + dy * s0 - c[1]) ** 2) - r_; j = int(np.argmin(dd))
                    if bst is None or dd[j] < bst[0]: bst = (float(dd[j]), float(s0[j]), p[j], c, float(np.linalg.norm(p[j] - c) - r_))
                if bst is not None and bst[0] < 6.0:
                    e_[n_] = dict(slide_min_gap=round(bst[0], 2), at_slide=round(bst[1], 1), cover_pt_installed=r1(bst[2]), cable_pt=r1(bst[3]), installed_gap_same_pair=round(bst[4], 2), d=dc,
                                  cable_shape_pose=q, need=SLC_NEED + SLC_SAMP, lifted_by_hand=None if lift_ is None else dict(max_lift=round(float(lift_.max()), 1), rule='+z by min(%g, %g x length to the nearer end)' % (SLC_LIFT[n_], SLC_K), loop_length=round(float(s_[-1]), 1)), ok=bool(bst[0] >= SLC_NEED + SLC_SAMP))
            slc[nm_] = dict(sorted(e_.items(), key=lambda t: t[1]['slide_min_gap']))
        slc_err = None
    except Exception as e: slc_err = str(e)[:200]
except Exception as e: cab_err = 'not run: %s' % str(e)[:200]; print('cable check not run:', e, flush=True)
RES['cable_cloud_variants'] = dict(loops=CSHIFT, min_gap_per_cloud=CABV, clouds_made_with='ref/loops_fbfa5453, 12-14, before the SH5 shim', arm_now=MD5, shift=-A['TSH5'], gated='the lower of the two'); RES['cable_min_gap'] = CAB; RES['cable_forbidden_pose_gap_under_need'] = CABX; RES['cable_error'] = cab_err; RES['cable_poses'] = dict(legal=cposes[0], firmware_forbidden_not_gated=cposes[1]); RES['cable_needs'] = CAB_NEEDS
RES['slide_off_cables'] = dict(by_half=slc, error=slc_err, need=SLC_NEED, sampling_allowance=SLC_SAMP, slide_mm=SLC_MAX, note='cable shapes at home (the stored shape nearest to q 0); sampled centre line to cover, the half moved along its removal direction')
print('slide-off vs cables at home (sampled gap under 6 listed; need %g + %g sampling; free loop lifted by hand first, +z by min(lift, %g x length to the nearer end): %s)' % (SLC_NEED, SLC_SAMP, SLC_K, SLC_LIFT), slc, 'error', slc_err, flush=True)
cab_low = {'%s | %s' % (gk, k): v_['gap'] for gk, r in CAB.items() for k, v_ in r.items() if v_['gap'] < CAB_NEEDS[gk] - EPS and not (gk == 'CV4' and B_POD and k.startswith(FREE_LOOPS)) and not (gk == 'CV5' and ROOF and k == 'loop J5u')}
# rev 17 (Astra 2): the rows the line above leaves out of cables_ge_3 (free loops against the fork-leg covers, the camera loop against the head): every one printed with its
# gap and pose, and a second boolean that counts them. No geometry follows from it here: the arm session re-routed these leads; the rows are to be re-read with the new clouds.
cab_excl = {'%s | %s' % (gk, k): v_ for gk, r in CAB.items() for k, v_ in r.items() if (gk == 'CV4' and B_POD and k.startswith(FREE_LOOPS)) or (gk == 'CV5' and ROOF and k == 'loop J5u')}
cab_excl_low = {k: v_['gap'] for k, v_ in cab_excl.items() if v_['gap'] < CAB_NEEDS[k[:3]] - EPS}
for k, v_ in cab_excl.items():
    dex('cable row left out of cables_ge_3: %s' % k, 'every cable >= %g from every cover' % CAB_NEEDS[k[:3]], 'contact allowance (coordinator + arm session 12-15): gated by contact share / no pinch / lift instead',
        'gap %s at pose %s, cover piece %s, cloud %s, cable point %s' % (v_['gap'], v_.get('q'), v_.get('cover'), v_.get('cloud'), v_.get('cable_pt')), 'free loop; route changed by the arm session on 12-16, clouds to be replaced')
RES['cable_rows_excluded_from_cables_ge_3'] = cab_excl; RES['cable_excluded_under_need'] = cab_excl_low
print('cables: rows left out of cables_ge_3 (free loops):', {k: v_['gap'] for k, v_ in cab_excl.items()}, '| under their need:', cab_excl_low, flush=True)
# rev 7 (Q2): the free loops against the pods. CONTACT ALLOWANCE (coordinator + arm session 12-15), not a clearance: reported, and gated on (a) the share of loop points whose
# surface is inside the cover's surface zone, (b) no screw recess / shoulder-screw hole in the zone a loop can reach, (c) NO PINCH: every link-5 / link-6 body and the head >= 13
# from the reachable pod points at the loop's own poses, (d) the outer edges R3.
BRV = {}; fd = {}; HRIS = None; RPIN = {}; PINCH = dict(min=99.0, body=None, pose=None, cover_pt=None, poses=0, need=PINCH_NEED)
# rev 15a (12-16, after job 53 A7): the camera-lead placeholder of the gripper STEP (kind 'placeholder') is the root of the free loop itself, not a body that can
# pinch it: it is measured and printed (PINCH_PH) but no longer gated. Job 53 read 12.69 to it (need 13) and nothing else was recorded. CHECK ONLY: no geometry change.
PINCH_PH = dict(min=99.0, body=None, pose=None, cover_pt=None, gated=False)
if B_POD and cab_err is None:
    for n_, br in BRUSH.items():
        BRV[n_] = dict(points=br['points'], within_3=br['within_3'], surface_inside_cover_zone=br['surface_inside_cover_zone'], fraction=round(br['surface_inside_cover_zone'] / max(br['points'], 1), 4), min_gap=br['min_gap'],
                       contact_zone_bbox=None if br['zone'] is None else [round(float(c_), 1) for c_ in np.r_[br['zone'][0], br['zone'][1]]])
    feats = [np.array(v_['seat'], float) for v_ in PSCR.values()] + [np.array((X4, min(A['y_brg4'], A['y_brg4b']) - CAP_CL - T, Z4), float)]
    allc = np.vstack([c_ for l_ in BRPT.values() for c_ in l_]) if BRPT else np.zeros((0, 3)); fd = {}
    for i_, f_ in enumerate(feats):
        fd[(list(PSCR) + ['SS4 hole'])[i_]] = round(float(np.linalg.norm(allc - f_, axis=1).min()), 1) if len(allc) else 99.0
    try:
        pn = [k_ for k_ in names_of(5, 6)] + [k_ for k_ in ('CV5_L', 'CV5_R', 'CV5_screws') if k_ in NB]
        for key_, l_ in BRPT.items():
            q = dict(key_); C_ = np.vstack(l_); tc_ = cKDTree(C_); Rc, oc = xform(4, q); PINCH['poses'] += 1; lo_, hi_ = C_.min(0) - 20.0, C_.max(0) + 20.0
            for k_ in pn:
                X_, ln_, kind_ = NB[k_]; Rn, on = xform(ln_, q); Xh = (X_ @ Rn.T + on - oc) @ Rc; m_ = np.all((Xh > lo_) & (Xh < hi_), axis=1)
                if not m_.any(): continue
                d_, i_ = tc_.query(Xh[m_], distance_upper_bound=20.0, workers=-1); j_ = int(np.argmin(d_))
                P_ = PINCH_PH if kind_ == 'placeholder' else PINCH
                if np.isfinite(d_[j_]) and d_[j_] < P_['min']: P_.update(min=round(float(d_[j_]), 2), body=k_, pose=q, cover_pt=r1(C_[i_[j_]]))
    except Exception as e: PINCH['error'] = str(e)[:120]
    RES['free_loop_contact'] = dict(allowance='free loops J6 / J6u / J5u may touch the smooth pod faces (gap >= 0); this row is a contact allowance, not a clearance', loops=BRV, gate_fraction=BRUSH_FRAC,
                                    reach_zone_to_recesses_and_holes=fd, reach_zone_feature_need=FEAT_NEED, no_pinch=PINCH, no_pinch_loop_root_placeholder_not_gated=PINCH_PH, edges=PODR,
                                    not_modelled='the loop pushed aside by the cover; seams (the pods have none on their faces); print surface finish')
    HRIS = None
    if FORKROOF and 'CV4_out' in CPT:
        C_ = CPT['CV4_out']; m_ = C_[:, 2] >= RZ0 - 0.1; HRIS = round(float(np.hypot(C_[m_, 0] - RISER[0], C_[m_, 1] - RISER[1]).min()), 2)
    RES['free_loop_contact']['hood_to_riser_exit_horizontal'] = dict(min=HRIS, need=RISER_NEED); RES['free_loop_contact']['hood_edges'] = HOODR
    print('CONTACT BLOCK fork roof (on CV4_out): horizontal distance to the riser exit', HRIS, 'need', RISER_NEED, '| hood edges', HOODR, flush=True)
    RPIN = dict(need=PINCH_NEED, min=None)
    e5 = CAB.get('CV5', {}).get('loop J5u')
    if ROOF and e5:
        RPIN.update(loop_gap=e5['gap'], pose=e5['q'], cable_pt=e5['cable_pt'], cover_pt=e5['cover_pt'], cloud=e5['cloud'])
        if e5['gap'] < 3.0:
            try:
                q = {int(a_): float(b_) for a_, b_ in e5['q'].items()}; R5_, o5_ = xform(5, q); pw = np.array(e5['cover_pt'], float) @ R5_.T + o5_; best = (99.0, None)
                for k_ in names_of(4) + [n_ for n_ in ('CV4_out', 'CV4_in', 'CV4_top') if n_ in NB]:
                    X_, ln_, kind_ = NB[k_]; Rn, on = xform(ln_, q); d_ = float(np.linalg.norm(X_ @ Rn.T + on - pw, axis=1).min())
                    if d_ < best[0]: best = (round(d_, 2), k_)
                RPIN.update(min=best[0], body=best[1])
            except Exception as e: RPIN['error'] = str(e)[:100]
    RES['free_loop_contact']['roof_vs_loop_J5u'] = RPIN
    print('CONTACT BLOCK roof: loop J5u against the head roof (allowance), nearest link-4 body to the touched roof point (need %g)' % PINCH_NEED, RPIN, flush=True)
    print('free loops vs pods (CONTACT ALLOWANCE): per loop', BRV, '| reach zone to screw recesses / SS4 hole', fd, '| no pinch (need %g)' % PINCH_NEED, PINCH, '| loop root placeholder (printed, NOT gated)', PINCH_PH, '| edges', PODR, flush=True)
# ---- verdict: every check is a boolean; not run / missing input = False
V = dict(VO)
V.update(sweep_units_ran=bool(UNITHIT == set(u_[0] for u_ in MYUNITS if u_[0] != 'CAB')), inputs_complete=bool(not MISSING and not ROWS_NOT_RUN), sweep_rows_ran=not ROWS_NOT_RUN, slide_off=bool(SLIDE) and len(sl) == 2 and not any(sl.values()),
         slide_off_cables=bool(slc_err is None and len(slc) == 2 and all(v_['ok'] for h_ in slc.values() for v_ in h_.values())),
         neighbours_ge_2=bool(len(CHK) >= ((2 + (1 if UNITHIT else 0)) if SWEEPS else 6)) and all(v_ == 'PASS' for k, v_ in VERD.items() if 'own' not in k),
         cables_model_run=cab_err is None and 'CV5' in CAB, cables_ge_3=bool(cab_err is None and 'CV5' in CAB and not cab_low), cables_ge_3_incl_excluded_loops=bool(cab_err is None and 'CV5' in CAB and not cab_low and not cab_excl_low), cables_shifted_and_unshifted=bool(cab_err is None and CABV and all(len(v_) == 2 for v_ in CABV.values())), exact_checks_no_fallback=not EXFB)
if B_POD: V.update(free_loops_no_penetration=bool(BRV) and all(v_['min_gap'] >= 0.0 for k_, v_ in BRV.items() if k_ != 'loop J5u'), hood_j5u_lift_le_13=bool(BRV.get('loop J5u', dict(min_gap=99.0))['min_gap'] >= -13.0))
if FORKROOF: V.update(hood_riser_exit_ge_15=bool(HRIS is not None and HRIS >= RISER_NEED))
if ROOF4: V.update(hood_edges_r3=bool(HOODR) and all(v_ != 'square' for v_ in HOODR.values()))
if B_POD and ROOF: V.update(roof_corner_no_pinch_13=bool('error' not in RPIN and (RPIN.get('loop_gap', 99.0) >= 3.0 or (RPIN.get('min') or 0.0) >= PINCH_NEED)))
if B_POD: V.update(dome_under_gripper_plane_2=bool(HUB_OPEN or LEGO + PODH + DOME_H <= A['yg'] - 2.0 + EPS), cv4_m4_dome_ge_0p8=bool(HUB_OPEN or CHK.get(OWN4, {}).get('h_B4j4', (0,))[0] >= 0.8 - 0.05), free_loops_contact_fraction_ok=bool(BRV) and all(v_['fraction'] <= BRUSH_FRAC for k_, v_ in BRV.items() if not (ROOF4 and k_ == 'loop J5u')),   # rev 14: loop J5u is CARRIED by the fork roof (approved lift <= 13, gate hood_j5u_lift_le_13): its share is printed, not gated
                 
                  free_loop_zone_clear_of_recesses=bool(BRV) and all(v_ >= FEAT_NEED for v_ in fd.values()), free_loop_no_pinch_13=bool(BRV) and 'error' not in PINCH and PINCH['min'] >= PINCH_NEED, brush_edges_r3=bool(PODR) and all(v_ == 'fillet' for v_ in PODR.values()))
if B_PL: V.update(cv4_own_ge_1p2=VERD.get(OWN4) == 'PASS', cv4_rows_present=all(k_ in CHK for k_ in (OWN4, 'CV4 vs link 3 + CV3 over q4, need 2', 'CV4 vs link 5 + CV5 over q5, need 2', 'CV4 vs link 6 over q5 x q6, need 2') if not SWEEPS or 'own' in k_ or unit_of(k_) is not None), cv4_cables_run=cab_err is None and 'CV4' in CAB)
NOTEV = sorted(k_ for k_ in V if (SWEEPS and k_ in ('exact_home_overlap_none', 'seat_wall_probe_ok')) or (SWEEPS and not CABPART) and (k_.startswith(('slide_off', 'cables_', 'free_loop', 'hood_j5u', 'hood_riser', 'roof_corner')) or k_ == 'cv4_cables_run'))
V['not_true'] = sorted(k for k, v_ in V.items() if isinstance(v_, bool) and not v_ and k not in NOTEV and k not in INFO_GATES); V['all_true'] = not V['not_true'] and not SWEEPS
V['information_only_not_in_all_true'] = {k_: V.get(k_) for k_ in INFO_GATES}
if SWEEPS: V['not_evaluated_here'] = NOTEV; V['rows_in_the_other_job'] = list(SKIPROWS); V['all_true_' + SWEEPS] = not V['not_true']
RES['verdict'] = V; RES['exact_fallbacks'] = EXFB
gate_units('sweep ' + SWEEPS if SWEEPS else 'full', V, NOTEV)
RES['verdict_notes'] = dict(all_true='every boolean above True. It says nothing about the open_items (assumed tie bodies, plain rear nut, untied cup rear seam, seam gap / crush ribs on a real print, z-up key, no vents, no slice) and nothing about what rev 6 leaves bare (open_items)',
                            neighbours_ge_2='all sweep rows incl. the screw envelopes, exact where a row is within 1.0 of its need', inputs_complete='False while CV3_out.step / CV3_in.step is missing in out/soap, or while any sweep row did not run (K-EMPTYROW1: rows)')
for k, v in VERD.items(): print('verdict row', k, '->', v, flush=True)
print('open items', RES['open_items'], flush=True)
if RENDER_ONLY: print('RENDER_ONLY=1: build + render only; the VERDICT below is NOT a result (sweeps, cables, exact overlaps, slide-off skipped)', flush=True)
print_dex()
print('VERDICT', V, flush=True); print('all_true', V['all_true'], '| not True now:', V['not_true'], flush=True)
if SWEEPS: print('all_true_%s' % SWEEPS, V['all_true_' + SWEEPS], '| not True here:', V['not_true'], '| gates NOT evaluated in this job:', NOTEV, '| pose rows in other parts:', SKIPROWS, '| all_true = pass_own_only (OWNONLY run) and all_true_<part> of EVERY part (never from one job)', flush=True)
dump(); log('checks written')
RC = 3 if STRAY else 0

# ================================================= renders (RENDER=0 skips; CQW = folder that holds the cqw package)
if not RENDER: log('done (RENDER=0)'); sys.exit(RC)
CQW = os.environ.get('CQW', '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop'); sys.path.insert(0, CQW)
try: from cqw import render as R
except Exception as e: print('renders skipped: cqw.render not importable from', CQW, e, flush=True); log('done (no renders)'); sys.exit(RC)
COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.55, 0.57, 0.6), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72),
           bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24), capenv=(0.22, 0.22, 0.24))
W = (0.95, 0.95, 0.93); W2 = (0.9, 0.93, 0.97); ORANGE = (1.0, 0.45, 0.0); GREYC = (0.8, 0.8, 0.82); RED = (0.85, 0.15, 0.15); BRASS = (0.8, 0.62, 0.35); MAG = (0.85, 0.2, 0.75)
RES['render_colours'] = dict(CV5_L='white (0.95, 0.95, 0.93)', CV5_R='white (0.95, 0.95, 0.93); bluish white (0.9, 0.93, 0.97) in the CV5_halves_* and CV5_tie_* views and when drawn alone',
                             forearm_covers_CV3='light grey (0.8, 0.8, 0.82), in every view with the arm', cover_screws='red (0.85, 0.15, 0.15): tie + 2 floor screws, nominal', nuts='brass (0.8, 0.62, 0.35), same as bought parts',
                             assumed_tie_bodies='magenta (0.85, 0.2, 0.75): ASSUMED strap + head on the KP_J6T tongue', arm_by_kind=COL, audit_views='brackets (sheet metal) orange (1.0, 0.45, 0.0)',
                             gripper='proxy colour (0.62, 0.66, 0.72)', not_drawn='cables, arm_v2b cover placeholders (h_CVsk*), the GRIP envelope',
                             alone_views='CV5_L_* / CV5_R_* (inside, outside, in_*, tie_*): ONE half with nothing else (no arm, no screws); CV5_pair_*: both halves + the 3 screws + nuts, no arm',
                             same_cameras_as_rev4='home_*, tie_from_*, halves_*, audit_*, inside_out, q4_*, q5_90_top, q5_m88_q6_90_iso_in, park_zoom, L/R_inside*, L/R_outside (compare with out/cloud28/soap)')
print('render colour map (K-RENDERCOLOR1)', RES['render_colours'], flush=True); dump()
def scene(q, covers=True, audit=False, hide=(), tint=False, cv3col=None):
    it = []
    def add(s, col):
        Pp, Tt, _ = R._tris(s, 0.3); it.append((Pp, Tt, np.tile(col, (len(Tt), 1)), []))
    for k, (s_, li, kind) in P.items():
        if SKIP(k, kind): continue
        add(posed_one(s_, li, q), ORANGE if audit and kind == 'bracket' else COL.get(kind, (0.5, 0.5, 0.5)))
    add(posed_one(GR, 6, q), COL['proxy'])
    if B_CV4: add(posed_one(kp5_ext.val(), 4, q), COL['print'])
    for s_ in CV3.values(): add(posed_one(s_, 3, q), cv3col or GREYC)
    for k, v in EXTRA.items(): add(posed_one(v[0], v[1], q), MAG)
    if covers:
        for nm, (s_, li) in PARTS.items():
            if nm not in hide: add(posed_one(s_.val(), li, q), W2 if (tint and nm == 'CV5_R') else W)
        for k, s_ in SCRS.items(): add(posed_one(s_, 5, q), RED)
        for k, s_ in PSS.items(): add(posed_one(s_, 4, q), RED)
        for k, nb_ in NUTB.items(): add(posed_one(nb_['solid'], 5, q), BRASS)
    return R._vtk_scene(it, (1500, 1050))
def alone(sh, col):
    Pp, Tt, _ = R._tris(sh, 0.2); return R._vtk_scene([(Pp, Tt, np.tile(col, (len(Tt), 1)), [])], (1500, 1050))
def alone_n(items):
    it = []
    for sh, col in items:
        Pp, Tt, _ = R._tris(sh, 0.2); it.append((Pp, Tt, np.tile(col, (len(Tt), 1)), []))
    return R._vtk_scene(it, (1500, 1050))
def FKY(sg): return ((RIB_R[0] + LEDX[0]) / 2 + 4.0, sg * (HW1 - 3.0), (LEDZ[0] + PADZ[1]) / 2)        # focus between the ledge and the pad / fork ribs of one half
def shot(vt, dvec, path, f, sc, up=(0, 0, 1)):
    vtk_, ren, w = vt; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.array(f, float); d = np.asarray(dvec, float); d /= np.linalg.norm(d)
    cam.SetFocalPoint(*f); cam.SetPosition(*(f + 3000 * d)); cam.SetViewUp(*up); cam.SetParallelScale(sc); ren.ResetCameraClippingRange()
    light = vtk_.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(0.3, 0.6, 1); ren.RemoveAllLights(); ren.AddLight(light)
    w.Render(); f_ = vtk_.vtkWindowToImageFilter(); f_.SetInput(w); f_.ReadFrontBufferOff(); f_.Update()
    wr = vtk_.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f_.GetOutputPort()); wr.Write(); print('wrote', path, flush=True)
FOC = (590.0, 0.0, 292.0); FH = (612.0, 0.0, 298.0); FT = (TIE_X, 0.0, TIE_Z)
def foc(q): return posed_one(cq.Vertex.makeVertex(*FOC), 4, q).Center().toTuple()
PN = lambda n: os.path.join(OUT, f'CV5_{n}.png')
ISO_F, ISO_O, ISO_IN = (1, -1.3, 0.8), (0.9, 1.3, 0.7), (0.5, -1.4, 0.5)
try:
    # each half ALONE: inside (seen from the split side) and outside
    vt = alone(HV['CV5_L'], W); shot(vt, (0.35, -1.0, 0.45), PN('L_inside'), FH, 75); shot(vt, (-0.5, -1.0, -0.5), PN('L_inside_below'), FH, 75); shot(vt, (0.5, 1.0, 0.45), PN('L_outside'), FH, 75)
    # rev 5: closer inside views of ONE half alone: pad + fork ribs + ledge, the lap nut slots (crush ribs), the tie block / nut slot
    shot(vt, (0.45, -1.0, 0.35), PN('L_in_pad_ribs_ledge'), FKY(1), 26); shot(vt, (-0.45, -1.0, 0.35), PN('L_in_pad_ribs_ledge_b'), FKY(1), 26)
    shot(vt, (-0.2, -1.0, 0.6), PN('L_in_lap_rear_slot'), (LAP[0][0], LAP[0][2] - 2.0, ZF + 3.0), 13); shot(vt, (0.2, -1.0, 0.6), PN('L_in_lap_front_slot'), (LAP[1][0], LAP[1][2] - 2.0, ZF + 4.0), 13)
    shot(vt, (0.25, -0.5, 1.0), PN('L_tie_block_slot'), FT, 14); shot(vt, (0.6, -1.0, -0.2), PN('L_in_vault_step_web'), (XT0, 24.0, ZC - 8.0), 22)
    vt = alone(HV['CV5_R'], W2); shot(vt, (0.35, 1.0, 0.45), PN('R_inside'), FH, 75); shot(vt, (-0.5, 1.0, -0.5), PN('R_inside_below'), FH, 75); shot(vt, (0.5, -1.0, 0.45), PN('R_outside'), FH, 75)
    shot(vt, (0.45, 1.0, 0.35), PN('R_in_pad_ribs_ledge'), FKY(-1), 26); shot(vt, (0.1, 0.8, 1.0), PN('R_in_floor_pads_fences'), (X5 + 20.0, -9.0, ZF + 2.0), 55)
    shot(vt, (0.5, -1.0, 0.6), PN('R_tie_boss_hood'), FT, 14); shot(vt, (0.3, 1.0, -0.5), PN('R_tie_hood_from_below'), FT, 14)
    # the two halves together with NOTHING else: the split gap, the rear cup seam (hidden by B4 at home), the saddle
    vt = alone_n([(HV['CV5_L'], W), (HV['CV5_R'], W2)] + [(s_, RED) for s_ in SCRS.values()] + [(nb_['solid'], BRASS) for nb_ in NUTB.values()])
    shot(vt, (-1.0, 0.12, 0.25), PN('pair_rear_seam'), (X5 - 20.0, 0.0, (ZF + ZC) / 2), 42); shot(vt, (-1.0, 0.0, 0.001), PN('pair_rear_square'), (X5, 0.0, (ZF + ZC) / 2 + 10.0), 50)
    shot(vt, (0.001, 0.001, 1), PN('pair_top'), FH, 62, (1, 0, 0)); shot(vt, ISO_F, PN('pair_iso_front'), FH, 75); shot(vt, (1.0, 0.0, 0.001), PN('pair_front_square'), (XE, 0.0, Z6), 45)
    shot(vt, (0.5, -1.0, 0.9), PN('pair_saddle_from_R'), FT, 16); shot(vt, (0.5, 1.0, 0.9), PN('pair_saddle_from_L'), FT, 16)
    # home, with the forearm cover (light grey)
    vt = scene({})
    shot(vt, ISO_F, PN('home_iso_front'), FOC, 130); shot(vt, ISO_O, PN('home_iso_out'), FOC, 130); shot(vt, (0.001, -1, 0.001), PN('home_side_in'), FOC, 130); shot(vt, (0.001, 1, 0.001), PN('home_side_out'), FOC, 130)
    shot(vt, (0.4, -0.6, -1), PN('home_below'), FOC, 130); shot(vt, (0.001, 0.001, 1), PN('home_top'), FOC, 130, (1, 0, 0)); shot(vt, (-1, 0.25, 0.35), PN('home_rear_seam'), FH, 70)
    shot(vt, (0.5, -1.0, 0.9), PN('tie_from_R'), FT, 32); shot(vt, (0.5, 1.0, 0.9), PN('tie_from_L'), FT, 32)
    vt = scene({}, tint=True); shot(vt, ISO_F, PN('halves_iso_front'), FH, 80); shot(vt, (0.2, -0.3, 1), PN('halves_top'), FH, 80, (1, 0, 0)); shot(vt, (0.3, -0.5, -1), PN('halves_below'), FH, 80)
    vt = scene({}, audit=True); shot(vt, ISO_F, PN('audit_iso_front'), FOC, 130); shot(vt, ISO_O, PN('audit_iso_out'), FOC, 130)
    vt = scene({}, hide=('CV5_L',)); shot(vt, ISO_O, PN('inside_out'), FH, 80)                          # CV5_L removed: laps, nuts, pads, the R boss and hood from the +y side
    for tag, q in (('q4_85', {4: 85.0}), ('q4_m88', {4: -88.0})): vt = scene(q); shot(vt, ISO_F, PN(tag + '_iso_front'), foc(q), 150)
    q = {5: 90.0}; vt = scene(q); shot(vt, (0.001, 0.001, 1), PN('q5_90_top'), foc(q), 110, (1, 0, 0))                     # the vault / top slot and the saddle beside the B4 tab edge
    shot(vt, (0.15, -1.0, 0.3), PN('q5_90_rear_seam'), posed_one(cq.Vertex.makeVertex(X5 - RCUP, 0.0, (ZF + ZC) / 2), 5, q).Center().toTuple(), 55)   # rev 5: at q5 90 the cup's rear seam faces -y, clear of B4
    q = {5: -88.0, 6: 90.0}; vt = scene(q); shot(vt, ISO_IN, PN('q5_m88_q6_90_iso_in'), foc(q), 130)                       # gripper + camera lead beside the bare inboard leg (closest allowed pose)
    vt = scene(PARK); shot(vt, ISO_F, PN('park_zoom'), foc(PARK), 170)
    q = {5: -90.0}; vt = scene(q); shot(vt, (0.001, 0.001, 1), PN('q5_m90_top'), foc(q), 110, (1, 0, 0))                    # rev 8: top views at q5 0 (home_top), +90 (q5_90_top), -90
    vt = alone_n([(HV['CV5_L'], W), (HV['CV5_R'], W2)]); shot(vt, (-0.8, 0.6, 0.7), PN('roof_pair_rear_iso'), (638.0, 0.0, 335.0), 40); shot(vt, (0.7, -0.7, 0.8), PN('roof_pair_front_iso'), (638.0, 0.0, 335.0), 40)
    vt = alone(HV['CV5_L'], W); shot(vt, (-0.3, -1.0, 0.4), PN('roof_L_inside'), (638.0, 0.0, 335.0), 32)
    # rev 6: the whole wrist from 6 sides at home (side_in / side_out / top / below above + front + rear), each joint at both ends of its travel, the plates alone
    vt = scene({}); shot(vt, (1, 0.001, 0.001), PN('home_front'), FOC, 130); shot(vt, (-1, 0.001, 0.001), PN('home_rear'), FOC, 130); shot(vt, (0.001, 0.001, -1), PN('home_bottom_square'), FOC, 130, (1, 0, 0))
    shot(vt, (0.6, 1.0, 0.35), PN('home_plate_out'), (X4 + 25.0, LEGO, Z4), 70); shot(vt, (0.6, -1.0, 0.35), PN('home_plate_in'), (X4 + 25.0, LEGI, Z4), 70)
    for tag, q in (('q5_90', {5: 90.0}), ('q5_m90', {5: -90.0}), ('q6_135', {6: 135.0}), ('q6_m135', {6: -135.0})):
        vt = scene(q); shot(vt, ISO_F, PN(tag + '_iso_front'), foc(q), 150); shot(vt, ISO_O, PN(tag + '_iso_out'), foc(q), 150)
    for tag, q in (('q4_85', {4: 85.0}), ('q4_m88', {4: -88.0})): vt = scene(q); shot(vt, ISO_O, PN(tag + '_iso_out'), foc(q), 150); shot(vt, (0.001, -1, 0.001), PN(tag + '_side_in'), foc(q), 150)
    if B_PL:
        if HOOD:
            vt = alone(hood.val(), W); shot(vt, (0.6, -0.5, 0.8), PN('CV4_top_alone_outside'), (565.0, 5.0, 330.0), 70); shot(vt, (0.4, 0.5, -0.9), PN('CV4_top_alone_inside'), (565.0, 5.0, 330.0), 70)
            vt = scene({}, cv3col=W); shot(vt, (0.001, 0.001, 1), PN('fork_top_closeup'), (560.0, 5.0, 330.0), 75, (1, 0, 0)); shot(vt, (0.7, -0.6, 0.6), PN('fork_top_iso_in'), (565.0, -10.0, 330.0), 60)
        for nm_, s_, sg_ in (('CV4_out', pl_o, 1), ('CV4_in', pl_i, -1)):                               # rev 7: each pod alone, outside and inside
            vt = alone(s_.val(), W); shot(vt, (0.4, sg_ * 1.0, 0.3), PN(nm_ + '_alone_outside'), (X4 + 20.0, sg_ * 62.0, Z4), 60); shot(vt, (0.4, -sg_ * 1.0, 0.3), PN(nm_ + '_alone_inside'), (X4 + 20.0, sg_ * 62.0, Z4), 60)
        vt = scene({}, cv3col=W); shot(vt, (0.8, 1.0, 0.5), PN('beauty_out'), (560.0, 0.0, 292.0), 150); shot(vt, (0.8, -1.0, 0.5), PN('beauty_in'), (560.0, 0.0, 292.0), 150)   # forearm cover white too
        shot(vt, (-0.6, 1.0, 0.4), PN('beauty_J4_rear_out'), (X4 - 10.0, 30.0, Z4), 95); shot(vt, (-0.2, 0.2, 1.0), PN('beauty_J4_top'), (X4, 0.0, Z4), 95, (1, 0, 0))   # the forearm end between the legs, the pod rear edge against the sleeve end
        vt = alone_n([(pl_o.val(), W), (pl_i.val(), W2)] + [(s_, RED) for s_ in PSS.values()]); shot(vt, (0.4, 1.0, 0.3), PN('plates_alone_out'), (X4 + 25.0, 7.0, Z4), 95); shot(vt, (0.4, -1.0, 0.3), PN('plates_alone_in'), (X4 + 25.0, 7.0, Z4), 95)
except Exception as e: print('renders stopped:', repr(e), flush=True)
log('done'); sys.exit(RC)
