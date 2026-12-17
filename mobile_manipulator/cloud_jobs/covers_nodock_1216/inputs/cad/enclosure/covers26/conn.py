"""One-piece check on a voxel grid: every part must be ONE connected body, and nothing thinner than 1.2. usage: conn.py MODULE [part ...] [h=1.0]"""
import sys, importlib, numpy as np
from scipy import ndimage as nd
from prims import Ext
def grid(n, h):
    b = np.array(n.bb, float); o = b[::2] - h * 1.37; N = np.ceil((b[1::2] - o) / h).astype(int) + 2
    x, y = o[0] + h * np.arange(N[0]), o[1] + h * np.arange(N[1]); X, Y = np.meshgrid(x, y); Q = np.empty((X.size, 3)); V = np.zeros(N[::-1], bool)
    for k in range(N[2]): Q[:, 0], Q[:, 1], Q[:, 2] = X.ravel(), Y.ravel(), o[2] + h * k; V[k] = n.inside(Q).reshape(X.shape)
    return V, o
def run(mod, only=(), h=1.0):
    bad = 0
    for k, p in importlib.import_module(mod).parts().items():
        if only and k not in only: continue
        s = p['s']
        if isinstance(s, Ext): print(f'{k}: wraps an existing solid, checked exactly on the build machine'); continue
        V, o = grid(s, h); L, n = nd.label(V, np.ones((3, 3, 3))); c = np.bincount(L.ravel())[1:]; m = c.argmax() + 1; bx = nd.find_objects(L)
        fb = lambda b: [f'{o[a] + h * b[2 - a].start:.0f}..{o[a] + h * (b[2 - a].stop - 1):.0f}' for a in range(3)]
        print(f'{k}: {n} bodies, {c.sum() * h ** 3 / 1000:.0f} cm3'); bad += n > 1
        for i in np.argsort(-c)[1:8]: print(f'    LOOSE {c[i] * h ** 3:.0f} mm3 at x,y,z {fb(bx[i])}')
        E = np.ones((2, 2, 2), bool); thin = V & ~nd.binary_opening(V, E); L, n = nd.label(thin, np.ones((3, 3, 3)))
        if n:
            c = np.bincount(L.ravel())[1:]; bx = nd.find_objects(L)
            for i in np.argsort(-c)[:6]:
                if c[i] * h ** 3 >= 15: print(f'    THIN  {c[i] * h ** 3:.0f} mm3 at x,y,z {fb(bx[i])}')
        del V, L
    print('parts not in one piece:', bad); return bad
if __name__ == '__main__':
    a = sys.argv[2:]; h = [float(v[2:]) for v in a if v.startswith('h=')]; run(sys.argv[1], [v for v in a if '=' not in v], *(h or [1.0]))
