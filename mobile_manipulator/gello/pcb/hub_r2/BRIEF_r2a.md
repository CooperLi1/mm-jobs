# Task: hub r2a, one small change to r2, in this folder only (gello/pcb/hub_r2/)

**Change.** Add a bleed resistor on each switched arm rail: 1 kΩ 0603 1% (a JLC Basic part, e.g. C21190, which is already in the BOM), from ARM_L to GND and from ARM_R to GND, next to U6/U7 OUT.

**Why.** TPS2553DRVR-1 has no quick output discharge. The joint chain carries about 9 µF and almost no load in standby. The MAX809R supervisors on the joint boards then need the rail to fall near 0 V before the next power-up, or the enumeration latches will not reset.
- With 1 kΩ: τ ≈ 10–15 ms, and 3.3 mA per arm while it is on. Check that this is within the TLV62569 budget in DESIGN.md.
- Update DESIGN.md: firmware off time ≥ 200 ms (5τ plus margin), and confirm on the bench that the far-end rail is below 0.3 V.

**Build.** Rebuild with r2's flow. Keep DRC at 0/0, keep the via-in-pad check at 0, keep everything one-sided, and leave all other placements unchanged where possible. Update BOM, CPL, STEP and the renders.

**Report.** Start with DRC, the via-in-pad count and where R29/R30 went. Keep it short. No commits, carts or quotes.
