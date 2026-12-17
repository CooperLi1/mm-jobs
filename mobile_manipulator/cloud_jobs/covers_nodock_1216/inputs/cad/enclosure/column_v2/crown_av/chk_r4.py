"""Exact OCC checks of the merged crown (audio look A + soft power switch + connector holder). Runs on the second Mac only.
Writes out/check_<TAG>.json, out/tess_<TAG>.pkl (meshes for the local renderer) and out/step_<TAG>/*.step. usage: chk_r1.py <model module> <TAG>"""
import os, sys, json, time, math, pickle, hashlib, importlib
import numpy as np
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD, TAG = sys.argv[1], sys.argv[2]
C = importlib.import_module(MOD); A = C.A
COLDIR = os.path.dirname(HERE); CAD = os.path.dirname(os.path.dirname(COLDIR))
OUT = os.path.join(HERE, 'out'); os.makedirs(os.path.join(OUT, 'step_' + TAG), exist_ok=True)
t0 = time.time()
def sh(o): return o.val() if hasattr(o, 'val') else o
def comp(lst): return cq.Compound.makeCompound([sh(o) for o in lst])
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); return d.Value() if d.IsDone() else float('nan')
def ivol(a, b):
    try: return float(cq.Workplane('XY').add(sh(a)).intersect(cq.Workplane('XY').add(sh(b))).val().Volume())
    except Exception: return float('nan')
def mv(o, dz): return sh(o).translate(cq.Vector(0, 0, dz))
def bbl(s): b = sh(s).BoundingBox(); return [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
R = dict(tag=TAG, module=MOD, time=time.strftime('%Y-%m-%d %H:%M:%S')); rows = []; fails = []
def rec(group, a, b, d, v=None, need=None, note=''):
    ok = None if need is None else bool(d >= need - 1e-6)
    if v is not None and v > 0.05 and 'by design' not in note: ok = False
    rows.append(dict(group=group, a=a, b=b, dist=round(d, 3), vol=None if v is None else round(v, 3), need=need, ok=ok, note=note))
    if ok is False: fails.append(rows[-1])
    print(f"{group:9s} {a:15s} {b:24s} dist {d:8.3f}" + (f" vol {v:9.3f}" if v is not None else '') + (f"  need {need} {'OK' if ok else 'FAIL'}" if need is not None else (' FAIL' if ok is False else '')) + ('  ' + note if note else ''), flush=True)
def flag(name, ok, info=''):
    print(f"check     {name:60s} {'OK' if ok else 'FAIL'}  {info}", flush=True)
    R.setdefault('flags', []).append(dict(name=name, ok=bool(ok), info=str(info)))
    if not ok: fails.append(dict(a=name, b=info))

# ------------------------------------------------------------------ 0. crown solid + reconciliation with the Onshape export
crown0 = A.load('col_crown'); crownA = A.crown_mod('A')[0]; crown = C.crown('A')
for k, c in (('col.py (ref brep)', crown0), ('audio look A', crownA), ('audio + switch + holder bosses', crown)):
    s = c.val(); print('crown', k, dict(valid=bool(s.isValid()), solids=len(s.Solids()), vol=round(s.Volume(), 1)), flush=True)
s = crown.val(); R['crown'] = dict(valid=bool(s.isValid()), solids=len(s.Solids()), vol=round(s.Volume(), 1), dvol_vs_col=round(s.Volume() - crown0.val().Volume(), 1), dvol_vs_audio=round(s.Volume() - crownA.val().Volume(), 1))
flag('modified crown valid, one solid', s.isValid() and len(s.Solids()) == 1, R['crown'])
osp = os.path.join(CAD, 'assembly', 'onshape_param', 'encl', 'gate_tools', 'os_C2_crown.step')
try:
    sol = []
    for o in cq.importers.importStep(osp).vals(): sol += o.Solids()
    oc = max(sol, key=lambda q: q.Volume()); c0 = crown0.val()
    a_b = c0.cut(oc); b_a = oc.cut(c0)
    def pieces(x): return sorted([(round(q.Volume(), 1), bbl(q)) for q in x.Solids()], reverse=True)[:8]
    R['onshape_ref'] = dict(file=osp, md5=hashlib.md5(open(osp, 'rb').read()).hexdigest(), mtime=time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(osp))),
                            vol_onshape=round(oc.Volume(), 1), vol_col=round(c0.Volume(), 1), col_minus_onshape=round(a_b.Volume(), 1), onshape_minus_col=round(b_a.Volume(), 1),
                            col_only_pieces=pieces(a_b), onshape_only_pieces=pieces(b_a), bbox_onshape=bbl(oc), bbox_col=bbl(c0))
    print('onshape reference', json.dumps(R['onshape_ref'], indent=1), flush=True)
    # do the Onshape-vs-col differences touch any NEW feature? (distance from the difference solids to each new crown feature)
    newfeat = dict(sw_pad=C.sw_pad(), sw_hole=C.sw_hole(), ch_bosses=C.ch_bosses(), wall_bosses=A.wall_bosses(), roof_bosses=A.roof_bosses(), grille_live=A.slot_field(-1, A.T_CROWN + 0.5), vent_left=C.vent_left(), roof_cuts=A.roof_cuts())
    dif = comp([q for q in list(a_b.Solids()) + list(b_a.Solids()) if q.Volume() > 0.5])
    R['onshape_ref']['diff_to_new_features'] = {k: round(dist(v, dif), 2) for k, v in newfeat.items()}
    print('distance from the col/Onshape difference solids to each new feature:', R['onshape_ref']['diff_to_new_features'], flush=True)
    # and the same new features applied to the ONSHAPE crown give a valid single solid?
    oc_mod = C.crown('A', base=cq.Workplane('XY').add(oc)).val()
    R['onshape_ref']['features_on_onshape_crown'] = dict(valid=bool(oc_mod.isValid()), solids=len(oc_mod.Solids()), dvol=round(oc_mod.Volume() - oc.Volume(), 1))
    # LESSONS O129: compare LOCAL volumes (added = mod - base, removed = base - mod) on each base, not differences of whole-part volumes
    cm = crown.val(); loc = {}
    for nm_, b_, m_ in (('col', c0, cm), ('onshape', oc, oc_mod)):
        ad_ = m_.cut(b_).Volume(); rm_ = b_.cut(m_).Volume(); loc[nm_] = dict(added=round(ad_, 2), removed=round(rm_, 2), net=round(ad_ - rm_, 2))
    R['onshape_ref']['local_volumes'] = loc; print('local added / removed volumes:', json.dumps(loc), flush=True)
    flag('new features on the Onshape-export crown: valid, one solid, same local added / removed volume as on col.py (+-1 mm3 each)',
         oc_mod.isValid() and len(oc_mod.Solids()) == 1 and abs(loc['col']['added'] - loc['onshape']['added']) < 1.0 and abs(loc['col']['removed'] - loc['onshape']['removed']) < 1.0, loc)
    OSC = cq.Workplane('XY').add(oc_mod)
except Exception as e:
    print('onshape reference FAILED', repr(e), flush=True); R['onshape_ref'] = dict(error=repr(e)); OSC = None; flag('Onshape reference crown readable', False, repr(e))

# ------------------------------------------------------------------ parts
N = C.new_parts()
for k in ('screws_mic', 'screws_spk', 'screws_ch', 'screws_amp',): N[k] = comp(N[k])
brd = sh(N['board']); sol = brd.Solids(); pcb = max(sol, key=lambda q: q.Volume()); comps = comp([q for q in sol if q is not pcb])
bb_ = brd.BoundingBox(); N['board_env'] = A.cyl_z(A.MIC['cx'], A.MIC['cy'], 53.0, bb_.zmin, bb_.zmax)
ref = {k: A.load(k) for k in ('col_C2s_a', 'col_C2s_b', 'col_C2f', 'col_C2r', 'col_C2rw', 'col_C4_pY', 'col_C4_mY', 'col_C4w', 'col_H1', 'col_LED', 'col_COAX', 'col_C3a', 'col_C3b')}
lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
R['lift_ref_md5'] = json.load(open(os.path.join(A.REF, 'ref.json')))['lift']['md5']
carried = [k if k != 'board' else 'board_env' for k in C.CROWN_CARRIED]; colside = list(C.COLUMN_SIDE)
allk = carried + colside
for k in C.PRINTS:
    q = sh(N[k]); R.setdefault('prints', {})[k] = dict(valid=bool(q.isValid()), solids=len(q.Solids()), vol_cm3=round(q.Volume() / 1e3, 2), bbox=bbl(q))
    flag(f'print {k} valid, one solid', q.isValid() and len(q.Solids()) == 1, R['prints'][k])
    cq.exporters.export(cq.Workplane('XY').add(q), os.path.join(OUT, 'step_' + TAG, k + '.step'))
cq.exporters.export(crown, os.path.join(OUT, 'step_' + TAG, 'C2_crown_av.step'))

# ------------------------------------------------------------------ 1. feature probes (LESSONS F12 / F40)
def inside(c, pt): return bool(sh(c).isInside(cq.Vector(*pt), 1e-4))
S = C.SW; (by, bz) = C.CH['scr'][0]; x1 = A.SPK['x'] + A.GRILLE['pitch'] / 2; zc = A.SPK['z']; wx, wz = A.wall_boss_pts()[2]; lx, ly = A.lug_pts()[0]; px, py = A.MIC['ports'][0]
probes = [('switch hole open mid-wall', (C.X_OUT + 1.25, S['y'], S['z']), False), ('switch hole open through the pad', (C.X_PAD - 0.5, S['y'] + 5.0, S['z']), False),
          ('switch pad solid at the nut seat (r 12)', (C.X_PAD - 0.4, S['y'], S['z'] + 12.0), True), ('wall beside the pad is plain 2.5 (air at r 19 inside)', (C.X_IN + 0.5, S['y'], S['z'] + 19.0), False),
          ('wall solid beside the hole (r 11)', (C.X_OUT + 1.25, S['y'], S['z'] + 11.0), True),
          ('holder boss solid', (C.XB - 4.0, by + 2.6, bz), True), ('holder boss pilot open', (C.XB - 4.0, by, bz), False), ('wall skin behind the holder pilot solid', (C.X_OUT + 1.25 if by > -108 else C.X_OUT + 2.3, by, bz), True),
          ('holder boss 2 solid', (C.XB - 4.0, C.CH['scr'][1][0] + 2.6, C.CH['scr'][1][1]), True), ('holder boss 2 pilot open', (C.XB - 4.0, C.CH['scr'][1][0], C.CH['scr'][1][1]), False),
          ('wall skin behind holder pilot 2 solid', (C.X_OUT + 1.25, C.CH['scr'][1][0], C.CH['scr'][1][1]), True),
          ('A live slot open through the wall', (x1, -150.75, zc), False), ('A web between slots solid', (A.SPK['x'], -150.75, zc), True),
          ('left vent slot open mid-wall', (x1, 150.75, zc), False), ('left vent slot open at the inner face', (x1, 149.6, zc), False), ('left vent web between slots solid', (A.SPK['x'], 150.75, zc), True),
          ('left vent slot open at its top end', (x1, 150.75, zc + 18.0), False), ('wall solid above the left vent', (x1, 150.75, zc + 22.0), True),
          ('roof mic port open', (px, py, A.CZ1 - 1.25), False), ('roof solid beside the port', (px + 6.0, py, A.CZ1 - 1.25), True),
          ('cup wall boss solid', (wx + 2.6, A.WALL_IN + 6.0, wz), True), ('cup wall boss pilot open', (wx, A.WALL_IN + 6.0, wz), False), ('wall skin behind the cup pilot solid', (wx, -150.75, wz), True),
          ('roof boss solid', (lx + 3.0, ly, 1353.0), True), ('roof boss pilot open', (lx, ly, 1353.0), False), ('roof skin over the pilot solid', (lx, ly, A.CZ1 - 1.0), True)]
R['probes'] = []
for nm, pt, want in probes:
    for tag_, cc in (('col', crown), ('onshape', OSC)):
        if cc is None: continue
        got = inside(cc, pt); R['probes'].append(dict(name=nm, on=tag_, pt=[round(v, 2) for v in pt], want=want, got=got))
        if got != want: fails.append(dict(a='probe ' + nm, b=tag_))
        print(f"probe     [{tag_:7s}] {nm:52s} at {tuple(round(v, 2) for v in pt)} solid={got} want={want} {'OK' if got == want else 'FAIL'}", flush=True)
# skin left behind each holder pilot (ray from the pilot end to the outside)
R['holder_pilot_end_x'] = C.XC - C.SCR25['L'] - 1.0

# ------------------------------------------------------------------ 2. new parts vs crown shell, column parts, lift (static)
need_crown = dict(cup=0.5, driver=0.5, tray=0.5, board=0.5, usb_plug=0.5, ch_base=2.0, ch_cap=2.0, usb_a_plug=2.0, usb_a_socket=2.0, mf_plug=2.0, mf_receptacle=2.0, amp_base=0.5, amp_cap=0.5, amp_board=0.5, amp_env=0.5, aux_plug=0.5, mf2_plug=2.0, mf2_receptacle=2.0, iso_env=2.0)
for k in list(C.CROWN_CARRIED) + colside:
    isscr = k.startswith('screws') or k in ('sw_head', 'sw_body', 'sw_nut', 'spk_gasket', 'mic_gaskets')
    d = dist(N[k], crown); v = None if k.startswith('screws') else ivol(N[k], crown)
    note = 'by design: seated in / on the crown' if isscr or k in ('ch_base',) else ''
    if k == 'ch_base': note = 'by design: back face on the 2 boss tips (contact)'
    if k in ('cup', 'tray'):      # seated on their crown bosses (contact by design): distance is taken to the crown WITHOUT the new bosses, overlap to the modified crown
        rec('crown', k, 'crown shell (col.py, no new bosses)', dist(N[k], crown0), v, need_crown.get(k), 'seated on its bosses; vol = overlap with the modified crown (must be 0)')
        continue
    rec('crown', k, 'modified crown', d, v, None if note else need_crown.get(k), note)
for k in allk:
    for rk, rs in list(ref.items()) + [('lift 5.3d top solids', lift)]:
        d = dist(N[k], rs)
        if d < 30.0 or rk.startswith('lift'): rec('fixed', k, rk, d, ivol(N[k], rs) if d < 1e-6 else None, 0.5 if d < 2.0 else 2.0)
newcrown = comp([C.sw_pad(), C.ch_bosses(), A.wall_bosses(), A.roof_bosses()])
for rk, rs in list(ref.items()) + [('lift 5.3d top solids', lift)]:
    d = dist(newcrown, rs)
    if d < 30.0 or rk.startswith('lift'): rec('fixed', 'new crown bosses', rk, d, None, 2.0)

# left vent (r3): what sits behind the open slots, and how far (information; >= 2.0 asked so nothing can be touched through a 2.5 slot edge)
vent = C.vent_left()
for rk, rs in list(ref.items()) + [('lift 5.3d top solids', lift)]:
    d = dist(vent, rs)
    if d < 60.0: rec('vent', 'left vent slots', rk, d, None, 2.0)
for k in allk:
    d = dist(vent, N[k])
    if d < 60.0: rec('vent', 'left vent slots', k, d, None, 2.0)
for an, ab in (('ANT1 (+Y wall)', A.ant_box(A.ANT1)), ('ANT2 (front wall)', A.ant_box(A.ANT2))): rec('vent', 'left vent slots', an, dist(vent, ab), None, 2.0, 'plastic removed only; no metal added')
R['vent'] = dict(open_area_mm2=round(A.GRILLE['n'] * (A.GRILLE['w'] * (A.GRILLE['h'] - A.GRILLE['w']) + math.pi * (A.GRILLE['w'] / 2) ** 2), 1), z=(A.SPK['z'] - A.GRILLE['h'] / 2, A.SPK['z'] + A.GRILLE['h'] / 2))
print('vent', R['vent'], flush=True)

# ------------------------------------------------------------------ 3. all pairs among the new parts (P46: volume overlap must be 0) + min distances
contact = {frozenset(p) for p in (('cup', 'driver'), ('driver', 'spk_gasket'), ('board', 'mic_gaskets'), ('tray', 'board'), ('ch_base', 'ch_cap'), ('ch_base', 'usb_a_plug'), ('ch_base', 'mf_plug'),
                                  ('ch_cap', 'mf_plug'), ('ch_cap', 'usb_a_plug'), ('usb_a_plug', 'usb_a_socket'), ('mf_plug', 'mf_receptacle'), ('sw_head', 'sw_body'), ('sw_body', 'sw_nut'), ('board', 'usb_plug'),
                                  ('screws_ch', 'ch_cap'), ('screws_ch', 'ch_base'), ('screws_mic', 'tray'), ('screws_spk', 'cup'), ('ch_base', 'usb_a_socket'), ('ch_base', 'mf_receptacle'),
                                  ('cup', 'amp_base'), ('amp_base', 'amp_cap'), ('amp_base', 'amp_board'), ('amp_cap', 'amp_board'), ('amp_board', 'amp_env'), ('amp_base', 'amp_env'), ('screws_amp', 'amp_cap'), ('screws_amp', 'amp_base'), ('screws_amp', 'cup'),
                                  ('ch_base', 'mf2_plug'), ('ch_cap', 'mf2_plug'), ('mf2_plug', 'mf2_receptacle'), ('ch_base', 'mf2_receptacle'), ('amp_cap', 'iso_env'), ('screws_amp', 'iso_env'), ('amp_cap', 'amp_env'), ('board', 'aux_plug'))}
real = list(C.CROWN_CARRIED) + colside
for i, a in enumerate(real):
    for b in real[i + 1:]:
        d = dist(N[a], N[b])
        if d > 25.0: continue
        v = ivol(N[a], N[b]) if d < 1e-6 else 0.0; c_ = frozenset((a, b)) in contact
        scr = (a.startswith('screws') or b.startswith('screws'))
        if c_ and scr: rec('own', a, b, d, None, None, 'by design: screw in its clearance hole / head on its seat')
        elif c_: rec('own', a, b, d, v, None, 'touching pair (contact), overlap must be 0')
        else: rec('own', a, b, d, v, 0.5)
rec('own', 'tray', 'board components', dist(N['tray'], comps), ivol(N['tray'], comps), 0.5)

# ------------------------------------------------------------------ 4. switch: keep-out, wrench, e-stop distance; harness zones; antennas
ko = C.sw_keepout(); wr = C.sw_wrench()
for k in real:
    if k.startswith('sw_'): continue
    rec('switch', k, 'S2 keep-out d28 to x %.1f' % C.X_KO1, dist(N[k], ko), None, 2.0)
for rk, rs in list(ref.items()) + [('lift 5.3d top solids', lift)]:
    d = dist(ko, rs)
    if d < 40.0 or rk.startswith('lift'): rec('switch', 'S2 keep-out', rk, d, None, 2.0)
rec('switch', 'S2 nut wrench d32', 'holder + its bosses', dist(wr, comp([N['ch_base'], N['ch_cap'], C.ch_bosses()])), None, 0.5, 'ring spanner / socket over the nut with the holder fitted')
rec('switch', 'S2 keep-out', 'crown (walls, bay, shelf)', dist(C.cyl_x(C.SW['y'], C.SW['z'], C.SW['ko_d'] / 2, C.X_PAD + C.SW['nut_t'], C.X_KO1), crown), None, 2.0, 'keep-out taken from the back of the nut inward; vs the MODIFIED crown incl. holder bosses')
import numpy as _np
est = [q for q in lift.Solids() if abs(q.BoundingBox().xmin + 134.05) < 0.2]      # e-stop head (bbox x -134.05..-96.94 in ref.json, solid 25)
if est: rec('switch', 'S2 head', 'e-stop head (lift)', dist(N['sw_head'], est[0]), None, 50.0, 'finger separation')
for an, ab in (('ANT1 (+Y wall)', A.ant_box(A.ANT1)), ('ANT2 (front wall)', A.ant_box(A.ANT2))):
    for k in ('driver', 'board_env', 'screws_spk', 'screws_mic', 'usb_plug', 'sw_body', 'usb_a_plug', 'usb_a_socket', 'screws_ch'): rec('antenna', k, an, dist(N[k], ab), None, 15.0)
for zn, zb in C.ZONES.items():
    zs = A.box(*zb['box'])
    for k in real:
        if k in zb.get('allow', ()): continue
        d = dist(N[k], zs)
        if d < 10.0: rec('zone', k, zn, d, ivol(N[k], zs) if d < 1e-6 else None, 0.0)
    for rk, rs in list(ref.items()) + [('lift 5.3d top solids', lift), ('modified crown', crown)]:
        d = dist(zs, rs)
        if d < 10.0: rec('zone', zn, rk, d, ivol(zs, rs) if d < 1e-6 else None, 0.0)
# USB lead inside the crown: tube along the route, exact distances
tube, Lr, Rmin = C.usb_route()
R['usb_route'] = dict(length=round(Lr, 1), r_min=Rmin, d=C.USBA['cable_d'])
for k in real:
    if k in ('usb_plug', 'usb_a_plug', 'ch_base', 'ch_cap'): continue
    d = dist(N[k], tube)
    if d < 15.0: rec('usb lead', k, 'USB lead tube d%.1f' % C.USBA['cable_d'], d, None, 2.0)
for k in ('ch_base', 'ch_cap'): rec('usb lead', k, 'USB lead tube (leaves through the lip slot)', dist(N[k], tube), None, 0.5)
for rk, rs in list(ref.items()) + [('lift 5.3d top solids', lift)]:
    d = dist(tube, rs)
    if d < 15.0: rec('usb lead', 'USB lead tube', rk, d, None, 2.0)
rec('usb lead', 'USB lead tube', 'modified crown', dist(tube, crown), ivol(tube, crown), 0.5)

# ------------------------------------------------------------------ 5. tool access: a d6.5 x 120 driver behind every screw head, crown on the bench (crown + everything fitted BEFORE that screw)
def tool(p, d, L=120.0, r=3.25, off=2.0):
    w = cq.Workplane(cq.Plane(origin=tuple(p[i] - d[i] * off for i in range(3)), xDir=(1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0), normal=tuple(-v for v in d)))
    return w.circle(r).extrude(L)
order = ['sw', 'mic', 'spk', 'ch']          # assembly order (section ASSEMBLY): switch, mic tray, speaker cup, holder
fitted = dict(sw=['sw_head', 'sw_body', 'sw_nut'], mic=['tray', 'board', 'mic_gaskets', 'screws_mic', 'usb_plug'], spk=['cup', 'driver', 'spk_gasket', 'screws_spk', 'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'screws_amp', 'iso_env'], ch=['ch_base', 'ch_cap', 'usb_a_plug', 'mf_plug', 'mf2_plug', 'screws_ch'])   # the amplifier is screwed to the cup on the bench; the isolator body is tied on after its plate
scr = dict(mic=[((x, y, A.TRAY['lug_z'][0] - A.SCR['head_h']), (0, 0, 1)) for x, y in A.lug_pts()],
           spk=[((x, A.WALL_IN + A.CUP['boss_l'] + A.CUP['ear_t'] + A.SCR['head_h'], z), (0, -1, 0)) for x, z in A.wall_boss_pts()],
           ch=[((C.XC + C.SCR25['head_h'], y, z), (-1, 0, 0)) for y, z in C.CH['scr']])
for step in ('mic', 'spk', 'ch'):
    before = [k for s_ in order[:order.index(step)] for k in fitted[s_]] + [k for k in fitted[step] if not k.startswith('screws')]
    obst = comp([crown] + [N[k] for k in before])
    for i, (p, d) in enumerate(scr[step]):
        tl = tool(p, d); dd = dist(tl, obst)
        rec('tool', f'{step} screw {i + 1}', 'd6.5 x 120 driver path', dd, ivol(tl, obst) if dd < 1e-6 else 0.0, 0.5, 'obstacles: crown + parts fitted before / with this step')
# every screw also reachable for SERVICE with everything fitted (cup and holder screws; tray screws from below)
obst_all = comp([crown] + [N[k] for k in real if not k.startswith('screws')])
for step in ('mic', 'spk', 'ch'):
    for i, (p, d) in enumerate(scr[step]):
        tl = tool(p, d); dd = dist(tl, obst_all); rec('tool-svc', f'{step} screw {i + 1}', 'driver path, all fitted', dd, ivol(tl, obst_all) if dd < 1e-6 else 0.0, 0.5)

# ------------------------------------------------------------------ 6. crown lift-off: everything carried rises; column-side halves stay plugged (worst case) ; fixed = lift + column parts
zone_solids = [A.box(*zb['box']) for zb in C.ZONES.values()]
unit = comp([N[k] for k in allk] + [newcrown, tube] + zone_solids)
fixed = comp([ref[k] for k in ('col_C2f', 'col_C2r', 'col_C2rw', 'col_C4_pY', 'col_C4_mY', 'col_C4w', 'col_COAX', 'col_C3a', 'col_C3b')] + [lift])
sweep = []
for dz in range(0, 151, 5): sweep.append((dz, round(dist(mv(unit, float(dz)), fixed), 3)))
print('crown lift-off sweep (dz, min distance):', sweep, flush=True)
R['liftoff_sweep'] = sweep; R['liftoff_min'] = min(d for _, d in sweep); flag('lift-off 0..150 mm: min distance >= 2.0', R['liftoff_min'] >= 2.0, R['liftoff_min'])

# ------------------------------------------------------------------ 7. frozen lift 5.3d at TOP OF TRAVEL (+ hard-stop overtravel): does anything enter the crown?
try:
    lp = os.path.join(CAD, 'lift', 'out', 'released', 'lift_module_CHECKED_5.3d_67581772.step'); md5 = hashlib.md5(open(lp, 'rb').read()).hexdigest()
    sol = []
    for o in cq.importers.importStep(lp).vals(): sol += o.Solids()
    B = [q.BoundingBox() for q in sol]
    bar = [b for b in B if 590 < b.ylen < 650 and 30 < b.zlen < 50][0]; TS = bar.zmax
    kin = json.load(open(os.path.join(CAD, 'lift', 'out', 'kinematics.json')))['lift_joint']; top = kin['bar_top_z'][1]; over = kin['hard_stop_beyond_end']
    fixed_side = lambda b: b.xmin >= -30 and b.xmax <= 30 and 85 <= min(abs(b.ymin), abs(b.ymax)) and max(abs(b.ymin), abs(b.ymax)) <= 118 and b.zlen < 40
    mov = [q for q, b in zip(sol, B) if b.zmin >= TS - 260 and b.zmax <= TS + 120 and not fixed_side(b)]      # the column owner's classification (mesh.py mech(), 5.2n)
    dz = top + over - TS; zmax = max(q.BoundingBox().zmax for q in mov) + dz
    inplan = [q for q in mov if q.BoundingBox().xmax > A.CX0 and q.BoundingBox().xmin < A.CX1 and abs(q.BoundingBox().ymin) < A.CHY or abs(q.BoundingBox().ymax) < A.CHY]
    zmax_in = max([q.BoundingBox().zmax for q in mov if q.BoundingBox().xmin < A.CX1 and q.BoundingBox().xmax > A.CX0 and q.BoundingBox().ymin < A.CHY and q.BoundingBox().ymax > -A.CHY] or [0]) + dz
    mc = comp(mov).translate(cq.Vector(0, 0, dz))
    d_new = dist(mc, comp([N[k] for k in allk] + [newcrown, tube] + zone_solids)); d_crown = dist(mc, crown)
    R['top_of_travel'] = dict(step_md5=md5, solids=len(sol), bar_top_in_step=round(TS, 2), bar_top_at_top=top, overtravel=over, shift=round(dz, 2), moving_solids=len(mov), moving_zmax_at_top=round(zmax, 2),
                              moving_zmax_inside_crown_plan=round(zmax_in, 2), crown_bottom=A.CZ0, dist_to_new_parts=round(d_new, 2), dist_to_crown=round(d_crown, 2))
    print('top of travel', R['top_of_travel'], flush=True)
    flag('lift moving solids at top of travel + overtravel: >= 2 mm from every new part / zone', d_new >= 2.0, d_new)
    flag('frozen lift STEP md5 = 67581772...', md5.startswith('67581772'), md5)
except Exception as e:
    print('top of travel FAILED', repr(e), flush=True); flag('top-of-travel check ran', False, repr(e))

# ------------------------------------------------------------------ 8. printed walls and pilots (analytic, from the parameters actually built)
W = C.wall_table()
for nm, val, need in W:
    ok = val >= need - 1e-9; print(f"wall      {nm:66s} {val:6.2f}  need {need} {'OK' if ok else 'FAIL'}", flush=True)
    if not ok: fails.append(dict(a='wall ' + nm, b=val))
R['walls'] = W

# ------------------------------------------------------------------ meshes for the local renderer
def tess(o, tol=0.1, ang=0.2):
    Ps, Ts, off = [], [], 0
    q = sh(o)
    for s_ in (q.Solids() if q.Solids() else [q]):
        v, t = s_.tessellate(tol, ang)
        if not t: continue
        Ps.append(np.array([p.toTuple() for p in v], float)); Ts.append(np.array(t, np.int64) + off); off += len(v)
    return np.concatenate(Ps), np.concatenate(Ts)
Tm = dict(crown=tess(crown, 0.05, 0.1), pcb=tess(pcb, 0.05, 0.1), comps=tess(comps, 0.1, 0.3), tube=tess(tube), ko=tess(ko))
for k in real:
    if k != 'board': Tm[k] = tess(N[k])
for zn, zb in C.ZONES.items(): Tm['zone_' + zn] = tess(A.box(*zb['box']))
for k, v in ref.items(): Tm[k] = tess(v)
Tm['lift_top'] = tess(lift, 0.2, 0.3)
pickle.dump(Tm, open(os.path.join(OUT, f'tess_{TAG}.pkl'), 'wb'))

R['rows'] = rows; R['fails'] = fails; R['seconds'] = round(time.time() - t0)
R['params'] = dict(SW=C.SW, CH={k: v for k, v in C.CH.items()}, USBA=C.USBA, CONN=C.CONN, CONN2=C.CONN2, ISO=C.ISO, AMP=C.AMP, SPK=A.SPK, CUP=A.CUP, X=dict(X_OUT=C.X_OUT, X_IN=C.X_IN, X_PAD=C.X_PAD, X_SOCK1=C.X_SOCK1, X_KO1=C.X_KO1, XB=C.XB, XP=C.XP, XR=C.XR, XC=C.XC))
json.dump(R, open(os.path.join(OUT, f'check_{TAG}.json'), 'w'), indent=1, default=str)
print('FAILS', len(fails), [(f.get('a'), f.get('b'), f.get('dist')) for f in fails], 'lift-off min', R.get('liftoff_min'), R['seconds'], 's', flush=True)
