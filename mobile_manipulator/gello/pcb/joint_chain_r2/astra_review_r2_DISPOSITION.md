# Disposition of astra_review_r2.md (12-15, handing session)
| # | Finding | Verdict | Action |
|---|---|---|---|
| 1 | U1/U3 CPL rotation 270 → 180 | Plausible: Astra read the exact JLCEDA footprints, while r2 used a proxy | Codex r2a re-derives the rotations from the exact footprints; check the JLC preview before paying |
| 2 | Hub r2 LTC4311 pins wrong | To check against the ADI p.2 pinout once hub r2 lands | Hub follow-up: pins 1 VCC, 2 GND, 3 EN, 4 BUS2, 5 GND, 6 BUS1 |
| 3 | Generator still says TCM809, so a rebuild reverts U4 | Valid (make_pcb.py:82 checked) | Codex r2a |
| 4 | 1.5 mm spacer + rev6j bosses would saturate the sensor | Valid: rev6j bosses already reach the board | No spacer; Codex r2a fixes DESIGN.md. The order draft has no spacers. |
| 5 | MAX809R release up to 560 ms | Valid | Firmware waits ≥600 ms (DESIGN.md, Codex r2a) |
| 6 | POR clear / standby / no sleep during enumeration | Valid | Firmware notes |
| 7 | SCL stretching not guaranteed | Residual risk | Bench scope check; no SCL-INT modes |
| 8 | TPS2553DRVR-1 has no QOD | **Valid**: the local datasheet shows QOD only on TPS25530-1, which LCSC doesn't stock. My hub r2 brief wrongly called "TPS25530" a typo. | Hub follow-up: keep C411878 and add a 1 kΩ bleed from each arm rail to GND (~15 ms discharge), or wait ≥1 s off in firmware |
| 9 | Connector edges vs panel V-cut | Valid | Routed edges + tabs, in the JLC notes |
| 10–12 | Gate logic, pinouts, layout OK | — | — |
