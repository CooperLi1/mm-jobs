# GELLO hub r1 interface specification

Delta against `../hub/make_pcb.py`. One ESP32-C3-WROOM-02 per pair. No hub files changed. Part selection, PCB implementation and firmware are pending. Values marked [E] are design allowances.

## Netlist edits

Remove J3/J4 IDC, U6/U7 74HC138 and all CSL1–8, CSR1–8, CLK, DATA, A0–2 copper. Retain R7/R8 as 10 kΩ enable pull-downs. Repurpose C7/C8 as 100 nF switch input bypasses.

| New function | Left | Right |
|---|---|---|
| Chain clock | U1.3 IO4 → CK_L | U1.5 IO6 → CK_R |
| Chain data | U1.4 IO5 ↔ DAT_L | U1.6 IO7 ↔ DAT_R |
| Active-high power enable | U1.18 IO0 ENL, R7 to GND | U1.17 IO1 ENR, R8 to GND |
| Current-limited 3.3 V load switch | U6 IN=3V3 EN=ENL OUT=ARM_L GND=GND | U7 IN=3V3 EN=ENR OUT=ARM_R GND=GND |
| JST BM04B-GHS-TBT, vertical, positive latch | J3.1 ARM_L, .2 CK_L, .3 DAT_L, .4 GND | J4.1 ARM_R, .2 CK_R, .3 DAT_R, .4 GND |
| Clock pull-up [E] | R13 1.5 kΩ CK_L to ARM_L | R15 1.5 kΩ CK_R to ARM_R |
| Data pull-up [E] | R14 1.00 kΩ DAT_L to ARM_L | R16 1.00 kΩ DAT_R to ARM_R |
| Output bypass [E] | C9 1 µF ARM_L to GND | C10 1 µF ARM_R to GND |

Tie connector MP tabs to GND. Leave U1.10 IO10 spare. Use independent open-drain GPIO pairs, external pull-ups only. No bus mux or intermediate hub buffer. Match GH pin numbers exactly. Keep Nunchuks on J5/J6 at 0x52, shared SCL IO2 and separate SDA_L IO3 / SDA_R IO8, existing R9–11 4.7 kΩ and strapping unchanged. Verify high levels at reset, inactive SDA released, stretching and cable rise times. Keep IO9 BOOT, EN, LED, both USB functions, UART and BLE. Keep the module antenna clearance.

## Power and firmware constraints

- Use switches with active discharge, controlled rise and short protection. Target 100–150 mA limiting per arm [E], ≥62 mA continuous, ≤0.25 Ω on resistance [E], ≥3.10 V at each connector under load. Allow ~11 µF immediately across a populated chain plus switch bypass [E]. A ~2 ms ramp adds ~20 mA [E]. Verify ramp, fault recovery and discharge with all seven boards. Output capacitors and current programming must follow the actual selected switch [unverified]. Start arms sequentially. Inhibit streaming until enumeration passes.
- The two ports together reserve 124 mA. With the r0 allowances of 350 mA BLE peak and 12 mA CH340C, plus 2 × 30 mA handles and 10 mA overhead [E], allow 556 mA peak on 3V3. Replace the marginal AMS1117 path with a 1 A, 3.3 V buck [E], local bulk and close module bypass. At 4.3 V post-OR and 85% efficiency this is ~502 mA input [E] before inrush. Re-size OR losses and F1 for the supported source and wire protection. Do not assume two USB hosts share current or an unconfigured phone supplies this load. Require an authorized adequate supply before enabling both chains and radio. Validate source detection, both VBUS paths, thermal and transient performance.
- Keep pins high impedance when their rail is off. Wait ≥1 s [E] off and verify full discharge on qualification, then wait 0.5 s [E] on with SCL/SDA released before address assignment. See [DESIGN.md](DESIGN.md) for the long-low advance waveform and paired read loop. Do not multiplex these GPIOs with debug signals. Never allow a second clock driver or clock stretching downstream of a joint.
- Before reusing any r0 layout, resolve the exposed pad drills, USB connector drawing and supply/attachment concerns in `../../calc/astra_review_arm_electronics_1215.md`. Check both plug service envelopes, ESD capacitance, short protection and the switched-rail pull-ups on the revised hub. No revised hub DRC or electrical test is implied.
