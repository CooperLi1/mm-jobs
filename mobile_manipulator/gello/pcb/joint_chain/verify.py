"""Checks specific to the KiCad 10 r1 exports. Run here with python3 verify.py."""
import csv
import math
from collections import Counter
from pathlib import Path
import re
import zipfile

# Independent pin table, in ascending pin order. Include NC, mechanical pads and NPTH.
pins = {
    'U1': 'SCL_IN GND GND 3V3 NC SDA',
    'U2': 'RESET_N 3V3 ADVANCE 3V3 NC BLOCK GND NC NC 3V3 GND GND 3V3 3V3',
    'U3': 'SCL_IN BLOCK GND DRIVE 3V3',
    'J1': '3V3 SCL_IN SDA GND', 'J2': '3V3 SCL_OUT SDA GND',
    'C1': '3V3 GND', 'C2': '3V3 GND', 'C3': '3V3 GND', 'C6': '3V3 GND',
    'C4': 'ADVANCE GND', 'C5': 'RESET_N GND', 'R1': 'SCL_IN ADVANCE',
    'R2': 'RESET_N 3V3', 'R3': 'DRIVE SCL_OUT', 'R4': 'SCL_IN 3V3',
}
expected = Counter((ref, str(i), n) for ref, names in pins.items()
                   for i, n in enumerate(names.split(), 1))
for i in (1, 2):
    expected[f'J{i}', 'MP', 'GND'] = 2
    expected[f'H{i}', '', 'NC'] = 1


def read_pins(board):
    found = Counter()
    for fp in re.findall(r'^\t\(footprint .*?^\t\)$', board, re.M | re.S):
        ref = re.search(r'\(property "Reference" "(.*?)"', fp)[1]
        for number, body in re.findall(r'^\t\t\(pad "(.*?)" (.*?)^\t\t\)$', fp, re.M | re.S):
            n = re.search(r'\(net "([^"]+)"\)', body)
            found[ref, number, n[1] if n else 'NC'] += 1
    return found


board = Path('joint_chain.kicad_pcb').read_text()
actual = read_pins(board)
assert actual == expected, (actual - expected, expected - actual)
assert read_pins(board.replace('(pad "MP"', '(pad "99"', 1)) != expected
print(f'{sum(actual.values())} pads match including NC, both pairs of tabs and holes. Extra pin fault detected.')
zones = re.findall(r'^\t\(zone\n(.*?)^\t\)$', board, re.M | re.S)
assert len(zones) == 2
for zone in zones:
    area = 0
    for poly in zone.split('(filled_polygon')[1:]:
        pts = [(float(x), float(y)) for x, y in re.findall(r'\(xy (\S+) ([^ )]+)\)', poly)]
        area += abs(sum(x*v - y*u for (x, y), (u, v) in zip(pts, pts[1:] + pts[:1]))) / 2
    assert 0 < area <= 31*23
    print(re.search(r'\(layer "(.*?)"\)', zone)[1], f'GND fill {area:.1f} / 713 mm²')

fab = Path('fab')
npth = (fab / 'joint_chain-NPTH.drl').read_text()
assert 'T1C2.200' in npth and set(re.findall('^X.*', npth, re.M)) == {'X-13.5Y-8.5', 'X13.5Y-8.5'}
pth = (fab / 'joint_chain-PTH.drl').read_text()
vias = [(float(x), float(y)) for x, y in re.findall(r'^X(.*)Y(.*)$', pth, re.M)]
assert 'T1C0.300' in pth and len(vias) == board.count('\n\t(via\n') > 0
assert board.count('(size 0.6)') == len(vias)
edge = (fab / 'joint_chain-Edge_Cuts.gm1').read_text()
assert set(re.findall(r'X(-?\d+)Y(-?\d+)D0[12]', edge)) == {
    (str(x), str(y)) for x in (-15500000, 15500000) for y in (-11500000, 11500000)}
print(f'31 x 23 outline, two 2.2 mm NPTH, {len(vias)} plated 0.6/0.3 vias')

# Conservative bounding boxes for KiCad RoundRect and circular flashes.
for side, count in [('F', 45), ('B', 12)]:
    for film, ext in [('Paste', 'p'), ('Mask', 's')]:
        path = fab / f'joint_chain-{side}_{film}.g{("t" if side == "F" else "b")}{ext}'
        dims, gaps = {}, []
        for line in path.read_text().splitlines():
            spec = re.fullmatch(r'%ADD(\d+)(RoundRect|C),(.+)\*%', line)
            select = re.fullmatch(r'D(\d+)\*', line)
            flash = re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*', line)
            if spec:
                r, *p = map(float, spec[3].split('X'))
                if spec[2] == 'C':
                    dims[spec[1]] = r/2, r/2
                else:
                    assert len(p) == 9 and p[-1] == 0
                    dims[spec[1]] = r + max(map(abs, p[:8:2])), r + max(map(abs, p[1:8:2]))
            elif select:
                w, h = dims[select[1]]
            elif flash:
                x, y = int(flash[1])/1e6, int(flash[2])/1e6
                gaps.append(min(math.hypot(max(0, abs(x-u)-w), max(0, abs(y-v)-h))
                                for u, v in vias) - 0.15)
        assert len(gaps) == count + (2 if film == 'Mask' else 0) and min(gaps) > 0
        print(path.name, len(gaps), f'flashes, drill edge gap >= {min(gaps):.3f} mm')

with open('BOM_r1.csv') as f:
    bom = list(csv.DictReader(f))
with open('positions.csv') as f:
    pos = list(csv.DictReader(f))
assert Counter(r['Ref'] for r in pos) == Counter(pins.keys()) == Counter(
    ref for row in bom for ref in row['Designator'].split(','))
step = Path('joint_chain.step').read_text()
assert set(re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+','([JCUR]\d+)'", step)) == set(pins)
assert 'END-ISO-10303-21;' in step
print('All 15 components in BOM, positions and STEP')
print('LCSC matches still required:', [r['Comment'] for r in bom if not r['LCSC Part #']])

# Provisional JLC rotations using electrical/kicad/tools/jlc_assembly_any.py.
# Header anchor is centre of paste extents. Verify land origin and rotation in preview.
with open('CPL_r1.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for row in pos:
        ref = row['Ref']
        item, = [r for r in bom if ref in r['Designator'].split(',')]
        assert (item['Comment'], item['Footprint']) == (row['Val'], row['Package'])
        assert row['Side'] == ('bottom' if ref.startswith('J') else 'top')
        x, y = float(row['PosX']), float(row['PosY'])
        if ref in ('J1', 'J2', 'U1'):
            assert (x, y) == {'U1': (0, 0), 'J1': (-6, 5.7), 'J2': (6, 5.7)}[ref]
        offset = {'U1': 180, 'U2': 270, 'U3': 180}.get(ref, 0)
        w.writerow([ref, f'{x:.4f}mm', f'{y:.4f}mm', row['Side'].title(),
                    (int(float(row['Rot'])) + offset) % 360])

files = sorted(fab.glob('joint_chain-*.g??')) + sorted(fab.glob('joint_chain-*.drl'))
assert len(files) == 11
with zipfile.ZipFile('joint_chain_gerbers_r1.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for path in files:
        z.write(path, path.name)
