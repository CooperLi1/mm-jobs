<!-- reviewer: gpt-6.3-astra, 2026-12-14 19:19 -->
**Hold the assembly order until U8/U9 placement is resolved.** The previous LTC4311 wiring blocker is fixed in r2a. I found no remaining fatal IC pinout error, but there is another placement discrepancy affecting both USB ports.

## Findings

### 1. Blocker — U8/U9 CPL rotations disagree with the exact component library

`CPL_jlc.csv:66–67` specifies 270° for both switches. `verify.py:202–203` inherits this correction from the previous board.

I retrieved the exact [C282354 numbered footprint](https://easyeda.com/api/products/C282354/components) from the EasyEDA official library. Its zero-degree pin 1 is **lower right**. The PCB requires **upper left**.

There is an important complication. [Nexperia's packing drawing](https://assets.nexperia.com/documents/packing-information/SOT505-2_125.pdf#page=2) specifies lower-left pin 1 in the tape, which would support the existing 270° rotation under [JLC's published tape convention](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2).

**Fix:** Under the exact EasyEDA footprint convention, change both offsets in `verify.py:203` to **180°**. Check the actual JLC preview before paying. If its 270° already places pin 1 upper left with leads extending left/right, retain 270°.

These are the physical acceptance targets, viewed from above with USB connectors at the bottom.

| Ref | Current CPL | EasyEDA-based CPL | Required PCB pin 1 |
|---|---:|---:|---|
| U1 | 0° | 0° | Upper left |
| U2/U3 | 0° | 0° | Lower left |
| U4 | 180° | 180° | Upper left |
| U5 | 0° | 0° | Lower left |
| U6 | 270° | 270° | Upper left |
| U7 | 90° | 90° | Lower right |
| **U8/U9** | **270°** | **180°** | **Upper left** |
| U10 | 0° | 0° | Lower right |
| U11 | 180° | 180° | Upper left |

Also confirm D1/D2 stripes left, D3 cathode right, J1/J2 facing downward and all four SH connectors facing outward.

### 2. Should-fix — U8/U9 use a wider land pattern than Nexperia recommends

The saved PCB uses 1.10 × 0.40 mm pads with opposing centres 4.30 mm apart. The exact C282354 library uses approximately 0.85 × 0.40 mm pads with centres 3.56 mm apart.

[Nexperia SOT505-2, pp. 2–3](https://assets.nexperia.com/documents/package-information/SOT505-2.pdf#page=3) specifies a 3.9–4.1 mm lead span and 4.4 mm overall recommended copper span. Your footprint spans 5.4 mm.

The leads should still overlap the existing lands, but the excess outward paste and reduced heel coverage introduce avoidable assembly risk.

**Fix:** Use the vendor SOT505-2 land pattern, retaining 0.65 mm pitch. Set pad centres to approximately ±1.775 mm and pad dimensions to 0.85 × 0.40 mm. Reconnect the manually routed USB traces in `make_pcb.py:310–338` and rerun verification.

### 3. Should-fix — USB host isolation works nominally, with residual leakage and attachment risk

`make_pcb.py:124–143` implements the intended topology correctly.

- D1/D2 have their cathodes joined at VIN. Neither host has a forward-conducting supply path into the other.
- Each USBLC6 returns to its own upstream VBUS.
- Each USB data switch is independently enabled from its own VBUS.
- Both hosts share ground.

The attachment dividers produce 3.0 V at 5 V VBUS, comfortably above the 2.0 V guaranteed HIGH threshold.

However, the [B5819W datasheet](https://datasheet.lcsc.com/datasheet/pdf/4ac2c059be7c462694ab0715ce987a85.pdf?productCode=C8598#page=1) allows 1 mA reverse leakage at 40 V and 25°C. Actual leakage at 5 V should be much smaller, but the available specification does not guarantee the required isolation over temperature.

The 1.5 kΩ bottom resistor means approximately **533 µA** of reverse leakage could raise ATTACH above its guaranteed 0.8 V LOW limit.

**Fix:** Test each port individually powered, including hot operation. Measure inactive VBUS, ATTACH and D+/D−. Require ATTACH below 0.8 V and no unintended USB attachment. If this fails, use lower-leakage reverse blocking and a defined VBUS detector.

### 4. Should-fix — USB switch enable transitions are outside guaranteed timing unless qualified

The [74LVC2G66 datasheet, pp. 4–6](https://assets.nexperia.com/documents/data-sheet/74LVC2G66.pdf#page=4) specifies a maximum control-input transition rate of 10 ns/V at 3.3 V. R21–R24 directly reproduce the relatively slow VBUS ramp.

The same device adds approximately 7.8 Ω typical peak on-resistance, with up to 20 Ω specified through 85°C. Native USB already has 22 Ω series resistors. WCH recommends direct USB connections for the CH340C.

**Fix:** For a guaranteed design, use a fast-output VBUS detector or an appropriate USB-rated switch with defined slow-enable behaviour. For these prototypes, qualify repeated attachment, both cable orientations, simultaneous hosts and sustained transfers before accepting the circuit.

### 5. Should-fix — Switched arm rails can still be back-powered through GPIOs

R13–R16, U10/U11 and C14/C15 correctly use their respective switched supplies. The 1 kΩ bleeds are appropriate.

However, a GPIO actively driven HIGH can feed the disabled arm through its 2.2 kΩ pull-up. Even ignoring additional semiconductor paths, one driven line gives approximately

\[
V_{\rm ARM}=3.3\frac{1000}{2200+1000}=1.03\text{ V}
\]

Two driven lines give approximately **1.57 V**. Waiting longer will not correct this.

The [LTC4311 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/4311fa.pdf#page=3) confirms high-impedance powered-down behaviour, but the external resistors remain connected.

**Fix:** Enforce the existing `DESIGN.md:57` sequence in firmware. Release IO4–7, disable internal pulls and external JTAG, then disable the relevant switch. Hold off for ≥200 ms and verify <0.3 V at joint six. Wait ≥600 ms after restoration before enumeration.

At 15 µF and 1.01 kΩ, discharge to 0.3 V takes approximately 37 ms without backfeed. The proposed 200 ms is generous.

### 6. Should-fix — USB current availability remains a system constraint

`DESIGN.md:59` estimates 490.6 mA on 3V3. At 4.0 V buck input and 85% efficiency, this corresponds to approximately **482 mA USB input**, including one attachment divider, before unbudgeted peaks and inrush.

Either host may carry the entire load. There is no current-sharing controller or CC advertisement measurement.

The [USB Type-C specification §2.3.4](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019_0.pdf#page=34) requires the sink to respect available source current.

**Fix:** Initially use a known, adequately authorized 5 V supply with at least 1 A available. Check hot PTC drop, cold-start inrush, BLE peaks and simultaneous arm startup. Do not assume a phone or arbitrary laptop port can supply the board.

### 7. Note — ESP32-C3 wiring and boot straps are correct

`make_pcb.py:73–93` agrees with the [ESP32-C3-WROOM-02 datasheet, pp. 10–13](https://documentation.espressif.com/esp32-c3-wroom-02_datasheet_en.pdf#page=11).

| Strap | Connection | Assessment |
|---|---|---|
| IO2 | Left Nunchuk SCL, 4.7 kΩ HIGH | Correct recommended bias |
| IO8 | Right Nunchuk SDA, 4.7 kΩ HIGH | Correct for download |
| IO9 | BOOT, 10 kΩ HIGH | Correct |

Normal SPI boot requires IO9 HIGH. IO8 may take either value. Download requires IO8 HIGH and IO9 LOW. Espressif explicitly notes that IO2 does not actually select between these modes, although pulling it HIGH is recommended.

Straps must remain valid for 3 ms after EN rises. R5/C5 provide a nominal 10 ms EN time constant.

**Fix:** None to the wiring. Disconnect the right Nunchuk if it holds SDA low during flashing. Test cold boot with both controllers attached.

### 8. Note — Buck divider and arm current limits are correct

**U4 TLV62569DBVR** has the correct EN, GND, SW, VIN, FB pin order. `make_pcb.py:144–149` gives

\[
V_{\rm OUT}=0.6(1+100/22)=\mathbf{3.327\ V}
\]

Including the specified 0.588–0.612 V feedback range and 1% resistors gives approximately 3.208–3.450 V before transients. The 2.2 µH and 22 µF combination is supported by [TI's datasheet](https://www.ti.com/lit/ds/symlink/tlv62569.pdf#page=9). [C50543](https://jlcpcb.com/partdetail/Sunlord-SWPA4018S2R2MT/C50543) is rated at 1.65 A with 3.2 A saturation.

**U6/U7 TPS2553DRVR-1** have correct WSON connections, including grounded EP and active-high enable. Using [TI equations 1–3](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf#page=17) with R27/R28 = 200 kΩ gives:

| Threshold | Current |
|---|---:|
| Minimum | 115.9 mA |
| Nominal | **135.3 mA** |
| Maximum | 157.9 mA |
| Including resistor tolerance | 114.7–159.4 mA |

The estimated 57.3 mA per arm has ample steady-state margin. The `-1` version latches off and lacks quick discharge.

**Fix:** Keep these values. Retain the bleeds and firmware fault recovery.

### 9. Note — Remaining IC pinouts and USB-C wiring pass

| Device | Verified connections |
|---|---|
| [CH340C](https://docs.sparkfun.com/SparkFun_RTK_Facet_mosaic/assets/component_documentation/CH340DS1.PDF#page=2) | TXD→ESP RXD, RXD←ESP TXD, V3 and VCC tied to 3V3, UD+/UD− correct, R232 internally pulled down |
| [USBLC6-2SC6 C2827654](https://datasheet.lcsc.com/datasheet/pdf/fc4eb899b8e4021ee1843f8c3ea5a928.pdf) | 1/6 and 3/4 flow-through pairs, 2 GND, 5 local VBUS |
| [74LVC2G66DP](https://assets.nexperia.com/documents/data-sheet/74LVC2G66.pdf#page=3) | 1–2 and 5–6 channels, 3/7 enables, 4 GND, 8 VCC |
| [LTC4311 SC6](https://www.analog.com/media/en/technical-documentation/data-sheets/4311fa.pdf#page=2) | VCC, GND, ENABLE, BUS2, GND, BUS1 |
| [HRO C165948](https://www.lcsc.com/datasheet/C165948.pdf) | Independent 5.1 kΩ CC resistors, both D+ and D− contact pairs correct, SBU floating, all shell tabs grounded |

**The earlier joint-review finding #2 is resolved.** `make_pcb.py:185–186`, `verify.py:27` and the saved PCB all contain the corrected LTC4311 assignments.

**Fix:** None.

### 10. Note — Fabrication package passes the read-only consistency checks

I inspected both renders, checked all 28 BOM codes against their component-library records and ran the non-writing portions of `verify.py`.

- All 285 pad entries matched.
- All 68 placements matched the generator's current output.
- All 11 archived fabrication files matched their exports.
- All 141 vias cleared the checked paste and mask apertures.
- Existing DRC reports zero violations and zero unconnected pads.

No files were modified. Actual JLC placement preview, live assembly availability and electrical bench testing remain unverified.

**Verdict — HOLD for U8/U9 placement confirmation and preferably correct their land pattern, then order two prototypes.**