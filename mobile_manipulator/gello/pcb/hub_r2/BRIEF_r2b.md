# Task: hub r2b, fix U8/U9 only, in this folder (gello/pcb/hub_r2/)

Read `astra_review_hub_r2a.md`, findings 1 and 2, then:

1. **Land pattern.** Give U8/U9 (74LVC2G66DP, TSSOP-8 / SOT505-2) the vendor land pattern: 0.65 mm pitch, pads 0.85 × 0.40 mm, pad centres ±1.775 mm, as in the exact EasyEDA C282354 footprint, which Astra's log at `astra_review_hub_r2a.log` describes. Reconnect the hand-routed USB traces in make_pcb.py (~lines 310–338).
2. **CPL rotation.** Derive the U8/U9 rotation from the exact C282354 EasyEDA footprint, as joint r2a did for its parts (see `../joint_chain_r2/easyeda_pads.csv` and its verify.py). Astra expects **180°**.
   - Also check every other IC's rotation the same way, wherever the exact footprint is available: U1, U2/U3, U4, U5, U6/U7, U10/U11.
   - List each one's source.
3. **Firmware / bench notes in DESIGN.md:**
   - finding 5: release IO4–7 before the arm switch turns off, or the rail is back-powered to ~1–1.6 V;
   - finding 3: ATTACH leakage test;
   - finding 4: USB switch qualification;
   - finding 6: use a ≥1 A supply.
4. **Rebuild.** Keep DRC at 0/0, via-in-pad at 0 and one-sided assembly. Write a JLC_ORDER_NOTES.md like the joint board's, listing the pin-1 targets to check in the JLC preview.

**Report:** start with DRC, via-in-pad and the final IC rotation table. Keep it short. No commits, carts or quotes.
