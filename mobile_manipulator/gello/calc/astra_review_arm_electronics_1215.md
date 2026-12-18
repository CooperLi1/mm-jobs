<!-- reviewer: gpt-6.3-astra, 2026-12-14 17:55 -->
**I would hold both PCB orders and the full mechanical print.** The architecture is workable, but there are several concrete assembly failures and electrical margins that need resolving first.

I reviewed the requested source, reports and renders read-only. Rev6h cloud results and an updated magnet cap appeared during the review, so I incorporated those too. The rev6h stage B report was still incomplete.

## Findings, most severe first

1. **Blocker — mechanics — The upper arm fails the 30 N sideways load case.**

   `strength_check.py:34–37` checks the upper arm in vertical bending only. `leader_arm.py:768–771` gives it a 12 × 22 mm section.

   I checked the nominal joint configuration `(153, 0, −10, 10, 78, −118)` in degrees. A sideways 30 N load produces about 20.5 N·m at the upper-arm root. The measured CAD section modulus is approximately 487 mm³ in that direction, giving **42 MPa against the stated 25 MPa allowable**, even assuming solid plastic. The targeted interference checks were clear.

   **Fix:** Increase the root's transverse thickness, starting around 17–18 mm, and recalculate both bending directions, torsion and gravity using the actual printed section. Check the forearm and wrist similarly. Proof-load the finished assembly before relying on the 30 N rating.

2. **Blocker — electronics — The 3.3 V supply has inadequate guaranteed headroom.**

   `hub/make_pcb.py:26–28,74–82` specifies two Schottkys, a 500 mA PTC and an AMS1117.

   - Fourteen sensors consume 196 mA typical, 224 mA maximum.
   - The documented 350 mA MCU allowance plus CH340C already takes the conservative total to 586 mA, before the Nunchuks and miscellaneous loads.
   - The AMS1117 specifies up to 1.3 V dropout at 800 mA. At 4.75 V input, only 150 mV remains for the diode, fuse and wiring under that design assumption.
   - Reading sensors sequentially does not switch off their supply current.
   - The 350 mA figure resembles Espressif's Wi-Fi peak. It is not a verified BLE operating budget.

   The fuse will not necessarily trip on brief peaks, but regulation and USB current compliance are unproven. Ordinary USB 2.0 also limits consumption before configuration. [Infineon datasheet](https://www.infineon.com/assets/row/public/documents/30/49/infineon-tle5012b-exxxx-datasheet-en.pdf) · [AMS1117 datasheet](https://datasheet.lcsc.com/datasheet/pdf/e6935943fc6b1bbf350a1a0f3e90dc4a.pdf?productCode=C6186) · [USB power requirements](https://ww1.microchip.com/downloads/en/AppNotes/en562783.pdf)

   **Fix:** Use a ceramic-stable low-dropout regulator with adequate thermal margin or a 1 A buck converter. Establish a supported power-source specification, manage startup current, and measure the farthest sensor rail during radio transmission.

3. **Blocker — order — The hub fabrication ZIP contains 29 open vias intersecting solder pads.**

   I independently compared the actual ZIP's drill, solder-mask and paste files. **29 distinct 0.3 mm via drills intersect exposed SMT pads**, excluding the WROOM's intentional thermal holes. Examples include J1 VBUS, U1 CLK and C6 GND.

   Evidence: `fab/hub.drl:110,167,263`, `hub-F_Paste.gtp:95,209`, `hub.kicad_pcb:21041–21054,33253–33266`. The autorouter permits same-net vias inside pads in `pcb/handle/autoroute.py:103–107`.

   This creates solder-wicking and assembly-yield risks despite clean electrical DRC. [JLC via-in-pad guidance](https://jlcpcb.com/blog/via-in-pad-pcb)

   **Fix:** Exclude exposed SMT pads from via placement regardless of net, reroute, and repeat the drill-versus-mask intersection test. Avoid paying for filled and capped vias on this board.

4. **Blocker — mechanics — The sensor-board mounting bosses have no pilot holes.**

   `leader_arm.py:226` places the intended `.cut(cyl(1.7,...))` after an inline `#`. Python ignores it. This is exactly `LESSONS.md:2485` rule P30.

   Additionally, the M2×6 screws at `leader_arm.py:341` extend approximately 0.9 mm beyond the lid. `check_arm.py:79–80` exempts the screw-to-lid interference.

   **Fix:** Restore the pilot cuts, size them for the selected plastic-thread-forming screw, and use a shorter screw or deeper boss. Add an actual hole-existence and screw-tip check.

5. **Blocker — mechanics — The rev6h lap nuts do not quite seat.**

   `leader_arm.py:561,626` defines a slot floor at −3.005 mm. The oriented 5.5 mm AF nut reaches −3.175 mm.

   An exact CadQuery intersection confirmed **0.121 mm³ interference per nut**. That falls below the checker's 1 mm³ reporting threshold. The nut can enter the slot but cannot reach its intended coaxial position without deformation.

   **Fix:** Deepen the slot by approximately 0.4–0.5 mm, allow for printed tolerances, and check insertion and final seating using a much tighter fastener-specific threshold.

6. **Blocker — mechanics — The specified base screws cannot engage the T-nuts.**

   `SCOPE_GELLO_LEADER.md:1130–1135` specifies M5×8 hardware. `leader_arm.py:308,742–749` specifies an 8 mm foot with ordinary through holes. An M5×8 screw ends flush with the underside.

   Also, `pair.py:102–104,148` places the clamp envelope over part of the T-plate and explicitly excludes base-against-base collisions.

   **Fix:** Specify separate foot and T-plate screw lengths. Check actual T-nut engagement and bottoming, starting with M5×14 or M5×16 for the feet. Verify the physical clamp seating and include all base hardware in the interference check.

7. **Blocker — order — Neither board has a fully verified manufacturing release.**

   - **Joint board:** `joint_sensor/make_pcb.py:63–81` defines the components, but the directory contains no Gerber ZIP, drill export, BOM or CPL. C123083 is the appropriate TLE5012BE1000 SO-8 candidate. The 0402 passives and header still need assigned order codes.
   - **Hub:** `BOM_r0.csv:1–21` and `fab/hub_pos.csv:1–40` account for all 39 placements. The BOM uses grouped references such as `R1-R4`, and the CPL is a raw KiCad export. Through-hole header coordinates are pin-one origins, requiring placement verification.
   - **DRC:** Joint has zero violations and zero unconnected pads. Hub has zero errors, zero unconnected pads and two intentional antenna-silkscreen warnings. These reports do not establish correct component selection or assembly suitability.

   **Fix:** Generate JLC-format BOM/CPL files with explicit designators, separate plated and non-plated drills, and verify every rotated or polarized component in JLC's placement preview. Exclude solder jumpers and mounting holes from assembly. [JLC KiCad assembly instructions](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad)

8. **Blocker — order — The USB-C footprint differs from the current HRO drawing.**

   `hub.kicad_pcb:4496–4535,4657–4660` uses 1.45 mm signal lands and 0.6 × 1.2 mm shell slots. The newer C165948 drawing specifies 1.14 mm lands and corresponding 0.6 × 1.4 mm slots. The recommended board-edge position also differs from the present placement. [HRO drawing](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948) · [Dimension comparison](https://wiki.adom.inc/adom/type-c-31-m-12/files/README.md)

   The WROOM-02 and TLE5012B package selections look correct. The TS-1187 switch family is close to the TL3342 pattern, including terminal orientation. The exact C55118371 header keying and assembly availability remain unverified.

   **Fix:** Overlay the current HRO recommended layout, including shell slots, peg holes and board edge. Verify the switch and shrouded header drawings. Keep the genuine HRO connector for the first order.

9. **Blocker — electronics — Shared SSC DATA has an unclosed logic-low margin.**

   `joint_sensor/make_pcb.py:64–73` correctly assigns the TLE5012B pins, 100 Ω SCK/CSQ, 470 Ω DATA and 100 nF decoupling. Infineon explicitly permits shared push-pull SSC with individual CSQ signals.

   The problem is cumulative loading. Every sensor has an always-enabled DATA pull-up of up to 150 µA. With 14 sensors, the other thirteen could contribute 1.95 mA. Across the transmitting sensor's 470 Ω resistor, that alone represents approximately **0.92 V**, above the ESP32-C3's 0.825 V guaranteed input-low threshold at 3.3 V. Actual behavior depends on the pull-up characteristics.

   [Infineon §§3.7–3.9 and Table 8](https://www.infineon.com/assets/row/public/documents/30/49/infineon-tle5012b-exxxx-datasheet-en.pdf) · [Espressif Table 6-3](https://documentation.espressif.com/esp32-c3-wroom-02_datasheet_en.pdf)

   **Fix:** Close the worst-case low-level budget with a lower DATA resistance or electrically isolate the two arm buses. Retain configurable resistor footprints. Test all populated boards at the farthest tap, starting around 250–500 kHz and checking CRC errors.

10. **Should-fix — electronics — Correct the SSC firmware assumptions and preserve the decoder boot behavior.**

    `SCOPE:644–653` assumes a 24-bit SSI read. The TLE instead uses bidirectional SSC with a 16-bit command, returned data and normally a 16-bit safety word.

    The decoder wiring in `hub/make_pcb.py:93–105` is correct. Pins 4/5 low, pin 6 pulled low at boot, and active-low outputs give all CS deselected. Both arm decoders share address inputs.

    **Fix:** Disable both decoders before changing address, enable exactly one, transmit MSB-first, release DATA, respect the 130 ns turnaround and 600 ns CS-off timing, and verify the safety word. Never enable both arms together. [Infineon SSC timing](https://www.infineon.com/assets/row/public/documents/30/49/infineon-tle5012b-exxxx-datasheet-en.pdf#page=26) · [74HC138 truth table](https://assets.nexperia.com/documents/data-sheet/74HC_HCT138.pdf)

11. **Should-fix — electronics — The shared-SCL Nunchuk scheme works conditionally.**

    `hub/make_pcb.py:14–17,106–109` is correct about START detection. Two identical addresses can coexist when the inactive SDA remains released high. However, either controller can hold the shared clock low, and both cables contribute SCL capacitance.

    With 4.7 kΩ pull-ups, the approximate capacitance limit is 251 pF at 100 kHz or 75 pF at 400 kHz. The actual breakout pull-ups also matter. [TI pull-up calculations](https://www.ti.com/lit/an/slva689a/slva689a.pdf)

    GPIO9 has the proper external pull-up. GPIO8 needs to be high for download mode, while GPIO2 is recommended high. A malfunctioning right controller could therefore interfere with flashing. [ESP32-C3 boot configuration](https://documentation.espressif.com/esp32-c3-wroom-02_datasheet_en.pdf#page=13)

    **Fix:** For the first pair, I recommend a two-channel I²C switch with a reset provision. Otherwise use serialized open-drain transactions at 100 kHz, clock-stretch handling, timeouts and recovery, and test boot with both controllers attached.

12. **Should-fix — electronics — USB protection and power routing need refinement.**

    `hub/make_pcb.py:59–91` has the correct USB polarity, separate 5.1 kΩ CC resistors, diode orientation, USBLC6 pin assignments and crossed CH340C UART signals. I found no obvious swapped net.

    However, both USB interfaces stay powered when either port supplies power, with no independent VBUS detection. The OR diodes prevent direct VBUS backfeeding but do not control USB data-line attachment. C3/C4 are also approximately 16 mm from the module's actual supply pin, despite the placement comment.

    `route_result.json:2–17` shows asymmetric USB routing, with two vias on each negative signal and none on either positive signal.

    **Fix:** Add per-port VBUS-aware attachment or isolation, move bypass capacitors beside supply pins, widen the power distribution, and route USB as controlled differential pairs. Reserve Espressif's recommended 22/33 Ω series resistors on J1. [Espressif design guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html) · [USB VBUS sensing](https://www.st.com/content/st_com/en/technical-documents/an4879-introduction-to-usb-hardware-and-pcb-guidelines-using-stm32-mcus-stmicroelectronics_asset/chunk-003-topic-an4879-vbus-sensing-detection.html)

13. **Should-fix — wiring — The ribbon and Nunchuk routes have not been proved.**

    `leader_arm.py:309–315,698–712,772–774,798–805` models keepers, while `sweep_check.py:40–55` omits flexible cables and mating sockets.

    Straight segments between the modeled headers and keeper centers total approximately **1.06 m per arm**, excluding the hub lead, bends and service loops. I would buy at least 2 m of ribbon per arm for development and determine the finished length from an articulated mock-up.

    J1 has approximately 14.4 mm between the bare header mouth and rail. At J5 78°/J6 90°, `gello_r6g/stage_C/RESULT_C.md:16` already accepts hand contact with the J4 board, lid and screws. The mating plug adds further exposure.

    **Fix:** Model the actual connector and strain relief, establish fixed and moving anchors, measure every tap interval, and sweep both handed routes. Protect the J4 plug from hand loading. The encoder ribbon terminates on link 5, while the Nunchuk cord alone crosses J6.

14. **Should-fix — mechanics — The handle strength, printing and joint fits need physical qualification.**

    `strength_check.py:57–87` reports 6.8 MPa neck bending and 4.2 MPa lap shear against respective limits of 10 and 5 MPa. The latter has little margin under the script's stated ±30% uncertainty. Screw shear is assigned zero because the key is assumed to carry it, without checking the key itself.

    The 2 mm key also protrudes from the recommended bed-facing lap surface (`leader_arm.py:564`). The Ø22.25 bearing pocket, 13.0 AF press-fit hex and matched washer/spacer stacks rely on real print and hardware tolerances. The brake ear at lines 256–260 has a through Ø6 hole with no modeled M3 adjuster seat.

    **Fix:** Slice the actual orientation, provide support under the lap and tab, reinforce loaded sections with additional perimeters, and test the key, clone shell, bearing preload and hex fit on coupons. Complete the adjustable drag hardware or explicitly omit it.

15. **Should-fix — mechanics — Park geometry is promising, but hands-off stability remains unverified.**

    Rev6g's motion results are clean except for the accepted hand contact. The newer `gello_r6h/stage_A/RESULT_A.md:38–47` reports J4 restraint in both directions near park, which supports the heel design. The checks do not establish equilibrium under cable spring forces, friction variation or disturbances.

    The magnet cap changed during this review. The current `leader_arm.py:229–239` opens the previously sealed pocket and adds interference ribs. The older cloud STEP still contains the sealed version.

    **Fix:** Regenerate the final print set from current source, complete rev6h pair verification, and test repeated hands-off settling and J2-only lift-out with the actual cables fitted. Verify magnet retention and field strength across the real assembled gap.

16. **Should-fix — cost — Budget approximately $300–400 for the first complete pair.**

    The current six-axis Nunchuk design installs **12 encoder boards**, with no trigger encoders. I would order 14–16 for spares. It needs 24 bearings, 12 M8×40 bolts and 60 washers (`leader_arm.py:328–342`).

    Estimated US cash outlay, assuming two assembled hubs, front-side SMT joint assembly, and buying hardware packs from scratch:

    | Item | Estimated cost |
    |---|---:|
    | JLC hub boards, assembly and components | $40–60 |
    | Joint boards, sensors and SMT assembly | $50–75 |
    | PCB shipping and order overhead | $20–35 |
    | Bearings, magnets and fasteners | $65–100 |
    | 2020 base, plates and clamps | $30–50 |
    | Nunchuks, adapters and wiring | $35–55 |
    | PETG and print consumables | $20–30 |
    | **Total** | **$260–405** |

    These are planning estimates, without a live checkout, taxes, tools or labor. The checked-in hub BOM totals $4.53 in components at its quantity-ten prices. JLC's published assembly fees and encoder pricing support budgeting substantially above the old volume estimate. [JLC pricing](https://jlcpcb.com/help/article/pcb-assembly-price) · [Encoder listing](https://jlcpcb.com/partdetail/InfineonTechnologies-TLE5012BE1000/C123083)

    **Biggest low-risk saving:** Have JLC populate only the front of the joint boards and solder the rear through-hole headers locally. This can avoid approximately $58 in double-sided setup and stencil fees. Combine shipping, reuse existing fastener stock, and use verified Basic or Preferred components where available. Keep the two-bearing joints, genuine USB connectors and electrical protection.

## Are the connectors easy to assemble?

**Moderately easy with a prepared harness, considerably harder from loose parts.** The matching 12-way IDC pinouts are sensible, and a vise can terminate the ribbon. Each arm needs seven female IDC sockets including the hub. Provide a positioning jig, red-stripe/pin-one marks, connector exit-direction drawings, and a continuity test. The CS jumpers require soldering, with J1–J6 corresponding to JP8–JP3 respectively. The split Nunchuk cup is a good feature because the factory plug need not pass through it. The unkeyed Dupont headers and horizontal silk beside vertical pins are the weakest builder-facing detail (`hub/make_pcb.py:107–109,138`). I would secure the breakout on the base and use a keyed four-wire pigtail with individually labeled pins.

**Verdict: NOT ORDER-READY.**