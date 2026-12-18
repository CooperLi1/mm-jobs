"""Small grid maze router for the GELLO handle board (2 layers), used by make_pcb.py on the in-memory pcbnew BOARD.
Written here because no autorouter is installed (running a downloaded Freerouting jar is not allowed in this setup).
Rules (handle.kicad_pro Default class): track 0.25, clearance 0.2, via 0.6 / 0.3, copper-edge 0.5. GND is routed as a net too
(gnd=None): this KiCad 9.0.3 cli cannot refill zones and ZONE_FILLER segfaults in python, so the pours stay unfilled (fill them in
the GUI with B if wanted; nothing depends on them). With gnd="GND" it skips GND and adds stitching vias instead.
Method: 0.1 mm grid, A* over (x, y, layer), 8-way moves (cost 1 / 1.41), via cost VIA_COST; multi-pin nets grow a tree pin by pin.
Clearance by inflation: a track centre cell is free for net N only if every foreign copper item is >= its half-width + 0.2 +
0.125 (+0.03 grid margin) away; via centres use the via radius in place of 0.125. The final check is KiCad's own DRC."""
import heapq, math
import numpy as np
import pcbnew

G = 0.1
TW, CLR, VD, VDR, EDGE = 0.25, 0.2, 0.6, 0.3, 0.5
MARG = 0.03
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
        self.tracks, self.vias = [], []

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

    def _dseg(self, xa, ya, xb, yb):
        vx, vy = xb - xa, yb - ya; L2 = vx * vx + vy * vy + 1e-12
        t = np.clip(((self.XX - xa) * vx + (self.YY - ya) * vy) / L2, 0, 1)
        return np.hypot(self.XX - (xa + t * vx), self.YY - (ya + t * vy))

    def _pad_dist(self, p):
        c = p.GetPosition(); cx, cy = mm(c.x), mm(c.y)
        if p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE:
            return np.hypot(self.XX - cx, self.YY - cy) - mm(p.GetSize().x) / 2
        bb = p.GetBoundingBox()
        bx0, by0, bx1, by1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
        dx = np.maximum(np.maximum(bx0 - self.XX, self.XX - bx1), 0); dy = np.maximum(np.maximum(by0 - self.YY, self.YY - by1), 0)
        return np.hypot(dx, dy)

    def _claim(self, L, mask_t, mask_v, net):
        for m, mp in ((mask_t, self.tmap[L]), (mask_v, self.vmap[L])):
            cur = mp[m]
            mp[m] = np.where((cur == -1) | (cur == net), net, -2)

    def _stamp_pad(self, p):
        net = p.GetNetCode() if p.GetNetname() else -3          # unconnected pads block everyone
        d = self._pad_dist(p)
        if p.GetAttribute() in (pcbnew.PAD_ATTRIB_NPTH,):
            for L in range(2):
                self.tmap[L][d < 0.25 + TW / 2 + MARG] = -2; self.vmap[L][d < 0.25 + VDR + MARG] = -2
            return
        for L, lay in enumerate(LAYERS):
            if not p.IsOnLayer(lay):
                if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:      # never happens for THT, kept for safety
                    pass
                # vias go through both layers: an SMD pad on the other layer still blocks a via
                self._claim(L, np.zeros_like(d, bool), d < CLR + VDR + MARG, net)
                continue
            self._claim(L, d < CLR + TW / 2 + MARG, d < CLR + VDR + MARG, net)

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
        tx = np.array([t[0] for t in targets]); ty = np.array([t[1] for t in targets])
        def h(i, j):
            return float(np.min(np.hypot(tx - i, ty - j)))
        openq = []; g = {}; came = {}
        for s in sources:
            g[s] = 0.0; heapq.heappush(openq, (h(s[0], s[1]), 0.0, s))
        moves = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
        n = 0
        while openq:
            f, gc, u = heapq.heappop(openq)
            if gc > g.get(u, 1e18) + 1e-9:
                continue
            if u in tset:
                path = [u]
                while path[-1] in came:
                    path.append(came[path[-1]])
                return path[::-1]
            n += 1
            if n > 600000:
                return None
            i, j, L = u
            for di, dj, c in moves:
                v = (i + di, j + dj, L)
                if not (0 <= v[0] < self.nx and 0 <= v[1] < self.ny): continue
                if not self.free(L, v[0], v[1], net): continue
                if di and dj and not (self.free(L, i + di, j, net) and self.free(L, i, j + dj, net)): continue
                ng = gc + c
                if ng < g.get(v, 1e18):
                    g[v] = ng; came[v] = u; heapq.heappush(openq, (ng + h(v[0], v[1]), ng, v))
            if self.via_ok(i, j, net):
                v = (i, j, 1 - L)
                if self.free(1 - L, i, j, net):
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
        for (xa, ya, L), (xb, yb, _) in segs:
            d = self._dseg(xa, ya, xb, yb)
            self._claim(L, d < TW + CLR + MARG, d < TW / 2 + CLR + VDR + MARG, net)
        for (x, y) in vias:
            d = np.hypot(self.XX - x, self.YY - y)
            for L in range(2):
                self._claim(L, d < VDR + CLR + TW / 2 + MARG, d < 2 * VDR + CLR + MARG, net)
        return segs, vias

    def route_net(self, net, pads):
        pins = [self.pad_cells(p) for p in pads]
        tree = list(pins[0]); left = list(range(1, len(pins))); allsegs, allvias = [], []
        while left:
            targets = [c for k in left for c in pins[k]]
            path = self.astar(tree, targets, net)
            if path is None:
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
        v.SetDrill(pcbnew.FromMM(VDR)); v.SetWidth(pcbnew.FromMM(VD)); v.SetNet(net_item); board.Add(v)

def route_board(board, outline, keepouts, bbox, order, gnd='GND', stitch_all=False, grid=None, prestitch=()):
    """stitch_all: a GND via next to EVERY GND pad (not only bottom-only ones); grid: also a GND via every `grid` mm where free
    (ties the top / bottom pours together across islands cut by tracks); prestitch: footprint refs whose GND pads get their
    track + via BEFORE the signals are routed (pins hemmed in by their own signal pins). Added 12-08 for the hub board."""
    R = Router(board, outline, keepouts, *bbox)
    pre = []
    for p in R.pads:
        if p.GetNetname() == gnd and (p.GetParentFootprint().GetReference() in prestitch or
                '%s:%s' % (p.GetParentFootprint().GetReference(), p.GetNumber()) in prestitch) and p.IsOnLayer(pcbnew.F_Cu) \
                and p.GetAttribute() != pcbnew.PAD_ATTRIB_PTH:
            c = p.GetPosition(); cx, cy = mm(c.x), mm(c.y); netc = p.GetNetCode(); done = False
            for r in np.arange(1.4, 3.0, 0.1):
                for a in np.arange(0, 2 * math.pi, math.pi / 12):
                    i, j = R.cell(cx + r * math.cos(a), cy + r * math.sin(a))
                    if 0 <= i < R.nx and 0 <= j < R.ny and R.via_ok(i, j, netc) and R.free(0, i, j, netc) and R.free(1, i, j, netc):
                        path = R.astar(R.pad_cells(p), [(i, j, 1)], netc)
                        if path:
                            s_, v = R.commit(path, netc); add_copper(board, p.GetNet(), s_, v); pre += v; done = True; break
                if done: break
            print('prestitch', p.GetParentFootprint().GetReference(), p.GetNumber(), 'ok' if done else 'FAILED')
    bynet = {}
    for p in R.pads:
        if p.GetNetname() and p.GetNetname() != gnd:
            bynet.setdefault(p.GetNetname(), []).append(p)
    names = [n for n in order if n in bynet] + sorted(n for n in bynet if n not in order)
    result = {}
    for n in names:
        pads = bynet[n]
        if len(pads) < 2:
            continue
        netc = pads[0].GetNetCode()
        r = R.route_net(netc, pads)
        if r is None:
            result[n] = 'FAILED'; print('route FAILED', n); continue
        add_copper(board, pads[0].GetNet(), *r)
        result[n] = dict(segments=len(simplify(r[0])), vias=len(r[1]))
        print('routed', n, result[n])
    if gnd is None:                                   # GND routed as a net (pours unfilled in this toolchain)
        return result
    # GND stitching vias next to bottom-only GND pads (the top + bottom pours join through them and the THT GND pads)
    gvias = []
    for p in R.pads:
        if p.GetNetname() == gnd and (stitch_all or not p.IsOnLayer(pcbnew.F_Cu)) and p.GetAttribute() != pcbnew.PAD_ATTRIB_PTH:
            c = p.GetPosition(); cx, cy = mm(c.x), mm(c.y); netc = p.GetNetCode(); best = None
            for r in np.arange(1.4, 3.0, 0.1):
                for a in np.arange(0, 2 * math.pi, math.pi / 12):
                    i, j = R.cell(cx + r * math.cos(a), cy + r * math.sin(a))
                    if 0 <= i < R.nx and 0 <= j < R.ny and R.via_ok(i, j, netc) and R.vmap[0][i, j] in (-1, netc) \
                            and R.free(0, i, j, netc) and R.free(1, i, j, netc):
                        best = (i, j); break
                if best: break
            if best and stitch_all and p.IsOnLayer(pcbnew.F_Cu):   # a real track pad -> via (pour may not reach a hemmed-in pad)
                path = R.astar(R.pad_cells(p), [(best[0], best[1], 1)], netc)
                if path:
                    s, v = R.commit(path, netc); add_copper(board, p.GetNet(), s, v); gvias += v; continue
            if best:                                           # no track: the bottom pour joins pad and via
                s, v = R.commit([(best[0], best[1], 0), (best[0], best[1], 1)], netc)
                add_copper(board, p.GetNet(), [], v); gvias += v
    if grid:
        netc = nets_gnd = None
        for p in R.pads:
            if p.GetNetname() == gnd: nets_gnd = p.GetNet(); netc = p.GetNetCode(); break
        x0, y0, x1, y1 = bbox
        for gx in np.arange(x0 + grid / 2, x1, grid):
            for gy in np.arange(y0 + grid / 2, y1, grid):
                i, j = R.cell(gx, gy)
                if 0 <= i < R.nx and 0 <= j < R.ny and R.via_ok(i, j, netc) and R.free(0, i, j, netc) and R.free(1, i, j, netc):
                    s_, v = R.commit([(i, j, 0), (i, j, 1)], netc); add_copper(board, nets_gnd, [], v); gvias += v
    result['GND_stitch_vias'] = len(gvias)
    return result
