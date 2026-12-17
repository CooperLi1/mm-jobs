"""User 2026-11-30: can every cover screw actually be driven? Sweep a real driver body along each column / carriage cover fastener axis from its
head side: BIT d7 x 100 mm (3 mm hex bit / 1/4 holder; 6 mm for M8 key -> d10), then HAND/HANDLE envelope d30 for the next 100 mm.
Obstacles: every column part, the carriage sleeve parts, the lift (fixed + carriage at mid travel), the base enclosure. A hit by a part that is
installed LATER in the fitting order is fine (listed as 'later'); anything else is BLOCKED. Writes out/tool_sweep.json."""
import os, sys, json, numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
CV2 = os.path.join(os.path.dirname(HERE), 'carriage_v2'); sys.path.insert(0, CV2)
import g2 as G, scene2 as SC
L = col.L; BAR = (L.Z_MIN + L.Z_MAX) / 2
Mm = M.mech(); F = M.fixed()
obs = {}
for f in F:
    if f['P'] is None or f['mat'] in ('glow', 'led') or f['name'].startswith('WIFI'): continue
    obs['col ' + f['name'].split(' (')[0]] = M.samples(f['P'], f['T'], 2.0)
P, T = Mm['lift_fixed']; obs['lift fixed'] = M.samples(P, T, 2.0)
P, T = Mm['lift_moving']; obs['lift carriage'] = M.samples(P + [0, 0, BAR - Mm['bar0']], T, 2.0)
for n, k, P, T in Mm['base_enc']: obs['base ' + n] = M.samples(P, T, 3.0)
S = SC.sleeve('B')
for p in S['parts']: obs['cv2 ' + p['name'].split()[0]] = SC.samples(p['P'], p['T'], 2.0) + [0, 0, BAR]
for k, (P, T) in S['kit'].items(): obs['cv2 KIT_' + k] = SC.samples(P, T, 2.0) + [0, 0, BAR]
trees = {k: cKDTree(v) for k, v in obs.items() if len(v)}

def axis_hits(p, d, r, t0, t1):
    p = np.asarray(p, float); d = np.asarray(d, float) / np.linalg.norm(d); out = []
    mid = p + d * (t0 + t1) / 2; half = (t1 - t0) / 2
    for k, t in trees.items():
        idx = t.query_ball_point(mid, np.hypot(half, r) + 0.5)
        if not idx: continue
        Q = t.data[idx] - p; s = Q @ d; rr = np.linalg.norm(Q - np.outer(s, d), axis=1)
        m = (s >= t0) & (s <= t1) & (rr < r)
        if m.any(): out.append((k, round(float(s[m].min()), 1)))
    return sorted(out, key=lambda kv: kv[1])

FAST = []   # (name, head-top point, tool direction (away from the part), bit d, own parts to ignore, parts fitted AFTER it)
CB = col.CB; W = col.WRAP_TIES
for sg in (1, -1):
    for x, y in CB['screws']: FAST.append((f'H1 handle M5 ({x:g},{sg * y:g})', (x, sg * y, col.CZ1 + 5.3), (0, 0, 1), 7.0, ('col H1', 'col C2 crown', 'col C4'), ()))
    FAST.append((f'C8a bottom M5 ({sg * col.PANEL["screws_bot"][1]:g}, z 140)', (col.X1 + 4.0, sg * col.PANEL['screws_bot'][1], col.PANEL['screws_bot'][0]), (1, 0, 0), 7.0, ('col C8a', 'col C9'), ('cv2', 'col D1', 'col D2', 'col C1', 'base')))   # 2026-11-30: C8 is fitted BEFORE D1 (coordinator)
    for z in W['z']:
        for x in (W['x_rear'], W['x_front']):
            FAST.append((f'wrap tie M5 ({x:g},{sg * col.HY:g}, z {z:g})', (x, sg * (col.HY + 2.8), z), (0, sg, 0), 7.0, ('col C1', 'col D2'), ('cv2', 'base')))
    for x, y in col.DOCK_SCREWS:
        fz = col.FLOOR_Z if x < col.DOCK['x_n'] else col.DOCK['mid_z'] if x < col.DOCK['x_deep'] else col.DOCK['shallow_z']
        FAST.append((f'D1 M8 ({x:g},{sg * y:g})', (x, sg * y, fz + 4.4), (0, 0, 1), 10.0, ('col D1',), ('col C1', 'col D2', 'cv2', 'base')))   # C9 + C8 are now fitted before D1
    FAST.append((f'C9 clamp M8 (lift screw, y {sg * 80})', (52.7 + 8.0, sg * 80.0, 130.95), (1, 0, 0), 10.0, ('col C9', 'lift fixed'), ('col D1', 'col C8', 'col D2', 'col C1', 'cv2', 'base')))
    for x in (-20.0, 20.0):
        FAST.append((f'C4 cap-flange M8 (lift screw, x {x:g}, {"+" if sg > 0 else "-"}Y)', (x, sg * (CB['y_leg'][1] + 8.0), 1185.0), (0, sg, 0), 10.0, ('col C4', 'lift fixed'), ('col C1', 'col C2', 'col H1', 'col C3', 'col C4w')))
for sg_ in (1, -1):   # 2026-12-02 DFA: C1a rear-panel M5 (from behind, wrap fitted before the base rear band? fitted with the wrap on the bench / in place)
    for z in col.REAR_TIES['z']: FAST.append((f'C1a M5 ({sg_ * col.REAR_TIES["y"]:g}, z {z:g})', (col.X0 - 2.8, sg_ * col.REAR_TIES['y'], z), (-1, 0, 0), 7.0, ('col C1',), ('cv2', 'base')))
    for z in col.REAR_TIES['z']: FAST.append((f'C1a seam M5 ({sg_ * col.SPLIT["seam_y"]:g}, z {z:g})', (col.X0 - 2.8, sg_ * col.SPLIT['seam_y'], z), (-1, 0, 0), 7.0, ('col C1',), ('cv2', 'base')))
for zc in (() if col.TROUGH.get('deleted') else col.TROUGH['clips']):   # C7 M3 (before the wrap)
    FAST.append((f'C7 M3 (z {zc:g})', (col.TROUGH['scr_x'], col.TROUGH['y'][1] + 1.65, zc + col.TROUGH['scr_dz']), (0, 1, 0), 5.0, ('col C7',), ('col C1', 'col D2', 'cv2', 'base', 'col C8', 'col C2')))
if hasattr(col, 'C3'):   # 2026-12-03 C3 halves join M3 (2.0 key down the d6.4 counterbore from +y; fitted before the crown)
    for x, z in col.C3['join']: FAST.append((f'C3 join M3 ({x:g}, z {z:g})', (x, col.C3['head_y'] + 1.65, z), (0, 1, 0), 3.0, ('col C3',), ('col C2', 'cv2')))
for x, y in col.DOCK_HATCH['screws']:   # 2026-12-02 D1 service hatch (fuse access): SERVICE screws, everything fitted except the carriage (lift raised)
    fz = col.DOCK['mid_z'] if x < col.DOCK['x_deep'] else col.DOCK['shallow_z']
    FAST.append((f'D1h hatch M4 ({x:g},{y:g})', (x, y, fz + 2.2), (0, 0, 1), 6.0, ('col D1',), ('cv2',)))
for x, z in CB['rf_m4']: FAST.append((f'C4w M4 ({x:g}, z {z:g})', (x, col.RF_BRK['y'][0] + col.RF_BRK['t'] + 2.2, z), (0, 1, 0), 6.0, ('col C4w', 'col C4'), ('col C2', 'col H1')))
# carriage (carriage coords + BAR)
Z = lambda dz: BAR + dz; y0 = G.G1.GUS['y'][1]
for s in (1, -1):
    lbl = 'L' if s > 0 else 'R'
    for x, dz in G.SCREWS['SB_once']: FAST.append((f'SB{lbl} -> gusset M5 ({x:g}, dz {dz:g})', (x, s * (y0 + 4.83 + 2.75), Z(dz)), (0, s, 0), 7.0, ('cv2 SB', 'lift'), ('cv2 C', 'cv2 K', 'cv2 W', 'cv2 B', 'cv2 T', 'cv2 GP', 'cv2 TP')))
    for x, dz in G.SCREWS['collar_spine']: FAST.append((f'C{lbl} collar -> spine M5 ({x:g}, dz {dz:g})', (x, s * (G.CU['hy'] + 2.75), Z(dz)), (0, s, 0), 7.0, ('cv2 C', 'cv2 SB'), ()))
    for x, dz in G.SCREWS['rear_piece']: FAST.append((f'CB rear piece {lbl} M5 ({x:g}, dz {dz:g})', (x, s * (G.CU['hy'] + 2.75), Z(dz)), (0, s, 0), 7.0, ('cv2 CB', 'cv2 SB'), ()))
    for x, y in G.SCREWS['T']: FAST.append((f'TI {lbl} M5 ({x:g},{s * y:g})', (x, s * y, Z(G.ZT + 2.75)), (0, 0, 1), 7.0, ('cv2 TI', 'cv2 SB', 'cv2 FB'), ('cv2 B', 'cv2 TC', 'cv2 KIT_mast', 'cv2 KIT_camera')))
    for x, y in G.SCREWS['FB_once']: FAST.append((f'FB{lbl} foot M5 ({x:g},{s * y:g})', (x, s * y, Z(-35.17 + 2.75)), (0, 0, 1), 7.0, ('cv2 FB', 'lift'), ('cv2 TI', 'cv2 TC', 'cv2 B', 'cv2 W', 'cv2 K')))
    for x, y in G.SCREWS['wing']: FAST.append((f'W{lbl} wing M5 ({x:g},{s * y:g})', (x, s * y, Z(G.ZW - 2.75)), (0, 0, -1), 7.0, ('cv2 W', 'lift'), ('cv2 K', 'cv2 B')))
    for x, dz in G.SCREWS['keel']: FAST.append((f'K{lbl} keel M5 ({x:g}, dz {dz:g})', (x, s * (y0 + 0.5 + 4.0 + 2.75), Z(dz)), (0, s, 0), 7.0, ('cv2 K', 'lift'), ('cv2 B',)))
    for dz, yy in G.MAST['m8']: FAST.append((f'mast web M8 ({s * yy:g}, dz {dz:g})', (G.MAST['web_x1'] - G.MAST['t'] - 8.0, s * yy, Z(dz)), (-1, 0, 0), 10.0, ('cv2 KIT_mast', 'lift', 'col C8a', 'col C8b'), ('cv2 K', 'cv2 TI', 'cv2 TP')))   # accepted 2026-11-30: 6 mm short-arm L-key from the side (|y| 30..58 free = 28 >= 25 lateral room); the straight-driver line hits C8a at 130
    ft = G.MAST['foot']
    FAST.append((f'channel foot M8 ({ft["m8"][0]:g},{s * ft["m8"][1]:g})', (ft['m8'][0], s * ft['m8'][1], Z(G.MAST['t'] + 8.0)), (0, 0, 1), 10.0, ('cv2 KIT_mast', 'lift'), ('cv2 TI', 'cv2 TP', 'cv2 B', 'cv2 TC')))
res = []
for y_, z_ in G.MAST['br_m5']:   # 2026-12-01: 2 x M5 from BEHIND the web into the bracket-leg taps
    for s in (1, -1): FAST.append((f'camera bracket M4 from behind ({s * y_:g}, dz {z_:g})', (G.MAST['web_x1'] - G.MAST['t'] - 5.0, s * y_, Z(z_)), (-1, 0, 0), 7.0, ('cv2 KIT_bracket', 'cv2 KIT_mast', 'cv2 KIT_usb', 'col C8a', 'lift'), ()))   # accepted (2026-12-01): 2.5 mm hex L-key, 137 mm free behind the web (a 200 mm driver + handle reaches the column face)
for name, p, d, bd, own, later in FAST:
    hits = axis_hits(p, d, bd / 2, 0.0, 100.0) + [(k, t) for k, t in axis_hits(p, d, 15.0, 100.0, 200.0)]
    bl, lt = [], []
    for k, t in hits:
        if any(k.startswith(o) for o in own): continue
        (lt if any(k.startswith(l) for l in later) else bl).append((k, t))
    res.append(dict(fastener=name, blocked=bl[:4], later_only=lt[:4], status='BLOCKED' if bl else 'OK'))
    print(f"{'BLOCKED' if bl else 'ok':8s} {name:48s} {bl[:3]}  later: {[k for k, _ in lt[:3]]}", flush=True)
json.dump(res, open(os.path.join(HERE, 'out', 'tool_sweep.json'), 'w'), indent=1)
print('BLOCKED total', sum(r['status'] == 'BLOCKED' for r in res), 'of', len(res))
