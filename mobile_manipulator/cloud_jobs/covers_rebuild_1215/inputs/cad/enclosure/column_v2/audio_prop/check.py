"""Exact OCC clearance / overlap checks of the audio proposal. Writes out/check.json + prints a table. Light (small BREPs only)."""
import os, sys, json, time, math
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prop as A
t0 = time.time()
def sh(o): return o.val() if hasattr(o, 'val') else o
def comp(lst): return cq.Compound.makeCompound([sh(o) for o in lst])
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); return d.Value() if d.IsDone() else float('nan')
def ivol(a, b):
    try:
        r = cq.Workplane('XY').add(sh(a)).intersect(cq.Workplane('XY').add(sh(b))).val(); return float(r.Volume())
    except Exception as e: return float('nan')
def mv(o, dz): return sh(o).translate(cq.Vector(0, 0, dz))
R = {}; rows = []
def rec(group, a, b, d, v=None, need=None, note=''):
    ok = None if need is None else bool(d >= need - 1e-6)
    rows.append(dict(group=group, a=a, b=b, dist=round(d, 3), vol=None if v is None else round(v, 3), need=need, ok=ok, note=note))
    print(f"{group:10s} {a:14s} {b:22s} dist {d:8.3f}" + (f" vol {v:9.3f}" if v is not None else '') + (f"  need {need} {'OK' if ok else 'FAIL'}" if need is not None else '') + ('  ' + note if note else ''), flush=True)

crown0 = A.load('col_crown'); crownA, _ = A.crown_mod('A'); crownB, nperf = A.crown_mod('B')
for k, c in (('A', crownA), ('B', crownB)):
    s = c.val(); R['crown_' + k] = dict(valid=bool(s.isValid()), solids=len(s.Solids()), vol=round(s.Volume(), 1), dvol=round(s.Volume() - crown0.val().Volume(), 1))
    print('crown', k, R['crown_' + k], flush=True)
R['perf_holes'] = nperf
N = A.new_parts(); N['screws_mic'] = comp(N['screws_mic']); N['screws_spk'] = comp(N['screws_spk'])
brd = sh(N['board']); sol = brd.Solids(); pcb = max(sol, key=lambda s: s.Volume()); comps = comp([s for s in sol if s is not pcb])
R['board_solids'] = len(sol); R['pcb_bbox'] = [round(v, 2) for v in (pcb.BoundingBox().xmin, pcb.BoundingBox().xmax, pcb.BoundingBox().ymin, pcb.BoundingBox().ymax, pcb.BoundingBox().zmin, pcb.BoundingBox().zmax)]
print('pcb bbox', R['pcb_bbox'], 'board parts lowest z', round(brd.BoundingBox().zmin, 2), 'highest', round(brd.BoundingBox().zmax, 2), flush=True)
ref = {k: A.load(k) for k in ('col_C2s_a', 'col_C2s_b', 'col_C2f', 'col_C2r', 'col_C2rw', 'col_C4_pY', 'col_C4_mY', 'col_C4w', 'col_H1', 'col_LED', 'col_COAX', 'col_C3a', 'col_C3b')}
lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
keys = ('cup', 'driver', 'spk_gasket', 'screws_spk', 'tray', 'board', 'mic_gaskets', 'screws_mic', 'usb_plug')
# the vendor board has 100+ detailed solids: against far parts (column, lift, antennas, button, lift-off) use its ENVELOPE (conservative):
# a disc R 53 over the full part height + the real PCB outline is inside it. The real solids are used against the crown, tray and gaskets.
bb_ = brd.BoundingBox(); N['board_env'] = A.cyl_z(A.MIC["cx"], A.MIC["cy"], 53.0, bb_.zmin, bb_.zmax)
R['board_env'] = dict(r=53.0, z=[round(bb_.zmin, 2), round(bb_.zmax, 2)], rmax_real=round(max(math.hypot(x, y) for x in (bb_.xmin, bb_.xmax) for y in (bb_.ymin, bb_.ymax)), 2))
far = tuple('board_env' if k == 'board' else k for k in keys)

# 0. every new cut / boss EXISTS where intended (point probes on the modified crown solids; LESSONS F12 / F40)
def inside(c, pt): return bool(c.val().isInside(cq.Vector(*pt), 1e-4))
x1 = A.SPK['x'] + A.GRILLE['pitch'] / 2; zc = A.SPK['z']; bx, bz = A.wall_boss_pts()[2]; lx, ly = A.lug_pts()[0]; px, py = A.MIC['ports'][0]
probes = [('A live slot open through the wall (mid-wall)', crownA, (x1, -150.75, zc), False), ('A live slot open at the inner face', crownA, (x1, -149.6, zc), False),
          ('A web between slots is solid', crownA, (A.SPK['x'], -150.75, zc), True),
          ('A dummy slot is cut 1 mm', crownA, (x1, 151.5, zc), False), ('A dummy slot skin behind it is solid', crownA, (x1, 150.5, zc), True),
          ('B perf hole open through the wall', crownB, (A.SPK['x'], -150.75, zc), False), ('B dummy hole skin is solid', crownB, (A.SPK['x'], 150.5, zc), True),
          ('roof mic port open (mid-roof)', crownA, (px, py, A.CZ1 - 1.25), False), ('roof solid beside the port', crownA, (px + 6.0, py, A.CZ1 - 1.25), True),
          ('wall boss solid', crownA, (bx + 2.6, A.WALL_IN + 6.0, bz), True), ('wall boss pilot open', crownA, (bx, A.WALL_IN + 6.0, bz), False),
          ('wall skin behind the pilot solid', crownA, (bx, -150.75, bz), True),
          ('roof boss solid', crownA, (lx + 3.0, ly, 1353.0), True), ('roof boss pilot open', crownA, (lx, ly, 1353.0), False),
          ('roof skin over the pilot solid', crownA, (lx, ly, A.CZ1 - 1.0), True)]
R['probes'] = []
for nm, c, pt, want in probes:
    got = inside(c, pt); R['probes'].append(dict(name=nm, pt=pt, want_solid=want, got_solid=got, ok=got == want))
    print(f"probe      {nm:45s} at {tuple(round(v, 2) for v in pt)} solid={got} want={want} {'OK' if got == want else 'FAIL'}", flush=True)
# 1. new parts vs the ORIGINAL crown shell (free clearance to the skin) and overlap with the modified crown
for k in keys:
    d = dist(N[k], crown0); v = ivol(N[k], crownA) if k not in ('screws_mic', 'screws_spk') else None
    need = dict(cup=2.0, driver=0.5, tray=0.5, board=0.5, usb_plug=0.5).get(k)
    rec('crown', k, 'crown shell (orig)', d, v, need, 'vol = overlap with the modified crown (must be 0)' if v is not None else 'threads engage the bosses by design')
# 2. new parts vs every other column part and the lift top solids (static)
for k in far:
    for rk, rs in ref.items():
        d = dist(N[k], rs)
        if d < 25.0: rec('column', k, rk, d, ivol(N[k], rs) if d < 1e-6 else None, 0.5)
    d = dist(N[k], lift); rec('lift5.3d', k, 'lift top solids', d, ivol(N[k], lift) if d < 1e-6 else None, 0.5)
# crown bosses (new crown material) vs column / lift
bos = A.wall_bosses().union(A.roof_bosses())
for rk, rs in list(ref.items()) + [('lift top solids', lift)]:
    d = dist(bos, rs)
    if d < 25.0: rec('bosses', 'crown bosses', rk, d, None, 0.5)
# 3. new parts vs each other
pairs = [('cup', 'driver'), ('cup', 'spk_gasket'), ('cup', 'tray'), ('cup', 'board_env'), ('driver', 'spk_gasket'), ('tray', 'usb_plug'), ('tray', 'mic_gaskets'), ('board', 'mic_gaskets'), ('cup', 'usb_plug'), ('driver', 'board_env')]
for a, b in pairs: rec('own', a, b, dist(N[a], N[b]), ivol(N[a], N[b]))
rec('own', 'tray', 'board PCB', dist(N['tray'], pcb), ivol(N['tray'], pcb), None, 'pads carry the PCB (contact), rim 0.6 radial')
rec('own', 'tray', 'board components', dist(N['tray'], comps), ivol(N['tray'], comps), 0.5)
rec('own', 'screws_mic', 'board PCB', dist(N['screws_mic'], pcb), None, 2.0)
rec('own', 'roof bosses', 'board PCB', dist(A.roof_bosses(), pcb), None, 2.0)
rec('own', 'wall bosses', 'cup', dist(A.wall_bosses(), N['cup']), ivol(A.wall_bosses(), N['cup']), None, 'ear faces sit on the boss tips (contact)')
rec('own', 'wall bosses', 'driver', dist(A.wall_bosses(), N['driver']), None, 2.0)
rec('own', 'mic ports', 'speaker centre', math.dist((A.SPK['x'], -A.CHY, A.SPK['z']), (-33.0, -33.0, A.CZ1)), None, 100.0, 'straight line, nearest roof port to the grille centre')
# 4. antennas (metal >= 15 mm) and the possible soft-power button volume (+2 mm)
for an, ab in (('ANT1 (+Y wall)', A.ant_box(A.ANT1)), ('ANT2 (front wall)', A.ant_box(A.ANT2))):
    for k in ('driver', 'board_env', 'screws_spk', 'screws_mic', 'usb_plug'): rec('antenna', k, an, dist(N[k], ab), None, 15.0)
kb = A.button_keepout()
for k in far: rec('button', k, 'soft-power keep-out', dist(N[k], kb), None, 0.0)
rec('button', 'crown bosses', 'soft-power keep-out', dist(bos, kb), None, 0.0)
old_core = A.box((-96.0, -43.8), (-112.0, -41.5), (1280.0, 1300.0)); old_mic = A.cyl_z(-62.0, -45.0, 40.0, 1347.0, 1357.5)
rec('button', 'OLD rev1.6 core', 'soft-power keep-out', dist(old_core, kb), ivol(old_core, kb), None, 'old AUDIO.md rev 1.6 core-board zone')
rec('button', 'OLD rev1.6 mic', 'soft-power keep-out', dist(old_mic, kb), None, None, 'old AUDIO.md rev 1.6 mic keep-out')
# 5. crown lift-off: everything carried by the crown rises; fixed = lift, C4, C4w, shrouds, bezel, coax
unit = comp([N[k] for k in far] + [bos]); fixed = comp([ref[k] for k in ('col_C2f', 'col_C2r', 'col_C2rw', 'col_C4_pY', 'col_C4_mY', 'col_C4w', 'col_COAX', 'col_C3a', 'col_C3b')] + [lift])
sweep = []
for dz in range(0, 121, 5):
    d = dist(mv(unit, float(dz)), fixed); sweep.append((dz, round(d, 3)))
print('crown lift-off sweep (dz, min distance):', sweep, flush=True)
R['liftoff_sweep'] = sweep; R['liftoff_min'] = min(d for _, d in sweep)
R['rows'] = rows; R['fails'] = [r for r in rows if r['ok'] is False] + [q for q in R['probes'] if not q['ok']]
R['cup_volume_L'] = [round(v, 4) for v in A.cup_net_volume()]
R['params'] = dict(SPK=A.SPK, CUP=A.CUP, MIC={k: v for k, v in A.MIC.items()}, TRAY=A.TRAY, Z_COMP=A.Z_COMP, Z_PORT=A.Z_PORT, lugs=A.lug_pts(), wall_bosses=A.wall_boss_pts())
R['time'] = time.strftime('%Y-%m-%d %H:%M:%S'); R['lift_ref'] = json.load(open(os.path.join(A.REF, 'ref.json')))['lift']['md5']
json.dump(R, open(os.path.join(HERE, 'out', 'check.json'), 'w'), indent=1, default=str)
print('FAILS', len(R['fails']), [(r.get('a', r.get('name')), r.get('b'), r.get('dist')) for r in R['fails']], 'lift-off min', R['liftoff_min'], round(time.time() - t0), 's')
