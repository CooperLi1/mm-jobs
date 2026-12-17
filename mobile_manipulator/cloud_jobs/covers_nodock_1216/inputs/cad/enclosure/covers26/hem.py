"""what stands behind the base hem and how far from the skin's inner face (fixed base and electronics, no wires). One line per 50 mm of side / rear / front, at hem height z 26..75"""
import numpy as np, light as L, ctx, base as B
G = [(n, ctx.sample(P, T, 2.0)) for n, P, T in L.groups('base') if not n.startswith('route/')]
Q = np.vstack([q for _, q in G]); N = np.repeat(np.arange(len(G)), [len(q) for _, q in G]); k = (Q[:, 2] > 26) & (Q[:, 2] < 75); Q, N = Q[k], N[k]
for nm, ax, o, sg, inner in (('side +Y', 1, 0, 1, 319.5), ('side -Y', 1, 0, -1, 319.5), ('rear', 0, 1, -1, 399.5), ('front', 0, 1, 1, 399.5)):
    for a in range(-400 if ax else -320, 400 if ax else 320, 50):
        m = (Q[:, o] >= a) & (Q[:, o] < a + 50) & (sg * Q[:, ax] > inner - 45) & (sg * Q[:, ax] < inner + 1)
        if not m.any(): print(nm, a, 'nothing within 45'); continue
        i = np.argmax(sg * Q[m][:, ax]); print(nm, a, f'gap {inner - sg * Q[m][i, ax]:5.1f} at z {Q[m][i, 2]:5.1f}', G[N[m][i]][0][:70])
