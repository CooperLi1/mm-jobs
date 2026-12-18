# Task: GELLO joint board r2 ("joint_chain_r2"), written only in this folder (gello/pcb/joint_chain_r2/)

Start from r1 in `../joint_chain/`: `make_pcb.py`, `DESIGN.md`, `build.sh`, `verify.py`, `budgets.py`. Copy what you need here; don't edit `../joint_chain/`.
Apply the independent review `../joint_chain/astra_review_r1.md` (read all of it; its datasheet page references are verified) plus the user's decisions below.

## User decisions (12-15)
1. **Connectors are Qwiic / STEMMA QT:** JST SH 1.0 mm 4-pin, standard Qwiic pinout 1 GND, 2 3V3, 3 SDA, 4 SCL. On this board IN pin 4 = SCL_IN and OUT pin 4 = SCL_OUT (gated). Pins 1–3 pass straight through. Cables are off-the-shelf straight-through Qwiic cables.
2. **One-sided SMT assembly** (JLC Economic, cheapest): EVERY part on the FRONT (the side that faces the magnet), including the two connectors.
   - Use **side-entry** SH 4-pin headers: SM04B-SRSS-TB(LF)(SN), the right-angle type found on Qwiic boards; LCSC code to be filled by the handing-off agent if you can't confirm it.
   - Put them at the two short edges (x = ±15.5), mating along ±x, parallel to the board: IN on one edge, OUT on the other. Their mouths sit flush with or 0.3 mm proud of the board edge.
   - Keep them outside a Ø17 circle around the axis (the hex magnet cap, 15 across corners, spins under the board centre).
   - Report the connector body envelope (x, y, z from the front face) so the arm CAD can cut slots in the cover frame.
3. **No per-board flashing, identical boards.**

## Architecture (review's rank 1: INT -> latch -> Schmitt clock gate)
- U1 TMAG5273A1QDBVR (LCSC C3716049).
  - **Offset the footprint so the HALL ELEMENT is on the axis (0,0)**, not the package centre. The review §7 gives Figure 6-2 numbers (Hall at 0.68 / 1.85 mm from the package edges): compute the offset and state it.
  - TEST to GND, 100 nF at VCC.
  - INT to a 10 k pull-up -> flip-flop CLK.
- Flip-flop: keep SN74HCS74DR (C2862638) per the review, D = 3V3, /PRE = 3V3.
  - **/CLR from a voltage supervisor** (active-low open-drain or push-pull, threshold ~2.9 V, SOT-23, the cheapest common LCSC part). This replaces the R2/C5 RC.
  - Unused half terminated.
  - R1/C4 (the old SCL filter) removed: the CLK is now INT.
- Gate: **SN74LVC1G97DBVR** (Schmitt, configurable) wired as AND: SCL_OUT = SCL_IN AND OPEN, then 100 Ω series to J2 pin 4. While blocked, downstream SCL is held LOW (review §3). Check the LVC1G97 truth table (Table 7-1) for the AND wiring and cite it.
- No pull-ups for SDA / SCL on the joint (the hub has them). Keep R4-style defined input states only if the review requires them, and say why.
- 1 µF bulk + 100 nF per IC.
- **Test pads** (1 mm round, front): SCL_IN, SCL_OUT, SDA, INT, OPEN, 3V3, GND.
- Pin-1 silk marks beside both headers. Silk labels "IN" / "OUT".

## Keep
- Board 31 × 23 × 1.6, origin = joint axis.
- 2 × Ø2.2 NPTH at (±13.5, 8.5); keep the copper and parts clear of the M2 head (Ø4.5) on the front.
- 2 layers, DRC 0 / 0, gerbers + drill ZIP.
- JLC BOM (explicit designators + LCSC #) and CPL (rotations checked against the JLC/EasyEDA convention; list what's provisional).
- STEP + top / bottom / iso renders.

## DESIGN.md must include
- netlist table;
- enumeration sequence (the review's 7 steps, with register values: address register 0x0C, INT_CONFIG_1 0xA4 candidate, 4-byte read from 0x18);
- the hub pull-up plan: 2.2 k + LTC4311 per bus at the hub, from the review §1;
- Hall-offset math;
- magnet gap with the new Hall depth: target 40–55 mT; give the spacer thickness under the board, using the arm numbers in DESIGN r1 §Mechanical stack;
- connector envelope;
- cost per board at 15 and 100;
- what is [unverified].
