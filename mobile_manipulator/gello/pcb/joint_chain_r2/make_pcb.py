"""GELLO joint_chain r2a. Run with KiCad 9 Python, then refill with KiCad 10 (build.sh).
Joint axis at (0,0), +y down, magnet on front. All references in board coordinates.
"""
import csv
import json
import math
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


def place(ref, value, library, name, x, y, pins, rot=0, lcsc=''):
    fp = pcb.FootprintLoad(str(LIB / (library + '.pretty')), name)
    if not fp:
        raise ValueError(name)
    fp.SetReference(ref)
    fp.SetValue(value)
    board.Add(fp)
    fp.Reference().SetLayer(pcb.F_Fab)
    expected = {str(i): n for i, n in enumerate(pins, 1)}
    if ref.startswith('J'):
        expected['MP'] = 'GND'
        # At a flush mouth the stock toes extend past the edge by 0.20.
        # Move only the MP lands inward by 0.50. Preserve full paste area.
        for pad in fp.Pads():
            if pad.GetNumber() == 'MP':
                pad.SetPosition(pad.GetPosition() - MM(0, 0.5))
        # Align the KiCad 10 STEP mouth (-2.475) to F.Fab (-2.575).
        model = fp.Models()[0]
        model.m_Offset.y = -0.1
        for line in list(fp.GraphicalItems()):
            if line.GetLayer() == pcb.F_SilkS and line.GetStart().y > pcb.FromMM(0.7):
                fp.Remove(line)  # mouth and tab edges
    for model in fp.Models():
        model.m_Filename = model.m_Filename.replace('KICAD9_', 'KICAD10_')
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(MM(x, y))
    if ref.startswith('H'):
        expected = {'': None}
    if set(expected) != {p.GetNumber() for p in fp.Pads()}:
        raise ValueError(f'{ref}: unexpected footprint pinout')
    for pad in fp.Pads():
        n = expected[pad.GetNumber()]
        if n:
            pad.SetNet(net(n))
    if pins and not ref.startswith('TP'):
        parts[ref] = (value, name, lcsc)


# Front view, pin 1 upper left. TI Figure 6-2, see DESIGN.md.
hall = (0.68 - 1.60/2, 1.85 - 2.90/2)
sot = 'Package_TO_SOT_SMD'
place('U1', 'TMAG5273A1QDBVR', sot, 'SOT-23-6', -hall[0], -hall[1],
      ['SCL_IN', 'GND', 'GND', '3V3', 'INT', 'SDA'], lcsc='C3716049')
place('U2', 'SN74HCS74DR', 'Package_SO', 'SOIC-14_3.9x8.7mm_P1.27mm', -1.7, -6.9,
      ['RESET_N', '3V3', 'INT', '3V3', 'OPEN', None, 'GND',
       None, None, '3V3', 'GND', 'GND', '3V3', '3V3'], 90, 'C2862638')
# TI Table 7-1, B low selects Y = A AND C.
place('U3', 'SN74LVC1G97DBVR', sot, 'SOT-23-6', 6, 0,
      ['GND', 'GND', 'SCL_IN', 'DRIVE', '3V3', 'OPEN'], lcsc='C128411')
place('U4', 'MAX809R (UMW 2.63V push-pull active-low)', sot, 'SOT-23', -6.6, 0,
      ['GND', 'RESET_N', '3V3'], 180, 'C347370')
for ref, sign, clk in [('J1', -1, 'SCL_IN'), ('J2', 1, 'SCL_OUT')]:
    place(ref, 'SM04B-SRSS-TB(LF)(SN)', 'Connector_JST',
          'JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal',
          sign * 12.925, 0, ['GND', '3V3', 'SDA', clk], sign * 90, 'C160404')
for i, (x, y) in enumerate(holes, 1):
    place(f'H{i}', 'M2', 'MountingHole', 'MountingHole_2.2mm_M2', x, y, [])
test_points = [
    ('SCL_IN', 'CKI', -9), ('SDA', 'SDA', -6), ('GND', 'GND', -3),
    ('3V3', '3V3', 0), ('INT', 'INT', 3), ('OPEN', 'Q', 6), ('SCL_OUT', 'CKO', 9),
]
for i, (signal, mark, x) in enumerate(test_points, 1):
    place(f'TP{i}', signal, 'TestPoint', 'TestPoint_Pad_D1.0mm', x, 6.6, [signal])

# Basic 0603 parts from electrical/kicad/v2_e1/out/lcsc_live_2026-12-09.txt
codes = {'100nF': 'C14663', '1uF': 'C15849', '100R': 'C22775', '10k': 'C25804'}
for ref, value, x, y, rot, a, b in [
        ('C1', '100nF', 0.6, 2.45, 180, '3V3', 'GND'),
        ('C2', '100nF', -8.1, -9.6, 180, '3V3', 'GND'),
        ('C3', '100nF', 8.8, -1.0, 90, '3V3', 'GND'),
        ('C6', '1uF', -8.1, -5.5, 180, '3V3', 'GND'),
        ('C7', '100nF', -8.0, 2.65, 180, '3V3', 'GND'),
        ('R3', '100R', 8.0, 2.9, 0, 'DRIVE', 'SCL_OUT'),
        ('R5', '10k', 4.1, 3.2, 0, '3V3', 'INT')]:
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
# Rule areas also exclude copper pours through future refills.
for x, y in holes:
    keep = pcb.ZONE(board)
    keep.SetIsRuleArea(True)
    keep.SetLayerSet(pcb.LSET.AllCuMask(2))
    keep.SetDoNotAllowCopperPour(True)
    keep.SetDoNotAllowVias(True)
    keep.SetDoNotAllowTracks(True)
    keep.SetDoNotAllowFootprints(False)
    keep.SetDoNotAllowPads(False)  # includes the NPTH, check SMT separately
    keep.Outline().NewOutline()
    for i in range(48):
        a = math.tau*i/48
        keep.Outline().Append(MM(x + 2.65*math.cos(a), y + 2.65*math.sin(a)))
    board.Add(keep)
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


label('GELLO   /   JOINT r2', 0, 9.95, h=1.05)
label('1 GND    2 3V3    3 SDA    4 SCL', 0, -6.65, True, 0.9)
label('GELLO   /   JOINT r2', 0, 6.45, True, 1.2)
for _, mark, x in test_points:
    label(mark, x, 8.1, h=0.8)
for ref, x, y in [('U1', -2.55, -2.45), ('U2', 4.4, -7), ('U3', 5.1, -2.9),
                  ('U4', -5.3, 2.65), ('C1', 0.6, 3.9), ('C2', -8.1, -8.2),
                  ('C3', 7.6, -4.55), ('C6', -8.1, -6.9), ('C7', -8, 4.15),
                  ('R3', 8, 4.35), ('R5', 4.1, 4.55)]:
    label(ref, x, y, h=0.8)
for sign, name in [(-1, 'IN'), (1, 'OUT')]:
    label(name, sign * 12.9, -5, h=1.2)
    label('1', sign * 9.55, sign * 1.5, h=0.8)

# Same A* as hub r0. Block via centres even on their own SMD lands.
router = maze.Router(board, outline, [(x, y, 2.7) for x, y in holes], -15.5, -11.5, 15.5, 11.5)
for pad in router.pads:
    blocked = router._pad_dist(pad) < 0.51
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


# Preserve short ground returns in the pockets between signal escapes.
for x, y in [(3.6, 0), (8.8, -3.0), (2.7, -2.7)]:
    i, j = router.cell(x, y)
    if router.via_ok(i, j, nets['GND'].GetNetCode()):
        _, vias = router.commit([(i, j, 0), (i, j, 1)], nets['GND'].GetNetCode())
        add_copper('GND', [], vias)
        print('Ground return', vias)

for n in ['RESET_N', 'INT', 'DRIVE', 'SCL_OUT', 'SDA', 'SCL_IN', 'OPEN', '3V3']:
    pads = [p for p in router.pads if p.GetNetname() == n]
    result = router.route_net(pads[0].GetNetCode(), pads)
    if result is None:
        raise RuntimeError('Cannot route ' + n)
    add_copper(n, *result)
    print(n, 'vias', result[1])

# Stitch pours away from pads. The saved-board check also tests via/pad spacing.
for x, y in [(-14, -5.9), (-10, -9), (-9.5, -7.7), (-5, 0), (-7, 4), (-3, -1),
             (-1.5, 2.5), (0, -8), (2, -3), (5, -6), (6, -1), (9, -4.2),
             (10, -9), (13, 4), (-9, 9), (0, 9), (9, 9), (-12, -3.5), (12, 3.5)]:
    i, j = router.cell(x, y)
    if router.via_ok(i, j, nets['GND'].GetNetCode()):
        add_copper('GND', [], [(x, y)])

# BOARD.Save may also create/overwrite a default project in KiCad 9.
project = HERE / 'joint_chain.kicad_pro'
template = project if project.exists() else HERE.parent / 'joint_chain/joint_chain.kicad_pro'
config = json.loads(template.read_text())
config['meta']['filename'] = project.name
config['board']['design_settings']['rules'].update(min_clearance=0.2, min_track_width=0.2, min_copper_edge_clearance=0.3)
board.Save(str(HERE / 'joint_chain.kicad_pcb'))
project.write_text(json.dumps(config, indent=2) + '\n')
with (HERE / 'BOM_r2.csv').open('w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    for value, name, code in dict.fromkeys(parts.values()):
        refs = [k for k, v in parts.items() if v == (value, name, code)]
        w.writerow([value, ','.join(refs), name, code])
