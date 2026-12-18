# Task: GELLO hub board r2, written only in this folder (gello/pcb/hub_r2/)

**Start from hub r1** (`../hub_r1/`). make_pcb.py, build.sh, verify.py, autoroute.py and the .kicad_pro are already copied here; change the copies, and never edit `../hub_r1/`. Use r1's toolchain and checks and produce the same deliverables: Gerber ZIP, JLC BOM + CPL, STEP, renders, DESIGN.md and drc.rpt.

**Read:**
- `../hub_r1/DESIGN.md`, especially "SDA release blocker"
- `../joint_chain_r2/DESIGN.md`, "Hub change required"
- `../joint_chain/astra_review_r1.md` §1

## Changes vs r1
1. **Joint bus pull-ups.** On each arm bus, change R13–R16 (the SDA and SCL pull-ups) to **2.2 kΩ 0603**: LCSC C4190 (verify it). Pull them up to that arm's switched rail, as in r1.
2. **One LTC4311 per arm bus.** Use LTC4311CSC6#TRPBF, SC70-6, LCSC C580856 (DFN alternate C688094).
   - Connect it across that arm's SDA and SCL, close to the arm connector.
   - Power and enable it from the same switched arm rail, so it is unpowered while the arm is off.
   - Add a 100 nF bypass cap and follow the datasheet application circuit.
   - Confirm the SC70-6 pinout from the datasheet (cite page and figure) and match the KiCad footprint pin numbering to it.
   - Nunchuk buses are unchanged.
3. **Fill the six blank LCSC fields.** Check each against the footprint used.

   | Ref | Part | LCSC | Notes |
   |---|---|---|---|
   | U4 | TLV62569DBVR | C141836 | |
   | L1 | SWPA4018S2R2MT | C50543 | |
   | F1 | Littelfuse 1206L075/13.2WR | C207036 | |
   | U6/U7 | **TPS2553DRVR-1** (r1 wrote "TPS25530") | C411878 | WSON-6 2x2. LCSC marks it NRND: keep it if stocked and say so. If you can confirm that the plain TPS2553DRVR (C138719) also has quick output discharge, list it as the alternate. |
   | U8/U9 | 74LVC2G66DP,125 | C282354 | Some DP variants are marked discontinued; note this. |
   | R18/R19 | 22 Ω 0603 1% | a JLC Basic part | C23345 is likely; verify. |
4. **Keep everything else as in r1:** board outline, connectors, one-sided assembly, DRC 0/0, and no vias in pads (rerun the drill-vs-paste/mask check and report 0).
5. **Size.** If the two LTC4311s don't fit in 60 × 45 mm, grow the board by up to 5 mm in one direction and say so.

## Report
Start with DRC, unconnected pads, the via-in-pad count and the parts list. Then list the open items, each marked [unverified] or [E]. No commits, carts or quotes.
