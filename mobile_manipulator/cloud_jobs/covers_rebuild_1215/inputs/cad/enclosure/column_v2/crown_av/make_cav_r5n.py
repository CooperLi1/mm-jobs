"""Build cav_r5n.py = cav_r4.py + the NTP3RC fix (crown AV r5n, 2026-12-05, research agent). Read-only on cav_r4.py.
  1. amplifier board (and base pocket / cap / isolator, which follow AMP z0) 2.0 lower: AMP z0 1285.9 -> 1283.9 (plug head to the roof >= 1.5 worst case).
  2. top amp-base -> cup-pad screw moved out from under the plug head: (y -122, z 1342.6) -> (y -135.5, z 1342.6); its 4.5 ear goes with it.
  3. cup pad extended locally to carry it: x 49..62, y -140..-131, z 1336..cup top (above the +x ear-screw tunnels, top 1331).
  4. bottom screw (y -122, z 1282.5) now under the lowered board: its ear is dropped; head seat 0.2 into the base plate (x 64.3), screw M3x12 ISO 7380-1
     (an M3x16 from that seat would pass the 12.5 pilot); head top x 65.95 = 0.55 to the board back (66.5)."""
import os
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, 'cav_r4.py')).read()
def rep(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
rep("y0=-141.0, z0=1285.9,", "y0=-141.0, z0=1283.9,")
rep("PAD_SCR = ((-122.0, 1282.5), (-122.0, 1342.6))", "PAD_SCR = ((-122.0, 1282.5), (-135.5, 1342.6))    # r5n: top screw out from under the NTP3RC head\nSCR12 = dict(d=3.0, L=12.0, head_d=5.7, head_h=1.65, pilot=2.8, clear=3.4)   # r5n bottom pad screw M3x12 ISO 7380-1\nPAD_TOP_EXT = ((-140.0, -131.0), 1336.0)   # r5n: local cup-pad extension (y range, z bottom) for the moved top screw")
rep("    o = o.union(box((s['x'] + c['hx'] - 1.0, c['pad_x']), c['pad_y'], (z0, z1)))                   # pad for the amplifier holder on the +x end\n",
    "    o = o.union(box((s['x'] + c['hx'] - 1.0, c['pad_x']), c['pad_y'], (z0, z1)))                   # pad for the amplifier holder on the +x end\n"
    "    o = o.union(box((s['x'] + c['hx'] - 1.0, c['pad_x']), (PAD_TOP_EXT[0][0], PAD_TOP_EXT[0][1] + 0.01), (PAD_TOP_EXT[1], z1)))   # r5n pad extension\n")
rep("AXT = AXB + AMP['t']", "PAD_SEAT_B = AXP - 0.2                     # r5n 64.3 bottom pad-screw head seat (0.2 counterbore in the plate)\nAXT = AXB + AMP['t']")
rep("    for y, z in PAD_SCR:                                                                           # ears: 4.5 thick under the M3x16 heads\n"
    "        o = o.union(cyl_x(y, z, 4.5, AXP - 0.01, AXB)).cut(cyl_x(y, z, A.SCR['clear'] / 2, AX0 - 1, AXB + 1))\n",
    "    (yb, zb), (yt, zt) = PAD_SCR                                                                   # r5n: ear on the top screw only\n"
    "    o = o.union(cyl_x(yt, zt, 4.5, AXP - 0.01, AXB)).cut(cyl_x(yb, zb, SCR12['head_d'] / 2 + 0.5, PAD_SEAT_B, AXB + 1))\n"
    "    for y, z in PAD_SCR: o = o.cut(cyl_x(y, z, A.SCR['clear'] / 2, AX0 - 1, AXB + 1))\n")
rep("[_screw_x((AXB, y, z), A.SCR) for y, z in PAD_SCR]", "[_screw_x((PAD_SEAT_B, PAD_SCR[0][0], PAD_SCR[0][1]), SCR12), _screw_x((AXB, PAD_SCR[1][0], PAD_SCR[1][1]), A.SCR)]")
rep("('amp pad thread engagement / d', (AX0 - (AXB - A.SCR['L'])) / 3.0, 1.5),",
    "('amp pad thread engagement / d', (AX0 - (AXB - A.SCR['L'])) / 3.0, 1.5), ('amp pad thread engagement / d, bottom M3x12 (r5n)', (AX0 - (PAD_SEAT_B - SCR12['L'])) / 3.0, 1.5), ('bottom M3x12 tip short of the 12.5 pilot end (r5n)', (PAD_SEAT_B - SCR12['L']) - (AX0 - 12.5), 0.5), ('base plate under the bottom head (r5n)', PAD_SEAT_B - AX0, 1.2), ('cup pad wall round the moved top pilot, -y side (r5n)', PAD_SCR[1][0] - A.SCR['pilot'] / 2 - PAD_TOP_EXT[0][0], 1.2),")
open(os.path.join(H, 'cav_r5n.py'), 'w').write(s); print('wrote cav_r5n.py')
