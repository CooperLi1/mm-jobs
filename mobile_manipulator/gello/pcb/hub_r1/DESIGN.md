# GELLO hub r1 · one board per pair

**Engineering build. Hold the assembly order.** This is the Qwiic replacement for r0. The requested passive pull-ups conflict with the joint sensor guarantee in a newer review. Resolve that, the blank sourcing rows, placement preview and qualification gates below before release. No schematic. The connectivity source is [make_pcb.py](make_pcb.py). The independent table in [verify.py](verify.py) checks its saved output.

## Cables and GPIO

Use 1:1 four-conductor Qwiic / STEMMA QT cables. All four ports have pin 1 GND, 2 supply, 3 SDA, 4 SCL. MP anchors are grounded. The **SM04B-SRSS-TB(LF)(SN) is side-entry**, as confirmed by the KiCad SH horizontal footprint and [local sourcing note](../LCSC_CODES_found_1215.md). The top-entry part is BM04B and has a different land. I followed the specified SM04B MPN. J3/J5 mate from the left and J4/J6 from the right, parallel to the board. The housing mouths sit 0.825 mm inboard by the library Fab outline. Keep the sides open.

| Header | Pin 2 | Pin 3 · SDA | Pin 4 · SCL | Pull-ups SDA / SCL | Enable |
|---|---|---|---|---|---|
| J3 L ARM | ARM_L | DAT_L IO5 | CK_L IO4 | R14 1k / R13 1.5k to ARM_L | U6 via IO0 |
| J4 R ARM | ARM_R | DAT_R IO7 | CK_R IO6 | R16 1k / R15 1.5k to ARM_R | U7 via IO1 |
| J5 L NUNCHUK | 3V3 | SDA_L IO3 | SCL_L IO2 | R10 / R9 4.7k | always on |
| J6 R NUNCHUK | 3V3 | SDA_R IO8 | SCL_R IO10 | R20 / R11 4.7k | always on |

The Nunchuks use separate buses to Adafruit #4836 adapters at address 0x52. Use open-drain, start at 100 kHz, bound clock stretching and recover each bus independently. With 4.7k alone the 1 µs rise limit corresponds to ~251 pF [E]. Check adapter pull-ups, cable capacitance, clones and boot with each device, including stuck-low tests. Cable sourcing, retention, strain relief, bend sweeps and adapter fit [unverified]. Connect unpowered. The connectors are interchangeable mechanically. Label leads at both ends.

**Joint compatibility.** [joint_chain r1](../joint_chain/hub_changes.md) uses GH and a different pin order. Never connect it pin-for-pin. The new [r2](../joint_chain_r2/BRIEF.md) uses this board's Qwiic pin map and replaces the r1 long-low enumeration. Use the matching firmware. Keep both ENs low and all four bus GPIOs released, internal pulls off, until the source and software are ready. Disable external GPIO JTAG on IO4–7. Start one arm at a time. Require full rail discharge before restarting, allow ≥1 s off and 0.5 s settling [E]. Verify all six expected addresses before streaming. On resets, timeouts, bus faults or stale samples, invalidate commands and cycle the affected rail. Test watchdog reset independently of power-on reset. Verify GPIO defaults and absence of parasitic power on both cables.

**SDA release blocker.** R14/R16 follow this hub's brief and hub_changes.md. [Subsequent Astra review §1](../joint_chain/astra_review_r1.md) cites TMAG5273 rev C pp. 5–6, 10. At 3.3 V, 0.4 V low, 1k demands 2.9 mA vs 2 mA guaranteed. At 295 pF [E] and 300 ns the maximum passive R is 1.20k, below the 1.45k minimum for sink current. Reducing the clock alone cannot fix this. For r2, change R13–R16 to 2.2k (C4190) and add an LTC4311 on each switched bus. A potential no-layout-change option is one inline Qwiic accelerator per arm at the hub [unverified]. Check its own pull-ups in parallel, enable, leakage, capacitance and switched power. No accelerator is fitted on this board. Confirm the exact part pinout before integrating one. For 2.2k alone the rise estimate is 550 ns. Probe first/last ACKs, VOL, setup/hold, skew and ringing on the complete harness. Requalify far-end voltage and supervisor release. Verify r2 enumeration at speed before enabling motion.

## Module and strapping

U1 pins 1–9 are 3V3, EN, IO4, IO5, IO6, IO7, IO8, IO9 and GND. Pins 10–19 are IO10, IO20 (RXD from U5.2), IO21 (TXD to U5.3), IO18 (USB D−), IO19 (USB D+), IO3, IO2, IO1, IO0 and GND EP. U5 V3 and VCC share 3V3 with separate local bypasses. SW1 resets EN (10k and 1 µF). SW2 grounds BOOT.

| Strap | External bias at reset | Role |
|---|---|---|
| IO2 | 4.7k high, J5 SCL | Keep high as recommended |
| IO8 | 4.7k high, J6 SDA | High required for joint download mode |
| IO9 | 10k high | Normal flash boot. Hold low through reset for download with IO8 high |

Based on [local Astra finding 11](../../calc/astra_review_arm_electronics_1215.md), which cites Espressif ESP32-C3-WROOM-02 datasheet p. 13, and the local KiCad module definition. The Espressif PDF itself was unavailable locally. Independent direct datasheet verification, strap hold times and BLE peak [unverified]. Disconnect both Nunchuks if flashing fails. Neither controller may assert low at reset. Check ROM behaviour and transient pin states before deploying.

## Power

J1 native and J2 UART VBUS feed D1/D2 B5819W cathodes at VIN, then F1 750 mA hold PTC and U4. One source must handle the full load. Assume no sharing. The larger PTC avoids relying on r0's 500 mA cold hold rating at peak. Recheck hot derating, fault clearing, leakage, cable rating and trip curve. Upstream current limiting is required.

| 3V3 load | Peak allowance [E] |
|---|---:|
| 12 joints × 8 mA | 96 mA |
| Arm bus overhead × 2 | 12 mA |
| ESP32-C3 radio and core | 350 mA |
| CH340C | 12 mA |
| Two Nunchuks × 2 mA | 4 mA |
| LED, pulls, switches and margin | 10 mA |
| **Total** | **484 mA** |

The 350 mA figure is a conservative planning allowance from r0. Actual BLE peak remains unmeasured. Seven boards per arm give 500 mA [E]. Using 30 mA per handle as in hub_changes raises that case to 556 mA [E]. At 4.0 V into the buck, 3.33 V out and 85% efficiency [E], input current is 474 / 490 / 545 mA before attachment dividers and inrush. Each connected VBUS divider adds 2 mA at 5 V. Require a regulated 5 V source authorized for ≥1 A [E] with ≥4.75 V at the receptacle under load. Allow 0.50 V diode drop and 0.25 V for PTC and copper [E]. Verify ≥4.0 V at U4 during load steps. At 0.55 A the diode dissipates up to 0.28 W under that model and buck loss is ~0.33 W at 556 mA. Measure hot operation. USB default current, preconfiguration, suspend, inrush and phone OTG compliance are open. No PD negotiation or CC current measurement. Do not assume a second supply forces current away from a phone.

U4 is a TLV62569DBVR synchronous 2 A buck candidate. The installed KiCad 10 Regulator_Switching symbol inherits TLV62568DBV, pins EN, GND, SW, VIN, FB. EN to input. With a 0.6 V reference [E], R25/R26 give 0.6 × (1 + 100/22) = 3.327 V. Assuming ±2% reference and ±1% resistors gives 3.208–3.450 V before ripple and load regulation [E]. L1 is 2.2 µH shielded. C1 and C2 are 10 µF and 22 µF ceramic. Confirm operating range, feedback, stability, DC-biased capacitance, ripple, saturation and layout against exact vendor data [unverified]. The snapshot's TPS563201 starts at 4.5 V and its AMS1117 has excessive dropout. Neither covers this model. No verified cheaper Basic/Preferred choice found locally. C4 and C3 positive pad centres are ~2.1 and 3.7 mm from U1.1. A wide back-layer feed and paired vias link the buck to the module.

U6/U7 use **TPS25530DRVR-1**, active-high, latch-off, quick output discharge. The ordinary TPS2553DBVR lacks discharge. See [TI SLVS841G](../../../electrical/datasheets/ti_tps2553/tps2553.pdf) device comparison, Fig. 5-1, §6, §9 and DRV0006A layout. Pins 1–7 are OUT, ILIM, FAULT (unused open drain), EN, GND, IN and grounded thermal pad. R7/R8 are 10k pull-downs. R27/R28 are 200k ±1% to ground. Equations 1–3 give 135 mA nominal, ~115–159 mA corners [E], slightly above the 150 mA upper target. QOD typical 33 Ω at 3.3 V. C7/C8 bypass IN and C9/C10 bypass OUT. At 54 mA per six-board arm and 0.25 Ω [E] allow 14 mV switch loss. Require ≥3.10 V at the connector and measure the last joint with the actual harness. A 2 ms ramp into 12 µF adds 20 mA [E]. Verify rise time, capacitive startup, discharge, short trip, latch reset and lack of backfeed under all plug combinations.

## USB and mechanical

The two USB-C mouths face +Y, 12 mm apart. Check both overmoulds together before cutting a panel. [HRO TYPE-C-31-M-12 C165948](../../../electrical/datasheets/hroparts_type_c_31_m_12/lcsc_C165948.pdf), p. 1, component-side PCB layout, dated 2020-12-08, local copy saved 2026-12-08, MD5 d7cb32fe49c6c79c01e52a870fc9ecd9. This copy agrees with Astra #8. Latest vendor revision [unverified]. Dimensions in mm relative to each connector centreline, measured inward from y=45.

| Item | Land or drill | Centre X offsets | Inward distance |
|---|---|---|---|
| Two NPTH pegs | Ø0.60 | ±2.89 | 5.79 |
| Eight signal lands | 0.30 × 1.14 | ±0.25, ±0.75, ±1.25, ±1.75 | 6.86 |
| Paired VBUS and GND feet | 0.60 × 1.14 | ±2.40 and ±3.20 | 6.86 |
| Rear shell slots | 0.60 × 1.70 plated, 0.90 × 2.00 land | ±4.325 | 6.29 |
| Front shell slots | 0.60 × 1.40 plated, 0.90 × 1.70 land | ±4.325 | 2.11 |

The 1.64 rear pad edge to peg minus 0.50 gap gives 1.14. Shell spacing is 8.65 × 4.18. Signal row left-to-right B8 A5 B7 A6 A7 B6 A8 B5. SBU floats. The nominal nearest NPTH-to-land gap is 0.20, so the board uses a 0.20 hole clearance rule. Verify tolerance and 0.15 slot annular ring with the fab. The assembly uses a proxy model described below. Body front from drawing projects ~0.49 past the edge (6.28 − 5.79).

Each CC gets its own 5.1k Rd. U2/U3 are TECH PUBLIC USBLC6-2SC6, [local pin check](../../../electrical/datasheets/techpublic_usblc6/SOURCES.txt). Pin 5 returns to its own VBUS. R18/R19 are 22 Ω at U1. Hand-routed data traces stay on top from A contacts to receivers. J2's duplicate B7 contact crosses on the back with two vias behind the contact row. Check both cable orientations, return-plane discontinuities and eye quality. Summed routed segment lengths in mm (including branches, excluding pads, package and via barrels) are native P/N 42.38/40.31 and UART P/N 23.16/22.54. These totals do not represent per-orientation propagation lengths. No controlled-impedance or length-match certification.

U8/U9 are additional 74LVC2G66DP dual SPST candidates for independent USB attachment (Astra #12). KiCad 10 74xGxx symbol gives paths 1–2 and 5–6, active-high enables 7/3, GND 4 and VCC 8. The 1k / 1.5k dividers give 0.60 × raw VBUS (2.85 V at 4.75 V). They also bleed leakage from the OR diodes. This is an approximate presence gate, without a precision threshold or debounce. Check the exact DP drawing, powered-off protection, leakage with the other host powering the hub, VIH/VIL, channel capacitance, RON and USB full-speed behaviour before release. Do not assume the two hosts have isolated grounds.

Nominal 60 × 45 × 1.6 PCB, two copper layers, top assembly. Four Ø3.2 NPTH at (4,4), (56,4), (4,41), (56,41), origin upper left. Replace the r0 mounting pattern in the parent CAD. No enclosure changes made. Only USB shell anchors are plated slots. Confirm JLC assembly of those tabs and paste process. The WROOM antenna overhangs by 6 mm, with the footprint all-copper keep-out retained. Keep metal, cables and enclosure away from the antenna. U1 EP uses its original nine paste windows and external stitching instead of internal open holes. Confirm RF and thermal performance.

## Assembly handoff and remaining checks

- [BOM_jlc.csv](BOM_jlc.csv) matches the requested passive r1 build. [BOM_r2_requires_external_accelerators.csv](BOM_r2_requires_external_accelerators.csv) is a mutually exclusive **test variant** for the [new joint r2 plan](../joint_chain_r2/DESIGN.md). R13–R16 all become 2.2k. Use the same CPL and copper. The alternate still requires an external switched-rail LTC4311 Qwiic module per arm beside the hub. It is absent from the assembly CSV. Locate and verify an off-the-shelf module without extra pull-ups, account for the extra cable and measure both clocks and data before acceptance. At +5% rail, −1% resistance, VOL 0.4 V, expect 1.41 mA static [E]. No qualification of that variant or physical module. The r2 estimate at 3.10 V port leaves only 3.004 V at joint six before extra cable and accelerator losses [E].
- [Local JLC snapshot](../../../electrical/kicad/v2_e1/out/lcsc_live_2026-12-09.txt) covers 100 nF, 1/10/22 µF and 1/1.5/2.2/4.7/10/22/100/200 kΩ. Chose stocked Basic matches for these footprints. The 22 µF 1206 gives a 25 V part with more bias headroom [E]. [r0 BOM](../hub/BOM_r0.csv) supplies U1, U5, D1–3, SW1/2 and 0603 5.1k. Local C165948 drawing and C160404 sourcing note above cover connectors. C2827654 replaces the r0 ESD cross because the repo has a verified numbered pad fit and pinout for it. No compatible bought substitute was identified in the reviewed GELLO files. Reuse the Nunchuks, supplied adapter choice and standard Qwiic leads. Live stock, current lowest price, Basic/Preferred status and PCBA eligibility [unverified].
- **Six blank LCSC fields [unverified]** — R18/R19 22 Ω 0603 ±1%, U8/U9 74LVC2G66DP TSSOP-8, F1 1206L075/13.2, U4 TLV62569DBVR, L1 SWPA4018S2R2MT and U6/U7 TPS25530DRVR-1. Confirm exact suffix, footprint, ratings and JLC availability. Never substitute C55266 for U6/U7. Confirm TS-1187-1526 contact orientation against the TL3342 pattern, WROOM EP stencil and shell plating.
- [CPL_jlc.csv](CPL_jlc.csv) uses Gerber origin, +Y up and all top. Body-centre corrections from Fab outlines are U1 +3.10 Y, left SH −0.45 X and right SH +0.45 X. J1/J2 remain at body centres. [E2 placement data](../../../electrical/kicad/v2_e2/jlc_origin_offsets.csv) supports C2827654 +270° and provisionally HRO 0°. U4 +180° and U5 +270° follow [repo conventions](../../../electrical/kicad/tools/jlc_assembly_any.py). U6–9 +270° [E] use the SOIC pin-one convention. U1 and D1–3, buttons and SH use the library orientation [E]. Check **every** offset and polarity in the exact part preview. U1 antenna points up, D1/D2 stripes left, D3 cathode right, U6 pin 1 upper left, U7 lower right. No placement preview performed.
- Mechanical models use the installed libraries. KiCad 9 lacks the SH model, so the generator references the KiCad 10 SH with a −0.10 local Y shift matching joint r2. Neither installation has the HRO model. **J1/J2 STEP and PNG only** use GCT USB4105-xx-A proxies (8.94 × 7.35 Fab, 5.78 peg spacing, 8.64 tab spacing). HRO artwork, BOM and CPL are unaffected. No enclosure-fit, interference, vendor solid or insertion-force verification.

## Rebuild and evidence

Run `bash build.sh` here. It invokes KiCad 9 Python with the local [router](autoroute.py), then KiCad 10 CLI for zone refill, save, DRC, artwork, separate drills, positions, STEP and views. `bash build.sh --export-only` re-exports a saved board. Keep the project file beside it. `python3 -B verify.py` checks the existing exports, writes the CPL and test BOM, and packs and reads back [hub_gerbers_r1.zip](hub_gerbers_r1.zip). Rerun the full build after changing the generator.

- [DRC](drc.rpt) after refill — zero violations, zero unconnected, zero footprint errors. Both planes filled. Geometry rules 0.20 mm track/clearance, 0.20 hole to copper, 0.50 copper to outline. Board rules and ignored categories are visible in the report and project. No schematic ERC or schematic parity test.
- 265 pad entries checked, including NC, repeated tabs, thermal pad and stencil windows. A deliberately altered MP number failed the comparison in memory. Four M3 NPTH, four Ø0.60 pegs and eight plated slots checked from drill coordinates. HRO centres and sizes checked in front mask and paste. ZIP contains nine Gerbers and two drills.
- **134 distinct Ø0.30 vias, Ø0.60 copper. Zero intersections or tangencies** with 246 front paste flashes, 252 front mask flashes or 16 rear mask flashes. Rear paste empty. KiCad Gerber aperture bounding boxes conservatively include rounded corners. Minimum nominal drill clearance ≥0.265 mm and annulus clearance ≥0.115 mm. This includes same-net and EP locations. No fabrication tolerances applied.
- 62 placements matched across BOM, exported positions and [STEP](hub_r1.step). Inspected [top](top.png), [bottom](bottom.png) and [iso](iso.png). KiCad emitted a wx startup diagnostic and StepReaderData unresolved-reference messages while rendering. STEP numeric reference check passed. Full B-rep validation [unverified].
- No web, vendor interaction, physical tests, independent post-layout Astra review or changes to other designs. Parent review and the above release gates remain open.
