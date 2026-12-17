"""free gap between the moving lift parts and the inside of the tier wall, by x (side walls, front edge) and by y (rear wall): how far a push can move a wall before it touches"""
import numpy as np, light as L, ctx, column as C
w = C.parts()['tier_2']['s']; zt = 780.0; Q = []
N = []
SIDE = 1 if '+Y' in __import__('sys').argv else -1      # usage: gap.py [+Y]
for n, P, T in L.carriage_ctx(): q = ctx.sample(P, T, 2.0); q = q[q[:, 1] * SIDE > 0]; Q.append(q); N += [n] * len(q)
Q = np.vstack(Q); N = np.array(N); ys = np.arange(120.0, 147.1, .1)
for x0 in np.arange(-100, 116, 8.0):
    xs = np.linspace(x0, x0 + 8, 9); inner = min((ys[w.inside(np.c_[np.full(len(ys), x), SIDE * ys, np.full(len(ys), zt)])].min() if w.inside(np.c_[np.full(len(ys), x), SIDE * ys, np.full(len(ys), zt)]).any() else 999) for x in xs)
    k = (Q[:, 0] >= x0) & (Q[:, 0] < x0 + 8); i = np.abs(Q[k][:, 1]).argmax() if k.any() else None
    if i is not None: print(f'x {x0:6.0f}..{x0+8:4.0f}  wall inner |y| {inner:6.1f}  moving |y| {abs(Q[k][i,1]):6.1f} {N[k][i]:18s} gap {inner-abs(Q[k][i,1]):5.1f}')
