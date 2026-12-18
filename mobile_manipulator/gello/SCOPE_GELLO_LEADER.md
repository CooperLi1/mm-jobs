# GELLO-style leader arm pair: scope (rev 0, 2026-12-06)

Research and docs only. Nothing here touches Onshape, the arm_b CAD, KiCad libraries or frozen files.
Calcs: `calc/gello_scope_calcs.py` -> `calc/gello_scope_calcs.json` (this rev); `calc/gello_calcs.py` (earlier stopped attempt, magnet field model reused).

**User targets (2026-12-06 chat):**
- Two arms.
- Under **$100 for the prototype** and under **$50 at scale**. I read both as per PAIR; to be confirmed.
- Parts from Amazon where possible.
- All 3D printed if feasible; 2020 extrusion OK.
- Try both a **short** and a **long** version.
- Drag ("stiffness") added cheaply; the leader must run for long sessions.
- Inspiration: <https://github.com/Matheshwaranpitchai/open-source-leader-arm> (SO-101 leader: AS5600 + 608 + TCA9548A + ESP32, all PLA, rubber band, ~$28 of parts per arm).

## 0. Summary

| | Recommendation |
|---|---|
| Encoder (prototype) | **AS5600 Amazon breakout + the diametric magnet in the pack**, I2C, slow filter SF=00: 0.015° RMS noise, absolute, 12-bit. ±1° INL, which a printed index jig corrects to about 0.3°. |
| Encoder (at scale) | **MT6701** (14-bit, 0.01° RMS) on our own tiny joint PCB with a CH32V003, on a 3-wire daisy-chain bus. **TLE5012B** if MT6701 is still out of stock (LCSC 0 today). |
| Bussing (prototype) | One **TCA9548A** mux per arm, star-wired to the 7 sensors; **one Raspberry Pi Pico** for both arms (I2C0 = left, I2C1 = right) -> USB CDC to the PC, ~500 Hz per arm. **No custom PCB.** Perfboard at the base only. |
| Joint | **One shared printed joint module (JM) for J1–J6.** Two 608ZZ in slip-fit pockets, retained by a screwed cap. The M8 stainless bolt is the shaft; the clamp stack is metal only. The magnet cup is pinch-clamped on the nut and its lid is screwed. The sensor board is screwed on printed standoffs at a 1.5 mm gap. The distal hub is a hex socket plus a pinch screw on the bolt head. Printed stop tab plus stop blocks. |
| Links | **Short (0.6×): all printed**, every link in one piece. **Long (1:1): 2020 for the upper arm and forearm** in printed sockets with T-nuts (centre distance set by where you clamp, so no cutting), everything else printed. |
| Gravity | **No springs (user 12-08, §18.8): the operator carries the arm, ≤ ~10 N; it rests on the park cradle.** Was: extension spring on J2, rubber band or spring on J3; each balances 70–90 % of gravity. A spring-loaded brake shoe (adjustable with an M3 screw) on J2–J4 holds the rest and keeps its drag as the pad wears. |
| Drag / feel | O-ring drag on J1, J5 and J6. Optional damping-grease gap, and optional printed gear-up into a grease cup, on J1–J3 (no wear, servo-like feel). |
| Cost / pair | Short, Amazon-only, prorated: **≈ $105** [E]. Same with AliExpress sensors and bearings: **≈ $75** [E]. Long: about +$15. Cash outlay buying whole packs: about $170 [E]. At scale with the custom joint PCB: **≈ $45–50** [E]. |

---

## 1. Follower kinematics the leader must match (from cad/arm_b, frozen)

Source: `cad/arm_b/pb.py` header + `cad/arm/params_arm.py`; limits from `cad/arm_b/FIRMWARE_REQUIREMENTS.md` "Arm joint table" (governs) and FW-ARM-COVER-LIM.

| Joint | Axis at q = 0 (frame A: x fwd, y outboard, z up) | Follower link | Follower soft limits (host) | Leader stop (= soft − 2°) |
|---|---|---|---|---|
| J1 | yaw, z, on the bar top | J2 is 162.2 above, directly over J1 | −90 .. +155 | −88 .. +153 |
| J2 | pitch, −y (+q = tool up) | L1 = 264 (J2→J3) | −10 .. +185 | −8 .. +183 |
| J3 | pitch, −y | forearm RISE 130 up, then L2 245 (J3→J4) | −181.5 .. −6 | −179.5 .. −8 |
| J4 | pitch, −y | D45 = 86 (J4→J5) | −100 .. +90 | −98 .. +88 |
| J5 | wrist yaw, z in F4 (⊥ J4) | L56 71.35 to the gripper face | −86 .. +90; covers: \|q5\| ≤ 80 | −78 .. +78 |
| J6 | roll, x (tool line) | gripper | −120 .. +120 (software only) | −118 .. +118 |
| Gripper | stroke 0–47.5 mm | — | — | trigger 0–30° maps to 0–47.5 mm |

- Right arm = mirror (y → −y). Right J4/J5 re-clock (CR-R1/R2) only changes zero offsets, which the leader's calibration absorbs.
- Coupled limits stay **on the follower host**: A6 / A9 / A11 keep-outs and FW-SELF-COLLISION. The leader cannot enforce them; the follower host clamps whatever the leader commands.
- Rule from GELLO: copy joint order, axes, zeros and signs exactly; scale only the lengths; send joint angles 1:1, so no IK is needed.

**The two sizes** (calc rows `short_s0.6`, `long_s1.0`; all-printed mass model [E]):

| | Short 0.6× | Long 1:1 |
|---|---|---|
| L1 / forearm (straight-line) / D45 | 158 / 166 / 52 mm | 264 / 277 / 86 mm |
| Reach from J2 to the handle | 440 mm | 706 mm |
| J1 spacing (pair) | 286 mm | 476 mm |
| Moving mass per arm | 0.41 kg | 0.47 kg (2020 links add ~0.1 kg) |
| Gravity torque, stretched level: J2 / J3 / J4 | 1.17 / 0.56 / 0.16 N·m | 2.1 / 0.97 / 0.25 N·m |
| Hand force to hold the arm with no balancing | 2.7 N | 3.0 N |
| Prints on a 256 mm bed | every link in one piece | L1 and forearm do not fit -> 2020 |

Error budget: 0.1° at one joint = 1.4 mm at the follower's full reach, independent of the leader's size.

---

## 2. Encoders (main question)

Specs from the datasheets: AS5600 (Infineon/ams), MT6701 (MagnTek Rev 0.1 EN and Rev 1.8 CN, which disagree), AS5048A/B, TLE5012B E1000, MT6835. Prices read 2026-12-06. LCSC prices [V] are from the LCSC product API. **Amazon pages refused automated reads, so every Amazon price is [E]** (undated search snippets); confirming them is the first open item.

| | **AS5600** | **MT6701** | AS5048A/B | TLE5012B | MT6835 | 10k pot (RV09 / WH148) |
|---|---|---|---|---|---|---|
| Amazon breakout $/unit | **~$2.8–3.2** [E] (5-packs; magnets often included) | none on US Amazon; AliExpress $2.3–2.9 [E] | ~$14 [E] | none; AliExpress $4.90 w/ magnet [E] | — | RV09 $1.10 [E] (20-pack $22.09) |
| LCSC chip, 100+ | $1.50 (C79815, **stock 0**) [V] | $1.21–1.35 (C2856764 / C2913974, **stock 0**) [V] | $12.65 (C2655181) [V] | **$2.04 (C123083, 16k stock)** [V] | $3.56 (stock 0) [V] | — |
| Resolution | 12-bit (0.088°) | 14-bit (0.022°) | 14-bit | 15-bit | 21-bit | ~8.7 ENOB on the RP2040 ADC (0.7°) |
| Noise RMS | **0.015°** (SF=00, 2.2 ms step) to 0.043° (SF=11, 0.29 ms) | **0.01°** | 0.06° | 0.08° (default) / 0.04° (FIR_MD=3) | 0.0015° | ~0.3° raw [E]; grows with wear |
| Nonlinearity (INL) | ±1° max uncalibrated | ±0.5° typ (Rev 0.1); ±1.0 typ / ±1.5 max (Rev 1.8) | ±0.8° | ±1.0° (auto-cal) | ±0.07° after self-cal | ±1–2 % of travel; drifts |
| Absolute at power-up | yes | yes | yes | yes | yes | yes |
| Rate | 150 µs sample (6.7 kHz) | 5 µs delay | 11 kHz | 23 kHz | 100 kHz | ADC-limited |
| Interface | I2C **fixed 0x36** (AS5600L: programmable, $4–6), analog, PWM 115–920 Hz | SSI (own CSN per chip; CLK/DO shared), I2C 0x06 (one alternate address only), ABZ, analog, PWM | SPI with **daisy chain** (A); I2C 4 addresses (B) | SSC, own CS per chip | SPI, own CS | analog |
| Wires per sensor | 4 (VCC, GND, SDA, SCL); 2 own + 2 shared via mux | 5 on SSI (VCC, GND, CLK, CSN + own DO, or shared DO + own CSN) | 6 shared (daisy chain) | 5 | 5 | 3 |
| Magnet | Ø6 diametric, 0.5–3 mm gap, 30–90 mT | Ø6×2.5 (Rev 0.1) / Ø8×2.5; 0.5–2 mm gap; 20–100 mT | Ø6–8 × ≥2.5, 30–70 mT | 30–50 mT, size not stated | Ø10×2.5, ≤3 mm | none |
| Calibration | offset + sign per joint; optional harmonic correction (index jig) | same | same | same + built-in auto-cal | built-in self-cal | 2-point gain + offset; re-cal as it wears |
| Long-run life | contactless, unlimited | contactless | contactless | contactless | contactless | **10–15 k cycles (WH148): fails long sessions** |

Magnets: BuyNeoMagnets 6×2.5 N35 diametric 100-pack $15.59 = **$0.16 each** [V]. Most Amazon 6×3 / 8×3 listings are AXIAL: buy only listings that say "diametrically". Field vs gap for 6×2.5 N35 (`calc/gello_calcs.json`): 163 mT at 0.5 mm, 106 mT at 1.5 mm, 83 at 2.0, 51 at 3.0, measured to the IC surface. So the AS5600 window (30–90 mT) is **~1.8–4.0 mm** to the IC top (datasheet gap 0.5–3 mm; we stay inside both): **design gap 2.5 mm, ±0.7 mm usable.** A thicker standoff fixes the gap, with M2 washers as shims.

### Recommendation
- **Prototype: AS5600 breakouts (Amazon, magnet in the pack).**
  - Noise: 0.015° RMS at SF=00, roughly 10× better than the 0.1–0.2° target before any software filter.
  - Absolute at power-up.
  - Rate: >200 Hz per channel through a mux (section 3).
  - Cheapest contactless part on Amazon. The inspiration repo proves the mechanics.
  - Weak point: ±1° INL plus magnet decentre. It is repeatable, so the human closes the loop. If wanted, the index-jig calibration below brings it to about 0.3°.
- **At scale: MT6701** (cheaper chip, 0.01° RMS, 14-bit) on our own joint board. Fall back to **TLE5012B** (only part in stock at LCSC today). Not the AS5048A (5× the price). Not pots (wear out in long sessions, and 5–10× noisier).
- **Calibration procedure** (from GELLO, SO-101, U-Arm):
  1. Per-joint **sign** (move one joint at a time).
  2. Per-joint **offset**: leader in a printed "reference pose holder" while the follower sits at its park/rest pose, then press Enter, as in the inspiration repo.
  3. Optional **index jig**: a printed disc with 8 holes at 45° pins each joint at known angles. Fit first and second harmonics per joint to remove most of the INL. One evening, once.
  4. Host clamps commands to the follower soft limits and adds a small deadband. A foot-pedal **clutch** (enable) stops hand drift from moving the follower.
- **AS5600 module gotchas** (SimpleFOC forum and datasheet):
  - Tie **DIR** to GND (floating DIR causes jumps).
  - Read the angle register in **one burst** (split byte reads jitter).
  - Set SF=00 in CONF at boot. It is volatile, so the firmware writes it every power-up; never BURN.
  - Check how the module powers at 3.3 V (some boards need the 3V3/5V pins bridged).

---

## 3. Electronics: 2 arms × 7 channels -> PC over USB

### Prototype (no custom PCB)
```
 PC ── USB ── Raspberry Pi Pico (RP2040, on the base bar, in a printed box)
               ├─ I2C0 400 kHz ── TCA9548A (0x70, left arm base) ── ch0..6 → J1..J6, trigger (AS5600 each)
               ├─ I2C1 400 kHz ── TCA9548A (0x70, right arm base) ── ch0..6 → J1..J6, trigger
               └─ GPIO ── foot pedal clutch (optional)
```
- **MCU: Raspberry Pi Pico (RP2040)** ≈ $4–6 [E] (Micro Center $3–4, SparkFun $4.60 [V]).
  - Two hardware I2C blocks give one bus per arm, read in parallel.
  - USB full-speed CDC; PIO is spare.
  - An ESP32-S3 also works but costs more and its Wi-Fi is not needed. STM32 Black Pill costs ~$11 [E]. A CH32 needs a custom board.
- **Rate:** per channel ≈ mux select + angle read ≈ 60 bits at 400 kHz ≈ 150 µs, so 7 channels ≈ 1.05 ms → **~500 Hz per arm** realistic (both arms in parallel). That beats the 200 Hz target (ALOHA works at 50 Hz). Firmware streams one binary frame of 14 angles + status + CRC + timestamp per cycle. The repo's 100 Hz comma text is a firmware choice.
- **Latency:** < 3 ms locally; the network to the robot dominates.
- **Wiring (star):** each sensor gets its own SDA/SCL pair back to the mux at the arm base; VCC and GND are shared.

  | Wires crossing | J1 | J2 | J3 | J4 | J5 | J6 |
  |---|---|---|---|---|---|---|
  | Conductors | 14 | 12 | 10 | 8 | 6 | 4 |

  - **28 AWG silicone, high strand count** (stays flexible for millions of bends at the loop radii here).
  - Soldered at the sensor (U-Arm lesson: connectors work loose).
  - **JST-XH latching** at the base perfboard only.
  - A service loop at each joint in printed screwed clips. No slip ring needed: J1 and J6 span < 250°.
- **Option to halve the wires:** a second TCA9548A (A0 high, 0x71) on the forearm, about $2 more. Crossings drop to 6 / 4 / 6 / 8 / 6 / 4. Worth it on the long version.
- **Does Amazon-only avoid a PCB? Yes.** The cost is wiring: about 14 thin wires through J1, and solder joints at each sensor. Data quality is the same as a PCB version, because the sensor chip sets the noise. The only loss is the I2C star's sensitivity to long leads: keep each run under ~1 m at 400 kHz with the module's 10 k pull-ups plus 4.7 k at the mux; if one arm is noisy, drop to 100 kHz (~150 Hz).

### At scale (custom joint PCB)
- **One 14 × 18 mm 2-layer board per joint.** MT6701 (or TLE5012B) + CH32V003 ($0.24–0.31 [V]) + LDO + two JST-SH 3-pin.
- **Bus:** a **3-wire daisy-chain bus** (3V3, GND, half-duplex UART at 1 Mbaud), Dynamixel-TTL style. Each node has a firmware ID, so **3 wires cross every joint**. 7 nodes poll in < 1 ms (> 1 kHz).
- **Base:** a Pico or one RP2040 ($0.86 [V] + flash and crystal) bridges both arm buses to USB.
- **JLC cost** [E]: about $2.0/joint board at 100+ pairs. Rough split per board: MT6701 $1.21–1.35, CH32V003 $0.25, passives and LDO $0.10, PCB $0.10, assembly and extended-part fees $0.30. ≈ **$28 per pair** for 14 boards. For a 5-pair batch, about $60 including setup and extended-part fees.
- **Stock check:** LCSC shows MT6701 and AS5600 at stock 0 today; TLE5012B (C123083) has 16 k.

---

## 4. Joint mounting (main section)

### 4.1 One shared joint module "JM" for J1–J6
Each link is one print with a **JM housing** at its proximal end (stationary for the joint it carries) and a **hub** at its distal end. Exception: links shared by two joints use a standard 4 × M3 flange so the same housing screws on. Same JM for all six joints; only the link prints differ between short and long.

Section through the joint axis (sensor end left):
```
      stationary (link k-1)                         rotating (link k)
   ┌──────────────────────────────┐
   │ cover C ── 2× M2 + nut ──┐   │
   │  [AS5600 PCB]  ← standoffs set 2.5 mm gap (+ M2 washer shims)
   │      ↕ gap               │   │
   │  ┌─[magnet Ø6×2.5]─┐     │   │   magnet in cup roof, lid L (2× M2 screws), no glue
   │  │ magnet cup  MC  │ ← hex socket over the M8 nyloc nut + M3 pinch screw (zero play)
   │  └──[M8 nyloc]─────┘         │
   │   [washer]                   │       METAL-ONLY CLAMP STACK:
   │ ┌─[608ZZ #2]─┐  ← pocket, slip fit 22.10   nut–washer–inner race–spacer washers–inner race–washer–head
   │ │ [spacer: M8 washers stack, on inner races only]
   │ └─[608ZZ #1]─┘  ← pocket shoulder           (plastic never in the preload path → no creep loosening)
   │   bearing cap BC ── 3× M3×12 + hex nuts in pockets ── clamps both OUTER races axially
   │   [washer]                   │
   │   [M8 bolt HEAD, A2 stainless]──────── hub H: hex socket on the head + M3 pinch screw ── link k
   │   brake shoe BS ─ spring ─ M3 adjust screw → presses on hub OD (J2–J4)
   │   stop block (printed, 2× M3)   ← stop tab on hub H hits it at the leader stop angle
   └──────────────────────────────┘
```
- **Extrusion / link to JM:** printed links carry the housing in the same print. On the long version, a 2020 piece slides into a printed socket and is clamped by **2 × M5×10 into M5 hammer T-nuts** in two opposite slots, at each end. Centre distance is set by the clamp position (±10 mm), so the stock length need not be cut. No end-tapping, no machined parts.
- **Bearings:** two 608ZZ in slip-fit pockets (Ø22.10, not press-fit). Outer races are clamped by a screwed cap (3 × M3 + nuts in hex pockets), which satisfies V6. Inner races carry the bolt preload through steel washers.
  - Tilt slop: two bearings ~0.09°; one bearing ~0.6°, which is ~3 mm felt at the hand on a 300 mm link. One bearing is acceptable only on J5 and J6.
- **Shaft:** M8 × 40–50 hex bolt, **A2 stainless** (weakly magnetic, less field distortion), nyloc nut. One bolt length for all joints if the stacks match; otherwise two.
- **Magnet retention:** in the cup roof pocket, under a screwed printed lid (2 × M2). The cup is keyed to the nut hex and pinched by an M3; the nut is locked by the metal stack, so it cannot turn on the bolt. Roof thickness 1.5 mm gives ~2 mm of plastic plus air to the steel bolt tip.
- **Encoder PCB:** screwed with 2 × M2 to printed standoffs on cover C. The standoff height sets the 2.5 mm magnet-to-IC gap; M2 washers are the shims. Cover C screws to the housing (2 × M3), so the sensor comes off without disturbing the bearings.
- **Next link to shaft:** hub H hex socket over the bolt head (positive drive) plus a split-hub M3 pinch screw (removes hex play, which would otherwise be ~0.5–1° of hysteresis in series with the encoder).
- **Joint-limit stops:** a printed stop tab on the hub hits a printed stop block screwed to the housing (2 × M3) at the leader stop angle (table, section 1). Stops are printed plastic: the leader is moved by hand at < 5 N, so the K16 metal-stop rule for powered joints does not apply here. Stated as a named exception.
- **Drag:**
  - **J1, J5, J6:** an O-ring (kit) in a groove of the housing bore, rubbing a printed sleeve on the hub. Light constant drag, minimal wear.
  - **J2–J4:** a **spring-loaded brake shoe** (a felt or PTFE pad on a printed shoe; a kit compression spring; an M3 adjust screw). The spring keeps the force constant as the pad wears, which matters for long runs. Needed shoe force at r = 15 mm, μ 0.3, SF 1.3: J4 ≈ 46 N; J3 with a 70 % band ≈ 40 N. If kit springs are too soft, stack M8 disc springs, or tighten the M3 directly (re-tighten occasionally).
  - **Optional damping-grease** gap: a 0.3 mm annulus between the hub skirt and the housing.
  - **Optional geared drag:** a printed spur pair gears the hub up 5–10× into a small grease cup, or into a shorted $0.50 "130" DC motor. It gives a servo-like feel with almost no wear. The encoder stays on the joint shaft, so gear backlash never reaches the reading.

### 4.2 Per joint
| Joint | Housing on | Hub to | Notes |
|---|---|---|---|
| J1 (yaw) | printed **J1 base block**, screwed to the 2020 base bar with 2 × M5 + hammer T-nuts; axis vertical | turret print (rises 162.2 s to J2) | 2 × 608. Carries the whole arm moment. O-ring drag. Cable exits beside the axis in a loop clip. |
| J2 (pitch) | turret print (JM housing in the same print) | upper-arm link | 2 × 608. **J2 balance spring** post on the turret, lever on the upper arm (section 6). Brake shoe. |
| J3 (pitch) | distal end of the upper arm | forearm (cranked: rise 130 s, then L2 s) | 2 × 608. J3 band or spring. Brake shoe. |
| J4 (pitch) | distal end of the forearm | wrist link (D45 s) | 2 × 608. Brake shoe (all friction; 0.16–0.25 N·m). |
| J5 (wrist yaw) | wrist link, axis ⊥ J4 | roll link (L56 s) | 1 × 608 OK (no gravity moment at neutral). O-ring drag. |
| J6 (roll) | roll link, axis on the tool line | handle | 1 × 608 OK. O-ring drag. |
| Trigger | handle body | trigger lever | **Separate small design:** lever pivots on an M3×16 screw in a printed boss (no bearing), with the magnet in the lever at the pivot axis and an AS5600 on the handle under a screwed cover. Kit compression spring holds it open; printed stops at 0 and 30°. |

**Shared designs:** JM housing, cap BC, cover C, magnet cup MC, lid L, hub H, brake shoe, stop block (one design each, with stop blocks positioned per joint). Unique prints: J1 base block, turret, upper arm, forearm, wrist link, roll link, handle, trigger. Long version: 2020 sockets replace the printed bar sections of the upper arm and forearm.

### 4.3 Trigger section
```
     handle body ────────────────┐
     [AS5600 PCB] ← cover, 2× M2 │
         ↕ 2.5 mm                │
     [magnet] in lever boss, lid 2× M2
     lever ── pivot M3×16 + nyloc through printed boss
       └─ spring (kit) ─ pushes lever to "open" stop; "closed" stop at 30°
```

### 4.4 Long-version link socket (2020)
```
   JM housing ─┬─ socket 20.4 × 20.4, 30 deep ─┐
               │  M5×10 ─→ hammer T-nut (slot A)│ ← slide extrusion to set centre distance, then tighten
               │  M5×10 ─→ hammer T-nut (slot C)│
               └────────────────────────────────┘  2020 (200–250 mm stock, uncut)
```

---

## 5. Pair layout
- **Left and right are mirrored.** The JM and every shared part are symmetric, so they are identical. Link prints are mirrored in the slicer. The right arm gets its own sign vector and offsets in software (the follower right arm is a y-mirror).
- **Base:** one 2020 bar (400 mm short / 600 mm long) with two printed J1 base blocks on hammer T-nuts. They slide to set J1 spacing to **286 mm (short) / 476 mm (long)**, so the bimanual geometry matches the robot. Two short 2020 feet (or printed feet) and two C-clamps hold it to the desk. The Pico box sits on the bar between the arms. A printed **reference-pose holder** per arm sits on the bar (calibration and rest).
- Turret height above the bar is 162 s mm, matching the follower's J2-over-bar height.

---

## 6. Gravity (passive, cheapest that works)
| | Short 0.6× | Long 1:1 |
|---|---|---|
| J2: extension spring, zero-length approximation k·a·b = τ (anchor a above J2, lever b) | τ 1.17 N·m, a 50, b 35 mm → k ≈ 0.67 N/mm | τ 2.1 N·m, a 83, b 58 → k ≈ 0.43 N/mm |
| J3: rubber band or extension spring (forearm lever to upper-arm post) | 0.56 N·m | 0.97 N·m |
| J4: friction only (brake shoe) | 0.16 N·m | 0.25 N·m |
| J1 / J5 / J6 | no gravity moment at neutral; O-ring drag only | same |

- Real Amazon springs have initial tension and length, so they balance about 70–90 % across the range; the brake shoe holds the rest.
- GELLO and ALOHA use springs or rubber bands the same way. GELLO notes the spring force grows as you reach out, which keeps operators away from singular poses.
- Springs never wear out; rubber bands age within months, so the band is the prototype choice and the spring is the long-run choice.
- No counterweights: they add inertia and mass.

---

## 7. BOM (one pair)
Read 2026-12-06. **[V]** = price read live today; **[E]** = estimate or undated snippet. **Every Amazon line is [E]**: Amazon refused automated reads (first open item). "Used" = this pair's share of the pack.

| Item | Listing (source) | Pack $ | Count | $/unit | Qty / pair | Used $ | |
|---|---|---|---|---|---|---|---|
| AS5600 module + magnet | Amazon 5-packs, e.g. B0D7CF8S7F (Podazz, magnets incl.) / B097QNG1CN (UMLIFE, no magnet) | ~$14 | 5 | ~$2.8 | 14 | 39.2 | E |
| Diametric magnet 6×2.5 (spares, or if the pack has none) | BuyNeoMagnets | $15.59 | 100 | $0.16 | 0–14 | 0–2.2 | V |
| TCA9548A mux | Amazon DAOKAI 5-pack | $9.49 | 5 | $1.90 | 2 | 3.8 | E |
| Raspberry Pi Pico | Amazon / Micro Center | ~$5 | 1 | $5 | 1 | 5.0 | E |
| 608ZZ bearing | Amazon B0947CDCFR (PGN) | $9.95 | 10 | $1.00 | 20 (2 × J1–J4, 1 × J5–J6, per arm) | 20.0 | E |
| M8 × 45 A2 hex bolt | Amazon 10-pack | ~$9 | 10 | $0.90 | 12 | 10.8 | E |
| M8 nyloc + M8 washers | Amazon kit | ~$8 | — | — | 12 + ~60 washers | 4.0 | E |
| M3 / M2 screws + nuts | Amazon assortments (likely on hand) | ~$10 + $7 | — | — | ~110 M3, ~60 M2 | 5.0 | E |
| M5 × 14 (arm feet, 8 thick: 6 into the nut, clears the slot floor) / M5 × 10 (long version links) + hammer T-nuts | B0CG4VNT51 | ~$6.64 | 100 | $0.07 | 8 short / 16 long | 1.0 | E |
| 2020 base bar + feet | Amazon B0BMPQRY3L 10 × 300 mm | $31.99 | 10 | $3.20 | 3 short / 7 long | 9.6 / 22.4 | E |
| 28 AWG silicone wire, 4–6 colours | Amazon kit | ~$13 | — | — | ~12 m | 5.0 | E |
| JST-XH pre-crimped kit + perfboard | B09SX5JWRV / perfboard pack | ~$12 + $6 | — | — | 14 plugs, 1 board | 3.0 | E |
| Extension / compression springs | B0F6KMK7NK assortment | $6.99 | 200 | $0.035 | ~10 | 1.0 | E |
| O-rings, felt pads | kits | ~$8 + $5 | — | — | — | 1.5 | E |
| PLA / PETG filament | ~$15/kg | — | — | — | 0.5 kg short / 0.8 kg long | 7.5 / 12 | E |
| C-clamps × 2 | Amazon | ~$8 | 2 | — | 2 | 8.0 | E |
| Foot-pedal clutch (optional) | Amazon momentary foot switch | ~$8 | 1 | — | 0–1 | (8) | E |
| **Total, short, Amazon-only, prorated** | | | | | | **≈ $105** | E |
| Total, long | | | | | | ≈ $120 | E |
| Short, with AliExpress AS5600 (~$1.2 incl. magnet) + 608 (~$0.25) | | | | | | ≈ $75 | E |
| Cash outlay if every pack is bought new | | | | | | ≈ $170 | E |
| **At scale** (custom joint PCB $2 × 14, bulk 608 $0.15, bulk fasteners, 0.5 kg filament, no clamps) | | | | | | **≈ $45–50** | E |

**Against the targets:**
- **Prototype under $100: met only with AliExpress sensors and bearings (~$75), or with fasteners already on hand.** Amazon-only is about $105 [E].
- **Under $50 at scale: reachable but tight.** It needs the custom joint board and bulk bearings.
- Per arm is half of each figure.

---

## 8. Lessons from earlier leaders (links)
- **GELLO**, Wu et al. 2023, <https://arxiv.org/abs/2309.13037>, <https://github.com/wuphilipp/gello_software>:
  - XL330 servos used only as 12-bit encoders; the gearbox gives the damping we must now add.
  - Under $300 per arm.
  - Links scaled 0.5 to the follower; joint angles sent 1:1.
  - Springs or bands only on the sagging joints.
  - Offsets come from one known pose (`gello_get_offset.py`) plus a per-joint sign list. Verify signs one joint at a time; the README's Panda lists disagree.
- **SO-100/101 leader**, <https://huggingface.co/docs/lerobot/so101>, <https://github.com/TheRobotStudio/SO-ARM100>:
  - Per-joint gear ratios (1/147, 1/191, 1/345) tune resistance against each joint's gravity load. Our equivalent is per-joint brake force plus springs.
  - Calibration: mid-range plus a min/max sweep.
  - The gripper is a printed handle plus a trigger.
- **Koch v1.1**, <https://github.com/jess-moss/koch-v1-1>, <https://github.com/AlexanderKoch-Koch/low_cost_robot>:
  - The spring trigger was hard to assemble; keep ours to one screwed spring.
  - Snap-fits and screws threaded straight into plastic failed, so they switched to screws and nuts. We use nuts in hex pockets.
- **ALOHA**, <https://arxiv.org/abs/2304.13705>:
  - A rubber-band balancer made sessions over 30 min practical.
  - Joint-space mapping avoids IK singularities.
  - Teleop at 50 Hz; at 5 Hz tasks ran ~62 % slower.
- **Encoder leaders:**
  - Matheshwaranpitchai open-source-leader-arm (AS5600 + TCA9548A + ESP32, rubber band, reference-pose holder; its 608 is embedded mid-print, which we replace with a screwed cap).
  - OpenBot Giraffe servo-less leader (AS5600 + TCA9548A + ESP8266).
  - **U-Arm** <https://arxiv.org/abs/2509.02437>: $50.5 per 6-DOF leader. Screw-friction joints loosen and sag over time, so use double-sided axles. Connectors worked loose, so solder. Its leader limits sit inside the follower's.

  → Our spring-loaded brake, two-bearing modules, soldered sensors and stops inside the soft limits all come from this.
- **Sensors:**
  - SimpleFOC forum: AS5600 jitter usually comes from split byte reads or a floating DIR <https://community.simplefoc.com/t/as5600-noisy-output-unstable-velocity/1325>.
  - Klipper bench test: the MT6701 was the quietest <https://klipper.discourse.group/t/experiment-with-hall-effect-angle-sensors/1693/9>.

---

## 9. Risks, open questions, next step
**Risks**
1. **Amazon prices unverified** (automated reads refused). The BOM may move ±20 %.
2. **AS5600 INL ±1° plus magnet decentre.** Repeatable, but absolute error at J2 is ~14 mm at full reach. Fix: index-jig harmonic calibration; tolerance of magnet on axis ≤ 0.3 mm (cup pinch on the nut hex is the critical fit).
3. **Long-run drift:** brake pads wear (spring-loaded shoe mitigates), rubber bands age (springs for long runs), PLA hubs creep (pinch screws; PETG for hubs and cups).
4. **I2C star noise** on the long version (~1 m runs): mitigate with the forearm mux and 100 kHz fallback.
5. **MT6701 / AS5600 LCSC stock 0 today:** affects only the at-scale board. TLE5012B is the fallback.
6. **Leader self-collision:** the follower folds J2 to 185° and J3 to −181.5°. The printed leader must fold the same way without its own links clashing. Check in the first CAD pass.

**Open questions for the user**
- Are the $100 / $50 targets per pair or per arm?
- Printer bed size (sets whether long-version links can print in two screwed halves instead of 2020)?
- Is AliExpress OK for the AS5600 modules and 608s to get under $100?
- Foot-pedal clutch: yes or no?
- One Pico for both arms (one USB cable, recommended), or one per arm?

**Next step**
1. Confirm three Amazon listings live: AS5600 5-pack, 608ZZ, TCA9548A.
2. Print **one JM test joint** plus one AS5600 on a Pico. Measure noise, gap window and drag feel (one evening, about $10 of parts).
3. If it passes, CAD the short arm in Onshape (a new doc, not the robot docs), then the long version's sockets.

---

## 10. Handles with joystick and trigger (rev 0b, 2026-12-06, user request)

User idea: the end of each leader arm is a **grip with a thumb joystick and a trigger**.
- **Trigger** closes that arm's claw.
- **Left stick:** base forward/back + left/right (the base is holonomic X omni, strafing required: DESIGN_NOTES 2026-11-26).
- **Right stick:** base turn (x) + lift up/down (y).

User will send a reference photo; this section is refined after it.

### 10.1 Handle layout (both arms, mirrored)
```
              thumb stick (top, angled ~20° toward the thumb)
                 ◯  ← stick click = mode / slow
          ┌──────┴──────┐
          │  handle top │ ← deadman button under the thumb's side (arm enable: follower arm moves only while held)
   J6 ────┤             │
   roll   │   grip      │ ← trigger under the index finger (AS5600 + magnet on the lever pivot, kit spring, 0–30°)
   hub    │             │
          └─────────────┘  ← cover with 2× M3; handle electronics inside
```
- Grip axis along the J6 roll axis (like a flight-stick grip held level), so wrist roll stays natural. Grip prints in two halves screwed together (4 × M3 + nuts in pockets).
- **Joystick force vs leader drag:** a thumbstick needs ~1–2 N at the thumb. At ~30–40 mm from the J6 axis that is ~0.05 N·m on J6 (and similar on J5).
  - Set the O-ring drag on **J5 / J6 to ≥ 0.1 N·m** so pushing the stick does not roll the wrist.
  - The deadman button is the other guard: drive with the stick while the arm button is released and the follower arm holds still.

### 10.2 Electronics in the handle
**Prototype (Amazon, no PCB):** the handle adds ONE I2C device per arm on the **8th mux channel** (the TCA9548A has 8: ch0–5 joints, ch6 trigger AS5600, **ch7 handle ADC**).
- **ADS1115 16-bit 4-channel I2C ADC breakout** (Amazon ~$2.5–3.5 each in multi-packs [E]): A0 stick X, A1 stick Y, A2 stick click, A3 deadman button (buttons read as analog levels).
  - At 860 SPS with 4 channels ≈ 215 Hz per axis, plenty for driving.
  - No new wires through the arm beyond one more SDA/SCL pair (J6 crossing 4 → 6 conductors).
- **Joystick options:**

  | Option | Price | Notes | |
  |---|---|---|---|
  | KY-023 / PS2-style thumbstick module | ~$1–1.5 each in 5–10 packs | pots wear and drift with long use; centre deadband in software | E |
  | **Hall-effect replacement thumbstick (PS4 / Switch Pro style)** | ~$4–6 each | no wear, no drift; **recommended for long sessions**; needs a small printed mount and soldering to its 4–5 pads | E |
  | Bare ALPS-style 3D analog stick (game-pad spare, 10-packs) | ~$0.8 each | cheapest; pot wear like KY-023 | E |

- Pico firmware: reads the ADS1115 alongside the encoders and adds stick X/Y, click and deadman to the USB frame. Host software maps sticks → base / lift velocity commands with deadband, expo curve and the stick-click slow mode.

**At scale (custom PCB, which the user says is OK):** the handle board becomes a **node on the same 3-wire bus** as the joint boards.
- Parts: CH32V003 (10-bit ADC, 8 channels; $0.25 [V]) + MT6701 for the trigger + pads for the Hall stick + 2 tact switches.
- ≈ **$2.5–3 per handle board** at JLC [E]; nothing else changes in the bus or the base.

### 10.3 Cost delta per pair
| | Prototype | At scale |
|---|---|---|
| 2 × joystick | $3 (KY-023) to $10 (Hall) [E] | $2–8 [E] |
| 2 × ADS1115 / handle node | $6 [E] | +$1 over the plain trigger board [E] |
| 2 × deadman tact switch + bigger grip print | $1 | $0.5 |
| **Delta** | **≈ +$10 to +$17** | **≈ +$4 to +$10** |

Prototype short pair becomes **≈ $115–122 Amazon-only / ≈ $85–92 with AliExpress sensors + bearings** [E]. At scale ≈ $50–58 [E]: over $50 with Hall sticks; about $50 with pot sticks.

### 10.4 Open
- The photo / reference setup (grip shape, stick angle, buttons).
- **Mapping:** is the right stick y the lift (position or velocity)? Is the gripper trigger proportional, or open/close?
- Should the deadman also gate base driving, or only the arms?

### 10.5 Reference photo from the user (2026-12-06): what to take from it
The photo shows a leader pair on a black base plate on a rolling cart. Read from the photo only; dimensions not known.
- **Links = two thin parallel black bars per link**, joined every ~60–80 mm by blue printed clips that also hold the cable.
  - Much lighter than one 2020 bar and stiff in bending.
  - → For the long version, consider **twin Ø8 aluminium or carbon tubes** (Amazon, ~0.1 kg/m per pair vs 0.5 kg/m for 2020) in printed end blocks, clamped with screws. Same slide-to-length trick as the 2020 socket, so no exact cut length.
- **A small encoder board on every joint** with a white 4-pin latching plug. Short cables hop joint to joint, which looks like a **daisy-chain bus, not a star**.
  - This matches our at-scale plan (a joint board on a 3-wire or 4-wire bus) and argues for the forearm mux on the prototype.
- **Hub board on the base plate** (several 4-pin ports + a terminal block), next to the arms.
- **Printed rest / reference-pose stand** in front of each arm: the arm parks on it and calibrates against it (same as our reference-pose holder).
- **Base is a flat plate on the cart, not extrusion.** For our pair, a printed or laser-cut plate is an alternative to the 2020 bar. The 2020 bar keeps the slide-adjust spacing; a plate is simpler if spacing is fixed at 286 / 476 mm.
- Handle detail (joystick, trigger) is not clear at this resolution; a close-up of the grip would settle the grip layout in 10.1.

### 10.6 Handle inputs (user, 2026-12-06): joystick + trigger + 2 buttons per arm
User's summary: each handle gets a **joystick, a trigger and 2 buttons** (stop, resume and other functions). This supersedes the single deadman button of 10.1.

| Input | Hardware | Read by (prototype) | Read by (at scale) |
|---|---|---|---|
| Stick X / Y | thumbstick (Hall recommended, pot option) | ADS1115 A0 / A1 | CH32V003 ADC |
| Stick click | in the stick | ADS1115 **A2 resistor ladder** | GPIO |
| Button 1 | 12 × 12 tact switch (Amazon packs, ~$0.06 each [E]) | ADS1115 A2 ladder | GPIO |
| Button 2 | tact switch | ADS1115 A2 ladder | GPIO |
| Trigger | AS5600 on the lever pivot (unchanged) | mux ch6 | MT6701 on the handle board |
| Spare | — | ADS1115 A3 (optional 3rd button or arm-enable) | GPIO |

- **Ladder:** stick click, B1 and B2 pull A2 to distinct voltages through 10k / 22k / 47k to GND, over a 10k pull-up, so any press combination decodes. That is one channel for three buttons; nothing new in the arm wiring.
- **Proposed default mapping** (host software, re-mappable):
  - B1 = **pause / resume** (toggles follower motion hold).
  - B2 = **shift**: held, it gives the stick and trigger second functions, such as wrist camera, speed scale, or home pose.
  - Stick click = slow / precision mode.
- **Safety note:** these buttons are **software commands, not a safety stop.** The robot's own hardware e-stop stays the safety device. Pause must also fire if the USB link drops or the Pico's heartbeat stops (host watchdog).
- **Placement:**
  - B1 and B2 on the handle top, beside the stick, under the thumb. B1 is raised and B2 recessed, so they can be told apart by feel.
  - Trigger under the index finger.
  - The switches sit on a small printed carrier screwed inside the grip half (2 × M2). Leads are soldered and run to the handle's ADS1115 board (perfboard).
- **Cost delta:** +$0.3 per pair for the switches and resistors. The handle total in 10.3 is otherwise unchanged.

---

## 11. Operator's computer: low-income operators anywhere (rev 0c, 2026-12-06, user question)

User goal: anyone in any country, including very low-income operators, can tele-help. Many have no laptop.

### 11.1 What people own (read 2026-12-06)
| | Household has a computer (desktop / laptop) | Smartphone / mobile |
|---|---|---|
| India | ~9 % (CAMS 2023: rural ~4 %, urban ~20 %) [dataforindia.com/computers] | **~85.5 % of households have a smartphone** (NSO CMS Telecom 2025) [static.pib.gov.in/…/doc2025529560001.pdf] |
| Kenya | ~10.7 % (KDHS 2022: urban 20.6 %, rural 4.1 %) [ca.go.ke ICT-KDHS fact sheet] | 93.5 % of households have a mobile (KDHS 2022); 53.7 % of people 3+ own one (KHS 2023/24) [ca.go.ke 2023/24 ICT report] |

→ **Design for an Android phone as the host. A PC is the exception, not the rule.** Android has > 90 % share in both markets [E, general knowledge; not re-read today].

### 11.2 Host options
| Option | Cost to operator | Notes |
|---|---|---|
| **A. Their own Android phone, USB-C OTG** (recommended default) | $0 + a $2–3 OTG adapter or cable [E] | The leader plugs into the phone. The phone powers the Pico and all sensors (~100–150 mA [E], fine for OTG). It shows the robot's video and sends the leader stream over its mobile data or Wi-Fi. Long sessions need an OTG cable with charge pass-through (~$5 [E]). The small screen is the main drawback. |
| **B. Any TV + a cheap Android TV box** (bigger screen) | ~$25–40 box [E]; most homes have a TV | Same Android software. HDMI to the TV; leader on the box's USB; Wi-Fi or Ethernet. Good for long shifts. |
| C. Cheap Android tablet | ~$60–80 [E] | Bigger screen, own battery. Could be supplied with the leader in a kit. |
| D. Hub / center model | per-seat cost borne by the operator company | Like data-labelling centres in Nairobi or India: shared PCs, stable internet, power backup. The leader and software are identical. |
| E. PC / laptop | they already own it | Supported for free if the software is a web page. |

### 11.3 What this changes in the leader
1. **Host-agnostic USB.** The Pico must work on Android with **no driver and no app install**. Two ways:
   - **(i) USB HID gamepad**, composite: one "gamepad" per arm, about 9 axes (6 joints + trigger + stick X/Y) + 3 buttons, 16-bit axes = 0.0055° per count.
     - HID gamepads work on Android, Windows, macOS, Linux and in browsers (Gamepad API; Chrome for Android listed as supported).
     - The axis count cap per gamepad in Chrome is **not verified**, and the W3C spec sets none. Test it.
   - **(ii) WebUSB** vendor interface, read by a web page in Chrome on Android or PC.
   - Fallback: a small native Android app with a USB-serial library.
   - **Decide by a one-day test on a ~$100 Android phone.**
2. **The client is a web page** (Chrome) with WebRTC video + the leader stream to the robot. No install, works on phone, TV box and PC, one codebase.
3. **Low power:** stay under ~200 mA total so any phone can power it (AS5600 ~6.5 mA each × 14 + Pico ~25 mA + 2 ADS1115 ≈ 0.12 A [E]). An external power-bank port as an option.
4. **Data cost:** robot video at ~1–2 Mbit/s ≈ 0.5–0.9 GB/hour [E]. Mobile data is cheap in India and costlier in Kenya [E]. Whoever pays operators should plan to cover data, or prefer Wi-Fi or hub seats. Low-bitrate video modes help.
5. **Small screen ergonomics:** a phone stand on the leader base plate (printed, between the arms) puts the screen at eye line while both hands are on the handles.

### 11.4 Open
- Test which USB mode (HID gamepad vs WebUSB) works best on a low-end Android phone.
- Kit model (ship a tablet or TV box with the leader) vs bring-your-own phone.
- Network: latency to the robot from Kenya or India sets how much autonomy (local safety, slow speeds) the robot needs; that is outside this leader scope.

### 10.7 Decision (user, 2026-12-06): Hall-effect joysticks
User, verbatim: "Yeah, let's just do Hall." This supersedes the pot-stick options in 10.2 / 10.3 and the "prototype with pot sticks" advice given in chat.

- **Both handles use Hall-effect thumbsticks** (PS4 / Switch-Pro-style replacement sticks, ~$4–6 each [E]; listing not yet confirmed).
- Software deadband stays (small, ~3 %), plus the centre re-zero at power-up.
- **Cost:**
  - Prototype short pair ≈ **$122 Amazon-only / ≈ $92 with AliExpress sensors + bearings** [E].
  - At scale ≈ **$55–58** [E], above the $50 target. The gap is the two Hall sticks plus the handle boards. Ways to close it: bulk Hall sticks (~$2–3 each from China at volume [E]), or cheaper joint boards.
- **Open:** pick and verify a Hall stick listing. Pin-out and output: most are analog ratiometric like pot sticks (works with the ADS1115 / CH32V003 ADC unchanged). Check its supply range at 3.3 V.

### 11.5 Phone as a flat screen vs a Cardboard-style headset (rev 0d, 2026-12-06, user question)
**Context:** the robot has a stereo camera mast and a camera pod at each gripper (cad/arm_b FIRMWARE_REQUIREMENTS: "stereo mast", J6 "camera pod").

| | Flat screen (phone on a stand / TV box) | Cardboard-style headset |
|---|---|---|
| Works on **any** phone | yes | **no.** Head tracking needs a gyroscope, and many low-end Androids lack one [E]. Low-PPI screens look blurry when split per eye. |
| Depth perception | none from one view; wrist cameras + 2–3 views carry most of it (ALOHA did fine-grained tasks this way) | real stereo from the mast cameras |
| Network latency 100–300 ms (Kenya / India → robot) | harmless | **head-tracked view + latency = motion sickness.** The view must not follow the head unless the robot has a fast pan / tilt head or a wide-angle camera cropped locally on the phone. |
| Long shifts | fine | headset weight, phone heat (video decode + rendering + powering the leader over USB), eye strain; most people manage tens of minutes, not hours [E] |
| Sees the leader / handles | yes | no: blind to the hands (buttons must be findable by feel) |
| The USB cable from phone to leader | stays on the desk | tethers the operator's head to the leader |
| Bandwidth | 1 view at full res, or a 2–3 view mosaic | stereo pair: ~1.5–2× bitrate for the same per-eye resolution [E] |
| Extra hardware | printed phone stand (~$0.5 of filament) | strapped viewer ~$10–15 [E] |

**Recommendation:**
- **Flat screen is the baseline** and works for everyone.
  - The phone sits on a printed stand on the leader base between the arms, or the video goes to a TV via the box.
  - The UI shows the main view + both wrist-camera views. Optional depth aids (gripper distance read from the stereo pair) are drawn as an overlay.
- **Headset is an optional "3D cinema mode"** for operators whose phone qualifies:
  - side-by-side stereo from the mast cameras;
  - **no head tracking**, so latency causes no sickness;
  - the same web client in a strapped $10–15 viewer.
- Head-tracked VR only if the robot later gets a pan / tilt head **and** links are short (e.g. a regional hub). Not for robot #1.
- Leader impact: none beyond the printed phone stand. The USB / web design in 11.3 serves both modes.

---

## 12. Prototype PCB (rev 0e, 2026-12-06, user: "the prototype will also probably need a PCB")
The phone-first design (section 11) makes a small custom board part of the prototype: USB-C that behaves correctly with a phone as host, clean latching ports for 16 sensors, and no perfboard. Joint sensors stay **Amazon AS5600 modules** for the prototype. The custom joint boards (section 3, at scale) come in a later spin, or as an optional test panel in the same order.

### 12.1 "Leader hub" board (one per pair)
| Block | Part (cheapest LCSC meeting spec; codes to confirm at order) | Notes |
|---|---|---|
| MCU | RP2040 (C2040, $1.01 at 10+ [V]) + 16 Mbit QSPI flash + 12 MHz crystal | same firmware as the Pico plan; PIO spare |
| USB | **USB-C receptacle, 5.1 k Rd on CC1 and CC2** (so a phone sees a sink device and turns on VBUS), USBLC6-2 ESD, polyfuse 500 mA | USB device only. Draw ≤ ~150 mA, inside any phone's OTG budget. Also works with a PC on any USB-C or A-to-C cable. |
| Power | 3.3 V LDO (ME6211 / AP2112 class, ≥ 300 mA) | all sensors at 3.3 V |
| Buses | 2 × TCA9548A on-board (I2C0 → left arm, I2C1 → right arm), 4.7 k pull-ups per channel, 22 Ω series on SDA / SCL | replaces the 2 Amazon mux modules |
| Ports | 16 × JST-PH 4-pin (or XH), latching: per arm 6 joints + trigger + handle | handle port carries the handle's I2C ADC |
| Extras | foot-pedal 3.5 mm jack (optional clutch), status LED, BOOT + RESET buttons, 4 × M3 mounting holes | screwed to the base plate in a printed cover |
| Board | 2-layer, ~60 × 80 mm | |

**Handle board (2 per pair):** a tiny 2-layer board with an ADS1115 (or a CH32V003 reading the stick on its own ADC), pads for the **Hall stick**, 2 tact switches + the stick click, and a JST-PH 4-pin to the hub. The trigger AS5600 module plugs in beside it. Its panel goes in the same order.

### 12.2 JLC cost, prototype quantity [E]
| Line | Cost |
|---|---|
| Hub PCB, 5 bare (2-layer) | ~$2–7 |
| Assembly of 2 hubs (setup + extended-part fees for RP2040, TCA9548A, USB-C, ESD ≈ 4 × $3) | ~$20 |
| Hub parts × 2 (RP2040 + flash + crystal + 2 mux + LDO + passives ≈ $4–5 each) | ~$10 |
| Handle boards, 5 bare + 2–4 assembled (panelised in the same order) | ~$8–12 |
| Shipping (DHL / FedEx to the US) | ~$15–25 |
| **Order total** | **≈ $55–75**, giving 2 hubs (one spare) + 4 handle boards |

### 12.3 Effect on the prototype total (short pair, Hall sticks)
- **Removed:** Pico $5, 2 mux modules $3.8, perfboard + XH kit $3, 2 ADS1115 modules $6 → −$18.
- **Added:** the JLC order. Prorated (½ of the order, since a spare hub comes with it) **≈ +$28–38**; whole order on one pair ≈ +$55–75.

| | Prorated | Whole JLC order counted |
|---|---|---|
| Amazon-only sensors + bearings | ≈ $132–142 | ≈ $160–180 |
| AliExpress AS5600 + 608 | ≈ $102–112 | ≈ $130–150 |

**The PCB pushes the prototype over $100.** Options:
- **(a) Accept it.** Most of the PCB cost is one-time setup and shipping, which vanishes at scale. At scale the hub is ≈ $4–5 of parts, cheaper than a Pico plus mux modules.
- **(b) Day-1 bench build on a Pico + Amazon mux, then the PCB.** A Pico works on a phone with a USB-C-to-micro-B OTG cable. This proves joints, noise and feel first, and the PCB lands with the lessons in it.
- **(c) Put the first joint-board test panel in the same order** (MT6701, or TLE5012B if MT6701 is still stock 0) to de-risk the at-scale path. Shipping is shared; about +$10–15 [E].

### 12.4 Rules carried over
- Cheapest in-stock LCSC part that meets spec (user rule).
- JLC for PCBs.
- Connectors latching (JST-PH / XH), sensor leads soldered at the module end.
- Board screwed down (no VHB).
- Ownership: this is a leader-only board, not a robot board. Draw it in its own KiCad project under cad/gello (not the robot's electrical/kicad libraries) once the user approves; the electrical session can review.

---

## 13. Board architecture rev 2 (2026-12-06, user feedback on section 12)
User:
- "make sure it can connect to like a ton of different devices"
- RP2040 may not be cheapest, maybe a cheap ESP32
- no foot pedal
- prototype maybe 2 plugs (phone and computer)
- "bring as many things onto the board as possible … assembly … pretty much trivial"

**Supersedes section 12:** MCU, foot-pedal jack, the Amazon sensor modules on the PCB path.

### 13.1 Connecting to "a ton of devices"
- **Device-side connectors in the field** [E, general knowledge]:
  - Android phones: USB-C on most sold since ~2019–20; micro-USB on older and very cheap phones still in use.
  - iPhone: Lightning up to the 14, USB-C from the 15.
  - PCs: USB-A everywhere, USB-C on newer ones.
- **Our side:** one **USB-C receptacle** (device). Any host is reached with a $1–3 cable: C-to-C, A-to-C, or a micro-B OTG-to-C cable for old Androids. The variety lives in the cable, not the board.
- **Wireless removes the cable question entirely:** a **BLE** link. Almost every Android since ~2013 and every PC / Mac has Bluetooth LE.
  - Power then comes from any phone charger or power bank into the same USB-C port.
  - **Software access with no install:**
    - Chrome (Android, Windows, macOS, ChromeOS) has Web Bluetooth.
    - The wired USB path uses Web Serial on desktop Chrome and Google's web-serial-polyfill (Web Serial over WebUSB) on Android Chrome. **Both to be tested on a low-end Android.**
    - iPhone Safari has neither, so iPhones need a small native app (BLE via CoreBluetooth). Low priority: iPhone share is small in the target markets [E].
- **Rate over BLE:** 7.5–15 ms connection interval with several notifications per interval → 14 angles + sticks (~40 bytes) at **≥ 200 Hz in batches**, +10–20 ms latency. Small next to 100–300 ms of internet. Frames carry a sequence number and timestamp; the host uses the latest.

### 13.2 MCU choice (prices: RP2040 [V] earlier today; others from LCSC page snapshots, undated → [E])
| MCU | LCSC | ~Price | USB | Wireless | Notes |
|---|---|---|---|---|---|
| CH32X035G8U6 | C7437027 | **$0.28–0.55** | FS device + PD PHY | none | cheapest wired option; thinner tooling / community |
| RP2040 (+ flash + crystal) | C2040 | $0.86–1.01 + ~$0.2 [V] | FS device (HID / WebUSB / CDC) | none | easy firmware, PIO |
| **ESP32-C3FH4** (+ 40 MHz crystal, PCB antenna) | C2858491 | **$1.3–1.65** (1k+ to 1+) | fixed USB-Serial/JTAG (CDC only; no HID / WebUSB device classes) | **Wi-Fi + BLE 5** | **recommended: wired CDC + BLE covers phone and PC** |
| ESP32-C3-MINI-1 module | C2838502 / C2934569 | $2.2–3.3 | as above | as above | no RF layout risk; ~+$1 |
| ESP32-S3FN8 | C2913196 | $2.8–4.1 | full USB OTG (HID, WebUSB) | Wi-Fi + BLE | most flexible, priciest |

**Recommendation:**
- **ESP32-C3** on the hub. The ~$0.5–1 over a wired-only MCU buys BLE: no cable compatibility problem, and the phone can be anywhere on the desk.
- **Prototype:** use the **C3-MINI-1 module** (pre-certified antenna, no RF layout risk).
- **At scale:** move to the bare C3FH4 chip with a PCB antenna once the layout is proven.
- **Fallback:** CH32X035, if a wired-only version is ever wanted at the lowest cost.

**"2 plugs" for the prototype**, read as testing on a phone AND a computer. The board gives **USB-C wired + BLE wireless**, so a phone and a PC can each be tried either way. I can add a second USB-C if both must be wired at once. (Asked in chat.)

### 13.3 Bring everything onto boards (trivial assembly)
Three board types, all in one JLC order:
1. **Hub (1 per pair).**
   - ESP32-C3 (MINI module on the prototype), USB-C (5.1 k Rd ×2, ESD, polyfuse), 3.3 V LDO, 2 bus ports (one per arm), status LED, BOOT / RESET.
   - Screws to the base plate.
   - **No foot pedal.**
2. **Joint board (6 per arm, 12 per pair), one design.**
   - Parts: encoder IC + **CH32V003** ($0.24–0.31 [V]) + LDO-free (3.3 V from the bus) + 2 JST-SH 4-pin (bus in / out).
   - **Encoder IC:** TLE5012B (in stock, $2.04 [V]) unless MT6701 / AS5600 are back in stock.
   - Size ~14 × 18 mm, 2 M2 screw holes at the standoff pattern of the joint cover (section 4.1).
   - Each node has a firmware ID set over the bus at first boot.
   - **4-wire daisy chain** (3V3, GND, + I2C SDA / SCL with the CH32V003 as I2C target, or 1-wire half-duplex UART + spare): **one short pre-made cable per joint, plug to plug.** No mux, no star wiring.
3. **Handle board (1 per arm).**
   - CH32V003 (ADC for the Hall stick) + trigger encoder IC + 2 tact switches + stick-click pad, on the same bus as the last node.

**What the builder does:**
1. Screw each joint board to its printed cover (2 × M2).
2. Plug the pre-made JST-SH 4-pin cables joint to joint (Amazon / JLC pre-crimped cable packs).
3. Screw on the hub.

No soldering, no crimping, no perfboard.

**Firmware:**
- Joint and handle boards ship flashed (JLC programming service if offered, else one bench pass with a ~$5 WCH-LinkE).
- Hub firmware updates go over USB.
- Later, joint firmware updates go over the bus from the hub.

### 13.4 Prototype cost with all custom boards (short pair, Hall sticks) [E]
| Line | Cost |
|---|---|
| 12 joint + 2 handle boards: TLE5012B $2.0–2.9 + CH32V003 $0.3 + connectors / passives $0.3, assembled in small qty (extended-part fees spread) | ~$45–60 |
| 2 hubs (C3-MINI module $3 + USB-C / ESD / LDO), assembled | ~$15–20 |
| PCB fabrication for 3 designs, setup fees, shipping | ~$35–50 |
| **JLC order** | **≈ $95–130** |
| Mechanical + magnets + Hall sticks + cables + filament (Amazon) | ≈ $70–80 |
| **Prototype pair** | **≈ $165–210** (well over $100: fixed fees + small-qty encoder pricing) |
| **At scale** (100+ pairs): 14 boards × ~$2.4 + hub ~$3 + mech ~$18 + Hall sticks ~$5 | **≈ $55–60** |

Ways to close the gap to $50 at scale:
- Bare C3 chip instead of the module.
- MT6701 at $1.2–1.35 when back in stock (saves ~$10 / pair vs TLE5012B).
- Bulk Hall sticks.
- One shared bearing size.

The budget tension is now mostly the encoder IC price × 14.

---

## 14. Cheapest at-scale architecture, and do we need joint boards? (rev 0f, 2026-12-06, user question)

### 14.1 Do we need joint boards?
- **We need something under each magnet:** the encoder IC has to sit on the joint axis, 2–3 mm from the magnet, held flat and screwed. A tiny PCB (~14 × 14 mm, panelised) is the cheapest carrier: **~$0.05–0.10 of PCB + assembly at volume [E].**
- **We do NOT need a microcontroller on each one.** The CH32V003-per-joint "smart" board (section 13.3) only buys the 4-wire daisy chain, at ~$0.35 more per joint (~$5 / pair).
- **Cheapest = "dumb" sensor boards** (encoder IC + 100 nF + connector) read directly by the hub.

### 14.2 Cheapest wiring for dumb boards: SSI with a chip-select decoder
- MT6701 (or TLE5012B) over SSI: **CLK and DO shared** (DO is high-Z while CSN is high), **CSN per sensor**.
- On the hub, one **74HC138 decoder per arm** (~$0.03 [E]) turns 3 GPIOs into up to 8 CSN lines. Hub pins per arm: CLK, DO, A0–A2 = 5, so 10 for both arms (fits the ESP32-C3).
- **Cable = one flat ribbon per arm running the arm:**
  - 4 shared conductors (3V3, GND, CLK, DO) + one CSN per sensor beyond that point.
  - Each sensor board taps it with an IDC connector and picks its CSN line with a solder jumper (one board design).
  - Ribbon conductors crossing J1: 4 + 6 = 10; J6: 4 + 1 = 5.
  - At scale the harness comes pre-made from a cable shop (~$0.5–1 per arm [E]); for the prototype, IDC connectors press on with a vise.
- **Rate:** SSI at ~4 MHz, 24-bit frame ≈ 6 µs per sensor → 7 sensors < 50 µs per arm → **> 5 kHz possible**, far above 200 Hz.
- **Handles:** a CH32V003 ($0.25 [V]) reads the Hall stick (ADC) and the 3 buttons, and answers on the same ribbon as an SSI-like target on its own CSN. Alternative: the stick's 2 analog lines go down the ribbon to the hub ADC.

### 14.3 Cheapest pair at scale (100+ pairs) [E unless marked]
| Line | Qty | $/unit | $/pair |
|---|---|---|---|
| Encoder IC: MT6701 (LCSC $1.21–1.35 [V], stock 0 today) | 14 | 1.25 | 17.5 |
| Sensor board PCB + cap + IDC connector + assembly | 14 | 0.30 | 4.2 |
| Hub: ESP32-C3FH4 ($1.3) + crystal + LDO + USB-C + ESD + 2 × 74HC138 + PCB + assembly | 1 | 3.0 | 3.0 |
| Handle: CH32V003 + 3 switches + PCB/assembly | 2 | 0.8 | 1.6 |
| Hall thumbstick (bulk, China) | 2 | 2.5 | 5.0 |
| Ribbon harness, pre-made | 2 | 0.8 | 1.6 |
| Diametric magnets 6 × 2.5 (bulk) | 14 | 0.06 | 0.8 |
| 608ZZ (bulk) | 20 | 0.15 | 3.0 |
| M8 bolts + nyloc + washers | 12 sets | 0.15 | 1.8 |
| M3 / M2 screws + nuts | ~170 | 0.01 | 1.7 |
| Springs / O-rings / felt | — | — | 0.5 |
| Filament (PLA / PETG, 0.5 kg short) | 0.5 kg | 10/kg | 5.0 |
| **Total, MT6701** | | | **≈ $46** |
| Same with TLE5012B ($2.04, in stock) | | | ≈ $57 |
| Same with one 608 per joint (12 instead of 20) | | | −$1.2 |
| With smart per-joint MCU boards (section 13.3) instead of dumb boards + ribbon | | | +$4–5 |

- **Under $50 needs the MT6701 price (or an equally cheap Chinese angle-sensor second source) and dumb boards.**
- Not in the number: print time, assembly labour, the operator's phone, USB cable, packaging and shipping.

### 14.4 Recommendation
- **At scale:** dumb sensor boards + SSI + one 74HC138 per arm + pre-made ribbon harness + ESP32-C3 hub, ≈ $46 / pair.
- **Prototype:** the same architecture on JLC (it proves the at-scale design; prototype cost is section 13.4-like but ~$10 lower without the per-joint MCUs).
- If MT6701 stock does not return, the encoder IC decides the budget: re-quote the TLE5012B at volume and look for second sources.

Assembly stays trivial:
1. Screw each sensor board onto its joint cover (2 × M2).
2. Press its IDC onto the harness, or plug it into the pre-made harness.
3. Clip the ribbon along the link.
4. Plug the harness into the hub.

## 15. First CAD: sensor board (KiCad) + left arm, short 0.6× (rev 0g, 2026-12-07, user: "can u get actual cad models and design one of these, u can use cadquery+kicad")

### 15.1 Joint sensor board (KiCad 10), `pcb/joint_sensor/`
- One design for all 14 joints: 31 × 23 mm, 2 layers, GND pour both sides. DRC clean (`drc.rpt`).
- Front: TLE5012B (SOIC-8) on the joint axis = board origin; 100R series on SCK / CSQ, 470R on DATA; 100 nF.
- Back: 2×6 IDC shrouded header carrying the per-arm ribbon (3V3, GND, CLK, DATA, CS1..CS8). The board's own chip select is picked with 1 of 8 solder jumpers (CS1..CS8), so the same board works at every joint (section 14).
- Mounting: 2 × M2 self-tapping into standoffs on the cover lid.
- Script: `make_pcb.py` (pcbnew API, KiCad 9 Python). Zones are refilled and DRC is run by the KiCad 10 CLI.
- Outputs: `joint_sensor.kicad_pcb`, `joint_sensor.step`, `render_front/back/iso_back.png`.
- Not done:
  - no schematic yet (nets are set in the PCB script);
  - footprints are KiCad standard; LCSC part numbers are not yet in the file.

### 15.2 Shared joint module (`cq/leader_arm.py`, module frame: axis +z, cover face z = 0)
```
 hub side                    housing (parent link)            cover frame + lid
 (child link)
  ___ hub disc ___  |=====|  608 |spacer| 608  |=====|  nyloc  cap+magnet  gap 3.4  IC | board | lid
  M8 x 40 head in a hex socket, pinch-clamped (M3) ------------------------------>  tip at z 19.6
```
- Housing block: 38 × 38 × 19.2, printed.
  - 2 × 608ZZ in a 22.25 slip pocket, with a 3.2 spacer between them.
  - M8 × 40 A2 bolt, washers, nyloc.
  - Hex magnet cap (13 AF, printed): Ø7 bore self-taps onto the bolt's tip with a 13 mm wrench and jams against the nyloc. The Ø6 × 2.5 diametric N35 magnet presses into an **open-top** Ø6.3 pocket with 3 crush ribs (to Ø5.85) and a 0.4 mm lead-in, by thumb or vise after printing. There's 1 mm of floor over the bolt tip, and the steel bolt also pulls the magnet down. Any rotation works (zero is set in software). (12-15, rev6i: was sealed under a 0.8 roof, which needed a print pause.)
  - Magnet top to IC top: 3.4 mm, inside the TLE5012B 30–60 mT window.
- Cover frame (to z 31.95) and 2 mm lid.
  - The board hangs from the lid on 2 × M2 standoffs.
  - Header window 26.5 × 10.
  - 4 × M3 × 50 run through lid, frame and housing into M3 nuts.
  - The nuts press into side slots open to the corners (5.5 slot = 5.5 AF), so they stay put during assembly (nut-retention rule).
  - All screws go in from outside.
- Hub disc Ø26 × 12, part of the child link.
  - Hex socket grips the bolt head; a pinch slot with a tangential M3 clamps it, so the bolt, cap and magnet turn with the child.
- Stop lugs: 2 per joint, on the housing face. They reach into the hub plane, ending 1 mm inside it, and hit the child beam (J2–J5) or a radial tab (J1, J6).
  - Stops sit 2° inside the follower's soft limits.
- Brake (J2–J4): an ear on the housing over the hub rim, with a radial Ø6 pocket for the spring + felt pad and an M3 adjuster from outside (section 6).
- Holes at base clearance: M3 3.2, M5 5.3.

### 15.3 Left arm, short (0.6×)
- Link lengths:
  - J2 → J3: 158.4;
  - J3 → J4: 147 × 78 (straight diagonal beam, 22 × 12);
  - J4 → J5: 51.6.
- Joint axes match the follower (J1 yaw, J2–J4 pitch, J5 yaw, J6 roll).
- Base: J1 module on a hollow pedestal; foot with 2 × M5 for hammer nuts in a 2020 bar.
- Handle (link 6): Ø34 × 100 hollow grip, with:
  - Hall-stick opening Ø18 on top;
  - trigger slot underneath;
  - 2 × Ø7.2 button holes.
  - The handle board is not yet designed.
- Printed parts per arm:
  - 7 links: `link0_base` … `link6_handle`;
  - per joint, 6 sets of `shared_cover_frame`, `shared_cover_lid`, `shared_magnet_cap`, `shared_outer_spacer`.
  - Every printed part is exported to `cq/out/parts/*.step`.
- Assemblies: `cq/out/leader_L_s06_<pose>.step` (zero, ready, reach, fold, side), with boards and hardware.

### 15.4 Checks (`cq/check_arm.py`, run on the second Mac)
- Interference: an exact boolean common of every part pair that should not touch.
  - Run in the 5 poses (asserted inside all joint limits) and inside one module (hardware, board, housing, hub).
  - Designed fits are skipped: bearings in their pocket, bolt threads, magnet in the cap, M3 in its nut, M2 in its standoff.
  - Result: 0 clashes (> 1 mm³ in the poses, > 0.5 mm³ in the module); see `cq/out/check_report.json`.
- Fixed along the way:
  - stop lugs ran past the hub into the next link;
  - the lug margin ignored the lug width;
  - the wrist web dipped into the J5 hub plane;
  - the M3 nut slots were mis-placed (LESSONS K-LUGPLANE1, K-POSELIM1, P-EDITREAD1 repeat).
- Renders: `cq/out/render_<pose>_<view>.png`, plus `render_module_section*.png`.
  - matplotlib, no depth buffer: internal parts can be hidden wrongly in the section view.
- Not checked:
  - a continuous sweep between poses (only 5 poses);
  - the right arm (mirror) and the pair spacing;
  - print orientation and supports;
  - the long 1.0× version;
  - spring parts (only the ear and pocket are modelled).

### 15.5 Still to design
1. Hub board (ESP32-C3, 2 × USB-C: phone + PC, sections 12–14).
2. Handle board (Hall stick, trigger, 2 buttons).
3. Right arm (mirror of the left), plus a pair base on one 2020 bar.
4. J2 gravity spring hardware.
5. 1.0× long version (2020 links).
6. Sensor-board schematic + LCSC BOM / CPL for JLC assembly.

## 16. CAD rev 1: full-size geometry of the real arm + real handle parts (2026-12-07; user: "geometrically accurate to the actual arm", "the joystick ... should actually be real", then "close to the actual robot arm ... no tubes, 3D printed, whatever is cheapest")

### 16.1 What changed from rev 0g
- **Scale is now 1:1** (`LEADER_S`, default 1.0). The joint centres are the follower's, taken from `cad/arm_b/pb.py` and `assemble.frames` (read only):
  - J2 is 162.2 above J1;
  - the upper arm (L1) is 264;
  - the forearm doglegs: it rises 130, then runs 245 (L2);
  - D45 is 86 to the J5 (wrist-yaw) axis;
  - J6 roll is on the tool line;
  - the thumbstick sits exactly on the follower's grip point (J5 + 199.25).
  - The upper arm is on the arm centre plane, the forearm 16.2 outboard, and the wrist hub back on the centre plane, as on the follower.
- **Links are plain printed beams, one part per link.** There are no tubes, clips or link screws. The beam is 18 in the plane of motion × 12 along the joint axis, printed in one piece with the hub and the next joint's housing.
  - The forearm is two prints (riser | beam), because the 277 × 162 L does not fit a 256 bed. They are joined by 2 × M3×25 into nuts pressed into side slots.
  - Every other link fits a 256 bed, flat or on the diagonal: the upper arm is 296 × 38 diagonal, the handle 174.
- **Handle, all real parts:**
  - Favor Union **FJH10K-S3D** Hall thumbstick (DigiKey 4434-FJH10K-S3D-ND), modelled from the vendor drawing; PS4-type cap [E dims];
  - 2 × 6×6×13 tact buttons with printed press-on caps;
  - Hall trigger: TI **DRV5053** (SOT-23: 1 VCC, 2 OUT, 3 GND, checked on TI SLIS153) on the handle board, under a d6×3 magnet in a printed lever. The lever turns on an M3×35 pivot with a nyloc in a pocket, has an 18° pull and a Ø5 return spring;
  - handle board r0 (`pcb/handle/`, CH32V003, 12-way IDC).
  - The top shell is printed with the J6 hub. The bottom shell clamps the board with 4 × M2×20, plus 1 × M3×16 at the rear of the long 1:1 grip.
  - Grip: 34 × 38 section, 162 long (hub face to nose).
- **Checker (`cq/check_arm.py`):** rev 0 skipped every module-part vs link pair. That could hide clashes (LESSONS K-CHECKSKIP1). rev 1 skips only pairs inside one module.
- **New `cq/compare_follower.py`:** overlays the real follower arm (scaled by S, translucent orange) on the leader. It reports the distance between the J2…J5 centres and the grip point.

### 16.2 Results (second Mac)
- Interference, 5 poses + the module: **0 clashes** (> 1 mm³). Run on the final build (split forearm) and on the build before the split; see `cq/out/check_report_s10.json`.
- Print sizes: forearm riser 26 × 12 × 134 and forearm beam 273 × 33 × 38 (diagonal), so every part fits a 256 bed.
- Leader vs follower: **0.0 mm** at J2, J3, J4, J5 and the grip point in the zero, ready and reach poses. Same axes, signs and offsets; only offsets along a joint axis differ.
- Renders:
  - `cq/out/compare_s10_<pose>_<view>.png` (overlay);
  - `render_s10_<pose>_<view>.png`;
  - `handle_s10_whole_*.png`, `handle_s10_section_*.png` (half section: stick, board, Hall, magnet, lever, spring).
- Superseded: `cq/out/superseded_rev0/` (rev 0g at 0.6) and `cq/out/superseded_s06_tubes/` (the brief twin-tube 0.6 try).
- Handle board r0: DRC is 0 violations after the silk move. It is **still unrouted** (23 unconnected; no autorouter on this Mac).

### 16.3 Open
1. Route the handle board (r0 is placed only).
2. Ribbon routing along the beams: no retention is designed yet.
3. Base mounting face: 14 below the J1 lid, so the IDC plug fits. This is an offset along the J1 axis, so it does not change the kinematics.
4. Right arm (mirror), pair base, J2 gravity spring, hub board, sensor-board BOM (as in 15.5).
5. A continuous sweep between poses is not checked (5 poses only).

## 17. rev 2 (2026-12-07): strength, assembly, parking rest, routed handle board, trigger options

User asked: "is this gonna be easily breakable by a human on accident, and how confident r u its easy to assemble ... strength where it matters ... add to the base a rest ... a joystick that natively has trigger ... work on board, keep as cheap as possible".

### 17.1 Strength (`cq/strength_check.py`, hand calcs, ±30 %)
**Load case:** a person pushes or leans **30 N (about 3 kg) on the grip**, with the arm stretched out and the loaded joint on its hard stop.
- Away from a stop the joint just turns (J1, J5, J6 are free; the J2–J4 felt brakes slip well under 1 N·m). So a stop is the only way a large moment builds up.
- **Allowable:** printed PLA/PETG, 25 MPa with the stress along the layers; 10 MPa across layers. Beams print flat.

| Section | rev 1 (MPa) | rev 2 (MPa) | rev 2 change |
|---|---|---|---|
| Upper arm root (J2) | 36.8 | **24.6** | beam 12 × 18 → 12 × 22 |
| Forearm riser root (J3) | 24.5 | 16.4 | same |
| Forearm split joint | **fails at ~17 N** on the grip | 17.3 | butt joint (2 × M3 9 apart, in tension into printed slots) → half-lap 60 × 30, 2 × M3×12 across, 40 apart |
| Wrist upright (link 4) | **94** | 17.3 | 6 → 14 thick |
| Wrist neck, roll bridge | 13 / 11 | 9 / 9 | 22 wide |
| Grip rear wall → J6 hub | **50** | 6.7 | wall 2.2 → 6 |
| Stop lugs (J2 worst, 23.8 N·m) | **~600** (4 × 4.5 pegs 11.6 tall) | 8.4 shear (across layers, limit 10) | flat-faced 12-wide blocks on a d64 flange, 3.8 tall. The neck lands flat on them. |
| J1 / J6 stop tab on the hub | **80** | 20.1 | tab 6 → 12 wide |
| Base walls (J1 torsion) | 42 | 10.1 | walls 3.5 → 7, ribs to x ±46, foot 5 → 8, 3 × M5 |

- **Verdict.** rev 1 would break at an ordinary accident: wrist upright, stop pegs and the forearm joint first. rev 2 takes 30 N on the grip in the worst pose.
- The upper arm root is the limit (24.6 vs 25). A person putting real weight on the stretched-out arm (≥ ~40 N) can still crack it.
- Everything below the grip is cheap to reprint; the stops are now no longer the weak point.
- **Not covered:** dropping the arm, fatigue, and creep of PLA left loaded in a hot room. Use PETG for the links.

### 17.2 Assembly (`cq/check_assembly.py`)
**Order:** handle closed first, then the joints distal → proximal: J6, J5, J4, forearm lap, J3, J2, J1.

For each joint the script checks, against everything already built, two tool paths. The joint is tried at lo / mid / hi.
- **Nyloc socket:** d20, 100 out along the axis.
- **Hex key for each of the 4 × M3×50 lid screws:** d7, 60 out.

**Result: 0 blocked paths for all six joints** (first angle tried: lo + 5°). The forearm lap screw and nut paths are clear too.

rev 2 assembly changes:
- **Hub: no pinch screw.** The M8 head is pressed into a 13.0 AF hex socket (line-to-line, like the nut slots: press it in with a vise).
  - The rev 1 pinch M3 was never modelled. Its head stood 3.5 proud of the hub rim, at the height of the brake ear and the lugs, so it would have hit them mid-range (LESSONS K-PINCH1).
  - Dropping it also removes 12 parts per arm.
- **Base:** the foot opening is now 44 × 38 (was 36 × 30). The J1 lid screws (at ±15) and the nyloc socket reach from below; in rev 1 the screw heads were blocked by the foot.
- **Forearm lap:**
  - the nuts press into hex pockets on the inboard face;
  - the screws go in from outboard;
  - both halves are assembled flat before any joint.

**Confidence.** Every screw and nut is reachable with a straight tool, and every screw type is common: M2×20, M3×12/16/35/50, M5, M8×40.

Not checked by the script:
- hand room to start a nyloc;
- pressing the 6 bolt heads and 12 bearings in (needs a vise or a bolt-and-washer puller);
- the ribbon (no retention yet).

I'd call it a 1–2 hour assembly per arm for someone with a vise.

### 17.3 Parking rest (on the base)
- **Pose PARK** = J2 124°, J3 −160°, J4 −54° (J2 + J3 + J4 = −90°). The grip hangs nose-down in front of the base.
- **Cup:** grip section + 1.5 per side, 12 deep (stops short of the stick cap, which starts 11 back, and the trigger), 3 wall, with a lead-in at the rim. Its floor is at x 127, z 31.
  - It sits on a 24 × 24 post printed with the base. The foot runs x −58 … 143 (base print 208 × 56 × 77).
- **Gravity:** the arm's weight is ahead of J2 in this pose (hand estimate), so it settles into the cup instead of lifting out.
- **Clashes:** the arm is clash-free in PARK and in the 5 other poses with the rest in place.
- The rest also gives a known pose for calibration.

### 17.4 Handle board r1 (`pcb/handle/`)
- **Routed** by `autoroute.py`, a small grid A* router written for this, run inside `make_pcb.py`.
  - Downloading and running Freerouting was refused: running downloaded programs is not allowed in this setup.
- **KiCad 9.0.3 DRC: 0 violations, 0 unconnected.** 707 track segments (0.25), 9 vias (0.6/0.3); GND is routed as a net.
  - This kicad-cli cannot refill zones, and pcbnew's ZONE_FILLER segfaults in python, so the GND pours stay unfilled. Press B in the GUI if you want them; nothing depends on them.
- Renders: `pcb/handle/render_top.png`, `render_bottom.png`. `handle.step` re-exported.
- The routing is functional, not pretty: lots of short diagonal steps. A human tidy-up pass in KiCad would shorten it.

### 17.5 Trigger: bought options
- **Built in to a stick, analog:** I found no cheap current part.
  - Industrial grips (APEM, OTTO) cost $100s.
  - The PS Move Navigation controller (analog L2) is discontinued.
- **Options:**
  - **E-scooter Hall finger throttle,** ~$7–12. Sealed, spring-return, analog 0.8–4.2 V at 5 V. It clamps on a 22 mm bar, so the grip would need a 22 mm round section, and it goes to the handle board ADC. The gripper stays proportional.
  - **Nintendo Joy-Con pair,** $70 genuine / ~$25 clones. Stick, buttons, ZL/ZR (binary) and Bluetooth to the PC.
    - Stanford's JoyLo (BEHAVIOR Robot Suite) mounts Joy-Cons on GELLO-style leader arms in printed holders; their BOM lists $70 for the set.
    - L/R matches our two arms and our stick mapping (§10).
    - It removes the handle board, stick, trigger parts and the handle's ribbon channel; it needs charging.
  - **Wii Nunchuk clone,** ~$5–7. Stick + C/Z (binary), I2C at 3.3 V, wired.
- **Is a binary trigger OK for claw open/close?** Yes, if:
  - the follower closes until a current limit (so a binary "close" grips softly);
  - optionally, hold-to-move (hold = keep closing, release = stop, a button opens) to get partial openings back.
  - Lost compared with analog: direct proportional opening. Many teleop / imitation-learning setups record the gripper as binary anyway.
- **Reference photo, looked at again (user: "look at how the image i sent did it"):**
  - Each arm ends in a flat printed holder that stands upright, hanging below the wrist, with rail-like slots along its top edge. It looks like an (empty) Joy-Con slide-in holder in the JoyLo style.
  - So the grip there is upright, pistol-style (long axis across the tool line, thumb on top, index finger on the top trigger), not along the roll axis as in rev 1/2 here.
  - The user also finds our along-the-axis grip hard to hold.
- **Decided (user, 2026-12-07): Wii Nunchuk clone, see section 18.** Options were: an upright Joy-Con holder on the J6 hub (my pick: binary is OK for claw open/close, and it matches the photo), scooter throttle (if proportional is wanted), or keep ours.

### 17.6 Open
1. User's trigger choice; then rework the handle (Joy-Con: a printed holder on the J6 hub like JoyLo; throttle: a 22 mm grip section).
2. Ribbon retention along the beams.
3. Right arm, pair base (the base assumes a 2020 bar along x under the foot), J2 gravity spring, hub board, sensor-board BOM.
4. Continuous sweep between poses (6 poses checked).
5. FJH10K stick overload: the cap does not touch the shell at full tilt, so a hard shove on the stick goes into the stick's own stop. No vendor lever-strength figure was found.


## 18. rev 3 (2026-12-07): Wii Nunchuk clone in an upright D-guard
User: "stick trigger one button is probably okay ... one of them can be start control, one of them can be stop control. Or it can be like toggle ... I'm good with the Wii nunchuck clone then." Earlier: "the handle probably should be rotated 90 degrees" and "look at how the image i sent did it".

### 18.1 What changed (`cq/leader_arm.py`)
- **Handle:** a Wii Nunchuk clone (stick + Z trigger + C button, I2C 0x52 at 3.3 V, ~$6–8 each in 2-packs) stands **upright below the wrist**, like the reference photo.
  - It is raked 15° top-forward, like a pistol grip: thumb on the stick, index finger on Z, C beside it.
  - The operator's hand hangs ~100 below the roll axis, under the J5 / J6 modules.
- **D-guard** `link6_handle` is one flat print (y up) fused to the J6 hub:
  - top beam 14 × 22 from the hub face over the thumb, with 35 mm of thumb room above the stick;
  - front post ~32 mm ahead of C / Z for the fingers;
  - bottom bar under a split cup around the Nunchuk's bottom 22 mm.
- **Cup:**
  - The front half is fused to the bar with a pad. The back half is a separate print, `handle_clamp`.
  - 2 × M3×20 along the clamp axis; the hex nuts press into the front lugs from outside (no special nuts).
  - Clearance 0.75 in the clamp direction / 1.5 sideways and a 4 mm take-up gap, so it still clamps on a clone ~2 mm smaller.
  - The d8 cable exit at the bottom sits behind the bar; the floor takes push-in loads.
- **Retired:** the custom handle (FJH10K Hall stick, Hall trigger, magnet lever, tact buttons, top/bottom shells, 4 × M2 + M3 hardware) and the handle board.
  - `pcb/handle/` stays as the proportional-trigger fallback (routed, DRC clean) but is not in the BOM.
  - The rev 2 handle code is in `cq/out/superseded_rev2_handle/`.
- **Rest:** new PARK = J2 100 / J3 −135 / J4 −55 (tool line pointing down, `cq/park_search2.py`).
  - The D-guard's front post then lies horizontal at the bottom, and a 30-long printed cradle on a 24 × 24 post (fused to the base) catches it at mid-length, ~144 mm in front of J1.
  - The tool-line-level option (`cq/park_search.py`) put the rest ~380 mm out, so it was dropped.

### 18.2 Checks (remote Mac, s10)
- **Clash** (`check_arm.py`): 0 interferences in zero / ready / reach / fold / side / park, and the module is clean. The Nunchuk envelope is in the check.
- **Assembly** (`check_assembly.py`): every joint has 0 blocked tool paths; the forearm lap paths are clear.
  - Handle order: clamp the Nunchuk in the cup (2 screws from the back, nuts pressed in from the front) after J6 is closed.
- **Kinematics** (`compare_follower.py`): leader vs follower 0.0 mm at J2–J5 and the tool-line grip point in zero / ready / reach.
  - The hand now sits ~100 below the tool line. Teleop maps joint angles, so nothing changes.
- **Strength** (`strength_check.py`, 30 N on the hand):

| Section | Stress |
|---|---|
| top beam at the hub | 3.2 MPa up/down, 5.0 sideways (plus ~3 MPa torsion until J6 hits its stop) |
| cup pad | 2.2 MPa |

  - All bending in the D-guard runs along the layers (allowable 25 MPa).
  - The Nunchuk is held against pull-out by friction: about 180 N against the 30 N case.
- **Renders looked at:** `cq/out/handle_s10_whole_*`, `handle_s10_section_section`, `render_s10_park_*`, `render_s10_zero_iso`.

### 18.3 BOM / electronics change (per arm)
- **Remove:** FJH10K-S3D + cap, DRV5053, magnet, spring, 2 tact buttons, the handle board (CH32V003), 4 × M2×20, M3×16, M3×35.
- **Add:** 1 Wii Nunchuk clone (~$6–8 from a 2-pack), 2 × M3×20, 2 × M3 nuts, and one more print (`handle_clamp`, ~8 cm³).
- **Hub board:** both Nunchuks use I2C address 0x52, so it needs a TCA9548A mux (~$1 chip / ~$1.5 module) or one I2C bus per arm.
- **Connector:** either a Nunchuk breakout ("Nunchucky"-type, ~$2) or cut the plug and crimp to the hub board's connector. The cable runs back along the arm next to the sensor ribbon (retention is still open).
- **Mapping:** stick → base / follower jog (§10); Z → gripper close/open (binary: close to a current limit, or hold-to-close); C → start/stop teleop (toggle).

### 18.4 Open
1. **NK_* is an estimate [E]** from sellers' sizes, ~110–113 × 38–40 × 30–38. Check one bought clone against the cup and the head-to-post gap before printing the pair; change NK_BOT if it differs by more than ~2 mm.
2. **The hand itself is not modelled.** Fingers or the forearm against the J5 / J6 modules and the guard over J5 ±78 / J6 ±118 is a fit-it-on-a-print check.
3. **The D-guard is the heaviest link** (~144 cm³ solid; ~60 g at 15–20 % infill), out at the wrist. It adds to the J2–J4 gravity torque (the J2 spring is still open).
4. Still open from §17.6: ribbon/cable retention, right arm, pair base, J2 gravity spring, hub board (now + the I2C mux), continuous sweep.

### 18.5 Continuous sweep, gravity, cable keepers (2026-12-08)
**Sweep (`cq/sweep_check.py`, 11-step lerps between poses + J1/J4/J5/J6 sweeps; remote, s10, before the keepers):**
- Every motion is clear except two:
  - **Into / out of park through other joints:**
    - The park→zero lerp hits the base at J2 90 / J3 −122.5 / J4 −49.5 (629 mm³).
    - Fold→park hits up to 7067 mm³.
    - The cradle is only reachable by a straight drop. Operator rule (to put on a label): go to park pose above the rest, then **lower with J2 only**; lift out with J2 only.
    - `cq/sweep2.py` (J2 0..+30° lift-out from park, J4 ±6° around park) checks that, but **has not run yet** (2nd Mac went offline).
  - **J4 at ready:**
    - At −95° the handle pinches into the upper arm (3988 mm³).
    - At −65° it grazes the base (16 mm³).
    - First-contact angle: sweep2, not run yet.
    - Fix once known: a narrower leader J4 stop (the follower's −98 limit stays in software), or leave it as a hard contact and add a "pinch point" note.
**Gravity (`cq/gravity.py`, printed parts at 50 % effective fill, Nunchuk 70 g):**
- Link masses: base 162, turret 136, upper 153, forearm 179, wrist 127, roll 121, handle 211 g.
- Torques:

  | Pose | J2 | J3 | J4 |
  |---|---|---|---|
  | zero | 4.0 N·m | 2.1 N·m | 0.68 N·m |
  | ready | 3.1 N·m | 2.2 N·m | 0.70 N·m |

  That is ~2× the §6 estimate.
- The felt brake alone cannot hold J4: a brake ear at r 13 would need ~230 N. So **J2, J3 and J4 each need a spring.**
- First sizing [E], zero-length-style extension spring, k·a·b ≈ 0.85 × peak torque:

  | Joint | a × b (mm) | k |
  |---|---|---|
  | J2 | 80 × 60 | ≈ 0.7 N/mm |
  | J3 | 60 × 50 | ≈ 0.6 N/mm |
  | J4 | 40 × 30 | ≈ 0.5 N/mm |

  The leftover ~15 % is held by the brakes.
- Not modelled yet.
- Cheaper option: slim the D-guard to 12 × 18. That saves ~35 g at the wrist; the sideways stress goes 5.0 → 8.3 MPa, still OK.
**Cable keepers (code in `leader_arm.py`, NOT yet built or checked):**
- An open printed C-clip, 14 long, holds the sensor ribbon and the Nunchuk cable.
- Each clip is held by one M3×10 self-tapping screw into a d2.5 pilot, driven from outside.
- 5 per arm:
  - upper arm at x 95 / 180 (−y face);
  - forearm beam at x 385 / 455 (+y face);
  - one on the D-guard top beam.
- Exported as `cable_keeper.step`.
- Before calling it done:
  - run check_arm + sweep;
  - render and look;
  - list the ribbon slack each joint needs.

### 18.6 Results with the keepers (2nd Mac job 1208_031220_1557, 18 min, outputs in `cloud_jobs/gello_checks/out/`)
- **Build / clash / assembly:** all 7 steps rc 0.
  - check_arm: 0 interferences in zero / ready / reach / fold / side / park, and the module is clean, with the 5 keepers and their screws.
  - check_assembly: J1–J6 0 blocked tool paths; the forearm lap paths are clear.
- **Park, J2 only:** J2 +0..+30° out of park is clear at every 2° step, so "lower in / lift out with J2 only" works.
  - Tilting J4 ±2..6° in park hits the cradle walls, so the cradle also holds J4.
  - The park→zero and fold→park lerps through other joints still hit the base. Operator rule: J2 only.
- **J4 at ready** (J2 60, J3 −100), 2° steps:
  - Clear from −92 to −66 and from −60 to −56.
  - **−64 / −62:** the D-guard brushes the top of the rest cradle, ~144 mm in front of J1. That is printed on printed, the operator feels it, and the rest is there to be touched. Accepted, no change.
  - **−94 to −98:** self-contact. The D-guard folds onto the top face of the upper arm (J3 + J4 ≲ −192°). The keeper at upper-arm x 95, whose flange and screw head stand ~6 mm proud of that face, is touched ~2° before the beam. That breaks the JOB.md keeper gate as written.
  - **Accepted, not fixed:** this self-contact zone moves along the upper arm with J3, so no keeper spot on the top face avoids it, and the beam stops the D-guard ~2° later anyway.
  - A J4 stop cannot fix it either: it is a J3 + J4 limit, the same kind of fold limit the follower has.
  - **Teleop needs a soft limit J3 + J4 ≥ −190°** (the follower must not fold there either).
- **Renders looked at:** `render_s10_zero_iso`, `render_s10_park_side`, `handle_s10_whole_iso`. The keepers sit on the upper arm, the forearm and the D-guard top beam; no stray solids.

### 18.7 Still open
1. ~~Springs for J2 / J3 / J4~~: closed, none (user 12-08, §18.8).
2. Ribbon slack per joint at the keepers; check it on the first print.
3. ~~Carried over: the right arm, the pair base, the hub board (+ TCA9548A), and checking a bought Nunchuk clone against NK_*~~: see §19.

### 18.8 Gravity springs: the §6 concept fails at full size (2026-12-08, `cq/springs.py`, `cq/mass_props.py`)
**Inputs:**
- Link masses (2nd Mac, 50 % fill, with the keepers): base 162, turret 136, upper 187, forearm 212, wrist 127, roll 121, handle 228 g.
- springs.py is plain Python. It fits ideal zero-length springs over 12 376 poses inside the limits with J3 + J4 ≥ −190°.

**Peak gravity torque:** J2 4.4, J3 2.4, J4 0.73 N·m.

| Layout | Max leftover torque |
|---|---|
| J2 spring anchored on the turret (best amplitude and phase) | **2.2 N·m** at J2 |
| J3 / J4 springs anchored on their parent link | 2.2–2.4 N·m at J3, 0.74 N·m at J4: **no better than no spring**, because gravity follows the *absolute* link angle |

The brake shoes hold ~0.2 N·m, so with §6 the arm sags or springs up when let go.

**Exact balance:** the J3 / J4 spring anchors sit on plates kept level by 1:1 GT2 belts from a pulley fixed to the turret (parallelogram reference).
- The moments then go to the turret through the belts, and each spring sees only its own link plus the distal mass lumped at the next joint.
- k·a·b: J2 2.07 N·m, J3 1.63 N·m, J4 0.73 N·m. Leftover is 0 in the model; real springs and friction leave a few %.
- Belt stage 1 carries up to ~2.4 N·m (~125 N at r 19).

**Decision asked of main / the user (A belts exact, B §6 as is, C J2 spring only).** Nothing modelled until answered.
- **Hand force (`cq/hand_force.py`, 12-08, after the user asked "do we need springs?, parking is fine"):**
  - Effort is minimised with the brakes holding ≤ 0.2 N·m. The exact 3 × 3 solve blows up when J2 / J3 / J4 are nearly in line.
  - Over the work envelope (median / 90th percentile / max hand force; wrist moment ≤ 1.3–1.6 N·m):

    | Option | Median | 90th pct | Max |
    |---|---|---|---|
    | No springs | 5.9 N | 7.3 N | 9.7 N |
    | C (J2 spring only) | 5.3 N | 8.8 N | 17 N |
    | B (J2 + J3 springs) | 2.2 N | 4.0 N | 13 N |

  - **Recommendation sent to main: no springs.** Lighten instead: a 12 × 18 D-guard and 15 % infill. Rely on the park rest and the C-button pause. Waiting for the user's pick.
- **DECIDED (user, 12-08): "holding arm weight is fine". No gravity springs on J2 / J3 / J4.**
  - The operator carries the arm (≤ ~10 N) and lets go only onto the park rest. Use the C-button pause before letting go.
  - No lightening is required either. The 12 × 18 D-guard and 15 % infill stay optional ways to reduce effort.
  - §6 springs / band and the spring BOM line are dropped. The brake shoes stay as drag only.
  - `springs.py` / `hand_force.py` are kept as the record.

## 19. rev 4 (2026-12-08): Nunchuk from a scan, right arm, pair base, hub board r0
### 19.1 Handle rebuilt around a scanned Nunchuk (`cq/leader_arm.py`, `cq/nunchuk_scan_sections.json`)
- **Source:** a public 3D scan of a genuine Nintendo RVL-004 Nunchuk (top + bottom shells + C / Z buttons, BitBuilt). It was cut into 36 sections along the tail axis (scratch `nk_sections.py`) and saved as `nunchuk_scan_sections.json` (sections + stick axis).
- **What the scan showed:** the [E] envelope of rev3 was wrong (LESSONS K-BOUGHTENV1).
  - The tail is a narrow wedge: u 9 is 29 deep × 18 wide; u 24 is 36 × 25. The rev3 cup was 10+ mm too wide.
  - The body is a banana: the head bends ~30 mm forward, and the stick (d20 opening) points up and back at 45° to the tail axis.
- **N frame:** u along the tail axis from the cable-exit tip, x_N = front (the C / Z side), y_N = side.
  - Placed in H with a 15° rake and the tail tip at (XB −40, ZB −139). The stick then leans ~30° back from vertical toward the thumb, with ~36 mm of thumb room under the top beam.
  - The front post is at XF 76, ~30 mm ahead of the C / Z buttons, for the fingers.
- **Cup:**
  - lofted from the scan sections + 0.75 mm, 3 mm wall, 22 mm up the tail;
  - split at x_N 4 with a 4 mm take-up gap (clone tolerance ±1–2 mm is assumed; there is no per-unit data);
  - the rear half is the blue `handle_clamp`: 2 × M3×20 along x_N at u 11, y ±18, with the nuts pressed into the front lugs;
  - the front half is fused to the D-guard;
  - the cable leaves through a d8 hole in the cup floor.
- **Cup-to-bar joint (fixed after the renders, K-FUSEJOINT1):**
  - Problem: the first scan cup met the bottom bar on ~4 mm.
  - A pad up to u 2 (job 1208_153354_82747) still left the cup's curved front underside floating over the bar, with a ~7 mm neck at y 0 where the cable hole runs. This was seen in the new cut-face close-up `handle_s10_cup_section`.
  - Fix: the pad is now a web 24 mm wide (|y_N| ≤ 12, clear of the lug nut pockets at |y| 14.8–21). It spans the full front of the cup (x_N > XC + 2) from below the bar up to the cup top. The Nunchuk cavity and the d8 cable hole are cut after.
  - **Final, 2nd Mac job 1208_155909_91883:** all 8 steps rc 0, with results identical to the run below; the web adds no hit.
  - `handle_s10_cup_section` (looked at): solid from the bar to the cup top. The joint is ~21 mm along the bar × 14 mm (the bar width).
- **Wiring, no crimping:** Nunchuk plug → a "Nunchucky"-type breakout (~$1–2) → a 4-pin Dupont F-F jumper → the hub's J5 / J6 (− + d c).
- **Checks, 2nd Mac job 1208_143824_59703 (scan handle, before the pad fix):** all 8 steps rc 0.
  - check_arm: 0 interferences in all poses; module clean.
  - check_assembly: J1–J6 0 blocked; the lap paths are clear.
  - Park: J2 0..+30° lift-out is clear at every 2°. J4 −4 / −2 are now clear; ±6 and +2..+6 rest on the cradle, which holds J4 as before.
  - J4 at ready: self-contact starts at −96, 2° later than rev3's −94. −66 / −64 / −62 is the D-guard brushing the rest cradle (accepted in §18.6). The lerps are as in §18.6 (operator rule: J2 only into park).
- **Bought clone vs the cup:** checked against the genuine-unit scan only. A clone can't be measured here (no unit, no measurements). The 4 mm take-up gap covers ±2 mm. **Check the fit on the first print** before printing the second handle.

### 19.2 Right arm (`cq/pair.py`)
- The right arm is the y-mirror of the left, the same rule as the follower (SCOPE 1).
- **Joint signs:** q_R = (−J1, J2, J3, J4, −J5, −J6). J1 / J5 / J6 limits are mirrored too; software applies the sign vector.
- **Sensor boards are not mirrored** (a real board can't be).
  - Each right board is the left board mirrored in module-local x, then in world y, which together make a proper rotation. The 2 M2 holes at ±13.5 and the IC on the axis map onto themselves.
  - The IDC header lands on the other side of the axis; it is checked against its own module.
- **Checks (2nd Mac, jobs 1208_143824_59703 and 1208_155909_91883, same results):**
  - Right arm in zero / ready / reach / fold / side / park: 0 hits, including the same-joint board / module pairs that check_arm skips.
  - Left-arm board pairs: 0 hits.
- **Handed printed parts:** each needs its own R file, in `cq/out/parts_R/`:
  - link0_base, link1_turret, link2_upper, link3_forearm_beam, link3_forearm_riser, link4_wrist, link6_handle;
  - handle_clamp.
- **The same file for both arms:** cover_frame, cover_lid, outer_spacer, cable_keeper, magnet_cap.
  - magnet_cap was flagged at 0.988 by a 5° plane sweep. It is a hex with centred bores, so the flag is false. The sweep is now 1° (LESSONS P92 follow-up).
  - The 1° re-run (job 1208_155909_91883) gives magnet_cap 0.9993, not handed. The stale `shared_magnet_cap_R.step` was removed.
- Render looked at: `pair_s10_R_J3_module_iso`. The board sits rotated in the R module; no stray solids.

### 19.3 Pair base (`cq/pair.py`)
- J1 spacing is 476 (the follower's), so the arms sit at y ±238.
- **Frame:**
  - Each arm keeps its own foot on its own 2020 bar along x: 300 long, x −105..195, using the existing 3 × M5 hammer-nut pattern.
  - One 2020 cross bar runs along y: 600 long, at x −125..−105, under the rear ends.
  - A flat 3 mm 2020 T-plate sits on top of each T-joint, with 5 M5 hammer nuts.
  - 2 C-clamps at the cross bar's outboard ends hold it to the desk.
- **Checks:** left vs right arm, and both vs the bars / plates / clamps, in zero / ready / park / fold: 0 hits. The lowest point is z −14 vs the desk at −34.
  - Both arms move in mirror. A pose where the two arms reach toward each other is the follower's own collision case (same spacing), so it is left to teleop software.
- **Renders looked at:** `pair_s10_park_iso`, `pair_s10_zero_top`, `pair_s10_zero_iso`. The arms are mirrored and both rest cradles sit in front of their bases.
- **BOM [E], not priced from a vendor yet:**

  | Item | Qty | Price |
  |---|---|---|
  | 2020 bar 300 | 2 | ~$4 |
  | 2020 bar 600 | 1 | ~$6 |
  | 2020 T-plate | 2 | ~$3 |
  | M5 hammer nut + M5×8 screw (T-plates); **M5×14 for the 8 mm arm feet** (12-15 Astra: ×8 ended flush, no nut engagement) | ~16 | ~$6 |
  | C-clamp | 2 | ~$8 |

  ≈ **$30 per pair.**

### 19.4 Hub board r0 (`pcb/hub/`, one per pair)
- **Architecture** (`make_pcb.py` docstring):
  - **MCU:** ESP32-C3-WROOM-02. The BLE reaches a phone or PC with no cable. The antenna overhangs the board edge.
  - **USB-C J1:** the C3's own USB.
  - **USB-C J2:** a CH340C USB-UART, so two hosts can be wired at once.
  - **USB protection and power:** both ports have 5.1k Rd and a USBLC6. Their VBUS lines are Schottky OR-ed, then a 500 mA PTC, then an AMS1117-3.3.
  - **Joint sensors:** one 2 × 6 IDC ribbon per arm (the pcb/joint_sensor pinout). SSC CLK / DATA are shared. CS comes from one 74HC138 per arm; the enable is pulled low at boot, so every CS is deselected.
  - **Nunchuks, TCA9548A dropped (−$1):** both Nunchuks are at 0x52. They share SCL, and each has its own SDA. A START needs the device's own SDA to fall while SCL is high, so traffic on one SDA never addresses the other.
  - **Buttons, LED, holes:** RESET + BOOT buttons, a power LED, 4 × M3 holes.
- **Board:** 80 × 56 mm, 2 layers, GND pours on both.
  - Routed by `../handle/autoroute.py`, which now also does GND stitching (stitch_all / grid / prestitch). The defaults are unchanged for the handle board.
  - Then `kicad-cli` 10 `pcb drc --refill-zones --save-board` and `prune_dangling.py`.
- **DRC (KiCad 10, after refill):** 0 errors, 0 unconnected.
  - 2 warnings are left: the WROOM module's own silkscreen runs past the board edge where the antenna overhangs, by design.
- **Outputs:**
  - `hub.kicad_pcb`, `hub.step`;
  - `hub_top/bottom/iso.png` (looked at: parts placed, both pours, connectors at the edges);
  - `fab/` gerbers + drill + `hub_pos.csv`, and `hub_gerbers_r0.zip`;
  - `BOM_r0.csv` (LCSC, cheapest in stock).
- **BOM:** ≈ $4.5 in parts at qty 10, plus ~$3 per extended part [unconfirmed]. Before ordering, check 3 lines:
  - the tact-switch pads vs TL3342;
  - that the IDC header is shrouded;
  - the HRO clone's pads.
- **Power:** up to ~550 mA from one port (14 × TLE5012B ~200 mA + C3 BLE peak ~350 mA). That is fine on a PC but over some phones' OTG budget. With a phone, power the other port from a charger or power bank (the OR-ing allows it).
- No schematic file: the netlist lives in `make_pcb.py`, the same as the joint-sensor and handle boards.

### 19.5 Lightening: APPLIED (user 12-08: "idk whatever it recommends")
- **Changes:**
  - D-guard bars 12 (thickness) × 18 (section), was 14 × 22: `FT, FS` in `cq/leader_arm.py`. The cradle fork follows `FT`.
  - **Print all links, the handle and the clamp at 15 % infill** (was 20 %). `gravity.py` / `mass_props.py` now model this as `FILL = 0.375 + INFILL × 0.625` (0.469, was 0.5).
- **Strength (`strength_check.py`):** top beam up / down 5.5 MPa, sideways 8.3 MPa, cup pad 2.2 MPa: all OK.
- **Mass:** handle link 203 g, arm J2-distal 835 g. Peak gravity torque: J2 4.06, J3 2.18, J4 0.66 N·m (was 4.4 / 2.4 / 0.73).
- **Hand force, no springs (`hand_force.py`):** median 5.5 N, 90th pct 7.0 N, max 9.3 N (was 5.9 / 7.3 / 9.7). This is only about 6 % less: most of the weight is the bearings, magnets, boards and the Nunchuk, not infill.
- **Checks (2nd Mac job 1208_231027_85916, all 10 steps rc 0):**
  - check_arm: 0 interferences in all 7 poses.
  - check_assembly: 0 blocked.
  - pair: 0 hits, desk OK. Handedness is unchanged, and `parts_R/` was regenerated.
  - sweep / sweep2: the same accepted pattern as before, slightly smaller. The cradle brush is now J4 −66..−64 (was −66..−62); the self-contact starts at −96; park J2 lift-out is clear.
- **Renders viewed:** handle iso / side, cup section, pair park iso. The cup web joint is still solid, and there is 2 mm more thumb room under the top beam.

## 20. rev 5 (2026-12-11): styling pass (user: "less ugly ... splines, larger curves, big fillets, natural flowing geometry")
Same kinematics, joint modules, bearings, screws, sensor boards and stop faces; only the printed shapes changed (`cq/leader_arm.py`, helpers `ribbon()` / `slab()` / `bell()`).
- **Links are ribbons:** each link is an outline built from lines, arcs and splines, extruded and rounded on both rims.
  - Edge radius: 3.5 mm on the links, 4.5 mm on the hand guard, 4 mm on the turret. A `ROUND` record shows the radius each one actually got; no fillet shrank except the cup foot (2.55, asked 3).
  - The links run out into the joints in long concave flares instead of stopping at a square box.
- **Joints:**
  - Housings and covers have R6 corners. The lids have a 1.2 mm top edge.
  - The bare d64 stop disc is now a bell: a 2.5 mm rim plus a concave curve up into the housing.
  - The stop faces stay flat: a square-edged strip on the housing side of each neck (out to r 37) keeps the full 3.2 mm lug contact.
- **Upper arm:** swells from 22 to 26 mm just past the J2 stop strip (strength, see below), then a long flare (R250) into J3. Its cable clips moved to x 112 / 164.
- **Forearm:** the square elbow is now an R70 bend. The section grows 22 → 30 mm through the bend, stays 30 over the screwed lap (now x 334–394, was 275–335), then eases back to 22 and flares (R80) into J4.
  - The two prints are cut from one ribbon, so the joint line is the only seam.
  - One cable clip now sits on the riser's straight (turned 90°), one at x 447 on the beam.
- **Wrist (link 4):** the Z-step is now an S-curve (R19 then R21.7), 14 mm at its slimmest. It stays outside r 27 of the J5 axis, where the J6 module swings.
- **Roll bridge (link 5):** flat stop sides to r 33, then spreads to 32 wide onto the J6 bell.
- **Hand guard:** one 12 × 18 ribbon with R55 over the thumb and R50 under the cup, edges R4.5 (almost an oval section).
  - A turned trumpet joins it to the J6 hub.
  - The bottom bar widens 12 → 24 under the cup. The cup pad's vertical edges are R6, and the clamp lugs R3.5.
  - The front post's straight (48 mm) still sits in the park cradle.
- **Turret:** a loft from the round J1 hub into a 24 × 19.2 column that flares (R60) into J2.
- **Base:**
  - The foot is one closed spline: wide and round at J1, with a waist and a small round end under the cradle.
  - The side walls are concave curves trimmed to the foot outline (the triangle ribs are gone).
  - The cradle is a turned column with a rounded fork.
- **Strength (`strength_check.py`, rounded sections):**
  - Rounding the edges took the upper-arm root from 24.6 to 27.5 MPa, over the 25 MPa allowable (LESSONS K-ROUNDSEC1). It was fixed with the r 37 square stop strip and the swell to 26, giving 24.7 MPa.
  - Other sections: forearm root 18.3, lap 16.7, wrist upright 21.0, hand guard 6.8 / 10.0 MPa. All OK.
- **Mass and hand force:**
  - J2-distal 828 g (was 835); handle link 196 g.
  - Peak gravity torque J2 3.98, J3 2.03, J4 0.62 N·m.
  - Hand force, no springs: median 5.4 N, 90th pct 6.9 N, max 9.3 N.
- **Checks (2nd Mac job 1211_111125_40869, all 11 steps rc 0):**
  - check_arm: 0 interferences in all 7 poses.
  - check_assembly: 0 blocked; the forearm lap screws and nuts are reachable.
  - sweep:
    - park → zero is now clear (was 1 hit).
    - J4 at ready no longer brushes the cradle (was −66..−62).
    - Self-contact now starts at J4 −98 (was −96).
    - fold → park still hits at mid-path, so the operator rule stays: J2 only into park. Park J2 lift-out is clear.
  - pair: 0 hits, desk OK.
  - handedness: link4 and link5 now come out handed. Their R files are in `parts_R/`; printing those is correct either way.
- **Renders (vtk, smooth-shaded):** `cq/out/pretty_r5_{ready,park,fold}_{iso,back,side}.png`, plus ready close-ups of the base, wrist and handle. I looked at all of them.
- **Not done:**
  - A faint shading seam where the turret loft meets its column.
  - The cup pad still reads as a block from the front.
  Both are cosmetic.

## 21. rev 6 (2026-12-14): compact handle (user: "closely together with the wrist" ... "Yes, make it compact")
- **Why the old one was long:** rev 3-5 put the thumbstick on the follower's grip point (199 mm past J5), so the guard spanned 141 mm from the J6 hub. Joint angles map 1:1, so the handle position is a feel choice, not a kinematic one.
- **Change:** HAND_IN = 85: the grip moves 85 mm toward the wrist (thumb about 60 mm from the J6 hub face, was about 145). Guard front post XF 76 -> 68, bends 55/50 -> 40/40, so the loop is about 125 long (was 220) with 22 mm finger room. Nunchuk clone, cup, clamp and park cradle logic unchanged (the cradle follows XF / FS).
- **Hand keep-out (new, `hand_envelope()`):** fist (grip u 30..72 grown 20), thumb rod over the stick, d50 x 40 palm heel. Checked vs every other link and module; skipped vs link 0 (park = hands off). The forearm is free (it pivots at the wrist). K-KEEPOUT1.
- **Strength (strength_check.py):** every row down; upper arm root 22 MPa (was 24.7) vs the 25 MPa limit.
- **Cloud gello_r6 run 1 (12-14):**
  - check_arm: poses and modules clean. Hand vs clamp 1788 mm3 was a keep-out modelling error (K-KEEPOUT1), fixed: now 0 / 0 (local probe).
  - check_assembly: 0 blocked.
  - sweep_check: fold->park base vs handle (as rev5: operator parks with J2 only). J5 sweep at reach: J4 cover vs the hand's rigid forearm stub, now removed.
  - sweep2: park J2 lift clear; park J4 +2..+6 base vs handle 301..2239 (rev5 317..1915: the cradle is the stop).
  - pair: all hits [], desk OK.
- **Local probe after the fix (ready + reach, J5 +-60/70/78 x J6 -118..118; J4 + J5 covers, links 3-5):** clear up to J5 70. At the J5 limit 78 with J6 60..118 at reach, the J4 cover touches the back of the palm heel by 5-30 mm3 (a 1-2 mm brush). Accepted residual: the J5 hard stop is reached in the same moment.
- **Run 2:** weighed and rendered the keep-out as a part (link6 2266 g; K-KEEPOUT2), so its mass / force numbers are void. Pair: all poses hits [], desk OK; link6_handle and handle_clamp handed (R files).
- **Run 3 (12-14, fixed):** masses 157.5 / 136.1 / 185.9 / 205.2 / 122.1 / 118.6 / handle 185.1 g. Gravity at zero J2 3.79, J3 1.88, J4 0.49 N.m. Hand force with no springs (the §18.8 choice): median 5.3, p90 6.9, max 8.3 N (rev5: 5.4 / 6.9 / 9.3). Renders viewed: clean. The 'side' pretty iso crops the handle at the frame top (framing only).
- **Open question to the user:** the guard is shorter but still a D loop in front of the hand. A no-loop option (a short drop bracket from the J6 hub down the back of the grip to the cup) is possible; it needs a new park contact. Astra / READY wait for that answer.

### 21.1 rev 6b (2026-12-14): loop dropped (user via main: "drop the loop on gello")
- **Handle:** hub stub (12 × 18, along x, H x -56.5 → -24, with the cable keeper on it) plus a C-bracket in the y-z plane at x = -24 (16 in plane × 18 thick, R20 bends):
  - top arm out to y +52 over the thumb (about 20 mm above the thumb);
  - side post down OUTSIDE the back of the hand (+y = outboard on the left arm; mirrored for the right);
  - bottom arm back under the cup into the cup foot.
  - Nothing is in front of the fingers. Cup, clamp and pad are unchanged.
- **Why outside the hand:** the palm sits right under the J6 hub (the palm heel reaches H x -74, behind the hub face), so a post down the back would go through the palm.
- **Park:** the cradle holds the C's side post at mid-height (y 52); the base foot's end lobe follows it to y 52. New PARK J2 85 / J3 -150 / J4 -25 (park search, cradle z 67); the old pose would have needed a 200 mm column.
- **Local probes:** all links single valid solids; hand / Nunchuk vs frame 0; no link / handle hits at PARK.
- **Strength:** every C row ≤ 5.7 MPa along layers; top-arm rows across layers ≤ 4.5 against 10.
- **Pending:** cloud gello_r6b A + B (every check, mass / force, renders); then renders reviewed, Astra, READY.

### 21.2 Astra review of rev6b (12-14) and what was done (rev6c)
- **Fixed:**
  - the third base M5 is back on the 2020 rail at y 0;
  - printed keepers are weighed as plastic;
  - strength rows: across-layer rows use 10 MPa; the stub at the keeper pilot is Z 422; stub torsion + weak-axis bending is a von Mises row; the top-arm fore-aft row is now torsion only. All pass; the worst is the stub at about 9 of 25 MPa;
  - the 18 mm handle keeper is exported;
  - check_arm and sweep_check raise on a failed boolean instead of passing silently.
- **Hand vs rest:** YS 52 -> 58. The hand keep-out is now checked against the base everywhere (K-PARKHAND1). Local probe along the J2 descent into PARK (+0..+30): hand-base 0 mm3, at least 5.5 mm clearance.
- **Park path:** sweep_check uses fold -> park_via (J2 +30) -> PARK. Local 9+9-step check is clear. The straight fold -> park clash was an interpolation artefact.
- **Park stability (Astra item 4):** the reaction is offset 58 mm from the J5 plane, but the 30 mm U-fork holds the post's orientation and lateral position. J4 and J5 moments are therefore taken by wall contact, not by the brakes. This is the same constraint set as the rev3-6 fork (orientation + 2 translations). The residual is sliding along the post (friction about 2 N) and rotation about the post's own axis, as before. Verify hands-off settling on the first print. K-PARKREST1.
- **Wrist vs hand (user via main, 12-14: "Hand is the stop"):** at combined J5 >= 70 deg with large J6 roll, J4 cover vs the hand keep-out is accepted. sweep_check lists these hits as accepted, not counted. A new coupled J5 x J6 corner sweep was added at reach.
- **Open should-fix items:** hand / cable envelope validation with the real clone and a print (Astra 7); no further CAD action.
- **Cloud gello_r6c (12-14), all steps rc 0:**
  - check_arm: every pose and the modules are clean; hand vs own handle parts 0.
  - check_assembly: 0 blocked.
  - sweep_check: every motion 0 clashing, including fold -> park_via -> PARK.
  - sweep2: park J2 lift clear.
  - pair: all hits [], desk OK.
  - Only listed hits: the ACCEPTED J5 78 / J6 90 corner (J4 lid 1193, frame 245, board 133 mm3 vs the hand keep-out). The board part is the J4 IDC header / plug, which stands out of the lid for the ribbon. At that corner the back of the hand rests on the lid and plug (accepted: hand is the stop).
- **Masses (keepers now plastic):** 168 / 136 / 156 / 176 / 122 / 119 / handle 181 g.
- **Hand force with no springs:** median 5.1, p90 6.4, max 7.7 N (rev5: 5.4 / 6.9 / 9.3).
- **Renders:** pretty_r6c_* and handle_s10_* viewed, clean.
- **Status: READY** (local files; GELLO is not in Onshape).
- **Residuals, to check on the first print:** hands-off settling in the park fork; hand / cable fit with the real Nunchuk clone.

### 21.3 rev 6d (2026-12-14): fresh-eyes review fixes (main's reviewer)
- **Print orientation (review 5):** the handle is now two printed parts joined by 2 x M3x25 along x (y 14 / 34, z 0); the nuts sit in AF 5.7 pockets in the lap's back face.
  - **link6 hub part:** hub + horn + 12 x 18 stub + a 7 mm lap plate (y -8..42). Prints y up as in rev3-5, so the stub runs along the layers.
  - **handle_cbody:** C + cup foot + cup front half + pad. Prints back face (x -33) down, so the whole C runs along the layers. Supports go under the cup front and the foot front.
  - SCOPE §18.1's "flat, y up" now applies to the hub part only. Strength rows re-tagged: the C rows are along the layers, the cup pad into the foot is across them (2.2 of 10 MPa).
  - New row: lap joint, worst screw 167 N vs 250 N (captive-nut pull-out 500 N, SF 2).
- **Clamp (review 6):** the nut pockets are AF 5.5 -> 5.7, and the lugs 10 -> 13 wide (about 3 mm walls around the nut).
- **Cable (review 7):** second keeper on the C side post's outer face. Route: cup floor -> under the foot -> bottom arm -> up the post -> top arm -> the stub keeper -> J6. The loop between the stub keeper and J6 / J5 is set at first assembly (not modelled; residual).
- **Gravity at PARK (review 8):** gravity.py prints the signed torque about J2..J6 at PARK. It shows whether hands-off settling pushes J4 into the fork floor (+) or the free way.
- **Checkers (reviews 1-4):**
  - every boolean failure raises; a startup canary in all 4 checkers needs a known 500 mm3 overlap to be found;
  - sweep_check keeps the J*_m3_* lid screws;
  - the "hand is the stop" acceptance applies only to the J5 x J6 corner motion, J4 cover / board only, and at most 1500 mm3;
  - the fine sweep (SWEEP_PART 1 / 2) runs before READY.
- **Residuals for the first print (review 10, plus earlier):**
  - the Nunchuk clone shell takes about 1.8 N.m through its bottom 22 mm in the cup;
  - hands-off settling in the park fork;
  - hand / cable fit with the real clone.
- **Local probe:** hub part, C body and clamp are single valid solids; no overlap between any handle parts, screws, nuts, keepers, the hand or the Nunchuk.
- **rev6d -> 6e, my own fresh-eyes review (12-14):**
  - **Park J4 restraint (the real finding).** At PARK the post runs along world x. The J2 / J3 floor reaction (Fz ~7.4 N) leaves about 0.5 N.m on J4, and that slides the post along the open slot, which friction alone only marginally holds.
    - New: a heel under the C's bottom bend (HEEL_Z 75). Its concave seat is the C outline grown FORK_C, cut as a prism along H x, so the entry is still a straight drop.
    - Local probe: J4 -0.5 clear, -1 hits 108 mm3; J2 +2..+30 lift clear, hand included; nothing overlaps at PARK.
  - **CW 16 -> 18:** stub, C, lap and foot are all 18 high, no steps. The C's top-arm end is rounded R8.5 to the lap; the lap now spans y -9..42.
  - **Cup foot:** flush with the C's back face. It ends 4 mm past the pad's front with a round nose (was x 30, a leftover of the old loop).
  - **Hub horn:** starts at r 10.3, on the hub face's flat rather than over its R2.5 edge.
  - **Clamp lugs:** every edge rounded.
  - **Print:** the hub part prints lap face (x -33) down with the hub on top, axis up like every other hub (press-fit hex). The stub rows are now across layers: 9.1 of 10 MPa at the 30 N abuse load.
  - **New strength rows (all pass):** top bend x1.3 at 3.7 MPa, bottom bend 2.4, bottom arm 1.7 MPa with 1.0 interlayer shear, bottom arm into foot 0.4.
  - **pair:** adds ready with J6 +-118.
  - **Assembly order:** press the M8 head into the J6 hub with an M8 nut and washer stack before fitting the C body.
  - **Accepted:** handle COM about 10 mm off the J6 axis sideways (hangs about 8 deg rolled when released).
- **Cloud:** gello_r6d ran on the pre-heel design, so it isn't the result. The corrected run is gello_r6e.
- **rev6g (12-14), from the rev6f fresh-eyes review. All local probes are clean.**
  - **Lap and neck:**
    - The 12 x 18 stub is replaced by a round d20 neck into a 14 mm lap (y -9..26).
    - M3x30 at y 6 / 18, with heads counterbored 3 mm into the C.
    - Strength, across layers: neck 3.8 / 3.6 of 10; lap torsion 3.9 of 5 interlayer; screws 200 N pull, 250 N shear.
  - **Cable route:** cup floor -> up the C's BACK face (the cradle and heel wrap the other faces with 1.5 mm) -> keeper 2 on the post's back face at z -40 -> over the top bend -> keeper 1 on the top arm's top face at y 34 (it no longer sits on the stub) -> service loop to J6 / J5.
  - **Park rest:**
    - A 4 x 45 deg ruled lead-in round the fork and heel mouth.
    - A 6 mm heel gusset from the foot to the heel underside (free edge about 50 deg), so the base prints without a support tower.
    - Note: the J2 drop is not straight. The bend arrives about 41 deg from vertical, from the far side of the heel. Clear by probe (J2 +1..+30); J4 -1 hits the seat.
  - **Looks and code:**
    - The C top-arm end is now a real full round. The cup-foot nose is a rim-rounded disc. The old fillets had silently failed (K-SILENTFILLET1); ROUND is now printed.
  - **Printing:**
    - Hub part: lap face down. Small hub-rim overhang (2.7 mm); the J6 stop tab needs a small support.
    - C body: back face down. Supports go under the cup front.
  - **Bench assembly order:**
    1. Press the M8 head into the J6 hub with an M8 nut and washer stack.
    2. Screw the C body to the hub part, nuts in the lap pockets.
    3. Mount on J6.
    4. Fit the cable keepers.
- **rev6h (12-14), from the rev6g final review. All local probes are clean.**
  - **Lap nuts:**
    - The y 6 nut pocket was sealed under the neck (blocker, K-SEALEDPOCKET1).
    - Now: lap 16 thick (x -49..-33). The nuts go in side-entry slots (AF 5.7, flats facing ±y) at x -42..-39.4, dropped in from the lap's +z face; a probe confirms the open path.
    - 2 x M3x25 at y 7 / 19, heads counterbored 3 mm into the C front.
  - **Shear key:** a 2 x 6 rib along y on the lap's C face sits in a 0.15-clearance groove in the C's back face. It takes the sideways couple, so the joint no longer relies on friction.
  - **Neck:**
    - d16.6 waist that flares to d18 = the lap height, so there's no step. The root blend is built into the profile.
    - A d6 vent / knock-out bore runs on the J6 axis through the neck and lap.
    - Strength, across layers: 6.8 / 6.3 of 10 MPa. Lap torsion at the slots: 4.2 of 5 interlayer.
  - **Heel gusset:** now the heel's full width, reaching to 4 mm from the heel tip; free edge about 44 deg. The base prints foot down.
  - **Cable:** keeper 3 added on the bottom arm's back face at y 30. Route: cup -> keeper 3 -> bottom bend -> keeper 2 (post back face, z -40) -> top bend -> keeper 1 (top face, y 34) -> loop to J6 / J5.
  - **check_arm:** hand vs every handle keeper, screw and nut is now reported (hand_vs_handle).
  - **Bench order:**
    1. Press the M8 head into the hub (nut and washer stack; the d6 bore vents it).
    2. Drop both lap nuts into the slots and hold them with a finger or tape.
    3. Screw the C body on (M3x25 from the front, key in the groove).
    4. Mount on J6.
    5. Lay the Nunchuk cable through the split cup-floor slot into the take-up gap, seat the Nunchuk, then fit the clamp half (2 x M3x20 + nuts).
    6. Fit keepers 3 -> 2 -> 1 over the cable and leave the J6 / J5 service loop.
  - **Not changed (nits):**
    - The shared cable_keeper clip stays square-edged; it's used on every link.
    - The heel bar stays a rounded box.

### 21.4 rev6i (2026-12-15): Astra 6.3 review fixes + user decisions
- **Fixes:**
  - lid M2 pilots restored (the cut had been commented out), M2×5;
  - lap nut slot floor −3.6;
  - shear key removed (both parts print on that face); the M3s take the couple in bearing;
  - brake ear: blind felt pocket + M3×8 set screw;
  - magnet cap: open press-fit pocket with crush ribs;
  - base feet M5×14.
  - Disposition table: `calc/astra_review_arm_electronics_1215_DISPOSITION.md`.
- **Accepted (user 12-15):** a 30 N SIDEWAYS push at full reach with J1 on its stop gives 40 MPa (upper arm root) and 28 MPa (forearm root) vs 25 allowed. PETG yield is ~45–50 MPa. **Proof test:** with the printed arm on its stop, hang 3 kg sideways at the grip, before data collection.
- **Joint wiring (user 12-15):** a 4-wire daisy chain, Qwiic / STEMMA QT pinout (JST-SH 4-pin: GND, 3V3, SDA, SCL), with off-the-shelf 1:1 cables (Adafruit / SparkFun / Amazon). Each lid gets a screwed cable clip because SH latches by friction. Board: `pcb/joint_chain/`.
- **Folder:** GELLO now lives in `mobile_manipulator/gello/` (cad/gello is a symlink). **Onshape:** its own folder in the doc, ported after the rev6i cloud check.

### 21.5 rev6j (2026-12-15): Qwiic joint board r2 in the arm
- **Board.** board_world loads `pcb/joint_chain_r2/joint_chain.step`: 31 × 23, TMAG5273 with every part on the front, and side-entry SH plugs at x ±(10.55..15.50).
  - The sensor package is 1.1 tall, so GAP 3.4 → 2.6 and IC_H 1.75 → 1.1. The board front is now at 27.4 and the back at 29.0, 1.45 closer to the magnet.
  - LID_IN stays at 31.95, so the M3x50 stack is unchanged. The lid's M2 bosses grow down to the board, so **no separate spacers**: the bosses do the job of r2 DESIGN's "1.5 mm spacer".
  - M2 screws go back to M2x6 (tip 33.4, still under LID_OUT 33.95). Magnet face to PCB front is 3.7: 43.9–52 mT [E, per r2 DESIGN].
- **Cover frame.** Each side wall has an open-top slot, 7.2 wide, with its floor at z 23.8, so the plug and its cable exit sideways.
  - The lid has a tongue that drops into each slot down to 0.2 above the board front and sits flush with the wall face. It closes the slot and holds the plug in.
  - Plugs and 7 mm cable stubs are modelled as hardware (qwiic_plug_*, qwiic_cable_*) and swept with the module. J6's OUT stays empty: it is the last board, and a plug there would hit link5.
- **Lid.** The IDC window is removed.
- **U4 reset part.** UMW MAX809R C347370 (2.63 V), chosen over the TCM809 2.93 V, which had too little margin against the ~3.0 V far-end rail.
- **Hub.** Hub r2 (Codex): 2.2 k pull-ups + an LTC4311 per arm, and all LCSC codes filled.
- **Checks.**
  - Local: module overlaps 0; Qwiic plugs vs links at the build pose 0.
  - Cloud: gello_r6j (A–D) was sent to main and supersedes gello_r6i.

### 21.6 rev6k (2026-12-15): Qwiic plug retention on the lid (fresh reviews 12-15)
- **Lug.** Each lid has a lug outside each frame slot.
  - The leg sits 0.3 behind the plug's back face (leg x 20.2..21.95, plug back 19.9).
  - Its root is thickened to x 19.1 above the plug (z ≥ 27.6), and it has a 4.6 cable notch, open at the board side.
  - It is a **plug stop, not a strain relief**. Route each cable through a keeper so that a pull doesn't load the crimps.
- **J6 (last board).** Its frame and lid have no +x slot and no +x lug; OUT stays empty. These are two print variants: a J6 frame and a J6 lid.
- **Assembly order** (the lug can't pass the plug once the board is on the lid):
  1. Plug both Qwiic cables into the bare board (in the bench order: IN cable from the previous joint, OUT cable to the next).
  2. Screw the board to the lid bosses with 2 × M2x6, dropping each cable into its lug notch from below.
  3. Lower the lid with the board onto the frame. The plugs and cables drop into the open-top slots.
  4. Fit 4 × M3x50.
  
  Changing a cable means removing the lid (4 × M3) and the board (2 × M2). This replaces r2 DESIGN's "≥15 axial withdrawal space".
- **Right arm.** It uses the **same, unmirrored** lids, frames and boards as the left. The lid and frame are symmetric in y apart from the M2 bosses at local y +8.5, so the boards sit identically in each module's own frame. IN is always at module −x. This overrides pair.py's note that right boards are rotated 180°, so pair.py's y-mirrored plugs at the same x are now the real geometry.
- **Checks.** Local: module overlaps 0; lids, plugs and cables vs links at the build pose 0. Cloud gello_r6k ran on the first lug (the same outer envelope; the root thickening adds 0.85 next to the wall, inside the cube-corner sweep).

### 21.7 rev6l (2026-12-18): zip-tie slots replace the cable keepers (user)
User 12-18: "we dont need these brackets for the wires, js put holes where they r through the middle of the beam and we can ziptie".
- leader_arm.py `ZIPTIE = True`: `cable_keeper()` now returns only a cutter. That cutter is a 5 mm (along the beam) x 2.5 mm (across) round-ended slot through the full beam thickness at the beam's mid-height, at each old keeper site: 2 on the upper arm, 1 each on the forearm riser and beam, 3 on the handle C-body. There are no keeper clips, no M3x10 screws and no keeper pilots. The superseded rev6k source is in cq/superseded_rev6a/leader_arm_r6k_final.py.
- The tie (≤ 3.6 wide) passes through the slot and wraps the cable plus the half of the beam above it. The slot sits on the beam's bending neutral axis, so the stiffness loss is negligible.
- Volume check against rev6k (local rebuild): every changed print is one valid solid, and the change per site is exactly the slot minus the old pilot. The upper arm (2 sites) is -179.5 mm³, the riser and beam -89.8 / -89.7, and the C-body (3 sites, 18 thick) -470.1. Every other print is unchanged.
- Order: the cable keepers and the 14 + 2 M3x10 are dropped, and a pack of zip ties is added (ORDER_DRAFT §C).

### 21.8 rev6m (2026-12-18): hub set screws + Codex assembly-review fixes
The review is in reviews/astra_assembly_r6k.md (gpt-6.3-astra, 12-18); each point below was checked before it was changed. The superseded rev6l is in cq/superseded_rev6a/leader_arm_r6l.py.
- **Hub retention (review #1, user: "screw clamp prolly (3dp is quite flexible)").** Before this, nothing but the press fit held a hub on its M8 head along the axis.
  - Each hub now has a radial **M3x6 cup-point set screw** in a Ø2.5 pilot (tap M3) at the head's mid-height (module z -23.05). It clamps a flat of the head, sits 0.5 under the hub rim, and turns with the hub. The hex socket is turned per joint so a flat faces the screw. The 13.0 AF press fit stays, so the joint still has zero backlash.
  - The angle from the beam is J1 180, J2 -64.5, J3 66, J4 -66, J5 180, J6 180. On J2–J4 this keeps the hole outside the brake felt's sweep, which covers the whole free side (opposite the beam ± range/2 + 13°). On every joint the hex-key path from the rim is clear of the bare child link.
  - A tangential pinch screw + slit was rejected. Its head counterbore makes an oblique notch in the rim right where the felt rubs, and the slit weakens the hub.
  - Checks:
    - set screw vs the M8 head: touching, 0.0 overlap;
    - head vs hub: 0.0;
    - set screw vs the parent link and its hardware over the full range of every joint: 0, with at least 1.74 clearance;
    - set-screw thread in its pilot: 13.0 mm³ (the modelled thread).
- **J6 lid (review #2):** the slot-closing tongues now follow `lug_sides`, so the J6 lid has only the -x tongue. Lid vs frame overlap is 0 (it was 52.5 mm³). J6 lid volume is -58.5.
- **Right arm, boards (review #3, confirmed):** pair.py placed the right boards mirrored in module x, which is a 180° turn: on J6, IN faced the closed wall, and on J1–J5, IN and OUT were swapped. They are now mirrored in module y, so IN stays at module -x (checked with a marker: right-arm module x -15, the same as the left). The lid and M2 screws follow the board, so **both arms print the same lids**; cover_lid_J6_R is no longer needed.
- **Bolt pressing (review #4):** the bench order in 21.3 ("press the M8 head into the hub (nut and washer stack)") pulls the head the wrong way. Instead:
  1. Put the hub's outer face on a flat support (a socket or tube under the hub, around the vent).
  2. Push the head down into the socket with a tube over the shank (about Ø8.5 ID × Ø12.5 OD, or a 13 mm deep socket) in a vise.
  3. Tighten the M3x6 set screw onto the flat.
  4. Do this on the bare child print, before the joint is assembled.
- **Zip-tie slots (review #5):** left as they are. They take about 12 % off the sideways section modulus, which brings them to the same level as the accepted sideways abuse case at the arm root (40 / 25 MPa, strength_check). That case is a proof-test item, not a design load.
- **J1 frame fit (review #8):**
  - The base walls are relieved 0.4 a side below the J1 housing face, so the frame now clears the walls by 0.4 (it was 0.0).
  - The foot opening grew from 44 × 38 to 46 × 38.8, so the 43.9 lid lugs pass with 1.05 a side.
  - Base volume -2366.
- **Nut slots (reviews #9 / #16):** the cover nut slots in the housing and the forearm lap nut pockets go from 5.5 to 5.7 (NUT_SLOT). This supersedes the "5.5 slot = 5.5 AF" line under §11 (the nuts are still snug: an exact 5.5 prints undersize). The forearm lap screw is now **M3x14** (2 mm past the nut); the sweep found no contact with the upper arm over the J3 range or the wrist over the J4 range.
- **Board vs frame posts (review #10):** the frame has a 31.8 × 23.8 relief from z 26.8 up, which gives 0.4 board clearance (it was 0.0). Frame volume -36.3.
- **Brake (review #13):** the felt is Ø6 × 3 (3 mm sheet). The felt and the M3x8 adjuster are now modelled as hardware (brake_felt / brake_m3x8). Over the range: 0 overlap with the child link.
- **Foot screws (fork H):** M5x14 becomes M5x12 (x14 ended about 0.1 above the 2020 slot floor, estimated). With a typical hammer nut, x12 still engages about 2–4 mm.
- **Checkers (review #18):** check_arm.py and pair.py no longer reference the removed keeper_handle. check_assembly.py uses L3_m3x14.
- **Volumes vs rev6l (mm³):**
  - base -2365.6
  - turret -50.0
  - upper arm -50.9
  - riser -41.1
  - beam -16.7
  - wrist -46.7
  - roll -46.6
  - handle hub -31.8
  - C-body 0
  - cover frame -36.3
  - lid 0 / J6 lid -58.5
  - All prints are single valid solids.
- **Onshape (not done here):** studios l0–l6 and mod/J6 need these changes:
  - hub pilots and the turned hex sockets;
  - base relief;
  - nut slots 5.7;
  - frame post relief;
  - the J6 lid's +x tongue removed (gj6.py);
  - right-arm lids and boards unmirrored (gright.py);
  - the lap M3x14.
