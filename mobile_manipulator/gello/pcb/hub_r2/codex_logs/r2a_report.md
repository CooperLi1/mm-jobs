<!-- worker: gpt-6.3-astra, workdir /Users/yl526/helpfulcad/mobile_manipulator/gello/pcb/hub_r2, 2026-12-14 19:13 -->
**DRC 0/0. Via-in-pad 0/141.** Both resistors are on top, beside their respective switch outputs.

| Ref | Connection | Position (mm) |
|---|---|---|
| R29 | U6 ARM_L → GND | 10.8, 8.6 |
| R30 | U7 ARM_R → GND | 48.1, 11.2 |

Both reuse C21190, 1 kΩ 0603 1%. All 66 existing placements remain unchanged.

**Power:** 490.6 mA total [E], within the TLV62569’s 2 A rating. Firmware off time ≥200 ms documented.

**Updated:** Generator, checker, [DESIGN.md](DESIGN.md), PCB, BOM, CPL, Gerbers, STEP, renders and build reports. All 285 pad checks passed. All 68 placements verified.

**Open:** Bench confirmation of <0.3 V at each far-end rail before restart. Full STEP solid validation remains unverified due to existing KiCad reader warnings.

No commits or external actions.