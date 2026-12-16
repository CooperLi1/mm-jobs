"""2026-12-04 wrist USB cable routes (igus CFBUS.065, bare jacket d 5.5) from the injector A6 tie slots to the exits in the band wing rear wall (g2.WRIST_EXIT)
and the outside loop up onto the deck. Centre lines as lines + arcs (every bend R >= 28 = the maker's fixed 5 x d; outside loop R 30.25).
paths() -> {'L': dict(items, pts, marks), 'R': ...}; items feed sleeve2._lead (render solid), pts (0.5 mm samples) feed the checks."""
import math, numpy as np
import g2 as G
E = G.WRIST_EXIT; R = E['bend_R']; RL = E['loop_R']; ZC = E['zc']; XC = E['x_cross']
A6_TIE = dict(L=(241.5, 64.2), R=(241.5, 46.2)); Z_A6 = -105.0      # injector tie-slot centres (CARRIER_INPUTS J6 / J5: slots y 60.2 / 68.2 and 42.2 / 50.2); cable 0.65 over the PCB top (-108.4)
X_RISE0 = 220.7                                                     # the low run ends here: under the top-board J10 XT60 pull box (x 223.95..232.05, dz >= -101.55) by 0.7
Z_TAB = -30.75                                                      # R only: over the carrier -Y wall tab (top dz -34) + 0.5
def u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
class P:
    def __init__(s, p, t): s.p = np.asarray(p, float); s.t = u(t); s.items = []; s.pts = [s.p.copy()]; s.len = 0.0; s.marks = {}
    def line(s, q):
        q = np.asarray(q, float); L = np.linalg.norm(q - s.p)
        if L < 1e-6: return s
        s.items.append((tuple(s.p), tuple(q))); n = max(1, int(L / 0.5)); s.pts += [s.p + (q - s.p) * i / n for i in range(1, n + 1)]; s.t = u(q - s.p); s.p = q; s.len += L; return s
    def to(s, axis, val): q = s.p.copy(); q[axis] = val; return s.line(q)
    def arc(s, t2, r):
        t2 = u(t2); c = float(np.clip(s.t @ t2, -1, 1)); th = math.acos(c); n = u(t2 - c * s.t); ctr = s.p + r * n
        f = lambda a: ctr + r * (-n * math.cos(a) + s.t * math.sin(a)); m = max(2, int(r * th / 0.5))
        s.items.append((tuple(s.p), tuple(f(th / 2)), tuple(f(th)))); s.pts += [f(th * i / m) for i in range(1, m + 1)]; s.p = f(th); s.t = t2; s.len += r * th; return s
    def mark(s, k): s.marks[k] = dict(at=[round(float(v), 2) for v in s.p], length=round(s.len, 1)); return s
def path(side):
    sy = 1 if side == 'L' else -1; ty = A6_TIE[side][1]; ph = math.acos((XC - X_RISE0) / R / math.sqrt(2.0)) - math.pi / 4   # r2: the turn angle follows x_cross (was fixed 7.2 deg = x 244.97)
    c = P((249.0, ty, Z_A6), (-1, 0, 0)).to(0, A6_TIE[side][0]).mark('T-0 injector tie slot').to(0, X_RISE0)
    c.arc((0, 0, 1), R).to(2, ZC - R).arc((math.cos(ph), sy * math.sin(ph), 0), R).arc((0, sy, 0), R).mark('level, heading outboard')
    if side == 'R':   # climbs 6 mm to pass over the -Y wall tab and the regulator plate's top edge, then back down onto the seat plate
        c.line((c.p[0], 5.0, ZC)).line((c.p[0], -55.0, Z_TAB)).line((c.p[0], -135.0, Z_TAB)).line((c.p[0], -200.0, ZC))
    c.to(1, sy * (E['y'] - R)).arc((-1, 0, 0), R).mark('T-C1 wing saddle tie').to(0, E['wall_x'][0]).mark('EXIT (wall outer face)')
    c.arc((0, 0, 1), RL).arc((1, 0, 0), RL).mark('loop top, over the band bead').to(0, 225.0).mark('T-B1 proposal (arm bell rear edge, on the MD deck)')
    return dict(items=c.items, pts=np.array(c.pts), marks=c.marks, length=round(c.len, 1))
def paths(): return {k: path(k) for k in ('L', 'R')}
if __name__ == '__main__':
    for k, v in paths().items():
        print(k, 'length', v['length'], 'pts', len(v['pts']))
        for m, d in v['marks'].items(): print('   ', m, d)
