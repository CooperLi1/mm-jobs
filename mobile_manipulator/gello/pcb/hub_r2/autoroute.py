"""Local hub variant of handle/autoroute.py. A* routes remaining nets around
hand-routed power and USB. 0.1 mm grid, 0.20 mm signals, 0.60/0.30 vias.
Ground uses planes and selected short pad escapes.
Method: 0.1 mm grid, A* over (x, y, layer), 8-way moves (cost 1 / 1.41), via cost VIA_COST; multi-pin nets grow a tree pin by pin.
Clearance by inflation: a track centre cell is free for net N only if every foreign copper item is >= its half-width + 0.2 +
0.1 (+grid margin) away; via centres use the via radius in place of 0.1. The final check is KiCad's own DRC."""
import heapq
import numpy as np
import pcbnew

G = 0.1
TW, CLR, VD, VDR, EDGE = 0.20, 0.2, 0.6, 0.3, 0.5
MARG = 0.009
VIA_COST = 12.0
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu)

def mm(v): return pcbnew.ToMM(v)
def nm(x, y): return pcbnew.VECTOR2I(int(round(float(x) * 1e6)), int(round(float(y) * 1e6)))   # exact, so track ends meet

class Router:
    def __init__(self, board, outline, keepouts, x0, y0, x1, y1):
        self.b = board
        self.x0, self.y0 = x0, y0
        self.nx, self.ny = int(round((x1 - x0) / G)) + 1, int(round((y1 - y0) / G)) + 1
        self.X = np.round(self.x0 + np.arange(self.nx) * G, 4)
        self.Y = np.round(self.y0 + np.arange(self.ny) * G, 4)
        self.XX, self.YY = np.meshgrid(self.X, self.Y, indexing='ij')
        # owner maps: -1 free, net code if only that net's copper is near, -2 blocked for every net
        self.tmap = [np.full((self.nx, self.ny), -1, np.int32) for _ in LAYERS]   # track-centre map
        self.vmap = [np.full((self.nx, self.ny), -1, np.int32) for _ in LAYERS]   # via-centre map
        inside = self._inside(outline)
        de = self._dist_to_poly(outline)
        for L in range(2):
            self.tmap[L][(~inside) | (de < EDGE + TW / 2 + MARG)] = -2
            self.vmap[L][(~inside) | (de < EDGE + VDR + MARG)] = -2
        for (x, y, r) in keepouts:                          # mounting holes + printed boss footprints
            d = np.hypot(self.XX - x, self.YY - y)
            for L in range(2):
                self.tmap[L][d < r + TW / 2] = -2
                self.vmap[L][d < r + VDR] = -2
        self.pads = []
        for fp in board.GetFootprints():
            for p in fp.Pads():
                self.pads.append(p)
                self._stamp_pad(p)
        for t in board.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                c = t.GetPosition()
                self.stamp_via(mm(c.x), mm(c.y), t.GetNetCode())
            else:
                a, b = t.GetStart(), t.GetEnd()
                self.stamp_track(mm(a.x), mm(a.y), mm(b.x), mm(b.y),
                                 LAYERS.index(t.GetLayer()), mm(t.GetWidth()), t.GetNetCode())

    # ---------------- geometry helpers
    def _inside(self, poly):
        x, y = self.XX, self.YY; inside = np.zeros_like(x, bool)
        for (xa, ya), (xb, yb) in zip(poly[:-1], poly[1:]):
            cond = ((ya > y) != (yb > y)) & (x < (xb - xa) * (y - ya) / (yb - ya + 1e-12) + xa)
            inside ^= cond
        return inside

    def _dist_to_poly(self, poly):
        d = np.full(self.XX.shape, 1e9)
        for (xa, ya), (xb, yb) in zip(poly[:-1], poly[1:]):
            d = np.minimum(d, self._dseg(xa, ya, xb, yb))
        return d

    def _region(self, xa, ya, xb, yb):
        # Limit distance calculations to the object plus a 1.2 mm halo.
        i0, j0 = self.cell(min(xa, xb), min(ya, yb))
        i1, j1 = self.cell(max(xa, xb), max(ya, yb))
        return (slice(max(0, i0-12), i1+13), slice(max(0, j0-12), j1+13))

    def _dseg(self, xa, ya, xb, yb, region=Ellipsis):
        x, y = self.XX[region], self.YY[region]
        vx, vy = xb - xa, yb - ya
        t = np.clip(((x-xa)*vx + (y-ya)*vy) / (vx*vx+vy*vy+1e-12), 0, 1)
        return np.hypot(x - (xa + t * vx), y - (ya + t * vy))

    def _claim(self, L, mask_t, mask_v, net, region):
        for mask, layer in ((mask_t, self.tmap[L]), (mask_v, self.vmap[L])):
            target = layer[region]
            cur = target[mask]
            target[mask] = np.where((cur == -1) | (cur == net), net, -2)

    def stamp_track(self, xa, ya, xb, yb, L, width, net):
        assert width <= 1.0
        region = self._region(xa, ya, xb, yb)
        d = self._dseg(xa, ya, xb, yb, region) - width/2
        self._claim(L, d < CLR+TW/2+MARG, d < CLR+VDR+MARG, net, region)

    def _stamp_pad(self, p):
        net = p.GetNetCode() if p.GetNetname() else -3          # unconnected pads block everyone
        bb = p.GetBoundingBox()
        x0, y0, x1, y1 = map(mm, (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()))
        region = self._region(x0, y0, x1, y1)
        x, y = self.XX[region], self.YY[region]
        dx = np.maximum(np.maximum(x0-x, x-x1), 0)
        dy = np.maximum(np.maximum(y0-y, y-y1), 0)
        d = np.hypot(dx, dy)
        if p.GetAttribute() in (pcbnew.PAD_ATTRIB_NPTH,):
            for L in range(2):
                self.tmap[L][region][d < 0.25 + TW / 2 + MARG] = -2; self.vmap[L][region][d < 0.25 + VDR + MARG] = -2
            return
        # No via annulus may reach a land, even on its own net. Also
        # protect paste-only windows and plated shell slots on both layers.
        for L, lay in enumerate(LAYERS):
            self.vmap[L][region][d <= VDR + 0.12] = -2
            if p.IsOnLayer(lay):
                self._claim(L, d < CLR + TW / 2 + MARG, d < CLR + VDR + MARG, net, region)

    def stamp_via(self, x, y, net):
        region = self._region(x, y, x, y)
        d = np.hypot(self.XX[region] - x, self.YY[region] - y)
        for L in range(2):
            self._claim(L, d < VDR + CLR + TW / 2 + MARG, d < 2 * VDR + CLR + MARG, net, region)
            self.vmap[L][region][d < 0.8] = -2

    # ---------------- routing
    def cell(self, x, y):
        return int(round((x - self.x0) / G)), int(round((y - self.y0) / G))

    def free(self, L, i, j, net):
        v = self.tmap[L][i, j]; return v == -1 or v == net

    def via_ok(self, i, j, net):
        return all(self.vmap[L][i, j] in (-1, net) for L in range(2))

    def pad_cells(self, p):
        """grid cells inside the pad (own-net targets) on each of its layers."""
        c = p.GetPosition(); cx, cy = mm(c.x), mm(c.y); bb = p.GetBoundingBox()
        w, hh = mm(bb.GetWidth()), mm(bb.GetHeight()); m = min(0.12, 0.25 * min(w, hh))
        if p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE:
            ins = np.hypot(self.XX - cx, self.YY - cy) <= mm(p.GetSize().x) / 2 - m
        else:                                               # strictly inside (KiCad joins a track only if its END is in the pad)
            ins = (self.XX >= mm(bb.GetLeft()) + m) & (self.XX <= mm(bb.GetRight()) - m) & \
                  (self.YY >= mm(bb.GetTop()) + m) & (self.YY <= mm(bb.GetBottom()) - m)
        out = []
        for L, lay in enumerate(LAYERS):
            if p.IsOnLayer(lay):
                ii, jj = np.nonzero(ins)
                if len(ii) == 0:
                    c = p.GetPosition(); i, j = self.cell(mm(c.x), mm(c.y)); ii, jj = np.array([i]), np.array([j])
                out += [(int(i), int(j), L) for i, j in zip(ii, jj)]
        return out

    def astar(self, sources, targets, net):
        tset = set(targets)
        # Weighted octile distance to bins containing target pads.
        # Reuse costs across both layers and avoid per-node numpy allocations.
        centers = set((i//10, j//10) for i, j, _ in targets)
        costs = {}
        def h(i, j):
            key = (i, j)
            if key not in costs:
                best = float('inf')
                for x, y in centers:
                    dx = abs(x*10 + 5 - i)
                    dy = abs(y*10 + 5 - j)
                    best = min(best, max(dx, dy) + 0.414 * min(dx, dy))
                costs[key] = best * 1.16
            return costs[key]
        free = [(m == -1) | (m == net) for m in self.tmap]
        via = ((self.vmap[0] == -1) | (self.vmap[0] == net)) & ((self.vmap[1] == -1) | (self.vmap[1] == net))
        openq = []; g = {}; came = {}
        for s in sources:
            g[s] = 0.0; heapq.heappush(openq, (h(s[0], s[1]), 0.0, s))
        moves = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
        closed = set()
        while openq:
            f, gc, u = heapq.heappop(openq)
            if gc > g.get(u, 1e18) + 1e-9:
                continue
            if u in tset:
                path = [u]
                while path[-1] in came:
                    path.append(came[path[-1]])
                return path[::-1]
            if u in closed:
                continue
            closed.add(u)
            if len(closed) > 550000:
                return None
            i, j, L = u
            for di, dj, c in moves:
                v = (i + di, j + dj, L)
                if not (0 <= v[0] < self.nx and 0 <= v[1] < self.ny): continue
                if not free[L][v[0], v[1]]: continue
                if di and dj and not (free[L][i + di, j] and free[L][i, j + dj]): continue
                ng = gc + c
                if ng < g.get(v, 1e18):
                    g[v] = ng; came[v] = u; heapq.heappush(openq, (ng + h(v[0], v[1]), ng, v))
            if via[i, j]:
                v = (i, j, 1 - L)
                if free[1 - L][i, j]:
                    ng = gc + VIA_COST
                    if ng < g.get(v, 1e18):
                        g[v] = ng; came[v] = u; heapq.heappush(openq, (ng + h(i, j), ng, v))
        return None

    def commit(self, path, net):
        """mark the path's copper (tracks + vias) as owned by net; return segments and vias in mm."""
        segs, vias = [], []
        pts = [(self.X[i], self.Y[j], L) for i, j, L in path]
        for a, b2 in zip(pts[:-1], pts[1:]):
            if a[2] != b2[2]:
                vias.append((a[0], a[1]))
            else:
                segs.append((a, b2))
        for (xa, ya, L), (xb, yb, _) in simplify(segs):
            self.stamp_track(xa, ya, xb, yb, L, TW, net)
        for (x, y) in vias:
            self.stamp_via(x, y, net)
        return segs, vias

    def route_net(self, net, pads):
        pins = [self.pad_cells(p) for p in pads]
        tree = list(pins[0]); left = list(range(1, len(pins))); allsegs, allvias = [], []
        while left:
            targets = [c for k in left for c in pins[k]]
            path = self.astar(tree, targets, net)
            if path is None:
                print('Cannot reach', [pads[k].GetParentFootprint().GetReference() for k in left])
                return None
            hit = [k for k in left if path[-1] in set(pins[k])][0]
            left.remove(hit)
            s, v = self.commit(path, net); allsegs += s; allvias += v
            tree += path + pins[hit]
        return allsegs, allvias

def simplify(segs):
    """merge collinear consecutive unit segments into long ones."""
    out = []
    for a, b in segs:
        if out:
            pa, pb = out[-1]
            if pb == a and pa[2] == a[2]:
                d1 = (pb[0] - pa[0], pb[1] - pa[1]); d2 = (b[0] - a[0], b[1] - a[1])
                if abs(d1[0] * d2[1] - d1[1] * d2[0]) < 1e-9 and d1[0] * d2[0] + d1[1] * d2[1] > 0:
                    out[-1] = (pa, b); continue
        out.append((a, b))
    return out

def add_copper(board, net_item, segs, vias):
    for (xa, ya, L), (xb, yb, _) in simplify(segs):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(nm(xa, ya)); t.SetEnd(nm(xb, yb))
        t.SetWidth(pcbnew.FromMM(TW)); t.SetLayer(LAYERS[L]); t.SetNet(net_item); board.Add(t)
    for (x, y) in vias:
        v = pcbnew.PCB_VIA(board); v.SetPosition(nm(x, y))
        v.SetDrill(pcbnew.FromMM(VDR))
        for layer in LAYERS:
            v.SetWidth(layer, pcbnew.FromMM(VD))
        v.SetNet(net_item); board.Add(v)
