# Task: design the GELLO joint encoder board r1, "joint_chain": 4-wire daisy chain, plug-together cables

You write only inside this folder (`mobile_manipulator/cad/gello/pcb/joint_chain/`). You may read the whole repo.

## Background
- GELLO leader arm, a pair (left + right): 7 encoder channels per arm (J1–J6 + 1 spare), 14 joint boards per pair, read by one hub board per pair.
- Current design, to be replaced: `../joint_sensor/` (TLE5012B, shared SSC CLK / DATA, per-board chip select over a 12-way ribbon with a 2x6 IDC per joint) and `../hub/` (ESP32-C3-WROOM-02 hub).
  - Read both `make_pcb.py` scripts: they hold the netlist + layout and are the style to follow.
  - Read `../../SCOPE_GELLO_LEADER.md` sections 3, 13–15 and 19.4.
- The user rejected pressing IDC connectors onto a ribbon (hard to get right) and ribbon cable in a moving arm (it fatigues, and hates the twist at J1 / J5 / J6).

## What the user asked for (their words, 12-15)
"4 wires and daisy chain seems a good direction (choose easy to source connectors + wires) ... ideally dont want to flash all these boards so if theres another option thats best."

## Requirements
1. **Bus:** at most 4 conductors between boards: power, ground, 2 signal. Daisy chain: each board has an IN and an OUT connector, plug-to-plug. The chain runs from the hub up the arm, J1 -> J6. All 7 boards are the identical design.
2. **Connectors and cable:**
   - Latching, keyed, cannot be plugged in the wrong way.
   - Easy to buy as PRE-MADE cables with plugs on both ends, in flexible silicone / high-strand wire, at roughly 100 / 150 / 200 / 300 mm, from Amazon or AliExpress, plus the board-side header at LCSC (JLC assembly).
   - Suggested: JST-PH 2.0 or JST-SH 1.0 4-pin. GH 1.25 is fine if pre-made cables are easy to get. Justify the choice.
   - Check the board header's LCSC part number and stock.
3. **No per-board firmware flashing, if any workable option exists.** This is the top preference. Evaluate at least these and pick the best; record the trade-offs in your report:
   - (a) A magnetic angle sensor with a native bus whose instances can be told apart on a shared 2-wire bus without per-board programming. Examples:
     - I2C parts with address-select pins or resistor-set addresses;
     - parts whose address can be assigned at runtime by the hub through an enumeration scheme that works over the chain;
     - SPI / SSI daisy-chain-capable parts (AS5047P / AS5048A support daisy chain), but these need more than 4 wires, so say if that kills them.
   - (b) Hardware auto-addressing on the chain using cheap logic. For example, each board gates power or the bus to the next board (a load switch or I2C bus switch) so the hub brings boards up one at a time and assigns each a runtime address. This works with sensors like TMAG5273 (runtime-programmable I2C address, built-in angle CORDIC) or AS5600L (volatile I2C address register).
   - (c) Only if (a) and (b) both fail: a small MCU per board (CH32V003 or PY32) whose identical firmware the HUB loads or updates over the chain, so the user never touches the boards individually.
   - Per-board solder jumpers or resistor IDs are OK only if they don't need 7 different BOM variants. One jumper set per board is acceptable but worse than (b).
   - Angle quality: 12 bit or better, low noise, at 500 Hz per arm at least, all 7 read per cycle. A 6 x 2.5 mm diametric magnet, 2–3 mm air gap.
4. **Mechanical fit (do not change the arm CAD):**
   - Keep the r0 board's outline (31 x 23 mm, KiCad origin = joint axis = sensor's sensitive centre) and its 2 x M2 holes at (-13.5, 8.5) and (13.5, 8.5).
   - The sensor sits on the FRONT (faces the magnet) at the origin. Connectors go on the BACK, near the edges, mating direction parallel to the board (side-entry) or vertical. If vertical, keep within the r0 IDC header's footprint region (centred about (6.35, -4.73)); the cover has a window there.
   - Say which you chose and what the cover window must be.
5. **Hub changes:**
   - Specify the hub board changes (2 chain ports, one per arm; any bus switches, pull-ups, power) as a short spec plus netlist edits in `hub_changes.md`. Don't edit `../hub/`.
   - The Nunchuks (I2C 0x52 each, one per arm) stay on the hub as they are.
6. **Power:** 3V3 at the hub, 7 boards per chain plus about 300 mm of cable per hop. Check the voltage drop and current. Put local decoupling on every board.

## Deliverables (in this folder)
- `make_pcb.py`: the same approach as `../joint_sensor/make_pcb.py` (pcbnew API). Run it with KiCad 9's python: `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 make_pcb.py`.
- Then run `kicad-cli pcb drc --refill-zones --save-board` (KiCad 10 CLI at `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`) and get 0 errors and 0 unconnected. Export the STEP, gerbers and drill, and a JLC BOM + CPL (LCSC part numbers, cheapest in-stock part meeting spec).
- Renders: `kicad-cli pcb render` top / bottom / iso PNGs.
- `DESIGN.md`:
  - the chosen architecture and why;
  - the rejected options and why;
  - the pinout;
  - the cable shopping list (exact search terms / example listings, lengths per hop: J1->J2 ... J5->J6);
  - the bus timing at 500 Hz;
  - the power budget;
  - the firmware outline for the hub (enumeration + read loop);
  - the cost per board at qty 14 and qty 100+.
- `hub_changes.md`, as above.

## Done means
DRC is clean, all files are exported, and DESIGN.md is complete. Report what you could NOT verify (stock, datasheet facts you inferred) clearly marked [unverified].
