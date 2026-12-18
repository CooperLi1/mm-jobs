# Task: joint board r2a = small fixes to r2, in this folder only (gello/pcb/joint_chain_r2/)

Read `astra_review_r2.md` (an independent review of your r2) and `DESIGN.md`, including the "Handing-agent note" at the end. Then apply the fixes below. Rebuild with `bash build.sh` and keep DRC at 0 violations and 0 unconnected pads. Do not touch the copper unless a fix needs it.

1. **U4 = UMW MAX809R, LCSC C347370** (2.63 V, push-pull, active-low, SOT-23: 1 GND, 2 /RESET, 3 VCC).
   - Put it in make_pcb.py and verify.py so a rebuild keeps it: value, LCSC code, and drop the `ref == 'U4'` blank-code exception.
   - Use a SOT-23-3 proxy for its rotation (or its own EasyEDA footprint C347370 if you can read it).
   - BOM_r2.csv, CPL_r2.csv and positions.csv must agree after the rebuild.
   - Fix the order of verify.py so it checks everything before it opens the CPL for writing (review #3).
2. **CPL rotations for U1 and U3** (review #1). Astra read the JLCEDA library footprints for C3716049 and C128411: pin 1 is bottom right at 0°, and this PCB needs it upper left.
   - Derive both rotations from those exact footprints, not from the C2827654 proxy. Astra expects **180°**.
   - Re-check every other CPL row the same way, where you can get the part's own footprint, and record each row's source in DESIGN.md.
3. **Spacer** (review #4). Arm rev6j (`../../cq/leader_arm.py`) already extends the lid bosses down to the board, so the board back sits at 29.0 and the front at 27.4.
   - Update DESIGN.md: **no spacer with the rev6j lid.**
   - Give the Hall gap and field estimate for that stack. Astra gets 3.33 mm and ~43.9 mT; a 1.5 mm spacer on top of that would saturate the sensor.
4. **Firmware notes** in DESIGN.md (reviews #5, #6, #7).
   - Wait at least 600 ms after the rail is up (MAX809R release time is up to 560 ms).
   - Keep sensors in standby during enumeration and never use sleep. Write the new address before enabling INT_CONFIG_1 = 0xA4.
   - Write 0x10 to register 0x18 to clear POR, and confirm it cleared.
   - Never use SCL interrupt modes. Scope both sides of R3.
   - Any later POR means a full restart of that arm.
5. **Panelization note** (review #9). The board edges at the connectors must be routed, not V-cut, with breakaway tabs on the other edges. Say so in DESIGN.md and put it in the JLC order notes.

## Report
Start with DRC / unconnected, the final CPL table (ref, rotation, source) and the BOM. Keep it short. No commits, carts or quotes.
