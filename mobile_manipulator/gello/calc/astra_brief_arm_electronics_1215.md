# Independent review: GELLO leader arm, mechanics + electronics (read-only)

You review a design you have never seen. Do not edit any files. Read the files listed below, check the points listed, and answer in the format given.

## What it is

A 6-DOF teleoperation leader arm (GELLO style); the operator moves it by hand.
- A pair is built: left and right arms.
- Everything is 3D printed in PETG and screwed together: no snaps, no PEM nuts, no machined parts.
- Each joint has a magnet on its axis and an encoder board under it.
- The handle holds a Wii Nunchuk clone in a printed cup, on a C-bracket beside the back of the hand.
- The first pair is about to be ordered (PCBs from JLC, parts from Amazon / LCSC).

## Files (repo root = current folder)

- `mobile_manipulator/cad/gello/SCOPE_GELLO_LEADER.md`:
  - sections 3 and 12–15 (electronics architecture and cost);
  - 17.1–17.2 (strength, assembly);
  - 18.3 (Nunchuk wiring);
  - 19.4 (hub board);
  - 21–21.3 plus the bullets at the end (current handle, rev6h).
- Mechanical CAD: `mobile_manipulator/cad/gello/cq/leader_arm.py` (CadQuery source of all printed parts), `strength_check.py`, `check_arm.py`, `sweep_check.py`, `pair.py`.
- Latest cloud check results: `mobile_manipulator/cloud_jobs/gello_r6g/RESULT_A.md`, `RESULT_B.md`, `RESULT_C.md`. These are rev6g; rev6h changed only the handle lap joint, the heel gusset and keeper 3.
- Renders: `mobile_manipulator/cloud_jobs/gello_r6g/stage_A/out/*.png`.
- Joint sensor board: `mobile_manipulator/cad/gello/pcb/joint_sensor/make_pcb.py` (netlist and layout in one script), `drc.rpt`, `render_*.png`.
- Hub board: `mobile_manipulator/cad/gello/pcb/hub/make_pcb.py`, `BOM_r0.csv`, `drc.rpt`, `fab/hub_pos.csv`.
- Past mistakes to audit against: `mobile_manipulator/LESSONS.md` (its "Audit checklist").

## Check

1. **Electronics correctness:**
   - SSI bus to the TLE5012B: shared CLK / DATA, per-sensor CS from a 74HC138 per arm. Check the TLE5012B SSC protocol (bidirectional DATA), the series resistors, the CS polarity, and the boot state (all CS deselected).
   - Pull-ups, decoupling, and the 3V3 budget: 14 sensors + an ESP32-C3 on an AMS1117.
   - USB: two USB-C ports Schottky OR-ed, then a PTC; CC resistors and ESD.
   - The two Nunchuks share SCL with a separate SDA each, both at 0x52. Is that scheme actually safe?
   - ESP32-C3 strapping pins and their boot state.
   - Any net mistakes in the make_pcb.py netlists.
2. **Connectors and wiring:**
   - Per arm: one 12-way ribbon with a 2x6 IDC per joint, pressed on with a vise, plus a CS jumper per board.
   - Will ribbon length, service loops at each joint, keepers and connector orientation (keying) work in practice?
   - Is anything hard for a first-time builder?
   - Check the Nunchuk breakout + Dupont route.
3. **Order-readiness of both boards:**
   - footprints vs real LCSC parts (TLE5012B SOIC-8, 2x6 shrouded IDC, USB-C, tact switches, WROOM-02);
   - BOM / CPL completeness for JLC assembly;
   - DRC;
   - what's still missing for the joint board (it has no fab outputs yet).
4. **Mechanics:**
   - Strength of the printed links and the handle (load 30 N at the grip), layer direction, fastener choice, park rest stability.
   - Anything the checks don't cover: cable routing through joints, bearing fits, print supports.
5. **Cost:** a realistic total for the first pair (JLC order + bought parts). Name the biggest savings that don't add risk.

## Answer format

- A numbered list, most severe first.
- Each item: severity (blocker / should-fix / nit), area (electronics / wiring / order / mechanics / cost), evidence (file:line or quote), and a concrete fix.
- Then one paragraph on whether the connectors are easy for the user to assemble.
- Then a one-line verdict: ORDER-READY or NOT.
