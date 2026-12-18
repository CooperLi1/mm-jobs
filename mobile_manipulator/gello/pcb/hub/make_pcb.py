"""GELLO leader HUB board r0 (one per pair). Run with KiCad 9's python (toolchain notes: ../joint_sensor/make_pcb.py):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 make_pcb.py
then kicad-cli pcb drc --refill-zones --save-board, export step / renders (build.sh).

WHAT IT DOES (SCOPE_GELLO_LEADER 13-14, 18.3; user: phone AND computer, "connect to a ton of devices", trivial assembly):
- ESP32-C3-WROOM-02 module (pre-certified PCB antenna; the antenna overhangs the top edge). Its BLE reaches a phone / PC with no cable.
- USB-C #1 (J1) = the C3's own USB (Serial/JTAG CDC): power + data, flashing.
- USB-C #2 (J2) = a CH340C USB-UART on the C3's UART0. So two hosts can be wired at once (phone + PC), or either one alone.
  Both USB-C ports have 5.1 k Rd on CC1 / CC2 (a phone sees a sink and turns on VBUS) and a USBLC6-2SC6 on D+ / D-.
  Their VBUS lines are OR-ed by 2 Schottkys, then a 500 mA polyfuse, then an AMS1117-3.3.
- Joint sensors: dumb TLE5012B boards on one 12-way ribbon per arm (2x6 IDC: 1 CLK 2 GND 3 DATA 4 3V3 5..12 CS1..CS8, the same
  pinout as pcb/joint_sensor). SSC: CLK and DATA are shared by both arms. Chip selects come from one 74HC138 per arm, which shares
  A0..A2. Each arm's decoder is enabled by its own E2 pin (ENL / ENR), pulled LOW at boot so every CS is high (deselected).
- Wii Nunchuk clones (I2C 0x52, both at the same address): NO mux (TCA9548A dropped, -$1). Both share SCL, and each has its own
  SDA. A device only sees START when its own SDA falls while SCL is high, so traffic on one SDA never addresses the other.
  4.7 k pull-ups. Each Nunchuk plugs into an "Nunchucky"-type adapter (~$1-2); a 4-pin Dupont F-F jumper goes to J5 / J6
  (1 GND, 2 3V3, 3 SDA, 4 SCL, labelled - + d c like the adapters). No crimping or soldering for the builder.
- RESET (EN) and BOOT (IO9) buttons, power LED, 4 x M3 holes. 2 layers, routed by ../handle/autoroute.py (grid A*).

ESP32-C3-WROOM-02 pins (KiCad RF_Module symbol): 1 3V3, 2 EN, 3 IO4, 4 IO5, 5 IO6, 6 IO7, 7 IO8, 8 IO9, 9 GND, 10 IO10, 11 IO20/RXD,
12 IO21/TXD, 13 IO18 (USB D-), 14 IO19 (USB D+), 15 IO3, 16 IO2, 17 IO1, 18 IO0, 19 GND (pad).
Use: IO4 CLK, IO5 DATA, IO6 / IO7 / IO10 A0 / A1 / A2, IO0 ENL, IO1 ENR, IO2 SCL, IO3 SDA_L, IO8 SDA_R, IO9 BOOT, IO18 / 19 USB,
IO20 / 21 UART0 to the CH340C. The strapping pins IO2 and IO8 must be high at boot; their I2C pull-ups do that. IO9 has the BOOT button.
CH340C (SOIC-16, internal clock) runs at 3.3 V (VCC = V3 = 3V3), so its TXD / RXD swing 3.3 V into the C3.
74HC138: 1 A0 2 A1 3 A2 4 /E0 5 /E1 6 E2 7 /Y7 8 GND 9 /Y6 10 /Y5 11 /Y4 12 /Y3 13 /Y2 14 /Y1 15 /Y0 16 VCC. /Yk -> CS(k+1).
POWER BUDGET: 14 x TLE5012B ~14 mA (datasheet typ) = ~200 mA, C3 BLE peak ~350 mA, CH340C ~12 mA -> up to ~550 mA from one port.
That is fine on a PC, but more than some phones' OTG budget. With a phone, also plug a charger or power bank into the other
port (the OR-ing diodes allow it), or read the sensors in turns (SCOPE note)."""
import os, sys, json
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
def place(lib, name, ref, val, x, y, rot=0, padnets=None, default=None):
    fp = pcbnew.FootprintLoad(FP + lib + '.pretty', name)
    assert fp is not None, name
    fp.SetReference(ref); fp.SetValue(val); b.Add(fp)
    fp.SetOrientationDegrees(rot); fp.SetPosition(MM(x, y))
    fp.Reference().SetLayer(pcbnew.F_Fab); fp.Value().SetLayer(pcbnew.F_Fab)
    for p in fp.Pads():
        k = p.GetNumber()
        nn = (padnets or {}).get(k, default if k else None)
        if nn: p.SetNet(net(nn))
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and pcbnew.ToMM(p.GetDrillSize().x) < 0.3:     # module thermal vias 0.2 -> 0.3 (JLC std)
            p.SetDrillSize(MM(0.3, 0.3)); p.SetSize(MM(max(0.5, pcbnew.ToMM(p.GetSize().x)), max(0.5, pcbnew.ToMM(p.GetSize().y))))
    return fp
R0402 = ('Resistor_SMD', 'R_0603_1608Metric'); C0603 = ('Capacitor_SMD', 'C_0603_1608Metric'); C0805 = ('Capacitor_SMD', 'C_0805_2012Metric')
def R(ref, val, x, y, n1, n2, rot=0): return place(*R0402, ref, val, x, y, rot, {'1': n1, '2': n2})
def C(ref, val, x, y, n1, n2, rot=0, big=False): return place(*(C0805 if big else C0603), ref, val, x, y, rot, {'1': n1, '2': n2})

# ------------------------------------------------------------------ board: x 0..80, y 8..64 (KiCad y down); the antenna overhangs y < 8
X0, Y0, X1, Y1 = 0.0, 8.0, 80.0, 64.0
U1 = place('RF_Module', 'ESP32-C3-WROOM-02', 'U1', 'ESP32-C3-WROOM-02-N4', 40.0, 15.2, 0,
           {'1': '3V3', '2': 'EN', '3': 'CLK', '4': 'DATA', '5': 'A0', '6': 'A1', '7': 'SDA_R', '8': 'BOOT', '9': 'GND',
            '10': 'A2', '11': 'RXD', '12': 'TXD', '13': 'D1N', '14': 'D1P', '15': 'SDA_L', '16': 'SCL', '17': 'ENR', '18': 'ENL',
            '19': 'GND'}, default='GND')
# USB-C x2 on the bottom edge (openings face +y), ESD next to each
def usbc(ref, x, vb, cca, ccb, dp, dn):
    return place('Connector_USB', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12', ref, 'USB-C 16P (HRO TYPE-C-31-M-12)', x, Y1 - 4.2, 0,
                 {'A4': vb, 'A9': vb, 'B4': vb, 'B9': vb, 'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'S1': 'GND',
                  'A5': cca, 'B5': ccb, 'A6': dp, 'B6': dp, 'A7': dn, 'B7': dn})
J1 = usbc('J1', 22.05, 'VBUS1', 'CC1A', 'CC1B', 'D1P', 'D1N')
J2 = usbc('J2', 58.05, 'VBUS2', 'CC2A', 'CC2B', 'D2P', 'D2N')
U2 = place('Package_TO_SOT_SMD', 'SOT-23-6', 'U2', 'USBLC6-2SC6', 22.0, 50.5, 90, {'1': 'D1P', '6': 'D1P', '3': 'D1N', '4': 'D1N', '5': 'VBUS1', '2': 'GND'})
U3 = place('Package_TO_SOT_SMD', 'SOT-23-6', 'U3', 'USBLC6-2SC6', 58.0, 50.5, 90, {'1': 'D2P', '6': 'D2P', '3': 'D2N', '4': 'D2N', '5': 'VBUS2', '2': 'GND'})
R(('R1'), '5.1k', 15.5, 53.0, 'CC1A', 'GND', 90); R('R2', '5.1k', 28.5, 53.0, 'CC1B', 'GND', 90)
R('R3', '5.1k', 51.5, 53.0, 'CC2A', 'GND', 90); R('R4', '5.1k', 64.5, 53.0, 'CC2B', 'GND', 90)
# power: OR diodes -> fuse -> AMS1117 (centre bottom)
place('Diode_SMD', 'D_SOD-123', 'D1', 'B5819W', 35.0, 58.5, 0, {'1': 'VIN', '2': 'VBUS1'})
place('Diode_SMD', 'D_SOD-123', 'D2', 'B5819W', 45.0, 58.5, 180, {'1': 'VIN', '2': 'VBUS2'})
place('Fuse', 'Fuse_1206_3216Metric', 'F1', '500mA PTC', 40.0, 54.5, 0, {'1': 'VIN', '2': 'V5'})
U4 = place('Package_TO_SOT_SMD', 'SOT-223-3_TabPin2', 'U4', 'AMS1117-3.3', 40.0, 46.0, 90, {'1': 'GND', '2': '3V3', '3': 'V5'})
C('C1', '10uF', 34.0, 49.5, 'V5', 'GND', 90, big=True)
C('C2', '22uF', 46.0, 49.5, '3V3', 'GND', 90, big=True)
C('C3', '10uF', 32.5, 25.0, '3V3', 'GND', 90, big=True)       # at the module's 3V3 pin
C('C4', '100nF', 30.0, 25.0, '3V3', 'GND', 90)
# EN RC + RESET, BOOT
R('R5', '10k', 23.0, 10.5, '3V3', 'EN', 90); C('C5', '1uF', 23.0, 14.0, 'EN', 'GND', 90)
place('Button_Switch_SMD', 'SW_SPST_TL3342', 'SW1', 'RESET', 34.0, 33.5, 0, {'1': 'EN', '2': 'GND'})
place('Button_Switch_SMD', 'SW_SPST_TL3342', 'SW2', 'BOOT', 46.0, 33.5, 0, {'1': 'BOOT', '2': 'GND'})
R('R6', '10k', 52.0, 26.0, '3V3', 'BOOT', 90)
# CH340C (UART bridge for J2)
U5 = place('Package_SO', 'SOIC-16_3.9x9.9mm_P1.27mm', 'U5', 'CH340C', 50.0, 42.5, 0,
           {'1': 'GND', '2': 'RXD', '3': 'TXD', '4': '3V3', '5': 'D2P', '6': 'D2N', '16': '3V3'})
C('C6', '100nF', 55.5, 40.0, '3V3', 'GND', 90)
# 74HC138 per arm + IDC ribbons at the left / right edges
CSL = {'15': 'CSL1', '14': 'CSL2', '13': 'CSL3', '12': 'CSL4', '11': 'CSL5', '10': 'CSL6', '9': 'CSL7', '7': 'CSL8'}
CSR = {k: v.replace('CSL', 'CSR') for k, v in CSL.items()}
def dec(ref, x, y, en, cs):
    pn = {'1': 'A0', '2': 'A1', '3': 'A2', '4': 'GND', '5': 'GND', '6': en, '8': 'GND', '16': '3V3'}; pn.update(cs)
    return place('Package_SO', 'SOIC-16_3.9x9.9mm_P1.27mm', ref, '74HC138', x, y, 0, pn)
U6 = dec('U6', 17.0, 37.0, 'ENL', CSL); U7 = dec('U7', 63.0, 31.0, 'ENR', CSR)
C('C7', '100nF', 17.0, 29.5, '3V3', 'GND', 0); C('C8', '100nF', 63.0, 23.8, '3V3', 'GND', 0)
R('R7', '10k', 22.0, 30.0, 'ENL', 'GND', 90); R('R8', '10k', 67.5, 23.8, 'ENR', 'GND', 0)
def idc(ref, x, y, cs):
    pn = {'1': 'CLK', '2': 'GND', '3': 'DATA', '4': '3V3'}
    for i in range(8): pn[str(5 + i)] = cs + str(i + 1)
    return place('Connector_IDC', 'IDC-Header_2x06_P2.54mm_Vertical', ref, 'IDC 2x6 box header (arm %s)' % ('L' if 'L' in cs else 'R'), x, y, 0, pn)
J3 = idc('J3', 4.8, 21.5, 'CSL'); J4 = idc('J4', 73.0, 21.5, 'CSR')
# Nunchuk ports (4-pin 2.54 header: GND 3V3 SDA SCL) + I2C pull-ups
place('Connector_PinHeader_2.54mm', 'PinHeader_1x04_P2.54mm_Vertical', 'J5', 'NUNCHUK L', 4.5, 43.0, 0, {'1': 'GND', '2': '3V3', '3': 'SDA_L', '4': 'SCL'})
place('Connector_PinHeader_2.54mm', 'PinHeader_1x04_P2.54mm_Vertical', 'J6', 'NUNCHUK R', 75.5, 43.0, 0, {'1': 'GND', '2': '3V3', '3': 'SDA_R', '4': 'SCL'})
R('R9', '4.7k', 55.0, 26.0, '3V3', 'SCL', 90); R('R10', '4.7k', 23.0, 18.5, '3V3', 'SDA_L', 90); R('R11', '4.7k', 58.0, 26.0, '3V3', 'SDA_R', 90)
# power LED
R('R12', '1k', 66.0, 58.0, '3V3', 'LED_A', 0)
place('LED_SMD', 'LED_0603_1608Metric', 'D3', 'LED green', 70.0, 58.0, 0, {'1': 'GND', '2': 'LED_A'})
HOLES = [(4.0, 60.0), (76.0, 60.0), (4.5, 12.0), (75.5, 12.0)]
for i, (x, y) in enumerate(HOLES):
    place('MountingHole', 'MountingHole_3.2mm_M3', 'H%d' % (i + 1), 'M3', x, y)

# ------------------------------------------------------------------ outline (antenna notch: no board under the antenna), zones, text
OUTLINE = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)]
def edge(pts):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(MM(x0, y0)); s.SetEnd(MM(x1, y1))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1)); b.Add(s)
edge(OUTLINE)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net('GND'))
    o = z.Outline(); o.NewOutline()
    for x, y in [(X0 + 0.3, Y0 + 0.3), (X1 - 0.3, Y0 + 0.3), (X1 - 0.3, Y1 - 0.3), (X0 + 0.3, Y1 - 0.3)]:
        o.Append(MM(x, y))
    z.SetLocalClearance(pcbnew.FromMM(0.25)); z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)          # no floating copper
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); b.Add(z)
def text(s, x, y, layer=pcbnew.F_SilkS, h=1.0):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(MM(x, y)); t.SetLayer(layer)
    t.SetTextSize(MM(h, h)); t.SetTextThickness(pcbnew.FromMM(0.15))
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t)
text('GELLO HUB r0', 40.0, 40.5, h=1.2)
text('ARM L', 13.0, 18.0); text('ARM R', 67.0, 18.0); text('- + d c', 8.5, 46.0, h=0.8); text('- + d c', 71.5, 46.0, h=0.8)
text('USB (C3)', 22.0, 46.0, h=0.8); text('USB (CH340)', 58.0, 46.0, h=0.8); text('RST', 34.0, 30.0, h=0.8); text('BOOT', 46.0, 30.0, h=0.8)
text('NUNCHUK L', 10.0, 52.5, h=0.8); text('NUNCHUK R', 70.0, 52.5, h=0.8)

if os.environ.get('PLACE_ONLY') == '1':
    for fp in b.GetFootprints():
        print(fp.GetReference(), [(p.GetNumber(), round(pcbnew.ToMM(p.GetPosition().x), 2), round(pcbnew.ToMM(p.GetPosition().y), 2), p.GetNetname()) for p in fp.Pads()][:6])
else:
    sys.path.insert(0, os.path.join(HERE, '..', 'handle'))
    import autoroute
    autoroute.MARG = 0.0          # the USB-C pads are at 0.5 pitch: 0.35 pad-to-track-centre = 0.125 + 0.2 + 0.025; KiCad DRC is the real check
    ORDER = ['D1P', 'D1N', 'D2P', 'D2N', 'CC1A', 'CC1B', 'CC2A', 'CC2B', 'VBUS1', 'VBUS2'] + ['CSL%d' % i for i in range(8, 0, -1)] + \
            ['CSR%d' % i for i in range(8, 0, -1)] + ['VIN', 'V5', '3V3', 'EN', 'BOOT', 'RXD', 'TXD', 'CLK', 'DATA', 'A0', 'A1', 'A2', 'ENL', 'ENR'] + \
            ['SCL', 'SDA_L', 'SDA_R', 'LED_A', 'GND']
    RES = autoroute.route_board(b, OUTLINE, [(x, y, 3.4) for (x, y) in HOLES], (X0, Y0, X1, Y1), ORDER, gnd='GND', stitch_all=True, grid=3.0, prestitch=('U6:4', 'U6:5', 'U7:4', 'U7:5'))
    # drop GND stitch vias under the WROOM module (tented, touch no pour there) and any exact duplicate via
    u1 = b.FindFootprintByReference('U1').GetBoundingBox(False)
    seen = set(); nrm = 0
    for t in list(b.GetTracks()):
        if t.GetClass() != 'PCB_VIA': continue
        k = (t.GetPosition().x, t.GetPosition().y)
        if k in seen or (t.GetNetname() == 'GND' and u1.Contains(t.GetPosition()) and not any(
                tr.GetClass() != 'PCB_VIA' and (tr.GetStart() == t.GetPosition() or tr.GetEnd() == t.GetPosition()) for tr in b.GetTracks())):
            b.Remove(t); nrm += 1; continue
        seen.add(k)
    # loose GND stitch vias (no track) closer than 1.0 mm to another via: drop (hole-to-hole)
    vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
    ends = set()
    for tr in b.GetTracks():
        if tr.GetClass() != 'PCB_VIA': ends.add((tr.GetStart().x, tr.GetStart().y)); ends.add((tr.GetEnd().x, tr.GetEnd().y))
    gone = set()
    for v in vias:
        k = (v.GetPosition().x, v.GetPosition().y)
        if v.GetNetname() != 'GND' or k in ends: continue
        pth = [q.GetPosition() for q in b.GetPads() if q.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
        if any((q - v.GetPosition()).EuclideanNorm() < pcbnew.FromMM(1.6) for q in pth):
            b.Remove(v); gone.add(id(v)); nrm += 1; continue
        for w in vias:
            if w is v or id(w) in gone: continue
            if (w.GetPosition() - v.GetPosition()).EuclideanNorm() < pcbnew.FromMM(1.0):
                b.Remove(v); gone.add(id(v)); nrm += 1; break
    # solid (not thermal) pour joints on the small GND SMD pads of the USB-C, ESD and 74HC138 parts (1-spoke starved thermals)
    for ref in ('J1', 'J2', 'U2', 'U3', 'U6', 'U7'):
        for q in b.FindFootprintByReference(ref).Pads():
            if q.GetNetname() == 'GND': q.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    RES['vias_removed'] = nrm
    json.dump(RES, open(os.path.join(HERE, 'route_result.json'), 'w'), indent=1)
    print('FAILED nets:', [k for k, v in RES.items() if v == 'FAILED'])
out = os.path.join(HERE, 'hub.kicad_pcb'); b.Save(out)
txt = open(out).read().replace('(size 0.000002)', '(size 0.6)')
open(out, 'w').write(txt)
print('saved', out)
