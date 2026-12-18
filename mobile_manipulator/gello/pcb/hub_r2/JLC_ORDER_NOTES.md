# GELLO hub r2b · JLC preview

60 × 45 mm, 1.6 mm thick, two copper layers. Assemble all 68 parts on top only. Use [Gerbers](hub_gerbers_r2.zip), [BOM](BOM_jlc.csv) and [CPL](CPL_jlc.csv) together. **Hold assembly until the preview matches these targets.**

View from [above](top.png) with USB-C at the bottom. The source column gives the exact EasyEDA part and JSON line in [Astra’s saved log](astra_review_hub_r2a.log). Angles are final CPL values.

| Ref | Source · log line | CPL | Pin 1 on board |
|---|---|---:|---|
| U1 | C2934560 · 949 | 0° | Upper left |
| U2, U3 | C2827654 · 985 | 0° | Lower left |
| U4 | C141836 · 1011 | 180° | Upper left |
| U5 | C84681 · 977 | 0° | Lower left |
| U6 | C411878 · 1040 | 270° | Upper left |
| U7 | C411878 · 1040 | 90° | Lower right |
| **U8, U9** | **C282354 · 912** | **180°** | **Upper left** |
| U10 | C580856 · 1048 | 0° | Lower right |
| U11 | C580856 · 1048 | 180° | Upper left |

- **U8/U9** must have four leads on each of the left and right sides. Pin 1 centres are (33.225, 27.725) and (45.225, 27.725) mm from the board’s upper left, Y down. [Astra finding 1](astra_review_hub_r2a.md) reports a different tape convention. If JLC uses 270°, accept it only if the mark and all eight leads line up as above.
- U1 antenna points up and overhangs the edge. Confirm both castellated rows and the exposed pad align. CPL uses the body centre, 3.10 mm above the library pad origin. Check U4/U5 lead overlap and U6/U7 exposed pads.
- J1/J2 open down with shell tabs in the plated slots. J3/J5 open left and J4/J6 right. D1/D2 stripes face left, D3 cathode right. Check RESET and BOOT contact orientation.
