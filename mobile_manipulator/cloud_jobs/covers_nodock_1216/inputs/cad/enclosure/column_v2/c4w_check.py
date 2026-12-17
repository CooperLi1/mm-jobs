"""C4w RF bracket (2026-11-29): static min distance to the lift fixed parts + moving carriage over the travel (quick, sampled)."""
import numpy as np, col, mesh as M
from scipy.spatial import cKDTree
Mm = M.mech(); P, T = M.tess(col.rf_bracket()); S = M.samples(P, T, 1.0)
Pf, Tf = Mm['lift_fixed']; print('C4w -> lift fixed', round(float(cKDTree(M.samples(Pf, Tf, 1.5)).query(S)[0].min()), 2))
Pm, Tm = Mm['lift_moving']; A = M.samples(Pm, Tm, 2.0); best = 1e9
for b in np.linspace(col.L.Z_MIN - col.OVERTRAVEL_LO, col.L.Z_MAX + col.OVERTRAVEL_HI, 9):
    best = min(best, float(cKDTree(A + [0, 0, b - Mm['bar0']]).query(S)[0].min()))
print('C4w -> lift carriage over travel', round(best, 2))
Ps, Ts = M.sleeve_v2(col.L.Z_MAX + col.OVERTRAVEL_HI); print('C4w -> sleeve at top stop', round(float(cKDTree(M.samples(Ps, Ts, 2.0)).query(S)[0].min()), 2))
