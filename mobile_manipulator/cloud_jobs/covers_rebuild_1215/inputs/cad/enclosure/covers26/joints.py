"""Every screw measured on the parametric parts: clamped length, thread length in our own parts, room beyond the tip (F-PILOTVAR1). Threads in lift / base plates are outside our parts: 'reach' = how far the tip passes our last part."""
import importlib, numpy as np
from prims import Ext
LEN = {'M4x12': (4, 12), 'M4x8': (4, 8), 'M4x16': (4, 16), 'M4x10 flat': (4, 10), 'M5x12': (5, 12), 'M4x10': (4, 10), 'M5x12 SHCS + washer': (5, 12), 'M5x20': (5, 20), 'M6x16': (6, 16), 'M8x16': (8, 16), 'M8x22 existing + 1 washer': (8, 22), 'M3x12 existing': (3, 12), 'M4x10 existing': (4, 10), 'M2x8 existing': (2, 8)}
THROUGH = {'M5x12 SHCS + washer': 1.0, 'M2x8 existing': 1.6, 'M8x22 existing + 1 washer': 7.95}      # other parts between ours and the thread: the camera board
# M8x22 (Codex L04 / mechanical 12-13): our foot bracket, then the lift end angle 6.35 + ONE washer 1.6 under the head = 7.95 not in our parts -> 22 - 4.75 - 7.95 = 9.30 past the slot face (the frozen stack). Was 0.0 with 2 washers in the name: the check never saw the end angle
# Codex V06 12-13 (D-THROUGH0 blind spot): joints into metal by name prefix -> (layers not ours before the tapped part, tapped part thickness, room behind it before more metal).
# collar / keel at x 140: gusset 6.35, the carriage-plate flange right behind it (y 120.98, no hole; Codex CC10). Wing: lift seat plate 9.53 (params_lift SEAT t) + 0.62 gap, tapped in the 6.35 seat tab, free above.
STACK = {'collar 140': (0.0, 6.35, 0.0), 'keel 140': (0.0, 6.35, 0.0), 'wing ': (10.15, 6.35, 9.9)}
def stack(n, key): return next((v for k, v in STACK.items() if n.startswith(k)), (THROUGH.get(key, 0.0), None, None))
def shanks():
    """screw shanks (+0.5) against wires, electronics, base and fixed lift; the plate or bracket a screw threads into is expected"""
    import ctx; from light import groups, carriage_ctx, thin; from tools import near
    for ms, g in ((('base', 'column'), groups('column')), (('carriage',), carriage_ctx())):
        S = [s for m in ms for s in importlib.import_module(m).screws() if s[2] in LEN]; print('## shanks', ms)
        for n, P, T in g:
            u = np.unique(T); lo, hi = P[u].min(0) - 1, P[u].max(0) + 1; Q = None
            for s in S:
                D, L = LEN[s[2]]; a = np.array(s[3], float); b = a + np.array(s[4]) * L
                if (np.maximum(a, b) + D < lo).any() or (np.minimum(a, b) - D > hi).any(): continue
                if Q is None: Q = thin(ctx.sample(P, T, 1.5), 1.0)
                c = near(a, -np.array(s[4], float), D + 1.0, 0.0, L, Q)
                if c: print(f'   {s[0]:28s} {s[2]:6s} meets {n[:90]} ({c})')
def built(m, M):
    """domes and crown: existing solids, measured on the built mesh (out/m_*.npz)"""
    import os, ctx; H = os.path.dirname(os.path.abspath(__file__)); R = {}
    for k, v in {**M.parts(), **getattr(M, 'internals', dict)()}.items():
        f = os.path.join(H, 'out', f'm_{m}_{k}.npz')
        if isinstance(v['s'], Ext) and 'extra' not in v and os.path.exists(f):
            from fitting import Solid, poly
            z = np.load(f); s = Solid(poly(z['P'], z['T']))
            class B:
                def inside(_, Q, s=s): h = np.zeros(len(Q), bool); h[s.inside(Q)] = True; return h
            R[k] = B()
    return R
def run():
    P, bad = {}, 0
    for m in ('base', 'column', 'carriage'):
        M = importlib.import_module(m); P = {k: v.get('extra', v['s']) for k, v in M.parts().items() if 'extra' in v or not isinstance(v['s'], Ext)}; print('##', m); P.update(built(m, M))
        for n, j, key, p, d in M.screws():
            if key not in LEN or p is None: bad += 1; print(f'   {n:32s} {key}   <<< NOT MEASURED'); continue
            D, L = LEN[key]; p, d = np.array(p, float), np.array(d, float); u = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); t = np.arange(.05, L + 3, .1); w = np.arange(0, 6.28, .3927)
            def ring(r): Q = (p + d * t[:, None])[:, None] + r * (u * np.cos(w)[:, None] + v * np.sin(w)[:, None]); Q = Q.reshape(-1, 3); h = np.zeros(len(Q), bool); [h.__ior__(s.inside(Q.copy())) for s in P.values()]; return h.reshape(len(t), -1).mean(1)
            core, th, wall, seat = ring(D / 2 * .8), ring(D / 2 - .03), ring(D / 2 + .8), ring(D / 2 + 1.0)
            eng = .1 * th[t < L].sum(); block = t[core > .3]; tip = (block[0] if len(block) else 99) - L; last = t[wall > .3]; head = seat[t < 1.0].mean(); own = eng > .5
            msg = [] 
            if tip < .4: msg.append(f'TIP BOTTOMS {tip:.1f}')
            if own and eng < (3.0 if 'foot_bracket' in j or key in ('M4x8', 'M4x10 flat') else 1.4 * D): msg.append(f'SHORT THREAD {eng:.1f}')
            if head < (.5 if 'LED rail base' in n else .7) and not any(x in j for x in ('countersunk', 'dome >', 'dome_L', 'crown')): msg.append(f'HEAD SEAT only {head:.0%} solid')
            if any(x in j for x in ('dome', 'crown +', 'crown roof')) and not len(last) and not own: msg.append('NOT MEASURED')
            thr, tap, room = stack(n, key); reach = L - (last[-1] if len(last) else 0) - thr
            if not own and reach < .9 * D: msg.append(f'SHORT REACH {reach:.1f}')      # thread left for the metal part or standoff behind ours
            if not own and tap is not None and reach > tap + room - .4: msg.append(f'METAL STOP: tip {reach:.1f} into a {tap:g} part with {room:g} behind')
            bad += bool(msg); print(f'   {n:32s} {key:6s} ' + (f'thread {eng:4.1f}, tip spare {min(tip, 9.9):4.1f}' if own else f'into metal: tip {L - (last[-1] if len(last) else 0):.1f} past our part' + (f', {reach:.1f} in the thread after {thr:g} of other parts / washers (need {.9 * D:.1f}' + (f', max {tap + room - .4:.1f}' if tap is not None else '') + ')' if thr or tap is not None else '')) + ('   <<< ' + '; '.join(msg) if msg else ''))
    print('screws to fix:', bad); return bad
if __name__ == '__main__': run(); shanks()
