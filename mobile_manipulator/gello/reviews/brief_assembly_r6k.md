# Design review: GELLO leader arm (teleop "leader" arm, 6 joints, 3D-printed PETG), assemblability first

You are an independent mechanical design reviewer. Read-only. Be concrete: cite file:line or the part/feature and give numbers.

## What it is
A pair of hand-held leader arms (left + right, y-mirror) on a 2020-extrusion desk base. Each joint = a "module": M8x40 hex bolt as the shaft, its head PRESS-FIT into a 13 AF hex socket on the child link's hub (zero backlash), 2 x 608ZZ in the parent link's square housing, washers + M8 nyloc, a printed magnet cap on the bolt tip carrying a d6x2.5 diametric magnet, a TMAG5273 board on the cover lid reading the angle, cover frame + lid held by 4 x M3x50 into M3 nuts dropped into corner slots of the housing. Stops: printed lugs on the housing flange. Brake (J2-J4): felt pad + M3 set screw in an ear on the housing. Handle: Wii Nunchuk clamped in a printed cup on a C-bracket.

## Files
- gello/cq/leader_arm.py (source of truth, rev6k): module_parts, housing_block, module_relief, hub_disc, hub_cutter, cover_frame, cover_lid, magnet_cap, brake_ear, stop_lug, build_links, handle_parts, rest_parts. Constants at the top.
- gello/cq/pair.py (two arms on the base), gello/SCOPE_GELLO_LEADER.md (design intent, §21 latest revisions), gello/ORDER_DRAFT_1215.md (hardware list).
- mobile_manipulator/LESSONS.md (past mistakes; check the GELLO-relevant ones are not repeated).
- Renders: cad/assembly/onshape_param/gello/out/gasm_iso.png, gasm_iso_back.png, gl0_iso.png, gl1_iso.png, gl6_iso.png, gmod_iso.png, gmod_bottom_iso.png.

## The user's question (answer it first, directly)
Looking at J1 (turret on the base): "is this assembleable? where is the hole for the screw that keeps the print down". Explain exactly what holds the turret (link 1) axially on the base (link 0), and check the full assembly sequence of a joint is physically possible with real hands and tools: can the M8 head be pressed into the hub socket, can the shank pass the bearings, can washers + nyloc be put on and torqued (tool access, wrench clearance inside the cover frame / housing pocket), can the magnet cap go on, can the 4 M3 nuts be dropped into their slots and the M3x50 started, can the board be screwed to the lid, can the Qwiic plugs be inserted (the lid has plug-retaining lugs), and in what order. Do this for J1 (inside the base, foot cut-out over the 2020 bar) and for one pitch joint (J3) and J6 (handle end).

## Also check
1. Every fastener has a hole, a thread/nut, and tool access (list any screw without a hole or without access).
2. Parts that can't be inserted because of order (captured parts, nuts in sealed pockets, heads under other prints).
3. Printability of each print (orientation, overhangs, bridging over the hex socket / nut slots, min walls), and anything too weak at the stop lugs / hub / thin flange.
4. Pending change from the user: the 4+3 cable-keeper clips (keeper_at / cable_keeper, screwed on with M3x10) will be REMOVED and replaced by a zip-tie slot 5 mm (along the beam) x 2.5 mm (across), through the full beam thickness at the beam's mid-height, at the same places. Is that sound (tie size, edge distance, strength, cable routing over the joints)?
5. Anything else you would change before printing and ordering.

## Answer format
- First: the direct answer to the user's J1 question (5 lines max).
- Then a table: # | severity (blocker / should-fix / nit) | where (file:line or part) | problem | concrete fix.
- Then the assembly sequence for one joint as you'd write it for a builder (numbered, short).
