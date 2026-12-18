# Review request: GELLO hub board r2a (JLC PCBA order planned for tomorrow)
Read-only review of a small ESP32-C3 hub.

**What it does.**
- 2 USB-C ports (one native USB, one CH340C UART) feed a Schottky OR, a PTC fuse and a TLV62569 buck to 3V3.
- 2 switched arm rails (TPS2553DRVR-1 plus a 1 k bleed each), each with a Qwiic port to a daisy chain of 6 joint boards (see ../joint_chain_r2/DESIGN.md). Each arm bus has 2.2 k pull-ups and an LTC4311.
- 2 Qwiic Nunchuk ports.

**Files (all in gello/pcb/hub_r2/):** DESIGN.md, make_pcb.py (the netlist), BOM_jlc.csv, CPL_jlc.csv, verify.py, top.png, bottom.png, codex_logs/*.md.
Your earlier joint-board review is at ../joint_chain_r2/astra_review_r2.md; finding #2 there was about this hub.

**Check:**
1. Every IC's pinout vs its datasheet: ESP32-C3-WROOM-02 (including the strapping pins IO2/IO8/IO9 at boot), CH340C, TLV62569 + feedback divider (3.3 V?), TPS2553-1 (ILIM value and the current it sets), LTC4311, USBLC6-2SC6, 74LVC2G66 and the USB-C CC/shell.
2. Do the two USB hosts back-feed each other or the arm rails?
3. CPL rotations: the same pin-1 issue you found on the joint board.
4. Anything that would make 2 boards useless.

**Answer:** numbered findings, each with severity (blocker / should-fix / note), evidence and the exact fix; then a one-line verdict.
