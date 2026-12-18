<!-- worker: gpt-6.3-astra, workdir /Users/yl526/helpfulcad/mobile_manipulator/gello/pcb/hub_r2, 2026-12-14 19:27 -->
**DRC 0/0 · Via-in-pad 0/141 · Top-only assembly, 68 placements**

| IC | Final CPL | Exact EasyEDA source | Pin 1 |
|---|---:|---|---|
| U1 | 0° | C2934560 | Upper left |
| U2/U3 | 0° | C2827654 | Lower left |
| U4 | 180° | C141836 | Upper left |
| U5 | 0° | C84681 | Lower left |
| U6 | 270° | C411878 | Upper left |
| U7 | 90° | C411878 | Lower right |
| **U8/U9** | **180°** | **C282354** | **Upper left** |
| U10 | 0° | C580856 | Lower right |
| U11 | 180° | C580856 | Upper left |

**r2b complete.** Corrected U8/U9 lands to 0.85 × 0.40 mm, ±1.775 mm centres, 0.65 mm pitch. Verified all eight USB trace endpoints. Only U8/U9 rotations changed in the CPL. BOM unchanged.

**Files:** Updated `make_pcb.py`, `verify.py`, [DESIGN.md](DESIGN.md), PCB and fabrication exports. Created [easyeda_pads.csv](easyeda_pads.csv) and [JLC_ORDER_NOTES.md](JLC_ORDER_NOTES.md).

**Checks passed:** 285 pad entries, all IC rotation fits, Gerber ZIP readback, negative verifier tests and visual render inspection.

**Open:** JLC preview remains mandatory, especially U8/U9 tape orientation and U4/U5 lead overlap. Bench tests, firmware enforcement and full STEP solid validation remain unverified. The lightweight KiCad rebuild ran directly after the queue’s memory check was sandbox-blocked.

[Gerbers](hub_gerbers_r2.zip) · [CPL](CPL_jlc.csv) · [DRC](drc.rpt) · [Top render](top.png)

No commits, purchases or external actions.