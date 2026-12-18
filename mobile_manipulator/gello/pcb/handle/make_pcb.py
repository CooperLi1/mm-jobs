"""GELLO leader HANDLE board r0. Run with KiCad 9's python (see ../joint_sensor/make_pcb.py for the toolchain notes).
Board frame (KiCad, y down): origin = THUMBSTICK AXIS. +X = grip forward (toward the follower's tool point), +Y = grip -y.
TOP (F) = thumbstick FJH10K-S3D (Favor Union Hall) + 2 x 6x6x13 tact (B1, B2): they poke through the top shell.
BOTTOM (B) = CH32V003F4P6 (TSSOP-20), linear Hall DRV5053 (SOT-23) over the trigger magnet, passives, 2x6 IDC box header (the per-arm ribbon).
Ribbon: 1 CLK 2 GND 3 DATA 4 3V3 5..12 CS1..CS8. The handle answers on CS8 (fixed; joints use CS1..CS6, CS7 spare).
CH32V003F4P6 pins (WCH reference schematic CH32V003F4P6-R0-1v1, vendor/ds/): 5 PA1/A1, 6 PA2/A0, 7 VSS, 8 PD0, 9 VDD, 10 PC0, 11 PC1/NSS,
13 PC3, 15 PC5/SCK, 17 PC7/MISO, 18 PD1/SWIO, 19 PD2/A3.
Use (pins on the column facing the stick): 1 PD4/A7 = trigger Hall, 2 PD5 = stick click, 3 PD6 = B1, 5 PA1/A1 = stick Y, 6 PA2/A0 = stick X,
10 PC0 = B2 (GPIO with internal pull-ups);
SPI slave: SCK <- CLK (100R), NSS <- CS8 (100R), MISO -> DATA (470R). SWIO + GND on a 2-pad header (WCH-LinkE; board powered by the ribbon).
DRV5053 (TI, SOT-23 DBZ): 1 VCC, 2 OUT, 3 GND (checked: TI SLIS153 pin table, DBZ; VCC 2.5-38 V, bypass >= 10 nF)."""
import os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
FP = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
MM = pcbnew.VECTOR2I_MM
b = pcbnew.BOARD(); b.SetCopperLayerCount(2)
nets = {}
def net(n):
    if n not in nets:
        ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
    return nets[n]
def place(lib, name, ref, val, x, y, rot=0, back=False, padnets=None, libpath=None):
    fp = pcbnew.FootprintLoad(libpath or (FP + lib + '.pretty'), name)
    fp.SetReference(ref); fp.SetValue(val); b.Add(fp)
    fp.SetOrientationDegrees(rot)
    if back: fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetPosition(MM(x, y))
    fp.Reference().SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab)
    if back: fp.Reference().SetMirrored(True)
    fp.Value().SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab)
    for p in fp.Pads():
        k = p.GetNumber()
        if padnets and k in padnets and padnets[k]: p.SetNet(net(padnets[k]))
    return fp
def pads(fp):
    return [(p.GetNumber(), round(pcbnew.ToMM(p.GetPosition().x), 3), round(pcbnew.ToMM(p.GetPosition().y), 3)) for p in fp.Pads()]

# ------------------------------------------------------------------ parts (r0: placed + nets; NOT ROUTED yet -> ratsnest)
U1 = place(None, 'FJH10K-S3D_Hall_Thumbstick', 'U1', 'FJH10K-S3D', 0, 0, 0, libpath=os.path.join(HERE, 'gello.pretty'),
           padnets={'V1_3': '3V3', 'V1_2': 'STICK_X', 'V1_1': 'GND', 'V2_3': '3V3', 'V2_2': 'STICK_Y', 'V2_1': 'GND',
                    'S_a': 'CLICK', 'S_c': 'CLICK', 'S_b': 'GND', 'S_d': 'GND'})
SW1 = place('Button_Switch_THT', 'SW_PUSH_6mm_H13mm', 'SW1', 'B1 6x6x13 tact', -27.25, -10.75, 0, padnets={'1': 'B1', '2': 'GND'})
SW2 = place('Button_Switch_THT', 'SW_PUSH_6mm_H13mm', 'SW2', 'B2 6x6x13 tact', -27.25, 6.25, 0, padnets={'1': 'B2', '2': 'GND'})
U2 = place('Package_SO', 'TSSOP-20_4.4x6.5mm_P0.65mm', 'U2', 'CH32V003F4P6', -32.0, 0.0, 0, back=True,
           padnets={'1': 'TRIG', '2': 'CLICK', '3': 'B1', '5': 'STICK_Y', '6': 'STICK_X', '7': 'GND', '9': '3V3', '10': 'B2',
                    '11': 'NSS_R', '15': 'SCK_R', '17': 'MISO_R', '18': 'SWIO'})
U3 = place('Package_TO_SOT_SMD', 'SOT-23', 'U3', 'DRV5053 (linear Hall)', -16.5, 0.0, 180, back=True, padnets={'1': '3V3', '2': 'TRIG', '3': 'GND'})
J1 = place('Connector_IDC', 'IDC-Header_2x06_P2.54mm_Vertical', 'J1', 'IDC 2x6 box header', -51.27, -6.35, 0, back=True,
           padnets={'1': 'CLK', '2': 'GND', '3': 'DATA', '4': '3V3', '12': 'CS8'})
J2 = place('Connector_PinHeader_2.54mm', 'PinHeader_1x02_P2.54mm_Vertical', 'J2', 'SWIO/GND (no part fitted)', -39.5, -9.5, 90,
           padnets={'1': 'SWIO', '2': 'GND'})
R1 = place('Resistor_SMD', 'R_0402_1005Metric', 'R1', '100R', -38.3, 0.325, 0, back=True, padnets={'1': 'CLK', '2': 'SCK_R'})
R2 = place('Resistor_SMD', 'R_0402_1005Metric', 'R2', '100R', -46.0, 8.0, 0, back=True, padnets={'1': 'CS8', '2': 'NSS_R'})
R3 = place('Resistor_SMD', 'R_0402_1005Metric', 'R3', '470R', -46.0, -3.81, 0, back=True, padnets={'1': 'DATA', '2': 'MISO_R'})
C1 = place('Capacitor_SMD', 'C_0402_1005Metric', 'C1', '100nF', -22.5, 3.6, 90, back=True, padnets={'1': 'GND', '2': '3V3'})
C2 = place('Capacitor_SMD', 'C_0603_1608Metric', 'C2', '1uF', -20.0, 3.6, 90, back=True, padnets={'1': 'GND', '2': '3V3'})
C3 = place('Capacitor_SMD', 'C_0402_1005Metric', 'C3', '100nF', -14.0, 2.6, 0, back=True, padnets={'1': '3V3', '2': 'GND'})
HOLES = [(-44.0, -11.3), (-44.0, 11.3), (12.8, -11.3), (12.8, 11.3)]
for i, (x, y) in enumerate(HOLES):
    place('MountingHole', 'MountingHole_2.2mm_M2', 'H%d' % (i + 1), 'M2', x, y)
for fp in (U1, SW1, SW2, U2, U3, J1, J2, R1, R2, R3, C1, C2, C3):
    print(fp.GetReference(), pads(fp))

# ------------------------------------------------------------------ outline, zones, text
X0, X1, Y0, Y1, CH = -58.0, 15.0, -13.5, 13.5, 2.0
def edge(pts):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(MM(x0, y0)); s.SetEnd(MM(x1, y1))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1)); b.Add(s)
OUTLINE = [(X0 + CH, Y0), (X1 - CH, Y0), (X1, Y0 + CH), (X1, Y1 - CH), (X1 - CH, Y1), (X0 + CH, Y1), (X0, Y1 - CH), (X0, Y0 + CH), (X0 + CH, Y0)]
edge(OUTLINE)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net('GND'))
    o = z.Outline(); o.NewOutline()
    for x, y in OUTLINE[:-1]:
        o.Append(MM(x - 0.3 * (1 if x > 0 else -1) * (abs(x) > 10), y - 0.3 * (1 if y > 0 else -1)))
    z.SetLocalClearance(pcbnew.FromMM(0.25)); z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); b.Add(z)
def text(s, x, y, layer=pcbnew.F_SilkS, h=0.8):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(MM(x, y)); t.SetLayer(layer)
    t.SetTextSize(MM(h, h)); t.SetTextThickness(pcbnew.FromMM(0.12))
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t)
text('GELLO HANDLE r1', -35.0, 12.4, pcbnew.B_SilkS)
text('B1', -17.0, -8.5); text('B2', -17.0, 8.5); text('SWIO', -38.2, -11.8)
# ------------------------------------------------------------------ r1: routed by autoroute.py (grid A*, this folder); GND = both pours
import json
sys.path.insert(0, HERE)
import autoroute
RES = autoroute.route_board(b, OUTLINE, [(x, y, 2.6) for (x, y) in HOLES], (X0, Y0, X1, Y1),
                            ['3V3', 'NSS_R', 'SCK_R', 'MISO_R', 'CLK', 'CS8', 'DATA', 'SWIO', 'TRIG', 'STICK_X', 'STICK_Y', 'CLICK', 'B1', 'B2', 'GND'], gnd=None)
json.dump(RES, open(os.path.join(HERE, 'route_result.json'), 'w'), indent=1)
if os.environ.get('FILL_ZONES', '0') == '1':          # ZONE_FILLER segfaults in standalone python (tried 12-07): off; GND is routed
    zf = pcbnew.ZONE_FILLER(b); print('zone fill', zf.Fill(b.Zones()))
out = os.path.join(HERE, 'handle.kicad_pcb'); b.Save(out)
# PCB_VIA::SetWidth stores a bad size under this python build (see ../joint_sensor/make_pcb.py): patch the via size in the file
txt = open(out).read().replace('(size 0.000002)', '(size 0.6)')
open(out, 'w').write(txt)
print('saved', out)
