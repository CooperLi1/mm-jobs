"""v2 renders (VTK, base_v1 shot() reused read-only) + section_crossbar.png (matplotlib plan section at the crossbar height).
    <cqw venv>/bin/python render2.py [hero low_parked high_parked low_reach high_reach stereo variants section]"""
import os, sys, importlib.util
import numpy as np
import g2 as G, scene2 as SC
OUT = os.path.join(G.HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
BV1 = os.path.join(G.ENC, 'base_v1'); sys.path.insert(0, os.path.join(G.ENC, 'a_soft_pebble'))
_s = importlib.util.spec_from_file_location('bv1_render', os.path.join(BV1, 'render.py'))
cwd = os.getcwd(); os.chdir(BV1); sys.path.insert(0, BV1); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R); os.chdir(cwd); sys.path.remove(BV1)
shot = R.shot
C = dict(tpu=(0.95, 0.935, 0.905), sheet=(0.965, 0.955, 0.935), pod=(0.945, 0.93, 0.90), alu=(0.74, 0.75, 0.77), grey=(0.64, 0.64, 0.635),
         dgrey=(0.42, 0.43, 0.44), crown=(0.96, 0.95, 0.93), glow=(1.0, 0.95, 0.74), arms=(0.88, 0.875, 0.86), base=(0.36, 0.40, 0.46),
         wheels=(0.20, 0.21, 0.23), rubber=(0.13, 0.13, 0.14), deck=(0.965, 0.955, 0.935), carriage=(0.55, 0.56, 0.58), blind=(0.50, 0.51, 0.52), cam=(0.12, 0.14, 0.15), red=(0.80, 0.15, 0.12))
BENC, BMECH, BWH = SC.base()
LP, LT, LMOV, LBAR = SC.lift()
COLF = SC.column_fixed()
def at(P, bar): return np.asarray(P, float) + [0, 0, bar]
def col_color(n):
    if 'wrap' in n or 'shoe' in n or 'trough' in n: return C['grey']
    if 'crown' in n: return C['crown']
    if 'dock' in n: return C['dgrey']
    if 'LED' in n: return C['glow']
    if 'e-stop' in n: return C['red']
    return C['alu']
_MD = None
def _module_md():
    """2026-12-02 arm bolt-on module: the module deck MD L / R (cad/arm_b/out/module_MD*.step, frame A) placed at the J1 axes, tessellated once."""
    global _MD
    if _MD is None:
        _MD = []
        try:
            import cadquery as cq
            A = os.path.join(G.ENC, '..', 'arm_b', 'out')
            for f, sy in (('module_MD.step', 1), ('module_MD_R.step', -1)):
                sh = cq.importers.importStep(os.path.join(A, f)).val().translate(cq.Vector(G.J1X, sy * G.J1Y, 0))
                v, t = sh.tessellate(0.2, 0.3); _MD.append((np.array([[q.x, q.y, q.z] for q in v]), np.array(t)))
        except Exception as e: print('module MD not loaded:', e)
    return _MD
def robot(bar, arms='parked', v='B', explode=0.0, stereo=True):
    S = SC.sleeve(v); o = []
    for n, k, P, T in BENC: o.append(dict(P=P, T=T, color=C['grey'] if k == 'band' else (C['deck'] if k == 'deck' else C['alu'])))
    o += [dict(P=BMECH[0], T=BMECH[1], color=C['base']), dict(P=BWH[0], T=BWH[1], color=C['wheels'])]
    for n, P, T in COLF: o.append(dict(P=P, T=T, color=col_color(n)))
    for n, P, T in SC.column_moving(bar): o.append(dict(P=P, T=T, color=C['blind'] if 'blind' in n else C['alu']))
    top = LT[~LMOV]; zc = LP[top][:, :, 2].min(1); o.append(dict(P=LP, T=top[zc > 1150], color=C['cam']))       # lift top items (cameras, e-stop) above the wrap
    o.append(dict(P=at(LP - [0, 0, LBAR], bar), T=LT[LMOV], color=C['carriage']))
    P, T = SC.arm(arms); o.append(dict(P=at(P, bar), T=T, color=C['arms']))
    for p in S['parts']:
        if p['name'].startswith('PL') and stereo: continue
        o.append(dict(P=at(p['P'], bar) + explode * p['ex'], T=p['T'], color=C[p['key']]))
    for P, T in _module_md(): o.append(dict(P=at(P, bar), T=T, color=C['tpu']))   # 2026-12-02: arm module deck MD (replaces the TC caps; arm_b STEP)
    for k, (P, T) in S['kit'].items():
        if not stereo and k in ('mast', 'camera'): continue
        o.append(dict(P=at(P, bar), T=T, color=C['cam'] if k == 'camera' else (C['alu'] if k != 'relay' else (0.1, 0.35, 0.2))))
    return o

LB = 'Carriage sleeve v2: slim tall collar on all four sides + rounded bar sleeve, white; optional stereo; lift 5.2u, LIGHT arm (arm_b), column_v2, base_v2'
VIEW = (1.0, -0.78, 0.42)
if __name__ == '__main__':
    w = sys.argv[1:] or ['hero', 'low_parked', 'high_parked', 'low_reach', 'high_reach', 'stereo', 'variants', 'section']
    if 'hero' in w:
        shot(robot(G.B_LOW + 150), f'{OUT}/hero.png', (1.0, -0.62, 0.30), size=(1300, 1600), zoom=1.12, fov=16, labels=[LB, 'hero: lift 150 up, arms parked, hull B (adopted)'])
    if 'hero_nostereo' in w:
        shot(robot(G.B_LOW + 150, stereo=False), f'{OUT}/hero_nostereo.png', (1.0, -0.62, 0.30), size=(1300, 1600), zoom=1.12, fov=16, labels=[LB, 'hero WITHOUT the optional stereo module (2026-12-04: no plug part; a mast-less robot orders TI without the mast opening. NOTE this view still shows the stereo TI)'])
    for nm, bar, arms in (('low_parked', G.B_LOW, 'parked'), ('high_parked', G.B_HIGH, 'parked'), ('low_reach', G.B_LOW, 'forward'), ('high_reach', G.B_HIGH, 'forward')):
        if nm in w: shot(robot(bar, arms), f'{OUT}/{nm}.png', VIEW, size=(1300, 1500), zoom=1.08, labels=[LB, f'{nm}: crossbar top z {bar:.0f}, arms {arms}'])
    if 'stereo' in w:
        b = G.B_LOW + 300
        shot(robot(b), f'{OUT}/stereo_closeup.png', (1.0, -0.9, 0.55), size=(1600, 1200), zoom=1.0, fov=16,
             bounds=[[-140, -340, b - 120], [420, 340, b + 520]], labels=['Stereo AR0144 on the ONE-piece 5052 .125 channel mast (feet folded onto the bar), 40 deg down, above the shoulders'])
    if 'variants' in w:
        for v in 'B':
            b = G.B_LOW + 520
            shot(robot(b, v=v), f'{OUT}/variant_{v}.png', (1.0, -0.72, -0.10), size=(1400, 1200), zoom=1.0, fov=16,
                 bounds=[[-200, -360, b - 320], [460, 360, b + 120]], labels=[f'Hull variant {v}: ' + dict(A='curved S-sweep keel, U section', B='straight slant keel, chamfered section', C='keel flush with the collar (needs the wider dock)')[v], 'same view, lift 520 up'])
    if 'section' in w:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        bar = G.B_LOW + 400; zc = bar - 20.0
        def slice_(P, T, z):
            tri = P[T]; s = tri[:, :, 2] - z; m = (s.min(1) < 0) & (s.max(1) > 0); segs = []
            for t, ss in zip(tri[m], s[m]):
                q = []
                for i, j in ((0, 1), (1, 2), (2, 0)):
                    if (ss[i] < 0) != (ss[j] < 0):
                        f = ss[i] / (ss[i] - ss[j]); q.append(t[i] + f * (t[j] - t[i]))
                if len(q) == 2: segs.append(q)
            return np.array(segs)
        from matplotlib.collections import LineCollection
        fig, ax = plt.subplots(figsize=(15, 12), dpi=110); ax.set_aspect('equal')
        S = SC.sleeve('B')
        layers = [('lift fixed: uprights, rails, ball screw, BK/BF', LP, LT[~LMOV], '#555555', 0.8), ('lift moving: carriage plate, blocks, nut housing, gussets, bar, chain', LP - [0, 0, LBAR - bar], LT[LMOV], '#1f5fbf', 0.9)]
        layers += [('column ' + n, P, T, '#7a7a7a', 1.4) for n, P, T in COLF if 'wrap' in n]
        layers += [('blind / rollers', P, T, '#b07a00', 1.4) for n, P, T in SC.column_moving(bar)]
        layers += [('sleeve v2 ' + p['name'], at(p['P'], bar), p['T'], '#d81b60', 1.8) for p in S['parts']]
        layers += [('camera kit ' + k, at(P, bar), T, '#2e7d32', 1.2) for k, (P, T) in S['kit'].items()]
        Pa, Ta = SC.arm('parked'); layers.append(('arms (parked)', at(Pa, bar), Ta, '#222222', 0.6))
        seen = set()
        for nm, P, T, col, lw in layers:
            sg = slice_(np.asarray(P, float), np.asarray(T), zc)
            if len(sg) == 0: continue
            lab = nm.split(' (')[0] if nm.split(' ')[0] not in seen else None; seen.add(nm.split(' ')[0])
            ax.add_collection(LineCollection(sg[:, :, :2], colors=col, linewidths=lw, label=lab))
        ax.set_xlim(-180, 430); ax.set_ylim(-360, 360); ax.grid(alpha=0.25)
        ax.set_title(f'Plan section at z {zc:.0f} (crossbar top - 20, lift 400 up): the sleeve (magenta) rides OUTSIDE the grey column wrap with 3 mm, '
                     'and reaches the carriage only through the front gusset slots of the fixed column tube (column_v2: no blinds)', fontsize=10)
        ax.legend(loc='lower left', fontsize=8); ax.set_xlabel('x (mm, front = right)'); ax.set_ylabel('y (mm)')
        for txt, xy in (('rails + blocks', (40, 80)), ('carriage plate', (70, 0)), ('gussets |y| 121..127', (150, 124)), ('collar 3 mm off the wrap', (-120, 150)),
                        ('front slot: lips |y| 131, blind x 80', (85, -131)), ('crossbar', (299, 0)), ('J1 motor', (299, 238))):
            ax.annotate(txt, xy, xytext=(xy[0] + 30, xy[1] + 30), fontsize=8, arrowprops=dict(arrowstyle='-', lw=0.6))
        fig.savefig(f'{OUT}/section_crossbar.png', bbox_inches='tight'); print(f'{OUT}/section_crossbar.png')
