"""Sleeve renders (VTK offscreen, base_v1 shot() reused read-only): lift low/high x arms parked/forward, close-up, exploded, underside.
    <cqw venv>/bin/python render.py"""
import os, sys, importlib.util
import numpy as np
import geom as G, scene as SC
OUT = os.path.join(G.HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
BV1 = os.path.join(G.ENC, 'base_v1'); sys.path.insert(0, os.path.join(G.ENC, 'a_soft_pebble'))
_s = importlib.util.spec_from_file_location('bv1_render', os.path.join(BV1, 'render.py'))
cwd = os.getcwd(); os.chdir(BV1); sys.path.insert(0, BV1); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R); os.chdir(cwd)
shot = R.shot
C = dict(tpu=(0.95, 0.935, 0.905), sheet=(0.975, 0.965, 0.945), pod=(0.94, 0.925, 0.895), alu=(0.78, 0.79, 0.80), screw=(0.16, 0.16, 0.17),
         carriage=(0.55, 0.56, 0.58), grey=(0.64, 0.64, 0.635), glow=(1.0, 0.95, 0.74), crown=(0.96, 0.95, 0.93), arms=(0.22, 0.23, 0.25),
         base=(0.36, 0.40, 0.46), wheels=(0.20, 0.21, 0.23), lift=(0.70, 0.71, 0.73), deck=(0.965, 0.955, 0.935))

S = SC.build(); E, MX = SC.base_v1()
ARMS = {w: SC.arm(w) for w in ('parked', 'forward')}
def at(P, bar): return np.asarray(P, float) + [0, 0, bar]
def sleeve_items(bar, explode=0.0, opacity=None):
    o = [dict(P=at(p['P'], bar) + explode * p['ex'], T=p['T'], color=C[p['key']]) for p in S['parts']]
    if not explode: o.append(dict(P=at(S['screws'][0], bar), T=S['screws'][1], color=C['screw']))
    if opacity:
        for it in o: it['opacity'] = opacity
    return o
def robot_items(bar, arms='parked', carriage=True):
    o = []
    for e in E:
        if e['name'].startswith('HW'): continue
        o.append(dict(P=e['P'].astype(float), T=e['T'], color=C['grey'] if e['key'] == 'band' else (C['deck'] if e['key'] == 'deck' else C['alu'])))
    for g, c in (('base', 'base'), ('wheels', 'wheels')):
        P, T = MX[g]; o.append(dict(P=P, T=T, color=C[c]))
    o += [dict(P=S['wrap'][0], T=S['wrap'][1], color=C['grey']), dict(P=S['glow'][0], T=S['glow'][1], color=C['glow']),
          dict(P=S['crown'][0], T=S['crown'][1], color=C['crown']), dict(P=S['tub'][0], T=S['tub'][1], color=C['grey'])]
    bx_ = G.COL['blind_x']                                  # column_v1 blinds (proxy planes): above and below the carriage
    for z0, z1 in ((bar - 15.0, 1252.0), (G.TUB['floor'], bar - 210.0)):
        if z1 - z0 > 5:
            P = np.array([[bx_, -127, z0], [bx_, 127, z0], [bx_, 127, z1], [bx_, -127, z1]], float); o.append(dict(P=P, T=np.array([[0, 1, 2], [0, 2, 3]]), color=(0.50, 0.51, 0.52)))
    if carriage: o.append(dict(P=at(S['carriage'][0], bar), T=S['carriage'][1], color=C['carriage']))
    if 'payload' in S: o.append(dict(P=at(S['payload'][0], bar), T=S['payload'][1], color=(0.12, 0.30, 0.22)))
    P, T = ARMS[arms]; o.append(dict(P=at(P, bar), T=T, color=C['arms']))
    return o + sleeve_items(bar)

LB0 = 'Carriage sleeve v1 (white foam-TPU band + white sheets) on lift rev 5.1c, arm rev 7.1, column_v1 / base_v1 (grey)'
VIEW = (1.0, -0.85, 0.45)
if __name__ == '__main__':
    which = sys.argv[1:] or ['all']
    jobs = [('low_parked', G.B_LOW, 'parked'), ('high_parked', G.B_HIGH, 'parked'), ('low_reach', G.B_LOW, 'forward'), ('high_reach', G.B_HIGH, 'forward')]
    for name, bar, arms in jobs:
        if 'all' in which or name in which:
            shot(robot_items(bar, arms), f'{OUT}/{name}.png', VIEW, size=(1300, 1500), zoom=1.08, labels=[LB0, f'{name.replace("_", ", ")}: crossbar top z {bar:.0f}, arms {arms}'])
    if 'all' in which or 'closeup' in which:
        shot(robot_items(G.B_LOW + 300, 'parked'), f'{OUT}/closeup.png', (1.0, -0.75, 0.62), size=(1600, 1200), zoom=1.0, fov=16,
             bounds=[[-150, -340, G.B_LOW + 300 - 240], [420, 340, G.B_LOW + 300 + 120]], labels=[LB0, 'close-up, lift 300 up: deck + turret covers, collar round the grey wrap, keel pod'])
    if 'all' in which or 'under' in which:
        shot(sleeve_items(G.B_LOW) + [dict(P=at(S['carriage'][0], G.B_LOW), T=S['carriage'][1], color=C['carriage'])], f'{OUT}/underside.png', (0.55, -0.6, -0.58), size=(1500, 1100), zoom=1.0,
             labels=['Sleeve from below: B1 bottoms (screws up into the seat plates / SB tabs), keel pod K (side screws into the gussets)'])
    if 'all' in which or 'exploded' in which:
        it = sleeve_items(0.0, explode=1.0) + [dict(P=S['carriage'][0], T=S['carriage'][1], color=C['carriage'])]
        P, T = ARMS['parked']; it.append(dict(P=P, T=T, color=C['arms'], opacity=0.25))
        shot(it, f'{OUT}/exploded.png', (0.9, -1.0, 0.55), size=(1600, 1200), zoom=1.0,
             labels=['Sleeve parts exploded (carriage proxy grey, arms ghost): T1, TC L/R, T2 L/R, B1 L/R (sheets), F, S L/R (foam TPU), K pod, SB brackets'])
