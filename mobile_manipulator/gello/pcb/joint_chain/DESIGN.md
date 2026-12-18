# GELLO joint_chain r1

**Prototype for review. Hold fabrication and assembly.** One joint PCB design, four wires, two keyed vertical headers and no firmware, programming fixture or ID jumpers on a joint. The hub assigns addresses by physical order on every cold start. The clock gate, sensor performance, cable sourcing and four BOM matches still need verification. [E] marks an estimate or design assumption. [unverified] marks missing evidence.

[Board](joint_chain.kicad_pcb) · [STEP](joint_chain.step) · [DRC](drc.rpt) · [Hub delta](hub_changes.md) · [BOM](BOM_r1.csv) · [CPL](CPL_r1.csv) · [Fabrication ZIP](joint_chain_gerbers_r1.zip)

![Rear view showing two locking chain ports](iso.png)

## Architecture

Use one TMAG5273A1 per joint in continuous XY mode. Power, ground and open-drain SDA run straight through. Each sensor sees the incoming SCL. U2 and U3 regenerate a **one-way** clock to the next joint. All boards power up together, so enumeration does not depend on unpowered sensor pins staying high impedance. No local regulator. See [make_pcb.py](make_pcb.py) for the electrical netlist and [hub_changes.md](hub_changes.md) for the replacement of both IDC ports, decoders, chip selects and SSC resistors. Keep the hub's USB, BLE, reset/boot and separate Nunchuk functions.

| Option | Decision |
|---|---|
| Direct shared I²C | Fixed-address AS5600, two choices on MT6701 and four hardware addresses on AS5048B fall short of seven. No locally substantiated 7-way pin/resistor-selected angle part or native collision-free enumeration found [unverified]. A shared write to seven identical volatile-address devices would change all seven. |
| AS5047P / AS5048A serial chain | Even with point-to-point data, clock, frame select and data need three signals plus two supply wires. r0 TLE5012B also requires select. |
| TMAG5273 with clock gates | Selected. One factory address, seven volatile addresses, built-in angle processing, no manual setup. Logic and protocol testing are the cost of automatic order. |
| Sensor-driven power switches or an I²C expander | A control output must be independently addressable before the next board is exposed. No verified stable sensor GPIO for this, a fixed-address expander repeats the collision, and switched power alone risks feeding downstream chips via SDA/SCL. The clock gate avoids cumulative power-switch drop. |
| AS5600L with the same gate | Plausible if its volatile address and timing are verified. Scope §2 estimates $4–6 for the IC alone. Prefer the TMAG cost target [E]. |
| Straps or CH32V003 / PY32 | Straps would require per-joint setup or a separate address translator. An MCU adds a bootstrap and update path. No proven chain loader for blank parts. Reserve for failure of the no-flash prototype. |

### Why the gate advances one board

U2 is a **Schmitt-input** SN74HCS74, with D and /PRE high. R2/C5 hold /CLR low during startup. The unused half has defined inputs. Q starts low, so BLOCK = /Q starts high. U3 implements `SCL_OUT = SCL_IN OR BLOCK` through R3 (100 Ω) for edge damping. R4 pulls a disconnected clock input high. U2 sees SCL through R1/C4 (10 kΩ × 100 nF ≈ 1 ms). A deliberately long low followed by a high clocks a one into U2. The output is already high at that instant. Only subsequent clocks propagate. Already-open stages remain open, and the next unopened stage never saw the low. R2/C5 has a much longer nominal 100 ms time constant so the initial SCL rise is ignored.

The hidden devices see SDA transitions while their clocks are high. They can see START/STOP conditions but should receive **zero data clocks**. Every enumeration transaction must finish with STOP. Confirm on silicon that these devices stay released, never stretch SCL, tolerate idle clock pulses and recover from incomplete STARTs [unverified]. Buffered SCL precludes clock stretching beyond the first node. This is a dedicated single-controller link.

## Pinout and purchasing specification

Both J1 IN and J2 OUT use **JST BM04B-GHS-TBT(LF)(SN)**, 4 circuits at 1.25 mm. See the [local JST GH drawing](../../../../electrical/datasheets/jst/jst_GH.pdf), pp. 1–3. It specifies the positive latch and polarization, contact limits and land pattern. The through-window mating direction is normal to the back. GH has a positive lock suitable for a moving arm. Ordinary SH and PH friction retention would need an additional keeper. A generic “1.25 mm” plug is insufficient.

| Pin | J1 IN | J2 OUT |
|---|---|---|
| 1 | Switched 3V3 | Same 3V3 |
| 2 | SCL_IN | Buffered SCL_OUT |
| 3 | SDA | Same SDA |
| 4 | GND | GND |
| MP ×2 | Grounded anchor tabs | Grounded anchor tabs |

Back view with screw holes down has **IN on right, OUT on left**, pins 1–4 left to right within each housing. Use straight **1→1, 2→2, 3→3, 4→4** cables. Verify continuity and absence of shorts before power. A reversed harness swaps supply and ground. Keying prevents plug reversal but the two sockets accept the same plug. Mark the upstream lead IN before installation. Never join two OUTs or use a 5 V autopilot port. Connect with power off. Leave final OUT empty and protected from loose metal.

### Cable trial list

Two GHR-04V-S housings per lead, four factory-crimped SSHL-002T-P0.2 contacts per end. Target 28 AWG stranded copper with thin silicone insulation or equivalent flexible high-strand wire, **0.76–1.00 mm insulated OD** per JST. No IDC, crimps, loose pigtails or bonded ribbon at assembly. Confirm latch, wire gauge/strand count, OD, pin map, insulation and length datum from the selected listing. No live Amazon/AliExpress listings, prices, silicone construction or availability confirmed [unverified]. Search both marketplaces for

- `JST GH 1.25 4P GHR-04V-S to GHR-04V-S same pin straight 28AWG silicone 100mm 150mm 200mm 300mm`
- `Pixhawk JST GH 4 pin female to female 1 to 1 flexible high strand 30cm 40cm 50cm`

| Hop | Direct L/R mm [E] | Trial lead per arm [E] | Count per pair |
|---|---:|---:|---:|
| Hub → J1 | hub position pending | 300 mm | 2 |
| J1 → J2 | 163 / 174 | 300 mm | 2 |
| J2 → J3 | 265 / 265 | 400 mm | 2 |
| J3 → J4 | 280 / 291 | 500 mm | 2 |
| J4 → J5 | 134 / 149 | 300 mm | 2 |
| J5 → J6 | 92 / 79 | 200 mm | 2 |
| J6 → spare, bench only | no seventh mount | 100 mm | 2 optional |

Trial lengths are plug mating face to mating face including both plugs. Reserve ~6 mm at each end [E] before the wire plus straight strain relief. A 150 mm trial may suit the wrist if a sweep proves adequate slack. The two long links use the **full-size** S=1 arm. A 300 mm J3–J4 cable would barely cover the straight displacement before the dogleg, side change and moving loop. [budgets.py](budgets.py) derives the zero-pose chords from [leader_arm.py](../../cq/leader_arm.py) and the local x reversal in [pair.py](../../cq/pair.py). These are lower bounds, not routed lengths.

Plug in with the latches visible before closing access to J1. Lay wires under removable keepers alongside the Nunchuk cable. Guide loose loops past stops and the hand at J4. Avoid twisting the crimps at J1/J5. The J6 sensor rides the housing, so an encoder lead to a rotating handle is unnecessary. Four 1 mm wires need ~2.58 mm bundle diameter at 60% fill [E]. Use ≥10 mm dynamic bend radius provisionally [E] pending the wire specification. Check the rail under J1, latch release, both full-travel arms, parking and cable-to-cable clearance on a mock-up. No swept harness or flex-life check [unverified].

## Mechanical stack

The 31 × 23 × 1.6 mm board has Ø2.2 NPTH at (±13.5, 8.5) mm, front SOT-23-6 package centred at (0,0), and two back GH anchors at (±6, −5.7). Confirm actual Hall centre offset and die depth against TI [unverified]. No arm CAD changes here.

- Retain the **26.5 × 10 mm opening centred at (0, −6)** in cover_lid(). (6.35, −4.73) was the r0 IDC pin-1 anchor. GH housings are 8.25 × 4.25 mm, with outer x extent ±10.125 and y −8.20 to −3.95. The nominal aperture leaves ≥3.125 mm at each outer side and ≥2.8 mm above/below. GH signal lands 0.6 × 1.7, pitch 1.25, hold-downs 1 × 2.8 and overall pad depth 5.6 agree with the catalogue. The plug width is 6.25 mm, mated height about 7.15 mm. Reserve ≥15 mm axial withdrawal space [E] with the lid accessible. Verify release-tool access.
- **Fit one 1.5 mm thick insulating M2 spacer on each rear boss** (ID 2.2, OD ≤5 mm, 28 for 14 installed boards). This new hardware compensates for the shorter IC without changing the lid. From the current CAD, boss face z=30.50, magnet face z=23.70. With a 1.1 mm IC height [E], nominal surface gap = 30.50 − 1.50 − 1.60 − 1.10 − 23.70 = **2.60 mm**. Omitting spacers gives ~4.10 mm. Measure the actual gap through rotation, target 2–3 mm. For assembly integration use back z≈29.0 [E], not the r0 transform. Header mouth is recessed ~0.9 mm below the outer lid, mated plug stands ~2.2 mm proud [E].
- The current arm source restores Ø1.7 pilots through the lid and uses M2×5 for r0. With the spacer, prefer the earlier M2×6 if available for ~2.9 mm engagement and ~0.55 mm tip recess [E]. M2×5 yields only ~1.9 mm. Confirm thread type, pilot, engagement and pullout in PETG. No stock of spacers or screws assumed. Check the shifted IC/logic, cap and screw heads in a physical stack.

## Hub firmware and performance

The following sensor register details and conversion behaviour are **[unverified]**. The local KiCad 10 Sensor_Magnetic symbol for TMAG5273x1QDBV confirms the package pin names and ±80 mT description. Check TI's TMAG5273 datasheet for the exact A1 variant, TEST grounding, unused INT, address-write sequence, coherent reads, clock behaviour, conversion times, current and noise before release. Check the HCS74 and LVC1G32 packages and Schmitt thresholds against the exact ordering suffixes. The local 74HC74 and 74LVC1G32 symbols support the assumed pad order. Do not substitute a plain HC74 with slow RC inputs.

### Cold start per arm

1. Keep both GPIOs released, internal pulls off. Cycle the arm supply to discharge the rail and both timing capacitors. Allow ≥1 s off and 500 ms on [E]. Confirm SCL and SDA high. All joints start at the same 7-bit address (A1 expected 0x35). Start each arm independently.
2. For each slot i = 0…6, expect one factory responder and no response at target 0x40+i. Wait ≥5 ms idle high **between individual transactions** during enumeration. Use short, bounded 350 kHz transfers ≤150 µs each, ending in STOP. Read the device ID. Write the volatile address field with address update enabled (expected register 0x0C, payload `(target << 1) | 1`). Confirm target ID, read back the setting and require factory NACK. Never burn OTP.
3. With SDA high and no transaction in progress, pull SCL low 8 ms, release high 8 ms [E]. This opens just that stage. For the next slot repeat step 2. After opening the seventh, require no eighth factory responder. Require all seven unique targets and check again after configuration. Identical simultaneous ACKs alone cannot prove uniqueness. Count and physical motion tests are mandatory.
4. Configure continuous XY, ±80 mT, angle calculation from XY, integrity/status checks and the highest averaging setting that gives fresh conversions ≥1 kHz [E]. Begin with 4× [E]. Prove data freshness and coherent angle-byte reads. A six-board installation with an unmounted service spare must explicitly select count six and check that the seventh is absent. Never infer a smaller expected count from a fault.

**RC check [E].** Assume 0.65–1.30 ms effective ADVANCE time constant including bias and temperature. After 5 ms high, even a whole 150 µs transaction modelled as low leaves ≥0.793 VCC at these corners. Eight ms low brings it to ≤0.0022 VCC. Require actual falling threshold between these bounds, rising threshold reached before the next transaction and /CLR held active past the initial charge. Check startup slopes and RC leakage across tolerances. A preempted enumeration that holds SCL low can open multiple stages. Abort on timing overruns and fully restart. Once assigned, D stays high and later clock pulses cannot undo the latch.

### 500 Hz read loop

Drive two electrically separate GPIO clock/data pairs **in parallel**, setting both clock bits together and sampling both SDA bits together. Avoid assuming two hardware I²C masters on the C3. Use a timer and bounded GPIO code in internal RAM. Keep BLE and USB work out of the timing loop. Generate an explicit register-pointer write, repeated START, two-byte angle read (expected 0x19/0x1A), NACK last byte and STOP. At 350 kHz the five 9-clock bytes take 128.6 µs. Allow 12 µs per transfer [E] for conditions and overhead. Seven paired reads take **984 µs per 2 ms frame** [E]. Reading four bytes instead for raw XY or extra diagnostics takes 63 clocks each, **1,344 µs** for both arms. A sequential implementation of the short reads would leave only ~32 µs for everything else.

Timestamp each slot, track conversion status, use per-joint zero/sign and wrap-aware differences. Poll Nunchuks separately at a lower rate, split transactions across slack periods and budget any stretching. Queue a binary frame with sequence, timestamps, validity bits and CRC every 2 ms. Host or radio delivery can be slower. Verify deadline jitter under real radio and wired loads.

- **Data line [E].** 2.1 m × 90 pF/m + 7 × 15 pF for pads, pins and traces + 25 pF hub = 319 pF. A single 1.00 kΩ hub pull-up gives 30–70% rise ≈0.8473 RC = 270 ns against a 300 ns design limit. Limit is ~350 pF at +1% resistance. At 3.3 V and VOL 0.4 V the sink is 2.9 mA. Verify actual IOL/VOL at maximum rail and ground offset before choosing a stronger pull-up. No parallel pull-ups on joint SDA.
- **Clock [E].** Only one hop per driver. At 70 pF per segment, first 1.5 kΩ pull-up gives ~89 ns rise, then ~6 ns RC contribution per 100 Ω series resistor. Target ≤200 ns total far-end skew. Hold SDA stable for ≥300 ns after clock falls before changing it and sample late in high. Scope first and last ACKs, low/high widths, setup, hold, overshoot, VI levels and return current on real cables. Excess capacitance or skew can invalidate this architecture.
- **Angle [E] [unverified].** Expected CORDIC format is 1/16° per count, 5,760 codes per turn versus 4,096 required. Resolution alone does not establish effective bits or accuracy. The repo's [magnet model](../../calc/gello_calcs.py) for a 6 × 2.5 mm diametric disc at Br=1.20 T gives ~62 mT at 2.6 mm and ~47 mT at 3.2 mm. At 2.0 mm it gives 83 mT, which can clip ±80 mT. Aim for 2.6 mm to the package, measure die field, eccentricity and tilt with the real shaft. At 50 mT, 0.088° RMS requires ≤77 µT RMS transverse noise [E]. Log ≥10,000 stationary samples at several angles, test a slow full rotation and rapid reversals, check field, wrap, missing codes, RMS and latency. Accept only after ≤0.088° RMS [E] at 500 fresh frames/s with no saturation. If necessary read XY and calibrate gain/offset on the hub.
- **Faults.** On a missing ACK, factory address reappearing, stuck bit, invalid field, stale sample or missed deadline, invalidate the affected arm, suppress motion commands and require successful re-enumeration and re-enable. Test individual opens on all four wires and six pair shorts using current-limited fixtures. Open GND or power can backfeed through signal clamps. SCL faults can hide all later nodes. SDA shorts can disable the whole arm. A supply short needs independent current limiting. Do not hot-plug or assume the logic survives a hard short. No fault injection or physical bus tests performed.

## Power

C1/C2/C3 are 100 nF at the three ICs and C6 is 1 µF bulk. C4 and C5 are timing capacitors. Budget **8 mA per board** [E] (5 mA sensor, 3 mA for logic, RC, switching and margin), plus 6 mA per chain for bus loads. Seven boards draw ≤62 mA per arm under this model, 124 mA total [E]. Check maximum silicon currents and rail sequencing before release.

Use 0.25 Ω/m per hot 28 AWG conductor [E]. Count four mated contacts per hop loop at 50 mΩ each after test (JST p. 1), plus 0.10 Ω for board paths [E]. At 300 mm this is 0.45 Ω loop. Segment current is 62, 54, 46, 38, 30, 22, 14 mA, treating the extra 6 mA as far-end load. Sum of IR drops = 119.7 mV. The trial lengths give 123.3 mV, leaving **3.177 V nominal or 2.977 V from a 3.10 V port** [E]. Require all ICs and logic thresholds to work there with transient margin [unverified]. See the hub delta for the 556 mA pair peak allowance and regulator change.

## Sourcing and unit economics

No evidence of bought compatible GH4 cables, populated joint boards or these ICs was found in the GELLO files. Reuse the magnet, lid, mounting pattern and suitable fasteners. The new ICs provide angle sensing and automatic slot selection. The two GH headers replace the ribbon tap. The R/C parts provide bypass, timing, input bias and edge damping.

The [local 2026-12-09 JLC snapshot](../../../../electrical/kicad/v2_e1/out/lcsc_live_2026-12-09.txt) supports these Basic 0603 selections. They are the lowest-cost exact matches found there. Live cheapest stock [unverified].

| Part | LCSC | Snapshot stock | USD each |
|---|---|---:|---:|
| 100 nF X7R CC0603KRX7R9BB104 | C14663 | 33,906,524 | 0.0051 |
| 1 µF X5R CL10A105KB8NNNC | C15849 | 15,972,337 | 0.0087 |
| 100 Ω 0603WAF1000T5E | C22775 | 12,422,353 | 0.0016 |
| 10 kΩ 0603WAF1002T5E | C25804 | 48,849,700 | 0.0017 |
| 100 kΩ 0603WAF1003T5E | C25803 | 18,787,107 | 0.0020 |

**[unverified]** No local LCSC matches for BM04B-GHS-TBT(LF)(SN), TMAG5273A1QDBVR, SN74HCS74DR or SN74LVC1G32DBVR. The local KiCad MCP parts database has zero component rows. Stock, lead time, assembly support and cheapest alternatives remain unknown. BOM leaves these four codes empty deliberately. Verify genuine GH4 **top entry** and require 28 headers plus 14 of each IC before attrition for the first lot. Do not load a side-entry substitute.

| Per board, USD [E] | 14 boards | 100+ at 100 |
|---|---:|---:|
| U1 | 1.15 | 0.80 |
| U2 + U3 | 0.44 | 0.27 |
| Two GH4 | 0.80 | 0.60 |
| Ten passives | 0.045 | 0.045 |
| Bare board + placement | 0.75 | 0.37 |
| Setup, stencil and extended fees, $60/lot [E] | 4.29 | 0.60 |
| **Assembled board** | **7.48** | **2.69** |

Planning allowances only. Excludes cables, spacer hardware, hub, freight, taxes and attrition. Two-sided assembly, panel minimums and actual setup fees need a quote. The r0 Astra review flagged double-sided setup cost, via-in-pad and lid pilots. The r1 mask/drill check below addresses the via issue. The current pilot fix is visible in the arm source. No independent r1 Astra review under the local-only constraint.

## Rebuild and checks

Run `bash build.sh` here. Uses KiCad 9.0.3 Python and the sibling handle router with bytecode disabled, then the installed 10.0.8 CLI under `/Applications/KiCad 10` for refill, DRC, Gerbers, separate drills, placement, STEP and three PNGs. The unversioned CLI path in the brief points to the older app and aborted on version query. This small standalone PCB requires no heavy CAD build. No schematic, ERC or schematic parity test. [verify.py](verify.py) compares the saved board to an independent pad table, checks Gerber openings and creates the JLC-format CPL and ZIP. [budgets.py](budgets.py) reproduces the estimates.

- DRC after refill and save, 0 errors, 0 warnings, 0 unconnected. Both ground zones filled. 59 pads including NC, tabs and holes checked. Altered mechanical pad number detected in memory. Nominal outline follows the Edge.Cuts centreline. Two Ø2.2 NPTH and 22 Ø0.3 plated drills. Minimum conservative drill-to-mask/paste gap ≥0.275 mm. ZIP includes nine artwork layers and both drills.
- All 15 fitted references present in positions, BOM and STEP. [Front](top.png), [back](bottom.png) and [iso](iso.png) inspected. KiCad logged wx initialization and STEP reader unresolved-reference diagnostics. The exported STEP has all six package types and the board, with no missing numeric entity IDs found. Solid validity and fit in the arm assembly [unverified].
- CPL coordinates use the board origin and Gerber +Y up. IC rotations are provisional offsets from the repo JLC tool, GH rotations are KiCad bottom-side values. Compare each with its exact EasyEDA land and placement preview, especially the anchor versus housing centre and pin 1. U1/U2/U3 pin 1 faces upper left on the front. No approved placement preview [unverified]. The ID table, current stock, drawings, harness and hardware performance remain release gates.
