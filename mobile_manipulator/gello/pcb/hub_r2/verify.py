"""Verify hub_r2 after KiCad 10 refill, DRC and exports. No external libraries."""
from collections import Counter
import csv
import math
from pathlib import Path
import re
import zipfile

if not __debug__:
    raise RuntimeError('Checks require Python assertions')
board = Path('hub_r2.kicad_pcb').read_text()
report = Path('drc.rpt').read_text()
assert 'hub_r2.kicad_pcb' in report and 'Found 0 Footprint errors' in report
assert 'Found 0 DRC violations' in report and 'Found 0 unconnected pads' in report
assert board.count('(copperpour not_allowed)') == 1
zones = re.findall(r'^\t\(zone\n(.*?)^\t\)$', board, re.M | re.S)
assert len(zones) == 2 and all('(filled_polygon' in z for z in zones)

# Independent pin table including NC, paste windows and duplicated pins.
pins = {
    'U1': '3V3 EN CK_L DAT_L CK_R DAT_R SDA_R BOOT GND SCL_R RXD TXD USB_N USB_P SDA_L SCL_L ENR ENL GND',
    'U2': 'D1N GND D1P D1P VBUS1 D1N', 'U3': 'D2P GND D2N D2N VBUS2 D2P',
    'U4': 'V5 GND SW V5 FB', 'U5': 'GND RXD TXD 3V3 LINK2P LINK2N NC NC NC NC NC NC NC NC NC 3V3',
    'U6': 'ARM_L ILIM_L NC ENL GND 3V3 GND', 'U7': 'ARM_R ILIM_R NC ENR GND 3V3 GND',
    'U8': 'LINK1N D1N ATTACH1 GND D1P LINK1P ATTACH1 3V3',
    'U9': 'LINK2P D2P ATTACH2 GND D2N LINK2N ATTACH2 3V3',
    'U10': 'ARM_L GND ARM_L DAT_L GND CK_L', 'U11': 'ARM_R GND ARM_R DAT_R GND CK_R',
    'C14': 'ARM_L GND', 'C15': 'ARM_R GND',
    'J3': 'GND ARM_L DAT_L CK_L', 'J4': 'GND ARM_R DAT_R CK_R',
    'J5': 'GND 3V3 SDA_L SCL_L', 'J6': 'GND 3V3 SDA_R SCL_R',
    'D1': 'VIN VBUS1', 'D2': 'VIN VBUS2', 'D3': 'GND LED_A', 'L1': '3V3 SW',
    'F1': 'VIN V5', 'SW1': 'EN GND', 'SW2': 'BOOT GND',
    'R1': 'CC1A GND', 'R2': 'CC1B GND', 'R3': 'CC2A GND', 'R4': 'CC2B GND',
    'R5': '3V3 EN', 'R6': '3V3 BOOT', 'R7': 'ENL GND', 'R8': 'ENR GND',
    'R9': 'SCL_L 3V3', 'R10': 'SDA_L 3V3', 'R11': 'SCL_R 3V3', 'R20': 'SDA_R 3V3',
    'R12': '3V3 LED_A', 'R13': 'CK_L ARM_L', 'R14': 'DAT_L ARM_L',
    'R15': 'CK_R ARM_R', 'R16': 'DAT_R ARM_R', 'R18': 'USB_P LINK1P', 'R19': 'USB_N LINK1N',
    'R21': 'VBUS1 ATTACH1', 'R22': 'ATTACH1 GND', 'R23': 'VBUS2 ATTACH2', 'R24': 'ATTACH2 GND',
    'R25': '3V3 FB', 'R26': 'FB GND', 'R27': 'ILIM_L GND', 'R28': 'ILIM_R GND',
    'R29': 'ARM_L GND', 'R30': 'ARM_R GND',
}
for i in range(1, 14):
    pins[f'C{i}'] = {1:'V5', 5:'EN', 9:'ARM_L', 10:'ARM_R'}.get(i, '3V3')+' GND'
expected = Counter()
for ref, names in pins.items():
    for i, n in enumerate(names.split(), 1):
        expected[ref, str(i), n] = 2 if ref.startswith('SW') else 1
for i in (1, 2):
    for k, n in zip('A1 B12 A4 B9 B8 A5 B7 A6 A7 B6 A8 B5 B4 A9 B1 A12'.split(),
                    'GND GND VBUS VBUS NC CCA DN DP DN DP NC CCB VBUS VBUS GND GND'.split()):
        n = n.replace('VBUS', f'VBUS{i}').replace('CC', f'CC{i}').replace('DP', f'D{i}P').replace('DN', f'D{i}N')
        expected[f'J{i}', k, n] = 1
    expected[f'J{i}', 'S1', 'GND'] = 4
    expected[f'J{i}', '', 'NC'] = 2
for i in range(1, 5):
    expected[f'H{i}', '', 'NC'] = 1
    expected[f'J{i+2}', 'MP', 'GND'] = 2
for ref, count in [('U1', 9), ('U6', 2), ('U7', 2)]:
    expected[ref, '', 'NC'] = count


def read_pins(data):
    found = Counter()
    for fp in re.findall(r'^\t\(footprint .*?^\t\)$', data, re.M | re.S):
        ref = re.search(r'\(property "Reference" "(.*?)"', fp)[1]
        assert re.search(r'\(layer "(.*?)"\)', fp)[1] == 'F.Cu'
        if ref in ('U10', 'U11'):
            # Local, unrotated component-side coordinates, SC6 top view.
            assert '(footprint "SOT-363_SC-70-6"' in fp
            coords = re.findall(r'\(pad "(\d)" smd roundrect\s+\(at ([-.\d]+) ([-.\d]+)', fp)
            assert sorted(coords) == [
                ('1', '-0.95', '-0.65'), ('2', '-0.95', '0'), ('3', '-0.95', '0.65'),
                ('4', '0.95', '0.65'), ('5', '0.95', '0'), ('6', '0.95', '-0.65')]
        for k, body in re.findall(r'^\t\t\(pad "(.*?)" (.*?)^\t\t\)$', fp, re.M | re.S):
            n = re.search(r'\(net "([^"]+)"\)', body)
            found[ref, k, n[1] if n else 'NC'] += 1
    return found


actual = read_pins(board)
assert expected == actual, (actual-expected, expected-actual)
assert read_pins(board.replace('(pad "MP"', '(pad "99"', 1)) != expected
print(sum(actual.values()), 'pads match. Injected tab numbering error detected.')

# Use the saved board's local pads, transformed to top view (+Y up).
ic_pads = {}
anchors = {}
for fp in re.findall(r'^\t\(footprint .*?^\t\)$', board, re.M | re.S):
    ref = re.search(r'\(property "Reference" "(.*?)"', fp)[1]
    if not ref.startswith('U'):
        continue
    x, y, *angle = map(float, re.search(r'\(at ([^)]+)\)', fp)[1].split())
    rot = angle[0] if angle else 0
    assert rot % 90 == 0
    anchors[ref] = (x, -y, rot % 360)
    pads = {}
    for num, px, py in re.findall(r'\(pad "(\d+)" smd \w+\s+\(at ([-.\d]+) ([-.\d]+)', fp):
        pads[int(num)] = complex(float(px), -float(py)) * 1j**int(rot//90)
    ic_pads[ref] = pads
    if ref in ('U8', 'U9'):
        assert fp.count('(size 0.85 0.4)') == 8
        for i, dy in enumerate((.975, .325, -.325, -.975)):
            assert pads[1+i] == complex(-1.775, dy)
            assert pads[8-i] == complex(1.775, dy)

fab = Path('fab')
pth = (fab/'hub_r2-PTH.drl').read_text()
npth = (fab/'hub_r2-NPTH.drl').read_text()
edge = (fab/'hub_r2-Edge_Cuts.gm1').read_text()
assert set(re.findall(r'X(-?\d+)Y(-?\d+)D0[12]', edge)) == {
    (str(x), str(y)) for x in (0, 60000000) for y in (0, -45000000)}
assert 'T1C0.300' in pth and 'T2C0.600' in pth
vias = [(float(x), float(y)) for x, y in re.findall(r'^X([\d.]+)Y(-?[\d.]+)$', pth.split('\nT2\n')[0], re.M)]
assert len(set(vias)) == len(vias) == board.count('\n\t(via\n') == board.count('(size 0.6)') > 0
board_holes = {(round(float(x),3), round(-float(y),3)) for x,y in
               re.findall(r'\(via\s+\(at ([\d.]+) ([\d.]+)\)', board)}
assert board_holes == set(vias)
assert set(re.findall(r'^X.*G85.*', pth, re.M)) == {
    f'X{x:.3f}Y-{a}G85X{x:.3f}Y-{b}' for x in (30.675,39.325,42.675,51.325)
    for a,b in [(38.16,39.26), (42.49,43.29)]}
assert 'T1C0.600' in npth and 'T2C3.200' in npth
assert set(re.findall('^X.*', npth, re.M)) == {
    f'X{x:.1f}Y{-y:.1f}' for x in (4, 56) for y in (4, 41)} | {
    f'X{x+d:.2f}Y-39.21' for x in (35, 47) for d in (-2.89, 2.89)}
print('60 x 45 outline, four M3 and four peg holes,', len(vias), 'distinct 0.60/0.30 vias')


def flashes(path):
    """Conservative rectangle envelope for every aperture in these KiCad films."""
    dims = {}
    artwork = path.read_text()
    assert '%FSLAX46Y46*%' in artwork and '%MOMM*%' in artwork
    assert 'G36*' not in artwork and 'D01*' not in artwork
    for line in artwork.splitlines():
        spec = re.fullmatch(r'%ADD(\d+)(RoundRect|C|R|O),(.+)\*%', line)
        select = re.fullmatch(r'D(\d+)\*', line)
        flash = re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*', line)
        if spec:
            r, *p = map(float, spec[3].split('X'))
            if spec[2] == 'C':
                dims[spec[1]] = r/2, r/2
            elif spec[2] in ('R', 'O'):
                dims[spec[1]] = r/2, p[0]/2
            else:
                assert len(p) == 9 and p[-1] == 0
                dims[spec[1]] = r + max(map(abs, p[:8:2])), r + max(map(abs, p[1:8:2]))
        elif select:
            w, h = dims[select[1]]
        elif flash:
            yield int(flash[1])/1e6, int(flash[2])/1e6, w, h
        else:
            assert 'D03*' not in line


def gap(point, aperture):
    u, v = point
    x, y, w, h = aperture
    return math.hypot(max(0, abs(x-u)-w), max(0, abs(y-v)-h))


for film, ext in [('F_Paste','gtp'), ('F_Mask','gts'), ('B_Paste','gbp'), ('B_Mask','gbs')]:
    path = fab/f'hub_r2-{film}.{ext}'
    openings = list(flashes(path))
    assert len(openings) == {'F_Paste':266, 'B_Paste':0, 'F_Mask':272, 'B_Mask':16}[film]
    if not openings:
        assert film == 'B_Paste'
        continue
    distances = [min(gap(point, a) for a in openings) for point in vias]
    print(f'{film} {len(openings)} openings, {sum(d <= .15 for d in distances)} drill hits, '
          f'min drill gap {min(distances)-.15:.3f} mm, annulus gap {min(distances)-.30:.3f} mm')
    assert min(distances) > .30
    assert gap(openings[0][:2], openings[0]) == 0
    if film.startswith('F'):
        for x in (35, 47):
            for dx in (-1.775, 1.775):
                for dy in (-.975, -.325, .325, .975):
                    assert (x+dx, round(-28.7+dy, 3), .425, .20) in openings
            for dx in (-3.2,-2.4,-1.75,-1.25,-.75,-.25,.25,.75,1.25,1.75,2.4,3.2):
                assert (x+dx,-38.14,.30 if abs(dx)>2 else .15,.57) in openings

with open('BOM_jlc.csv') as f:
    bom = list(csv.DictReader(f))
with open('positions.csv') as f:
    pos = list(csv.DictReader(f))
fitted = set(pins) | {'J1', 'J2'}
assert Counter(r['Ref'] for r in pos) == Counter(fitted) == Counter(
    ref for row in bom for ref in row['Designator'].split(','))
step = Path('hub_r2.step').read_text()
assert 'END-ISO-10303-21;' in step
assert not set(re.findall(r'#(\d+)', step)) - set(re.findall(r'^#(\d+)\s*=', step, re.M))
assert board.count('GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step') == 2
assert board.count('SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal.step') == 4
step_refs = set(re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+','([A-Z]+\d+)'", step))
assert fitted <= step_refs, fitted - step_refs
print(len(fitted), 'placements in BOM, KiCad position export and STEP')
codes = {ref: row['LCSC Part #'] for row in bom for ref in row['Designator'].split(',')}
assert all(re.fullmatch(r'C[0-9]+', c) for c in codes.values())
for refs, code in [('U1','C2934560'), ('U2 U3','C2827654'), ('U5','C84681'),
                   ('R29 R30','C21190'), ('R13 R14 R15 R16','C4190'), ('R18 R19','C23345'), ('U4','C141836'),
                   ('L1','C50543'), ('F1','C207036'), ('U6 U7','C411878'), ('U8 U9','C282354'),
                   ('U10 U11','C580856'), ('C14 C15','C14663'), ('R9 R10 R11 R20','C23162')]:
    assert all(codes[ref] == code for ref in refs.split()), refs
print(len(bom), 'BOM rows with LCSC codes, r2b assignments match')

# Exact EasyEDA zero-degree coordinates and symbol names from astra_review_hub_r2a.log.
with open('easyeda_pads.csv') as f:
    library = list(csv.DictReader(f))
functions = {
    'C2934560': '3V3 EN IO4 IO5 IO6 IO7 IO8 IO9 GND IO10 RXD TXD IO18 IO19 IO3 IO2 IO1 IO0 EP',
    'C2827654': 'IO1 GND IO2 IO2 VBUS IO1',
    'C141836': 'EN GND SW VIN FB',
    'C84681': 'GND TXD RXD V3 D+ D- NC. OUT# CTS# DSR# RI# DCD# DTR# RTS# R232 VCC',
    'C411878': 'OUT ILIM FAULT# EN GND IN EP',
    'C282354': '1Y 1Z 2E GND 2Y 2Z 1E VCC',
    'C580856': 'VCC GND ENABLE BUS2 GND BUS1',
}


def fit_ic(ref, code):
    points = [p for p in library if p['LCSC'] == code]
    names = functions[code].split()
    assert len(names) == len(pins[ref].split()) == len(ic_pads[ref])
    # U1 has one solid ground pad under the library's nine EP lands.
    pin_map = list(enumerate(names, 1))
    if ref == 'U1':
        pin_map.extend([(19, 'EP')] * 8)
    assert [(int(p['Pad']), p['Function']) for p in points] == pin_map, ref
    source = [complex(float(p['X_mm']), float(p['Y_mm'])) for p in points]
    if ref == 'U1':
        source[18:] = [sum(source[18:])/9]
    target = [ic_pads[ref][i+1] for i in range(len(source))]
    errors = [max(abs(b - a * 1j**turn) for a, b in zip(source, target)) for turn in range(4)]
    # U4 and U5 have different land row spacings. Check orientation only.
    tolerance = {'U4': .17, 'U5': .40}.get(ref, .02)
    turns = [i for i, err in enumerate(errors) if err < tolerance]
    assert len(turns) == 1, (ref, code, errors)
    turn = turns[0]
    print(f'{ref} {90*turn} deg, exact {code}, {len(points)} lands, '
          f'max error {errors[turn]:.4f} mm, flipped {errors[(turn+2)%4]:.3f} mm')
    return 90*turn


placements = []
for row in pos:
    ref = row['Ref']
    part, = [r for r in bom if ref in r['Designator'].split(',')]
    assert (part['Comment'], part['Footprint']) == (row['Val'], row['Package'])
    assert row['Side'] == 'top'
    if ref in ('R13', 'R14', 'R15', 'R16'):
        assert (row['Val'], row['Package']) == ('2.2k', 'R_0603_1608Metric')
    if ref in ('R29', 'R30'):
        assert (row['Val'], row['Package']) == ('1k', 'R_0603_1608Metric')
    if ref in ('U10', 'U11'):
        assert row['Val'] == 'LTC4311CSC6#TRPBF'
    if ref in ('C14', 'C15'):
        assert (row['Val'], row['Package']) == ('100nF', 'C_0603_1608Metric')
    x, y = float(row['PosX']), float(row['PosY'])
    rot = float(row['Rot']) % 360
    assert rot % 90 == 0, ref
    rot = int(rot)
    if ref.startswith('U'):
        assert (x, y, rot) == anchors[ref], ref
        rot = fit_ic(ref, codes[ref])
    # Fab body centres from the local outlines. Gerber Y is up.
    if ref == 'U1':
        assert (x,y) == (24,-7.1)
        y += 3.10
    if ref in ('J3','J4','J5','J6'):
        x += -.45 if ref in ('J3','J5') else .45
    placements.append([ref, f'{x:.4f}mm', f'{y:.4f}mm', 'Top', rot])

angles = {r[0]: r[-1] for r in placements}
assert (angles['U8'], angles['U9']) == (180, 180)
assert (angles['U10'], angles['U11']) == (0, 180)
with open('CPL_jlc.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    w.writerows(placements)

files = sorted(fab.glob('hub_r2-*.g??')) + sorted(fab.glob('hub_r2-*.drl'))
assert len(files) == 11
with zipfile.ZipFile('hub_gerbers_r2.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for path in files:
        z.write(path, path.name)
with zipfile.ZipFile('hub_gerbers_r2.zip') as z:
    assert all(z.read(path.name) == path.read_bytes() for path in files)
print('ZIP readback matches all 11 checked files.')
