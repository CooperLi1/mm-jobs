<!-- reviewer: gpt-6.3-astra, 2026-12-14 18:57 -->
**I would hold tomorrow’s assembly order until the placement file is corrected.** The joint-board electrical design looks sound for a prototype. I found two assembly-data problems, a mechanical stack discrepancy, and a separate wiring error in the current hub r2 PCB.

## Findings

1. **Blocker — U1 and U3 placement rotations are wrong against the exact library footprints.**

   `CPL_r2.csv:11,13` specifies 270° for both. `verify.py:191` derives these rotations from an unrelated SOT-23-6 proxy.

   I retrieved the exact numbered footprints from the JLCEDA/EasyEDA official library for [C3716049](https://easyeda.com/api/products/C3716049/components) and [C128411](https://easyeda.com/api/products/C128411/components). Both have pin 1 at bottom right at zero rotation. Your PCB requires upper left.

   **Fix:** Change both to **180°** under that library convention. Confirm the actual JLC placement preview before releasing assembly.

   | Part | CPL now | Recommended | Pin 1 on PCB |
   |---|---:|---:|---|
   | U1 | 270° | **180°** | Upper left |
   | U2 | 0° | 0° | Lower left |
   | U3 | 270° | **180°** | Upper left |
   | U4 | 0° | 0° | Lower right |
   | J1 | 270° | 270° | Upper signal |
   | J2 | 90° | 90° | Lower signal |

   JLC's actual machine orientation remains subject to its [placement conventions](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2).

2. **Blocker — The current hub r2 LTC4311 pinout is incorrect.**

   I checked the adjacent hub because the joint boards depend on it. `../hub_r2/make_pcb.py:183–184`, `verify.py:26` and the saved hub PCB all contain the same error.

   [Analog Devices LTC4311, p. 2](https://www.analog.com/media/en/technical-documentation/data-sheets/4311fa.pdf#page=2) specifies the SC70-6 pinout below.

   | Pin | Function | Currently connected | Correct connection |
   |---|---|---|---|
   | 1 | VCC | CK | ARM |
   | 2 | GND | GND | GND |
   | 3 | ENABLE | DAT | ARM |
   | 4 | BUS2 | ARM | DAT |
   | 5 | GND | NC | GND |
   | 6 | BUS1 | ARM | CK |

   **Fix:** Change U10/U11 to `ARM GND ARM DAT GND CK` with the appropriate side suffixes, update the independent pin table, reroute and regenerate the hub.

   This requires no joint-board copper change.

3. **Blocker — Regenerating the joint board silently reverts U4.**

   `BOM_r2.csv:5` correctly specifies MAX809R C347370. However, `make_pcb.py:82–83`, `positions.csv:14` and `joint_chain.kicad_pcb:2990` still specify TCM809SVNB713.

   A full rebuild overwrites the correct BOM. Running `verify.py` independently opens the CPL for writing at line 192, then fails the value comparison at line 198.

   **Fix:** Update the generator to MAX809R with C347370 and regenerate consistent outputs. Validate all BOM and placement records before opening the destination CPL for writing.

4. **Should-fix — The documented spacers would likely saturate the sensor with the current arm CAD.**

   `DESIGN.md:97` specifies 1.5 mm spacers. However, `../../cq/leader_arm.py:59–64,230` already incorporates the changed sensor stack through taller lid bosses.

   I confirmed the original [TI Figure 6-2 drawing](https://www.ti.com/ods/images/SLYS045C/GUID-ACAEEA6D-E6E9-43F9-B2A2-002F679A74DA-low.svg). The Hall element is 0.73 mm below the package top. The XY placement correction **(+0.12, −0.40 mm) is correct**, using [TI’s recommended average package dimensions](https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/1309963/tmag5273-hall-element-location-unclear).

   | Current rev6j assembly | Nominal Hall gap | Estimated field |
   |---|---:|---:|
   | Without additional spacer | 3.33 mm | 43.9 mT |
   | With 1.5 mm spacer | 1.83 mm | 90.4 mT |

   The latter exceeds the configured ±80 mT range under the existing field model.

   **Fix:** Use **no additional spacer with rev6j**. Retain the spacer instruction only for the legacy lid. Measure raw XY peaks through a full rotation.

5. **Should-fix — MAX809R is appropriate, but firmware must allow up to 560 ms.**

   [UMW MAX809 datasheet, pp. 3 and 6](https://www.umw-ic.com/static/pdf/2943307a3a3eccc7904ec6264e19b00c.pdf#page=6) confirms the requested part and timing.

   | Parameter | Value |
   |---|---:|
   | Nominal rising threshold | 2.63 V |
   | Maximum rising threshold across temperature | 2.76 V |
   | Reset release minimum / typical / maximum | 150 / 240 / 560 ms |
   | Estimated six-board remote supply | 3.004 V |
   | Estimated release margin | **244 mV** |

   The 150 and 240 ms figures are both correct. The minimum reset duration comfortably covers the TMAG5273's 270 µs startup specification. The delay table is specified at 25°C unless otherwise indicated.

   **Fix:** Keep C347370. Wait at least 600 ms after rail stabilization for initial room-temperature bring-up, with additional qualification over temperature. Measure the remote rail and `/CLR` during startup and brownouts.

6. **Should-fix — Enumeration needs explicit POR handling and protection against unintended INT edges.**

   The intended conversion interrupt configuration is correct.

   | `INT_CONFIG_1` field | Value |
   |---|---|
   | `RSLT_INT` | `0x80` |
   | `INT_STATE` pulsed | `0x20` |
   | `INT_MODE` dedicated INT | `0x04` |
   | Combined | **`0xA4`** |

   [TMAG5273 Table 8-11, p. 46](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=46) confirms this.

   Cold startup defaults to standby with interrupts disabled. R5's initial rising edge occurs while U4 holds the latch cleared. There is no documented normal startup conversion interrupt that should prematurely open the gate.

   However, U2 accepts **any rising INT edge** after reset release. TI explicitly describes an INT pulse when waking from sleep over I²C on [p. 18](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=18). Also, `CONV_STATUS.POR` defaults to one and requires write-one-to-clear under [Table 8-27, p. 49](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=49).

   **Fix:**
   - Keep sensors in standby during enumeration. Avoid sleep transitions.
   - Verify the new address before enabling `0xA4`.
   - Write `0x10` to register `0x18` to clear the expected startup POR and confirm it cleared.
   - Complete the individual conversion trigger with STOP and keep the bus idle through conversion and INT release.
   - Treat subsequent POR indications as faults requiring a complete arm restart.

7. **Should-fix — Push-pull SCL is conditionally acceptable. Absence of clock stretching remains unconfirmed.**

   U3's output drives a separate downstream segment, so there is no direct contention with the hub's open-drain SCL.

   TI documents SCL as bidirectional and permits interrupt output on SCL in modes 3 and 4. I found no explicit manufacturer guarantee that TMAG5273 never stretches SCL under all operating and recovery conditions. [TMAG5273 pp. 4, 14 and 46](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=14).

   A downstream pull-low against U3 driving high could demand approximately 33 mA through R3 before accounting for driver resistance. The hub cannot observe a downstream stretch.

   **Fix:** Permanently prohibit SCL interrupt modes. Scope both sides of R3 during enumeration, acquisition and reset. Obtain TI confirmation or qualify the behavior experimentally before production. If stretching occurs, this architecture needs bidirectional clock isolation.

8. **Should-fix — Bus timing and complete power discharge require bench qualification.**

   I reproduced `budgets.py`'s six-board estimates of 295 pF and 550 ns passive SDA rise time. The proposed 2.2 kΩ plus correctly wired LTC4311 is reasonable. The [accelerator specification, p. 3](https://www.analog.com/media/en/technical-documentation/data-sheets/4311fa.pdf#page=3) supports 400 pF at 400 kHz.

   The five intervening gates delay the sixth sensor's SCL relative to shared SDA. The controller must preserve data hold time until the farthest SCL actually falls.

   Additionally, the current hub uses `TPS2553DRVR-1`, which lacks the integrated quick-discharge function of `TPS25530DRVR-1`. [TI device comparison, p. 3](https://www.ti.com/lit/ds/symlink/tps2553.pdf#page=3).

   **Fix:** Provide active discharge or qualify a sufficiently long power-off interval. Verify near-zero remote voltage before restarting. Measure first and last SCL, SDA, ACK voltage, data setup/hold and ringing at 350 kHz against [Fast-mode timing requirements](https://www.nxp.com/docs/en/user-guide/UM10204.pdf#page=44).

9. **Should-fix — Flush JST connectors need an explicit panelization check.**

   The customized MP lands in `make_pcb.py:44–48` stop 0.30 mm inside the outline. JLC permits 0.20 mm routed copper clearance but requires 0.40 mm for V-cut. Its Economic assembly guidance also recommends more than 0.30 mm component-edge clearance. [JLC capabilities](https://jlcpcb.com/capabilities/Capabilities) and [assembly FAQ §14](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2).

   **Fix:** Use routed separation at the connector edges, with breakaway tabs elsewhere. Confirm the housing mouths land at ±15.50 mm in the placement preview and that the retention tabs overlap their modified lands. The CPL uses housing centers, which differ from the exact library model origins.

10. **Note — The enumeration gate is electrically correct.**

    `make_pcb.py:74–87` implements the intended chain.

    ```text
    U1.5 INT ── R5 10k pull-up ── U2.3 CLK
                                  U2.2 D    = 3V3
                                  U2.4 /PRE = 3V3
    U4.2 /RST ────────────────── U2.1 /CLR
                                  U2.5 Q    → U3.6 C

    SCL_IN → U3.3 A
    GND    → U3.1 B
    U3.4 Y → R3 100Ω → SCL_OUT
    ```

    [SN74LVC1G97 Table 7-1, p. 10](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=10) confirms that B low gives `Y = A AND C`.

    | OPEN | SCL_IN | SCL_OUT |
    |---:|---:|---:|
    | 0 | 0 | 0 |
    | 0 | 1 | 0 |
    | 1 | 0 | 0 |
    | 1 | 1 | 1 |

    The rising edge following the approximately 10 µs active-low INT pulse permanently opens the stage until reset. Readdressing itself is enforced by firmware sequencing.

    **Fix:** None to the gate wiring. The proposed `6A 0C 81` first address write is also correct under [TMAG5273 Table 8-15](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=47).

11. **Note — All joint-board pin assignments are correct.**

    I checked the generator and saved PCB against the component references.

    | Device | Verified pin order, ascending |
    |---|---|
    | U1 | SCL, GND, TEST grounded, VCC, INT, SDA |
    | U2 pins 1–7 | /CLR, D, CLK, /PRE, Q, /Q, GND |
    | U2 pins 8–14 | /2Q, 2Q, /2PRE, 2CLK, 2D, /2CLR, VCC |
    | U3 | B, GND, A, Y, VCC, C |
    | U4 | GND, /RESET, VCC |
    | J1/J2 | GND, 3V3, SDA, SCL |

    The unused flip-flop is terminated correctly. The four connector retention tabs are grounded. Both connector orientations match the Qwiic order.

    References include [TMAG5273 p. 4](https://www.ti.com/lit/ds/symlink/tmag5273.pdf#page=4), [HCS74 p. 3](https://www.ti.com/lit/ds/symlink/sn74hcs74.pdf#page=3), [LVC1G97 p. 3](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=3), [UMW MAX809 p. 3](https://www.umw-ic.com/static/pdf/2943307a3a3eccc7904ec6264e19b00c.pdf#page=3) and [JST SH mounting drawing](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf).

    **Fix:** None.

12. **Note — Remaining layout and fabrication checks passed.**

    I inspected both renders, the routed copper and the existing DRC report, and independently ran the read-only portions of the verification script.

    - All 64 pads match the expected nets.
    - All 11 archived fabrication files match their exports.
    - All 13 fitted components are represented.
    - The 28 vias have 0.30 mm drills and 0.60 mm lands.
    - Minimum copper clearance to screw heads is 0.394 mm.
    - C1, C2, C3 and C7 provide reasonable local 100 nF bypass placement. C6 supplies additional bulk capacitance.

    I found no further copper-layout blocker. Physical testing and the JLC assembly preview remain outstanding. No files were modified.

**Verdict — ORDER AFTER FIXES.**