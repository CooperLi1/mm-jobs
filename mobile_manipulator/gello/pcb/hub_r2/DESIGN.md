# GELLO pair hub r2b

**DRC 0 violations, 0 unconnected pads, 0 footprint errors. Via-in-pad 0 of 141.**
60 × 45 × 1.6 mm nominal, two copper layers, top assembly only. 68 placements in 28 BOM rows. **Hold assembly** pending the sourcing, placement and power-cycle checks below.

[PCB](hub_r2.kicad_pcb) · [Gerbers and drills](hub_gerbers_r2.zip) · [BOM](BOM_jlc.csv) · [CPL](CPL_jlc.csv) · [STEP](hub_r2.step) · [DRC](drc.rpt) · [Top](top.png) · [Bottom](bottom.png) · [Isometric](iso.png)

## r2b USB switches and placement

U8/U9 retain 74LVC2G66DP,125. The SOT505-2 lands now have 0.65 mm pitch, 0.85 × 0.40 mm pads and centres at ±1.775 mm (4.40 mm overall), per [Astra findings 1–2](astra_review_hub_r2a.md). The eight hand-routed USB connections end at the new pad centres. Updated summed track lengths in mm, including branches but excluding packages, pads and via barrels, are native P/N 41.75/39.56 and UART P/N 22.37/21.91. These supersede the r1 totals.

[IC sources, rotations and preview targets](JLC_ORDER_NOTES.md) · [Zero-degree pads](easyeda_pads.csv). Each source is the matching EasyEDA product record in the [local log](astra_review_hub_r2a.log). Coordinates are relative to the package head, scaled by 0.254 mm per unit with Y inverted. The checker matches symbol functions and pad numbers and tests all four quarter turns against the saved board. U1’s nine EP lands are compared by centroid to pad 19. Its CPL retains the body-centre correction. U4 and U5 have row-centre differences of 0.163 and 0.397 mm per side respectively, so their fits establish orientation only. For U8/U9 the library centres are ±1.778 mm. Only 180° fits, with 0.003 mm maximum residual. Verify the physical orientation in preview because the tape reference differs.

## Changed parts and sourcing

| Refs | Part | LCSC | Evidence and remaining checks |
|---|---|---|---|
| R29/R30 | 1 kΩ 1%, 0603WAF1001T5E | C21190 | r2a discharge resistors reuse the R12/R21/R23 part. Basic, 0603, 100 mW in the local Dec 9 snapshot. |
| R13–R16 | 2.2 kΩ 1%, 0603WAF2201T5E | C4190 | Basic, 0603, 100 mW, 4,650,609 in the local Dec 9 snapshot. Replaces 1 kΩ SDA and 1.5 kΩ SCL. |
| U10/U11 | LTC4311CSC6#TRPBF | C580856 | New, one per arm to assist rising edges. Exact SC70-6 symbol and numbered centres checked below. Extended. DFN C688094 would need a new land pattern. |
| C14/C15 | 100 nF, CC0603KRX7R9BB104 | C14663 | New local bypasses reuse r1's stocked Basic 0603 X7R 50 V part. |
| U4 | TLV62569DBVR | C141836 | KiCad 10 Regulator_Switching TLV62569DBV specifies SOT-23-5, EN/GND/SW/VIN/FB as laid out. |
| L1 | SWPA4018S2R2MT, 2.2 µH | C50543 | KiCad Sunlord SWPA4018S family land, 4 × 4 × 1.8 mm body. [unverified] Saturation, ripple and vendor land tolerances. |
| F1 | Littelfuse 1206L075/13.2WR | C207036 | 1206 fuse on Fuse_1206_3216Metric. [unverified] Manufacturer land, hot hold and trip curve. |
| U6/U7 | TPS2553DRVR-1 | C411878 | TI DRV0006A WSON-6, 2 × 2 mm, 0.65 pitch, grounded EP. Retained provisionally per brief. LCSC NRND per brief, TI package addendum lists Active. [unverified] Stock. |
| U8/U9 | 74LVC2G66DP,125 | C282354 | Dual switch. SOT505-2, revised lands above. [unverified] Suffix availability. Some DP variants are reported discontinued. |
| R18/R19 | 22 Ω 1%, 0603 | C23345 | USB series resistors use R_0603_1608Metric. [unverified] Code, tolerance and JLC Basic classification are candidates from the brief. |

[Local JLC inventory](../../../electrical/kicad/v2_e1/out/lcsc_live_2026-12-09.txt) confirms C4190 and C14663. [Local sourcing note](../LCSC_CODES_found_1215.md) records about 180 C580856 [E]. No matching bought accelerator was identified locally. The other six codes follow the [handoff](BRIEF.md). Matching the intended package to a KiCad footprint does not establish the supplier code. **[unverified]** Independent supplier mapping of those six rows, present stock, lowest price, lifecycle and PCBA eligibility. No external lookups or transactions.

## Arm circuit and pin check

Use four-wire 1:1 Qwiic cables with joint_chain_r2. Pin 1 is GND, 2 supply, 3 SDA, 4 SCL. The side-entry SH ports mate outward. Connect unpowered. Do not connect the r1 GH joint chain directly.

| Port | Supply | SDA, pull-up | SCL, pull-up | Control |
|---|---|---|---|---|
| J3 left arm | ARM_L | DAT_L IO5, R14 | CK_L IO4, R13 | IO0 → U6, U10/C14 |
| J4 right arm | ARM_R | DAT_R IO7, R16 | CK_R IO6, R15 | IO1 → U7, U11/C15 |
| J5 left Nunchuk | 3V3 | SDA_L IO3, R10 | SCL_L IO2, R9 | Always on, 4.7 kΩ |
| J6 right Nunchuk | 3V3 | SDA_R IO8, R20 | SCL_R IO10, R11 | Always on, 4.7 kΩ |

Both 2.2 kΩ resistors, VCC, ENABLE and bypass pad 1 are on the corresponding arm switch output. The accelerator taps both lines in parallel. No extra bus bias or external accelerator. U10 and U11 are 5.91 and 9.63 mm from J3 and J4 footprint origins respectively. Each VCC pad centre is 1.60 mm from its bypass supply pad. Ground pads 2 and 5 share a short trace with a via between the rows.

**Pin reference.** [ADI LTC4311, 4311fa, p. 2, Pin Configuration, SC6 package TOP VIEW diagram](https://www.analog.com/media/en/technical-documentation/data-sheets/4311fa.pdf#page=2), as transcribed in [local Astra review, finding 2](../joint_chain_r2/astra_review_r2.md). That review caught an incorrect provisional pin assignment in both generator and checker. Both were corrected before the final build. Independently parsed the C580856 symbol and footprint in the [saved JLCEDA/EasyEDA Official Library record](../joint_chain_r2/astra_review_r2.log) (search for 4789825752f8435db3318a7c2056bbcf). Compared all twelve saved board pad functions and centres against it. **[unverified]** Direct inspection of the original PDF and application figure was unavailable locally. The pin citation is via the review.

| Pin | Function | U10 | U11 | Unrotated KiCad x,y mm |
|---|---|---|---|---|
| 1 | VCC | ARM_L | ARM_R | −0.95, −0.65 |
| 2 | GND | GND | GND | −0.95, 0 |
| 3 | ENABLE | ARM_L | ARM_R | −0.95, +0.65 |
| 4 | BUS2 | DAT_L | DAT_R | +0.95, +0.65 |
| 5 | GND | GND | GND | +0.95, 0 |
| 6 | BUS1 | CK_L | CK_R | +0.95, −0.65 |

KiCad SOT-363_SC-70-6 has pad 1 upper left. The C580856 library has it lower right, so the CPL adds 180°. U10 has pin 1 lower right (CPL 0°) and U11 upper left (CPL 180°). KiCad pads are 0.65 × 0.40 mm vs library 0.60 × 0.42 mm at matching centres to 0.001 mm.

## Power cycling and firmware

**No quick output discharge.** [TI SLVS841G, p. 3 Table 4-1 and p. 4 Fig. 5-2](../../../electrical/datasheets/ti_tps2553/tps2553.pdf) distinguishes TPS2553DRVR-1 (active high, latch off) from TPS25530DRVR-1 (also has QOD). Plain TPS2553DRVR C138719 is auto-retry without QOD and is excluded as an alternate. Pads 1–6 are OUT, ILIM, FAULT open, EN, GND, IN. EP 7 is grounded. The r1 DRV land uses 0.45 × 0.30 pads on 1.95 mm row centres and a 1 × 1.6 EP. R7/R8 pull EN down, R27/R28 set the limit at 200 kΩ, about 135 mA nominal [E].

**r2a discharge.** R29 connects U6 OUT (ARM_L) to GND and R30 connects U7 OUT (ARM_R) to GND. With about 9 µF per chain plus 1 µF at C9/C10 and 100 nF at C14/C15, allow 10–15 µF total per arm [E]. Using only the 1 kΩ bleed gives τ ≈ 10–15 ms [E]. At 15 µF and 1.01 kΩ, 5τ = 75.75 ms and the time from 3.465 V to 0.3 V is τ × ln(3.465/0.3) ≈ 37 ms [E] without backfeed.

**Firmware and bench gate.** Hold both ENs low on reset. **Before switching an arm off**, release its SDA/SCL pins to high impedance (IO4/5 left, IO6/7 right). Disable internal pulls and external JTAG and keep the pins released throughout shutdown. A driven high feeds the 1 kΩ bleed through a 2.2 kΩ pull-up. One high holds the rail at 1.03 V [E], two at 1.57 V [E]. Waiting longer cannot clear this backfeed.

Then drive the corresponding EN low for **≥200 ms**. Scope joint six relative to its local ground on each fully cabled arm. Require **<0.3 V by 200 ms and until re-enable**. If it stays high, investigate signal backfeed and leakage. Verify MAX809R reset and wait **≥600 ms after the rail stabilizes** before enumeration. [unverified] Firmware enforcement and physical tests.

**TLV62569 budget.** Each enabled arm adds 3.3 mA and 10.9 mW at 3.3 V (3.5 mA and 12.1 mW at +5% supply and −1% resistance). The [r1 six-joint-per-arm allowance](../hub_r1/DESIGN.md) rises from 484 to **490.6 mA [E]** with both arms on, about 25% of U4's 2 A output rating. Each switch carries 54 + 3.3 = 57.3 mA [E]. The bleed current stays on the hub. Accelerator and radio peaks, startup, thermal margin and USB input limits still need measurement.

Bring up one arm at a time. Follow the [joint sequence](../joint_chain_r2/DESIGN.md) and [review findings 5–8](../joint_chain_r2/astra_review_r2.md). Keep sensors in standby, clear and verify POR, assign addresses before enabling conversion interrupts, never use SCL interrupts. Check all six IDs at 0x40–0x45 and no responder at 0x35. Suppress motion and restart the affected arm on reset, later POR, stale samples, timeout or enumeration fault.

[E] At 3.3 V and 0.4 V low, 2.2 kΩ draws 1.32 mA, or 1.41 mA at +5% supply and −1% resistance, below the [2 mA sensor limit](../joint_chain/astra_review_r1.md). Passive rise at 295 pF is 550 ns, above 300 ns. [unverified] Measure assisted SDA and SCL rise/fall, ACK low, setup/hold, overshoot, ringing and clock contention on the full chain at first and last joints. Verify both switch enables, cold starts, interrupted starts, brownouts and faults. Recheck minimum remote rail under BLE and accelerator transients. The [joint budget](../joint_chain_r2/budgets.py) estimates 3.004 V at joint six for a 3.10 V port [E].

## USB bench checks

All tests remain open. See [Astra findings 3–6](astra_review_hub_r2a.md).

1. **Supply.** Use a known 5 V source authorized for **≥1 A** on each port tested. Either host can carry the entire load. The board neither measures CC current advertisement nor guarantees sharing. At 4.0 V into the buck and 85% efficiency, allow 482 mA [E] including one ATTACH divider, before peaks. Measure cold inrush, hot PTC drop, BLE peaks and simultaneous arm startup.
2. **Leakage.** Power J1 alone, then J2 alone. Repeat hot. On the inactive port measure VBUS, ATTACH and D+/D−. Require ATTACH **<0.8 V** and no unintended attachment. About 533 µA [E] through the 1.5 kΩ lower resistor reaches that limit. If it fails, revisit reverse blocking and VBUS detection before acceptance.
3. **Switches.** Scope both ATTACH edges during insertion and removal. The divider follows VBUS and may exceed the 10 ns/V control transition limit at 3.3 V. Switch resistance also adds to the native port’s 22 Ω series resistors. Repeat plug/unplug and enumeration with both plug orientations on each port, then with both hosts connected in either order. Sustain simultaneous transfers and check for errors, spurious attaches, resets or disconnects. A passing bench run cannot establish timing compliance outside the limit. If needed, use a fast VBUS detector or a USB switch rated for slow enables.

## Retained r1 decisions

The [r1 design](../hub_r1/DESIGN.md) remains the detail reference for unchanged subsystems. The external accelerator BOM, passive joint values, switch discharge assumption and 0.5 s startup delay are superseded.

- Keep both independent Nunchuk buses, open drain, 100 kHz initially, bounded stretch and per-bus recovery. Preserve IO2/8/9 strap highs. Disconnect controllers for flashing if necessary. Check boot with stuck-low devices.
- Keep WROOM, antenna overhang and keepout, RESET/BOOT, UART, dual USB-C ports, HRO lands, reverse blocking, fuse, buck, ESD and host attachment switches. Size each host supply for the entire load. [unverified] USB current authorization, hot PTC drop, converter margin, radio peaks, host isolation, signal integrity and RF performance.
- Keep the four Ø3.2 mounting holes at (4,4), (56,4), (4,41), (56,41) mm from upper left. Check overmoulds, antenna clearance, cable exits and retention. J1/J2 still use GCT USB4105 proxies for 3D only. HRO copper, BOM and placement remain unchanged.
- Keep r1 body-centre corrections. Use the r2b IC rotations above. [unverified] Review all polarities and rotations in the actual assembly preview, especially U6–U9, pin 1 on both accelerators, SH direction, WROOM, buttons, EP paste, USB shell tabs and slot tolerances.

## Build and evidence

Run `bash build.sh` here for KiCad 9 Python generation and KiCad 10 refill, DRC and exports. Use `bash build.sh --export-only` for an existing PCB. `python3 -B verify.py` checks the exports, writes the CPL and verifies ZIP readback. The old supplied hub_r1.kicad_pro is unused. [Build log](export.log) · [Routing counts](route_result.json) · [Independent checker](verify.py).

- 285 pad entries match, including R29/R30, both accelerator grounds, NC, duplicate tabs and paste windows. Injected tab numbering fault detected. Both pours filled. Rules and ignored checks inherited from r1, see [project](hub_r2.kicad_pro) and DRC report.
- 141 distinct Ø0.30 drills with Ø0.60 rings vs 266 front paste, 272 front mask, 16 rear mask and zero rear paste apertures. Zero intersections or tangencies using conservative aperture rectangles. Minimum nominal drill gap 0.265 mm, ring gap 0.115 mm. [unverified] Fabrication tolerances.
- Verified outline, four M3 holes, four USB peg holes, eight plated slots and HRO mask/paste geometry. ZIP readback matches nine Gerbers and two drills byte for byte. BOM and positions match r2a byte for byte. Only U8/U9 change in the CPL (270° to 180°). Only their lands, USB, ATTACH and local 3V3 routing and nearby ground stitching changed. Ground-fill XOR outside the switch area showed only rounding slivers below 0.00000004 mm² each. Both silkscreens say r2b. Export filenames retain r2.
- All 68 refs in BOM, exported positions, CPL and STEP. STEP numeric reference check passed. Inspected all three renders. KiCad printed wx initialization and StepReaderData diagnostics. [unverified] Full solid validation and enclosure fit.
- [unverified] No schematic ERC or schematic parity, physical tests, assembly preview or independent review of the final reroute. This is an engineering handoff.
