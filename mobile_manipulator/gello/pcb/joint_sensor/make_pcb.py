"""GELLO leader: joint sensor board r0 ("dumb" board: TLE5012B + R/C + 2x6 IDC header + 8 CS-select solder jumpers).
Run with KiCad 9's python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 make_pcb.py
Writes joint_sensor.kicad_pcb (+ .kicad_pro). Then: kicad-cli pcb drc / export step (see build.sh).

Board frame (KiCad coords, y down), origin = JOINT AXIS = centre of the TLE5012B sensitive area (package centre, datasheet Fig. 4).
FRONT (F.Cu) faces the magnet: all SMD parts on the front. The IDC box header is on the BACK (faces the joint cover; the ribbon
plugs in through a window in the cover). Ribbon (12 wires, 2x6 IDC, 2.54):
  1 CLK  2 GND  3 DATA  4 3V3  5 CS1  6 CS2  7 CS3  8 CS4  9 CS5  10 CS6  11 CS7  12 CS8
Each board picks its chip-select by bridging ONE solder jumper (left to right on the front: CS8 .. CS1).
TLE5012B SSC: DATA tri-states while CSQ is high (datasheet 3.8 / SSC section), so CLK and DATA are shared on the ribbon.
Series R per datasheet Fig. 11: 100R on SCK and CSQ, 470R on DATA. 100 nF at VDD.
"""
import os
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
FP = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
MM = pcbnew.VECTOR2I_MM
b = pcbnew.BOARD()
ds = b.GetDesignSettings()
b.SetCopperLayerCount(2)

nets = {}
def net(n):
    if n not in nets:
        ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
    return nets[n]

def place(lib, name, ref, val, x, y, rot=0, back=False, padnets=None):
    fp = pcbnew.FootprintLoad(FP + lib + '.pretty', name)
    fp.SetReference(ref); fp.SetValue(val)
    b.Add(fp)
    fp.SetOrientationDegrees(rot)
    if back:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetPosition(MM(x, y))
    fp.Reference().SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab)
    if back: fp.Reference().SetMirrored(True)
    for p in fp.Pads():
        if padnets and p.GetNumber() in padnets and padnets[p.GetNumber()]:
            p.SetNet(net(padnets[p.GetNumber()]))
    return fp

def padpos(fp, num):
    for p in fp.Pads():
        if p.GetNumber() == num:
            return (pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y))
    raise KeyError(num)

W = 0.25            # signal track
WP = 0.4            # power track
def trk(pts, n, layer=pcbnew.F_Cu, w=W):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(MM(x0, y0)); t.SetEnd(MM(x1, y1))
        t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net(n)); b.Add(t)

def via(x, y, n):
    v = pcbnew.PCB_VIA(b); v.SetPosition(MM(x, y)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    for L in (pcbnew.F_Cu, pcbnew.B_Cu): v.SetWidth(pcbnew.FromMM(0.6), L)
    v.SetNet(net(n)); b.Add(v)

# ---------------------------------------------------------------- parts
U1 = place('Package_SO', 'SOIC-8_3.9x4.9mm_P1.27mm', 'U1', 'TLE5012B E1000', 0, 0, 180,
           padnets={'1': '', '2': 'SCK_IC', '3': 'CSQ_IC', '4': 'DATA_IC', '5': '', '6': '3V3', '7': 'GND', '8': ''})
J1 = place('Connector_IDC', 'IDC-Header_2x06_P2.54mm_Vertical', 'J1', 'IDC 2x6 box header', 6.35, -4.73, 90, back=True,
           padnets={'1': 'CLK', '2': 'GND', '3': 'DATA', '4': '3V3', '5': 'CS1', '6': 'CS2', '7': 'CS3', '8': 'CS4',
                    '9': 'CS5', '10': 'CS6', '11': 'CS7', '12': 'CS8'})
# resistors, horizontal, inner pad (toward the IC) = pad 2 at x 4.99 after rot 180? -> place and read back
R1 = place('Resistor_SMD', 'R_0402_1005Metric', 'R1', '100R', 5.5, 0.635, 0, padnets={'1': 'SCK_IC', '2': 'CLK'})
R2 = place('Resistor_SMD', 'R_0402_1005Metric', 'R2', '100R', 5.5, -0.635, 0, padnets={'1': 'CSQ_IC', '2': 'CSQ_SEL'})
R3 = place('Resistor_SMD', 'R_0402_1005Metric', 'R3', '470R', 5.5, -1.905, 0, padnets={'1': 'DATA_IC', '2': 'DATA'})
C1 = place('Capacitor_SMD', 'C_0402_1005Metric', 'C1', '100nF', -5.0, 0.0, 90, padnets={'1': 'GND', '2': '3V3'})
MH1 = place('MountingHole', 'MountingHole_2.2mm_M2', 'H1', 'M2', -13.5, 8.5)
MH2 = place('MountingHole', 'MountingHole_2.2mm_M2', 'H2', 'M2', 13.5, 8.5)
JX = [-9.1 + 2.6 * j for j in range(8)]
CS_AT = ['CS8', 'CS7', 'CS6', 'CS5', 'CS4', 'CS3', 'CS2', 'CS1']        # jumper j (left -> right) selects this line
JP = []
for j, x in enumerate(JX):
    JP.append(place('Jumper', 'SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm', 'JP%d' % (j + 1), 'SEL_' + CS_AT[j], x, 7.6, 90,
                    padnets={'2': CS_AT[j], '1': 'CSQ_SEL'}))

def P(fp, n): return padpos(fp, n)
for fp, n in [(U1, '2'), (U1, '6'), (J1, '1'), (J1, '12'), (R1, '1'), (R1, '2'), (C1, '1'), (C1, '2'), (JP[0], '1'), (JP[0], '2')]:
    print(fp.GetReference(), n, P(fp, n))

# ---------------------------------------------------------------- routing (front = F.Cu, back = B.Cu)
# IC -> resistor inner pads (straight)
for fp, ic, n in [(R1, '2', 'SCK_IC'), (R2, '3', 'CSQ_IC'), (R3, '4', 'DATA_IC')]:
    trk([P(U1, ic), P(fp, '1')], n)
# DATA: R3 outer -> header 3 (F.Cu)
r3o = P(R3, '2'); h3 = P(J1, '3')
trk([r3o, (r3o[0], -2.6), (4.6, -3.6), h3], 'DATA')
# CLK: R1 outer -> via -> B.Cu -> header 1
r1o = P(R1, '2'); h1 = P(J1, '1')
trk([r1o, (7.0, 0.9)], 'CLK'); via(7.0, 0.9, 'CLK')
trk([(7.0, 0.9), (7.0, -3.9), h1], 'CLK', pcbnew.B_Cu)
# CSQ_SEL: R2 outer -> right -> down -> bus along y 9.4 -> jumper pad 1 (bottom)
r2o = P(R2, '2')
trk([r2o, (11.0, r2o[1]), (11.0, 9.4), (JX[0], 9.4)], 'CSQ_SEL')
for jp in JP:
    p1 = P(jp, '1'); trk([p1, (p1[0], 9.4)], 'CSQ_SEL')
# 3V3: header 4 -> up -> left -> down -> IC pin 6 (through C1 pad 2)
h4 = P(J1, '4'); u6 = P(U1, '6'); c2 = P(C1, '2')
trk([h4, (h4[0], -9.3), (-8.6, -9.3), (-8.6, u6[1]), (c2[0], u6[1]), u6], '3V3', w=WP)
trk([(c2[0], u6[1]), c2], '3V3', w=WP)
# GND: C1 pad 1 -> IC pin 7 (plus zones)
c1g = P(C1, '1'); u7 = P(U1, '7')
trk([c1g, (c1g[0] + 0.9, u7[1]), u7], 'GND', w=WP)
# CS fan on B.Cu: far pins detour one lane LEFT (x - 1.27) between the pad columns; 45 deg fan to y 5.2; via at y 6.1
SRC = {'CS1': ('5', 0.0), 'CS2': ('6', -1.27), 'CS3': ('7', 0.0), 'CS4': ('8', -1.27),
       'CS5': ('9', 0.0), 'CS6': ('10', -1.27), 'CS7': ('11', 0.0), 'CS8': ('12', -1.27)}
Y_END, Y_VIA = 5.2, 6.1
for j, cs in enumerate(CS_AT):
    pin, lane = SRC[cs]
    hx, hy = P(J1, pin)
    lx = hx + lane
    tx = JX[j]
    pts = [(hx, hy)]
    if lane:
        pts.append((lx, hy))
    dx = tx - lx
    yt = Y_END - abs(dx)
    pts += [(lx, yt), (tx, Y_END), (tx, Y_VIA)]
    trk(pts, cs, pcbnew.B_Cu)
    via(tx, Y_VIA, cs)
    trk([(tx, Y_VIA), P(JP[j], '2')], cs)

# ---------------------------------------------------------------- outline, zones, text
X0, X1, Y0, Y1 = -15.5, 15.5, -11.5, 11.5
def edge(pts):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(MM(x0, y0)); s.SetEnd(MM(x1, y1))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1)); b.Add(s)
edge([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)])
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net('GND'))
    o = z.Outline(); o.NewOutline()
    for x, y in [(X0 + 0.3, Y0 + 0.3), (X1 - 0.3, Y0 + 0.3), (X1 - 0.3, Y1 - 0.3), (X0 + 0.3, Y1 - 0.3)]:
        o.Append(MM(x, y))
    z.SetLocalClearance(pcbnew.FromMM(0.25)); z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    b.Add(z)
def text(s, x, y, layer=pcbnew.F_SilkS, h=0.8):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(MM(x, y)); t.SetLayer(layer)
    t.SetTextSize(MM(h, h)); t.SetTextThickness(pcbnew.FromMM(0.12))
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t)
for j, cs in enumerate(CS_AT):
    text(cs[2], JX[j], 10.6, h=0.8)
text('CS', -12.0, 6.0, h=0.8)
text('GELLO JOINT r0', 0, 10.3, pcbnew.B_SilkS, 0.8)
text('1CLK 3DATA 5-12 CS1-8', 0, 2.6, pcbnew.B_SilkS, 0.8)

# zones are filled by kicad-cli (drc --refill-zones --save-board): ZONE_FILLER segfaults in standalone python
out = os.path.join(HERE, 'joint_sensor.kicad_pcb')
b.Save(out)
# PCB_VIA::SetWidth(width, layer) stores the layer id as the width under this python build: patch the via size in the file
txt = open(out).read().replace('(size 0.000002)', '(size 0.6)')
open(out, 'w').write(txt)
print('saved', out)
