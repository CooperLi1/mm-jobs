"""Light checks (numpy only, runs on the 16 GB Mac): sampled surface points tested against the parametric covers. Not a replacement for exact.py (CadQuery).
usage: light.py static MODULE [part ...] | pairs MODULE | sweep MODULE [step]      MODULE = base | column | carriage
Context surfaces are sampled every 2 mm (sweep 3 mm), so only an overlap smaller than that can be missed."""
import os, sys, importlib, numpy as np, ctx
H = os.path.dirname(os.path.abspath(__file__))
from prims import Ext
OLD = ('enclosure', 'battery dome', 'blister', 'dock guide-shoe', 'option B hardware', 'collar sweep rule')      # bodies of the covers being replaced, and rule planes
KEEP_COL = ('C4 crown', 'C2f', 'C2r rear', 'C2 crown')
def shoe_pts(q):
    """dock guide shoe as a box (reaches |y| 328, z 57.3..101.75, inner face outside the posts)"""
    g = np.stack(np.meshgrid(np.arange(-331.0, 30.5, 3.0), q * np.arange(289.0, 328.1, 3.0), np.r_[np.arange(57.3, 101.7, 3.0), 101.75], indexing='ij'), -1).reshape(-1, 3); return g


def load(mod, only=()):
    """{part: node}; Ext solids are left out unless they carry a parametric 'extra'"""
    M = importlib.import_module(mod)
    return {k: (v['extra'] if 'extra' in v else v['s']) for k, v in M.parts().items() if ('extra' in v or not isinstance(v['s'], Ext)) and (not only or k in only)}


def thin(Q, c):
    """one point per cube of side c"""
    if not len(Q): return Q
    k = np.floor(Q / c).astype(np.int64) + 8192
    return Q[np.unique((k[:, 0] * 16384 + k[:, 1]) * 16384 + k[:, 2], return_index=True)[1]]


def box6(Q): return np.round(np.r_[Q.min(0), Q.max(0)][[0, 3, 1, 4, 2, 5]], 1).tolist()


def groups(mod):
    if mod == 'carriage':
        for n, P, T in carriage_ctx(): yield n, P, T
        return
    for g, n, P, T in ctx.electronics():
        if len(P) and not (g == 'enc' and any(k in n for k in OLD)): yield f'{g}/{n}', P, T
    for f in ('base.npz', 'wheels.npz'):
        P, T, c, B = ctx.basis(f)
        for i in range(len(B)):
            t = T[c[i]:c[i + 1]]
            if len(t): yield f'{f[:-4]}#{i} {np.round(B[i]).astype(int).ravel().tolist()}', P, t
    for n, m, P, T in ctx.lift():
        if not m: yield 'lift/' + n, P, T
    if mod == 'column':
        import column
        for n in KEEP_COL: yield ('keep/' + n, *column._mesh(n))


def carriage_ctx():
    """moving lift parts + the carriage electronics package, in the carriage frame (z = dz from the bar top)"""
    for n, m, P, T in ctx.lift():
        if m: yield 'lift/' + n, P - [0, 0, ctx.BAR0], T
    import json; f = os.path.join(H, 'cache/elec'); M = json.load(open(f + '.json')); z = np.load(f + '.npz')      # carrier, boards, Pi, plugs and cables (mesh_ctx.py); missing until 2026-12-11
    for i, (g, n) in enumerate(M):
        if g.startswith('car/') and not ctx.v1_arm_lead(n): yield f'{g} {n}', z[f'P{i}'].astype(float), z[f'T{i}']      # V1 arm H0/U0a leads left out (electrical 12-12, ctx.v1_arm_lead)


PATH = dict(shell_L=((0, 1, 0), -11.5), shell_R=((0, -1, 0), -11.5), collar=((-1, 0, 0), -33.5), lid=((0, 0, 1), 0.0), mast_boot=((0, 0, 1), 0.0), curtain=((0, 0, 1), 0.0), deck_guard_L=((0, 0, 1), 0.0), deck_guard_R=((0, 0, 1), 0.0), tier_1=((-1, 0, 0), 236.0), skirt=((-1, 0, 0), 236.0), tier_2=((-1, 0, 0), 0.0), tier_3=((-1, 0, 0), 0.0))


LOWER = ('base_RL', 'base_RR', 'base_FL', 'base_FR', 'base_ML', 'base_MR', 'well_tray', 'pc_cap')
def lower(only=(), top=260.0):
    """base parts lowered from above onto the standing base (electronics, lift, dock shoes). Wires can be held aside, so they are listed apart. The inlet pod must be off for base_FL."""
    parts = load('base'); L = [(n, thin(ctx.sample(P, T, 3.0), 2.0)) for n, P, T in groups('base')] + [(f'DOCK SHOE {q:+d}', shoe_pts(q)) for q in (1, -1)]; bad = 0
    for k in only or LOWER:
        s = parts[k]; b = np.array(s.bb); R = {}
        for n, Q in L:
            q0 = Q[(Q[:, 0] > b[0]) & (Q[:, 0] < b[1]) & (Q[:, 1] > b[2]) & (Q[:, 1] < b[3]) & (Q[:, 2] > max(b[4], 51.0))]
            if not len(q0): continue
            for h in np.r_[0, 1, 2, np.arange(4, top, 4.0)]:
                q = q0 - [0, 0, h]; q = q[q[:, 2] > b[4]]; m = s.inside(q.copy()) if len(q) else np.zeros(0, bool)
                if m.any(): R.setdefault(n, []).append((h, int(m.sum()), box6(q[m] + [0, 0, h])))
        H = {n: r for n, r in R.items() if not n.startswith('route/')}; W = [n for n in R if n.startswith('route/')]; bad += len(H)
        print(f'== lower {k}: {len(H)} bodies in the way, {len(W)} wires to hold aside')
        for n, r in H.items(): print(f'   {n[:70]:70s} at {r[0][0]:.0f}..{r[-1][0]:.0f} above the seat, worst {max(r, key=lambda e: e[1])[1:]}')
        for n in W: print(f'     wire {n[6:90]} {max(R[n], key=lambda e: e[1])[1:]}')
    print('lowering: bodies in the way', bad)


def slide(mod, only=(), step=4.0):
    """assembly paths: the part comes in along the direction, zoff low, then rises. Carriage parts against the moving lift, tiers against the fixed lift + C4 + foot bracket"""
    parts = load(mod); ks = [k for k in (only or parts) if k in PATH]
    if mod == 'carriage': L = [(n, thin(ctx.sample(P, T, 3.0), 2.0)) for n, P, T in carriage_ctx()]
    else:
        import column; lim = (np.array([-500, -160, 280.0]), np.array([160, 160, 1260.0])); L = [(n, thin(ctx.sample(P, T, 3.0, lim), 2.0)) for n, P, T in [(n, P, T) for n, m, P, T in ctx.lift() if not m] + [(n, *column._mesh(n)) for n in ('C4 crown', 'C2f')]]
        r = np.random.default_rng(2)
        rear = parts.get('estop_frame') or parts['crown']                  # shrouds may be merged into the crown (options.py)
        for k, b in (('foot_bracket', parts['foot_bracket'].bb), ('e-stop frame', rear.bb)):
            q = r.uniform(b[::2], b[1::2], (400000, 3)); L.append((k, q[(parts['foot_bracket'] if k[0] == 'f' else rear).inside(q.copy())]))
    for k in ks:
        s, (d, zo) = parts[k], PATH[k]; d = np.array(d, float); b = np.array(s.bb); R = {}
        for o in [d * t + [0, 0, zo] for t in np.r_[0, 0.5, 1, 2, np.arange(step, 360, step)]] + [np.array([0, 0, z]) for z in np.linspace(zo, 0, int(abs(zo)) + 2)]:
            for n, Q in L:
                q = Q - o; q = q[((q > b[::2]) & (q < b[1::2])).all(1)]
                if len(q):
                    h = s.inside(q.copy())
                    if h.any(): R.setdefault(n, []).append((o.round(1).tolist(), int(h.sum()), box6(q[h])))
        print(f'== slide {k}: {len(R)} bodies in the way')
        for n, r_ in R.items(): print(f'   {n[:50]:50s} offsets {r_[0][0]}..{r_[-1][0]}, worst {max(r_, key=lambda e: e[1])}')


def static(mod, only=()):
    parts = load(mod, only); hit = {k: [] for k in parts}
    BB = np.array([s.bb for s in parts.values()]); LIM = (BB[:, ::2].min(0), BB[:, 1::2].max(0))
    for n, P, T in groups(mod):
        u = np.unique(T); lo, hi = P[u].min(0), P[u].max(0); Q = None
        for k, s in parts.items():
            b = np.array(s.bb)
            if (hi < b[::2]).any() or (lo > b[1::2]).any(): continue
            if Q is None: Q = thin(ctx.sample(P, T, 2.0, LIM), 1.0)
            q = Q[((Q > b[::2]) & (Q < b[1::2])).all(1)]
            if mod == 'base': q = q[q[:, 2] > 51.0]                  # feet stand on the plate top 50.95
            if not len(q): continue
            m = s.inside(q.copy())
            if m.any(): hit[k].append((int(m.sum()), n, box6(q[m])))
    for k, h in hit.items():
        print(f'== {k}: {len(h)} bodies')
        for c, n, b in sorted(h, key=lambda r: -r[0])[:40]: print(f'   {c:6d} {n[:70]:70s} {b}')


def pairs(mod, n=400000):
    """overlap (mm3, Monte Carlo) between every two parts; Ext meshes by surface points"""
    M = importlib.import_module(mod); P = {}
    for k, v in M.parts().items():
        P[k] = v['s']
        if 'extra' in v: P[k + '*'] = v['extra']
    K = list(P); r = np.random.default_rng(1)
    for i, a in enumerate(K):
        for b in K[i + 1:]:
            if a.rstrip('*') == b.rstrip('*'): continue
            A, B = np.array(P[a].bb), np.array(P[b].bb); lo, hi = np.maximum(A[::2], B[::2]), np.minimum(A[1::2], B[1::2])
            if (hi - lo <= 0.02).any(): continue
            ea, eb = isinstance(P[a], Ext), isinstance(P[b], Ext)
            if ea and eb: continue
            if ea or eb:
                e, o = (P[a], P[b]) if ea else (P[b], P[a]); Q = ctx.sample(*e.mesh, 1.5, (lo, hi)); Q = Q[o.inside(Q.copy())] if len(Q) else Q; f, tag = 1, 'surface pts'
            else:
                Q = r.uniform(lo, hi, (n, 3)); Q = Q[P[a].inside(Q.copy())]; f, tag = (hi - lo).prod() / n, 'mm3'
                if len(Q): Q = Q[P[b].inside(Q.copy())]
            if len(Q): print(f'   pair {a} x {b}: {len(Q) * f:.0f} {tag} {box6(Q)}')


def sweep(mod, step=6.0):
    """moving lift parts and carriage electronics (+1.5 in x and y) over the whole travel, bar 379.65 .. 1192.45, against the fixed covers"""
    parts = load(mod); D = [np.array(d) for d in ((0, 0, 0), (1.5, 0, 0), (-1.5, 0, 0), (0, 1.5, 0), (0, -1.5, 0))]
    lo_, hi_ = ctx.LO - ctx.OT_LO - ctx.BAR0, ctx.HI + ctx.OT_HI - ctx.BAR0; S = np.r_[np.arange(lo_, hi_, step), hi_]; bad = 0
    for n, P, T in carriage_ctx():      # lift, carrier, boards, plugs, chain cables and their ties
        P = P + [0, 0, ctx.BAR0]
        Q = thin(ctx.sample(P, T, 3.0), 2.0)
        for k, s in parts.items():
            b = np.array(s.bb); q = Q[(Q[:, 0] > b[0] - 2) & (Q[:, 0] < b[1] + 2) & (Q[:, 1] > b[2] - 2) & (Q[:, 1] < b[3] + 2)]; hits = []
            if not len(q): continue
            for dz in S:
                for d in D:
                    r = q + d + [0, 0, dz]; r = r[(r[:, 2] > b[4]) & (r[:, 2] < b[5])]
                    if len(r):
                        h = s.inside(r.copy())
                        if h.any(): hits.append(r[h])
            if hits: bad += 1; h = np.vstack(hits); print(f'   MOVING {n} within 1.5 of {k}: {len(h)} {box6(h)}')
    print('sweep', mod, 'bad rows', bad)


if __name__ == '__main__':
    c, mod, rest = sys.argv[1], (sys.argv[2:] + ['carriage'])[0], sys.argv[3:]
    if c == 'static': static(mod, rest)
    elif c == 'pairs': pairs(mod)
    elif c == 'lower': lower(sys.argv[2:])
    elif c == 'slide': slide(mod, rest)
    else: sweep(mod, float(rest[0]) if rest else 6.0)
