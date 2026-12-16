"""2026-12-07 ledge agent, spacer rev C3 (user: full-height square, more material round the nuts): per site pick the square's angle (0..75 step 15)
with the least hard clash, then cut local reliefs (clash bbox + 1.0) OUTSIDE the protected core (nut zones r 11.68 = 4 mm round the hex corners,
elsewhere d13). Whatever still clashes is a wire / fastener reroute request. -> out/ledge/spacer_c3.json (read by spacers.py)."""
import os, sys, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import enc_params as EP, enclosure as EN, ledge as L, spacers as SPC
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
PT = EP.PT; S = EP.SPACER
OUTF = os.path.join(L.OUT, 'spacer_c3.json')
if os.path.exists(OUTF): os.remove(OUTF)
SPC._C3 = {}
# 2026-12-07 pass 2 (main / electrical WIREFIX section 14): angles FIXED at the values electrical rerouted against (no re-search: the routed wires
# clear these squares by >= 1.47), and the CSB J45 lug-stud socket axis (x -127, z 271, along +y) gets r 7.0 (socket 6.5 + 0.5) over y 262 .. 297.
ANG_FIX = {'-145,278': 60.0, '-145,-278': 15.0}
CYL = {'-145,278': [[-127.0, 271.0, 7.0, 262.0, 297.0]]}
# main 2026-12-07: electrical rerouted W47 clear of (0, 200) (harness out/optB). No relief for it: the square stays full there; against the
# baseline harness W47 is reported as a residual (deferred wire, not a spacer change).
NO_RELIEF = {'0,200': ('W47 ',)}
def body(x, y, zt, ang):
    ft = S['foot']
    return SPC._place(SPC._sq(ft['h'], zt - PT).union(SPC._cyl(0, ft['h'] + 0.01, ft['d'])), x, y, ang).val()
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value() if d.IsDone() else -1
def face_trims(b, s, x, y, zt, m):
    """world boxes that move square faces (+-x / +-y) inwards just enough (+ m) to clear fixed part s; up to 3 faces, least material first."""
    out = []; cur = b
    c = cur.intersect(s); zb = c.BoundingBox(); z0, z1 = zb.zmin - m, zb.zmax + m
    def trim_box(d, t):
        e = 40.0
        return {'+x': (x + t, x + e, y - e, y + e, z0, z1), '-x': (x - e, x - t, y - e, y + e, z0, z1),
                '+y': (x - e, x + e, y + t, y + e, z0, z1), '-y': (x - e, x + e, y - e, y - t, z0, z1)}[d]
    for _ in range(3):
        if L.vol(cur, s) <= 0.01: break
        best_d = None
        for d in ('+x', '-x', '+y', '-y'):
            lo, hi = 4.0, 12.5                                           # t = face distance from the axis; find the largest clear t
            if L.vol(cur.cut(cq.Solid.makeBox(*(lambda bx: (bx[1] - bx[0], bx[3] - bx[2], bx[5] - bx[4]))(trim_box(d, lo)), cq.Vector(*trim_box(d, lo)[0::2]))), s) > 0.01: continue
            for _i in range(9):
                mid = (lo + hi) / 2; bx = trim_box(d, mid)
                ok = L.vol(cur.cut(cq.Solid.makeBox(bx[1] - bx[0], bx[3] - bx[2], bx[5] - bx[4], cq.Vector(bx[0], bx[2], bx[4]))), s) <= 0.01
                lo, hi = (mid, hi) if ok else (lo, mid)
            if best_d is None or lo > best_d[1]: best_d = (d, lo)
        if best_d is None: break
        bx = trim_box(best_d[0], best_d[1] - m); out.append([round(v, 2) for v in bx])
        cur = cur.cut(cq.Solid.makeBox(bx[1] - bx[0], bx[3] - bx[2], bx[5] - bx[4], cq.Vector(bx[0], bx[2], bx[4])))
    return out

def band_trims(b, s, x, y, m, depth=3.6):
    """fixed part at an axis-aligned site: split its clash with the column into the 4 face bands (material within depth of a face) and push
    each face back past its own piece (+ m), over that piece's extent only; anything deeper falls back to a bbox box."""
    h = S['square'] / 2; e = 40.0; out = []
    c = b.intersect(s)
    bands = {'+x': (x + h - depth, x + e, y - e, y + e), '-x': (x - e, x - h + depth, y - e, y + e),
             '+y': (x - e, x + e, y + h - depth, y + e), '-y': (x - e, x + e, y - e, y - h + depth)}
    rest = c
    for d, (x0, x1, y0, y1) in bands.items():
        q = c.intersect(cq.Solid.makeBox(x1 - x0, y1 - y0, 600, cq.Vector(x0, y0, -100)))
        if q.Volume() < 0.01: continue
        qb = q.BoundingBox()
        try: rest = rest.cut(cq.Solid.makeBox(x1 - x0, y1 - y0, 600, cq.Vector(x0, y0, -100))) if rest is not None else None
        except Exception: rest = None                                     # nothing left outside the bands
        bx = {'+x': (qb.xmin - m, x + e, qb.ymin - m, qb.ymax + m), '-x': (x - e, qb.xmax + m, qb.ymin - m, qb.ymax + m),
              '+y': (qb.xmin - m, qb.xmax + m, qb.ymin - m, y + e), '-y': (qb.xmin - m, qb.xmax + m, y - e, qb.ymax + m)}[d]
        out.append([round(v, 2) for v in (*bx, qb.zmin - m, qb.zmax + m)])
    try: rv = rest.Volume() if rest is not None else 0.0
    except Exception: rv = 0.0
    if rv > 0.01:
        rb = rest.BoundingBox(); out.append([round(v, 2) for v in (rb.xmin - m, rb.xmax + m, rb.ymin - m, rb.ymax + m, rb.zmin - m, rb.zmax + m)])
    return out

def main():
    ctx = [(n, s) for k, n, s in L.context() if k == 'HARD' and not any(w in n.lower() for w in ('spacer', 'stud', 'set screw', 'coupling'))]
    hc = 13.3 / 2 / 0.8660254 + S['nut_keep']                       # hex-corner radius of the slot + 4
    res = {}
    for x, y, r, _ in EP.studs():
        if 'seamlock' in r: continue
        zt = EN.stud_top(r, x); site = '%.0f,%.0f' % (x, y)
        near = [(n, s) for n, s in ctx if (lambda b: not (b.xmax < x - 25 or b.xmin > x + 25 or b.ymax < y - 25 or b.ymin > y + 25 or b.zmax < PT or b.zmin > zt))(s.BoundingBox())]
        scores = {}
        for ang in (ANG_FIX.get(site, 0.0),):                                # all angles fixed (pass 2)
            b = body(x, y, zt, ang); scores[ang] = sum(max(L.vol(b, s), 0) for n, s in near)
        best = min(scores, key=lambda a: (round(scores[a], 2), a))
        b0 = body(x, y, zt, 0.0)
        if site not in ANG_FIX and any('side_panel' in n and L.vol(b0, s_) > 0.01 for n, s_ in near): best = 0.0   # panel sites: nut flats face the panel (thickest wall there)
        b = body(x, y, zt, best)
        zb1 = PT + S['floor'] + S['slot_h'] + S['nut_keep']; zt0 = zt - (S['cap'] + S['slot_h'] + S['drop'] + S['nut_keep'])
        core = [[PT - 1, zb1, hc], [zt0, zt + 1, hc], [zb1 - 0.01, zt0 + 0.01, 6.5]]
        M = 2.0; MS = 0.6                                                          # relief margin (first pass with 1.0 left 0.17 .. 0.4 gaps to sloped wires)
        STRUCT = ('side_panel', 'hold-down_post', 'fastener', 'elec holder')            # fixed plates / posts / screw heads: relief may enter the nut-zone core (wall reported)
        reliefs, pieces, hard_rel, deferred = [], [], [], []
        for n, s in near:
            if any(t in n for t in NO_RELIEF.get(site, ())):
                # 2026-12-07 port agent: NOT applied here (optB reroute clears it), but recorded: the Onshape port keeps this relief until
                # the Beelink option B harness lands (main: do not port the W47 relief removal yet).
                if L.vol(b, s) > 0.01:
                    for q in b.intersect(s).Solids():
                        if q.Volume() < 0.01: continue
                        bb = q.BoundingBox(); deferred.append(dict(other=n[:60], box=[round(v, 2) for v in (bb.xmin - M, bb.xmax + M, bb.ymin - M, bb.ymax + M, bb.zmin - M, bb.zmax + M)]))
                continue
            if L.vol(b, s) > 0.01:
                st = any(w in n for w in STRUCT); m = MS if st else M     # flat fixed faces: static 0.5 only (keeps the nut wall)
                if st and best == 0.0:                                     # fixed plate at an axis-aligned site: planar face trims, not a bbox
                    hard_rel.extend(band_trims(b, s, x, y, MS)); pieces.append(n); continue
                for q in b.intersect(s).Solids():                         # one box PER clash piece (a panel face + its bent return are 2 pieces)
                    if q.Volume() < 0.01: continue
                    bb = q.BoundingBox()
                    bx = [round(v, 2) for v in (bb.xmin - m, bb.xmax + m, bb.ymin - m, bb.ymax + m, bb.zmin - m, bb.zmax + m)]
                    (hard_rel if st else reliefs).append(bx)
                pieces.append(n)
        SPC._C3[site] = dict(ang=best, reliefs=reliefs, hard_reliefs=hard_rel, core=core, cyl_reliefs=CYL.get(site, []), port_only_reliefs=deferred)
        f = SPC.spacer(x, y, zt).val()
        for _ in range(2):                                               # near misses (< 0.5 static, incl. touching heads): relieve their bbox inside the column too
            fb = f.BoundingBox(); added = False
            fs = f.intersect(cq.Solid.makeBox(200, 200, 400, cq.Vector(x - 100, y - 100, PT + S['foot']['h'] + 0.01)))   # above the d17 foot: the foot passes the
            #   d18 holes of the side-panel / sub-plate foot flanges with 0.5 radial gap BY DESIGN (rev B2); never relieve the foot or the floor under the nut
            for n, s in near:
                if n in ('base', 'column'): continue                       # plate / D1 dock floor: intended contact faces
                if not any(w in n for w in STRUCT): continue                # wires: a sloped route's bbox would gut the column; < 0.5 wire gaps go on the reroute list
                sb = s.BoundingBox()
                if sb.xmax < fb.xmin - 1 or sb.xmin > fb.xmax + 1 or sb.ymax < fb.ymin - 1 or sb.ymin > fb.ymax + 1 or sb.zmax < fb.zmin - 1 or sb.zmin > fb.zmax + 1: continue
                if dist(fs, s) >= 0.5: continue
                st = any(w in n for w in STRUCT); m = (MS if st else M) + 0.3
                bx = [round(v, 2) for v in (max(sb.xmin, fb.xmin) - m, min(sb.xmax, fb.xmax) + m, max(sb.ymin, fb.ymin) - m, min(sb.ymax, fb.ymax) + m,
                                           max(sb.zmin, fb.zmin, PT + S['foot']['h'] + 0.01) - m * 0, min(sb.zmax, fb.zmax) + m)]
                (hard_rel if st else reliefs).append(bx); added = True
                if n not in pieces: pieces.append(n)
            if not added: break
            f = SPC.spacer(x, y, zt).val()
        resid, gaps = [], []
        for n, s in near:
            v = L.vol(f, s)
            if v > 0.01:
                bb = f.intersect(s).BoundingBox(); resid.append(dict(other=n[:60], vol=round(v, 2), bbox=[round(q, 1) for q in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]))
            elif n in pieces: gaps.append((n[:60], round(dist(f, s), 2)))
        walls = []                                                        # PETG left between the nut pockets and each STRUCT neighbour
        nt = SPC.nuts(x, y, zt).val()
        for n, s in near:
            if n in pieces and any(w in n for w in STRUCT):
                dn = dist(nt, s); walls.append((n[:60], round(dn - 0.15 - MS, 2), round(dn, 2)))   # nut-to-pocket 0.15 per side; relief gap M
        for cx, cz, rad, y0, y1 in CYL.get(site, []):                     # tool-access cylinder: PETG left between it and the nut pockets
            cy_ = cq.Solid.makeCylinder(rad, y1 - y0, cq.Vector(cx, y0, cz), cq.Vector(0, 1, 0)); dn = dist(nt, cy_)
            walls.append(('tool access cylinder r%.1f x %.0f z %.0f' % (rad, cx, cz), round(dn - 0.15, 2), round(dn, 2)))
        rv = sum(max(L.vol(b, s), 0) for n, s in near) - 0
        SPC._C3[site].update(scores={str(k): round(v, 2) for k, v in scores.items()}, relieved_from=pieces, residual=resid, gaps_after_relief=gaps, nut_walls=walls,
                             vol=round(f.Volume(), 1), L=round(zt - PT, 2))
        print(site, 'ang', best, 'clash0', round(scores[best], 1), 'reliefs', len(reliefs), 'resid', [(q['other'][:30], q['vol']) for q in resid], 'gaps', gaps, 'walls', walls, flush=True)
        json.dump(dict(sites=SPC._C3), open(OUTF, 'w'), indent=1)
    print('C3_DONE', flush=True)
if __name__ == '__main__': main()
