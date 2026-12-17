"""Tool access without CadQuery: a straight driver behind every screw head, tested against the covers fitted by then, the lift and the base electronics. usage: tools.py"""
import numpy as np, importlib, ctx
from prims import Ext
from light import thin, groups, carriage_ctx
TOOL = {'M2x8 existing': (4.0, 60.0), 'M8x22 existing + 1 washer': (12.0, 60.0), 'M8x16': (12.0, 300.0), 'M6x16': (10.0, 120.0), 'M4x12': (7.5, 80.0), 'M4x16': (7.5, 80.0), 'M4x8': (7.5, 60.0), 'M4x10 flat': (7.5, 80.0), 'M5x20': (8.5, 80.0), 'M3x12 existing': (6.35, 80.0), 'M4x10 existing': (6.35, 80.0), 'M5x12': (6.35, 80.0), 'M4x10': (7.5, 80.0), 'M5x12 SHCS + washer': (6.35, 80.0)}      # M5x12: 3 mm hex bit in a 6.35 holder (the handle has d8 bores for it); driver diameter (bit + sleeve / extension), straight length
HEADH = {'M2x8 existing': 2.0, 'M8x22 existing + 1 washer': 8.0, 'M8x16': 8.0, 'M6x16': 6.0, 'M4x12': 2.2, 'M4x16': 2.2, 'M4x8': 2.2, 'M4x10 flat': 0.0, 'M5x20': 5.0, 'M3x12 existing': 1.65, 'M4x10 existing': 2.2, 'M5x12': 2.75, 'M4x10': 2.2, 'M5x12 SHCS + washer': 6.0}      # crown M5: bought #6520 socket cap (head 5) on an M5 flat washer (1)
# order of fitting; a screw only sees the parts listed up to and including its own step
ORDER = [('window guard',), ('post', 'front foot', 'side seam', 'front centre', 'rear centre'), ('dome',), ('PC cap', 'strip', 'CB1 hood'), ('foot ',), ('tier foot',), ('tier seam 1',), ('tier seam 2',), ('tier top',), ('panel bottom', 'panel top'), ('LED rail',  'Wi-Fi'), ('shroud link', 'shroud front', 'shroud rear', 'e-stop blank'), ('crown',), ('tray',)]      # LED rails and Wi-Fi bracket go on before the crown, as today
FIT = [['guard_L', 'guard_R'], ['base_FL', 'base_ML', 'base_RL', 'base_FR', 'base_MR', 'base_RR'], ['dome_L', 'dome_R'], ['pc_cap', 'strip_L', 'strip_R', 'cb1_hood'], ['foot_bracket'], ['tier_1', 'skirt'], ['tier_2'], ['tier_3'], ['led_rail_+Y'], ['front_panel'], ['led_rail_+Y', 'led_rail_-Y'], ['estop_frame', 'shroud_rear', 'shroud_front', 'estop_blank'], ['crown'], ['well_tray']]
def rod(p, d, dia, a, b, n=6000):
    r = np.random.default_rng(3); t = r.uniform(a, b, n); q = dia / 2 * np.sqrt(r.uniform(0, 1, n)); w = r.uniform(0, 2 * np.pi, n); d = np.array(d, float); u = np.cross(d, [1, 0, 0] if abs(d[0]) < .9 else [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
    return np.array(p) - d * t[:, None] + u * (q * np.cos(w))[:, None] + v * (q * np.sin(w))[:, None]
def near(p, d, dia, a, b, Q):
    d = np.array(d, float); e = Q - np.array(p); t = -(e @ d); m = (t > a) & (t < b); r = np.linalg.norm(e[m] + d * t[m][:, None], axis=1); return int((r < dia / 2).sum())
def run():
    bad = 0; B, C, K = (importlib.import_module(m) for m in ('base', 'column', 'carriage')); P = {}
    import os
    for k in ('led_rail_+Y', 'led_rail_-Y'):
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', f'm_column_{k}.npz')
        if os.path.exists(f): z = np.load(f); P[k] = Ext(None, (z['P'].astype(float), z['T']))
    for M in (B, C): P.update({k: v.get('extra', v['s']) for k, v in M.parts().items() if k not in P})
    for m_, M in (('base', B), ('column', C)):      # Ext parts: test the built solid (with its bores), not the cached source mesh (12-12: the rear shroud's 75 long bores were missing from its cache)
        for k, v in M.parts().items():
            f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', f'm_{m_}_{k}.npz')
            if isinstance(v['s'], Ext) and 'extra' not in v and os.path.exists(f): z = np.load(f); P[k] = Ext(None, (z['P'].astype(float), z['T']))
    ctxs = [(n, thin(ctx.sample(p, t, 3.0), 2.0)) for n, p, t in groups('base')]
    def test(s, parts, cs):
        nonlocal bad
        n, j, key, p, d = s
        if key not in TOOL: bad += 1; print('   NOT TESTED', n, key); return
        dia, L = TOOL[key]; a = HEADH[key] + .3; q = rod(p, d, dia, a, L); h = []
        for k, o in parts.items():
            if isinstance(o, Ext): c = near(p, d, dia, a, L, thin(ctx.sample(*o.mesh, 3.0), 1.5))
            else: c = int(o.inside(q.copy()).sum())
            if c: h.append(f'{k} ({c})')
        for k, o in cs:
            if n.startswith('foot ') and (k.startswith('route/') or 'hw_fixed' in k): continue      # its own existing screw head; supply wires are held aside
            c = near(p, d, dia, a, L, o)
            if c: h.append(f'{k[:60]} ({c})')
        if h: bad += 1; print(f'   {n} [{key}]: driver meets {", ".join(h[:6])}')
    S = B.screws() + C.screws(); on = {}; used = set()
    for names, fit in zip(ORDER, FIT):
        on.update({k: P[k] for k in fit if k in P})
        for s in S:
            if s[3] is not None and s[0] not in used and any(s[0].startswith(x) for x in names): used.add(s[0]); test(s, on, [] if 'bench' in s[0] else ctxs)
    assert len(ORDER) == len(FIT); nt = [s[0] for s in S if s[0] not in used]; print('not tested:', nt); bad += len(nt)
    cc = [(n, thin(ctx.sample(p, t, 3.0), 2.0)) for n, p, t in carriage_ctx()]; KP = {k: v['s'] for k, v in K.parts().items()}
    for s in K.screws(): test(s, {k: v for k, v in KP.items() if k in (['collar'] if s[0].startswith('collar') else ['collar', 'shell_L', 'shell_R'] + (['lid'] if s[0].startswith('lid') else []))}, cc)
    print('screws without a straight driver path:', bad); return bad
if __name__ == '__main__': run()
