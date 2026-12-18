# Task: GELLO hub board r1 (order-ready for JLC PCBA), written only in this folder (gello/pcb/hub_r1/)

Read first:
- `../hub/make_pcb.py`: r0, the style and toolchain to follow (pcbnew API generator, autoroute via `../handle/autoroute.py`, build with KiCad 9 python, DRC / exports with the KiCad 10 CLI at `/Applications/KiCad 10/...` as `../joint_chain/build.sh` does).
- `../joint_chain/DESIGN.md` and `../joint_chain/hub_changes.md`: the new joint chain.
- `../../calc/astra_review_arm_electronics_1215.md`: findings 2, 3, 8, 11, 12 apply to the hub.
- `../../SCOPE_GELLO_LEADER.md` sections 13–14, 18.3, 19.4.
- Do not edit `../hub/` (r0) or `../joint_chain/`. Copy anything you need into this folder.

## What changes vs r0
1. **Joint chains: 2 ports, LEFT and RIGHT arm.** Each is a **Qwiic / STEMMA QT connector**, JST SM04B-SRSS-TB (4-pin SH 1.0, top entry). The standard Qwiic pinout: 1 GND, 2 3V3 (switched arm rail), 3 SDA, 4 SCL. (User 12-15: all cables must be off-the-shelf Qwiic, sold on Amazon / Adafruit / SparkFun.)
   - Each arm has its own GPIO pair (bit-banged, open drain) with external pull-ups to the arm rail; values as in hub_changes.md.
   - Each arm rail goes through a current-limited 3.3 V load switch with active discharge, enabled by a GPIO pulled low at boot.
   - Suggested pins: chain L SCL IO4, SDA IO5; chain R SCL IO6, SDA IO7; ENL IO0; ENR IO1.
2. **Nunchuks: Qwiic too,** one port per arm, same SM04B-SRSS-TB pinout. The user buys an Adafruit Wii Nunchuck Breakout Adapter with STEMMA QT (Adafruit #4836), so each Nunchuk is plug-and-play with a Qwiic cable.
   - Give each Nunchuk its **own** I2C pair; no shared SCL any more (Astra #11).
   - Suggested: Nunchuk L SCL IO2, SDA IO3; Nunchuk R SCL IO10, SDA IO8. IO2 and IO8 are strapping pins and must be high at boot, so their pull-ups (4.7 k to 3V3) do that.
   - IO9 stays the BOOT button.
   - Check the strapping pins against the ESP32-C3-WROOM-02 datasheet and list them in DESIGN.md.
3. **Power (Astra #2):**
   - Replace the AMS1117 with a 3.3 V buck, at least 1 A, or a low-dropout LDO with ≥ 600 mA and dropout ≤ 0.3 V at 600 mA.
   - Pick the cheapest JLC Basic / Preferred part that meets the spec, and prefer a common one (for example TLV62569, SY8089, MP2359, or an AP2112K-class LDO if the budget fits).
   - Show the 3V3 budget in DESIGN.md: 12 joint boards at ~8 mA, the ESP32-C3 BLE peak, the CH340C, and two Nunchuks at ~2 mA.
   - Keep the 2 USB-C ports with their Schottky OR and the PTC.
4. **No vias in or touching any SMT pad, any net (Astra #3).** Fix the autorouter rule in your local copy. After routing, prove it with a drill-vs-paste/mask intersection check (script it; report 0).
5. **USB-C footprint (Astra #8):** match the CURRENT HRO TYPE-C-31-M-12 (LCSC C165948) recommended land pattern: signal lands, shell slots, peg holes, board-edge position. Cite the drawing values in DESIGN.md. Keep the USBLC6 and the 5.1 k CC resistors. Add the 22–33 Ω series resistors on the C3's native USB D+/D- if room allows (Astra #12). Place the bypass caps right at the module 3V3 pin.
6. **Remove** the IDC headers, the 74HC138s and the SSC nets.
7. **One-sided SMT assembly only:** all SMD on top, through-hole only where unavoidable (prefer none).
   - Board ≤ 60 × 45 mm if possible, 2 layers, 4 × M3 holes at the corners.
   - Keep the module antenna overhang and its keep-out.
   - Silk-label each Qwiic port: L ARM, R ARM, L NUNCHUK, R NUNCHUK.

## Deliverables
- `make_pcb.py` (generator), the board, DRC with 0 errors / 0 unconnected, gerbers + drill ZIP.
- `BOM_jlc.csv` (columns Comment, Designator, Footprint, LCSC Part #, one row per value with explicit designators) and `CPL_jlc.csv` (Designator, Mid X, Mid Y, Layer, Rotation).
  - Use the local LCSC snapshot `../../../electrical/kicad/v2_e1/out/lcsc_live_2026-12-09.txt` where parts are in it.
  - Where you can't confirm a code, leave it blank and list it as [unverified]. The handing-off agent fills those with a web search.
- STEP + top / bottom / iso renders.
- `DESIGN.md`: pin map, power budget, strapping, via check result, and what is unverified.
