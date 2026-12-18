# GELLO joint chain r2a

**Prototype. Hold fabrication and assembly.** The 13 fitted parts go on the magnet-facing front. Each board is identical and needs no flashing, address straps or nonvolatile ID. The hub assigns addresses in physical order. This assembly revision keeps the r2 copper, silkscreen and export filenames. Confirm the header lands, panel plan, JLC placement preview and hub compatibility before ordering. [E] denotes an estimate or assumed datum. [unverified] identifies an outstanding check.

[KiCad PCB](joint_chain.kicad_pcb) · [STEP](joint_chain.step) · [BOM](BOM_r2.csv) · [CPL](CPL_r2.csv) · [Gerbers and drills](joint_chain_gerbers_r2.zip) · [JLC order notes](JLC_ORDER_NOTES.md) · [DRC](drc.rpt) · [Front](top.png) · [Back](bottom.png)

![Front of the joint board, IN at left and OUT at right](iso.png)

## Wiring and latch operation

The [r1 review](../joint_chain/astra_review_r1.md) and [r2 review](astra_review_r2.md) supply the pin, timing and register references below. The links identify the underlying datasheets. This pass used local evidence only.

| Net | Connected pads |
|---|---|
| GND | J1.1, J2.1, all four MP tabs, U1.2, U1.3 TEST, U2.7, U2.11, U2.12, U3.1, U3.2, U4.1, C1/C2/C3/C6/C7 pad 2, TP3 |
| 3V3 switched by hub | J1.2, J2.2, U1.4, U2.2 D, U2.4 /PRE, U2.10, U2.13, U2.14, U3.5, U4.3, C1/C2/C3/C6/C7 pad 1, R5.1, TP4 |
| SDA | J1.3, J2.3, U1.6, TP2 |
| SCL_IN | J1.4, U1.1, U3.3 A, TP1 |
| INT active low | U1.5, R5.2, U2.3 CLK, TP5 |
| RESET_N | U4.2, U2.1 /CLR |
| OPEN | U2.5 Q, U3.6 C, TP6 |
| DRIVE | U3.4 Y, R3.1 |
| SCL_OUT | R3.2, J2.4, TP7 |
| Separate NC outputs | U2.6 /Q, U2.8 /2Q, U2.9 2Q |

U1 is TMAG5273A1QDBVR. The SN74HCS74DR captures a one on the rising edge of INT after the active-low conversion pulse. R5 pulls INT up through 10 kΩ. Once set, Q stays high through later reads or further interrupts. The unused half has /PRE and /CLR high, CLK and D low. C1, C2, C3 and C7 are 100 nF at U1 through U4 respectively. C6 is 1 µF bulk. The two r1 timing networks R1/C4 and R2/C5 are gone. No R4, SDA or SCL bias on the joints. The hub biases the first hop, upstream gates actively drive the rest. A broken clock conductor can float and is a fault.

U4 is **UMW MAX809R, C347370**, a 2.63 V nominal supervisor with push-pull active-low /RESET. SOT-23 pin 1 is GND, 2 is /RESET to U2 /CLR and 3 is VCC. No external reset pull-up. The 2.93 V candidate had little headroom at the far end. All three ICs operate at 2.63 V. [UMW pp. 3 and 6](https://www.umw-ic.com/static/pdf/2943307a3a3eccc7904ec6264e19b00c.pdf#page=6) via r2 review §5 give 2.76 V maximum rising threshold and 150/240/560 ms minimum/typical/maximum release delay at 25 °C. Qualify timing over temperature.

### Gate check

[SN74LVC1G97 Table 7-1, p. 10](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=10), as mapped in review §3. Tie pin 1 B low. Pin 2 is ground. The installed KiCad 74LVC1G97 symbol inherits IN0/IN1/IN2 on 3/1/6. Reducing the reviewed AND configuration gives the four cases below. The local review contains the configuration, not the original TI table image. Independent transcription from the PDF remains [unverified].

| A pin 3 SCL_IN | B pin 1 | C pin 6 OPEN | Y pin 4 |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 1 | 0 | 1 | 1 |

R3 is 100 Ω series damping at Y [E]. With Q low, downstream SCL stays **low** while SDA toggles. This avoids the repeated false START/STOP conditions of r1. With Q high, the Schmitt gate regenerates the incoming clock. This is a dedicated single-controller, one-way clock path. **Never enable SCL interrupt modes 3 or 4.** Scope both sides of R3 (U3.4 DRIVE and TP7 SCL_OUT) during enumeration, acquisition, reset and fault recovery. A downstream stretch cannot reach the hub. If observed, stop and revise the clock isolation. Any sensor pulling a driven SCL low could contend with U3. Absence of stretching and contention under normal, reset and fault conditions is [unverified].

## Hub sequence per arm

Use the [TMAG5273 rev C](https://www.ti.com/lit/ds/symlink/tmag5273.pdf) references in review §§1–3, especially Tables 6-2, 6-4, 8-11 and 8-15. Addresses below are seven-bit unless explicitly shown as bytes.

1. Release hub GPIOs with internal pulls off. Switch off the arm and verify the remote rail has discharged to near zero before powering up. U4 holds /CLR low while INT rises through R5. After the far-end rail stabilizes, **wait at least 600 ms** for reset release (up to 560 ms). Require SDA and first SCL high. Scope the far-end rail, /CLR and Q to verify all gates stay closed at startup.
2. **Keep every sensor in standby throughout enumeration. Never use sleep.** A wake pulse on INT can open a gate. With interrupts disabled require factory 0x35 to ACK and target 0x40 + slot to NACK. Check manufacturer and device ID. Write register **0x0C** with `(target << 1) | 1`. The first write bytes are `6A 0C 81` between START and STOP. Verify the new address register and IDs at the target and require 0x35 to NACK.
3. At the verified new address, clear the expected startup POR once by writing **0x10 to CONV_STATUS (0x18)**. Read 0x18 back and require bit 4 clear (TI Table 8-27). Any later POR requires a full restart of that arm. Select XY, XY angle, ±80 mT (X_Y_RANGE = 1) and 16× averaging. Only now enable **INT_CONFIG_1 (0x08) = 0xA4** for conversion-complete pulses on dedicated INT. Verify readback.
4. Trigger one conversion on the assigned sensor. Finish with STOP before conversion completes. Keep SDA and SCL high and the controller idle through the complete pulse and gate propagation time. Use a bounded timeout. Confirm the shortest conversion still leaves time to finish STOP [unverified].
5. INT goes low for about 10 µs, then rises. U2 clocks D high and opens exactly one stage. SCL rises downstream while SDA is high. Confirm with TP5, TP6 and TP7. No long-low advance pulse.
6. Require the next factory ACK except after the final joint, when 0x35 must NACK. Disable the assigned sensor's conversion interrupt with 0x08 = 0x00. Check that the hardware latch stays high.
7. Repeat through exactly six slots 0x40–0x45. Recheck every ID, address and the absence of factory responders. Reserve 0x46 for an explicitly selected seven-board bench chain. Check individual physical motion against slot order, since identical devices can ACK simultaneously. Then start continuous acquisition.

On a timeout, unexpected ACK, bad address, subsequent POR, diagnostic fault, invalid field, stale sample or deadline miss, invalidate that arm and suppress motion. Cold-restart the whole arm and require re-enable. Hub reset must force switch EN low through hardware, with independent current limiting and discharge. The TPS2553DRVR-1 lacks quick discharge (r2 review §8). Qualify the off interval with the actual hub and cables. Test slow ramps, interrupted writes, watchdog resets, brownouts at each stage, EMI and cable opens/shorts with a current-limited fixture. Avoid hot-plugging and signal backfeed.

### Acquisition and pull-ups

Read **four bytes from 0x18** per joint, with register-pointer write, repeated START, read, final NACK and STOP. Decode 0x18 conversion count, POR, diagnostics and ready, 0x19–1A angle at 1/16° per count and 0x1B magnitude. Track timestamps, wrapping, validity and the three-bit counter together. Eight updates can alias an unchanged count. At 16× averaging expect about 1.2 kSPS XY. Evaluate 8× if needed. Six lockstep paired transfers on two separate arm buses at 350 kHz take 6 × (63 / 0.35 + 12) = **1,152 µs [E]** of 2 ms. Confirm coherent reads, far-end skew and scheduling under BLE, USB and separate Nunchuk traffic.

**Hub requirements.** Per arm use 2.2 kΩ on SDA and first SCL to its own switched 3V3, plus one LTC4311 on the two lines powered by that same rail. No other arm pull-ups. Check the final hub against r2 review §2. The [hub r2 generator](../hub_r2/make_pcb.py) now lists rail, GND, rail, DAT, GND, CK for LTC4311 pins 1–6. Hub routing and discharge are outside this board check. At 3.3 V and VOL = 0.4 V, 1 kΩ demands 2.9 mA versus the sensor's 2 mA recommendation. 2.2 kΩ demands 1.32 mA nominal and 1.41 mA at +5% rail and −1% R. The accelerator supplies transient assistance. Verify ACK VOL, rise and fall ≤300 ns, overshoot, timing and damping at the first and last joints with real leads. Slowing the bus alone does not fix slow edges.

| [E] budget | Six installed | Seven bench |
|---|---:|---:|
| Cable length | 2.0 m | 2.1 m |
| SDA load at 90 pF/m + 15 pF/node + 25 pF hub | 295 pF | 319 pF |
| Passive 30–70% rise with 2.2 kΩ | 550 ns | 595 ns |
| Arm load, 8 mA/node + 6 mA | 54 mA | 62 mA |
| Loop drop | 96 mV | 123 mV |
| Last rail at 3.10 V port | 3.004 V | 2.977 V |

[budgets.py](budgets.py) retains the r1 length assumptions, 0.25 Ω/m per conductor, four 50 mΩ contacts per hop loop and 0.10 Ω board paths [E]. Actual Qwiic wire gauge, contacts, load-switch drop, accelerator transients and current maxima are [unverified]. At the 2.76 V maximum release threshold, estimated headroom is 244 mV for six boards and 217 mV for seven [E]. Check remote rail minima including ripple and temperature.

## Mechanical handoff

Dimensions in mm. Front view looking at the magnet-facing side, origin at joint axis, +x right, +y down (holes below centre). The following local z is measured outward from the populated PCB face toward the magnet. Board 31 × 23 × 1.6, two copper layers, two Ø2.2 NPTH at (±13.5, 8.5). Copper keepouts approximate radius 2.65 on both layers for Ø4.5 front heads. A 4.5 head projects 0.25 past the board's short edge. Allow this in the frame.

### Side slots and cable direction

| Header | Mating direction out of socket | Plastic body x | Whole STEP x including tails | y | z |
|---|---|---:|---:|---:|---:|
| J1 IN | −x | −15.50 to −11.25 | −15.50 to −10.55 | −3 to +3 | 0 to 2.96 |
| J2 OUT | +x | +11.25 to +15.50 | +10.55 to +15.50 | −3 to +3 | 0 to 2.96 |

Both mouths are flush. F.Fab gives the 6 × 4.25 body. The installed KiCad 10 SH STEP gives 4.95 overall x including tails, 6 width and 2.96 height. Its mouth is 2.475 from origin before a 0.10 outward model shift to match F.Fab. Minimum radius including terminals is 10.55, leaving 2.05 outside the Ø17 exclusion circle. Signal lands reach |x| = 10.15. The rev6j lid without spacers puts the front face at arm z = 27.40 and headers at arm z = 24.44–27.40 [E]. The stock KiCad STEP uses +y up, substrate z = 0–1.51 and component seating z = 1.595. Use the seating datum for parts and the nominal 1.60 finished thickness for the stack.

The rev6j frame has side slots at y = ±3.6 with floor at arm z = 23.8 and lid tongues above the plugs. Check the real plug, grip, cable and tolerances. Leave ≥15 axial withdrawal space [E] beyond each plug and provide the screwed strain relief specified in [GELLO scope §21.4](../../SCOPE_GELLO_LEADER.md). SH relies on friction. Arm fit, cable bend sweep and life remain [unverified].

Use **SM04B-SRSS-TB(LF)(SN)** 1.0 mm pitch right-angle SH at both ends. Off-the-shelf Qwiic / STEMMA QT cables must be 1→1 GND, 2→2 switched 3V3, 3→3 SDA and 4→4 SCL. Check continuity and shorts before power. Pin 1 is the upper signal pad at IN and lower at OUT. Keep the last OUT empty. Label the upstream lead, as the identical sockets allow a misconnection. Never connect two outputs.

**Custom anchor lands.** At a flush mouth the stock KiCad 9 footprint places each MP toe 0.20 beyond Edge.Cuts. The generator retains stock signal pads (0.60 × 1.55), moves only the two 1.20 × 1.80 MP lands inward by 0.50 and removes silk at their outer edges. Copper stops 0.30 inside each edge. The model tab extends 1.50 back from the mouth, with nominal longitudinal overlap 1.20 [E] after the change. Check the actual JST tab drawing, solder fillet, edge tolerance, stencil and retention on a sample before production. Do not update these footprints directly from stock without preserving the edits.

**Panelization.** Route both short edges at J1 and J2. No V-cut there. Place breakaway tabs only on the other two edges. The 0.30 mm MP clearance is below the 0.40 mm V-cut requirement cited in r2 review §9. See [JLC order notes](JLC_ORDER_NOTES.md).

### Hall centre and magnet gap

**No spacer with the rev6j lid.** The [arm source](../../cq/leader_arm.py) extends both bosses to the PCB back at arm z = 29.00 (0.05 STEP surface allowance). The nominal PCB front is 27.40 and magnet face 23.70. The 3.70 face gap less 1.10 package height [E] leaves 2.60 to the package top. The generic 1.55-high STEP leaves 2.15 mechanical clearance [E].

[TI Figure 6-2](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=13), checked in r2 review §4, puts the Hall element 0.73 below the top. With pin 1 upper left, nominal XY offset from package centre is (0.68 − 0.80, 1.85 − 1.45) = (−0.12, +0.40). U1 at (+0.12, −0.40) cancels this, or (+0.12, +0.40) in CPL coordinates.

The nominal Hall gap is **2.60 + 0.73 = 3.33 mm**, giving **43.9 mT [E]** within the 40–55 mT target for the existing Ø6 × 2.5 diametric magnet, Br = 1.20 T [E]. Adding 1.50 mm of spacer would reduce the gap to 1.83 mm and give 90.4 mT [E], saturating the ±80 mT range. See [budgets.py](budgets.py).

Measure runout, tilt, local field, raw XY peaks and saturation through a full rotation with bearing and shaft steel present. Check ≥10,000 stationary samples at several angles, wrap crossings and fast reversals. Require fresh 500 Hz frames and ≤0.088° RMS. Angular resolution alone cannot establish accuracy. [unverified] No magnetic, tolerance or noise tests on hardware.

## Assembly and estimates

[Local parts handoff](../LCSC_CODES_found_1215.md) supplies U1 C3716049, U2 C2862638, U3 C128411 and J1/J2 C160404. U1 senses angle, U2 retains enumeration, U3 replaces the slow-edge-sensitive OR gate and U4 provides rail-qualified reset. Side-entry SH allows one-sided placement and standard leads. No compatible purchased joint assembly or supervisor was identified in local GELLO records. The [Dec 9 JLC snapshot](../../../electrical/kicad/v2_e1/out/lcsc_live_2026-12-09.txt) supports the inexpensive Basic 0603 parts. C14663 ×4, C15849, C22775 and C25804 cost $0.0324 together at those prices. Live least-cost stock, minimums, Economic eligibility, panel handling and attrition are [unverified]. No quote or cart.

| USD per board [E] | 15 | 100 |
|---|---:|---:|
| U1 and U2, review snapshot without volume discounts | 3.2989 | 3.2989 |
| U3 and U4 allowances | 0.45 | 0.45 |
| Two SH headers | 0.70 | 0.70 |
| Passives | 0.0324 | 0.0324 |
| PCB and front placement | 0.75 | 0.37 |
| Economic setup and stencil $9.71 plus five $3 feeder allowances per lot | 1.65 | 0.25 |
| **Assembled** | **6.88** | **5.10** |

Excludes cables, hub, hardware, tax, freight and attrition. The figures are planning estimates. Recheck all stock and exact MPNs on order day.

### Placement orientation

[positions.csv](positions.csv) records KiCad footprint origins and angles. [CPL_r2.csv](CPL_r2.csv) uses Top, mm, board-axis origin, +Y up and positive counterclockwise rotation from each part's EasyEDA zero. [verify.py](verify.py) compares all four rotations against the front Gerber and requires a unique fit. All 55 fitted pads are accounted for, including four retention tabs.

[easyeda_pads.csv](easyeda_pads.csv) preserves the exact numbered lands and symbol pin names from the local [Astra log](astra_review_r2.log). Source lines below are the EasyEDA product JSON records. For each packageDetail.dataStr PAD, subtract head.x/y from its centre, negate Y and multiply by 0.254 mm. No proxy rotations are used.

| Ref | CPL | EasyEDA part | Log line | Top view |
|---|---:|---|---:|---|
| C1 | 180° | C14663 | 2713 | Nonpolar |
| C2 | 180° | C14663 | 2713 | Nonpolar |
| C3 | 90° | C14663 | 2713 | Nonpolar |
| C6 | 180° | C15849 | 2717 | Nonpolar |
| C7 | 180° | C14663 | 2713 | Nonpolar |
| J1 | 270° | C160404 | 1584 | Mouth left, pin 1 upper |
| J2 | 90° | C160404 | 1584 | Mouth right, pin 1 lower |
| R3 | 0° | C22775 | 2705 | Nonpolar |
| R5 | 0° | C25804 | 2709 | Nonpolar |
| U1 | 180° | C3716049 | 1568 | Pin 1 SCL, lower right at zero → upper left |
| U2 | 0° | C2862638 | 1576 | Pin 1 /CLR lower left |
| U3 | 180° | C128411 | 1572 | Pin 1 IN1 (B), lower right at zero → upper left |
| U4 | 0° | C347370 | 1580 | Pin 1 GND lower right |

U2's library row centres are 0.294 mm farther out per side than KiCad's. The 0° fit is within 0.30 mm and the 180° fit misses by 9.25 mm. For J1/J2, library pads 5 and 6 correspond to MP on the pin 4 and pin 1 sides respectively. The rotation check accounts for the 0.50 mm inward MP edits. From the signal row at |x| = 10.925, the library origin is 1.938 outward, KiCad origin 2.000 and CPL housing pick centre 2.450 (|x| = 13.375). Check all rows in the JLC preview, especially the flush mouths and tab overlap.

## Rebuild and verification

Run `bash build.sh` here, or `bash build.sh --export-only` to check and export the saved layout. Uses KiCad 9 Python and the read-only [handle router](../handle/autoroute.py), KiCad 10 CLI and models, the local EasyEDA pad table, then Open Cascade in the supplied Python environment to read the small STEP. See [build log](build.log).

- After refill and save, 0 DRC violations, 0 unconnected pads and 0 footprint errors. Checked all 64 pads against a separate table including NC, MP, NPTH and test points. A deliberately changed pad number was detected in memory. Ground fills 473.1 and 606.0 mm².
- Gerber and drill checks confirmed outline, two Ø2.2 holes and 28 Ø0.60/0.30 vias. Copper including pours clears the Ø4.5 heads by ≥0.394. Via rings clear mask and paste openings by ≥0.225. Front paste has 55 flashes, rear paste zero. TP1–7 are Ø1 round front mask openings without paste, ordered CKI, SDA, GND, 3V3, INT, Q, CKO. ZIP readback matches all nine artwork layers and both drill files.
- All 13 fitted refs are in the BOM, positions and STEP. [STEP audit](check_step.py) found 14 valid solids including the substrate, confirmed header extents and measured ≥3.25 between component boxes and the screw heads. Inspected all three renders. KiCad 9 Python reports a wx initialization diagnostic but returns success.
- The stale U4 position export failed validation without modifying the prior CPL. After rebuilding, the BOM retained MAX809R C347370. All 13 placement fits passed. Compared with r2, 298 track segments, 28 vias and four zone records match after excluding UUIDs.
- [unverified] No schematic, ERC or schematic parity check. The [independent review](astra_review_r2.md) covered r2. JLC preview, panel approval, live stock, complete hub/arm integration and physical tests remain open for r2a.
