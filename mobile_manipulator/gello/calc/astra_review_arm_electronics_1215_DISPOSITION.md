# Disposition of Astra 6.3 review 12-15 (astra_review_arm_electronics_1215.md), rev6i

| # | Finding | Verified? | Action |
|---|---|---|---|
| 1 | Upper arm fails a 30 N sideways push with J1 on its stop (42 MPa) | Yes. strength_check now has SIDEWAYS rows: upper arm root 40.0 MPa and forearm root 27.9 MPa, vs 25 allowed. Both fail. | **Open, user decision:** widen the links (12 → ~16 hub plane, a big re-layout) or accept for pair #1 with a proof test. |
| 2 | Hub 3V3 budget / AMS1117 dropout | Plausible. The joint-board change alters the load. | Hub r1, after joint_chain: LDO with real headroom or a buck; power budget from the new board. |
| 3 | 29 vias in SMT pads on the hub | Not re-measured yet. The autorouter allows same-net vias in pads. | Hub r1: forbid vias in pads, then re-check drill vs mask. |
| 4 | Lid M2 pilot commented out; M2x6 stands 0.9 out of the lid | **Yes** (the cut sat inside a `#` comment) | Fixed: d1.7 pilot through the lid; M2x5 (tip 0.1 under the face, 3.4 mm in plastic). |
| 5 | Lap nut corner 0.17 below the slot floor | **Yes** (0.12 mm³, under the checker's threshold) | Fixed: slot floor −3.005 → −3.595. Probe: 0.000 mm³. |
| 6 | M5x8 into an 8 mm foot doesn't reach the T-nut | **Yes** | SCOPE BOM: M5x14 for the feet. |
| 7 | Neither board has a verified JLC release | Yes | Joint board replaced by joint_chain (Codex, in progress); hub r1 to get JLC BOM/CPL. |
| 8 | USB-C footprint vs the current HRO drawing | Not re-measured | Hub r1: overlay the current C165948 drawing. |
| 9 | Shared SSC DATA low-level margin with 14 pull-ups | Plausible | Superseded: the joint board is now a 4-wire daisy chain (joint_chain). |
| 10 | SSC is 16-bit command + safety word, not 24-bit SSI | Yes | Superseded with 9; check firmware notes on the new bus. |
| 11 | Shared-SCL Nunchuks conditional; GPIO8 boot strap | Plausible | Hub r1: 2-channel I2C switch, or keep with timeouts; test boot with both attached. |
| 12 | USB VBUS sense, bypass cap placement, diff pairs | Plausible | Hub r1. |
| 13 | Ribbon route unproven | Yes | Superseded: 4-wire chain cables, lengths from the CAD per hop. |
| 14a | Shear key protrudes from the bed face of both parts | **Yes** | Key and groove removed; the 2 × M3 take the couple in bearing (265 N/screw, 5.5 MPa); strength row added. |
| 14b | Brake ear: d6 through hole, no adjuster seat | **Yes** | Ear 8 radial: blind d6.2 felt pocket + d2.5 pilot for an M3x8 set screw (drag only). |
| 14c | Bearing / hex / key fits need coupons | Agree | Print one module coupon first (bench order in SCOPE). |
| 15 | Park stability, cables, magnet cap | Agree | Rest seat verified both ways (r6h sweep2); cap press-fit done (rev6i); hands-off test on the first print. |
| 16 | First-pair cost $260–405 | Agree on the order of magnitude | Firm cost after joint_chain + hub r1 BOMs. |
