# Review request: GELLO joint board r2 (prototype order of ~15 boards tomorrow)

You are reviewing a small PCB, read-only.

## What it is
Each of the 12 arm joints (2 arms × 6) carries one copy of this identical board, all daisy-chained with off-the-shelf Qwiic cables.
- **Sensor:** a TMAG5273A1 Hall sensor reads a diametric magnet.
- **Addressing:** the boards must need no flashing and no address straps.
- **Enumeration (hub side):** an INT-latch gate (SN74HCS74 + SN74LVC1G97 used as an AND) opens SCL to the next board only after this board has been readdressed. The hub then assigns addresses in physical order.
- **Hub:** 2.2 kΩ pull-ups plus an LTC4311 per arm.
- **Reset:** U4 is now a UMW MAX809R (LCSC C347370: 2.63 V, push-pull, active-low, SOT-23 pins 1 GND, 2 /RST, 3 VCC).

## Files (all under mobile_manipulator/gello/pcb/joint_chain_r2/)
- DESIGN.md (read the whole thing, including the "Handing-agent note" at the end)
- make_pcb.py: the netlist is in its place()/net calls
- BOM_r2.csv, CPL_r2.csv, verify.py, budgets.py
- top.png, bottom.png
- For background only: ../joint_chain/astra_review_r1.md, your earlier review of r1.

## Check
1. **Enumeration logic.** From the net list in make_pcb.py, trace TMAG INT → HCS74 CLK/D/Q/CLR → LVC1G97 → SCL_OUT.
   - Is the LVC1G97 configured as a 2-input AND, per its datasheet function table?
   - Does SCL_OUT stay low until this board's sensor has been readdressed and has fired its conversion INT?
   - Is there a way for INT to fire at power-up and open the gate early?
   - Is the INT_CONFIG_1 value the hub firmware must write correct?
2. **Pinouts.** Check every pin of U1–U4 and J1/J2 against the datasheets, including the MAX809R SOT-23 order and the SM04B-SRSS-TB pins / Qwiic order (1 GND, 2 3V3, 3 SDA, 4 SCL).
3. **MAX809R.** Is a 2.63 V threshold right for a 3.3 V switched rail? Will it release at the far end of a 6-board chain? Can it hold /CLR low long enough?
4. **Bus electrical.** SDA is passed straight through; each board re-drives SCL through the gate.
   - Any problem with the LVC1G97 driving SCL push-pull while the hub's SCL is open-drain?
   - Clock stretching: TMAG5273 doesn't stretch; confirm.
5. **Layout.** Decoupling placement, the Hall element position (+0.12, −0.40 mm offset), and anything JLC would reject.
6. **Anything else** that would make 15 boards useless.

## Answer format
A numbered list of findings. For each: severity (blocker / should-fix / note), what is wrong, the evidence (datasheet page, net name or line), and the exact fix. Then a one-line verdict: order as-is / order after fixes / do not order.
