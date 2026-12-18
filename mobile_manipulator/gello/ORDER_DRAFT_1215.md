# GELLO leader pair: order draft (12-15, updated 12-18). Ready for the user to review; NOT ordered (user 12-18).

**Status (12-18).** Both boards are done and reviewed by Astra, with fixes applied. The rev6k arm model (lid plug-retaining lug) passed its cloud recheck (cloud_jobs/gello_r6k: all stages CLEAN). Unverified: prices below are estimates [E]; pin-1 in the JLC preview; which hardware is already in stock.

Quantities are for **one pair** (2 arms × 6 joints) plus spares. Nothing is carted or bought.

## A. JLCPCB (PCB + assembly, one-sided economic)
| Board | Files | Qty | Note |
|---|---|---|---|
| Joint board r2a | pcb/joint_chain_r2/joint_chain_gerbers_r2.zip, BOM_r2.csv, CPL_r2.csv (+ JLC_ORDER_NOTES.md: route the connector edges, no V-cut) | 20 assembled (12 used + 8 spare; enumeration is only proven on the bench) | ~$6.88 each at 15 [E] |
| Hub r2b | pcb/hub_r2/hub_gerbers_r2.zip, BOM_jlc.csv, CPL_jlc.csv (+ JLC_ORDER_NOTES.md) | 2 assembled (1 + 1 spare) | DRC 0/0; Astra reviewed r2a, and r2b fixed U8/U9 |
| | | | ~7–10 days to ship |

Check every pin-1 against each board's JLC_ORDER_NOTES.md in JLC's placement preview before paying.

## B. Amazon / Adafruit / SparkFun (cables and modules)
| Item | Qty | Note |
|---|---|---|
| Qwiic/STEMMA QT straight cable 200 mm (SparkFun 14204 or Amazon multipack) | 6 | J1–J2 and J5–J6 per arm, + 2 spare |
| 300 mm (Adafruit 5384) | 4 | J4–J5 per arm, + 2 spare |
| 400 mm (Adafruit 5385) | 4 | J2–J3 and hub–J1, per arm |
| 500 mm (SparkFun 17257) | 3 | J3–J4 per arm, + 1 spare |
| Adafruit #4836 Wii Nunchuck breakout (STEMMA QT) | 2 | + one 100–200 mm Qwiic cable each to the hub |
| Wii Nunchuk (clone OK) | 2 | |

Hop lengths come from the joint centres in leader_arm.py: J1–J2 125, J2–J3 264, J3–J4 280, J4–J5 104, J5–J6 58 mm straight, each with slack for joint travel. Cable lengths still to confirm against the r6j renders.

## C. Hardware (Amazon). Counts come from the r6j model (cloud stage_A parts_s10_zero.json) × 2 arms, with ~10 % spares
| Item | Model count / arm | Order / pair | Where |
|---|---|---|---|
| 608ZZ bearing | 12 | 24 (pack of 25–30) | 2 per joint |
| M8 × 40 hex-head bolt | 6 | 12 + 2 | joint shaft |
| M8 nyloc nut | 6 | 12 + 2 | |
| M8 washer | 30 | 60 + 10 | 5 per joint |
| Ø6 × 2.5 diametric N35 magnet | 6 | 12 + 4 | press-fit in the cap |
| M3 × 50 SHCS | 24 | 48 + 4 | cover screws, 4 per joint |
| M3 hex nut | 24 + 6 | 60 + 6 | covers, forearm lap, handle |
| M3 × 25 SHCS | 2 | 4 + 2 | handle lap |
| M3 × 20 SHCS | 2 | 4 + 2 | handle clamp |
| M3 × 14 SHCS (rev6m: was × 12, which ended flush with the nut) | 2 | 4 + 2 | forearm lap |
| Zip ties, ≤ 3.6 mm wide (rev6l: replace the cable-keeper clips and their M3 × 10; user 12-18) | 7 | 1 pack of 100 | through the 5 × 2.5 slots (2 upper arm, 2 forearm, 3 handle) |
| M3 × 8 set screw | 3 | 6 + 2 | brake ear on J2–J4 |
| M3 × 6 cup-point set screw (ISO 4029; rev6m, user 12-18 "screw clamp") | 6 | 12 + 4 | one per hub: clamps the M8 head in its socket (tap the Ø2.5 pilot M3) |
| Felt, 3 mm sheet (cut Ø6 × 3 plugs; rev6m: the ear pocket is 3 deep, was listed as 1–2 mm) | 3 | 1 sheet | brake |
| M2 × 6 self-tapping screw | 12 | 24 + 6 | joint board to lid bosses (**no spacers**) |
| 2020 extrusion, pre-cut | | 2 × 300 + 1 × 600 | base (pair.py) |
| 2020 flat T joining plate | | 2 | T-joints |
| M5 × 12 SHCS + M5 hammer nut (rev6m: × 14 ended ~0.1 above the 2020 slot floor) | 3 | 6 | arm foot to bar |
| M5 × 8 SHCS + M5 hammer nut | | 10 | T-plates (3 + 2 each) |
| C-clamp | | 2 | base to desk |

Also an M3 tap (for the 6 hub set-screw pilots + 3 brake pilots per arm), if none is on hand.

Before buying anything, check it against the parts already bought (memory rule): 608ZZ, M3 and M5 screws, and hammer nuts may already be in stock.

## D. Prints (PETG)
Per arm: 6 × cover frame, cover lid, magnet cap, outer spacer, plus the links, handle and base blocks. Print STEPs (rev6k): cloud_jobs/gello_r6k/stage_A/out/parts (16 files). The J6 frame/lid variants and right-arm parts are not exported yet.

## E. Estimated totals [E] (not quoted)
| Vendor | What | Estimate |
|---|---|---|
| JLCPCB | 20 joint boards + 2 hubs, assembled, + shipping | ~$140 + ~$60-80 + ~$20 = ~$220-240 |
| Amazon / Adafruit / SparkFun | 17 Qwiic cables, 2 Nunchuk breakouts, 2 Nunchuk clones | ~$55-65 |
| Amazon | hardware in section C (less what is already in stock) | ~$60-80 |
| **Total** | | **~$335-385** |
