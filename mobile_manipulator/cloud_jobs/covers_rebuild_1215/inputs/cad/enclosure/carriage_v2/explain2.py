"""Mounting explainer: exploded render with numbered parts + a table of locating features (X / Y / Z) and screws (into which tapped part),
plus load checks (out/loads2.json). -> renders/mounting_explainer.png"""
import os, sys, json, math, importlib.util
import numpy as np, vtk
import g2 as G, scene2 as SC
OUT = os.path.join(G.HERE, 'renders')
sys.path.insert(0, os.path.join(G.ENC, 'a_soft_pebble'))
import viz
S = SC.sleeve('B')
C = dict(tpu=(0.95, 0.935, 0.905), sheet=(0.80, 0.86, 0.95), pod=(0.93, 0.90, 0.84), alu=(0.70, 0.72, 0.75))

# ---------------------------------------------------------------- table (what holds each part)
ROWS = [
 ('SB', 'SBL/R sleeve bracket + spine (5052)', 'flat on the gusset outer face; 2 screws', '2 x M5 horizontal into SCS-tapped gusset at (129,-35)/(129,-8); M8 heads through 16 mm holes (fit once)'),
 ('FB', 'FBL/R front deck bracket (5052)', 'foot flat on the seat-tab top in front of the bar', '2 x M5 down into the SCS-tapped seat tab (fit once)'),
 ('K', 'hull keel (PETG)', 'X/Y: flange slots + side walls round the gussets; Z: lips under the gusset edges / tray', '4 x M5 horizontal into SCS-tapped gussets'),
 ('W', 'hull wings L/R (PETG)', 'Z: flat on the seat plates; X/Y: lap onto the keel cove + band wall', '2 x M5 each up into SCS-tapped seat plates (A36)'),
 ('CS', 'collar side halves L/R (PETG)', 'Y: inner face on the spine; X: front strip against T edge; Z: top strip on the SB tab', '1 x M5 into SB tab + 2 x M5 into the spine (SCS-tapped)'),
 ('CB', 'collar rear piece (PETG)', 'X: butts the side halves at x -60; Y: walls outside the spine ends', '2 x M5 horizontal into the spine ends (SCS-tapped)'),
 ('TI', 'deck top (3 mm acrylic, hidden edges)', 'Z: on the SB and FB tabs; X/Y: edges in the band grooves + against the collar strip', '4 x M5 into SB / FB tabs'),
 ('TC', 'turret caps (PETG, 4 halves)', 'Z: on the J1 bracket + inner edge under the deck lap; X: rear/front halves meet at J1; Y: band end wall', '1 x M5 each into the J1 bracket JB (arm: tap 2 x M5 per JB)'),
 ('B', 'front band L/R (foam TPU, no screws)', 'Z: on the hull wings; X/Y: grooves hooked over the deck and cap edges (3 mm), bead against them', 'none (captured by the screwed deck and caps)'),
 ('PL', 'blank plug / stereo module', 'X/Y: mast hole; Z: on the bridge web', '2 x M5 thumb screws into the SCS-tapped bridge web (module: + keyhole studs)')]

# ---------------------------------------------------------------- loads (hand calcs, documented)
def loads():
    L = []
    E_ac, s_ac, s_ac_long = 3200.0, 110.0, 25.0
    span, b, t = 372.0 - 205.0, 330.0, 3.0
    I = b * t ** 3 / 12; sig = 1.5 * 200 * span / (b * t ** 2); dl = 200 * span ** 3 / (48 * E_ac * I)
    L.append(dict(case='200 N lean, centre of the deck top TI (simply supported SB -> FB tabs)', stress_MPa=round(sig, 1), deflection_mm=round(dl, 1),
                  margin_short=round(s_ac / sig, 1), margin_sustained=round(s_ac_long / sig, 1), note='stops on the bar top after 17.5 mm; screws 4 x M5 see <= 100 N'))
    # wing tip: PETG flange 190 x 5 + 4 ribs 3 x 13, cantilever from the screw line
    parts = [(190.0 * 5.0, -55.88 - 2.5)] + [(3.0 * 12.9, -55.88 + 6.45)] * 4
    A = sum(a for a, z in parts); zc = sum(a * z for a, z in parts) / A
    Iw = 190 * 5 ** 3 / 12 + 190 * 5 * (-58.38 - zc) ** 2 + 4 * (3 * 12.9 ** 3 / 12 + 3 * 12.9 * (-49.43 - zc) ** 2)
    M = 200 * (322 - 196); c = max(abs(-61 - zc), abs(-43 - zc)); sw = M * c / Iw
    T = 200 * (322 - 159) / (184 - 159) / 2
    L.append(dict(case='200 N down on the wing tip (|y| 322)', stress_MPa=round(sw, 1), margin_PETG_50MPa=round(50 / sw, 1),
                  screw_tension_N=round(T), margin_screw_strip_6kN=round(6000 / T, 1), head_punch_MPa=round(T / (math.pi * 10 * 5), 1), margin_punch_30MPa=round(30 / (T / (math.pi * 10 * 5)), 1)))
    L.append(dict(case='200 N pull up / push in on a turret cap', screw_N=200, margin_M5_in_JB_Al_3kN=round(3000 / 200, 1)))
    L.append(dict(case='200 N outward pull on the band (any wall)', capture='3 mm TPU groove lip over >= 170 mm of deck / cap edge on each wall', lip_shear_MPa=round(200 / (3 * 170), 2), margin_foam_TPU_3MPa=round(3 / (200 / (3 * 170)), 1)))
    L.append(dict(case='200 N on the collar rear piece (fore-aft or sideways)', screws='2 x M5 into the spine ends', shear_N_each=100, margin=round(3000 / 200, 1),
                  note='the 4 mm skirt / 9 mm band deflects onto the wrap (3 mm) under the push: contact, no damage'))
    L.append(dict(case='200 N on a collar side half', screws='3 x M5 (spine x 2, SB tab)', worst_N=round(200 * 1.2), margin=round(3000 / 240, 1)))
    L.append(dict(case='200 N at the keel bottom, any direction', screws='4 x M5 into the gussets, pattern 160 x 10', worst_tension_N=round(200 * 160 / 160 + 50), margin=round(3000 / 250, 1)))
    L.append(dict(case='arm cable tug 50 N at the turret-cap gland', path='cables are clamped on the bar-rear connector brackets (lift / arm); the gland is a TPU cross-slit pass-through, carries no load'))
    m = {p['name']: 0 for p in S['parts']}
    L.append(dict(case='3 g bump (13 mm threshold)', note='heaviest part (collar rear piece ~0.37 kg) -> 11 N on 2 screws; every part < 15 N: margin > 100'))
    L.append(dict(case='friction / TPU-held screws', result='none: every part is located by shape in X, Y, Z and held by screws into aluminium / steel threads; no screw goes into TPU'))
    return L

def render(path, size=(1500, 1250)):
    ren = vtk.vtkRenderer(); ren.SetBackground(*viz.BG); allp = []
    lab = {}
    keyof = lambda n: ('SB' if n.startswith('SB') else 'FB' if n.startswith('FB') else 'K' if n.startswith('K') else 'W' if n.startswith('W') else
                       'CS' if n.startswith('CL') or n.startswith('CR') else 'CB' if n.startswith('CB') else 'TI' if n.startswith('TI') else
                       'TC' if n.startswith('TC') else 'B' if n.startswith('B') else 'PL')
    for p in S['parts']:
        P = p['P'] + 1.6 * p['ex']; col = C['alu'] if p['key'] == 'alu' else C[p['key']]
        ren.AddActor(viz.actor(P, p['T'], col, 1.0)); allp.append(P)
        k = keyof(p['name']); lab.setdefault(k, []).append(P.mean(0))
    z = np.load(os.path.join(G.ENC, 'base_v1', 'cache', 'arm.npz'))
    for k in ('mast',):   # 2026-11-30 mast kit (bridge removed)
        P, T = S['kit'][k]; ren.AddActor(viz.actor(P, T, (0.55, 0.56, 0.58), 0.6))
    b = np.vstack(allp); lo, hi = b.min(0), b.max(0)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(*size)
    cam = ren.GetActiveCamera(); d = np.array([0.9, -1.0, 0.6]); d /= np.linalg.norm(d); c = (lo + hi) / 2
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * 5000)); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(16)
    ren.ResetCamera(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]); cam.Zoom(1.05); ren.ResetCameraClippingRange()
    kit = vtk.vtkLightKit(); kit.AddLightsToRenderer(ren); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update(); wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
    co = vtk.vtkCoordinate(); co.SetCoordinateSystemToWorld(); pos = {}
    for k, pts in lab.items():
        for i, p_ in enumerate(pts):
            co.SetValue(*p_); x, y = co.GetComputedDisplayValue(ren); pos.setdefault(k, []).append((x, size[1] - y))
    return pos

if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    tmp = os.path.join(OUT, '_exploded_raw.png'); pos = render(tmp)
    img = plt.imread(tmp)
    fig = plt.figure(figsize=(24, 12), dpi=100)
    ax = fig.add_axes([0.0, 0.0, 0.5, 0.94]); ax.imshow(img); ax.axis('off')
    for k, pl in pos.items():
        for x, y in pl: ax.text(x, y, k, fontsize=11, weight='bold', color='white', ha='center', va='center', bbox=dict(boxstyle='circle,pad=0.25', fc='#c2185b', ec='none'))
    fig.text(0.01, 0.97, 'Carriage sleeve v2: how it mounts (exploded, carriage frame). Every part: located by shape in X, Y, Z; held by M5 into aluminium / steel threads.', fontsize=14, weight='bold')
    tx = fig.add_axes([0.5, 0.05, 0.49, 0.88]); tx.axis('off')
    y = 0.98
    tx.text(0.0, y, 'part', weight='bold'); tx.text(0.08, y, 'what it is', weight='bold'); tx.text(0.36, y, 'located by (X / Y / Z)', weight='bold'); tx.text(0.73, y, 'screws -> thread', weight='bold')
    import textwrap
    for k, nm, loc, sc in ROWS:
        y -= 0.075
        tx.text(0.0, y, k, weight='bold', color='#c2185b', va='top'); tx.text(0.08, y, textwrap.fill(nm, 30), va='top', fontsize=9)
        tx.text(0.36, y, textwrap.fill(loc, 48), va='top', fontsize=9); tx.text(0.73, y, textwrap.fill(sc, 34), va='top', fontsize=9)
    Ls = loads(); json.dump(Ls, open(os.path.join(G.HERE, 'out', 'loads2.json'), 'w'), indent=1)
    y -= 0.08; tx.text(0.0, y, 'Load checks (out/loads2.json)', weight='bold', va='top')
    for l in Ls[:7]:
        y -= 0.035; short = l['case'] + ': ' + ', '.join(f'{k} {v}' for k, v in l.items() if 'margin' in k)
        tx.text(0.0, y, textwrap.fill(short, 130), fontsize=8.5, va='top')
    fig.savefig(os.path.join(OUT, 'mounting_explainer.png')); os.remove(tmp); print(os.path.join(OUT, 'mounting_explainer.png'))
