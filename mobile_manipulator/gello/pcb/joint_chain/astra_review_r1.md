<!-- reviewer: gpt-6.3-astra, 2026-12-14 (extracted from .log; output path broke on the folder move) -->
# Independent review — GELLO joint_chain r1

**I would hold fabrication.** The sensor choice and volatile addressing are sound, and I found no IC pin-numbering errors. However, two electrical specifications are violated by the proposed design, and the enumeration scheme depends on undocumented sensor behavior.

My recommendation is to keep the TMAG5273A1, use its interrupt to set a hardware latch, and fix the SDA electrical budget at the hub. This preserves four wires, identical boards, automatic physical-order enumeration, and zero firmware on the joints.

I inspected all the requested files and renders, ran the read-only budget calculations, and compared the eleven archived fabrication files against their exported originals. I made no file changes.

## 1. Findings, in severity order

### 1. Blocker — The SDA pull-up cannot meet both electrical requirements

**Evidence:** `DESIGN.md:90`, `hub_changes.md:16–17`, `budgets.py:43–50`.

The [TMAG5273 datasheet, revision C, pp. 5–6 and 10](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=5) specifies:

- Recommended maximum SDA/INT output current of **2 mA**.
- Guaranteed low output voltage of 0.4 V at 2 mA.
- Maximum Fast-mode rise time of 300 ns.

The proposed 1 kΩ resistor demands 2.9 mA at 0.4 V. The 10 mA absolute maximum is irrelevant to guaranteed normal operation.

Using [TI's pull-up calculation, p. 3](https://www.ti.com/lit/an/slva689a/slva689a.pdf#page=3), I independently calculated the following.

| Parameter | Six installed boards | Seven-board test chain |
|---|---:|---:|
| Estimated SDA capacitance | 295 pF | 319 pF |
| Minimum resistance using 2 mA at 0.4 V | 1,450 Ω | 1,450 Ω |
| Maximum resistance for 300 ns rise | 1,200 Ω | 1,110 Ω |
| Rise time with 1,450 Ω | 362 ns | 392 ns |

**There is no valid passive pull-up value under the design's own capacitance assumptions.** Supply tolerance makes the margin worse.

**Fix:** Start with a 2.2 kΩ pull-up and an [LTC4311 rise-time accelerator](https://www.analog.com/media/en/technical-documentation/data-sheets/4311fa.pdf#page=3) on each hub bus, powered from the corresponding switched rail. It provides transient pull-up assistance without continuously demanding that current from the sensor. Verify rise and fall times, ACK voltage, overshoot and timing on the complete harness. Alternatively, demonstrate sufficiently low measured bus capacitance to eliminate the accelerator.

Simply lowering the clock frequency does not establish compliance with the sensor's specified edge timing.

### 2. Blocker — The first SN74LVC1G32 receives an excessively slow clock edge

**Evidence:** `make_pcb.py:68–69,89–90`, `DESIGN.md:91`.

The [SN74LVC1G32 datasheet §5.3, p. 6](https://www.ti.com/lit/ds/symlink/sn74lvc1g32.pdf#page=6) limits input transition time to **10 ns/V** at 3.3 V.

The proposed first-hop 1.5 kΩ pull-up and 70 pF load produce an estimated 89 ns rise between 30% and 70% of VCC. That averages approximately **67 ns/V**, over six times the recommended limit.

The Schmitt-trigger clock input on U2 does not protect the separate U3 input.

**Fix:** Replace U3 with a genuine Schmitt-input gate. The [SN74LVC1G97, pp. 9–11](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=9) supports both AND and OR configurations. It requires a six-pin footprint change. Retain a source-series damping resistor and determine its value experimentally.

### 3. Blocker — Holding downstream SCL high creates invalid I²C messages

**Evidence:** `DESIGN.md:24–26`, `make_pcb.py:60–73`.

The reasoning that hidden devices receive no data clocks is correct. The assumption that they harmlessly ignore everything else is **UNCONFIRMED**.

Every SDA transition with SCL high represents a START or STOP. The [NXP I²C specification §3.1.4, p. 9, and §3.1.10, p. 14](https://www.nxp.com/docs/en/user-guide/UM10204.pdf#page=9) explicitly identifies a START immediately followed by STOP as an illegal empty message.

Consequently, the hidden sensors experience many malformed transactions during enumeration. I found no TI guarantee covering this usage.

There is another concern. TMAG5273 SCL is an I/O pin, and the sensor can actively pull it low for selected interrupt modes. A downstream push-pull clock driver cannot accommodate that. I also found no explicit guarantee ruling out all clock stretching.

**Fix:** With the interrupt-latched architecture described below, hold downstream SCL **low** while blocked. SDA can then toggle without generating START or STOP conditions. Release the clock only while SDA is high and the controller is idle.

Do not simply change the existing OR to AND. That would allow the RC-driven advance to ripple through downstream stages.

### 4. Blocker — The RC enumeration scheme lacks deterministic reset and fault recovery

**Evidence:** `DESIGN.md:75–82`, `budgets.py:33–41`, `hub_changes.md:24–26`.

The nominal timing arithmetic checks out. I reproduced the minimum 0.7936 VCC pre-step voltage and maximum 0.00213 VCC after the long low pulse.

The [SN74HCS74 datasheet, pp. 4–5](https://www.ti.com/lit/ds/symlink/sn74hcs74.pdf#page=4) confirms Schmitt inputs. There is substantial separation between the intended short and long pulses.

The remaining problems concern system state.

| Failure | Consequence | Required mitigation |
|---|---|---|
| Slow or interrupted power ramp | Incorrect initial latch state | Defined power-on reset and rail qualification |
| Missed advance pulse | Next sensor remains inaccessible | Require factory ACK before continuing |
| Partial pulse or firmware stall | Unintended advance while addressing | Abort and cold-restart entire arm |
| Prematurely open stage | Multiple sensors accept the same address | Exact-count checks, address readback and physical motion validation |
| Hub watchdog reset | Sensors and latches retain partial enumeration | Hardware switch-off on reset, discharge, full restart |
| EMI or contact bounce | False clocks, corrupted reads or sustained low | Schmitt inputs, damping, integrity checks and fault injection |

Short EMI spikes are unlikely to cross the 1 ms filter on their own. They can still corrupt I²C traffic.

The [ESP32-C3 datasheet, Table 2-2](https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf#page=18) documents approximately 5 ns startup glitches on MTCK and MTDO, corresponding to GPIO6 and GPIO7. These are far too short to intentionally advance the RC latch, but the switched-arm power sequencing remains important.

**Fix:** Keep the proposed hardware enable pull-downs, active discharge and independent switched supplies. Use a proper voltage supervisor to clear the latch. Require a complete restart after any enumeration anomaly. Test interrupted power ramps, brownouts and resets at every enumeration stage.

Also review C4/C5 discharge. Both capacitors connect directly to HCS74 inputs. Rapid rail discharge can dump their stored charge through the input protection diodes. The HCS74 specifies ±20 mA maximum input clamp current. A supervisor removes the large reset capacitor from this problem.

### 5. Should-fix — Direct INT gating will not remain enabled, but INT plus a latch is promising

**Evidence:** [TMAG5273 §6.3.3, pp. 14–16, and Table 8-11, p. 46](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=46).

The important register is `INT_CONFIG_1`, address `0x08`.

| Field | Function |
|---|---|
| Bit 7 `RSLT_INT` | Interrupt on completed conversion |
| Bit 6 `THRSLD_INT` | Interrupt on threshold crossing |
| Bit 5 `INT_STATE` | Latched or 10 µs pulsed |
| Bits 4–2 `INT_MODE` | Route interrupt to INT or SCL |

Reset configuration is `0x00`, with interrupts disabled. Use an external pull-up on INT. The datasheet specifies disabled-output leakage, although glitch-free behavior throughout power-up remains unconfirmed.

**The decisive detail is that a latched INT clears when the controller addresses that sensor.** Normal polling would therefore disconnect the downstream chain.

A P-FET, analog switch or enabled buffer driven directly by INT would be unreliable. Conversion-complete interrupts would repeatedly reconnect it, possibly during another transaction.

**Fix:** Capture one conversion-complete interrupt in a local flip-flop. The flip-flop retains the enabled state regardless of subsequent sensor reads. See the proposed netlist below.

### 6. Should-fix — The proposed two-byte loop cannot verify sample freshness

**Evidence:** `DESIGN.md:84–93`.

The angle registers are correct, but the proposed two-byte read omits the conversion status and magnetic magnitude.

The [TMAG5273 Table 6-1, p. 14](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=14) describes suppression of result updates while communicating with the addressed sensor. §7.3, p. 39 nevertheless advises synchronizing reads with conversion updates.

More importantly, `SET_COUNT` is only three bits. At 4× averaging, the approximately 4.4 kHz conversion rate yields around nine conversions per 500 Hz frame. An unchanged counter can represent eight successful conversions.

**Fix:** Read four consecutive bytes beginning at `0x18`.

| Register | Data |
|---|---|
| `0x18` | Conversion count, POR, diagnostics, ready |
| `0x19` | Angle MSB |
| `0x1A` | Angle LSB |
| `0x1B` | Magnitude |

At 350 kHz, six parallel paired reads consume approximately **1,152 µs per 2 ms frame**, leaving 848 µs under the existing overhead model.

I would start at 16× averaging, which gives approximately 1.2 kHz XY conversions, and evaluate 8× if latency or motion error warrants it.

A particularly useful alternative is TI's documented **general-call conversion trigger**, §6.5.1.3.2, p. 20. Once all six sensors have unique addresses, stay in standby, trigger them together, wait for conversion completion, then read each result. This provides substantially better inter-joint timing alignment. Verify its aggregate frame budget and readback before selection.

### 7. Should-fix — The package is centred, but the Hall element is offset

**Evidence:** `make_pcb.py:63–64`, `DESIGN.md:63–69,92`, `../../cq/leader_arm.py:51–65,226`, `budgets.py:24–32`.

The mechanical arithmetic is correct.

\[
30.50-1.50-1.60-1.10-23.70
=\boxed{2.60\text{ mm}}
\]

The 30.50 mm boss face includes the 0.05 mm protrusion in the lid CAD. Without spacers, the nominal gap is 4.10 mm.

The [TI sensor-location drawing, Figure 6-2, p. 13](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=13) specifies the Hall location at 0.68 mm and 1.85 mm from package edges. Using the nominal 1.60 × 2.90 mm body dimensions, the sensing point is approximately **0.12 mm horizontally and 0.40 mm vertically off centre**. [TI confirms using average package dimensions](https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/1309963/tmag5273-hall-element-location-unclear).

The resulting nominal radial offset is approximately 0.42 mm. That is significant relative to a 3 mm magnet radius.

TI also shows a 0.73 mm vertical Hall-location dimension. I could not independently confirm its reference plane clearly enough to approve an exact die-gap calculation. Using 0.73 mm below the top surface provisionally gives a 3.33 mm magnetic gap.

The repository's field model reproduces as follows.

| Magnet face to sensing point | Estimated field |
|---:|---:|
| 2.00 mm | 83.2 mT |
| 2.08 mm | 80.0 mT |
| 2.60 mm | 62.1 mT |
| 3.20 mm | 46.6 mT |
| 3.33 mm | 43.9 mT |
| 4.10 mm | 31.0 mT |

**Clipping is unlikely at the nominal spacer stack**, but the 2.0 mm lower bound in the design is too aggressive if interpreted as sensing distance. Magnet strength, temperature, shaft runout and sensitivity variation reduce margin.

TI specifies up to ±20% sensitivity error at room temperature and typical XY angular error of ±0.5° at 32× averaging. The required 0.088° RMS precision therefore needs experimental qualification independently of output resolution.

**Fix:** Offset U1 to centre the Hall element, confirm the vertical datum, and test the real magnet with several spacer thicknesses. Target roughly 40–55 mT at the sensing element and measure peak raw XY values throughout rotation. Include shaft hardware and bearing steel in the test.

### 8. Should-fix — Manufacturing data still needs assembly validation

**Evidence:** `BOM_r1.csv:2–5`, `CPL_r1.csv:2–3,14–16`, `verify.py:100–115`.

All four previously missing LCSC matches exist. The placement rotations remain provisional.

The placement generator adds 180° to U1/U3 and 270° to U2. These are assembly-library conventions that the PCB's DRC cannot validate.

**Fix:** Populate the exact component codes and inspect the JLC placement preview against actual pin-one positions, especially the bottom-side connectors. Check the connector body centre against the footprint origin.

For this prototype quantity, I would request both a double-sided quote and a one-sided quote with hand-installed headers.

### 9. Nit — No pin-map or obvious layout error found

I checked the actual saved PCB pads alongside the generator and all three renders.

| Device | Verified mapping | Result |
|---|---|---|
| U1 TMAG5273 | 1 SCL, 2 GND, 3 TEST/GND, 4 VCC, 5 INT, 6 SDA | Correct |
| U2 HCS74 | 1 CLR, 2 D, 3 CLK, 4 PRE, 5 Q, 6 inverted Q, 7 GND, 14 VCC | Correct |
| U2 unused half | Control inputs high, D and CLK low, outputs unconnected | Correct |
| U3 LVC1G32 | 1 A, 2 B, 3 GND, 4 Y, 5 VCC | Correct |
| J1/J2 GH4 | 1 3V3, 2 clock, 3 SDA, 4 GND | Correct |

References: [TMAG5273 p. 4](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=4), [HCS74 p. 3](https://www.ti.com/lit/ds/symlink/sn74hcs74.pdf#page=3), [LVC1G32 p. 3](https://www.ti.com/lit/ds/symlink/sn74lvc1g32.pdf#page=3), [JST GH drawing pp. 2–3](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf#page=2).

The GH footprint matches the manufacturer's mounting-side drawing after rotation. Signal lands, anchor dimensions, pitch and rear-view numbering agree.

The supplied DRC reports zero violations and zero unconnected pads. All eleven archived fabrication files match the exported files. `verify.py` is useful for consistency, although its duplicated pin table cannot independently establish datasheet correctness.

I would add pin-one silkscreen marks immediately beside both headers and expose test pads for SCL_IN, SCL_OUT, SDA, INT and the latch output.

---

## 2. TMAG5273 datasheet verification

All section numbers below refer to [TI SLYS045C, revised April 2026](https://www.ti.com/lit/ds/symlink/tmag5273.pdf).

| Design assumption | Verdict | Evidence |
|---|---|---|
| A1 default 7-bit address `0x35` | **Confirmed** | §6.3.4, Table 6-2, p. 16 |
| Volatile address assignment | **Confirmed** | §8.1.13, Table 8-15, p. 47 |
| Address update at register `0x0C`, new address in bits 7–1, enable bit 0 | **Confirmed** | Table 8-15, p. 47 |
| Reverts to factory address after power cycle | **Confirmed** | pp. 37, 47 |
| Hidden device harmlessly ignores SDA changes with SCL high | **UNCONFIRMED** | §6.5.1, p. 20 provides no such guarantee |
| Never stretches SCL | **UNCONFIRMED** | SCL is bidirectional, with selectable interrupt functionality |
| Angle registers `0x19/0x1A` | **Confirmed** | §§8.1.26–27, p. 50 |
| 1/16° resolution, 5,760 increments per revolution | **Confirmed** | Equation 14, p. 26 |
| XY conversion at 4× averaging | **4.4 kSPS** | Table 6-4, p. 17 |
| XY conversion at 8× / 16× / 32× | **2.4 / 1.2 / 0.6 kSPS** | Table 6-4, p. 17 |
| Active current | **2.3 mA typical, 3.0 mA typical in low-noise mode** | Electrical characteristics, p. 6 |
| TEST pin grounded | **Confirmed** | Table 4-1, p. 4, §7.4, p. 40 |
| ±80 mT XY measurement range | **Confirmed, requires configuration** | `X_Y_RANGE=1`, p. 44 |
| Latched INT remains low during subsequent reads | **False** | Table 8-11, p. 46 |

The existing 5 mA sensor allowance is a reasonable preliminary budget. TI's quoted typical currents do not establish its worst-case maximum.

An example address write for the first joint is:

```text
START
0x6A       A1 factory address, write
0x0C       I2C_ADDRESS register
0x81       (0x40 << 1) | 1
STOP
```

Then read back `0x0C` at `0x40`, confirm the device version and manufacturer ID, and require a NACK at `0x35` before enabling the next stage.

Use `0x40–0x45` for the six installed sensors. Reserve `0x46` for the optional seventh-board bench test.

---

## 3. Ranked architecture alternatives

Ranking prioritizes the original three requirements.

| Rank | Architecture | Identical assemblies | No joint flashing | Assessment |
|---:|---|:---:|:---:|---|
| **1** | **TMAG5273 INT → hardware latch → Schmitt clock gate** | Yes | Yes | Recommended prototype. Removes the long-low protocol and hidden START/STOP problem. |
| 2 | Existing RC enumeration with corrected electrical design | Yes | Yes | Viable experimental fallback after qualification of the hidden-sensor behavior and reset circuitry. |
| 3 | A1/B1/D1 on two independent buses per arm | No | Yes | Electrically simplest option if the identical-board and continuous-chain requirements can be relaxed. |
| 4 | Hardware-address sensor or address translator | Conditional | Yes | Requires joint-specific addressing or another enumeration mechanism. |
| 5 | CH32V003/PY32 with contract programming | Yes | No | Potentially practical if outsourced programming becomes acceptable. |
| 6 | Direct INT-driven switch or downstream power switch | Yes | Yes | Reject. INT clears on addressing, and switching power introduces additional backfeed concerns. |

### Recommended netlist sketch

Retain the TMAG5273, the existing HCS74 for the prototype, both connectors and normal supply bypass capacitors.

```text
J1.1  3V3 ─────────────────────────────── J2.1
J1.4  GND ─────────────────────────────── J2.4
J1.3  SDA ────────── U1.6 ─────────────── J2.3

J1.2  SCL_IN ─────── U1.1
             └────── U3.3  A

U1  TMAG5273A1
  2,3 = GND
  4   = 3V3
  5   = INT_N ── 10k ── 3V3
             └───────── U2.3 CLK

U2  SN74HCS74
  1  /CLR = active-low supply supervisor reset
  2  D    = 3V3
  3  CLK  = INT_N
  4  /PRE = 3V3
  5  Q    = OPEN
  6  /Q   = NC
  Unused half terminated as in r1

U3  SN74LVC1G97
  1  B   = GND
  2      = GND
  3  A   = SCL_IN
  4  Y   ── 100R ─────────────────────── J2.2
  5      = 3V3
  6  C   = OPEN

SCL_OUT = SCL_IN AND OPEN
```

The configurable gate's truth table is documented in [SN74LVC1G97 Table 7-1, p. 10](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=10).

**Enumeration sequence**

1. Power up with latch reset active and INT externally pulled high.
2. Verify and readdress the first visible `0x35` sensor.
3. Configure standby XY measurement and a pulsed conversion-complete interrupt through INT. `INT_CONFIG_1 = 0xA4` is the corresponding initial candidate.
4. Issue a single conversion trigger, finish the transaction, and keep the bus idle.
5. INT pulses low for approximately 10 µs. Its rising edge clocks the permanent `OPEN` state into U2.
6. Verify that the next sensor appears at `0x35`. Disable unnecessary interrupt generation on the assigned sensor.
7. Repeat, require exactly six assigned sensors, then start acquisition.

Use a conversion duration comfortably longer than the remaining trigger transaction. The controller should also enforce a timeout and restart the switched arm on failure.

This removes R1/C4 and replaces R2/C5 with deterministic reset circuitry. A smaller single flip-flop can be investigated after validating the concept, provided its clock input tolerates the INT pull-up's rise time.

**This is a proposed circuit requiring bench validation.** In particular, confirm interrupt startup behavior, first conversion timing, and the absence of downstream SCL drive contention.

### Factory-address alternatives

TI's Table 6-2 gives the following factory addresses.

| Variant | x1 range | x2 range |
|---|---:|---:|
| A | `0x35` | `0x35` |
| B | `0x22` | `0x22` |
| C | `0x78` | `0x78` |
| D | `0x44` | `0x44` |

The x2 variants provide different magnetic ranges without adding addresses. `0x78` also occupies a reserved 10-bit addressing prefix under [NXP Table 4, p. 16](https://www.nxp.com/docs/en/user-guide/UM10204.pdf#page=16).

If simplifying the requirements becomes acceptable, use two independent three-joint chains per arm, each populated A1/B1/D1. That eliminates all joint enumeration logic and substantially reduces bus capacitance.

### Address translators and MCUs

The [LTC4316](https://www.analog.com/media/en/technical-documentation/product-selector-card/4316.pdf) performs XOR address translation. Cascading identical XOR settings alternates between two address mappings because applying the same XOR twice cancels it. Unique resistor selections or separate branches are required.

The [AS5048B](https://www.mouser.com/datasheet/3/70/2/infineon_as5048a_as5048b_datasheet_en.pdf#page=28) provides two hardware address bits, insufficient for six identical unprogrammed joints. I did not establish a suitable six-address hardware-strapped angle sensor that also satisfies automatic physical-order assignment.

**JLC programming is available.** Its [official programming service](https://jlcpcb.com/help/article/pcba-programming-service) specifies:

- Standard PCBA orders only.
- Approximately **$8 engineering plus $8/hour operator labor**.
- Post-assembly programming through an interface designed into the PCB.
- Individual review of the requested MCU, firmware and programming procedure.

Specific CH32V003 or PY32 support requires a quote. An illustrative one-hour programming job would add $16 per lot, or $1.14 per board at fourteen boards, before fixture and other assembly charges.

I found no verified method for loading blank CH32V003/PY32 devices sequentially over this four-wire chain without additional bootstrap circuitry. Outsourcing the work still entails programming every board.

---

## 4. Parts and assembly

All four exact requested parts have LCSC identifiers and JLC assembly-library entries.

The following are indexed LCSC stock and USD price snapshots at small-lot quantities. Inventory is dynamic, and JLC's own assembly inventory and pricing can differ. I could not verify a live checkout quote.

| Part | LCSC # | Stock snapshot | USD each | JLC |
|---|---|---:|---:|---|
| TI TMAG5273A1QDBVR | [C3716049](https://www.lcsc.com/product-detail/C3716049.html) | [19,894](https://www.lcsc.com/category/1244.html?brand=100&s_z=n_3D-15) | $2.9170 @10 | [Extended](https://jlcpcb.com/partdetail/TexasInstruments-TMAG5273A1QDBVR/C3716049) |
| TI SN74HCS74DR, SOIC-14 | [C2862638](https://www.lcsc.com/product-image/C2862638.html) | 1,665 | $0.3819 @5 | [Extended](https://jlcpcb.com/partdetail/TexasInstruments-SN74HCS74DR/C2862638) |
| TI SN74LVC1G32DBVR | [C10096](https://www.lcsc.com/product-detail/C10096.html) | [128,260](https://www.lcsc.com/category/975.html?lcsc_vid=EVlZVV1eFgdfAlECTwINXgJWRFZbVgdXQFlaU1FUFgQxVlNeQFlfXlRQR1laUDtW) | $0.0636 @10 | [Extended](https://jlcpcb.com/partdetail/TexasInstruments-SN74LVC1G32DBVR/C10096) |
| JST BM04B-GHS-TBT(LF)(SN) | [C161692](https://www.lcsc.com/product-image/C161692.html?whichImg=sch) | 49,170 | $0.3036 @5 | [Extended SMT](https://jlcpcb.com/partdetail/JST-BM04B_GHS_TBT_LF_SN/C161692) |

The sensor price is especially variable. An older [LCSC listing](https://www.lcsc.com/de/product-detail/C3716049.html) shows $1.6782 at ten, and a JLC snapshot showed $1.6630. I would budget using the higher figure until quoting the actual assembly order.

At the displayed prices, r1's components cost approximately **$4.01 per board**, including two connectors and the estimated passives, before PCB fabrication, assembly and attrition.

### Can JLC assemble the rear headers?

**Yes.** C161692 is specifically listed as vertical SMT, with Economic and Standard placement support.

However, the complete r1 board requires double-sided placement.

| Assembly approach | Published setup + stencil | Recommendation |
|---|---:|---|
| Economic, front only | $9.71 | Hand-solder both GH headers for the prototype |
| Standard, single side | $33.77 | Less attractive for this particular board |
| Standard, double side | $67.54 | Factory placement of everything |

Sources: [JLC assembly pricing](https://jlcpcb.com/help/article/pcb-assembly-price) and [assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities).

Standard assembly also has a 70 × 70 mm minimum working dimension, so the 31 × 23 mm boards need suitable panelization or rails. Additional handling, feeders and fixture charges apply.

For fourteen boards, the published setup-and-stencil difference alone is approximately $4.13 per board. The GH headers have accessible solder tails and mechanical tabs. Hand assembly is economically reasonable at this quantity, provided the grounded anchors receive adequate heat and every connection is inspected.

---

## 5. Pre-made cables

The correct mating housing is **GHR-04V-S**, using four SSHL-002T-P0.2 contacts per end. The [JST GH catalogue, pp. 1–3](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf) specifies 26–30 AWG wire and 0.76–1.00 mm insulation diameter for those contacts.

I could verify commercial straight-through cables in three requested lengths. Amazon US and direct AliExpress product pages were inaccessible during this review. I found indexed AliExpress listings but could not establish their exact four-position option prices or wiring from the seller pages. I have separated those from the verified alternatives.

### Cable listings

| Listing | Length | Price per cable | Pin mapping |
|---|---:|---:|---|
| [Aerotate 04270004048406 — DigiKey](https://www.digikey.com/en/products/filter/specialized-cable-assemblies/467?s=N4IgjCBcoLQBxVAYygMwIYBsDOBTANCAPZQDaIArAOwCcAzCALoC%2BrQA) | 200 mm | $6.00 | **Confirmed 1:1** |
| [Aerotate 04270004048407 — DigiKey](https://www.digikey.com/en/products/filter/specialized-cable-assemblies/467?s=N4IgjCBcoLQBxVAYygMwIYBsDOBTANCAPZQDaIArAOwCcAzCALoC%2BrQA) | 300 mm | $7.00 | **Confirmed 1:1** |
| [Aerotate 04270004048408 — DigiKey](https://www.digikey.com/en/products/filter/specialized-cable-assemblies/467?s=N4IgjCBcoLQBxVAYygMwIYBsDOBTANCAPZQDaIArAOwCcAzCALoC%2BrQA) | 400 mm | $8.00 | **Confirmed 1:1** |
| [3DXR GH4–GH4 soft silicone](https://www.3dxr.co.uk/products/3dxr-jst-gh-4pin-to-4pin-cable) | 400 mm | £1.95 | Pixhawk compatible, explicit mapping unconfirmed |
| [CubePilot HX4-06296 — NW Blue](https://nwblue.com/products/can-cable) | 500 mm | From $3.00, exact variant unconfirmed | GH4 both ends, mapping unconfirmed |
| [Beyond Robotix shielded CAN](https://www.beyondrobotix.com/products/shielded-can-cable) | 500 mm | From £3.60, exact variant unconfirmed | GH4 both ends, mapping unconfirmed |
| [Aerotate 04270004048409 — DigiKey](https://www.digikey.com/en/products/filter/specialized-cable-assemblies/467?s=N4IgjCBcoLQBxVAYygMwIYBsDOBTANCAPZQDaIArAOwCcAzCALoC%2BrQA) | 600 mm | $9.00 | **Confirmed 1:1**, fallback for 500 mm |
| [AliExpress 1005008300769381](https://www.aliexpress.com/item/1005008300769381.html) · [price archive](https://www.pricearchive.org/aliexpress.com/item/1005008300769381) | 200 mm | $0.115 indicative, ten-pack | Double-ended option, 4P mapping unconfirmed |
| [AliExpress 1005009294680802](https://www.aliexpress.com/item/1005009294680802.html) · [price archive](https://www.pricearchive.org/aliexpress.com/item/1005009294680802) | 200/300 mm | Exact option unconfirmed | Both-end termination unconfirmed |
| [AliExpress 1005012751738998](https://www.aliexpress.com/item/1005012751738998.html) · [price archive](https://fr.pricearchive.org/aliexpress.com/item/1005012751738998) | 500 mm | $0.40 indicative, ten-pack | 28 AWG double-ended, mapping unconfirmed |

Aerotate explicitly specifies straight-through wiring in its [manufacturer cable datasheet](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8901/DroneCAN%20%20I2C%20Distribution%20Cable%20Datenblatt.pdf) and [product description](https://aerotate.com/products/dronecan-i2c-cable-jst-gh-4pin).

### Recommended trial purchase for two arms

| Length | Quantity | Intended hop |
|---|---:|---|
| 200 mm | 2 | J5–J6 |
| 300 mm | 6 | Hub–J1, J1–J2, J4–J5 |
| 400 mm | 2 | J2–J3 |
| 500 mm | 2 | J3–J4 |

The four-wire mapping must be `1→1, 2→2, 3→3, 4→4`. Verify all four conductors and absence of shorts before applying power. A reversed assembly puts 3.3 V on ground.

If an exact verified 500 mm cable remains unavailable, the documented 600 mm option brings the installed six-board harness to 2.1 m. The resulting estimated SDA capacitance is 304 pF, reinforcing the need for the electrical fix above. Confirm that the extra slack clears the moving joints.

**Release recommendation:** Prototype the interrupt-latched design, validate one complete six-node harness through repeated cold starts and injected resets, and measure angle noise and bus waveforms before committing to the full fourteen-board batch.

**Verdict: NOT ORDER-READY**
