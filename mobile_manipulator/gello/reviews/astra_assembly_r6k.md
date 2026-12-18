<!-- reviewer: gpt-6.3-astra, 2026-12-18 10:25 -->
**J1 is assembleable on the bench, but I would not release it for printing yet.**  
The M8×40 is the retaining screw. Its head fits into the **underside of the turret**, hidden against the base, and its nyloc is tightened from underneath the base.  
The nyloc clamps the shaft and bearing inner races. The housing lip and screwed-on cover frame retain the outer races.  
**Nothing positively retains the printed turret on the bolt head.** The 13 AF press-fit alone prevents it lifting off. There is no missing M3 screw.  
Assemble J1 **before mounting the base to the 2020 extrusion**, which obstructs the socket.

## Design review

I reviewed the source, renders, previous lessons and cloud results, rebuilt the current links in memory, and performed targeted CadQuery intersection and tool-access checks. The working source already incorporates the rev6l zip-tie change. No files were modified. Physical fits and printed strength remain unverified.

References below use `leader_arm.py` unless otherwise specified. Dimensions are in mm.

| # | Severity | Where | Problem | Concrete fix |
|---|---|---|---|---|
| 1 | **blocker** | `161–165, 259–269, 347–355` — all hubs | A 13.0 AF head in a 13.0 AF socket has **zero specified interference**. The hex transmits rotation, but axial pull-off depends entirely on friction. PETG relaxation or an undersized head can release the link. | Add positive axial capture, preferably a recessed metal retaining plate overlapping the head with a smaller-OD inner-race spacer through it. Preserve the metal clamp stack and 0.6 running gap. Test axial pull-off and backlash. |
| 2 | **blocker** | `209–226, 366` — J6 frame/lid | J6 removes the +x frame slot but **still generates both lid tongues**. I measured **52.47 mm³ interference** in CadQuery and approximately 52.53 mm³ in both exported J6 lid variants. The lid cannot seat. | Generate tongues using `lug_sides` too. Remove the +x tongue in `gj6.py:35–37` and regenerate the STEPs. |
| 3 | **blocker** | `pair.py:74–91`, `SCOPE:1398`, `joint_chain_r2/DESIGN.md:80–89` | The right-board transform exchanges IN and OUT relative to the mirrored J6 slot. The right mirrored lid's boss pattern enforces that orientation. IN ends up behind the closed wall. The clock nets are different. | Use the same corrected, unmirrored J6 lid and board orientation on both arms. Keep IN at module −x. Transform the board, bosses and M2 screws together and recheck. |
| 4 | **blocker** | `259–269, 787–795`, `SCOPE:1346–1349` | The documented nut-and-washer puller works in the **wrong direction**. Tightening against the hub face pulls the head out. J1's Ø8.6 vent also terminates inside the fused turret root, so there is no rear knockout access. | Press with a tubular driver around the shank, approximately Ø8.5 ID × Ø12.5 OD, against a supported hub. Add a genuine knockout path where practical. |
| 5 | **blocker** | `726–735, 800–807`, `strength_check.py:87–103` | The zip-tie slots introduce a new weak section under the existing sideways abuse load. At x112 I measured section modulus **419.5 instead of 479.5 mm³**, giving **42.7 MPa versus 25 MPa allowable**. The existing root already reaches roughly 42 MPa. | Increase upper-arm thickness locally to approximately 17–18, blend the transitions and recheck collisions. Recalculate the slotted sections before accepting the previous proof-test decision. |
| 6 | **should-fix** | `44–57, 155–165, 256–257, 351–355` — bearing stack | Ø8 shaft through Ø8 bearings is nominal line-to-line. A generic M8×40 can put threads or thread runout inside a bearing. Two 1.6 washers must exactly match the 3.2 printed outer spacer. | Specify the actual bolt and measure its grip length. Target smooth bearing support through 20.4 from under the head, with usable thread at 22.0. Select or shim the spacers to match. |
| 7 | **should-fix** | `155–164` — washers | Ø16 washers overlap the modeled shields, which are recessed only 0.3. Real shield geometry and washer flatness could cause drag. | Use measured inner-race-only spacers, approximately Ø11.5–12 OD with suitable bore, retaining the required stack thickness. Check rotation after tightening. |
| 8 | **should-fix** | `209–220, 761–784`, `pair.py:95–104` — J1 | The 44 × 38 foot opening passes the nominal tools, but the **38-wide frame has zero lateral clearance** between the walls. The retaining lugs span 43.9, leaving only 0.05 per end through the opening. | Provide approximately 0.3–0.5 clearance per side. Widen the passage and wall spacing, or locally relieve the frame. Feed the prewired lid through the open side underneath the frame. |
| 9 | **should-fix** | `184–206, 72` — cover nuts | All 24 corner insertion paths are nominally open in the checked geometry. However, 5.5 AF nuts enter 5.5-wide slots, with only 0.3 total height clearance. The M3×50 protrudes just 0.5 past the nut. | Use 5.7–5.8-wide slots, approximately 2.8 high, with entry chamfers and a small retention bump. Prefit every nut and verify full thread engagement. |
| 10 | **should-fix** | `209–241`, `joint_chain_r2/DESIGN.md:76` | The 31 × 23 PCB meets the frame's corner posts at y ±11.5. I measured **zero clearance**. J6's frame also touches the underside of its carrier bridge. | Relieve the posts locally by 0.3–0.5 and give the J6 frame similar clearance under the bridge. Preserve the M3 bosses. |
| 11 | **should-fix** | `223–241, 359–366` — plugs | The 6.1-wide plug cannot pass the 4.6 cable notch after board installation. The lug allows 0.3 behind the plug and 0.2 per side around the modeled cable. | Plug the bare PCB first, then attach it to the lid. Check a real harness before printing all lids. Increase notch width slightly if necessary and radius the cable contact edges. |
| 12 | **should-fix** | `244–254, 55–59`, `SCOPE:712` | The Ø7 cap bore is intended to self-thread onto M8. There is only 0.6 nominal clearance over the bolt tip and a 1.0 floor below the magnet. Stack variation can bottom the cap or shift the sensor gap. | Pre-form the thread on a spare matching bolt. Measure installed projection and verify the cap seats against the nyloc without bottoming. Preserve the 2.6 magnet-to-package gap. |
| 13 | **should-fix** | `271–279`, `ORDER_DRAFT:42–43` — brakes | The actual ear stock starts at radius 14, making the felt pocket effectively 3 deep. The model calls for Ø6 × 3 felt, while the BOM specifies 1–2 sheet. The M3×8 adjuster itself is absent from the assembly. | Specify Ø6 × 3 felt or a controlled stack. Tap the Ø2.5 pilot. Model the screw and its adjustment range. Insert the felt before fitting the hub. |
| 14 | **should-fix** | `271–279, 396–398` — brake access | J3 and J4 clear a straight Ø8 tool envelope. At J2 a Ø3 straight driver meets the turret root approximately **54.6 beyond the ear**. | Supply a short-arm hex key or low-profile bit for J2. Preset the brake before installing the remaining arm. |
| 15 | **should-fix** | `281–290`, `strength_check.py:94–103` — stops | The J1 tab reaches radius 19, while the lug starts at 14.2. Nominal contact is only **4.8 × 3.2 = 15.4 mm²**. At 30 N and 709 mm reach, the screening contact pressure is approximately **83 MPa**. The existing calculation checks tab bending and lug-root shear, missing this local crushing case. | Increase tab reach and engagement depth, blend the lug roots into the 2.5 flange and recalculate bearing pressure. Avoid relying on a small unfilleted PETG contact patch. |
| 16 | **should-fix** | `823–829` — forearm lap | M3×12 traverses a 12-thick lap with a recessed nut. The tip finishes exactly flush with the nut, with no allowance for thread lead or dimensional error. The nut pocket is also exact 5.5 AF. | Use a 5.7 AF pocket. Check M3×14 with the additional 2 protrusion through the motion sweep, or qualify the existing ×12 engagement physically. |
| 17 | **should-fix** | `pair.py:95–106, 148` — desk mounting | The modeled clamp intersects its T-plate by **960 mm³ per side**. Only 22 of bare crossbar remains beyond the plate for a 26-wide clamp envelope. Base-to-base interference is excluded from the checker. | Select a smaller actual pad or move the clamps inboard. Model the purchased T-plate holes, hammer nuts and screw heads. |
| 18 | **should-fix** | `check_arm.py:33–35, 60–69, 155–158`, `check_assembly.py:47–69` | Internal module checking uses J2 only. Same-module pairs are otherwise skipped, which explains the missed J6 collision. The current checker also indexes the removed `keeper_handle`. | Check every unique module variant, both PCB orientations and insertion paths. Remove the stale keeper lookup. Include brake screws, actual ties, rail and desk. |
| 19 | **should-fix** | `914–922`, `ORDER_DRAFT:54` | The standard exporter produces only shared frame/lid designs. The listed rev6k print folder still contains old keeper parts. Separate J6 exports exist, but have the collision above. | Release one verified print manifest containing five ordinary cover sets and one corrected J6 set per arm, all handed links and current slotted prints. |
| 20 | **nit** | `28–31, 439, 555, 634`, `SCOPE:1346–1364` | Several comments still describe the old sensor, pinch clamp, fused handle, M3×30 or removed shear key. | Update the builder documentation to match the actual revision and hardware. |

## Fastener and tool-access verdict

I found **no missing clearance hole for the modeled joint, handle or forearm screws**. The significant exceptions are the unmodeled brake hardware, purchased base hardware, and the missing positive hub retention.

| Fastener | Verdict |
|---|---|
| M8×40 + nyloc | Accessible on J1, J3 and J6 before installing the frame. Ø20 socket paths clear. Use a 13 AF deep socket with at least 18 usable internal depth for the nut and projecting bolt. |
| M3×50 cover screws | Ø3.2 through-holes and four side-entry nuts provided. Ø7 driver paths clear in the existing assembly checks. J1 must be off the desk and rail. |
| M2×6 PCB screws | Ø2.2 PCB holes, Ø1.7 lid pilots, approximately 4.35 engagement and 0.55 remaining to the outer lid face. Accessible before fitting the lid. |
| M3×8 brakes | Ø2.5 pilots provided. Require tapping or a qualified thread-forming screw. Use the short tool at J2. |
| M3×25 handle lap | Both top-entry nut slots are open. I checked the insertion and driver envelopes. Approximately 1.1 screw protrusion beyond the nuts. |
| M3×20 handle clamp | Both head and nut insertion paths clear. Approximately 2 protrusion at the nominal clamp gap. |
| M3×12 forearm | Accessible from opposite faces. Marginal length as discussed above. |
| M5×14 feet | All three Ø5.3 holes exist. I checked Ø10 straight tool envelopes at x −42, 38 and 141.87. The 8 foot leaves 6 for rail engagement. |
| M5×8 T-plates | Leaves 5 below the nominal 3 plate. Actual purchased hole pattern and hammer-nut engagement remain unverified. |
| Parking rest | Fused to the base. No separate fasteners needed. |

**Important socket detail:** the cover frame has an Ø18.6 opening through its first 2 mm. The nyloc begins at 1.6. A Ø20 socket therefore conflicts with the installed frame at the bottom of its stroke. Tighten the nyloc first.

## Printability

Recommended starting orientations for PETG. These are geometry-based recommendations, pending slicer verification.

| Print | Orientation and concerns |
|---|---|
| Link 0 — base/rest | Foot down. Support the elevated J1 housing between the walls and the underside of the bell. Keep support removable through the foot and side openings. The heel gusset is approximately 44°. |
| Link 1 — turret | J1 hub face down, turret upright, with support under the J2 housing. The downward-opening hex requires bridging across 13 AF or removable support. Check the blind vent and socket floor carefully. |
| Link 2 — upper arm | Broad beam face down, preferably hex socket upward. Support the offset J3 housing and projecting brake ear. Place diagonally on the 256 bed. |
| Link 3 — riser | Broad face down with hex upward. Support the stepped 6-thick half-lap if elevated. Keep the nut recesses clean. |
| Link 3 — beam | Broad face down. Support the offset J4 housing and ear. Check the lap mating surface for warping. |
| Link 4 — wrist | Broad side down with J4 socket up. The perpendicular J5 housing needs support. Inspect the 14 × 12 upright and its transitions. |
| Link 5 — roll carrier | Prefer J5 socket upward. Support the transverse J6 housing, bridge and projecting stops. Check both perpendicular bearing and shaft axes after printing. |
| Link 6 — hub/lap | Lap mating face down, hex upward. Support the expanding hub shoulder if required. The Ø6 knockout is accessible before attaching the C-body. |
| Handle C-body | Rear face down, with localized support under the tilted cup and projecting clamp features. The cup extends about 2.24 behind the nominal rear bed plane in the checked STEP, so inspect first-layer contact before slicing. |
| Rear clamp | Split face down where practical. Support the curved shell and protect the cable exit. |
| Cover frames | Bearing-retaining lip down, open end upward. Nominal walls 1.8, retaining lip 2.0. No major bridge required. |
| Cover lids | Exterior face down, bosses and retaining lugs upward. The notch leaves approximately 1.15-wide legs. Avoid support scarring or excessive elephant foot. |
| Magnet caps | Bolt-bore opening down, magnet pocket upward. Bridge the Ø7 bore beneath the 1.0 floor. Check the 0.6 crush ribs on a test print. |
| Outer spacers | Flat. The radial wall is only 1.7. Print solid and measure the finished 3.2 thickness. |

Use local solid regions and generous perimeter counts around the hubs, bearing pockets, stop roots, nut slots and handle lap. I would avoid applying the documented 15% infill indiscriminately to those regions.

## Zip-tie replacement

**I support removing the seven clips, with reinforcement and routing changes.**

The live `ZIPTIE=True` implementation at `726–735` produces round-ended slots in the intended locations. The current links rebuilt as valid single solids.

| Check | Finding |
|---|---|
| Tie size | Start with 2.5-wide miniature ties, approximately 1 thick. A 3.6-wide tie can fit a clean 5 × 2.5 slot, but verify the actual strap and molded tip. Avoid 4.8-wide ties. |
| Edge distance | A centered 2.5-wide cut leaves 9.75 above and below in a 22 beam, or 7.75 in an 18 handle member. Both are reasonable nominal ligaments. |
| In-plane bending | The upper-arm section modulus decreases approximately 0.16%. |
| Sideways bending | The upper-arm section modulus decreases **12.5%**. The neutral-axis justification in `SCOPE:1404` only applies to one bending direction. |
| Handle torsion | The top-arm slot interrupts a torsion-carrying section. Recheck it under the existing 3 N·m handle case. |
| Cable protection | Add approximately R0.5–0.8 edge breaks at slot mouths. Keep locking heads on the outside, clear of the hand, brake, stops and park cradle. |

Route the Nunchuk cable from the split cup floor along the bottom arm, up the back of the side post, over the top arm, then into a free wrist loop. The park cradle has only **1.5 clearance**, so keep the strap heads and cable out of its seating faces.

For the joint wiring, provide deliberate service loops at J1, J3 and J6, which have respective travel spans of **241°, 171.5° and 236°**. Add independent strain relief near the wrist and base where the existing seven locations provide insufficient control. The model contains only 7-long cable stubs. Consequently, the proposed 200/300/400/500 cable lengths still need an articulated routing trial.

## Builder assembly sequence

**After correcting the blockers**, build distal to proximal: J6 → J5 → J4 → forearm lap → J3 → J2 → J1.

1. **Prepare the prints.** Clear the bores and nut slots. Test the actual bolt head, bearings, nuts and cap on fit coupons.
2. **Press the M8 head into the bare child hub.** Support the hub directly. Use a hollow driver over the shank. Install the revised positive retainer.
3. **Prepare the parent housing.** Slide the four M3 nuts radially into their corner slots. Align them using a temporary M3 screw. On J2–J4, fit the felt from the hub side and retract the brake screw.
4. **Install bearing No. 1.** Insert it from the cover side and seat its outer race against the housing lip.
5. **Insert the child shaft.** Put two M8 washers beneath the bolt head, position the child between its stops and guide the shaft through bearing No. 1.
6. **Complete the bearing stack.** From the cover side, install the printed outer spacer, two inner spacer washers, bearing No. 2 and the final M8 washer.
7. **Fit the nyloc.** Start it by hand or with a retaining socket. Hold the child link and tighten using the deep 13 AF socket. Check free rotation, axial play and the 0.6 hub clearance. Do not use a generic structural M8 torque without qualifying the bearing stack.
8. **Install the magnet cap.** Thread it onto the exposed bolt, seat it against the nyloc and press the diametric magnet into the open pocket using a supported fixture.
9. **Fit the empty cover frame.** Its bearing-retaining lip goes against the housing. Confirm that the rotor still turns freely.
10. **Prepare the sensor lid separately.** Connect IN and OUT to the bare board. J6 receives IN only. Guide the wires into the retaining-lug notches and secure the board with two M2×6 screws.
11. **Close the joint.** Lower the wired board and lid into the frame's open slots. Start all four M3×50 screws before tightening diagonally. Verify the sensor gap and cable freedom.
12. **Adjust and test.** Set brake drag, test the complete angular range and check encoder readings before tying the cables down.

### Joint-specific instructions

- **J6:** Press the bolt before attaching the C-body. Drop the two lap nuts through the top slots and install the M3×25 screws from the front. Assemble the roll joint while the carrier is still separate from J5. Feed the Nunchuk cable sideways through the split cup before fitting the rear clamp.
- **J3:** Install the felt before the forearm hub. The left-arm shaft enters from +y and the socket approaches from −y. The existing access check passes at −174.5°. Do not assemble at 0°, which is beyond the physical stop.
- **J1:** Leave the foot completely off the extrusion. The turret enters from above. Turn the assembly over and work through the 44 × 38 opening. Install the nyloc, magnet cap, frame and prewired lid from underneath. Fit all four M3×50 screws before securing the foot with its three M5×14 screws.

**My release decision:** print one representative hub, bearing housing, cap and corrected J6 cover set first. Establish the retention, running clearance and connector fit before committing to twelve joint modules or the complete pair.