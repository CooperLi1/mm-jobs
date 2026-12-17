import numpy as np
def inside(Q, V, Tr):
    A, Bv, Cv = V[Tr[:,0]], V[Tr[:,1]], V[Tr[:,2]]
    d = np.array([1.0, 0.123, 0.0471]); d /= np.linalg.norm(d)
    e1, e2 = Bv - A, Cv - A; h = np.cross(d, e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-12
    A, e1, e2, h, a = A[ok], e1[ok], e2[ok], h[ok], a[ok]; f = 1 / a
    cnt = np.zeros(len(Q), int)
    for i in range(0, len(Q), 400):
        q = Q[i:i+400, None, :]; s = q - A[None]; u = f * (s * h[None]).sum(2)
        qv = np.cross(s, e1[None]); v = f * (qv * d).sum(2); t = f * (qv * e2[None]).sum(2)
        hit = (u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (t > 1e-9)
        cnt[i:i+400] = hit.sum(1)
    return cnt % 2 == 1
