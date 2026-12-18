"""GELLO joint_chain r1. Run with KiCad 9 Python, then refill with KiCad 10 (build.sh).
Joint axis at (0,0), +y down, magnet on front. All references in board coordinates.
"""
import csv
import json
from pathlib import Path
import sys

import pcbnew as pcb

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / 'handle'))
import autoroute as maze

LIB = Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints')
MM = pcb.VECTOR2I_MM
board = pcb.BOARD()
board.SetCopperLayerCount(2)
nets, parts = {}, {}
outline = [(-15.5, -11.5), (15.5, -11.5), (15.5, 11.5), (-15.5, 11.5), (-15.5, -11.5)]
holes = [(-13.5, 8.5), (13.5, 8.5)]


def net(name):
    if name not in nets:
        nets[name] = pcb.NETINFO_ITEM(board, name)
        board.Add(nets[name])
    return nets[name]


def place(ref, value, library, name, x, y, pins, rot=0, back=False, lcsc=''):
    fp = pcb.FootprintLoad(str(LIB / (library + '.pretty')), name)
    if not fp:
        raise ValueError(name)
    fp.SetReference(ref)
    fp.SetValue(value)
    board.Add(fp)
    fp.SetOrientationDegrees(rot)
    if back:
        fp.Flip(fp.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetPosition(MM(x, y))
    fp.Reference().SetLayer(pcb.B_Fab if back else pcb.F_Fab)
    fp.Reference().SetMirrored(back)
    expected = {str(i): n for i, n in enumerate(pins, 1)}
    if back:
        expected['MP'] = 'GND'  # both metal anchor tabs
    if ref.startswith('H'):
        expected = {'': None}
    if set(expected) != {p.GetNumber() for p in fp.Pads()}:
        raise ValueError(f'{ref}: unexpected footprint pinout')
    for pad in fp.Pads():
        n = expected[pad.GetNumber()]
        if n:
            pad.SetNet(net(n))
    if pins:
        parts[ref] = (value, name, lcsc)


# SCL reaches this board's sensor immediately. U2 /Q forces the next clock high
# until the hub releases a deliberate long-low clock pulse. See DESIGN.md.
sot = 'Package_TO_SOT_SMD'
place('U1', 'TMAG5273A1QDBVR', sot, 'SOT-23-6', 0, 0,
      ['SCL_IN', 'GND', 'GND', '3V3', None, 'SDA'])
place('U2', 'SN74HCS74DR', 'Package_SO', 'SOIC-14_3.9x8.7mm_P1.27mm', -8, 0.6,
      ['RESET_N', '3V3', 'ADVANCE', '3V3', None, 'BLOCK', 'GND',
       None, None, '3V3', 'GND', 'GND', '3V3', '3V3'])
place('U3', 'SN74LVC1G32DBVR', sot, 'SOT-23-5', 7.6, 0,
      ['SCL_IN', 'BLOCK', 'GND', 'DRIVE', '3V3'])
for ref, x, clk in [('J1', -6, 'SCL_IN'), ('J2', 6, 'SCL_OUT')]:
    place(ref, 'BM04B-GHS-TBT(LF)(SN)', 'Connector_JST',
          'JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical',
          x, -5.7, ['3V3', clk, 'SDA', 'GND'], back=True)
for i, (x, y) in enumerate(holes, 1):
    place(f'H{i}', 'M2', 'MountingHole', 'MountingHole_2.2mm_M2', x, y, [])

# Basic 0603 parts from electrical/kicad/v2_e1/out/lcsc_live_2026-12-09.txt
codes = {'100nF': 'C14663', '1uF': 'C15849', '100R': 'C22775',
         '10k': 'C25804', '100k': 'C25803'}
for ref, value, x, y, rot, a, b in [
        ('C1', '100nF', 1.0, 2.9, 180, '3V3', 'GND'),
        ('C2', '100nF', -4.7, -5.3, 180, '3V3', 'GND'),
        ('C3', '100nF', 11.6, -0.9, 0, '3V3', 'GND'),
        ('C4', '100nF', -13.2, -0.6, 180, 'ADVANCE', 'GND'),
        ('C5', '1uF', -13.2, -3.9, 180, 'RESET_N', 'GND'),
        ('C6', '1uF', -1.5, -5.3, 0, '3V3', 'GND'),
        ('R1', '10k', -13.2, 1.0, 0, 'SCL_IN', 'ADVANCE'),
        ('R2', '100k', -13.2, -2.3, 180, 'RESET_N', '3V3'),
        ('R3', '100R', 11.6, 1.0, 0, 'DRIVE', 'SCL_OUT'),
        ('R4', '100k', -3.3, -7.3, 0, 'SCL_IN', '3V3')]:
    kind = 'Capacitor' if ref[0] == 'C' else 'Resistor'
    place(ref, value, kind + '_SMD', ref[0] + '_0603_1608Metric',
          x, y, [a, b], rot, lcsc=codes[value])

for a, b in zip(outline, outline[1:]):
    edge = pcb.PCB_SHAPE(board)
    edge.SetShape(pcb.SHAPE_T_SEGMENT)
    edge.SetStart(MM(*a))
    edge.SetEnd(MM(*b))
    edge.SetLayer(pcb.Edge_Cuts)
    edge.SetWidth(pcb.FromMM(0.1))
    board.Add(edge)
for layer in (pcb.F_Cu, pcb.B_Cu):
    zone = pcb.ZONE(board)
    zone.SetLayer(layer)
    zone.SetNet(net('GND'))
    poly = zone.Outline()
    poly.NewOutline()
    for x, y in outline[:-1]:
        poly.Append(MM(x, y))
    zone.SetLocalClearance(pcb.FromMM(0.25))
    zone.SetMinThickness(pcb.FromMM(0.25))
    zone.SetPadConnection(pcb.ZONE_CONNECTION_FULL)
    zone.SetIslandRemovalMode(pcb.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(zone)


def label(s, x, y, back=False, h=0.85):
    t = pcb.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(MM(x, y))
    t.SetLayer(pcb.B_SilkS if back else pcb.F_SilkS)
    t.SetMirrored(back)
    t.SetTextSize(MM(h, h))
    t.SetTextThickness(pcb.FromMM(0.15))
    board.Add(t)


label('GELLO  /  JOINT r1', 0, 9.4, h=1.2)
label('MAGNET', 0, 5)
label('U1', 0, -2.8)
label('U2', -8, 6)
label('U3', 7.6, 2.9)
for ref, x, y in [('R4', -3.3, -8.8), ('C2', -5.9, -6.8), ('C6', 1, -5.3),
                  ('C5', -13.2, -5.4), ('R1', -13.2, 2.4), ('C3', 11.6, -2.4),
                  ('R3', 11.6, 2.5), ('C1', 3.6, 2.9)]:
    label(ref, x, y, h=0.8)
label('J1  IN', -6, -9.9, True, 1.1)
label('J2  OUT', 6, -9.9, True, 1.1)
label('IN', -12, -6, True)
label('OUT', 12.5, -6, True)
label('1 3V3    2 SCL    3 SDA    4 GND', 0, 4.1, True)
label('GELLO     /     r1', 0, 8.9, True, 1.1)


# Same A* as hub r0. Block via centres even on their own SMD lands.
router = maze.Router(board, outline, [(x, y, 2.7) for x, y in holes], -15.5, -11.5, 15.5, 11.5)
for pad in router.pads:
    blocked = router._pad_dist(pad) < 0.42
    for layer in router.vmap:
        layer[blocked] = -2


def add_copper(name, segments, vias):
    maze.add_copper(board, nets[name], segments, [])
    for x, y in vias:
        via = pcb.PCB_VIA(board)
        via.SetPosition(MM(float(x), float(y)))
        via.SetDrill(pcb.FromMM(0.3))
        for layer in (pcb.F_Cu, pcb.B_Cu):
            via.SetWidth(layer, pcb.FromMM(0.6))
        via.SetNet(nets[name])
        board.Add(via)


for n in ['RESET_N', 'ADVANCE', 'DRIVE', 'SCL_OUT', 'SDA', 'SCL_IN', 'BLOCK', '3V3']:
    pads = [p for p in router.pads if p.GetNetname() == n]
    result = router.route_net(pads[0].GetNetCode(), pads)
    if result is None:
        raise RuntimeError('Cannot route ' + n)
    add_copper(n, *result)
    print(n, 'vias', result[1])

# Stitch pours away from pads. The saved-board check also tests via/pad spacing.
for x, y in [(-14, -6), (-9, -9), (-7, -2), (-6, 5), (-3, -1), (-2, 2),
             (0, -8), (2, -3), (5, 1), (8, -9), (11, -3), (13, 2),
             (-9, 8), (0, 7), (9, 8)]:
    i, j = router.cell(x, y)
    if router.via_ok(i, j, nets['GND'].GetNetCode()):
        add_copper('GND', [], [(x, y)])

# BOARD.Save may also create/overwrite a default project in KiCad 9.
project = HERE / 'joint_chain.kicad_pro'
template = project if project.exists() else HERE.parent / 'joint_sensor/joint_sensor.kicad_pro'
config = json.loads(template.read_text())
config['meta']['filename'] = project.name
config['board']['design_settings']['rules'].update(min_clearance=0.2, min_track_width=0.2)
board.Save(str(HERE / 'joint_chain.kicad_pcb'))
project.write_text(json.dumps(config, indent=2) + '\n')
with (HERE / 'BOM_r1.csv').open('w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    for value, name, code in dict.fromkeys(parts.values()):
        refs = [k for k, v in parts.items() if v == (value, name, code)]
        w.writerow([value, ','.join(refs), name, code])
