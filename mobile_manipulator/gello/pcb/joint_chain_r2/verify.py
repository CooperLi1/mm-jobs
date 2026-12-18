"""Checks specific to the KiCad 10 r2a exports. Run here with python3 verify.py."""
import csv
import math
from collections import Counter
from pathlib import Path
import re
import zipfile

# Independent pin table, in ascending pin order. Include NC, mechanical pads and NPTH.
pins = {
    'U1': 'SCL_IN GND GND 3V3 INT SDA',
    'U2': 'RESET_N 3V3 INT 3V3 OPEN NC GND NC NC 3V3 GND GND 3V3 3V3',
    'U3': 'GND GND SCL_IN DRIVE 3V3 OPEN',
    'U4': 'GND RESET_N 3V3',
    'J1': 'GND 3V3 SDA SCL_IN', 'J2': 'GND 3V3 SDA SCL_OUT',
    'C1': '3V3 GND', 'C2': '3V3 GND', 'C3': '3V3 GND', 'C6': '3V3 GND',
    'C7': '3V3 GND', 'R3': 'DRIVE SCL_OUT', 'R5': '3V3 INT',
}
expected = Counter((ref, str(i), n) for ref, names in pins.items()
                   for i, n in enumerate(names.split(), 1))
for i, n in enumerate('SCL_IN SDA GND 3V3 INT OPEN SCL_OUT'.split(), 1):
    expected[f'TP{i}', '1', n] = 1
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
assert len(zones) == 4 and '(thickness 1.6)' in board
zones = [z for z in zones if '(keepout' not in z]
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

# Test the actual copper, including the ground pours. All output coordinates
# in this section use Gerber +Y up, relative to the axis.
heads = [(-13.5, -8.5), (13.5, -8.5)]
head_gaps = []
pads = {}
tabs = {}


def distance_to_heads(a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    for x, y in heads:
        t = ((x-a[0])*dx + (y-a[1])*dy) / (dx*dx + dy*dy or 1)
        t = max(0, min(t, 1))
        yield math.hypot(x-a[0]-t*dx, y-a[1]-t*dy) - 2.25


def check_film(path, expected_count, copper=False):
    dims, gaps = {}, []
    pad = None
    inside = False
    for line in path.read_text().splitlines():
        spec = re.fullmatch(r'%ADD(\d+)(RoundRect|C),(.+)\*%', line)
        select = re.fullmatch(r'D(\d+)\*', line)
        move = re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*', line)
        tag = re.fullmatch(r'%TO.P,([^,]+),([^,*]+).*', line)
        if spec:
            r, *p = map(float, spec[3].split('X'))
            if spec[2] == 'C':
                dims[spec[1]] = r/2, r/2
            else:
                assert len(p) == 9 and p[-1] == 0
                dims[spec[1]] = r + max(map(abs, p[:8:2])), r + max(map(abs, p[1:8:2]))
        elif select:
            w, h = dims[select[1]]
        elif tag:
            pad = tag.groups()
        elif line == '%TD*%':
            pad = None
        elif line == 'G36*':
            inside = True
            crossings = [0, 0]
        elif line == 'G37*':
            assert not any(c % 2 for c in crossings), 'head inside pour'
            inside = False
        elif move:
            x, y = int(move[1])/1e6, int(move[2])/1e6
            if move[3] == '3':
                if copper:
                    if pad:
                        if pad[1] == 'MP':
                            # C160404 pad 5 is on the pin-4 side, 6 on the pin-1 side.
                            key = (pad[0], '5' if x*y > 0 else '6')
                            assert key not in tabs
                            tabs[key] = complex(x, y)
                        else:
                            pads[pad] = x, y
                        if pad[0].startswith('TP'):
                            assert w == h == 0.5
                        if pad[1] == 'MP':
                            assert abs(x) == 14.3 and abs(y) == 2.8
                            assert math.isclose(abs(x)+w, 15.2)
                    head_gaps.append(min(math.hypot(max(0, abs(x-u)-w), max(0, abs(y-v)-h))
                                         for u, v in heads) - 2.25)
                else:
                    gaps.append(min(math.hypot(max(0, abs(x-u)-w), max(0, abs(y-v)-h))
                                    for u, v in vias) - 0.30)
            if move[3] == '1':
                assert copper
                head_gaps.append(min(distance_to_heads(prev, (x, y))) - (0 if inside else w))
                if inside:
                    a, b = prev
                    for i, (u, v) in enumerate(heads):
                        if (y > v) != (b > v) and u < a + (x-a)*(v-b)/(y-b):
                            crossings[i] += 1
            prev = x, y
        else:
            assert not line.startswith(('X', 'Y', 'G02', 'G03', '%LPC')), line
    if not copper:
        assert len(gaps) == expected_count, (path, len(gaps))
        print(path.name, len(gaps), 'flashes', f'min ring gap {min(gaps):.3f} mm' if gaps else '')
        assert not gaps or min(gaps) >= 0.20 - 1e-6


for side, suffix, paste, mask in [('F', 't', 55, 64), ('B', 'b', 0, 2)]:
    check_film(fab / f'joint_chain-{side}_Cu.g{suffix}l', None, True)
    check_film(fab / f'joint_chain-{side}_Paste.g{suffix}p', paste)
    check_film(fab / f'joint_chain-{side}_Mask.g{suffix}s', mask)
print(f'Minimum copper clearance to M2 heads {min(head_gaps):.3f} mm')
assert min(head_gaps) > 0.35
for j, sign in [('J1', -1), ('J2', 1)]:
    for pin in range(1, 5):
        assert pads[j, str(pin)] == (sign*10.925, sign*(pin-2.5))
for i in range(1, 8):
    assert pads[f'TP{i}', '1'] == (3*i-12, -6.6)

with open('BOM_r2.csv') as f:
    bom = list(csv.DictReader(f))
with open('positions.csv') as f:
    pos = list(csv.DictReader(f))
assert Counter(r['Ref'] for r in pos) == Counter(pins.keys()) == Counter(
    ref for row in bom for ref in row['Designator'].split(','))
step = Path('joint_chain.step').read_text()
assert set(re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+','([JCUR]\d+)'", step)) == set(pins)
assert 'END-ISO-10303-21;' in step
print('All 13 components in BOM, positions and STEP')
# Exact EasyEDA zero-degree pad centres from astra_review_r2.log, +Y up.
with open('easyeda_pads.csv') as f:
    library = list(csv.DictReader(f))
codes = {'U1': 'C3716049', 'U2': 'C2862638', 'U3': 'C128411', 'U4': 'C347370',
         'J1': 'C160404', 'J2': 'C160404', 'R3': 'C22775', 'R5': 'C25804',
         'C1': 'C14663', 'C2': 'C14663', 'C3': 'C14663', 'C6': 'C15849', 'C7': 'C14663'}
functions = {
    'U1': 'SCL GND GND(TEST) VCC INT# SDA',
    'U2': '1CLR# 1D 1CLK 1PRE# 1Q 1Q# GND 2Q# 2Q 2PRE# 2CLK 2D 2CLR# VCC',
    'U3': 'IN1 GND IN0 Y VCC IN2',
    'U4': 'GND RESET VDD',
}


def fit(ref, code, centre):
    points = [p for p in library if p['LCSC'] == code]
    target = [complex(*pads[ref, str(i+1)]) for i in range(len(pins[ref].split()))]
    tolerance = 0.25
    if ref in functions:
        assert [p['Function'] for p in points] == functions[ref].split(), ref
    if ref == 'U2':
        tolerance = 0.30  # SOIC row centres differ by 0.294 mm per side
    if ref.startswith('J'):
        sign = -1 if ref == 'J1' else 1
        # Undo the custom 0.50 mm inset for the fit only. The library
        # origin is 1.938 mm from the signal row toward the mouth.
        target.extend(tabs[ref, n] + sign*0.50 for n in ('5', '6'))
        centre = sign * (10.925 + 1.938)
        tolerance = 0.002
    assert [p['Pad'] for p in points] == [str(i+1) for i in range(len(target))], ref
    source = [complex(float(p['X_mm']), float(p['Y_mm'])) for p in points]
    errors = [max(abs(b - centre - a * 1j**turn) for a, b in zip(source, target))
              for turn in range(4)]
    turns = [i for i, err in enumerate(errors) if err < tolerance]
    assert len(turns) == 1, (ref, code, errors)
    turn = turns[0]
    print(f'{ref} {90*turn} deg, exact {code}, {len(points)} pads, '
          f'max error {errors[turn]:.4f} mm, flipped {errors[(turn+2)%4]:.3f} mm')
    return 90*turn


placements = []
for row in pos:
    ref = row['Ref']
    item, = [r for r in bom if ref in r['Designator'].split(',')]
    assert (item['Comment'], item['Footprint']) == (row['Val'], row['Package']), ref
    assert row['Side'] == 'top'
    code = item['LCSC Part #']
    assert code == codes[ref], (ref, code)
    if ref == 'U4':
        assert (row['Val'], row['Package']) == ('MAX809R (UMW 2.63V push-pull active-low)', 'SOT-23')
    x, y = float(row['PosX']), float(row['PosY'])
    rot = fit(ref, code, complex(x, y))
    if ref.startswith('J'):
        sign = -1 if ref == 'J1' else 1
        assert (x, y, rot) == (12.925*sign, 0, 90*sign % 360)
        assert rot == float(row['Rot']) % 360
        x += sign * 0.45  # pick at the housing centre
    else:
        lands = [complex(*pads[ref, str(i+1)]) for i in range(len(pins[ref].split()))]
        lo, hi = min(v.real for v in lands), max(v.real for v in lands)
        bottom, top = min(v.imag for v in lands), max(v.imag for v in lands)
        assert abs(complex((lo+hi)/2, (bottom+top)/2) - complex(x, y)) < 0.001, ref
    if ref == 'U1':
        assert (x, y) == (0.12, 0.40)
    placements.append([ref, f'{x:.4f}mm', f'{y:.4f}mm', 'Top', rot])

files = sorted(fab.glob('joint_chain-*.g??')) + sorted(fab.glob('joint_chain-*.drl'))
assert len(files) == 11
with zipfile.ZipFile('joint_chain_gerbers_r2.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for path in files:
        z.write(path, path.name)
with zipfile.ZipFile('joint_chain_gerbers_r2.zip') as z:
    assert z.namelist() == [p.name for p in files]
    assert all(z.read(p.name) == p.read_bytes() for p in files)
print('All 11 archived layers and drills match exports.')

# A failed check must leave the previous CPL intact.
with open('CPL_r2.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    w.writerows(placements)
