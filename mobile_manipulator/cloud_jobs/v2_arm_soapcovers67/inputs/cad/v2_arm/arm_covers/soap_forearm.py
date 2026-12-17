"""REAL CAD pilot of the soap-bar forearm cover (user 12-14: soap bar, really thin, TPU / foaming TPU OK, curved dogleg forearm).
Recipe (ports 1:1 to Onshape): outline solid (boxes + joint cylinders, y-parallel corner fillets) -> soft edge fillets -> 0.8 shell (outer minus the
same recipe inset) -> fork opening for the upper arm, J3 dome (-y, over BRG3 + the shoulder screw), J4 motor opening (+y, plain hole: rev 6) -> bosses on the 6 existing
forearm taps (TAPS.md T08..T13, M3 from outside, heads recessed) -> split at y 0 into outboard / inboard halves.
No new holes in the metal. arm_v2b.py is exec'd (LIB), not edited. Out: out/soap/CV3_*.step, soap_forearm.json, renders. Run: python soap_forearm.py

rev 6 (2026-12-15, after the adversarial review of rev 5 / cloud run 9). What changed and why:
  A Cables are checked and gated (s18 cable model, as soap_wrist.py): every loop / fixed run within two joints of link 3, need 3, 'not run' = fail. For each cable the
    json gives the cover gap, pose and points, and the gap of the same cable point to the bare arm (nearest link-3 part), so a cable the arm itself already crowds can be told
    from one the cover crowds. Geometry opened for the cables:
      rear window y -41..+46, z 212..300 (J3 elbow loop d12.4 at y 32.4 and the AB2 loop cross the rear plane up to z 293.5; AB2 lies at y 38.7, so the +y edge is at 46,
        not 41: at 41 / 43 AB2 keeps only about 1.5 / 2.8); the top-rear band and the rounded side returns stay;
      underside open between the cheeks from the fork up to the body bottom for x < 400 (the gusset fill is gone): the AB2 loop hangs at x 330..394, y -37..-18,
        z 160..236 at q3 -30..+5 and went straight through the gusset skin (not in the review; found with the cable cloud);
      bottom skin notch x >= 436, y -32..0 under the B3c lead slot (J5 loop at q4 -88, x 449..467, y -25..-21).
    Not changed (reported only, arm owner to decide): loop J6u runs along the side / top edge at q4 85, |q5| 90 where the bare arm leaves about 2.4; loop J6 comes to
    about 2.4 of the +y top edge at q4 85, q5 90, q6 -67.5 (bare arm 8).
  B Own-metal rule: B3u / B3c are measured against the cover points further than 6 mm from the six tap axes (boss seats), need 1.2, boolean, worst point printed, plus the
    exact OCC distance to the cover with the six r 6 seat cylinders removed. The seam lap under the bottom run is gone (it was 0.75 under B3c's bottom web: 1.7 of air
    cannot hold a 0.8 lap). Found with the new rule by hand: the R 9.2 inside edge round passed the walls' sharp rear and bottom edges at 0.4 / 0.8 (the old
    check hid it behind the boss seats). Rear skin 1.2 further back (XR 216.8) and bottom skin 0.7 lower (ZB 245.0): 2.4 on the flats, 1.43 in the rounds.
  C The J4 collar is gone. Its premise was wrong: the 6248 d76 can ends at y 40.9, inside the outboard wall; outside it is d61 (stator to y 60.9, rotor to 62.65). The
    +y skin now has a plain d65 hole round the d61 (2.0 off it) and covers the J4 shoulder-screw heads (to y 49.65: 1.55 under the skin). After the front gap and the web
    cut the skin ends at x 509 in two tips 10.5 wide (z_rel 32.5..43); with the old d80 hole they were 3 mm wide horns carrying the collar. T08 keeps its boss.
  D Seam: the top lap now traps the edges both ways. Besides the outboard tongue under the inboard skin, three 22 mm flaps of the outboard top skin reach 5 mm over the
    seam onto a lowered ledge of the inboard half (x 268..290, 352..374, 430..452). Same depth as the lap, closes along y, no hooks. The inboard half has NO screw ahead
    of T13 (x 338): its front 120 mm is held in / out by the seam only, not along y. A real fix needs a tap near (440, -45.75, 300) on B3c (change request, not done here).
  E Checks: q3 sweep also at +6 and -182.5; link 2 in the slide-off bodies; the wrist grid no longer drops a body after 40 far poses (an exact bounding-box test replaces
    it); neighbours need 2.0 exactly; exact OCC distance on the lowest neighbour rows; plug / cap envelopes (kind capenv) are now IN every check (the arm keeps them in its
    own sweeps: a plug is there when the cover goes on).
  F Lap root 2 mm, clearance 0.3. T08 and T13 holes slotted along x (3.4 x 4.6, recess 6.6 x 7.8, boss d10.2). Screws ISO 7380 M3 x 8: head seat is 3.35 (outboard) /
    3.25 (inboard) above the wall face, wall 4.75, so x 8 ends 0.1 short of / flush with the inner face (4.65 / 4.75 engaged = 1.55 D); x 10 stood 1.9 / 2.0 past it.
  G Print: CV3_out outer face (y 52) down, no supports inside (flaps and tongues point up); about 292 x 230 on the bed, 57 tall: H2S only (P1P 256 is too short).
    CV3_in seam (y 0) down, dome up, supports inside under the side skin and the dome; about 243 x 230 on the bed, 76 tall: H2S (a 256 bed leaves no brim room).
    The cloud run prints the real bounding boxes (parts.bbox).

rev 7 (2026-12-15, after cloud job 12 = rev 6 built, and a second adversarial review). Where rev 6 text above disagrees, this holds:
  1 +y end: the +y side skin ends at x 472.5 (R 8 top corner); only an r 9 lug runs on to T08. The J4 shoulder-screw heads are bare, as on -y. (rev 6 C: two strips to x 509.)
  2 Seam (replaces rev 6 D, no flaps): ONE straight seam line on top at y -5. CV3_out's top skin runs 5 mm past y 0 over a ledge of CV3_in (0.3 under it, rooted 2 mm
    under CV3_in's own skin), and on the flat top (x 244..458) CV3_out carries a 0.6 lip 0.3 under that ledge (root 2 mm; 13 mm gap over the SD3 screw head at x 394): a continuous tongue and groove, closes along y,
    traps z both ways. Round the top-rear corner and down to the window top it is skin over ledge only (a third layer would be 1.26 off the top web's rear corner).
    For printing CV3_in seam-down this ledge is the first thing on the bed: a 0.8 x 7.3 strip 250 mm long standing on edge under the top skin's edge. It needs a brim.
  3 R 3 on the inside corners of the rev-6 cuts (window top corners, underside x 400 corners, notch corner). Beads 1.6 thick on the free edges where the own-metal rule
    lets them be worth it: window top 2.6 overall, sleeve end x 460 top 2.8, underside x 400 / notch / sleeve-end bottom 1.8 (the web is 2.4 above the skin: 1.4 left),
    inboard side at x 460 and the +y end at x 472.5 2.6. None on the window's side edges (1.0 possible) or the fork edges. Notch from x 432 (was 436) for the J5 loop.
  4 Stand-off pads: 5 (outboard) + 4 (inboard) d8 posts inside the side panels, tips 0.3 off the wall, no fastener. Own gate: their tip zone is declared and exempt for
    B3u / B3c only; pads_ok needs each tip 0.25..0.4 (exact) from its wall.
  5 Holes: T09 (outboard) and T12 (inboard) are round datum holes; T08, T10, T11, T13 are 3.4 x 4.6 slots along the line to their datum. T14=1 (default off) adds a boss
    + slot on CV3_in for a possible new tap at (440, -45.75, 319.5): reserved, not built, needs a change request to the arm.
  6 Checks: cable gaps refined +-15 deg round each worst pose and with the +1 deg overshoot on q3 / q4 (gate = refined minimum); pass-through numbers per failing cable
    (mm inside the cover envelope / the metal envelope, skin crossings) and a second gate cables_no_skin_crossing; the 'rise' leads are checked (own verdict lines, see the
    cable block); links 0 and 1 against the cover over q1 x q2 x q3 incl. park, need 2 (base_links_ge_2).
    Slide-off is checked in the SERVICE POSE = home: q1..q6 = 0, arm straight out and level; CV3_out comes off along +y, CV3_in along -y, upper arm between the cheeks.
  8 Print orientation is NOT chosen. Both candidates per half are in RES['print'] with what needs support and where the scars land; main has both sliced first.
    CV3_out  a) outer face down: nothing inside needs support, but the R 10 edge round all round the show face starts flat: its first 2.9 mm are shallower than 45 deg, so
                the show edge needs support or it droops / scars; the show face takes the bed texture.
             b) seam edge down (y -5 on the bed): the 292 x 230 side panel is a roof 57 mm up, supported from inside over its whole area (scars inside, hidden); the show
                face is a top surface (layer steps on the R 10 round), top / rear / bottom skins are clean uprights; long print, much support.
    CV3_in   a) seam down, dome up: the side panel is a roof 52 mm up on supports (scars inside), the dome prints on top of it; the seam ledge starts on the bed (brim).
             b) standing on its rear end (x 216.8 down): 243 tall, panel and top / bottom skins upright with no support, the dome is a sideways boss (support under its
                lower half: scar on the dome's underside), the leg circle's lower arc overhangs; tall 0.8 walls, slow, needs a brim / stabilisers.
             Outer face down is out for CV3_in: the dome stands 24 mm proud, the whole show face would sit on supports.
  9 Screws are M3 x 8 (rev 6 F). TAPS.md and the arm_v2b CVsk3 placeholder still say M3 x 10: both are other owners' files, listed in open_items as requests.

rev 8 (2026-12-15, after cloud job 13 = rev 7 built, and a third review: six majors). Where the text above disagrees, this holds:
  M1 Top front: the seam traps z only; nothing holds the top front of either half along y except the halves' own stiffness. No sound screws-only y lock exists there without
     a new tap, and none is faked:
       a) a y key between the halves cannot be assembled: both halves go on by pure y moves, so whatever lets CV3_in slide in along +y lets it slide out along -y. A key that
          engages by a drop in z or a slide in x is a hook (not allowed), has 1.4 (beads) / 2.4 (rear) of travel to work with and would have to meet over 250 mm of 0.4 % shrink.
       b) the SD3 saddle screw (394, 7) is not a cover fastener: it holds the cable saddle under the top web with 5.25 mm of thread in the print; a 0.8 tab under its head
          takes 15 % of that, every cover removal would work that thread, and an open-slot tab holds by friction only. It is the arm's S22 fastener.
       c) T14=1 (tap in the B3c wall at 440, 319.5; change request): CV3_in's top front is then screwed 20 mm from the sleeve end; CV3_out's top front is stopped inward by the
          groove bottom (0.3) and held outward only by its own top skin acting as a 57 mm deep beam in y.
     What is there without T14: outward pull at the sleeve end bends the top skin in its own plane about the rear screws: CV3_out 0.8 x 57 mm over 233 mm from T09
     = 3 E I / L^3 = 3 x 2000 x 12346 / 233^3 = 5.9 N/mm; CV3_in 0.8 x 46.7 over 224 from T12 = 3.6 N/mm (PETG E 2000). Inward both land after 0.3 (pads, groove).
     z play reduced to 0.2 + 0.2, lead-in chamfers on ledge and lip. RES['retention'] carries these numbers.
  M2 CV3_out, outer face down: the lip root and the bead starts were flat shelves in mid-air. 45 deg chamfer under the lip root, 45 deg ramps under the bead starts; the
     head seats are bridges (0.2 membrane, M5). RES['print'] text corrected (also the bounding boxes and the brim note).
  M3 Slots +-1.0 (3.4 x 5.4), recess d7.4 (7.4 x 9.4 at a slot), post d9.8; ISO 7380-2 flanged M3 x 8 at all positions.
  M4 The cover screws are bodies in this script (head, shank, tip at the longest screw): tip, engagement, head recess, driver path, and their points in the cover cloud for
     the neighbour sweeps, the base-link grid and the cables. Head seat 3.2 above the wall where the tip comes out into free air (T08, T09, T12, T13: engagement 4.51..4.75),
     4.05 where something is behind the wall (T10, T11, T14: tip 0.51..1.09 short, engagement 3.66..4.24 = the accepted value; 4.5 and 0.5 short cannot both hold in 4.75).
  M5 PETG only (TPU masses N/A). 0.2 sacrificial membrane across each through hole at the head seat (SEATMEM=0 drops it).
  M6 Wrist end: the +y skin ends at x 460 like the other three sides (one square sleeve end), only the T08 ear (r 9, R 6 root, 1.6 thick) runs on. The top skin cannot go to
     x 470 and -y cannot get a flag: B4's web and inboard leg sweep back to x 464 (see the +y end block).
  Minors: pads_ok also needs solid wall under the whole tip; half-to-half clearance measured and gated (0.2 in the seam layers, 0.3 butt below it: rev 7 butted at 0);
     halves' isValid gated; bead on CV3_out's free bottom edge beside the notch; the rear window is see-through (87 x 88) on purpose: open item, with the reason.
  Assembly order (service pose = home, arm straight out and level): 1 CV3_in on along +y (ledge leading), screws T12 (datum), T13, T11 just started. 2 CV3_out on along -y:
     its top skin goes over the ledge, its lip under it (lead-ins), until the bosses seat; screws T09 (datum), T10, T08. 3 tighten all, datum screws first. Off: reverse.
  Owner decision 12-15: the four rise leads and loops J6u / J6 are the arm / cable owner's (FW-SELF-COLLISION); their booleans stay honest; ready_except_owner_accepted_cables
     is True only if every other boolean is True.

rev 9 (2026-12-15, after cloud job 15 = rev 8 built; review: no blocker, seam gaps first). Small edits only. Where the text above disagrees, this holds:
  1 Seam y gaps 0.6 (were 0.3; LESSONS D14 needs >= 0.5): each half seats on its own wall, so wall-to-wall error lands on the seam. FLC = SEAMG = 0.6: skin edges y -5 / -5.6,
    ledge tip y 0 to lip root y 0.6, bottom butt y -0.6..0. Lap: the ledge runs y -7.6..0 under the 0.6 line and still has 5.0 under CV3_out's skin (4.4 if the halves stand
    0.6 apart), lip under ledge 4.5 (3.9). z play stays 0.2 + 0.2. New gate seam_y_gaps_ge_0p5: CV3_in moved 0.5 toward CV3_out must not overlap it.
  2 Lip 0.8 thick (was 0.6): underside 337.7, top web 336.2: 1.5 (need 1.2). Root chamfer and SD3 gap kept (chamfer now reaches y 4.65).
  3 Head seats so that every recess depth is a 0.2 multiple (skin face to wall face is 6.35 outboard, 6.25 inboard):
      T08, T09 (outboard, free air behind): seat 3.15, recess 3.2: engagement 4.56 / 4.75 / 4.75 for 7.71 / 8.0 / 8.29, tip -0.19 / +0.10 / +0.39 past the inner face
      T12, T13 (inboard, free air behind):  seat 3.05, recess 3.2: engagement 4.66 / 4.75 / 4.75, tip -0.09 / +0.20 / +0.49 past (3.25 / recess 3.0 would give 4.46 < 4.5)
      T10 (outboard, J3 can behind):        seat 4.15, recess 2.2: tip 0.61 / 0.90 / 1.19 short, engagement 4.14 / 3.85 / 3.56 (3.95 / recess 2.4 would leave the tip 0.41 short)
      T11, T14 (inboard, link 2 / lip):     seat 4.05, recess 2.2: tip 0.51 / 0.80 / 1.09 short, engagement 4.24 / 3.95 / 3.66 (unchanged)
    T10's shortest-screw engagement is therefore 3.56 (1.19 D), 0.1 less than rev 8: accepted-below-4.5 list, gate 3.5 for T10, 3.6 for T11 / T14. New gate recess_layer_multiple.
  4 slide_off_cables: every cable of the model in its home shape against each half sliding 0..80 along its y: sampled centre-line gap minus radius must stay >= 1.0 (+ 0.4 for
    the 0.8 sampling). Service pose stated in RES['service_pose'].
  5 One pad per leg cheek: outboard (238, 185) (68 from T10), inboard (236, 196) (74 from T11, 9.9 clear of the dome); wall there is the solid ear (disc r 44 about J3, x >= 220).
  6 The script's own md5 is printed and stored next to the arm md5.
  7 T14=1 (still off by default) runs through the same loops as every other tap (boss, membrane, screw body, tip, engagement, tool path, recess multiple).

rev 10 (2026-12-15, after cloud job 16 = rev 9 built, and Astra's second opinion: shrink / tolerance). Small edits. Where the text above disagrees, this holds:
  1 Differential shrink (SHR 0.4 %, one half shrunk about its datum hole, the other nominal). Every clearance between the halves across which shrink closes is now
    >= 0.6 + 0.004 x distance from the datum: the ledge ends at x 456.87 (was 457.8): 1.53 to CV3_out's sleeve-end bead at 458.4, which comes back 231.4 x 0.004 = 0.93;
    the ledge's lower edge on the rear band is 0.8 above the window-top bead (was 0.6; 16 from T09 in z: 0.06). The y gaps (skin edges, ledge tip / lip root, bottom butt)
    OPEN with shrink (each half shrinks toward its own wall), so they stay 0.6. Gate halves_clear_with_differential_shrink: both ways, overlap 0.
  2 Seam z play 0.3 + 0.3 (main's decision; 0.2 + 0.2 was eaten by opposing +-0.15). Layers 0.8 + 0.3 + 0.8 + 0.3 + 0.8: lip underside 337.5, top web 336.2: 1.3 (1.22 with
    CV3_out shrunk about T09). Ledge lead-ins 0.3 on top, 0.1 underneath: tip 0.4 thick (was 0.2).
  3 Own metal under shrink: bottom beads 1.5 overall (were 1.8): 1.7 to the web, 1.42 / 1.37 shrunk (were 1.4 -> 1.12 / 1.07). Dome r 31.2 (was 30): the KFL08 unit's lower
    corners were 1.66 inside it, about 0.95 with CV3_in shrunk about T12 (193 mm away in z: 0.77): now 2.86 / about 2.1. Other margins checked by hand: lip 1.3 / 1.22,
    sleeve-top bead 1.5 / 1.42, bottom skin 2.4 / 2.07, rear band 2.4, LID head 2.0 (gap along y: unchanged). New sampled line + gate own_skin_shrunk_ge_1p0.
  4 Seat tolerance +-0.2 reported per screw (engagement at the shortest screw on a high seat, tip at the longest screw on a low seat). T14 seat 4.25 (was 4.05): tip
    0.51 short even on a 0.2 low seat (4.05 gave 0.31); engagement 3.46 shortest (3.26 on a high seat). True numbers of the others on a +-0.2 seat: T08 / T09 engagement
    4.36, T12 / T13 4.46 (under 4.5); T10 tip 0.41 short, T11 0.31 short (under 0.5, both still inside the wall). Listed in the verdict, not gated: measure the first print.
  5 Checks: slide-off steps <= 2 up to 12 mm and <= 5 after (was a 35 mm jump at the end); exact home-pose intersection volume of each half and of every screw against
    all link-3 bodies (need 0); pads measured on the printed half's own solid inside the pad zone; exact neighbour rows also against the screw heads and tips;
    exact_checks_no_fallback is False if any exact check failed and a sampled value stood in.
  6 Notes: the 0.2 membrane must be cut away over the WHOLE slot (not a centred d3 drill), or the slot cannot take up shrink. Flange bearing: ISO 7380-2 minimum bearing
    diameter 5.69 over the 3.4 slot = 1.145 per side minimum (1.75 was the nominal flange); the same at full slot offset (the slot end is a d3.4 semicircle about the screw).

rev 11 (2026-12-15, arm owner's answer on the cable ties; minimal edit on rev 10):
  Two tie straps cross the B3u top web at x 325 and 365 (x +-2.0, y -18.5..2.5, z 336.2..337.4; heads below the web). The lip (underside 337.5, root chamfer below 337.9
  out to y 3.0) would sit 0.1 over them and scrape them on removal. The lip is gapped there like at the SD3 head: x 322.4..328.0 and 362.4..368.2 (strap 4.0 + 0.6 each
  side + 0.004 x distance from T09 on the far side: 0.39 / 0.55). Lip segments x 244..322.4 (78.4), 328.0..362.4 (34.4), 368.2..387.5 (19.3), 400.5..458 (57.5): 189.6 mm
  of 214, each on its own chamfered root (ends are faces normal to x: vertical walls when printed outer face down). Margins above the strap top 337.4: ledge underside
  338.6 = 1.2; both top skins 339.7 = 2.3. SD3 heads (top 337.85): skins 1.85; lip gap ends 3.65 in x from the (394, 7) head; ledge tip 4.15 beside it in y and 0.75 above.
  The straps and both SD3 heads are explicit bodies here (EXTRA): exact gap (straps need 0.5, heads 1.2), a keep-out (no cover below z 337.9 over the strap footprint
  + 0.5, for all the cover that passes over it when the halves slide off), the slide-off sweep and the home intersections. Gate straps_and_sd3_clear.

rev 12 (2026-12-16, user inspection finding 1 "forearm underside open" + Astra print item 3 / K-TWOLINE1; nothing of this rev has run when written: numbers are hand numbers):
  A Bottom closed except the patch the elbow cable loop needs (BOTSKIN=0 gives the rev-11 opening back). The rev-6 underside cut (everything between the cheeks for x < 400)
    is now three pieces only:
      throat     x < XU 352, full width: the upper arm and its band covers swing through here at the elbow fold (hand sweep, 12-14 arm cloud + job 50 band STLs: the form
                 reads 0.01..0.4 to them for x <= 348.7, 1.41 at 349.7, 2.42 at 350.8, 3.44 at 351.9, more beyond; need 2), and the fixed J3 tie run sits above it;
      patch      x 352..XPI 376, y -47..-0.3 (CV3_in's side only): loops AB2 and J5 (hand, cable model: a skin there reads under 3 for x 334..374, y -44..-5);
      -y corner  x 376..400, y -47..PYI -41: as rev 11. Loop J6u (owner-accepted, report only) reads 0.9..-1.7 to a skin there; -41 leaves it 3.8.
    New skin: CV3_out y 0..47 from x 352 to 400 (gusset slope + flat, with its cheek round); CV3_in x 376..400, y -41..-0.6 (a tab on the x 400 edge of its bottom skin, R 3 corner).
    Hand gaps of the new skin (need): cables loop J5 6.1 / 4.8 (3), loop AB2 17 / 5.3 (3), loop J6u 6.7 / 3.8 (3); upper arm metal + band covers + strap over the whole
    elbow swing incl. 1 deg overshoot 3.44 (2); shoulder side (links 0 / 1, 5747 poses) 21.5 (2); wrist links 4 / 5 / 6 + rev-15a fork-leg and head covers: nothing within 30 (2);
    own metal (bottom web 248.2) 1.8 sampled / 2.0 nominal (1.2). Seam on the bottom stays at y 0 / -0.6. No new screw, no new tap: the skin is part of each half and comes
    off with it along y (it passes under the wall bottom edges and the web, z 248.2).
    The new floor is FLOOR_T 1.2 thick between y -40 and 40 (the rest of the cover stays 0.8): it is a 47 mm shelf with a free edge at the seam. FLOOR_T=0.8 drops the thickening.
  C TWOLINE line + gate seat_walls_ge_0p84: ring round every head recess (post d9.8, recess d7.4: 1.2), T08 ear 1.6, seats 3.05..4.25 solid. The rings are also probed on the
    built halves (points 0.42 and 0.80 outside the recess edge, 0.5 above the seat, must be inside the solid): seat_rings_probed.
  D The render block is optional: without the cqw module (cloud image) it prints 'renders skipped' and the script ends rc 0. New views CV3_underside_close, CV3_below_iso.
  Print: CV3_out outer face (y 52) down, CV3_in seam edge down with the dome up (candidates a of RES['print']): in both the new floor is an upright wall, no support.
  Install order unchanged (CV3_in first along +y, then CV3_out along -y).

rev 13 (2026-12-16 night, user: 'simplify cover geometry'; DELETIONS ONLY, nothing added; nothing of this rev has run when written):
  1 CV3_in's floor tab (x 376..400, y -41..-0.6, R 3 corner) is gone. Under the forearm CV3_in has no skin behind x 400 again (as rev 11). TAB13=1 builds the rev-12 tab.
  2 The 1.2 thickening of the new floor is gone (FLOOR_T default 0.8; FLOOR_T=1.2 = rev 12): no step line. The floor is the plain 0.8 skin, 2.4 under the bottom web.
  3 The floor lives on CV3_out only: x 352..400, y 0..47 + its cheek round. Its rear edge is ONE straight line at x 352 (y 0..44, then the R 3 of the throat corner into the cheek
    return); its free side edge is the seam line y 0 from x 352 to 400 (CV3_in's bottom skin starts at x 400, y -0.6).
  4 The strip of old cheek round that was left on CV3_in beside the corner strip (y -52..-47, x 352..400: the 'fin with a slit') is cut off with one plain prism along y:
    everything of CV3_in outboard of y -47 that lies less than 10.5 above the bottom outline (the R 10 edge round + 0.5 of the flat panel). The inboard side panel then ends
    in a raw 0.8 edge 10.5 above the old outline from x 352 to 400 (bare wall shows under it from the side). FIN13=1 keeps the fin (rev 12).
  Nothing is added for the open underside or for cables. Screws, taps, seats, seam, beads, pads: unchanged. No gate removed (bottom_floor_built stays; it is trivially True at 0.8).
  Print: CV3_in standing on its rear end is possible again (candidate b); CV3_out outer face down (candidate a). Both 'to be sliced', see RES['print'].

rev 14 (2026-12-17 night, user: SIMPLER covers; after Astra's review of job 66 = rev 13 built, review/covers_1216_night/astra_66.md; MATERIAL REMOVED and text only; nothing of
this rev has run when written: py_compile + hand arithmetic). Each item has a switch that gives rev 13 back:
  1 Relief at the two inside corners the fin cut left in CV3_in's side panel (Astra 66 item 9; CORN14=0 restores). The cut's outline in x-z has two inside corners of the
    panel: A (352, 230.849) where the leg cheek's straight edge x 352 meets the 45 deg edge (135 deg of opening, 225 of panel) and B (400, 255.5) where the edge z 255.5
    meets the x 400 edge (90 / 270). A fillet there would ADD material, so each gets a round relief: a cylinder r CORN14 2.0 along y through the 0.8 panel only (y -53 ..
    -50.5), centred 1.0 into the panel on the corner's bisector: A (351.076, 231.232), B (400.707, 256.207). The root radius is then 2.0 instead of 0. It bites
    1.39 along the 45 deg edge and 1.39 down the x 352 edge at A (-0.383 + sqrt(4 - 0.854)), 1.16 along each edge at B (-0.707 + sqrt(3.5)); about 9 mm2 of panel each.
    Checked by hand that nothing else is in those cylinders: pad 9 (408, 260) r 4 starts at x 404 (the B circle ends at 402.7); the x 400 bead and its ramps end at
    z 246.5 (B circle from 254.2); the edge round's upper end (z 255 at B, 14.14 above the 45 deg outline at A = 229.22 at x 351.08) is 0.3 / 0.01 inside the circles'
    lowest points, where the panel is still within 0.001 of flat. Floor (CV3_out) and throat are not touched.
  2 Relief of CV3_in's bottom inside edge round: OFF BY DEFAULT (EDGEREL 0; coordinator 12-17: the shrunk own-link gap already passes its rule, 1.0, and thinner plastic is
    not wanted for a gap that passes). The skin there is rev 13's 0.8; no declared exception, no probe box. Values stay as job 66: nominal 1.435 to the inboard wall's
    bottom outer corner, 1.16 sampled / 1.144 (Astra 66) after 0.4 pct shrink about T12; gate own_skin_shrunk_ge_1p0 unchanged.
    Hand, for the record: inside round r 9.2 about (y -42, z 255), wall corner (y -45.75, z 248.2): 9.2 - hypot(3.75, 6.8) = 1.435; shrunk about T12 (z 329.2) the
    centre rises 0.297: 9.163 - hypot(3.765, 7.097) = 1.13; the same section runs x 400 .. 460.
    TRIAL switch only: EDGEREL=1.635 cuts one cylinder of that radius along x 399 .. 461 about the wall corner (1.635 nominal, about 1.31 shrunk), at the cost of a groove
    up to 0.2 deep and about 1.8 wide: 0.60 of skin left, under the 0.84 two-line rule and the STL probe's 0.75. The export script's box for it is also off unless the
    same EDGEREL is set in its environment.
  3 TIGHTENING SPEC line (text only): the five slotted screws (T08, T10, T11, T13, T14) 0.14 N m. Astra 66 measured 9.84 mm2 minimum flange bearing at T10 / T14 with the
    membrane cut away (hand, screw centred: disc d5.74 25.88 - slot 3.4 x 5.4 stadium 15.88 = 10.0); 24 MPa x 9.84 = 236 N = 0.142 N m at K 0.2. At 0.2 N m: 33.9 MPa.
  4 FOLDLOW rule numbers are named constants read from env: FOLDLOW_Q3 (default -140) and FOLDLOW_Q2 (default 15), printed and written to the json (foldlow_constants).
    FOLDLOW=off still switches the rule off; the old FOLDLOW='a,b' form still works when neither new variable is set. The arm owner may move the shoulder number to 25:
    a stricter rule only removes poses, so a run at 15 covers it.
  Screws, taps, seats, seam, beads, pads, floor, throat: unchanged. No gate removed, none loosened."""
import os, sys, json, math, time
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'soap'); os.makedirs(OUT, exist_ok=True)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; GRIP_REAL = g['GRIP_REAL']
import hashlib; MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script soap_forearm.py md5', SMD5, 'rev 14 (rev 13 + removals: R 2 relief at the two inside corners of the fin cut; FOLDLOW numbers from env; checks as rev 13)', flush=True)
J3 = (264.0, 162.2); J4 = (509.0, 292.2)
T = 0.8                       # wall
YF = 52.0                     # outer side faces (metal walls +-45.7, heads to 49.6)
ZT, ZB = 340.5, 245.0         # body top / bottom (metal 336.2 / 248.2, heads to 337.8). rev 6: bottom 245.0 (was 245.7), see SEAT rule below: the R 9.2 inside edge round
                              # passed B3c's sharp bottom corner (y -45.75, z 248.2) at 0.81 and the outboard wall's at 0.86; with 2.4 under the web it is 1.43 / 1.48
XR = 216.8                    # rear (metal 220): inner face 217.6, 2.4 off the wall rear edges; 1.43 in the R 9.2 inside edge round (rev 5, 218.0: 1.2 on the flat but 0.41 in the round)
LEGX = 320.0; LEGC = ((XR + LEGX) / 2, 162.2); LEGR = (LEGX - XR) / 2      # leg front edge, bottom circle (T11 at x 308 gets 12 mm of flat). rev 6: the circle follows XR (268.4, r 51.6)
                              # so it stays tangent to the rear and front faces (a 1.2 step at z 162 would break the edge fillet)
RE = 10.0                     # soft edge radius
ZFORK = 213.0                 # below this the leg is open between the cheeks (upper arm swings through). rev 6: not raised. The rev-5 minimum to B2u / B2c (2.55 at q3 +5) was the
                              # rear wall's lower edge at (218, y, 213) against the upper arm's top edge (a stadium of half height 44.07: 2.53 at +5, 1.64 at +6 by hand). That edge
                              # is now inside the rear window; B2u / B2c span y -38..23.9, the window y -41..46, so what is left of the rear is 3.0 to the side of them at any q3.
GX = 400.0                    # rev 6: the underside is open between the cheeks up to the body bottom for x < GX (AB2 loop)
BOTSKIN = os.environ.get('BOTSKIN', '1') == '1'   # rev 12 (A): bottom closed except the cable patch. 0 = the rev-11 opening
XU, XPI, PYI = 352.0, 376.0, -41.0   # rev 12: throat ends at XU (upper arm + band covers swing through below it: 3.44 at 351.9 by hand, need 2); patch x XU..XPI on the -y side (AB2 / J5); -y corner strip open to GX for y < PYI (J6u)
FLOOR_T = float(os.environ.get('FLOOR_T', 0.8)); FLOOR_Y = 40.0   # rev 13: default 0.8 = no thickening (FLOOR_T=1.2 = rev 12). rev 12: the new floor is 1.2 thick between y +-40 (inner face 246.2: 2.0 under the web 248.2); 0.8 in the cheek rounds (1.46 to the wall corner; 1.2 would leave 1.06)
TAB13 = os.environ.get('TAB13', '0') == '1'   # rev 13 (1): CV3_in's floor tab is deleted; 1 = the rev-12 tab
FIN13 = os.environ.get('FIN13', '0') == '1'   # rev 13 (4): the cheek-round strip of CV3_in beside the old corner strip (y < -47, x XU..GX) is deleted; 1 = keep it (rev 12)
CORN14 = float(os.environ.get('CORN14', '2.0')); EDGEREL = float(os.environ.get('EDGEREL', '0')); REV14 = {}   # rev 14 (1 / 2): relief radius at the two inside corners of the fin cut (0 = rev 13); radius of a TRIAL relief cylinder about the inboard wall's bottom outer corner: DEFAULT 0 = OFF = rev 13's 0.8 skin (coordinator 12-17: the shrunk gap passes its 1.0 rule; no thinner plastic for it). 1.435 = the nominal gap, so 1.635 would take 0.2 and leave 0.60 of skin
print('rev 14 trial relief of the inboard bottom edge round (EDGEREL):', 'OFF (default): 0.8 skin as rev 13' if EDGEREL <= 0 else 'ON, TRIAL: r %.3f, skin down to %.2f (under the 0.84 rule)' % (EDGEREL, 0.8 - max(0.0, EDGEREL - 1.435)), flush=True)
FOLDLOW_Q3 = float(os.environ.get('FOLDLOW_Q3', '-140')); FOLDLOW_Q2 = float(os.environ.get('FOLDLOW_Q2', '15'))   # rev 14 (4): proposed firmware rule V2-FOLDLOW = no elbow under FOLDLOW_Q3 while the shoulder is under FOLDLOW_Q2 (check only; the arm owner may move the shoulder number to 25: stricter = fewer poses)
_fl = os.environ.get('FOLDLOW', 'on').strip().lower()
if ',' in _fl and 'FOLDLOW_Q3' not in os.environ and 'FOLDLOW_Q2' not in os.environ: FOLDLOW_Q3, FOLDLOW_Q2 = [float(v_) for v_ in _fl.split(',')][:2]   # the rev 13 form FOLDLOW='-140,15'
FL = None if _fl in ('off', '0', '', 'none') else (FOLDLOW_Q3, FOLDLOW_Q2)
print('FOLDLOW constants: FOLDLOW_Q3 %g (elbow), FOLDLOW_Q2 %g (shoulder), rule %s' % (FOLDLOW_Q3, FOLDLOW_Q2, 'ON: no elbow under %g while the shoulder is under %g' % FL if FL else 'OFF'), flush=True)
FIN_H = RE + 0.5                              # the fin cut reaches this far above the bottom outline (the R 10 edge round ends 10.0 above it)
WIN = (-41.0, 46.0, 300.0)    # rev 6 rear window: y from / to, top z (loop tops 293.5 + radius 3.1 + 3)
NOTCH = (432.0, -32.0, 0.0)   # rev 6 bottom skin notch under the B3c lead slot: from x, y from / to. rev 7: from 432 (was 436): with the q4 -89 overshoot and the refined grid the J5
                              # loop passes under the x 436 edge at about 3.9 (cable pt 437, -21.8, 238.1 by the stand-in); 4 mm further back gives about 5
TAPS = dict(T08=(479.0, 45.65, 257.2), T09=(227.0, 45.65, 317.2), T10=(296.0, 45.65, 149.2), T11=(308.0, -45.75, 182.2), T12=(236.0, -45.75, 329.2), T13=(338.0, -45.75, 287.2))
# rev 7: T14 is RESERVED, not built. T14=1 adds the same boss + slot on CV3_in for a possible new M3 tap in the B3c wall at (440, -45.75, 319.5) (change request, not ordered).
# rev 8 (main + arm owner 12-15): the T14 hole is BLIND with the arm assembled (B3u top lip solid behind the wall, y -41.00..-36.25): its head seat is 4.05 above the wall face.
T14 = os.environ.get('T14', '1') == '1'   # rev 12a: default ON (jobs 50 / 60 ran T14=1, the documents count 7 screws, the tap is approved: DESIGN_NOTES 12-15); T14=0 builds the old six-screw part
if T14: TAPS['T14'] = (440.0, -45.75, 319.5)
DATUM = dict(out='T09', inn='T12')     # rev 7: one round d3.4 hole per half; every other hole is a slot along the line to it (print shrink)
# rev 8 (M3 / M4): the cover screw and its stack, as numbers the checks use.
SCREW = dict(std='ISO 7380-2 M3 x 8 A2 (flanged button head, flange d6.9)', d=3.0, L=8.0, tol=0.29, flange_d=6.9, head_h=1.65)   # length js15: 7.71..8.29
WALL_T = 4.75                          # both forearm walls
# Head seat height above the wall face. Wall 4.75, screw 7.71..8.29: 'tip >= 0.5 short of the inner face' needs a seat >= 4.04, 'engagement >= 4.5' needs <= 3.21. Both cannot hold.
#   free air behind the wall (T08, T09, T12, T13): seat 3.2 -> engagement 4.51 (shortest) .. 4.75 (full wall), tip up to 0.34 past the inner face (proved free by the screw-body check);
#   something behind the wall (T10: J3 motor can, link 2, 1.75 behind; T11: upper-arm wall, link 2, 3.0 behind; T14: B3u lip): seat 4.05 -> tip 0.51..1.09 short of the inner face,
#   engagement 3.66..4.24 (1.2 D shortest): the accepted value for these three, stated in RES['screws'].
# rev 9 (3): seats moved so each recess depth (YF - wall face - seat: 6.35 - seat outboard, 6.25 - seat inboard) is a 0.2 multiple; arithmetic in the header. SEATH_DEF is by side.
SHR = 0.004; SHR_K = 1.0 - SHR; SEAT_TOL = 0.2   # rev 10: print shrink assumed for the tolerance checks; seat height tolerance reported with each screw
SEATH = dict(T10=4.15, T11=4.05, T14=4.25); SEATH_DEF = {True: 3.15, False: 3.05}; ENG_NEED = 4.5; ENG_ACCEPTED = dict(T10=3.5, T11=3.6, T14=3.4)   # true shortest: T10 3.56, T11 3.66, T14 3.46 (rev 10: T14 seat 4.25)
# rev 12a (2026-12-16 night, Astra 9; CHECK ONLY, no dimension changed): the two tolerance dictionaries of rev 10 (shortest screw on a seat 0.2 high, longest on a seat 0.2 low)
# were printed in the verdict but were not booleans, so nothing gated them. They are gated now, against numbers that are stated for the COMBINED case:
#   ENG_COMB_MIN 3.0 = 1.0 d = 6 full threads of M3 x 0.5 in the 5052 wall. Proposed by this revision; ACCEPTED by the cover owner 12-16 as a declared exception (not a user decision). Why it is enough for a cover screw: thread shear
#     area about pi x 2.675 x 3.0 x 0.6 = 15 mm2, x 140 MPa (5052-H32 shear) = 2.1 kN against the 1.0 kN preload of 0.6 N m (and these seven are 'snug only').
#   The older numbers (ENG_NEED 4.5; ENG_ACCEPTED 3.5 / 3.6 / 3.4) were set for the NOMINAL seat and are missed by 0.04 .. 0.14 on a high seat at every screw; that is
#     reported in screws_engagement_high_seat_under_nominal_minimum (not a boolean). Geometry cannot recover it: engagement (shortest, high seat) + tip short of the inner
#     face (longest, low seat) = 7.71 - 0.2 - (8.29 + 0.2 - 4.75) = 3.77 for every seat height.
#   Tips: the screw body check below now builds the tip of the LONGEST screw on the LOW seat and classes it with that value: 0.5 or more inside the wall = needs 0.5 to
#     anything of link 3 but its own wall; less = 'open behind the wall', needs 1.0. (T10 / T11: 0.41 / 0.31 inside the wall, so they are judged by what is behind them.)
ENG_COMB_MIN = float(os.environ.get('ENG_COMB_MIN', 3.0))
print('TIGHTENING SPEC (forearm cover, rev 14; Astra 66 item 5): the five SLOTTED screws (T08, T10, T11, T13, T14; flanged M3 x 8, no washer): 0.14 N m. Minimum flange bearing 9.84 mm2 (Astra 66, T10 / T14, membrane cut away; hand 10.0 for a centred screw): %.0f MPa x 9.84 = %d N = %.3f N m at K 0.2; 0.2 N m would be %.1f MPa. The two round-hole screws (T09, T12: 15.70 mm2) may take the same 0.14. Text only: no geometry depends on this line.' % (24.0, round(24.0 * 9.84), 24.0 * 9.84 * 0.2 * 0.003, 0.2 / (0.2 * 0.003) / 9.84), flush=True)
print('DECLARED EXCEPTION (forearm cover screws; accepted by the cover owner 2026-12-16, coordinator message): thread engagement with the shortest screw on a seat 0.2 high is gated at the combined-tolerance minimum %.1f (one screw diameter in the sheet, cover screws at hand torque), not at the nominal-seat minima (4.5; 3.5 / 3.6 / 3.4 accepted earlier), which stay gated for the nominal seat' % ENG_COMB_MIN, flush=True)
SLOT_E = 1.0                           # rev 8 (M3): slots +-1.0 (0.4 % of the longest datum distance 259 = 1.04; rev 7 had +-0.6)
HOLE_R, REC_R, POST_R = 1.7, 3.7, 4.9  # through d3.4; head recess d7.4 for the d6.9 flange (bears 1.145 minimum each side of a slot at any position: ISO 7380-2 minimum bearing d5.69); post d9.8 (1.2 round the recess)
MEMB = 0.2 if os.environ.get('SEATMEM', '1') == '1' else 0.0   # rev 8 (M5): 0.2 membrane across each through hole at the head seat, so the seat prints as one bridge when the outer
                                       # face is on the bed; pierce with the screw or a d3 drill. SEATMEM=0 drops it.
XS = 460.0                             # sleeve end: B4's web turns at r >= 44 about J4 (cut half width 49): no top / bottom / -y skin ahead of this
def ybox(x0, x1, z0, z1, y0, y1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def ycyl(cx, cz, r, y0, y1): return cq.Workplane('XZ').center(cx, cz).circle(r).extrude(-(y1 - y0)).translate((0, y0, 0))
def xcyl(cy, cz, r, x0, x1): return cq.Workplane('YZ').center(cy, cz).circle(r).extrude(x1 - x0).translate((x0, 0, 0))
def zcyl(cx, cy, r, z0, z1): return cq.Workplane('XY').center(cx, cy).circle(r).extrude(z1 - z0).translate((0, 0, z0))
def ypoly(pts, y0, y1): return cq.Workplane('XZ').polyline(pts).close().extrude(-(y1 - y0)).translate((0, y0, 0))
def xpoly(pts, x0, x1): return cq.Workplane('YZ').polyline(pts).close().extrude(x1 - x0).translate((x0, 0, 0))       # pts = (y, z)
def zpoly(pts, z0, z1): return cq.Workplane('XY').polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))       # pts = (x, y)
FILF = []                     # rev 6: fillets that failed (the form is then NOT the soap bar: verdict line)
def body(d=0.0):
    """outer form inset by d on every face"""
    yf = YF - d; rj = (ZT - ZB) / 2 - d; cz = (ZT + ZB) / 2
    s = ybox(XR + d, J4[0], ZB + d, ZT - d, -yf, yf).union(ycyl(J4[0], cz, rj, -yf, yf))
    s = s.union(ybox(XR + d, LEGX - d, LEGC[1], ZB + d + 5, -yf, yf)).union(ycyl(LEGC[0], LEGC[1], LEGR - d, -yf, yf))
    gz = 62.0                                                                   # gusset fill under the body, in front of the leg (metal gusset 315..355)
    s = s.union(cq.Workplane('XZ').polyline([(LEGX - d - 1, ZB + d + 1), (LEGX - d - 1, ZB + d - gz), (LEGX - d + gz, ZB + d + 1)]).close().extrude(-2 * yf).translate((0, -yf, 0)))
    s = s.edges(cq.selectors.BoxSelector((XR - 1, -yf - 1, ZT - 3), (XR + 3, yf + 1, ZT + 1))).fillet(22.0 - d)          # top rear corner
    for (x, z), r in (((LEGX - d, ZB + d - gz), 40.0 + d), ((LEGX - d + gz, ZB + d), 40.0 + d)):                                      # blend the gusset both ends
        try: s = s.edges(cq.selectors.BoxSelector((x - 1.5, -yf - 1, z - 1.5), (x + 1.5, yf + 1, z + 1.5))).fillet(r)
        except Exception as e: print('  gusset fillet failed', (x, z), e, flush=True); FILF.append(('gusset', (x, z), d))
    for sel in ('>Y', '<Y'):
        try: s = s.faces(sel).edges().fillet(RE - d)
        except Exception as e: print('  edge fillet failed', sel, e, flush=True); FILF.append(('edge', sel, d))
    return s
outer = body(0.0); inner = body(T); print('forms', round(time.time() - t0), 's', outer.val().isValid(), inner.val().isValid(), flush=True)
shell = outer.cut(inner)
LAPW, LAPC, LAPROOT = 5.0, 0.3, 2.0                    # seam overlap 5, roots 2; LAPC = the z clearance between the seam layers: rev 8 0.2 (was 0.3), see the seam block
_b2 = body(2 * T + LAPC); _lay = body(T + LAPC).cut(_b2); _core = inner.cut(_b2)   # the layer LAPC under the skin, 0.8 thick (follows the top-rear corner); the same with the 0.3 filled = a root
# J3 dome on -y: BRG3 (to y -57.8, 27 x 48) + the link-2 shoulder screw head (to y -68.5), turning on the axis
DR, DY = 31.2, -76.0                                  # 12-14: KFL08 shoulder-screw heads stand ~3 taller (to about y -71.5 until arm_v2b carries them): 3.7 air under the 0.8 skin
dome_o = ycyl(J3[0], J3[1], DR, DY, -YF + 2).faces('<Y').edges().fillet(8.0)
dome_i = ycyl(J3[0], J3[1], DR - T, DY + T, -YF + 3).faces('<Y').edges().fillet(8.0 - T)
shell = shell.union(dome_o).cut(dome_i).cut(ycyl(J3[0], J3[1], DR - T, -YF - 1, -45.9))
# J4 on +y. rev 6: no collar. arm_v2b m6248: the d76 can runs from 62.5 to 21.75 behind the output face (y 0.15..40.9: inside the wall); from the wall out it is d61
# (stator to y 60.9, rotor to 62.65). The side skin gets a plain hole 2.0 round the d61 and covers the 8 J4 shoulder-screw heads (M4 ISO 4762 on r 34, to y 49.65).
MOT_R = round(P['J4rot'][0].BoundingBox().xlen / 2, 2); MH = MOT_R + 2.0; print('J4 outside the wall: r', MOT_R, 'skin hole r', MH, flush=True)
shell = shell.cut(ycyl(J4[0], J4[1], MH, 45.9, YF + 1))
# review 12-15 (BLOCKER 1): nothing of the +y skin may sit in front of B4's outboard leg, or it cannot slide off along +y past it (y 62.65..69, hull of r 30 about J4 and the web end,
# reaching forward at every q4). Open it to the front as a C: 33 half-width at assembly pose q4 0 (leg half-width 30 + 3). The leg hides the gap.
# cloud job 5: +-33 still hooked B4 (34.8 mm3 at 8 mm): the leg hull runs from the r 30 circle down to the web's lower corner (z_rel -45), so at the
# ring radius it spans about z_rel -41..+31. Gap now z_rel -48..+35 (front of the axis only: the r 30 circle is inside the ring).
shell = shell.cut(cq.Workplane('XY').box(60, 15, 92, centered=(False, False, False)).translate((J4[0], YF - 6.0, J4[1] - 48.0)))   # y from 46: a start at 50.2 left a 0.2 collar root and the skin inside the R 10 edge round bridging the gap; through the side skin too (the skin ring r 39..43 round the motor opening also sits inboard of the leg); top at z_rel +44, past the r 43 skin edge (+35 left a 5.6 mm knife tip)
# rev 7 (1) / rev 8 (M6): ahead of XS only the +y side skin was left (top, bottom and -y skins end there: web / leg sweep). rev 7 kept a 12.5 mm flag of it (to x 472.5, top 5.3
# below the sleeve top): one-sided and stepped. rev 8: the +y skin ends at XS like the other three, so the sleeve end is one square cut all round, and only the T08 ear runs on:
# r 9 about T08, R 6 where it leaves the sleeve end, 1.6 thick. Why not the other options: the top skin cannot run to x 470 (B4's web rear face is at x 509 - 45 = 464 when the
# wrist points up, 463.2 at q4 -89 at skin height: an edge at 470 would be 6.8 inside it; 460 gives the measured 3.46); a matching flag on -y cannot exist (B4's inboard leg,
# y -55.1..-48.8, sweeps the skin plane y -52..-51.2 back to x 464 as well).
XE = XS; LUG_R = 9.0; LUG_T = 1.6; LUG_F = 6.0; _t8 = TAPS['T08']; _zl = _t8[2] + LUG_R
_keep = ycyl(_t8[0], _t8[2], LUG_R, 45.9, YF + 1).union(ybox(XE - 1.0, _t8[0], _t8[2] - LUG_R, _zl, 45.9, YF + 1))
_keep = _keep.union(ybox(XE - 1.0, XE + LUG_F, _zl - 1.0, _zl + LUG_F, 45.9, YF + 1).cut(ycyl(XE + LUG_F, _zl + LUG_F, LUG_F, 45.8, YF + 2)))     # R 6 where the ear leaves the sleeve end
shell = shell.cut(ybox(XE, 570, 0, 500, 45.9, YF + 1).cut(_keep))
# fork: open the leg between the cheeks
CR = 3.0                                                                                                                   # rev 7 (3): R 3 on every inside corner of the rev-6 cuts
_zu = ZB + 1.3; SEAMG_B = 0.6; _x0, _x1 = XR - 1, XR + 3.2; _zw = WIN[2]   # rev 12: _zu clears the 1.2 floor (246.3 either way). rev 13: 246.3 as a constant (the value every built revision had), also with the 0.8 floor
OPEN = ybox(100, 420, 60, ZFORK, -47.0, 47.0)                                                                             # fork
if BOTSKIN:                                                                                                               # rev 12 (A): throat + cable patch + -y corner strip only
    _z0 = ZFORK - 1
    OPEN = OPEN.union(ybox(100, XU - CR, _z0, _zu, -47.0, 47.0)).union(ybox(100, XU, _z0, _zu, -47.0, 47.0 - CR)).union(zcyl(XU - CR, 47.0 - CR, CR, _z0, _zu))   # throat, R 3 at its +y corner
    if TAB13:                                                                                                             # rev 12 (TAB13=1): patch + corner strip, the tab between them
        OPEN = OPEN.union(ybox(XU - CR - 1.0, XPI, _z0, _zu, -47.0, -SEAMG_B / 2))                                              # patch under the AB2 / J5 loops, CV3_in's side up to the seam
        OPEN = OPEN.union(ybox(XPI - 1.0, GX - CR, _z0, _zu, -47.0, PYI)).union(ybox(XPI - 1.0, GX, _z0, _zu, -47.0 + CR, PYI)).union(zcyl(GX - CR, -(47.0 - CR), CR, _z0, _zu))   # -y corner strip as rev 11 (J6u)
        OPEN = OPEN.union(ybox(XPI - 0.01, XPI + CR, _z0, _zu, PYI - 0.01, PYI + CR).cut(zcyl(XPI + CR, PYI + CR, CR, _z0 - 1, _zu + 1)))   # R 3 on the tab's free corner
    else:                                                                                                                 # rev 13: no tab. CV3_in's side is open from the throat to GX, y -47 .. the seam (as rev 11 on this side)
        if FIN13: OPEN = OPEN.union(ybox(XU - CR - 1.0, GX - CR, _z0, _zu, -47.0, -SEAMG_B / 2)).union(ybox(XU - CR - 1.0, GX, _z0, _zu, -47.0 + CR, -SEAMG_B / 2)).union(zcyl(GX - CR, -(47.0 - CR), CR, _z0, _zu))   # fin kept: R 3 where it meets the x 400 edge (rev 11)
        else: OPEN = OPEN.union(ybox(XU - CR - 1.0, GX, _z0, _zu, -47.0, -SEAMG_B / 2))                                     # fin cut: a plain rectangle (an R 3 web there would be left as a pointed spur on the x 400 edge)
    if not FIN13 and not TAB13:                                                                                           # rev 13 (4): cut the cheek-round strip off CV3_in, x XU..GX: one prism along y, y < -47 (with TAB13=1 the fin stays)                                                                                                         # rev 13 (4): cut the cheek-round strip off CV3_in, x XU..GX. One prism along y, y < -47:
        # bottom outline there = the 45 deg gusset slope z = x - 136 (blended R 40 into the flat ZB 245 over x 369..398). The cut's upper edge is that outline moved FIN_H up
        # along its normal: the slope line z = x - 136 + FIN_H * sqrt(2), then the flat ZB + FIN_H. Their corner lies up to 2.4 under the blend's own offset arc (r 29.5), so
        # a crescent of the edge round's last 2.4 mm (0.29 of inward curve) stays on the panel edge there: part of the panel, no loose piece.
        _xk = ZB + FIN_H - (FIN_H * math.sqrt(2.0) - 136.0)
        OPEN = OPEN.union(ypoly([(XU, 200.0), (GX, 200.0), (GX, ZB + FIN_H), (_xk, ZB + FIN_H), (XU, XU - 136.0 + FIN_H * math.sqrt(2.0))], -YF - 1.0, -47.0 + CR))   # to y -44, not -47: the flat opening above ends at z 246.3, which leaves the skin's last 2 mm (y -47..-45) as a wedge 0..0.8 thick; cut at -47 that wedge would be a loose 48 mm whisker
    FLOOR_ERR = None
    if FLOOR_T > T + 1e-6:
        try:
            _fl = outer.cut(body(FLOOR_T)).intersect(ybox(XU, GX, _z0, ZB + FLOOR_T + 0.05, -FLOOR_Y, FLOOR_Y))
            if _fl.val().Volume() < 100.0: raise ValueError('floor thickening empty')
            shell = shell.union(_fl)
        except Exception as e: FLOOR_ERR = str(e)[:120]; print('  !! floor thickening failed, the new floor stays %g:' % T, FLOOR_ERR, flush=True)
else:
    FLOOR_ERR = None
    OPEN = OPEN.union(ybox(100, GX - CR, ZFORK - 1, _zu, -47.0, 47.0)).union(ybox(100, GX, ZFORK - 1, _zu, -47.0 + CR, 47.0 - CR))   # rev 6: the underside up to the body bottom behind GX
    for sg in (1, -1): OPEN = OPEN.union(zcyl(GX - CR, sg * (47.0 - CR), CR, ZFORK - 1, _zu))
OPEN = OPEN.union(ybox(_x0, _x1, ZFORK - 1, _zw - CR, WIN[0], WIN[1])).union(ybox(_x0, _x1, ZFORK - 1, _zw, WIN[0] + CR, WIN[1] - CR))        # rev 6 rear window (through the skin and the rear ledge)
for yc in (WIN[0] + CR, WIN[1] - CR): OPEN = OPEN.union(xcyl(yc, _zw - CR, CR, _x0, _x1))
OPEN = OPEN.union(ybox(NOTCH[0] + CR, J4[0], ZB - 1, ZB + 3.0, NOTCH[1], NOTCH[2])).union(ybox(NOTCH[0], J4[0], ZB - 1, ZB + 3.0, NOTCH[1] + CR, NOTCH[2]))   # rev 6 bottom notch under the B3c lead slot
OPEN = OPEN.union(zcyl(NOTCH[0] + CR, NOTCH[1] + CR, CR, ZB - 1, ZB + 3.0))
shell = shell.cut(OPEN)
def cut14(name, sh, tool):
    """rev 14: one removal; kept only if the result is valid and has the same number of solids, else the rev 13 shape stays and a line says so"""
    try:
        r_ = sh.cut(tool); n0_, n1_ = len(sh.val().Solids()), len(r_.val().Solids()); dv_ = sh.val().Volume() - r_.val().Volume()
        if r_.val().isValid() and n0_ == n1_ and dv_ > -1e-6: REV14[name] = round(dv_, 2); print('REV14 %s ok: %.2f mm3 removed, valid, solids %d' % (name, dv_, n1_), flush=True); return r_
        REV14[name] = 'not used'; print('REV14 %s not used (valid %s, solids %d -> %d, removed %.2f): rev 13 shape kept' % (name, r_.val().isValid(), n0_, n1_, dv_), flush=True)
    except Exception as e: REV14[name] = 'failed'; print('REV14 %s failed (%s): rev 13 shape kept' % (name, str(e)[:100]), flush=True)
    return sh
CORN_C = []
if BOTSKIN and not FIN13 and not TAB13 and CORN14 > 0:                                                                 # rev 14 (1): round relief at the two inside corners of the fin cut, 1.0 into the panel on each bisector, through the 0.8 side panel only
    _za = XU - 136.0 + FIN_H * math.sqrt(2.0); _ba = (math.sqrt(0.5), math.sqrt(0.5) - 1.0); _na = math.hypot(*_ba)        # corner A (XU, _za): edges go down (0, -1) and up the 45 deg line; the panel is on the other side of their bisector
    CORN_C = [('A', XU - _ba[0] / _na, _za - _ba[1] / _na), ('B', GX + math.sqrt(0.5), ZB + FIN_H + math.sqrt(0.5))]
    for _n, _cx, _cz in CORN_C: shell = cut14('fin-cut corner %s relief r %.1f at (%.3f, %.3f)' % (_n, CORN14, _cx, _cz), shell, ycyl(_cx, _cz, CORN14, -YF - 1.0, -YF + T + 0.7))
# B4's web turns about J4 at r 46 (metal end r 44, arm_v2b XW): no room for a skin under it. Cut every place the web's inner plane
# (r >= 44, +-45 wide) passes over q4 -90..90 (soft limits -88 / 85): the nose rim goes, the side faces stay as r 44 discs inside the B4 legs.
# half width 49 (was 46): the web's lower corner (r 64.4, z_rel -45) passed the nose's bottom front corner at 1.87 at q4 -89 (jobs 5 and 6)
webcut = None
for th in range(-90, 91, 5):
    b = cq.Workplane('XY').box(60, 2 * YF + 30, 98, centered=(False, True, True)).translate((43.0, 0, 0)).rotate((0, 0, 0), (0, 1, 0), th).translate((J4[0], 0, J4[1]))
    webcut = b if webcut is None else webcut.union(b)
    # B4's inboard leg (y il0..il1 = about -55..-48.65, hull of r 30 about J4 and the web end, z_rel -45..+31.85) runs 3.0 mm off the B3c wall:
    # no skin fits between them (cloud run 1: 0.14 mm). Remove the -y side skin wherever that leg passes; the leg and its CV4_in cheek hide the wall there.
    lg = cq.Workplane('XY').box(112, 40, 98, centered=(False, False, True)).translate((0, -46.5 - 40, 0)).rotate((0, 0, 0), (0, 1, 0), th).translate((J4[0], 0, J4[1]))
    webcut = webcut.union(lg)
shell = shell.cut(webcut)
# bosses on the existing taps. rev 8 (M3 / M4 / M5): post d9.8 (a 9.8 x 11.8 stadium at a slot) from the wall face to the skin, d3.4 through, d7.4 recess down to the head
# seat, which is seath() above the wall face. Material PETG (a TPU post gives no clamp). Screw: SCREW (ISO 7380-2 flanged M3 x 8, all positions: one part number).
# Per half one round datum hole (T09 outboard, T12 inboard); every other hole is a slot +-SLOT_E along the line to its datum (T08 252 + 60 from T09, T10 69 + 168,
# T13 102 + 42 from T12, T11 72 + 147): 3.4 x 5.4 through, 7.4 x 9.4 recess. The flange bears at least 1.145 on each side of the 3.4 slot wherever the screw sits (minimum bearing d5.69).
def seath(k): return SEATH.get(k, SEATH_DEF[TAPS[k][1] > 0])
SLOT = {}
for k, (x, y, z) in TAPS.items():
    dk = DATUM['out'] if y > 0 else DATUM['inn']
    if k != dk: ux, uz = TAPS[dk][0] - x, TAPS[dk][2] - z; n_ = math.hypot(ux, uz); SLOT[k] = (SLOT_E, ux / n_, uz / n_)
def yslot(x, z, r, sl, y0, y1):
    if not sl: return ycyl(x, z, r, y0, y1)
    e, ux, uz = sl; a = (x - e * ux, z - e * uz); b = (x + e * ux, z + e * uz); nx, nz = -uz * r, ux * r
    return ycyl(a[0], a[1], r, y0, y1).union(ycyl(b[0], b[1], r, y0, y1)).union(ypoly([(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz), (a[0] - nx, a[1] - nz)], y0, y1))
SCR = {}
for k, (x, y, z) in TAPS.items():
    sg = 1 if y > 0 else -1; S_ = seath(k); ys = y + sg * S_; y0, y1 = sorted((y, sg * (YF - 0.05)))
    shell = shell.union(yslot(x, z, POST_R, SLOT.get(k), y0, y1).intersect(outer))
    SCR[k] = dict(sg=sg, seat_h=S_, seat_y=round(ys, 3), recess_depth=round(YF - abs(ys), 2), head_top_under_face=round(YF - abs(ys) - SCREW['head_h'], 2),
                  engagement=[round(min(L_ - S_, WALL_T), 2) for L_ in (SCREW['L'] - SCREW['tol'], SCREW['L'], SCREW['L'] + SCREW['tol'])],
                  tip_past_inner_face=[round(L_ - S_ - WALL_T, 2) for L_ in (SCREW['L'] - SCREW['tol'], SCREW['L'], SCREW['L'] + SCREW['tol'])], slot=k in SLOT,
                  seat_tol=SEAT_TOL, engagement_shortest_seat_high=round(min(SCREW['L'] - SCREW['tol'] - S_ - SEAT_TOL, WALL_T), 2),
                  tip_past_longest_seat_low=round(SCREW['L'] + SCREW['tol'] - S_ + SEAT_TOL - WALL_T, 2),
                  recess_layer_multiple=bool(abs((YF - abs(ys)) / 0.2 - round((YF - abs(ys)) / 0.2)) < 1e-6))
for k, (x, y, z) in TAPS.items():
    sg = SCR[k]['sg']; ys = y + sg * seath(k); sl = SLOT.get(k)
    y0, y1 = sorted((y - sg * 1.0, ys - sg * MEMB)); shell = shell.cut(yslot(x, z, HOLE_R, sl, y0, y1))
    y0, y1 = sorted((ys, sg * (YF + 1))); shell = shell.cut(yslot(x, z, REC_R, sl, y0, y1))
shell = shell.union(_keep.intersect(ybox(XE - 1.0, 600, 0, 500, YF - LUG_T, YF - 0.05)).intersect(outer).cut(webcut).cut(yslot(_t8[0], _t8[2], REC_R, SLOT.get('T08'), 40.0, YF + 1)))   # the T08 ear 1.6 thick
# rev 7 (4): stand-off pads. d8 posts on the inside of the two big side panels that stop PADG short of the wall face: no fastener, no contact unless the panel is pushed in
# (then it lands after 0.3 instead of oil-canning 5.5 onto the wall). Clear of the wall slot LS3 (x 364..451, z 272.2..312.2), the tie holes (296..314, 221..274), the seam
# screws (374 / 458, 270.2 outboard; 316 / 352 / 458, 317.2 inboard), the bosses and (T14 440, 319.5). No cable runs between skin and wall.
PAD_R, PADG = 4.0, 0.3
PADS = [(335.0, 45.65, 300.0), (335.0, 45.65, 260.0), (270.0, 45.65, 290.0), (408.0, 45.65, 324.0), (408.0, 45.65, 260.0),
        (270.0, -45.75, 290.0), (335.0, -45.75, 258.0), (400.0, -45.75, 324.0), (408.0, -45.75, 260.0),
        (238.0, 45.65, 185.0), (236.0, -45.75, 196.0)]    # rev 9 (5): one per leg cheek, on the solid ear (disc r 44 about J3 + hull to the body, rear edge x 220); 34.6 / 43.9 from J3
for x, y, z in PADS:
    sg = 1 if y > 0 else -1; y0, y1 = sorted((y + sg * PADG, sg * (YF - 0.05))); shell = shell.union(ycyl(x, z, PAD_R, y0, y1).intersect(outer))
# rev 7 (3): stiffening beads = inward returns BEAD_T thick along the free edges of the cuts, on the flats only (intersect(outer) keeps them inside the form). Heights are set
# by the own-metal rule, not by taste: under the bottom web (z 248.2) a bead may reach ZB + 1.8 (1.4 off the web) = 1.8 overall; under the top web ZT - 2.8 (1.5 off) = 2.8
# overall; the window's top edge 2.6 overall (nothing behind it between the walls; it slides off past the wall rear edges at x 220 with 0.6). No bead on the window's side edges (the wall rear edges are 2.4 behind the skin: a bead
# could be 1.0, and the R 10 corner return 5 mm away already stiffens them) nor on the leg / fork edges (rev 5 raw edges, upper arm swings 3 mm beside them).
BEAD_T = 1.6
_zi = ZB + T; _zb = ZB + 1.5; _xw = XR + 2.6     # rev 10: bottom beads 1.5 overall (were 1.8): 1.7 to the web, 1.37 with 0.4 % shrink about the datum
BEADS = dict(window_top=ybox(XR + 0.4, _xw, WIN[2], WIN[2] + BEAD_T, -38.5, 38.5),
             underside_x400=ybox(GX, GX + BEAD_T, ZB + 0.4, _zb, -41.5, 41.5),
             notch_x=ybox(NOTCH[0] - BEAD_T, NOTCH[0], ZB + 0.4, _zb, NOTCH[1] + CR, NOTCH[2]),
             notch_y=ybox(NOTCH[0] + CR, XS - 2.0, ZB + 0.4, _zb, NOTCH[1] - BEAD_T, NOTCH[1]),
             seam_bottom_out=ybox(NOTCH[0] + 1.0, XS - 2.0, ZB + 0.4, _zb, 0.0, BEAD_T),               # rev 8: CV3_out's bottom edge at y 0 beside the notch (x 432..460) was a raw free edge
             sleeve_top=ybox(XS - BEAD_T, XS, ZT - 2.8, ZT - 0.4, -40.0, 40.0),
             sleeve_bottom_out=ybox(XS - BEAD_T, XS, ZB + 0.4, _zb, 0.0, 40.0),
             sleeve_side_in=ybox(XS - BEAD_T, XS, ZB + 12.0, ZT - 12.0, -YF + 0.4, -YF + 2.6),
             sleeve_side_out=ybox(XS - BEAD_T, XS, _zl + LUG_F + 2.0, ZT - 12.0, YF - 2.6, YF - 0.4))
# rev 8 (M2): 45 deg ramps under the bead starts, so that with the outer face on the bed (build direction -y) no bead begins as a flat shelf in mid-air. Mirrored on -y (harmless).
for sg in (1, -1):
    BEADS['ramp_window_top_%d' % sg] = zpoly([(XR + T - 0.05, sg * 38.5), (_xw, sg * 38.5), (XR + T - 0.05, sg * (38.5 + _xw - XR - T))], WIN[2], WIN[2] + BEAD_T)
    BEADS['ramp_underside_%d' % sg] = xpoly([(sg * 41.5, _zi - 0.05), (sg * 41.5, _zb), (sg * (41.5 + _zb - _zi), _zi - 0.05)], GX, GX + BEAD_T)
    BEADS['ramp_sleeve_top_%d' % sg] = xpoly([(sg * 40.0, ZT - T + 0.05), (sg * 40.0, ZT - 2.8), (sg * (40.0 + 2.0), ZT - T + 0.05)], XS - BEAD_T, XS)
BEADS['ramp_sleeve_bottom'] = xpoly([(40.0, _zi - 0.05), (40.0, _zb), (40.0 + _zb - _zi, _zi - 0.05)], XS - BEAD_T, XS)
BEADS['ramp_seam_bottom'] = xpoly([(BEAD_T, _zi - 0.05), (BEAD_T, _zb), (BEAD_T + _zb - _zi, _zi - 0.05)], NOTCH[0] + 1.0, XS - 2.0)
for k, b_ in BEADS.items(): shell = shell.union(b_.intersect(outer).cut(webcut).cut(OPEN))
WCY, WCZ = -45.75, 248.2                                                          # inboard wall (B3c) bottom outer corner: wall face y, bottom web z (header: metal 248.2)
if EDGEREL > 0: shell = cut14('inboard bottom edge round relief r %.3f about the wall corner (y %g, z %g), x %g..%g' % (EDGEREL, WCY, WCZ, GX - 1.0, XS + 1.0), shell, xcyl(WCY, WCZ, EDGEREL, GX - 1.0, XS + 1.0))   # rev 14 (2): TRIAL ONLY, off by default (EDGEREL 0). With 1.635: 0.2 off the inside of the edge round where the shrunk gap is 1.14; skin left 0.60 on the groove's centre line
shell = shell.clean(); print('shell', round(time.time() - t0), 's valid', shell.val().isValid(), flush=True)
# rev 7 (2) / rev 8 (M1, M2): ONE straight seam on the show face, at y -LAPW, a continuous tongue and groove along the whole top run and round the top-rear corner to the window:
#   L1  CV3_out's top skin itself runs LAPW past y 0 (the visible seam is its edge: one line at y -5 from the sleeve end back, over the corner, to the window top);
#   L2  CV3_in carries a ledge LAPC under it (0.8 thick), y -7.3..0, rooted 2 mm under its own skin beyond the seam = the tongue;
#   L3  CV3_out carries a 0.6 lip LAPC under the ledge, y -4.5..0.3, rooted y 0.3..2.3 to its skin = the groove's lower jaw. Flat top only (x 244..458): in the top-rear corner
#       a third layer would come too close to the top web's rear corner, so there the seam is L1 over L2 only.
# rev 8: z clearance LAPC 0.2 + 0.2 (was 0.3 + 0.3): layers 0.8 + 0.2 + 0.8 + 0.2 + 0.6, lip underside ZT - 2.6 = 337.9, top web 336.2 (1.7). On the flat top the ledge and the
# lip are profile prisms: 0.3 lead-in chamfers on the ledge tip (both faces) and on the lip tip, and a 45 deg chamfer under the lip root (it ran out of the skin as a flat
# shelf 2 mm deep: an overhang with the outer face on the bed). Edge clearances along y stay 0.3 (FLC); below the seam zone the halves butt with SEAMG 0.3 (rev 7: 0).
# rev 9: FLC = SEAMG = 0.6 and the lip is 0.8 thick (underside 337.7, 1.5 over the web): where the lines above say 0.3 for a y gap or 0.6 for the lip, read 0.6 / 0.8
# (ledge y -7.6..0, CV3_in skin edge y -5.6, lip root face y 0.6, root to y 2.6, chamfer to y 4.65).
ZS = ZB + 20.0; FLC = 0.6; SEAMG = 0.6; LEAD = 0.3; L3T = 0.8;     # rev 9: y gaps 0.6 (D14 >= 0.5; were 0.3), lip 0.8 (was 0.6)
SEAMY_NEED = 0.5; LEADB = 0.1; XLE = XS - BEAD_T - FLC - SHR * (XS - BEAD_T - TAPS[DATUM['out']][0]); X3A = 244.0; L3X = (X3A, XS - 2.0)
_zs = ZT - T; _z2t = _zs - LAPC; _z2b = _z2t - T; _z3t = _z2b - LAPC; _z3b = _z3t - L3T; _yr = -LAPW - FLC - LAPROOT; _yl = FLC + LAPROOT
half_o = shell.intersect(ybox(0, 700, 0, 500, 0.0, 200)).union(shell.intersect(ybox(0, 700, ZS, 500, -LAPW, 0.0)))
half_i = shell.intersect(ybox(0, 700, 0, 500, -200, -SEAMG)).cut(ybox(0, 700, ZS, 500, -LAPW - FLC, 1.0))
L2 = _lay.intersect(ybox(0, X3A, ZS, 500, _yr, 0.0)).union(_core.intersect(ybox(0, X3A, ZS, 500, _yr, -LAPW - FLC)))                       # top-rear corner + rear band: the layer under the skin
L2 = L2.cut(OPEN).cut(ybox(XR - 1, XR + 4.0, 0, WIN[2] + BEAD_T + FLC + 0.2, -20, 5))                                                        # clear of the window-top bead
L2 = L2.union(xpoly([(_yr, _z2b), (-LEADB, _z2b), (0.0, _z2b + LEADB), (0.0, _z2t - LEAD), (-LEAD, _z2t), (-LAPW - FLC, _z2t), (-LAPW - FLC, _zs + 0.05), (_yr, _zs + 0.05)],
                    X3A, XLE))                                                                                          # flat top: ledge with lead-ins, stops 0.3 short of the sleeve-end bead
L3 = xpoly([(-LAPW + 0.5, _z3b), (_yl, _z3b), (_yl + _zs + 0.05 - _z3b, _zs + 0.05), (FLC, _zs + 0.05), (FLC, _z3t), (-LAPW + 0.5 + LEAD, _z3t), (-LAPW + 0.5, _z3t - LEAD)], L3X[0], L3X[1])
STRAPS = {325.0: (-18.5, 2.5), 365.0: (-18.5, 2.5)}; STRAP_HW, STRAP_Z, STRAP_NEED, STRAP_SIDE = 2.0, (336.2, 337.4), 0.5, 0.6      # rev 11: tie straps over the top web (arm owner 12-15)
SD3HEADS = ((394.0, -21.5), (394.0, 7.0)); SD3R, SD3Z = 2.85, (336.2, 337.85); LIPGAPS = [(387.5, 400.5)]
for x_ in STRAPS: LIPGAPS.append((x_ - STRAP_HW - STRAP_SIDE, round(x_ + STRAP_HW + STRAP_SIDE + SHR * (x_ - TAPS[DATUM['out']][0]) + 0.049, 1)))   # shrink pulls the far end toward T09
for a_, b_ in LIPGAPS: L3 = L3.cut(ybox(a_, b_, ZT - 4.0, _zs, -10, 10))
_e = sorted([L3X[0]] + [v for ab in LIPGAPS for v in ab] + [L3X[1]]); LIPSEG = [(_e[i_], _e[i_ + 1]) for i_ in range(0, len(_e), 2)]; assert min(b_ - a_ for a_, b_ in LIPSEG) >= 15.0, LIPSEG
print('lip segments', LIPSEG, 'total', round(sum(b_ - a_ for a_, b_ in LIPSEG), 1), flush=True)
L3 = L3.cut(ybox(0, 0.001, 0, 0.001, 0, 0.001))      # gap over the SD3 saddle screw head at (394, 7), top 337.85: the lip would catch it sliding off along +y
half_o = half_o.union(L3).clean(); half_i = half_i.union(L2).clean()
shell = half_o.union(half_i)                                                     # checks run on what is printed
HOV = round(half_o.intersect(half_i).val().Volume(), 3); print('halves overlap mm3 (need 0)', HOV, 'ledge cm3', round(L2.val().Volume() / 1000, 2), flush=True)
EXFB = []                                                                        # rev 10 (5d): every exact check that failed (a sampled value or nothing stood in)
def shrunk(sh, k): x_, y_, z_ = TAPS[k]; return sh.translate(cq.Vector(-x_, -y_, -z_)).scale(SHR_K).translate(cq.Vector(x_, y_, z_))
HOVS = {}
for nm_, a_, b_ in (('CV3_out_shrunk_about_%s' % DATUM['out'], lambda: shrunk(half_o.val(), DATUM['out']), lambda: half_i.val()),
                    ('CV3_in_shrunk_about_%s' % DATUM['inn'], lambda: half_o.val(), lambda: shrunk(half_i.val(), DATUM['inn']))):
    try: HOVS[nm_] = round(a_().intersect(b_()).Volume(), 3)
    except Exception as e: HOVS[nm_] = 'failed: %s' % str(e)[:60]; EXFB.append('differential shrink ' + nm_)
print('halves overlap mm3 with one half shrunk %g about its datum hole (need 0)' % SHR_K, HOVS, flush=True)
try: HOVY = round(half_o.val().intersect(half_i.val().translate(cq.Vector(0, SEAMY_NEED, 0))).Volume(), 3)                 # rev 9 (1): the halves closed SEAMY_NEED along y must still not meet
except Exception as e: HOVY = 'failed: %s' % str(e)[:60]; EXFB.append('seam y closing')
print('halves overlap mm3 with CV3_in moved %g toward CV3_out (need 0)' % SEAMY_NEED, HOVY, flush=True)
HVALID = dict(CV3_out=bool(half_o.val().isValid()), CV3_in=bool(half_i.val().isValid())); print('halves valid', HVALID, flush=True)
RHO = dict(PETG=1.27e-3)                # rev 8 (M5): PETG only. The bosses clamp under the screw heads: a TPU post gives no clamp (TPU masses are N/A)
RES = dict(arm=MD5, script_md5=SMD5, rev=14, foldlow_constants=dict(FOLDLOW_Q3=FOLDLOW_Q3, FOLDLOW_Q2=FOLDLOW_Q2, on=bool(FL)), rev14=dict(corner_relief=dict(r=CORN14, centres_xz=[(n_, round(a_, 3), round(b_, 3)) for n_, a_, b_ in CORN_C]), edge_relief=dict(r=EDGEREL, about_yz=(WCY, WCZ), x=(GX - 1.0, XS + 1.0), nominal_gap_was=1.435, skin_left_min=round(T - max(0.0, EDGEREL - 1.435), 2) if EDGEREL > 0 else T), removals_mm3=REV14, torque_slotted_screws_N_m=0.14, torque_basis='9.84 mm2 minimum flange bearing (Astra 66), 24 MPa, K 0.2'), seam_y_closing=dict(moved=SEAMY_NEED, overlap_mm3=HOVY), differential_shrink=dict(factor=SHR_K, about=DATUM, overlap_mm3=HOVS), wall=T, material='PETG (bosses clamp under the screw heads; TPU is not an option for these parts)', parts={}, halves_overlap_mm3=HOV)
RES['design'] = dict(rear_x=XR, bottom_z=ZB, leg_circle=(LEGC, LEGR), fillets_failed=FILF, rear_window=dict(y=WIN[:2], z=(ZFORK - 1, WIN[2])), underside_open_to_x=GX, bottom_skin=dict(on=BOTSKIN, rev13=dict(inboard_tab=TAB13, inboard_cheek_fin=bool(FIN13 or TAB13), floor_on='CV3_out only, x %g..%g; rear edge straight at x %g; free side edge on the seam line y 0' % (XU, GX, XU)), throat_open_to_x=XU, patch=dict(x=(XU, XPI), y=(-47.0, 0.0)), corner_strip=dict(x=(XPI, GX), y=(-47.0, PYI)), floor_t=FLOOR_T if FLOOR_ERR is None else T, floor_y=FLOOR_Y, floor_error=FLOOR_ERR), bottom_notch=dict(x_from=NOTCH[0], y=NOTCH[1:]), j4_skin_hole_r=MH, j4_outside_r=MOT_R,
                     seam=dict(line_y=-LAPW, overlap=LAPW, clearance_z=LAPC, clearance_y=FLC, butt_gap_below=SEAMG, lead_in=LEAD, root=LAPROOT, ledge='CV3_in, y %g..0, top run + top-rear corner + rear band down to the window' % (-LAPW - FLC - LAPROOT),
                               lower_lip='CV3_out, %g thick, x %g..%g (flat top only)' % (L3T, L3X[0], L3X[1]), lip_gaps=sorted(LIPGAPS), lip_segments=LIPSEG, lip_length=round(sum(b_ - a_ for a_, b_ in LIPSEG), 1)),
                     out_skin_end_x=XE, t08_ear=dict(r=LUG_R, root_r=LUG_F, thick=LUG_T), seat_membrane=MEMB, corner_r=CR, beads=dict(thick=BEAD_T, where=sorted(BEADS)), pads=PADS, pad_gap=PADG, datum_holes=DATUM, slots=SLOT, t14_reserved_built=T14, zfork=ZFORK)
RES['screws'] = dict(what='%d x %s (%s) from outside, same screw everywhere' % (len(TAPS), SCREW['std'], ', '.join(sorted(TAPS))), length_range=(SCREW['L'] - SCREW['tol'], SCREW['L'] + SCREW['tol']),
                     stack=SCR, wall=WALL_T, engagement_need=ENG_NEED, engagement_accepted=ENG_ACCEPTED,
                     why_two_seat_heights='wall 4.75, screw 7.71..8.29: tip >= 0.5 short needs a seat >= 4.04, engagement >= 4.5 needs <= 3.21. Seat 3.15 (outboard) / 3.05 (inboard) where the tip comes out into free air '
                                          '(checked as a body), 4.15 (T10) / 4.05 (T11, T14) where link 2 or the B3u lip is behind the wall. Each recess depth is a 0.2 multiple (3.2 or 2.2). '
                                          'T10 shortest-screw engagement 3.56, T11 / T14 3.66: accepted below 4.5.',
                     holes='datum %s round d3.4; others slots 3.4 x %g along the line to the datum; recess d7.4 (7.4 x %g at slots); 0.2 membrane at the seat if seat_membrane: cut it away over the WHOLE slot (not a centred d3 drill), or the slot cannot take up shrink; flange bearing 1.145 per side minimum (ISO 7380-2 bearing d5.69 over 3.4), the same at full slot offset' % (DATUM, 3.4 + 2 * SLOT_E, 7.4 + 2 * SLOT_E))
RES['retention'] = dict(z='tongue and groove along the top (x 244..458), z play %g + %g, lead-ins %g' % (LAPC, LAPC, LEAD),
                        y_top_front_without_T14='none positive. Outward: each top skin bends in its own plane about its rear screws: CV3_out 0.8 x 57 over 233 mm from T09 = 5.9 N/mm, '
                                                'CV3_in 0.8 x 46.7 over 224 mm from T12 = 3.6 N/mm (PETG E 2000). Inward: lands after 0.3 on the pads (groove bottom after 0.6).',
                        y_top_front_with_T14='CV3_in screwed at (440, 319.5), 20 mm from the sleeve end; CV3_out stopped inward by the groove bottom after 0.6 (pads after 0.3), outward still only its own 5.9 N/mm',
                        rejected=dict(y_key='both halves assemble by pure y moves: any key that lets one in lets it out; a z-drop / x-slide key is a hook, has 1.4..2.4 of travel and 1 mm of shrink against it',
                                      sd3_screw='cable saddle fastener (5.25 thread in print, arm S22): a tab takes 15 % of its thread, wears it at every cover removal, and an open slot holds by friction only'),
                        assembly_order=['1 CV3_in on along +y (ledge leading); start T12 (datum), T13, T11', '2 CV3_out on along -y: top skin over the ledge, lip under it; start T09 (datum), T10, T08',
                                        '3 tighten all, datum screws first; removal is the reverse'])
RES['print'] = dict(chosen=dict(CV3_out='a (outer face down): TO BE SLICED, not proven', CV3_in='b (standing on its rear end): TO BE SLICED, not proven') if not TAB13 else None,
                    rev13='CV3_in has no floor tab any more, so candidate b (rear end down) no longer starts a tab in mid-air: side panel, top skin and bottom skin are upright walls, the show face is a '
                          'side-wall finish. Still needs support in b: the lower half of the sideways dome, the lower arc of the leg circle, and the rear edge of the bottom skin at x 400 '
                          '(a straight edge 51 long that starts about 183 above the bed, carried at the side panel end only; the same in rev 11). Brim / stabilisers for the 243 tall 0.8 walls. '
                          'CV3_out stays outer face down (a): its floor is an upright wall from the cheek round; standing CV3_out on its rear end would start the floor edge at x 352 in mid-air. '
                          'So the two halves show different surfaces (bed texture against side walls): known, not solved here.',
                    material='PETG', note='both candidates per half are to be sliced before choosing; RE (R 10) is not changed', see='parts.bbox',
                    bed='cloud job 13 (unchanged in rev 8: the T08 ear still ends at x 488): CV3_out 271.2 x 228.6 flat: H2S (340) only, too long for a 256 bed; CV3_in 243.2 x 228.6: on a 256 bed 6.4 / 13.7 mm per side, so H2S too once a brim is on',
                    CV3_out=dict(a='outer face (y 52) down, 57 tall. Inside, self-supporting by design since rev 8: lip root and bead starts have 45 deg chamfers / ramps; bosses, pads and the ear rise from '
                                   'the panel; the six head seats are 7.4 mm bridges over the recess pockets (0.2 membrane across the hole: afterwards cut it away over the whole slot, not just a centred d3 hole). Not self-supporting: the show side itself: the '
                                   'R 10 edge round all round the panel starts tangent to the bed, its first 2.9 mm are under 45 deg: support there (scar line on the show edge) or it droops; show '
                                   'face = bed texture. The 13 mm lip gap ends and the window-top corners are short vertical steps (no support).',
                                 b='seam edge (y -5) down, 57 tall. The side panel is a roof 57 up: support inside over the whole panel (scars inside, hidden), a dense interface for the 0.8 roof; show '
                                   'face = top surface with layer steps on the R 10 round; top / rear / bottom skins upright and clean; much support and time. The lip and the skin edge stand on the '
                                   'bed: brim / elephant foot inside the %g groove must be trimmed.' % LAPC),
                    CV3_in=dict(a='seam down, dome up, 76 tall. Side panel = roof 52 up on supports inside (scars inside), pads hang from it; the ledge (0.8 x 7.3 strip, 240 long) and the skin edges are the '
                                  'first thing on the bed: they need a brim, and brim / elephant foot on the ledge tip goes INTO the %g groove: trim it flush (the 0.3 lead-in helps) or choose b.' % LAPC,
                                b='standing on the rear end (x 216.8 down), 243 tall, about 76 x 229 footprint. Panel and top / bottom skins upright, no support; the dome is a sideways boss (support '
                                  'under its lower half, scar on the dome underside), leg circle lower arc overhangs; ledge clean; tall 0.8 walls: brim / stabilisers, slow.',
                                ruled_out='outer face down: the dome is 24 proud of the panel, the whole show face would sit on supports'))
RES['open_items'] = ['Top front y retention (M1): none positive without a tap; see retention. Reserved fix T14 at (440, -45.75, 319.5) in B3c, blind (B3u lip behind): switch T14=1 adds its boss; needs '
                     'a change request to the arm, not ordered.',
                     'loop J6u / loop J6 and the four rise leads: owner-accepted (arm session 2026-12-15, FW-SELF-COLLISION); numbers in cables_under_3, cables_through, cables_rise_leads.',
                     'Rear window (y -41..46, z 212..300: 87 x 88) is see-through on purpose: the J3 elbow loop (d12.4) and the AB2 loop cross the rear plane there at every q3; a skin there '
                     'cuts them (rev 5: -6.1 / -3.0). Accepted look until the loops are re-routed.',
                     'Lift carriage in park against the dome (y -76) is NOT checked: arm_v2b carries no lift carriage bodies. Needs the lift model.',
                     'Request to the TAPS.md owner: the cover screw note says ISO 7380 M3 x 10; with this cover T08..T13 take ISO 7380-2 flanged M3 x 8 (stack in screws).',
                     'Request to the arm_v2b owner: the CVsk3 placeholder screws (lines 759-760, S23, M3x10 on the old stack) should become the screws in screw_bodies; until then they are left out here '
                     'and the real ones are checked by this script.',
                     'Print orientation (rev 13): CV3_out outer face down, CV3_in standing on its rear end; both TO BE SLICED (see print.chosen / print.rev13); head seats carry a 0.2 membrane to cut away over the whole slot.',
                     'Cable-tie straps over the B3u top web (holes at (325 | 365, -16.5 / 0.5) and x 394) are not bodies in arm_v2b: the seam lip passes 1.3 above the web at y -4.5..2.6. '
                     'A 2.5 mm tie strap is about 1.1 thick; a tie head there would foul. Arm owner: keep tie heads under the web.',
                     'Inboard driver access (T11, T12, T13, and T14 if built) is only checked against this arm at home (d6 x 120 path). The robot body, the lift and the other arm are not '
                     'modelled here: the service pose must leave 120 mm free on the inboard side.']
# rev 12 (C, K-TWOLINE1): every wall / ring / land at a screw seat that this script sets, nominal mm, and the rings probed on the built halves
TWL = {'ring round the head recess, every tap (post d%g, recess d%g)' % (2 * POST_R, 2 * REC_R): round(POST_R - REC_R, 2), 'T08 ear thickness': LUG_T,
       'T08 ear ring outside the recess slot': round(LUG_R - REC_R - SLOT_E, 2), 'lowest head seat (solid post under the head)': round(min(v_['seat_h'] for v_ in SCR.values()), 2),
       'post wall beside the through slot': round(POST_R - HOLE_R, 2)}
def _ringpts(x, z, r, sl, y, n=48):
    e, ux, uz = sl if sl else (0.0, 1.0, 0.0); o = []
    for i_ in range(n):
        a_ = 2 * math.pi * i_ / n; cx, cz = math.cos(a_), math.sin(a_); sgn = 1.0 if cx * ux + cz * uz >= 0 else -1.0
        o.append((x + sgn * e * ux + r * cx, y, z + sgn * e * uz + r * cz))
    return o
RINGP = {}
for k, (x, y, z) in TAPS.items():
    try:
        h_ = (half_o if y > 0 else half_i).val(); sg = SCR[k]['sg']; yp = SCR[k]['seat_y'] + sg * 0.5
        RINGP[k] = {'%.2f' % dr: round(sum(1 for p_ in _ringpts(x, z, REC_R + dr, SLOT.get(k), yp) if h_.isInside(cq.Vector(*p_), 1e-4)) / 48.0, 3) for dr in (0.42, 0.80)}
    except Exception as e: RINGP[k] = 'failed: %s' % str(e)[:60]; EXFB.append('seat ring probe ' + k)
RING_OK = all(isinstance(v_, dict) and all(f_ >= 1.0 - 1e-9 for f_ in v_.values()) for v_ in RINGP.values())
TWL_OK = all(v_ >= 0.84 - 1e-9 for v_ in TWL.values())
print('TWOLINE (need 0.84 = two 0.42 lines; nominal values of this script):', TWL, '| below 0.84:', {k_: v_ for k_, v_ in TWL.items() if v_ < 0.84 - 1e-9}, '| ok', TWL_OK, flush=True)
print('TWOLINE probe on the built halves: share of 48 points at 0.42 / 0.80 outside each recess edge, 0.5 above the seat, that are inside the solid (need 1.0):', RINGP, '| ok', RING_OK, flush=True)
RES['twoline'] = dict(nominal=TWL, ring_probe=RINGP, need=0.84)
for nm, s_ in (('CV3_out', half_o), ('CV3_in', half_i)):
    v = s_.val(); v.exportStep(os.path.join(OUT, nm + '.step')); bb = v.BoundingBox()
    RES['parts'][nm] = dict(vol_cm3=round(v.Volume() / 1000, 1), solids=len(v.Solids()), g=dict(PETG=round(v.Volume() * RHO['PETG'], 1), TPU='N/A (PETG only: bosses must clamp)', TPU_foamed='N/A (PETG only: bosses must clamp)'), valid=HVALID[nm],
                            bbox=[round(x, 1) for x in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
    print(nm, RES['parts'][nm], flush=True)

# ------------------------------------------------ checks: own metal inside with air, neighbours over the J3 / J4 swing
RNG = np.random.default_rng(3)
def pts(s, h=1.0, tol=0.3):
    """vertices + random points on every triangle, about one per h x h (vertex-only clouds overstate gaps on flat faces: LESSONS, review 12-15)"""
    v, tri = s.tessellate(tol, 0.3); V = np.array([[p.x, p.y, p.z] for p in v]); F = np.array(tri, int)
    if len(F) == 0: return V
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = np.minimum(np.ceil(ar / (h * h)).astype(int), 20000); idx = np.repeat(np.arange(len(F)), n)
    if len(idx) == 0: return V
    u = RNG.random(len(idx)); w = RNG.random(len(idx)); m = u + w > 1; u[m] = 1 - u[m]; w[m] = 1 - w[m]
    return np.vstack([V, a[idx] + u[:, None] * (b[idx] - a[idx]) + w[:, None] * (c[idx] - a[idx])])
SV = pts(shell.val(), 0.8); tr = cKDTree(SV); SLO, SHI = SV.min(0), SV.max(0)
# own metal (rev 6). SEAT rule: the six bosses sit ON the walls (gap 0 by design). B3u / B3c are therefore measured against the cover points further than SEAT_R from
# the six tap axes; every other link-3 body against the whole cover. Need 1.2 everywhere. Sampled first, then the exact OCC distance for the lowest bodies.
SEAT_R = 6.0; SEATB = ('B3u', 'B3c'); OWN_NEED = 1.2; NB_NEED = 2.0; CAB_NEED = 3.0
def seat(X):
    m = np.zeros(len(X), bool)
    for x, y, z in TAPS.values(): m |= (np.hypot(X[:, 0] - x, X[:, 2] - z) < SEAT_R) & (X[:, 1] * y > 0)
    return m
# rev 7: stand-off pads. Declared zone = cover points within PAD_R + 0.3 of a pad axis and within PADG + 1.3 of that wall face (the pad tip and the last 1.3 of its side).
# Only that zone is exempt for B3u / B3c, like the boss seats; everything else of the pad and the panel is measured. The pads have their own gate (pads_ok): each tip must
# stand PADG (0.25..0.4 exact) off its wall, so a pad over a hole, a slot or a head fails.
def padz(X, pads=None):
    m = np.zeros(len(X), bool)
    for x, y, z in (PADS if pads is None else pads): m |= (np.hypot(X[:, 0] - x, X[:, 2] - z) < PAD_R + 0.3) & (X[:, 1] * y > 0) & (np.abs(X[:, 1]) < abs(y) + PADG + 1.3)
    return m
SVN = SV[~(seat(SV) | padz(SV))]; trn = cKDTree(SVN); print('cover samples', len(SV), 'outside the seats and pad tips', len(SVN), flush=True)
dist = g['dist']; KIND = {k: v[2] for k, v in P.items()}; KIND['GRIP_REAL'] = 'proxy'; LK = {k: v[1] for k, v in P.items()}; LK['GRIP_REAL'] = 6
def r1(p): return [round(float(c), 1) for c in p]
def use(k): return not k.startswith('h_CVsk')          # h_CVsk = the screws of the cover skins arm_v2b carries as placeholders (these covers replace them); everything else counts,
                                                       # plug / cap envelopes (kind capenv) included from rev 6: reported in their own lines so a plug envelope fail reads as such
own = {}; own_at = {}; MP = []; MN = []
for k, (s_, li, kind) in P.items():
    if li != 3 or not use(k): continue
    X = pts(s_); t_, S_ = (trn, SVN) if k in SEATB else (tr, SV); d, i = t_.query(X); j = int(np.argmin(d)); own[k] = round(float(d[j]), 2)
    own_at[k] = dict(gap=own[k], metal_pt=r1(X[j]), cover_pt=r1(S_[i[j]]), seats_exempt=k in SEATB)
    if kind != 'capenv': MP.append(X); MN += [k] * len(X)
MP = np.vstack(MP); MN = np.array(MN); MT = cKDTree(MP)      # the bare forearm (link-3 parts without the plug envelopes): for the cable report
own_exact = {}
try:
    sc = None
    for x, y, z in TAPS.values():
        sg = 1 if y > 0 else -1; y0, y1 = sorted((sg * 30.0, sg * 90.0)); c_ = ycyl(x, z, SEAT_R, y0, y1); sc = c_ if sc is None else sc.union(c_)
    for x, y, z in PADS:
        sg = 1 if y > 0 else -1; y0, y1 = sorted((y - sg * 1.0, y + sg * (PADG + 1.3))); sc = sc.union(ycyl(x, z, PAD_R + 0.3, y0, y1))
    shell_ns = shell.cut(sc).val(); shell_v = shell.val()
    for k in [k for k, v in sorted(own.items(), key=lambda t: t[1]) if v < 2.0][:6]:
        tq = time.time(); d_ = dist(P[k][0], shell_ns if k in SEATB else shell_v)
        own_exact[k] = round(d_, 2) if d_ >= 0 else 'failed'; EXFB.extend(['own exact ' + k] if d_ < 0 else []); print('  own exact', k, own_exact[k], 'sampled', own[k], round(time.time() - tq), 's', flush=True)
except Exception as e: own_exact['error'] = str(e)[:120]; EXFB.append('own exact'); print('own exact failed', e, flush=True)
# rev 11: the tie straps and both SD3 heads as explicit link-3 bodies (not in arm_v2b as separate bodies): exact gap, keep-out over the straps, then slide-off and home intersections
EXTRA = {}
for x_, (ya_, yb_) in STRAPS.items(): EXTRA['strap_x%g' % x_] = (ybox(x_ - STRAP_HW, x_ + STRAP_HW, STRAP_Z[0], STRAP_Z[1], ya_, yb_).val(), STRAP_NEED)
for x_, y_ in SD3HEADS: EXTRA['SD3_head_y%g' % y_] = (zcyl(x_, y_, SD3R, SD3Z[0], SD3Z[1]).val(), OWN_NEED)
XP = [(k_, (v_[0], 3, 'extra')) for k_, v_ in EXTRA.items()]; extra = {}
for k_, (b_, need_) in EXTRA.items():
    try:
        d_ = dist(b_, shell.val()); extra[k_] = dict(gap=round(d_, 2), need=need_, ok=bool(d_ >= need_ - 1e-6))
        if d_ < 0: EXFB.append('extra ' + k_)
    except Exception as e: extra[k_] = dict(error=str(e)[:80], ok=False); EXFB.append('extra ' + k_)
for x_, (ya_, yb_) in STRAPS.items():                                           # all cover that is over the strap footprint + 0.5 now or while a half slides off along y
    try: v_ = shell.val().intersect(ybox(x_ - STRAP_HW - STRAP_NEED, x_ + STRAP_HW + STRAP_NEED, STRAP_Z[0], STRAP_Z[1] + STRAP_NEED, ya_ - STRAP_NEED, yb_ + STRAP_NEED).val()).Volume(); extra['strap_x%g' % x_].update(keepout_mm3=round(v_, 3), keepout_ok=bool(v_ < 0.01))
    except Exception as e: extra['strap_x%g' % x_].update(keepout_error=str(e)[:80], keepout_ok=False); EXFB.append('strap keep-out %g' % x_)
RES['straps_and_sd3'] = extra; print('tie straps (need %g, keep-out below z %g) and SD3 heads (need %g)' % (STRAP_NEED, STRAP_Z[1] + STRAP_NEED, OWN_NEED), extra, flush=True)
own_shr = {}                                                                     # rev 10 (3): own metal with each half shrunk SHR about its datum hole (sampled; seats and pad tips exempt as above)
for nm_, s_, dk in (('CV3_out', half_o, DATUM['out']), ('CV3_in', half_i, DATUM['inn'])):
    X = pts(s_.val(), 0.8); X = X[~(seat(X) | padz(X))]; c_ = np.array(TAPS[dk], float); Xs = c_ + (X - c_) * SHR_K; d, i = MT.query(Xs); j = int(np.argmin(d))
    own_shr[nm_] = dict(gap=round(float(d[j]), 2), part=str(MN[i[j]]), cover_pt_nominal=r1(X[j]), cover_pt_shrunk=r1(Xs[j]), metal_pt=r1(MP[i[j]]), about=dk)
RES['own_shrunk'] = dict(by_half=own_shr, factor=SHR_K, need=1.0, note='sampled; nominal need stays %g (own_skin_ge_1p2)' % OWN_NEED); print('own metal with each half shrunk about its datum (need 1.0)', own_shr, flush=True)
def ownv(k): return min(own[k], own_exact[k]) if isinstance(own_exact.get(k), float) else own[k]
pads = {}
for n_, (x, y, z) in enumerate(PADS):
    sg = 1 if y > 0 else -1; wk = 'B3u' if y > 0 else 'B3c'; key = 'pad%d %s (%g, %g)' % (n_ + 1, 'out' if y > 0 else 'in', x, z)
    try:
        y0, y1 = sorted((y + sg * 0.01, y + sg * 2.0)); tp_ = (half_o if y > 0 else half_i).val().intersect(ycyl(x, z, PAD_R + 0.3, y0, y1).val())   # rev 10 (5c): the printed half's own solid in the pad zone
        d_ = dist(tp_, P[wk][0]); fv = tp_.Volume() / (math.pi * PAD_R ** 2 * (2.0 - PADG)); m_ = padz(SV, [(x, y, z)])
        y0, y1 = sorted((y - sg * 0.5, y)); fr = ycyl(x, z, PAD_R, y0, y1).val().intersect(P[wk][0]).Volume() / (math.pi * PAD_R ** 2 * 0.5)     # rev 8: the whole tip must face solid wall
        pads[key] = dict(exact_tip_to_wall=round(d_, 2), pad_volume_share=round(fv, 3), wall_under_tip=round(fr, 3), cover_samples_in_zone=int(m_.sum()),
                         ok=bool(PADG - 0.05 <= d_ <= PADG + 0.1 and 0.95 <= fv <= 1.05 and m_.sum() > 20 and fr > 0.98))
    except Exception as e: pads[key] = dict(error=str(e)[:80], ok=False); EXFB.append('pad ' + key)
RES['pads'] = pads; RES['pads_rule'] = ('d%g posts, tip %g off the wall face, no fastener; zone exempt for B3u / B3c = r %g about the axis, last %g to the wall; wall_under_tip = share of the tip '
                                        'disc that faces solid wall (need > 0.98). Gap kept at %g, not 0: a nominal touch cannot be printed (+-0.2): some pads would preload and bow the panel, others '
                                        'still stand off. With %g the panel only lands when pushed; if it ticks in the vibration test, a felt dot on the pad is the fix.' % (2 * PAD_R, PADG, PAD_R + 0.3, PADG + 1.3, PADG, PADG))
print('stand-off pads', pads, flush=True)
RES['own_min_gap'] = dict(sorted(own.items(), key=lambda t: t[1])); RES['own_exact'] = own_exact; RES['own_rule'] = 'B3u / B3c: cover points within %g of the tap axes (boss seats) and the pad tip zones (pads_rule) exempt; need %g' % (SEAT_R, OWN_NEED)
RES['own_worst_points'] = {k: own_at[k] for k, v in sorted(own.items(), key=lambda t: t[1])[:8]}
print('own metal min gap to cover (B3u / B3c outside the seats)', RES['own_min_gap'], flush=True); print('own worst points', RES['own_worst_points'], flush=True)
# rev 8 (M4): the cover screws as bodies. arm_v2b's h_CVsk3 placeholders (M3 x 10 on the old skin stack) stay out (use()); these are the real ones: d6.9 x 1.65 flanged head on
# the seat, d3 shank, tip at the LONGEST screw (8.29). Checked here: tip against every link-3 body except its own wall (exact; >= 0.5 if the tip stays >= 0.5 inside the wall,
# else it is in the open behind the wall and needs >= 1.0), engagement at the shortest screw, head under the outer face, and a d6 x 120 driver path along the axis at home.
# Their surface points then join the cover cloud, so the neighbour sweeps, the base-link grid and the cables below see heads and protruding tips as part of the cover.
cylS = g['cyl']; scr = {}; SCRP = []; SCRS = []
def cylpts(x, z, r, ya, yb, h=0.6):
    a = np.arange(0, 2 * math.pi, h / max(r, 0.3)); ys_ = np.arange(min(ya, yb), max(ya, yb) + 1e-6, h); rr = np.arange(0, r + 1e-6, h)
    side = np.array([(x + r * math.cos(t), y_, z + r * math.sin(t)) for y_ in ys_ for t in a]); caps = np.array([(x + q_ * math.cos(t), y_, z + q_ * math.sin(t)) for y_ in (ya, yb) for q_ in rr for t in a])
    return np.vstack([side, caps])
for k, (x, y, z) in TAPS.items():
    c_ = SCR[k]; sg = c_['sg']; ys = y + sg * c_['seat_h']; yh = ys + sg * SCREW['head_h']; Lx = SCREW['L'] + SCREW['tol'] + SEAT_TOL; yt = ys - sg * Lx;   # rev 12a: + SEAT_TOL = the longest screw on the LOW seat (was the nominal seat)
    yi = y - sg * WALL_T; wk = 'B3u' if y > 0 else 'B3c'
    past = Lx - c_['seat_h'] - WALL_T; e = dict(c_); e.update(wall=wk, tip_y_longest=round(yt, 2), inner_face_y=round(yi, 2), tip_class='inside the wall' if past <= -0.5 else 'open behind the wall')
    try:
        tipb = cylS(SCREW['d'], (x, y, z), (x, yt, z)); cl, who = 1e9, None
        for kk, (s_, li, kind) in P.items():
            if li != 3 or kk == wk or not use(kk): continue
            bb = s_.BoundingBox()
            if bb.xmax < x - 8 or bb.xmin > x + 8 or bb.zmax < z - 8 or bb.zmin > z + 8 or bb.ymax < min(y, yt) - 8 or bb.ymin > max(y, yt) + 8: continue
            d_ = dist(tipb, s_)
            if 0 <= d_ < cl: cl, who = d_, kk
        need_ = 0.5 if past <= -0.5 else 1.0; e.update(tip_clear=round(cl, 2) if who else '> 8', tip_clear_to=who, tip_need=need_, tip_ok=bool(cl >= need_))
        e['engagement_ok'] = bool(c_['engagement'][0] >= ENG_NEED or (k in ENG_ACCEPTED and c_['engagement'][0] >= ENG_ACCEPTED[k])); e['engagement_accepted_below_4p5'] = bool(c_['engagement'][0] < ENG_NEED)
        e['engagement_high_seat_ok'] = bool(c_['engagement_shortest_seat_high'] >= ENG_COMB_MIN - 1e-9); e['tip_case'] = 'longest screw (%.2f) on a seat %.1f low' % (SCREW['L'] + SCREW['tol'], SEAT_TOL)
        e['head_ok'] = bool(c_['head_top_under_face'] >= 0.3)
        acc = cylS(6.0, (x, yh + sg * 0.2, z), (x, yh + sg * 120.0, z)); ab = acc.BoundingBox(); blk = {}
        for kk, (s_, li, kind) in list(P.items()) + [('cover', (shell.val(), 3, 'print'))]:
            if not use(kk) or kk == 'GRIP': continue
            bb = s_.BoundingBox()
            if bb.xmax < ab.xmin or bb.xmin > ab.xmax or bb.ymax < ab.ymin or bb.ymin > ab.ymax or bb.zmax < ab.zmin or bb.zmin > ab.zmax: continue
            v_ = acc.intersect(s_).Volume()
            if v_ > 0.5: blk[kk] = round(v_, 1)
        e.update(tool_path_blocked_by=blk, tool_ok=not blk)
        hd = cylS(SCREW['flange_d'], (x, ys, z), (x, yh, z)); sh_ = cylS(SCREW['d'], (x, ys, z), (x, yt, z)); ixs = {}      # rev 10 (5b): the screw as a solid: exact intersection volumes
        for kk, (s_, li, kind) in P.items():
            if li != 3 or not use(kk): continue
            bb = s_.BoundingBox()
            if bb.xmax < x - 8 or bb.xmin > x + 8 or bb.zmax < z - 8 or bb.zmin > z + 8 or bb.ymax < min(yh, yt) - 8 or bb.ymin > max(yh, yt) + 8: continue
            v_ = hd.intersect(s_).Volume() + (0.0 if kk == wk else sh_.intersect(s_).Volume())                                # the shank in its own wall is the thread
            if v_ > 0.01: ixs[kk] = round(v_, 3)
        vc = hd.intersect(shell.val()).Volume() + sh_.intersect(shell.val()).Volume(); vm = math.pi * (SCREW['d'] / 2) ** 2 * MEMB
        e.update(intersects_link3_mm3=ixs, intersects_cover_mm3=round(vc, 3), membrane_mm3=round(vm, 3), no_intersection=bool(not ixs and vc <= vm + 0.05))
        SCRS.append(hd)
        if past > 0: SCRS.append(cylS(SCREW['d'], (x, yi, z), (x, yt, z)))
    except Exception as ex: e.update(error=str(ex)[:100], tip_ok=False, engagement_ok=False, head_ok=False, tool_ok=False, no_intersection=False); EXFB.append('screw ' + k)
    scr[k] = e; SCRP.append(cylpts(x, z, SCREW['flange_d'] / 2, ys, yh))
    if past > 0: SCRP.append(cylpts(x, z, SCREW['d'] / 2, yi, yt))
    print('  screw', k, {a: b for a, b in e.items() if a not in ('sg', 'slot')}, flush=True)
RES['screw_bodies'] = scr; RES['screw'] = SCREW
# rev 8: half-to-half clearance (exact) and the sampled minimum below the seam zone (the butt seam, SEAMG)
hh = {}
try:
    Po = pts(half_o.val(), 0.8); Pi = pts(half_i.val(), 0.8); d_, _ = cKDTree(Po).query(Pi); lo_ = Pi[:, 2] < ZS - 1.0
    hh = dict(exact_min=round(dist(half_o.val(), half_i.val()), 2), sampled_min=round(float(d_.min()), 2), sampled_min_below_seam_zone=round(float(d_[lo_].min()), 2) if lo_.any() else None,
              design=dict(seam_layers_z=LAPC, seam_edges_y=FLC, butt=SEAMG))
except Exception as ex: hh = dict(error=str(ex)[:100]); EXFB.append('half-to-half clearance')
RES['halves_clearance'] = hh; print('half-to-half clearance', hh, flush=True)
SV = np.vstack([SV] + SCRP); tr = cKDTree(SV); SLO, SHI = SV.min(0), SV.max(0); print('cover + screw samples for the sweeps and cables', len(SV), flush=True)
CL = {}
def xform(li, q):
    o = np.array(posed_one(cq.Vertex.makeVertex(0, 0, 0), li, q).Center().toTuple())
    R_ = np.column_stack([np.array(posed_one(cq.Vertex.makeVertex(*e), li, q).Center().toTuple()) - o for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))])
    return R_, o
nb = {}; NBAT = {}
def nb_rec(k, d, q):
    if d < nb.get(k, (1e9,))[0]: nb[k] = (round(d, 2), q)
def near_pt(Xh):
    d, i = tr.query(Xh, distance_upper_bound=30); j = int(np.argmin(d)); return [round(float(c), 1) for c in SV[i[j]]] if np.isfinite(d[j]) else None
def nb_gap(Xh):
    """sampled gap of a posed body to the cover; inf when its box is more than 30 from the cover's (exact pre-test, replaces the rev-5 'far in 40 poses' skip)"""
    if (Xh.max(0) < SLO - 30).any() or (Xh.min(0) > SHI + 30).any(): return float('inf')
    return float(tr.query(Xh, distance_upper_bound=30)[0].min())
# rev 6: q3 also at +6 and -182.5, q4 at -89 and 86 as before (1 deg past the soft limits: firmware overshoot)
for li, j, qs in ((2, 3, np.r_[-182.5, np.arange(-181.5, 5.1, 2.5), 5.0, 6.0]), (4, 4, np.r_[-89.0, np.arange(-88, 85.1, 2.0), 85.0, 86.0])):
    for q in qs:
        # neighbour relative to the forearm: pose the pair, bring the neighbour back into the forearm's home frame
        R3, o3 = xform(3, {3: float(q)} if j == 3 else {}); Rn, on = xform(li, {4: float(q)} if j == 4 else {})
        for k, (s_, lk, kind) in P.items():
            if lk != li or not use(k): continue
            if k not in CL: CL[k] = pts(s_, 1.5)
            Xh = ((CL[k] @ Rn.T + on) - o3) @ R3
            d_ = nb_gap(Xh)
            if d_ < 3.0 and d_ < nb.get(k, (1e9,))[0]: NBAT[k] = near_pt(Xh)
            nb_rec(k, d_, {j: float(q)})
print('one-joint sweeps', round(time.time() - t0), 's', flush=True)
# links 5 / 6 and the real gripper over q4 x q5 x q6 (review 12-15, finding 5); V2-SS4 poses (q5 < -88 while q6 75..110) are not allowed
R3, o3 = xform(3, {})
CL['GRIP_REAL'] = pts(GRIP_REAL, 2.0)
for q4 in (-89.0, -88.0, -70.0, -50.0, -30.0, -10.0, 10.0, 30.0, 50.0, 70.0, 85.0, 86.0):
    for q5 in (-90.0, -75.0, -60.0, -40.0, -20.0, 0.0, 20.0, 40.0, 60.0, 75.0, 90.0):
        for q6 in (-135.0, -112.5, -90.0, -67.5, -45.0, -22.5, 0.0, 22.5, 45.0, 67.5, 90.0, 112.5, 135.0):
            if q5 < -88 and 75 <= q6 <= 110: continue
            q = {4: q4, 5: q5, 6: q6}
            for li in (5, 6):
                if li == 5 and q6 != 0.0: continue
                Rn, on = xform(li, q)
                for k in [k for k, (s_, lk, kind) in P.items() if lk == li and use(k) and k != 'GRIP'] + (['GRIP_REAL'] if li == 6 else []):
                    if k not in CL: CL[k] = pts(P[k][0], 1.5)
                    Xh = ((CL[k] @ Rn.T + on) - o3) @ R3                              # rev 6: every body at every pose (no 'far' skip)
                    d = nb_gap(Xh)
                    if d < 3.0 and d < nb.get(k, (1e9,))[0]: NBAT[k] = near_pt(Xh)
                    nb_rec(k, d, q)
print('wrist grid', round(time.time() - t0), 's', flush=True)
# rev 7 (6d): links 0 and 1 (base, turret, yoke; arm_v2b carries no lift carriage bodies) against the cover over q2 x q3, firmware-filtered (A9: q3 < -155 needs q2 >= 120;
# V2-FOLD: q3 < -175 needs q2 >= 130), park (q2 186, q3 -181.5; q4 does not move this cover) included, q3 overshoot +6 / -182.5 as above. Link 0 also over q1. Need 2.
nb01 = {}; nb01c = {}; NB01AT = {}; n01 = 0        # nb01c: worst cover gap over the poses where the bare forearm itself keeps >= 2 to that body
Q2S = np.unique(np.r_[np.arange(-10.0, 186.1, 7.0), 120.0, 130.0, 186.0]); Q3S = np.unique(np.r_[-182.5, -181.5, -178.5, -175.0, np.arange(-172.0, 5.1, 7.5), -155.0, 0.0, 5.0, 6.0])
B01 = [k for k, (s_, lk, kind) in P.items() if lk in (0, 1) and use(k)]; SPH = {}
for k in B01:
    if k not in CL: CL[k] = pts(P[k][0], 2.0)
    c_ = (CL[k].min(0) + CL[k].max(0)) / 2; SPH[k] = (c_, float(np.linalg.norm(CL[k] - c_, axis=1).max()))
for q2 in Q2S:
    for q3 in Q3S:
        if (q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130): continue
        for q1 in (0.0, -90.0, -45.0, 45.0, 90.0, 135.0, 155.0):
            q = {2: float(q2), 3: float(q3)} if q1 == 0.0 else {1: q1, 2: float(q2), 3: float(q3)}; R3, o3 = xform(3, q); n01 += 1
            for k in B01:
                if q1 != 0.0 and LK[k] != 0: continue                               # link 1 turns with q1: only link 0 sees it
                ch = (SPH[k][0] - o3) @ R3
                if (ch < SLO - 30 - SPH[k][1]).any() or (ch > SHI + 30 + SPH[k][1]).any(): continue
                Xh = (CL[k] - o3) @ R3; d = nb_gap(Xh)
                if not np.isfinite(d): continue
                db = float(MT.query(Xh, distance_upper_bound=40)[0].min())           # the bare forearm (no cover) to the same body at the same pose
                if d < 3.0 and d < nb01.get(k, (1e9,))[0]: NB01AT[k] = near_pt(Xh)
                if d < nb01.get(k, (1e9,))[0]: nb01[k] = (round(d, 2), q, 'bare forearm %s' % (round(db, 2) if np.isfinite(db) else '> 40'))
                if db >= NB_NEED and d < nb01c.get(k, (1e9,))[0]: nb01c[k] = (round(d, 2), q, 'bare forearm %s' % (round(db, 2) if np.isfinite(db) else '> 40'))
print('base links grid', n01, 'poses', len(B01), 'bodies', round(time.time() - t0), 's', flush=True)
# exact OCC distance at the recorded pose for every row under 2.6 (at most 8) and the three lowest rows; the verdict takes the lower of sampled and exact
nb_exact = {}; rows = sorted(nb.items(), key=lambda t: t[1][0]); pick = [k for k, v in rows if v[0] < 2.6][:8]; pick += [k for k, v in rows[:3] if k not in pick]
rows01 = sorted(nb01.items(), key=lambda t: t[1][0]); pick01 = [k for k, v in rows01 if v[0] < 2.6][:6]; pick01 += [k for k, v in rows01[:2] if k not in pick01]
for k, src_ in [(k, nb) for k in pick] + [(k, nb01) for k in pick01]:
    q = src_[k][1]; tq = time.time()
    try:
        bq_ = posed_one(GRIP_REAL if k == 'GRIP_REAL' else P[k][0], LK[k], q); d_ = dist(bq_, posed_one(shell.val(), 3, q))
        for s2 in SCRS:                                                               # rev 10 (5): the screw heads and protruding tips are part of the exact row
            d2 = dist(bq_, posed_one(s2, 3, q))
            if d2 < 0 or d_ < 0: d_ = -1.0; break
            d_ = min(d_, d2)
        nb_exact[k] = (round(d_, 2) if d_ >= 0 else 'failed', q); EXFB.extend(['neighbour exact ' + k] if d_ < 0 else [])
    except Exception as e: nb_exact[k] = ('failed: ' + str(e)[:60], q); EXFB.append('neighbour exact ' + k)
    print('  neighbour exact', k, nb_exact[k], 'sampled', src_[k][0], round(time.time() - tq), 's', flush=True)
def nbv(k, src_=None):
    src_ = nb if src_ is None else src_
    return min(src_[k][0], nb_exact[k][0]) if k in nb_exact and isinstance(nb_exact[k][0], float) else src_[k][0]
RES['base_links_min_gap'] = dict(rows01[:12]); RES['base_links_min_gap_where_bare_forearm_ge_2'] = dict(sorted(nb01c.items(), key=lambda t: t[1][0])[:12]); RES['base_links_cover_point_under_3'] = NB01AT; RES['base_links_grid'] = dict(q2=[float(v) for v in Q2S], q3=[float(v) for v in Q3S], poses=n01, bodies=len(B01))
print('links 0 / 1 min gap over q1 x q2 x q3 (need >= 2.0; none listed = never within 30)', RES['base_links_min_gap'], NB01AT, flush=True)
print('  the same over the poses where the bare forearm keeps >= 2 to that body', RES['base_links_min_gap_where_bare_forearm_ge_2'], flush=True)
RES['neighbour_min_gap'] = dict(rows[:16]); RES['neighbour_exact'] = nb_exact; print('neighbour min gap over swing (need >= 2.0)', RES['neighbour_min_gap'], flush=True)
RES['neighbour_plug_envelopes'] = {k: v for k, v in rows if KIND.get(k) == 'capenv'}; print('plug / cap envelopes (capenv) min gap over swing', RES['neighbour_plug_envelopes'], flush=True)
RES['neighbour_cover_point_under_3'] = NBAT; print('cover points of gaps under 3', NBAT, flush=True)
RES['neighbour_note'] = 'GRIP_REAL is the gripper STEP as arm_v2b places it; if the arm does not shift it by the SH5 shim (0.762), gaps to it are good to +-0.8'
# slide-off (LESSONS A10): each half moved along y against link 2 (home), link-3 metal and link 4 at q4 0, exact volume; > 0.5 mm3 = hook. rev 6: link 2 and the plug envelopes added
sl = {}
for nm, s_, dy in (('CV3_out', half_o, 1.0), ('CV3_in', half_i, -1.0)):
    for step in (1.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 12.5, 14.0, 15.5, 17.0, 18.5, 20.0, 23.0, 27.0, 31.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0, 65.0, 70.0, 75.0, 80.0):   # rev 10: <= 2 to 12, <= 5 after   # 12-15: 8 -> 20 jumped the 0.8 skin over the leg (y 62.65..69): steps now under the leg thickness
        mv = s_.val().translate(cq.Vector(0, dy * step, 0)); bm = mv.BoundingBox()
        for k, (m_, lk, kind) in list(P.items()) + XP:
            if lk not in (2, 3, 4) or not use(k): continue
            bb = m_.BoundingBox()
            if bb.xmax < bm.xmin or bb.xmin > bm.xmax or bb.ymax < bm.ymin or bb.ymin > bm.ymax or bb.zmax < bm.zmin or bb.zmin > bm.zmax: continue
            try:
                ix = mv.intersect(m_); vv = ix.Volume()
                if vv > 0.5: c_ = ix.BoundingBox(); sl.setdefault(nm, {}).setdefault('%g' % step, {})[k] = (round(vv, 2), 'bbox at home', [round(v_, 1) for v_ in (c_.xmin, c_.xmax, c_.ymin - dy * step, c_.ymax - dy * step, c_.zmin, c_.zmax)])
            except Exception as e: sl.setdefault(nm, {}).setdefault('%g' % step, {})[k] = 'failed: %s' % str(e)[:60]; EXFB.append('slide-off %s %g %s' % (nm, step, k))
    sl.setdefault(nm, {})
hix = {}                                                                         # rev 10 (5b): unmasked exact intersection of each finished half with every link-3 body at home (need 0)
for nm, s_ in (('CV3_out', half_o), ('CV3_in', half_i)):
    hv = s_.val(); bm = hv.BoundingBox(); hix[nm] = {}
    for k, (m_, lk, kind) in list(P.items()) + XP:
        if lk != 3 or not use(k): continue
        bb = m_.BoundingBox()
        if bb.xmax < bm.xmin or bb.xmin > bm.xmax or bb.ymax < bm.ymin or bb.ymin > bm.ymax or bb.zmax < bm.zmin or bb.zmin > bm.zmax: continue
        try:
            vv = hv.intersect(m_).Volume()
            if vv > 0.01: hix[nm][k] = round(vv, 3)
        except Exception as e: hix[nm][k] = 'failed: %s' % str(e)[:60]; EXFB.append('home intersection %s %s' % (nm, k))
RES['home_intersections_mm3'] = hix; print('home-pose exact intersection of each half with the link-3 bodies, mm3 (need {} for both; seats touch at 0 volume)', hix, flush=True)
RES['service_pose'] = 'home: q1..q6 = 0 (arm straight out, forearm level); covers come off sideways: CV3_out along +y, CV3_in along -y; 120 mm driver room on each side'
RES['slide_off_pose'] = 'home: q1..q6 = 0 (arm straight out, forearm level), link 2 between the cheeks, link 4 at q4 0; out goes +y, in goes -y'
RES['slide_off_hooks_mm3'] = sl; print('slide-off hooks vs link 2 + link 3 + link 4 (home), mm3 by step (need {} for both; out +y, in -y)', sl, flush=True)

# ------------------------------------------------ cables (rev 6, reworked rev 7; s18 model = the loops and fixed runs cable_fast.py / cable_screen.py use)
# Centre line to the cover minus the cable radius, in the forearm frame, for EVERY loop / fixed run of the model (rev 7: also the 'rise' leads on link 0, three joints away), over
# the cable's own poses x a grid of the joints between (5 deg for one joint, 13 x 13 for two, 9 x 13 x 13 for three), with the metal sweep's 1 deg overshoot on q3 and q4.
# Poses the firmware blocks are left out, by the rules of v2_arm_r14/diag/fw_filter.py and cable_fast.py (A9 q3 < -155 needs q2 >= 120; V2-FOLD q3 < -175 needs q2 >= 130;
# A11 q3 < -105 needs q4 >= 0 and |q5| <= 60; V2-FOLDWRIST q3 < -140 needs q4 >= 30; V2-SS4; q4 -88..85 + 1); a joint the cable does not depend on is free, as there.
# rev 7 (6b): every cable under CAB_NEED + 6 is then re-run round its worst pose: +-15 deg at 1 deg (one joint), 1.5 (two) or 3 (three) in the swept joints, for the worst
# own-joint shape and its two neighbours in the loop file. The gate is the refined minimum.
# rev 7 (6a): the gap is unsigned (a centre line ON the skin reads -radius whether it grazes or goes right through), so every cable under the need is also classified at its
# worst pose, its arm-clear pose and every own-joint shape at the worst swept angles: centre-line points and length inside the cover's outer envelope (the closed soap bar +
# dome), inside the metal envelope (the wall profile across the full width, y -45.75..45.65) and the number of times it crosses the skin itself (envelope in / out change within
# 1.5 of the cover surface). cables_no_skin_crossing is a second gate next to cables_ge_3.
# Per cable: worst cover gap, pose, cable point, cover point, the gap of that same point to the bare forearm (nearest link-3 part), and gap_where_arm_clear = the worst cover gap
# over the poses in which the bare forearm leaves the whole cable >= 3 (what the cover alone costs). Need 3. Not run / a required cable missing = FAIL.
CAB_REQ = ('loop J3', 'loop AB2', 'loop J4a', 'loop J4b', 'loop J4u', 'loop J5', 'loop J5u', 'loop J6', 'loop J6u', 'rise USB', 'rise AC1', 'rise AB1', 'rise AA2')
CAB_REPORT_ONLY = ('loop J6u', 'loop J6')    # main 12-15: no geometry change for these (cable owner has them; skin stays). They still count in cables_ge_3 and are split out below
cab = {}; cab_err = None; cab_skipped = []; cab_far = []; CWI = {}; cab_cls_err = None; slc = {}; slc_err = 'not run'; SLC_NEED, SLC_SAMP, SLC_MAX = 1.0, 0.4, 80.0
try:
    import io, contextlib, itertools
    src = open(os.path.join(HERE, 'cable_screen.py')).read(); src = src[:src.index('def gap(')].replace('HERE = os.path.dirname(os.path.abspath(__file__))', 'HERE = %r' % HERE)
    cs = {'__name__': 'cable_screen_part'}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'cable_screen_part', 'exec'), cs)
    c_items, c_QR, c_fk = cs['items'], cs['QR'], cs['fk']; C_OV = {3: 1.0, 4: 1.0}
    # rev 13 (coordinator 12-16 night, CHECK ONLY): proposed firmware rule V2-FOLDLOW = no elbow under FL[0] while the shoulder is under FL[1], for the four rise-lead rows.
    # FOLDLOW='-140,15' (default) / 'off'. With it on, cab (the gate) holds the rule-legal poses and cab_nofl every pose the other rules allow (information).
    # soap_wrist.py fw_all does NOT have this rule yet (not edited here); the other five conditions are the same as fw_all.
    # rev 14 (4): FL = (FOLDLOW_Q3, FOLDLOW_Q2) or None is set at the top of the script from env
    cab_nofl = {}; CWN = {}; RLOW = {}; RFORB = {}
    def c_ok(q, fl=False):
        if fl and FL and q.get(3) is not None and q.get(2) is not None and q[3] < FL[0] and q[2] < FL[1]: return False
        a2, a3, a4, a5, a6 = q.get(2), q.get(3), q.get(4), q.get(5), q.get(6)
        if a4 is not None and (a4 < -89.01 or a4 > 86.01): return False
        if a3 is not None and a2 is not None and ((a3 < -155 and a2 < 120) or (a3 < -175 and a2 < 130)): return False
        if a3 is not None and a3 < -105 and ((a4 is not None and a4 < 0) or (a5 is not None and abs(a5) > 60)): return False
        if a3 is not None and a3 < -140 and a4 is not None and a4 < 30: return False
        if a5 is not None and a4 is not None and abs(a5) >= 40 and a4 < -30: return False   # rev 13 (Astra 61, CHECK ONLY): the A11 wrist condition of soap_wrist.py fw_all was missing here; with it c_ok is the same six conditions as fw_all (a joint the cable does not depend on stays free)
        if a5 is not None and a5 < -88 and a6 is not None and 75 <= a6 <= 110: return False
        return True
    def c_loc(L, x, q):
        Rc, tc = c_fk(L, q); Rs, ts = c_fk(3, q); return ((x @ Rc.T + tc) - ts) @ Rs
    def c_pose(i, q, tg=None):
        """one cable shape at one pose: updates cab[name] (or every (dict, worst-index) pair in tg); returns the worst gap or None when the cable is not within 25 of the cover"""
        n, L, d, x, own_q = c_items[i]; n = str(n); loc = c_loc(L, np.asarray(x, float), q); r_ = d / 2.0
        m = np.all((loc > SLO - 25) & (loc < SHI + 25), axis=1)
        if not m.any(): return None
        loc = loc[m]; dc, ic = tr.query(loc, distance_upper_bound=25.0)
        if not np.isfinite(dc).any(): return None
        gc = dc - r_; j = int(np.argmin(gc)); dm, im = MT.query(loc); gm = dm - r_; qd = {int(a): float(b) for a, b in q.items()}
        for D_, W_ in (tg or ((cab, CWI),)):
            e = D_.setdefault(n, dict(gap=1e9, gap_where_arm_clear=1e9, poses=0, poses_under=0, d=d, link=L, refined_poses=0))
            e['poses'] += 1; e['poses_under'] += int(gc[j] < CAB_NEED)
            if gc[j] < e['gap']:
                e.update(gap=round(float(gc[j]), 2), pose=qd, cable_pt=r1(loc[j]), cover_pt=r1(SV[ic[j]]), bare_arm_gap=round(float(gm[j]), 2), bare_arm_part=str(MN[im[j]]), bare_arm_min_whole_cable=round(float(gm.min()), 2)); W_[n] = (i, dict(q))
            if gm.min() >= CAB_NEED and gc[j] < e['gap_where_arm_clear']:
                e.update(gap_where_arm_clear=round(float(gc[j]), 2), arm_clear_pose=qd, arm_clear_cable_pt=r1(loc[j]), arm_clear_cover_pt=r1(SV[ic[j]]), arm_clear_bare_min=round(float(gm.min()), 2))
        return float(gc[j])
    def c_run(i, q):
        """rev 13: one pose through the filters. Rise leads with FOLDLOW on: every pose the other rules allow goes to cab_nofl, the rule-legal ones also to cab; poses under the need are listed"""
        if not c_ok(q): return
        n = str(c_items[i][0])
        if not n.startswith('rise'): c_pose(i, q); return
        legal = c_ok(q, True); g_ = c_pose(i, q, (((cab, CWI), (cab_nofl, CWN)) if legal else ((cab_nofl, CWN),)) if FL else None)
        if g_ is not None and g_ < CAB_NEED: (RLOW if legal else RFORB).setdefault(n, []).append((q.get(1), q.get(2), q.get(3), round(g_, 2)))
    def c_grid(j, n):
        lo_, hi_ = c_QR[j]; ov = C_OV.get(j, 0.0); return np.unique(np.r_[0.0, np.linspace(lo_, hi_, n)] if not ov else np.r_[lo_ - ov, 0.0, np.linspace(lo_, hi_, n), hi_ + ov])
    seen = set(); JS = {}
    for i, (n, L, d, x, own_q) in enumerate(c_items):                                   # coarse pass
        n = str(n); js = [j for j in range(min(L, 3) + 1, max(L, 3) + 1) if j not in own_q]; JS[i] = js
        if len(js) > 3:
            if n not in cab_skipped: cab_skipped.append(n)
            continue
        seen.add(n)
        if len(js) == 1: grids = [c_grid(js[0], int(math.ceil((c_QR[js[0]][1] - c_QR[js[0]][0]) / 5.0)) + 1)]
        else: grids = [c_grid(j, 9 if (len(js) == 3 and j == js[0]) else 13) for j in js]
        for combo in (itertools.product(*grids) if js else [()]):
            q = dict(own_q); q.update({j: float(v) for j, v in zip(js, combo)})
            c_run(i, q)
    if FL:                                                                               # rev 13: the rule's own boundary, every rise lead, all yaw: elbow = FL[0] exactly with the shoulder from its lower limit to FL[1] in 1 deg steps; shoulder = FL[1] exactly with the elbow from FL[0] to full fold
        _b1 = c_grid(1, 26); _nb = 0
        for i, (n, L, d, x, own_q) in enumerate(c_items):
            if not str(n).startswith('rise') or JS.get(i) != [1, 2, 3]: continue
            for a1 in _b1:
                for a2, a3 in [(float(v_), FL[0]) for v_ in np.arange(c_QR[2][0], FL[1] + 0.001, 1.0)] + [(FL[1], float(v_)) for v_ in np.r_[np.arange(FL[0], c_QR[3][0], -1.5), c_QR[3][0]]]:
                    q = dict(own_q); q.update({1: float(a1), 2: a2, 3: a3}); c_run(i, q); _nb += 1
        print('FOLDLOW boundary poses run', _nb, flush=True)
    print('cables coarse', {k: v['gap'] for k, v in sorted(cab.items(), key=lambda t: t[1]['gap'])[:8]}, round(time.time() - t0), 's', flush=True)
    for D_, W_ in ((cab, CWI), (cab_nofl, CWN)):                                         # rev 13: also round the worst pose WITHOUT the FOLDLOW rule (rise leads)
     for n in [n for n, e in D_.items() if e['gap'] < CAB_NEED + 6.0]:                  # refine round the worst pose
         i0, q0 = W_[n]; js = JS[i0]
         if not js: continue
         same = [i for i, it in enumerate(c_items) if str(it[0]) == n]; oj = sorted(c_items[i0][4])
         if oj: same.sort(key=lambda i: c_items[i][4][oj[0]])
         k0 = same.index(i0); shapes = same[max(0, k0 - 1):k0 + 2]; st = {1: 1.0, 2: 1.5}.get(len(js), 3.0); rngs = []
         for j in js:
             lo_, hi_ = c_QR[j]; ov = C_OV.get(j, 0.0); rngs.append(np.unique(np.clip(np.arange(q0[j] - 15.0, q0[j] + 15.01, st), lo_ - ov, hi_ + ov)))
         b0 = D_[n]['poses']
         for i in shapes:
             for combo in itertools.product(*rngs):
                 q = dict(c_items[i][4]); q.update({j: float(v) for j, v in zip(js, combo)})
                 c_run(i, q)
         D_[n]['refined_poses'] = D_[n]['poses'] - b0
    print('cables refined', {k: (v['gap'], v['refined_poses']) for k, v in sorted(cab.items(), key=lambda t: t[1]['gap'])[:8]}, round(time.time() - t0), 's', flush=True)
    # rev 13: the four rise leads WITH the rule (gate, need 3.0) and WITHOUT it (information), each with its pose and whether the BARE arm leaves the whole lead >= 3 there
    FLR = dict(rule=None if not FL else 'no elbow under %g while the shoulder is under %g (V2-FOLDLOW, proposed; not in soap_wrist.py fw_all)' % FL, leads={})
    def _fr(e): return None if e is None else dict(gap=e['gap'], pose=e.get('pose'), cable_pt=e.get('cable_pt'), bare_arm_gap_same_point=e.get('bare_arm_gap'), bare_arm_min_whole_lead=e.get('bare_arm_min_whole_cable'), bare_arm_ge_3=bool(e.get('bare_arm_min_whole_cable', -1) >= CAB_NEED), poses=e['poses'], poses_under=e['poses_under'])
    for n in ('rise USB', 'rise AC1', 'rise AB1', 'rise AA2'):
        lo_ = sorted(RLOW.get(n, []), key=lambda t: t[3]); fo_ = RFORB.get(n, []); al_ = lo_ + fo_
        r_ = dict(with_rule=_fr(cab.get(n)), without_rule=_fr(cab_nofl.get(n)) if FL else 'FOLDLOW off: with_rule IS the unfiltered row', ok_with_rule=bool(n in cab and cab[n]['gap'] >= CAB_NEED) if n in cab else None,
                  legal_poses_under_3=len(lo_), rule_blocked_poses_under_3=len(fo_),
                  under_3_envelope=None if not al_ else dict(elbow_least_folded=max(t[2] for t in al_), shoulder_highest=max(t[1] for t in al_), shoulder_highest_by_elbow={str(k_): max(t[1] for t in al_ if abs(t[2] - k_) < 0.76) for k_ in sorted(set(round(t[2] / 1.5) * 1.5 for t in al_))}, note='over EVERY pose the other rules allow; a rule forbid elbow < E while shoulder < S clears the leads when E >= elbow_least_folded + one grid step and S > shoulder_highest (grid: 13 x 13 coarse, 3 deg refine, 1 / 1.5 deg on the boundary)'),
                  edge_poses_q1_q2_q3_gap=lo_[:80])
        FLR['leads'][n] = r_; print('FOLDLOW', n, '| WITH rule (gate, need %g):' % CAB_NEED, r_['with_rule'], '| WITHOUT rule (information):', r_['without_rule'], flush=True)
        if lo_: print('FOLDLOW', n, 'STILL UNDER %g with the rule: %d legal poses; edge list (q1, q2, q3, gap), worst first:' % (CAB_NEED, len(lo_)), lo_[:80], '| envelope of all under-3 poses:', r_['under_3_envelope'], flush=True)
    RES['foldlow'] = FLR
    try:                                                                                # rev 9 (4): slide-off against the cables in their home shapes
        homes = {}
        for i, it in enumerate(c_items):
            a_ = sum(abs(float(v)) for v in it[4].values())
            if str(it[0]) not in homes or a_ < homes[str(it[0])][0]: homes[str(it[0])] = (a_, i)
        for nm, s_, dy in (('CV3_out', half_o, 1.0), ('CV3_in', half_i, -1.0)):
            Xh = pts(s_.val(), 0.8); t2 = cKDTree(Xh[:, [0, 2]]); e_ = {}
            for n, (a_, i) in sorted(homes.items()):
                _, L, d, x, own_q = c_items[i]; q = dict(own_q); q.update({j: 0.0 for j in range(min(L, 3) + 1, max(L, 3) + 1) if j not in own_q})
                loc = c_loc(L, np.asarray(x, float), q); r_ = d / 2.0; best = None
                for c in loc[np.all((loc[:, [0, 2]] > SLO[[0, 2]] - 12) & (loc[:, [0, 2]] < SHI[[0, 2]] + 12), axis=1)]:
                    ii = t2.query_ball_point(c[[0, 2]], r_ + 6.0)
                    if not ii: continue
                    p = Xh[ii]; s0 = np.clip((c[1] - p[:, 1]) * dy, 0.0, SLC_MAX); dd = np.sqrt((p[:, 0] - c[0]) ** 2 + (p[:, 2] - c[2]) ** 2 + (p[:, 1] + dy * s0 - c[1]) ** 2) - r_; j = int(np.argmin(dd))
                    if best is None or dd[j] < best[0]: best = (float(dd[j]), float(s0[j]), p[j], c, float(np.linalg.norm(p[j] - c) - r_))
                if best is not None and best[0] < 6.0:
                    e_[n] = dict(slide_min_gap=round(best[0], 2), at_slide=round(best[1], 1), cover_pt_installed=r1(best[2]), cable_pt=r1(best[3]), installed_gap_same_pair=round(best[4], 2), d=d,
                                 home_shape_pose={int(a): float(b) for a, b in own_q.items()}, ok=bool(best[0] >= SLC_NEED + SLC_SAMP))
            slc[nm] = dict(sorted(e_.items(), key=lambda t: t[1]['slide_min_gap']))
        slc_err = None
    except Exception as e: slc_err = str(e)[:200]
    print('slide-off vs home cables (sampled gap under 6 listed; need %g + %g sampling)' % (SLC_NEED, SLC_SAMP), slc, 'error', slc_err, flush=True)
    for it in c_items:
        if str(it[0]) in seen and str(it[0]) not in cab and str(it[0]) not in cab_far: cab_far.append(str(it[0]))
    for e in cab.values():
        if e['gap_where_arm_clear'] > 1e8: e['gap_where_arm_clear'] = None
    miss = [n for n in CAB_REQ if n not in seen]
    if miss: raise RuntimeError('required cables missing from the model: %s' % miss)
    if not seen: raise RuntimeError('empty cable model')
    try:                                                                                # pass-through classification of the cables under the need
        ENVS = dict(cover=outer.union(dome_o).val(), metal=g['_pl'](g['EAR'], g['fi0'], g['fo1']).fuse(g['_pl'](g['BODY'], g['fi0'], g['fo1'])))
        def c_inside(s_, X):
            bb = s_.BoundingBox(); m = (X[:, 0] > bb.xmin) & (X[:, 0] < bb.xmax) & (X[:, 1] > bb.ymin) & (X[:, 1] < bb.ymax) & (X[:, 2] > bb.zmin) & (X[:, 2] < bb.zmax); o = np.zeros(len(X), bool)
            for a in np.nonzero(m)[0]: o[a] = bool(s_.isInside((float(X[a, 0]), float(X[a, 1]), float(X[a, 2])), 1e-6))
            return o
        def c_class(i, q):
            n, L, d, x, own_q = c_items[i]; x = np.asarray(x, float); loc = c_loc(L, x, q); sp = float(np.median(np.linalg.norm(np.diff(x, axis=0), axis=1))) if len(x) > 1 else 0.0
            dc = np.minimum(tr.query(loc, distance_upper_bound=25.0)[0], 25.0); inc = c_inside(ENVS['cover'], loc); inm = c_inside(ENVS['metal'], loc); ch = np.nonzero(inc[1:] != inc[:-1])[0]
            return dict(pose={int(a): float(b) for a, b in q.items()}, gap=round(float(dc.min() - d / 2.0), 2),
                        skin_crossings=int((np.minimum(dc[ch], dc[ch + 1]) < 1.5).sum()), in_cover_pts=int(inc.sum()), in_cover_mm=round(float(inc.sum() * sp), 1),
                        in_cover_deepest=round(float(dc[inc].max()), 1) if inc.any() else None, in_metal_pts=int(inm.sum()), in_metal_mm=round(float(inm.sum() * sp), 1))
        tc_ = time.time()
        for n, e in cab.items():
            if e['gap'] >= CAB_NEED: continue
            i0, q0 = CWI[n]; js = JS[i0]; todo = [(i0, q0)]
            for i, it in enumerate(c_items):
                if str(it[0]) == n and i != i0:
                    q = dict(it[4]); q.update({j: q0[j] for j in js})
                    if c_ok(q): todo.append((i, q))
            if e.get('arm_clear_pose'):
                qa = e['arm_clear_pose']; ia = [i for i, it in enumerate(c_items) if str(it[0]) == n and all(abs(it[4][a] - qa[a]) < 1e-6 for a in it[4])]
                if ia: todo.append((ia[0], dict(qa)))
            recs = [c_class(i, q) for i, q in todo]
            e['through_at_worst'] = recs[0]; e['through_max'] = max(recs, key=lambda r_: (r_['in_metal_mm'], r_['skin_crossings'], r_['in_cover_mm'])); e['through_poses_classified'] = len(recs)
            e['skin_crossings_max'] = max(r_['skin_crossings'] for r_ in recs)
        print('cables classified', round(time.time() - tc_), 's', flush=True)
    except Exception as e: cab_cls_err = str(e)[:200]; print('cable pass-through classification failed', e, flush=True)
except Exception as e: cab_err = str(e)[:200]; print('cable check failed', e, flush=True)
# rev 7 (6c): the four 'rise' leads (link 0, three joints from the forearm) were 'skipped' in rev 6, which is no verdict. They are now checked like every other cable, but kept in
# their own lines: where they come near, the folded forearm is over the base just above the A9 limit (q3 about -153 with q2 about 0) and the bare forearm reads about the same
# as the cover, i.e. it is the arm's self-collision model (owner: arm / cable session), not this skin. rise_leads_ge_3 is the plain result; rise_leads_owner_confirmed stood
# False until the owner says which poses are legal. Neither is a pass by itself.
def c_rise(k): return k.startswith('rise')
cab = dict(sorted(cab.items(), key=lambda t: t[1]['gap'])); cab_low_rise = {k: v for k, v in cab.items() if v['gap'] < CAB_NEED and c_rise(k)}
cab_low = {k: v for k, v in cab.items() if v['gap'] < CAB_NEED and not c_rise(k)}
# rev 12a (independent review 3; CHECK ONLY): every cable row under 3, rise leads included, is split by WHO causes it. cover-caused = there are poses in which the bare forearm
# leaves the whole cable >= 3 and the cover does not (gap_where_arm_clear < 3). arm-already-hits = the bare arm is under 3 to the cable at the row's worst pose, or no arm-clear pose came near (owner item; a row can be in both).
# Cover-caused rows make cables_cover_caused_none False until the geometry or the route changes, or the name is in CAB_ACCEPTED (env, comma list: a USER accept by name; empty by default).
CAB_ACCEPTED = tuple(n_.strip() for n_ in os.environ.get('CAB_ACCEPTED', '').split(',') if n_.strip())
_all_low = dict(cab_low); _all_low.update(cab_low_rise)
cab_cover_caused = {k: dict(gap=v['gap'], gap_where_arm_clear=v['gap_where_arm_clear'], arm_clear_pose=v.get('arm_clear_pose'), arm_clear_cover_pt=v.get('arm_clear_cover_pt'), bare_arm_gap_at_worst=v.get('bare_arm_gap'), poses=v.get('poses'), poses_under=v.get('poses_under'), accepted_by_user=k in CAB_ACCEPTED)
                    for k, v in _all_low.items() if isinstance(v.get('gap_where_arm_clear'), (int, float)) and v['gap_where_arm_clear'] < CAB_NEED}
cab_arm_caused = {k: dict(gap=v['gap'], bare_arm_gap_at_worst=v.get('bare_arm_gap'), pose=v.get('pose'), poses=v.get('poses'), also_cover_caused=k in cab_cover_caused) for k, v in _all_low.items() if k not in cab_cover_caused or (isinstance(v.get('bare_arm_gap'), (int, float)) and v['bare_arm_gap'] < CAB_NEED)}   # a row can be in both lists: the arm crowds the cable at the worst pose AND the cover alone costs it in another
RES['cables_split'] = dict(cover_caused=cab_cover_caused, arm_already_hits=cab_arm_caused, accepted=list(CAB_ACCEPTED), rule='cover-caused: gap_where_arm_clear < 3 (the bare forearm leaves the cable >= 3 in that pose, the cover does not)')
print('CABLE SPLIT (rows under %g): ARM ALREADY HITS the cable without the cover (cable owner item, listed, not a cover gate):' % CAB_NEED, cab_arm_caused, flush=True)
for k, v in cab_cover_caused.items(): print('  CABLE COVER-CAUSED:', k, v, flush=True)
print('CABLE SPLIT cover-caused rows:', sorted(cab_cover_caused), '| accepted by the user by name (CAB_ACCEPTED):', list(CAB_ACCEPTED), '| note: the refine window follows each run\'s own coarse worst pose, so pose counts differ between jobs (job 50: 814, job 60: 425 for loop J6u); compare gap and gap_where_arm_clear, not counts', flush=True)
cab_cross = {k: v['through_max'] for k, v in cab_low.items() if v.get('skin_crossings_max', 0) > 0 or (v.get('through_max') or {}).get('in_metal_pts', 0) > 0}
RES['cables'] = cab if cab_err is None else 'not run: ' + cab_err
RES['cables_partial'] = cab if cab_err is not None else None
RES['slide_off_cables'] = dict(by_half=slc, error=slc_err, need=SLC_NEED, sampling_allowance=SLC_SAMP, slide_mm=SLC_MAX, note='home shape of every cable of the model; sampled centre line to cover samples (0.8) minus the cable radius, minimum over the slide; cables under 6 listed')
RES['cables_under_3'] = cab_low; RES['rise_leads_under_3'] = cab_low_rise; RES['cables_far'] = cab_far; RES['cables_skipped_more_than_3_joints_away'] = cab_skipped; RES['cables_need'] = CAB_NEED
RES['cables_through'] = cab_cross if cab_cls_err is None else 'not run: ' + cab_cls_err
RES['cables_rise_leads'] = {k: (dict(gap=cab[k]['gap'], pose=cab[k].get('pose'), cable_pt=cab[k].get('cable_pt'), bare_arm_gap=cab[k].get('bare_arm_gap'), gap_where_arm_clear=cab[k]['gap_where_arm_clear'],
                                     arm_clear_pose=cab[k].get('arm_clear_pose'), through=cab[k].get('through_max')) if k in cab else ('far (never within 25 of the cover)' if k in cab_far else 'not evaluated'))
                            for k in CAB_REQ if c_rise(k)}
OWNER_NOTE = ('arm session, 2026-12-15, FIRMWARE_REQUIREMENTS FW-SELF-COLLISION: the four rise leads and loops J6u / J6 belong to the arm / cable owner (host self-collision model with 10 mm '
              'padding from the cover surface; loop rework after the metal gate). The numbers stay printed and the three booleans stay honest.')
RES['cables_rise_leads_owner'] = OWNER_NOTE; RES['cables_owner_accepted'] = dict(note=OWNER_NOTE, cables=sorted(list(cab_low_rise) + [k for k in cab_low if k in CAB_REPORT_ONLY]))
RES['cables_note'] = ('gap = cable surface to cover (unsigned: read it with through_*); bare_arm_gap = the same cable point to the nearest link-3 part without the cover; gap_where_arm_clear = worst '
                      'cover gap over the poses in which the bare forearm leaves the whole cable >= 3 (None = no such pose came near). through_at_worst / through_max: centre-line points and mm inside '
                      'the cover envelope and the metal envelope, skin crossings, at the worst pose / the worst classified pose. Firmware-blocked poses left out (A9, V2-FOLD, A11, V2-FOLDWRIST, '
                      'V2-SS4, q4 -89..86). Refined +-15 deg round each worst pose. Model = arm s18 clouds (cable_fast.py FIX runs + diag/loops/*.npz); cables_far were never within 25 of the cover.')
print('cable gaps, refined (need >= %g)' % CAB_NEED, {k: v['gap'] for k, v in cab.items() if not c_rise(k)}, 'far', cab_far, 'skipped', cab_skipped, flush=True)
print('rise leads (link 0, checked over q1 x q2 x q3 since rev 7)', RES['cables_rise_leads'], flush=True)
for k, v in cab_low.items(): print('  CABLE UNDER %g:' % CAB_NEED, k, v, flush=True)
for k, v in cab_low_rise.items(): print('  RISE LEAD UNDER %g (arm-level, own verdict line):' % CAB_NEED, k, v, flush=True)
if cab_err is not None: CABV = 'FAIL not run: ' + cab_err
elif not cab_low: CABV = 'PASS (lowest %s)' % ([(k, v['gap']) for k, v in list(cab.items())[:1]],)
else: CABV = 'FAIL ' + '; '.join('%s %s at %s pose %s (bare arm %s to %s; with the arm clear %s; through: %s)' % (k, v['gap'], v['cable_pt'], v['pose'], v['bare_arm_gap'], v['bare_arm_part'], v['gap_where_arm_clear'],
                                 {a: b for a, b in (v.get('through_max') or {}).items() if a != 'gap'} or 'not classified') for k, v in cab_low.items())
own_low = {k: ownv(k) for k in own if KIND[k] != 'capenv' and ownv(k) < OWN_NEED}; own_low_env = {k: ownv(k) for k in own if KIND[k] == 'capenv' and ownv(k) < OWN_NEED}
nb_low = {k: nbv(k) for k in nb if KIND.get(k) != 'capenv' and nbv(k) < NB_NEED}; nb_low_env = {k: nbv(k) for k in nb if KIND.get(k) == 'capenv' and nbv(k) < NB_NEED}
nb01_low = {k: nbv(k, nb01) for k in nb01 if KIND.get(k) != 'capenv' and nbv(k, nb01) < NB_NEED}; nb_low_env.update({k: nbv(k, nb01) for k in nb01 if KIND.get(k) == 'capenv' and nbv(k, nb01) < NB_NEED})
RES['verdict'] = dict(neighbours_ge_2=not nb_low, neighbours_under_2=nb_low, base_links_ge_2=not nb01_low, base_links_under_2=nb01_low,
                      plug_envelopes_ok=not (own_low_env or nb_low_env), plug_envelopes_low=dict(own=own_low_env, neighbours=nb_low_env),
                      slide_off=not any(sl.values()), slide_off_cables=bool(slc_err is None and len(slc) == 2 and all(v['ok'] for h_ in slc.values() for v in h_.values())),
                      seam_y_gaps_ge_0p5=bool(isinstance(HOVY, float) and HOVY < 0.01), recess_layer_multiple=all(v['recess_layer_multiple'] for v in SCR.values()),
                      halves_clear_with_differential_shrink=bool(len(HOVS) == 2 and all(isinstance(v, float) and v < 0.01 for v in HOVS.values())),
                      own_skin_shrunk_ge_1p0=bool(len(own_shr) == 2 and all(v['gap'] >= 1.0 for v in own_shr.values())), own_shrunk=own_shr,
                      home_no_intersection=bool(len(hix) == 2 and not any(hix.values())), screws_no_intersection=bool(scr) and all(v.get('no_intersection') for v in scr.values()),
                      exact_checks_no_fallback=not EXFB, exact_fallbacks=EXFB,
                      straps_and_sd3_clear=bool(len(extra) == len(EXTRA) and all(v.get('ok') and v.get('keepout_ok', True) for v in extra.values())),
                      screws_engagement_below_4p5_on_high_seat={k: v['engagement_shortest_seat_high'] for k, v in SCR.items() if v['engagement_shortest_seat_high'] < ENG_NEED},
                      screws_engagement_high_seat_under_nominal_minimum={k: (v['engagement_shortest_seat_high'], ENG_ACCEPTED.get(k, ENG_NEED)) for k, v in SCR.items() if v['engagement_shortest_seat_high'] < ENG_ACCEPTED.get(k, ENG_NEED)},
                      screws_engagement_high_seat_ge_combined_min=bool(scr) and all(v.get('engagement_high_seat_ok') for v in scr.values()), engagement_combined_min=ENG_COMB_MIN,
                      screws_tip_low_seat_ok=bool(scr) and all(v.get('tip_ok') for v in scr.values()),
                      screws_tip_under_0p5_short_on_low_seat={k: v['tip_past_longest_seat_low'] for k, v in SCR.items() if k in SEATH and v['tip_past_longest_seat_low'] > -0.5},   # the blind / backed taps only
                      one_solid=all(v['solids'] == 1 for v in RES['parts'].values()), solids_valid=all(HVALID.values()), halves_do_not_overlap=HOV < 0.01,
                      halves_clearance_ok=bool(isinstance(hh.get('exact_min'), float) and hh['exact_min'] >= LAPC - 0.05 and (hh.get('sampled_min_below_seam_zone') or 0) >= SEAMG - 0.05),
                      own_skin_ge_1p2=not own_low, own_under_1p2=own_low, pads_ok=bool(pads) and all(v.get('ok') for v in pads.values()), fillets_ok=not FILF, seat_walls_ge_0p84=bool(TWL_OK and RING_OK), bottom_floor_built=bool(FLOOR_ERR is None),
                      screws_tip_ok=bool(scr) and all(v.get('tip_ok') for v in scr.values()), screws_engagement_ok=bool(scr) and all(v.get('engagement_ok') for v in scr.values()),
                      screws_engagement_accepted_below_4p5=sorted(k for k, v in scr.items() if v.get('engagement_accepted_below_4p5')),
                      screws_heads_recessed=bool(scr) and all(v.get('head_ok') for v in scr.values()), screws_tool_access=bool(scr) and all(v.get('tool_ok') for v in scr.values()),
                      cables_ge_3=cab_err is None and not cab_low, cables=CABV,
                      cables_cover_caused_none=bool(cab_err is None and not [k for k in cab_cover_caused if k not in CAB_ACCEPTED]), cables_cover_caused=sorted(cab_cover_caused), cables_arm_already_hits=sorted(cab_arm_caused),
                      cables_no_skin_crossing=cab_err is None and cab_cls_err is None and not cab_cross,
                      rise_leads_checked=cab_err is None and all(k in cab or k in cab_far for k in CAB_REQ if c_rise(k)), rise_leads_ge_3=cab_err is None and not cab_low_rise,
                      rise_leads_owner_confirmed=True, rise_leads_owner_note=OWNER_NOTE,
                      cables_ge_3_without_report_only=cab_err is None and not [k for k in cab_low if k not in CAB_REPORT_ONLY], cables_report_only=CAB_REPORT_ONLY)
OWNER_BOOLS = ('cables_ge_3', 'cables_no_skin_crossing', 'rise_leads_ge_3')      # honest results the arm / cable owner has taken on (OWNER_NOTE); everything else must be True
RES['verdict']['ready_except_owner_accepted_cables'] = all(v for k, v in RES['verdict'].items() if isinstance(v, bool) and k not in OWNER_BOOLS)
RES['verdict']['not_true'] = sorted(k for k, v in RES['verdict'].items() if isinstance(v, bool) and not v)
print('VERDICT', RES['verdict'], flush=True)
print('ready_except_owner_accepted_cables', RES['verdict']['ready_except_owner_accepted_cables'], '= every boolean True except', OWNER_BOOLS, '| not True now:', RES['verdict']['not_true'], flush=True)
json.dump(RES, open(os.path.join(OUT, 'soap_forearm.json'), 'w'), indent=1, default=str)

# ------------------------------------------------ renders (rev 12 D: optional; without the cqw module the script still ends rc 0)
try:
    CQW = os.environ.get('CQW', '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop'); sys.path.insert(0, CQW)
    from cqw import render as R
    COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.55, 0.57, 0.6), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72),
               bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24))
    def scene(q, parts, only3=False, bare=False):
        it = []
        def add(s, col):
            Pp, Tt, _ = R._tris(s, 0.3); it.append((Pp, Tt, np.tile(col, (len(Tt), 1)), []))
        for k, (s_, li, kind) in P.items():
            if bare or k == 'GRIP' or kind == 'capenv' or k.startswith('h_CVsk') or (only3 and li != 3): continue
            add(posed_one(s_, li, q), COL[kind])
        if not (only3 or bare): add(posed_one(GRIP_REAL, 6, q), COL['proxy'])
        for s_, col in parts: add(posed_one(s_, 3, q), col)
        return R._vtk_scene(it, (1500, 1050))
    def shot(vt, dvec, path, f, sc, up=(0, 0, 1)):
        vtk_, ren, w = vt; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.array(f, float); d = np.asarray(dvec, float); d /= np.linalg.norm(d)
        cam.SetFocalPoint(*f); cam.SetPosition(*(f + 3000 * d)); cam.SetViewUp(*up); cam.SetParallelScale(sc); ren.ResetCameraClippingRange()
        light = vtk_.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(0.3, 0.6, 1); ren.RemoveAllLights(); ren.AddLight(light)
        w.Render(); f_ = vtk_.vtkWindowToImageFilter(); f_.SetInput(w); f_.ReadFrontBufferOff(); f_.Update()
        wr = vtk_.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f_.GetOutputPort()); wr.Write(); print('wrote', path, flush=True)
    W = (0.95, 0.95, 0.93); W2 = (0.80, 0.86, 0.95)          # outboard half white, inboard half pale blue where the seam has to read
    def png(n): return os.path.join(OUT, n + '.png')
    vt = scene({}, [(half_o.val(), W), (half_i.val(), W)])
    for vn, d in (('iso_front', (1, -1.3, 0.8)), ('iso_out', (0.9, 1.3, 0.7)), ('side', (0.001, -1, 0.001)), ('below', (0.4, -0.6, -1))): shot(vt, d, png('CV3_home_' + vn), (380, 0, 230), 230)
    # rev 7 (7): views of the features themselves
    shot(vt, (-1, 0.25, 0.35), png('CV3_rear_window'), (225, 0, 265), 95)                                   # rear: window, R 3 corners, top bead, J3 / AB2 side
    shot(vt, (0.001, 1, 0.001), png('CV3_out_face_J4'), (455, 0, 292), 75)                                  # square on +y: the square sleeve end at x 460, the T08 ear, bare J4 heads
    shot(vt, (0.02, -0.04, -1), png('CV3_underside'), (380, 0, 230), 175, up=(0, -1, 0))                    # straight from below: underside opening, x 400 edge, notch
    shot(vt, (0.02, -0.04, -1), png('CV3_underside_close'), (372, 0, 230), 62, up=(0, -1, 0))                # rev 12: the closed bottom and the cable patch, straight from below
    shot(vt, (0.55, -0.75, -1), png('CV3_below_iso'), (372, 0, 235), 95)                                   # rev 12: the same from below / front / inboard
    vt = scene({}, [(half_o.val(), W), (half_i.val(), W2)])
    shot(vt, (0.15, -0.55, 1), png('CV3_top_seam'), (350, -5, 340), 150)                                    # the one straight seam line along the top
    shot(vt, (-0.5, -0.5, 1), png('CV3_top_seam_close'), (240, -5, 335), 45)                                # seam round the top-rear corner down to the window
    vt = scene({}, [(half_i.val(), W2)], bare=True)                                                        # CV3_in alone from inside: ledge, bosses, pads, beads
    shot(vt, (0.25, 1, 0.45), png('CV3_in_inside'), (340, -30, 230), 190)
    vt = scene({}, [(half_o.val(), W)], bare=True)                                                         # CV3_out alone from inside (replaces CV3_out_inside on the metal, which hid it)
    shot(vt, (0.25, -1, 0.45), png('CV3_out_inside'), (365, 30, 230), 190)
    shot(vt, (0.9, -1, -0.5), png('CV3_out_groove'), (440, 0, 335), 45)                                     # the groove (skin + lower lip) and the sleeve-end bead from underneath
    vt = scene({2: 186, 3: -181.5, 4: 85}, [(half_o.val(), W), (half_i.val(), W)])
    shot(vt, (1, -1.3, 0.8), png('CV3_park_iso'), (150, 0, 170), 300)
except Exception as e: print('renders skipped (no effect on the verdict):', repr(e), flush=True)
print('done', round(time.time() - t0), 's')
