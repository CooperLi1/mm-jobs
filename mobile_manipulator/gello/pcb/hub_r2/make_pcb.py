"""GELLO pair hub r2b. KiCad 9 pcbnew, KiCad 10 refill and exports via build.sh.
Board coordinates in mm from upper left, +Y down. See DESIGN.md for part gates.
"""
import csv
import json
from pathlib import Path
import pcbnew as pcb
import autoroute as maze

HERE = Path(__file__).resolve().parent
LIB = Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints')
MM = pcb.VECTOR2I_MM
board = pcb.BOARD()
board.SetCopperLayerCount(2)
nets, parts = {}, {}
outline = [(0, 0), (60, 0), (60, 45), (0, 45), (0, 0)]
holes = [(4, 4), (56, 4), (4, 41), (56, 41)]
sot = 'Package_TO_SOT_SMD'


def net(name):
    if name not in nets:
        nets[name] = pcb.NETINFO_ITEM(board, name)
        board.Add(nets[name])
    return nets[name]


def place(ref, value, lib, name, x, y, pins, rot=0, code=''):
    fp = pcb.FootprintLoad(str(LIB / (lib + '.pretty')), name)
    if not fp:
        raise ValueError(name)
    fp.SetReference(ref)
    fp.SetValue(value)
    board.Add(fp)
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(MM(x, y))
    fp.Reference().SetLayer(pcb.F_Fab)
    fp.Value().SetLayer(pcb.F_Fab)
    if isinstance(pins, str):
        pins = {str(i): n for i, n in enumerate(pins.split(), 1)}
    # Unnumbered pads are pegs, mounting holes or paste-only windows.
    assert set(pins) == {p.GetNumber() for p in fp.Pads() if p.GetNumber()}, ref
    for pad in fp.Pads():
        n = pins.get(pad.GetNumber())
        if n and n != 'NC':
            pad.SetNet(net(n))
    if pins:
        parts[ref] = (value, name, code)
    return fp


def trim_silk(fp, limit, above=False):
    for item in list(fp.GraphicalItems()):
        if item.GetLayer() == pcb.F_SilkS:
            bb = item.GetBoundingBox()
            if (bb.GetTop() < pcb.FromMM(limit) if above else bb.GetBottom() > pcb.FromMM(limit)):
                fp.Remove(item)


def resistor(num, val, x, y, pins, rot=0):
    codes = {'1k': 'C21190', '1.5k': 'C22843', '4.7k': 'C23162', '5.1k': 'C23186',
             '10k': 'C25804', '22k': 'C31850', '100k': 'C25803', '200k': 'C25811', '22R': 'C23345',
             '2.2k': 'C4190'}
    place(f'R{num}', val, 'Resistor_SMD', 'R_0603_1608Metric', x, y, pins, rot, codes[val])


def cap(num, val, x, y, rail, rot=0):
    size, code = {'100nF': ('0603_1608', 'C14663'), '1uF': ('0603_1608', 'C15849'),
                  '10uF': ('0805_2012', 'C15850'), '22uF': ('1206_3216', 'C12891')}[val]
    place(f'C{num}', val, 'Capacitor_SMD', f'C_{size}Metric', x, y, rail+' GND', rot, code)


u1 = place('U1', 'ESP32-C3-WROOM-02-N4', 'RF_Module', 'ESP32-C3-WROOM-02', 24, 7.1,
           '3V3 EN CK_L DAT_L CK_R DAT_R SDA_R BOOT GND SCL_R RXD TXD USB_N USB_P SDA_L SCL_L ENR ENL GND',
           code='C2934560')
# Preserve the solid EP, nine paste apertures and antenna rule area. Escape EP laterally.
for pad in list(u1.Pads()):
    if pad.GetAttribute() == pcb.PAD_ATTRIB_PTH:
        assert pad.GetNumber() == '19'
        u1.Remove(pad)
trim_silk(u1, 0.3, above=True)
cap(3, '10uF', 10.6, 1.35, '3V3', 180)
cap(4, '100nF', 13.2, 2.1, '3V3', -90)
resistor(5, '10k', 10.5, 4.0, '3V3 EN')
cap(5, '1uF', 11.1, 5.9, 'EN', 180)
resistor(6, '10k', 14, 16.5, '3V3 BOOT')
for i, x, signal in [(1, 20, 'EN'), (2, 30, 'BOOT')]:
    place(f'SW{i}', 'TS-1187-1526', 'Button_Switch_SMD', 'SW_SPST_TL3342',
          x, 19, signal+' GND', code='C111461')
resistor(18, '22R', 36.2, 7.1, 'USB_P LINK1P')
resistor(19, '22R', 36.2, 9.1, 'USB_N LINK1N')
place('U5', 'CH340C', 'Package_SO', 'SOIC-16_3.9x9.9mm_P1.27mm', 45.73, 19.5,
      'GND RXD TXD 3V3 LINK2P LINK2N NC NC NC NC NC NC NC NC NC 3V3', 90, 'C84681')
cap(6, '100nF', 40.5, 14.3, '3V3', 180)
cap(11, '100nF', 44.2, 24.4, '3V3', 180)


switch_pads = {}


def usb(i, x):
    v, a, b = f'VBUS{i}', f'CC{i}A', f'CC{i}B'
    dp, dn = f'D{i}P', f'D{i}N'
    # Drawing C165948, component side. Pegs are 5.79 in from edge.
    y = 45 - 5.79
    j = place(f'J{i}', 'HRO TYPE-C-31-M-12', 'Connector_USB', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12',
              x, y+2.60, {'A1':'GND', 'B12':'GND', 'A12':'GND', 'B1':'GND', 'S1':'GND',
                          'A4':v, 'A9':v, 'B4':v, 'B9':v, 'A5':a, 'B5':b,
                          'A6':dp, 'B6':dp, 'A7':dn, 'B7':dn, 'A8':'NC', 'B8':'NC'}, code='C165948')
    trim_silk(j, 44.75)
    for p in j.Pads():
        k = p.GetNumber()
        side = 1 if p.GetPosition().x > pcb.FromMM(x) else -1
        if not k:
            p.SetSize(MM(.60, .60))
            p.SetDrillSize(MM(.60, .60))
        elif k == 'S1':
            front = p.GetPosition().y > pcb.FromMM(y)
            p.SetPosition(MM(x+side*4.325, y-.50+(4.18 if front else 0)))
            p.SetSize(MM(.90, 1.70 if front else 2.00))
            p.SetDrillSize(MM(.60, 1.40 if front else 1.70))
        else:
            wide = k[1:] in ('1', '4', '9', '12')
            dx = (3.2 if k[1:] in ('1', '12') else 2.4) if wide else abs(pcb.ToMM(p.GetPosition().x)-x)
            p.SetPosition(MM(x+side*dx, y-1.07))
            p.SetSize(MM(.6 if wide else .3, 1.14))
    # ESD flow-through. CH340's P is left, native P right.
    left, right = (dn, dp) if i == 1 else (dp, dn)
    place(f'U{i+1}', 'USBLC6-2SC6', sot, 'SOT-23-6', x, 34.3,
          f'{left} GND {right} {right} {v} {left}', 90, 'C2827654')
    resistor(2*i-1, '5.1k', x-4, 34.5, a+' GND', 90)
    resistor(2*i, '5.1k', x+4, 34.5, b+' GND', 90)
    # Separate attachment control per USB host. Two bidirectional SPSTs.
    gate = f'ATTACH{i}'
    switch = place(f'U{i+7}', '74LVC2G66DP,125', 'Package_SO', 'TSSOP-8_3x3mm_P0.65mm', x, 28.7,
                   f'LINK{left[1:]} {left} {gate} GND {right} LINK{right[1:]} {gate} 3V3', code='C282354')
    # SOT505-2 reflow land, 4.40 mm overall. Keep the library's 0.65 mm pitch.
    switch.SetLibDescription('74LVC2G66DP SOT505-2, 0.85 x 0.40 mm lands on 3.55 mm row centres')
    for pad in switch.Pads():
        pin = int(pad.GetNumber())
        centre = (x + (-1.775 if pin <= 4 else 1.775), pcb.ToMM(pad.GetPosition().y))
        pad.SetSize(MM(.85, .40))
        pad.SetPosition(MM(*centre))
        switch_pads[i, pin] = centre
    cap(11+i, '100nF', x+4.1, 27.6, '3V3', -90)
    resistor(19+i*2, '1k', x-4.5, 30.5, v+' '+gate, 90)
    resistor(20+i*2, '1.5k', x-4.5, 26.8, gate+' GND', 90)


usb(1, 35)
usb(2, 47)
for i, y in [(1, 37.7), (2, 42.4)]:
    place(f'D{i}', 'B5819W', 'Diode_SMD', 'D_SOD-123', 26, y, f'VIN VBUS{i}', code='C8598')
place('F1', '1206L075/13.2WR', 'Fuse', 'Fuse_1206_3216Metric', 21.1, 38.5, 'VIN V5', 180, 'C207036')
place('U4', 'TLV62569DBVR', sot, 'SOT-23-5', 17, 32, 'V5 GND SW V5 FB', code='C141836')
place('L1', 'SWPA4018S2R2MT 2.2uH', 'Inductor_SMD', 'L_Sunlord_SWPA4018S', 12.1, 33, '3V3 SW', code='C50543')
cap(1, '10uF', 21.1, 33, 'V5')
cap(2, '22uF', 12.4, 29, '3V3')
resistor(25, '100k', 16.5, 28.8, '3V3 FB')
resistor(26, '22k', 20.1, 28.8, 'FB GND')
resistor(12, '1k', 10, 41, '3V3 LED_A')
place('D3', 'KT-0603G', 'LED_SMD', 'LED_0603_1608Metric', 14, 41, 'GND LED_A', 180, 'C12624')

for i, side in enumerate('LR'):
    rail, en, ilim = 'ARM_'+side, 'EN'+side, 'ILIM_'+side
    x, rot = (3.4, -90) if i == 0 else (56.6, 90)
    for j, y, supply, sda, scl in [(3+i, 12, rail, 'DAT_', 'CK_'),
                                    (5+i, 28, '3V3', 'SDA_', 'SCL_')]:
        place(f'J{j}', 'SM04B-SRSS-TB(LF)(SN)', 'Connector_JST', 'JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal',
              x, y, {'1':'GND', '2':supply, '3':sda+side, '4':scl+side, 'MP':'GND'}, rot, 'C160404')
    # TI DRV0006A land centres/paste. Keep the EP free of drilled holes.
    ux, uy = (10.8, 11) if i == 0 else (48, 8.8)
    u = place(f'U{6+i}', 'TPS2553DRVR-1', 'Package_DFN_QFN', 'DFN-6-1EP_2x2mm_P0.65mm_EP1x1.6mm',
              ux, uy, f'{rail} {ilim} NC {en} GND 3V3 GND', code='C411878')
    for p in u.Pads():
        if p.GetNumber() == '7':
            continue
        px, py = pcb.ToMM(p.GetPosition().x)-ux, pcb.ToMM(p.GetPosition().y)-uy
        if not p.GetNumber():
            p.SetSize(MM(1, .7))
            p.SetPosition(MM(ux, uy+(.45 if py > 0 else -.45)))
        else:
            p.SetSize(MM(.45, .30))
            p.SetPosition(MM(ux+(.975 if px > 0 else -.975), uy+py))
    if i:
        u.SetOrientationDegrees(180)
    sign = -1 if i else 1
    cap(7+i, '100nF', ux+2.55*sign, uy-1.1*sign, '3V3', 90*sign)
    cap(9+i, '1uF', ux-2.55*sign, uy-1.1*sign, rail, 90*sign)
    resistor(7+i, '10k', ux+2.55*sign, uy+2.3*sign, en+' GND', -90*sign)
    resistor(27+i, '200k', ux-2.55*sign, uy+2.3*sign, ilim+' GND', -90*sign)
    # Discharge the switched rail at OUT when the TPS2553-1 is off.
    resistor(29+i, '1k', ux+0.1*i, uy-2.4*sign, rail+' GND', 180*i)
    # LTC4311 SC6 top view, p. 2: VCC, GND, ENABLE, BUS2, GND, BUS1.
    ax, ay = (3.1, 17.9) if not i else (47.1, 13.6)
    place(f'U{10+i}', 'LTC4311CSC6#TRPBF', sot, 'SOT-363_SC-70-6', ax, ay,
          f'{rail} GND {rail} DAT_{side} GND CK_{side}', 180*(1-i), 'C580856')
    cap(14+i, '100nF', ax+2.55*sign, ay, rail, 90*sign)
    for k, signal in enumerate(('CK_', 'DAT_')):
        resistor(13+i*2+k, '2.2k', 8.3 if not i else 51, 16.6+1.9*k if not i else 13+1.9*k,
                 signal+side+' '+rail, 180*i)
    resistor(9+2*i, '4.7k', 8.3 if not i else 55.5, 23.1 if not i else 19.2,
             'SCL_'+side+' 3V3', 180*i)
    resistor(10+10*i, '4.7k', 8.3 if not i else 55.5, 25 if not i else 21.1,
             'SDA_'+side+' 3V3', 180*i)

for i, (x, y) in enumerate(holes, 1):
    place(f'H{i}', 'M3', 'MountingHole', 'MountingHole_3.2mm_M3', x, y, {})
for a, b in zip(outline, outline[1:]):
    s = pcb.PCB_SHAPE(board)
    s.SetShape(pcb.SHAPE_T_SEGMENT)
    s.SetStart(MM(*a))
    s.SetEnd(MM(*b))
    s.SetLayer(pcb.Edge_Cuts)
    s.SetWidth(pcb.FromMM(.1))
    board.Add(s)
for layer in maze.LAYERS:
    z = pcb.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net('GND'))
    o = z.Outline()
    o.NewOutline()
    for x, y in outline[:-1]:
        o.Append(MM(x, y))
    z.SetLocalClearance(pcb.FromMM(.2))
    z.SetMinThickness(pcb.FromMM(.2))
    z.SetIslandRemovalMode(pcb.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetPadConnection(pcb.ZONE_CONNECTION_FULL)
    board.Add(z)


def label(msg, x, y, size=.85, back=False):
    t = pcb.PCB_TEXT(board)
    t.SetLayer(pcb.B_SilkS if back else pcb.F_SilkS)
    t.SetMirrored(back)
    t.SetText(msg)
    t.SetPosition(MM(x, y))
    t.SetTextSize(MM(size, size))
    t.SetTextThickness(pcb.FromMM(.14))
    board.Add(t)


for x, side in [(3.9, 'L'), (56.1, 'R')]:
    label(side+' ARM', x, 20.7 if side == 'L' else 17.2)
    label(side+' NUNCHUK', 5 if side == 'L' else 55, 32.45)
label('RESET', 20, 23)
label('BOOT', 30, 23)
label('NATIVE', 35, 31.5)
label('UART', 47, 31.5)
label('GELLO  /  HUB r2b', 11.7, 37.6, .85)
label('GELLO    /    HUB   r2b', 30, 17, 2, True)
label('QWIIC     1 GND     2 3V3     3 SDA     4 SCL', 30, 22, 1, True)
label('ARM POWER SWITCHED     /     CONNECT UNPOWERED', 30, 26, .9, True)
label('UART', 47, 34, 1, True)
label('NATIVE', 35, 34, 1, True)


def save():
    pro = HERE / 'hub_r2.kicad_pro'
    config = json.loads(pro.read_text())
    config['board']['design_settings']['rules'].update(
        min_clearance=.20, min_track_width=.20, min_hole_clearance=.20, min_copper_edge_clearance=.50)
    path = HERE / 'hub_r2.kicad_pcb'
    board.Save(str(path))
    pro.write_text(json.dumps(config, indent=2) + '\n')
    # KiCad 9 Models() can return copies, so edit and verify the serialized paths.
    # Use KiCad 10 SH, aligned at the Fab mouth, and the GCT proxy only for 3D.
    saved = path.read_text().replace('KICAD9_3DMODEL_DIR}/Connector_', 'KICAD10_3DMODEL_DIR}/Connector_')
    saved = saved.replace('HRO_TYPE-C-31-M-12.step', 'GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step')
    suffix = 'SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal.step"\n\t\t\t(offset\n\t\t\t\t'
    assert saved.count(suffix) == 4
    saved = saved.replace(suffix + '(xyz 0 0 0)', suffix + '(xyz 0 -0.1 0)')
    path.write_text(saved)
    assert saved.count('GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step') == 2
    assert saved.count(suffix + '(xyz 0 -0.1 0)') == 4
    with (HERE / 'BOM_jlc.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
        for part in dict.fromkeys(parts.values()):
            refs = sorted((k for k, v in parts.items() if v == part), key=lambda r: int(r.lstrip('RCLDJSUFW')))
            w.writerow([part[0], ','.join(refs), *part[1:]])



def wire(name, width, *points, layer=pcb.F_Cu):
    for a, b in zip(points, points[1:]):
        t = pcb.PCB_TRACK(board)
        t.SetStart(MM(*a))
        t.SetEnd(MM(*b))
        t.SetWidth(pcb.FromMM(width))
        t.SetLayer(layer)
        t.SetNet(nets[name])
        board.Add(t)


def vias(name, *points):
    maze.add_copper(board, nets[name], [], points)


# Pre-route USB on F.Cu. Bridge opposite-face contacts on opposite ends of the row.
for i, x in [(1, 35), (2, 47)]:
    v = f'VBUS{i}'
    dp, dn = f'D{i}P', f'D{i}N'
    sign = 1 if i == 1 else -1
    if i == 1:
        wire(dp, .2, (x-.25, 38.14), (x-.25, 38.8), (x+.05, 39.1),
             (x+.45, 39.1), (x+.75, 38.8), (x+.75, 38.14))
        wire(dn, .2, (x+.25, 38.14), (x+.25, 37.45), (x-.05, 37.15),
             (x-.45, 37.15), (x-.75, 37.45), (x-.75, 38.14))
    else:
        # Put the reversible-plug crossover behind the row. Keep the
        # complete A-side launch and both runs to the ICs on top.
        wire(dp, .2, (x-.25, 38.14), (x-.25, 38.9), (x-.40, 39.05), (x-.40, 39.55), (x+.05, 40),
             (x+.55, 40), (x+.95, 39.6), (x+.95, 39), (x+.75, 38.8), (x+.75, 38.14))
        wire(dn, .2, (x-.75, 38.14), (x-.75, 38.8), (x-1.16, 39.21), (x-1.16, 39.3))
        wire(dn, .2, (x+.25, 38.14), (x+.25, 39.25))
        vias(dn, (x-1.16, 39.3), (x+.25, 39.25))
        wire(dn, .2, (x-1.16, 39.3), (x-1.11, 39.25), (x+.25, 39.25), layer=pcb.B_Cu)
    # J2 has to launch P toward the left and N toward the right.
    for n, d in [(dp, sign), (dn, -sign)]:
        sx = x+d*(.75 if i == 1 else .25)
        launch = 37.05 if i == 1 else 37.3
        wire(n, .2, (sx, 38.14), (sx, launch), (x+d*.95, launch-abs(sx-x-d*.95)),
             (x+d*.95, 35.4375), (x+d*.95, 33.1625),
             (x+d*.95, 32), (x+d*.32, 31.37), (x+d*.32, 30.4))
    wire(f'D{i}'+('N' if i == 1 else 'P'), .2, (x-.32, 30.4), (x-.32, 28.95),
         (x-.895, 28.375), switch_pads[i, 2])
    wire(f'D{i}'+('P' if i == 1 else 'N'), .2, (x+.32, 30.4), (x+.32, 30.155),
         (x+.8, 29.675), switch_pads[i, 5])
    for d, offset, side in [(-1, 1.25, 'A'), (1, 1.75, 'B')]:
        wire(f'CC{i}'+side, .2, (x+d*offset, 38.14), (x+d*offset, 37.37),
             (x+d*(offset+1.07), 36.30), (x+d*3.025, 36.30), (x+d*4, 35.325))
        wire(v, .25, (x+d*2.4, 38.14), (x+d*2.4, 38.76), (x+d*1.9, 39.26), (x+d*1.9, 40.6))
    wire(v, .6, (x-1.9, 40.6), (x+1.9, 40.6))
    vias(v, (x, 34.24), (x-1.9, 40.3))
    wire(v, .25, (x, 33.16), (x, 34.24))
    wire(v, .25, (x, 34.24), (x-1.9, 36.2), (x-1.9, 40.3), layer=pcb.B_Cu)
    vias('GND', (x, 36.55))
    wire('GND', .3, (x, 35.44), (x, 36.55))

wire('USB_P', .25, (32.75, 7.1), (35.375, 7.1))
wire('USB_N', .25, (32.75, 8.6), (34.2, 8.6), (34.7, 9.1), (35.375, 9.1))
wire('LINK1P', .25, (37.025, 7.1), (38.3, 7.1), (39.8, 8.6), (39.8, 10.5),
     (35.35, 14.95), (35.35, 25), (35.9, 25.55), (35.9, 28.7), (36.225, 29.025), switch_pads[1, 6])
wire('LINK1N', .25, (37.025, 9.1), (38.5, 9.1), (39, 9.6), (39, 10.25),
     (34.65, 14.6), (34.65, 25), (33.95, 25.7), (33.95, 27.3), (33.525, 27.725), switch_pads[1, 1])
wire('LINK2P', .25, (46.365, 21.975), (46.365, 25), (45.8, 25.565),
     (45.8, 27.15), switch_pads[2, 1])
wire('LINK2N', .25, (47.635, 21.975), (47.635, 25), (47.9, 25.265),
     (47.9, 28.7), (48.225, 29.025), switch_pads[2, 6])

# Wide OR/fuse and buck paths, small switching loop, Kelvin pick-up at C2.
wire('VBUS1', .6, (33.1, 40.6), (30.55, 40.6), (27.65, 37.7))
wire('VBUS2', .6, (45.1, 40.3), (44.2, 41.2), (30.15, 41.2), (28.95, 42.4), layer=pcb.B_Cu)
vias('VBUS2', (28.95, 42.4))
wire('VBUS2', .6, (28.95, 42.4), (27.65, 42.4))
wire('VIN', .8, (24.35, 37.7), (24.35, 42.4))
wire('VIN', .8, (24.35, 38.5), (22.5, 38.5))
wire('V5', .75, (19.7, 38.5), (19.7, 33.45), (20.15, 33))
wire('V5', .55, (20.15, 33), (18.1375, 33))
wire('V5', .25, (18.1375, 33), (17.4, 33), (17, 32.6), (17, 31.45), (16.6, 31.05), (15.86, 31.05))
wire('SW', .55, (15.86, 32.95), (13.6, 32.95))
wire('3V3', .75, (10.6, 33), (10.6, 29))
wire('FB', .2, (17.325, 28.8), (19.275, 28.8))
wire('FB', .2, (18.1375, 28.8), (18.1375, 31.05))
wire('3V3', .22, (15.675, 28.8), (15.675, 28), (14.975, 27.3), (12.625, 27.3), (10.925, 29))
wire('3V3', .55, (15.25, 1.1), (13.45, 1.1), (13.2, 1.35), (11.55, 1.35))
for x in (10.6, 11.45):
    vias('3V3', (x, 27.55), (x+.65, 2.55))
    wire('3V3', .45, (x, 27.55), (x, 29))
    wire('3V3', .45, (x+.65, 2.55), (x+.65, 1.35))
wire('3V3', .8, (10.6, 27.55), (11.45, 27.55), (12.65, 26.35),
     (12.65, 3.1), (12.1, 2.55), (11.25, 2.55), layer=pcb.B_Cu)

vias('GND', (14.7, 32), (22, 31.55), (13.875, 30.5), (25, 5.1), (25, 9.5), (23, 7.3), (27, 7.3))
wire('GND', .45, (14.7, 32), (15.86, 32))
wire('GND', .5, (22, 31.55), (22, 33))
wire('GND', .5, (13.875, 30.5), (13.875, 29))
# Short U6 bypass connection, tapping the module's back-layer supply.
wire('3V3', .28, (11.775, 10.35), (12.425, 10.35), (12.75, 10.675), (13.35, 10.675))
vias('3V3', (12.425, 10.35))
vias('GND', (53.2, 13.4))
# Reserve local returns before routing the bus escapes around U10/U11.
for x, y in [(3.1, 17.9), (47.1, 13.6)]:
    wire('GND', .2, (x-.95, y), (x+.95, y))
    vias('GND', (x, y))
vias('GND', (5.65, 16.15), (43.55, 14.375), (38.7, 14.3))
router = maze.Router(board, outline, [(x, y, 3.35) for x, y in holes], 0, 0, 60, 45)
result = {}
for name in ('ATTACH1', 'ATTACH2', 'VBUS1', 'VBUS2',
             'ILIM_L', 'ILIM_R', 'ARM_L', 'ARM_R', 'ENL', 'ENR', 'CK_R', 'DAT_R', 'SDA_R', 'BOOT',
             'RXD', 'TXD', 'SCL_R', 'EN', 'SCL_L', 'SDA_L', 'CK_L', 'DAT_L',
             'LED_A', '3V3'):
    pads = [p for p in router.pads if p.GetNetname() == name]
    # Manually connected groups need only one representative each.
    if name.startswith('VBUS'):
        pads = [p for p in pads if p.GetParentFootprint().GetReference()[0] in 'RU']
    if name == '3V3':
        pads = [p for p in pads if p.GetParentFootprint().GetReference() not in ('C3', 'U1', 'L1', 'R25')]
    r = router.route_net(nets[name].GetNetCode(), pads)
    if r is None:
        raise RuntimeError(f'Cannot route {name}')
    maze.add_copper(board, nets[name], *r)
    result[name] = dict(segments=len(maze.simplify(r[0])), vias=len(r[1]))
    print(name, result[name])

# Bond both pours outside the land, including the area surrounding U1.19.
ground = nets['GND'].GetNetCode()
for x in range(2, 60, 4):
    for y in range(2, 45, 4):
        if router.via_ok(*router.cell(x, y), ground):
            router.stamp_via(x, y, ground)
            vias('GND', (x, y))
save()
(HERE / 'route_result.json').write_text(json.dumps(result, indent=2)+'\n')
