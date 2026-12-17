"""covers26 -> Onshape port, prepared 2026-12-12. NOTHING HERE HAS BEEN RUN AGAINST ONSHAPE.

Plan: ONSHAPE_PORT_PLAN.md, section "2026-12-12 plan" (main 12-12: native-only go; Hole features by default, a variable-sized cut only where a Hole cannot start correctly, each listed with its reason in out/onshape/hole_report_b<N>.json). Native only (user 2026-12-03, DESIGN_NOTES 1339: "nothing shld be step import in the final
onshape"; LESSONS O1): every printed part is rebuilt as native features from its prims tree (base.py / column.py / carriage.py parts()), one
sketch + one extrude per primitive (union chains of same-plane, same-extent primitives share one sketch), lofts for Oct / Keel, booleans only
where the right operand is compound, one final unite per part. Sheet metal (front_panel, foot_bracket) is native sheet metal. Parts that are
already native in Onshape (domes, crown, shrouds, LED rails) get in-place deltas. C4 is lift-owned (cad/lift/c4, onshape_param/lift/c4/port.py).

Tooling reused (no new method): onshape_param/osh.py (harness REST, profile OSH_PROFILE, OSH_SINGLE_TRY), encl/ecore.py (ledgered studio writer,
ensure_studio + Hole sizes reference), fb.py feature builders, encl/flatb.sketch_loops, the zext / xext / yext / loft helpers of encl/base_native.py
and the thicken / flange / tapped helpers of encl/col_native.py (copied below, not imported: importing those modules calls E.use() and switches
the ledger), encl/nasm.py + encl/nfast.py for the assemblies and fasteners. EMU mode = the CadQuery replay the crown ports used (ci3_port EMU=1).

usage (from cad/enclosure/covers26/):
  python3 port_covers26.py plan                                   batch table, feature / call counts, ETA (no source import)
  python3 port_covers26.py dry --batch 1 [--part collar] [--src DIR] [--json FILE]
                                                                  DEFAULT: prints every REST call it would make, writes nothing to Onshape
  CQ_PY=... handoff/local_run.sh cad/enclosure/covers26 '$CQ_PY port_covers26.py emu --batch 1'
                                                                  CadQuery replay of the op list vs out/<part>.step (must pass before a write)
  cd onshape_param && OSH_PROFILE=main OSH_SINGLE_TRY=1 <py> ../../enclosure/covers26/port_covers26.py run --batch 1 --stage parts \
        --write --slot-from-main "<main's slot message time>"     the ONLY write path; refuses without both flags and without a passed EMU log
Batches: 1 carriage (collar, shell_L, shell_R, lid) | 1b carriage TPU (mast_boot, curtain x2) | 2 base | 3 column + sheet metal |
         4 crown group in place (crown, shrouds, LED rails, e-stop frame / blank) | 5 crown internals r4e (LAST).
Stages per batch: pre, studio, parts, sm, inplace, meta, asm, screws, retire, gate (see STAGES)."""
import sys, os, json, math, argparse, collections

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
OP = os.path.join(ROOT, 'cad', 'assembly', 'onshape_param')
OUTD = os.path.join(H, 'out', 'onshape'); os.makedirs(OUTD, exist_ok=True)
REF_TREE = False
BAR0 = 784.45                    # Carriage cover studios are in the robot frame at the Lift studio mid stroke: z = carriage dz + 784.45 (car_native.py)

# ------------------------------------------------------------------ parts table (static: plan / ETA work without importing the sources)
WHITE, BLACK, TPU, CHARCOAL = (242, 242, 239), (26, 26, 28), (71, 74, 79), (58, 61, 66)      # DESIGN_NOTES 3769 (user 12-12): printed covers all white #F2F2EF incl. tiers; panel + foot bracket charcoal #3A3D42
MAT = {'PETG white': ('PETG', 1.27, WHITE), 'PETG black': ('PETG', 1.27, BLACK),
       'TPU 95A dark grey': ('TPU 95A', 1.21, TPU), '5052 .187 powder coat charcoal': ('Aluminum 5052-H32', 2.68, CHARCOAL)}
STUDIO = {'carriage': 'Carriage cover 26', 'base': 'Base cover 26', 'column': 'Column cover 26',
          'crown': 'Column cover', 'dome': 'Base cover'}                       # last two: existing native studios, edited in place
# name: (module, batch, studio key, method, material, Onshape part name)
P = collections.OrderedDict()
def _p(n, mod, b, st, how, mat, label, tag=None): P[n] = dict(mod=mod, batch=b, studio=st, how=how, mat=mat, label=label, tag=tag or n)      # tag: ledger key prefix (12-14: a re-ported part gets a new tag so its keys never meet the old part's)
_p('collar', 'carriage', '1', 'carriage', 'csg', 'PETG white', 'CC collar (covers26)')
_p('shell_L', 'carriage', '1', 'carriage', 'csg', 'PETG white', 'CS-L front shell L (covers26)')
_p('shell_R', 'carriage', '1', 'carriage', 'csg', 'PETG white', 'CS-R front shell R (covers26)')
_p('lid', 'carriage', '1', 'carriage', 'csg', 'PETG white', 'CD deck lid (covers26)')
_p('mast_boot', 'carriage', '1b', 'carriage', 'csg', 'TPU 95A dark grey', 'CMB mast boot TPU (covers26)')
_p('curtain', 'carriage', '1c', 'carriage', 'csg', 'TPU 95A dark grey', 'CLG lead grommet TPU, qty 2 (covers26)', tag='grommet5')   # 12-14 s5 re-port (old tag 'grommet', its body deleted)      # 12-14 LT notch: carriage.lead_curtain is now the roof lead grommet (the CLC side curtain body is deleted at the tail by inplace26_car.py); 2nd instance = the L part turned -124 deg about z at (262.5404, 0) (= its y mirror: symmetric about the lead line)
_p('deck_guard_L', 'carriage', '1c', 'carriage', 'csg', 'PETG white', 'CDG-L deck guard L (covers26)', tag='dg5L')   # 12-14 s5 re-port      # 12-14 LT notch
_p('deck_guard_R', 'carriage', '1c', 'carriage', 'csg', 'PETG white', 'CDG-R deck guard R (covers26)', tag='dg5R')   # 12-14 s5 re-port
for s in 'LR':
    for g, w in (('F', 'front'), ('M', 'middle'), ('R', 'rear')): _p(f'base_{g}{s}', 'base', '2', 'base', 'csg', 'PETG white', f'B{g}-{s} base shell {w} {s} (covers26)')
    _p(f'guard_{s}', 'base', '2', 'base', 'csg', 'PETG white', f'BG-{s} window guard {s} (covers26)')
    _p(f'dome_{s}', 'base', '2', 'dome', 'inplace', 'PETG white', f'DM-{s} battery dome half {s} (covers26)')
_p('pc_cap', 'base', '2', 'base', 'csg', 'PETG white', 'BPC PC cap (covers26)')
_p('well_tray', 'base', '2', 'base', 'csg', 'PETG white', 'BWT well tray (covers26)')
_p('cb1_hood', 'base', '2', 'base', 'csg', 'PETG white', 'BCH CB1 hood (covers26)')      # 12-13: strips, tray / PC seals and the TPU CB1 flap are gone from base.parts(); the PETG hood replaces the flap
for i in (1, 2, 3): _p(f'tier_{i}', 'column', '3', 'column', 'csg', 'PETG white', f'CT{i} column tier {i} (covers26)')
_p('front_panel', 'column', '3', 'column', 'sm', '5052 .187 powder coat charcoal', 'CFP front panel (5052 .187, charcoal powder coat, covers26)')
_p('foot_bracket', 'column', '3', 'column', 'sm', '5052 .187 powder coat charcoal', 'CFB foot bracket (5052 .187, charcoal powder coat, covers26)')
_p('estop_frame', 'column', '4', 'crown', 'csg', 'PETG black', 'CEF e-stop frame (covers26)')
_p('estop_blank', 'column', '4', 'crown', 'csg', 'PETG black', 'CEB e-stop blank (covers26)')
_p('mic_disc', 'column', '4', 'crown', 'csg', 'PETG white', 'CMD mic disc, qty 4 (covers26)')      # 12-13: one part at port (+33, +33); asm gets 4 instances at MIC_PORTS
_p('crown', 'column', '4', 'crown', 'inplace', 'PETG white', 'C2 crown + H1 handle (covers26)')
_p('shroud_front', 'column', '4', 'crown', 'inplace', 'PETG black', 'C2f front camera shroud (covers26)')
_p('shroud_rear', 'column', '4', 'crown', 'inplace', 'PETG black', 'C2r rear camera shroud + plug (covers26)')
_p('led_rail_+Y', 'column', '4', 'crown', 'inplace', 'PETG white', 'LED rail +Y + Wi-Fi bracket + tongue (covers26)')
_p('led_rail_-Y', 'column', '4', 'crown', 'inplace', 'PETG white', 'LED rail -Y (covers26)')
LIFT_OWNED = ['C4_+Y', 'C4_-Y']           # cad/lift/c4 (mechanical); dependency only

BATCH = collections.OrderedDict([
    ('1', dict(title='carriage group: collar, shell_L, shell_R, lid', asm='Carriage cover asm (native)', gate='carriage',
               pre='splash re-check of carriage.py PASSED (fitting + arm sweep + light static/slide re-run on the splash version), out/ rebuilt from it, '
                   'EMU replay PASS, writer slot from main')),
    ('1b', dict(title='carriage TPU splash parts: mast_boot, curtain (2 instances, 2nd at y -276.8)', asm='Carriage cover asm (native)', gate='carriage', pre='batch 1 gate PASS')),
    ('1c', dict(title='carriage LT notch parts: deck_guard_L/R, lead grommet (2 instances, 2nd = L turned about z by carriage.GRM_ROT (-37.97 deg at (22.726, 0)))', asm='Carriage cover asm (native)', gate='carriage', pre='covers26_ltnotch run 2 PASS (carriage); lid / shell in-place delta (inplace26_car.py) landed')),
    ('2', dict(title='base group: 6 shells, 2 guards, 2 domes, PC cap, well tray, CB1 hood', asm='Base cover asm', gate='base',
               pre='base.py splash re-check PASS + rebuild; open dome splash items (roof lap / rear lip / deck dam) decided; batch 1 landed')),
    ('3', dict(title='column: 3 tiers + front_panel + foot_bracket (native sheet metal)', asm='Column cover asm (native)', gate='column',
               pre='column.py re-check PASS; GATE.json PASS (column-wall decision closed); C4 lift port landed (M4 taps exist); front-panel countersink allowed by SCS in .187')),
    ('4', dict(title='crown group in place: crown, shrouds, LED rails, e-stop frame + blank', asm='Column cover asm (native)', gate='column',
               pre='crown r3a landed or ruled not needed; batch 3 landed; crown splash items (grille, vent louvers, mic rings, brows) decided')),
    ('5', dict(title='crown internals r4e (carrier, SB+Y bosses, spider reliefs, amp columns)', asm='Column cover asm (native)', gate='column',
               pre='ci_r4e released + its checks PASS + Astra points applied (ONSHAPE_DELTA_crown_r4_carrier.md); batch 4 landed. PORT LAST')),
])
STAGES = ['pre', 'studio', 'parts', 'sm', 'inplace', 'meta', 'asm', 'screws', 'retire', 'gate']

# ------------------------------------------------------------------ hole-size variables (Hole sizes studio; flatb.HV + the covers26 sizes)
HV = {4.2: '#m4', 5.3: '#m5', 3.8: '#m4Self', 2.8: '#m3Self', 3.41: '#m4Tap', 9.0: '#m8Med', 4.5: '#m4Med', 4.32: '#m5Tap', 3.2: '#m3', 3.4: '#m3Med',
      6.4: '#m6', 8.5: '#m8', 2.6: '#m3Tap', 6.96: '#m8Tap', 5.5: '#m5Med', 4.4: '#m4Print', 6.6: '#m6Med', 2.4: '#m2Med', 1.9: '#m2Self'}
def hvar(d): return HV.get(round(float(d), 2))


def r5(v): return round(float(v), 5)


def rounded_loop(pts, rads):
    """copy of encl/base_native.rounded_loop: closed polygon, corner i rounded with rads[i] -> ['L', u0, v0, u1, v1] / ['A', u0, v0, u1, v1, cu, cv, r, ccw]"""
    P_ = [tuple(map(float, p)) for p in pts]; N = len(P_); corners = []
    for i in range(N):
        p0, p1, p2 = P_[i - 1], P_[i], P_[(i + 1) % N]; r = rads[i] if isinstance(rads, (list, tuple)) else rads
        if not r: corners.append((p1, p1, None, 0, None)); continue
        u = (p0[0] - p1[0], p0[1] - p1[1]); v = (p2[0] - p1[0], p2[1] - p1[1]); lu, lv = math.hypot(*u), math.hypot(*v); u = (u[0] / lu, u[1] / lu); v = (v[0] / lv, v[1] / lv)
        ang = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))); d = r / math.tan(ang / 2)
        a = (p1[0] + u[0] * d, p1[1] + u[1] * d); b = (p1[0] + v[0] * d, p1[1] + v[1] * d)
        bis = (u[0] + v[0], u[1] + v[1]); lb = math.hypot(*bis); bis = (bis[0] / lb, bis[1] / lb); k = r / math.sin(ang / 2)
        c = (p1[0] + bis[0] * k, p1[1] + bis[1] * k); cr = (a[0] - c[0]) * (b[1] - c[1]) - (a[1] - c[1]) * (b[0] - c[0])
        corners.append((a, b, c, r, cr > 0))
    out = []
    for i in range(N):
        a, b, c, r, ccw = corners[i]
        if r: out.append(['A', r5(a[0]), r5(a[1]), r5(b[0]), r5(b[1]), r5(c[0]), r5(c[1]), r, ccw])
        n = corners[(i + 1) % N][0]
        if math.hypot(n[0] - b[0], n[1] - b[1]) > 1e-6: out.append(['L', r5(b[0]), r5(b[1]), r5(n[0]), r5(n[1])])
    return out


# ------------------------------------------------------------------ CSG tree -> op list
PLANE = {'x': 'Right', 'y': 'Front', 'z': 'Top'}          # sketch (u, v): Right (y, z), Front (x, z), Top (x, y)  [ci3_port UV]


class Emitter:
    """Walks one batch's prims trees and returns ops. A body handle is a list of feature keys (qCreatedBy(fid, BODY) of each)."""
    def __init__(s, prims, dz=0.0, mods=None):
        s.pr, s.dz, s.mods = prims, dz, mods or {}; s.ops = []; s.n = 0; s.planes = {}; s.sk_memo = {}; s.cut_report = []; s.holes = []; s.stash = {}; s.mir_targets = set(); s.multi = set()

    # -- leaves -> geometry (world frame after dz)
    def leaf_geo(s, n, m=False):
        """[(kind, ...)] for a leaf; m = mirror in y. kinds: ('ext', axis, a0, a1, loops) | ('loft', axis, [(offset, loop), ...])"""
        pr, dz, sg = s.pr, s.dz, (-1.0 if m else 1.0)
        if isinstance(n, pr.Box):
            x0, x1, y0, y1, z0, z1 = n.bb
            if m: y0, y1 = -y1, -y0
            return [('ext', 'z', z0 + dz, z1 + dz, [[['L', x0, y0, x1, y0], ['L', x1, y0, x1, y1], ['L', x1, y1, x0, y1], ['L', x0, y1, x0, y0]]])]
        if isinstance(n, pr.Cyl):
            (c0, c1), (a0, a1) = n.c, n.a
            if n.ax == 'x': c0, c1 = sg * c0, c1 + dz
            elif n.ax == 'y': c1 = c1 + dz; a0, a1 = (-a1, -a0) if m else (a0, a1)
            else: c1 = sg * c1; a0, a1 = a0 + dz, a1 + dz
            return [('ext', n.ax, a0, a1, [[['C', r5(c0), r5(c1), n.d, hvar(n.d)]]])]
        if isinstance(n, pr.Prism):
            pts, rr = list(n.p), list(n.r); a0, a1 = n.a
            if n.ax == 'x': pts = [(sg * u, v + dz) for u, v in pts]
            elif n.ax == 'y': pts = [(u, v + dz) for u, v in pts]; a0, a1 = (-a1, -a0) if m else (a0, a1)
            else: pts = [(u, sg * v) for u, v in pts]; a0, a1 = a0 + dz, a1 + dz
            if m and n.ax != 'y': pts, rr = pts[::-1], rr[::-1]
            return [('ext', n.ax, a0, a1, [rounded_loop(pts, rr)])]
        if isinstance(n, pr.Oct):                                # y-symmetric: mirror is itself
            out = []
            for (o0, z0), (o1, z1) in zip(n.f, n.f[1:]):
                if abs(o0 - o1) < 1e-9: out.append(('ext', 'z', z0 + dz, z1 + dz, [s.oct_loop(n, o0)]))
                else: out.append(('loft', 'z', [(z0 + dz, s.oct_loop(n, o0)), (z1 + dz, s.oct_loop(n, o1))]))
            return out
        if type(n).__name__ == 'Keel':
            C = s.mods.get('carriage'); X = [n.x[0]] + [v for v in (C.XS1 - n.dx, C.XS2 - n.dx) if n.x[0] < v < n.x[1]] + [n.x[1]]
            sec = lambda x: [(sg * y, z + dz) for y, z in ((0, n.t), (n.H, n.t), (n.H, float(n.kd(x)) + n.c), (n.H - n.c, float(n.kd(x))), (0, float(n.kd(x))))]
            return [('loft', 'x', [(a, rounded_loop(sec(a), 0)), (b, rounded_loop(sec(b), 0))]) for a, b in zip(X, X[1:])]
        raise TypeError(f'not a CSG leaf: {type(n).__name__} (Ext parts go through the in-place stage)')

    def oct_loop(s, n, o):
        a, b = n.A + o, n.B + o; g = (n.DG + o) * math.sqrt(2); r = n.RI + o
        return rounded_loop([(a, g - a), (g - b, b), (b - g, b), (-a, g - a), (-a, a - g), (b - g, -b), (g - b, -b), (a, a - g)], r)

    def is_leaf(s, n): return not isinstance(n, (s.pr.Op, s.pr.Mir))

    def flat_union(s, n, m=False):
        """pure '+' tree of leaves (Mir of such allowed) -> [(leaf, mirrored)] or None"""
        if s.is_leaf(n): return [(n, m)]
        if isinstance(n, s.pr.Mir): return s.flat_union(n.a, not m)
        if n.k == '+':
            a, b = s.flat_union(n.a, m), s.flat_union(n.b, m)
            return a + b if a is not None and b is not None else None
        return None
    def split_union(s, n, m=False):
        """'+' tree -> ([(leaf, mirrored)] flat part, [(subtree, mirrored)] the rest). 12-13 (adversarial review B2): one non-leaf tool
        (e.g. base.py's Box & Box in the shells' cut list) made flat_union None for the whole '-' operand, so every screw hole of the base shells
        fell back to one boolean (no Hole features, nothing in the cut report)."""
        if s.is_leaf(n): return [(n, m)], []
        if isinstance(n, s.pr.Mir):
            fu = s.flat_union(n.a, not m)
            return (fu, []) if fu is not None else ([], [(n, m)])
        if n.k == '+':
            a, ra = s.split_union(n.a, m); b, rb = s.split_union(n.b, m); return a + b, ra + rb
        return [], [(n, m)]

    def live(s):
        """symbolic replay of the ops so far (same body rules as emu()): key -> True while that feature's body is alive"""
        B = {}
        for o in s.ops:
            k = o['op']
            if k in ('extrude', 'loft') and o['mode'] == 'NEW': B[o['key']] = True
            elif k == 'mirror': B[o['key']] = True
            elif k == 'delete':
                for x in o['bodies']: B[x] = None
            elif k == 'boolean':
                ks = o['tools'] + (o['targets'] if o['kind'] == 'SUBTRACTION' else [])
                for x in ks: B[x] = None
                B[(o['targets'] if o['kind'] == 'SUBTRACTION' else o['tools'])[0]] = True
        return B
    def one_body(s, part, h):
        B = s.live(); alive = [k for k in h if B.get(k)]
        if len(alive) <= 1: return h
        uk = s.key(part, 'union'); s.ops.append(dict(op='boolean', key=uk, part=part, kind='UNION', tools=list(h), targets=[], name=f'{part}: unite operand before intersect'))
        return h + [uk]

    # -- op writers
    def key(s, part, kind): s.n += 1; return f'{P[part]["tag"] if part in P else part}#{s.n:04d} {kind}'
    def plane(s, axis, off):
        k = (axis, round(off, 5))
        if k not in s.planes:
            pk = f'plane {PLANE[axis]} {round(off, 5):+g}'; s.planes[k] = pk
            s.ops.append(dict(op='plane', key=pk, name=pk + ' (loft section)', base=PLANE[axis], offset=round(off, 5), why='loft section (no existing face at this offset; O5)'))
        return s.planes[k]
    def sketch(s, part, plane, loops, name):
        """one sketch per distinct (plane, loops): loft sections and repeated outlines are shared by every feature that uses them (a sketch stays usable)"""
        k = json.dumps([plane, loops], default=str)
        if k not in s.sk_memo:
            sk = s.key(part, 'sk'); s.sk_memo[k] = sk; s.ops.append(dict(op='sketch', key=sk, part=part, plane=plane, loops=loops, name=name))
        return s.sk_memo[k]
    def geo_ops(s, part, geos, mode, scope, label):
        """geometry list (same-group) -> ops; returns created keys"""
        made = []
        by = collections.OrderedDict()
        for g in geos:
            if g[0] == 'ext':
                loops = g[4] if mode == 'REMOVE' else [[l[0][:4] + [None]] if l[0][0] == 'C' else l for l in g[4]]     # O137 / O124: only CUT circles follow a hole variable; bosses keep mm
                by.setdefault(('ext', g[1], r5(g[2]), r5(g[3])), []).extend(loops)
            else: by.setdefault(('loft', id(g)), []).append(g)
        for gk, items in by.items():
            if gk[0] == 'ext':
                _, ax, a0, a1 = gk; sk = s.sketch(part, PLANE[ax], items, f'{part}: {label} ({PLANE[ax]}, {len(items)} loop(s))')
                ek = s.key(part, mode.lower()); s.ops.append(dict(op='extrude', key=ek, part=part, sk=sk, axis=ax, a0=a0, a1=a1, mode=mode, scope=list(scope or []),
                                                                 name=f'{part}: {label} {ax} {a0:g}..{a1:g} {mode}'))
                made.append(ek)
            else:
                g = items[0]; ax = g[1]; sks = []
                for off, loop in g[2]:
                    pk = s.plane(ax, off); sk = s.sketch(part, ('off', pk, ax, off), [loop], f'{part}: loft section {ax} {off:g}')
                    sks.append(sk)
                lk = s.key(part, 'loft ' + mode.lower()); s.ops.append(dict(op='loft', key=lk, part=part, profiles=sks, mode=mode, scope=list(scope or []), name=f'{part}: {label} ruled loft {mode}'))
                made.append(lk)
        return made

    def emit(s, part, n, m=False):
        """-> body handle (list of keys)"""
        pr = s.pr
        fu = s.flat_union(n, m)
        if fu is not None:
            geos = [g for leaf, mm in fu for g in s.leaf_geo(leaf, mm)]
            h = s.geo_ops(part, geos, 'NEW', None, type(n).__name__)
        elif isinstance(n, pr.Mir):
            if id(n.a) in s.stash and not m: h = s.stash.pop(id(n.a))
            else:
                h0 = s.emit(part, n.a, m); mk = s.key(part, 'mirror'); dk = s.key(part, 'delete')
                s.ops.append(dict(op='mirror', key=mk, part=part, bodies=h0, name=f'{part}: mirror y (Front plane)'))
                if len(h0) > 1: s.multi.add(mk)      # 12-14 guard_R: one mirror feature makes one body per source body; part() must still unite them
                s.ops.append(dict(op='delete', key=dk, part=part, bodies=h0, name=f'{part}: delete the unmirrored source bodies'))
                h = [mk]
        else:
            if n.k == '+' and isinstance(n.b, pr.Mir) and n.b.a is n.a and not m:          # both(x) = x + x.mir(): emit once, mirror copy, union
                h = s.emit(part, n.a); mk = s.key(part, 'mirror'); s.ops.append(dict(op='mirror', key=mk, part=part, bodies=h, name=f'{part}: mirror copy y'))
                bk = s.key(part, 'union'); s.ops.append(dict(op='boolean', key=bk, part=part, kind='UNION', tools=h + [mk], targets=[], name=f'{part}: x + x.mir()'))
                return h + [mk, bk]
            h = s.emit(part, n.a, m)
            fb_ = s.flat_union(n.b, m); others = []
            if fb_ is None and n.k == '-':                             # w - (leaves + non-leaf subtrees): leaves as Holes / cuts, the subtrees by boolean (subtraction commutes)
                fl, others = s.split_union(n.b, m)
                if fl: fb_ = fl
                else: others = []
            mode = {'+': 'ADD', '-': 'REMOVE', '&': 'INTERSECT'}[n.k]
            def _one_ext(fl):                                          # 12-13 b1 write: a flat union that lands in ONE extrude (same axis + span) can be the tool of a single
                gg = [g for leaf, mm in fl for g in s.leaf_geo(leaf, mm)]   # INTERSECT extrude (Onshape: scope minus the complement of all its regions = scope & union).
                grp = {('ext', g[1], r5(g[2]), r5(g[3])) if g[0] == 'ext' else ('loft', id(g)) for g in gg}   # NEW + Boolean INTERSECTION is wrong there: disjoint loops are
                return len(grp) == 1 and next(iter(grp))[0] == 'ext'   # separate bodies and Onshape intersects ALL tools (shell_L/R lost the 2909 mm3 LED ledge)
            if n.k == '&' and fb_ is not None and len(fb_) > 1 and not _one_ext(fb_): fb_ = None
            if fb_ is not None:
                if n.k == '-':                                         # main 12-12: Hole features by default; a variable-sized cut only where a Hole can't start right
                    holes, rest = [], []
                    for leaf, mm in fb_:
                        r = s.try_hole(part, leaf, mm, n.a, m)
                        (holes if r[0] == 'hole' else rest).append(r[1] if r[0] == 'hole' else (leaf, mm))
                    fb_ = rest; s.hole_ops(part, holes, h)
                geos = [g for leaf, mm in fb_ for g in s.leaf_geo(leaf, mm)]
                if n.k == '&' and len(geos) > 1 and not _one_ext(fb_): fb_ = None
                elif geos:
                    made = s.geo_ops(part, geos, mode, h, 'op ' + n.k)
                    if n.k == '+': h = h + made
            for sub, sm in others:
                hb = s.emit(part, sub, sm); bk = s.key(part, 'boolean')
                s.ops.append(dict(op='boolean', key=bk, part=part, kind='SUBTRACTION', tools=hb, targets=h, name=f'{part}: boolean SUBTRACTION (non-leaf tool)'))
                h = h + hb + [bk]
            if fb_ is None and n.k == '&':                            # 12-13 b1 write: Onshape Boolean INTERSECTION intersects ALL its tools, so an operand that is several
                hb = s.emit(part, n.b, m)                              # bodies (one extrude of disjoint loops, b2: 24 cases) gives an empty result. A & B = A - (BOX - B) is exact
                L_ = 2000.0                                            # for any number of bodies on either side (BOX far outside every part).
                bx = s.geo_ops(part, [('ext', 'z', -L_ + s.dz, L_ + s.dz, [[['L', -L_, -L_, L_, -L_], ['L', L_, -L_, L_, L_], ['L', L_, L_, -L_, L_], ['L', -L_, L_, -L_, -L_]]])], 'NEW', [], 'complement box')
                k1 = s.key(part, 'boolean'); s.ops.append(dict(op='boolean', key=k1, part=part, kind='SUBTRACTION', tools=hb, targets=bx, name=f'{part}: complement box minus the & operand'))
                k2 = s.key(part, 'boolean'); s.ops.append(dict(op='boolean', key=k2, part=part, kind='SUBTRACTION', tools=bx + [k1], targets=h, name=f'{part}: A & B as A - (box - B)'))
                h = h + [k2]
            elif fb_ is None:
                hb = s.emit(part, n.b, m); bk = s.key(part, 'boolean')
                kind = {'+': 'UNION', '-': 'SUBTRACTION', '&': 'INTERSECTION'}[n.k]
                if n.k == '&': h, hb = s.one_body(part, h), s.one_body(part, hb)      # 12-13 Astra B1: an operand that is several bodies (a flat union emits one per extrude) is united first
                s.ops.append(dict(op='boolean', key=bk, part=part, kind=kind, tools=hb if n.k == '-' else h + hb, targets=h if n.k == '-' else [], name=f'{part}: boolean {kind}'))
                h = h + hb + [bk]          # O165: a boolean can leave its result as a NEW body (created by the boolean); keep both queries in the handle
        if id(n) in s.mir_targets and id(n) not in s.stash and not m:      # a later Mir(n) (another part) gets a mirror COPY made now, before this part's own edits
            mk = s.key(part, 'mirror'); s.ops.append(dict(op='mirror', key=mk, part=part, bodies=h, name=f'{part}: mirror copy kept for a handed twin'))
            if len(h) > 1: s.multi.add(mk)
            s.stash[id(n)] = [mk]
        return h

    # -- Hole features (main 12-12): a subtracted cylinder whose diameter has a Hole sizes variable becomes a native Hole when the Hole, started
    #    at the part (start PART, from the default plane through the origin, BLIND), removes exactly what the cylinder removes from the body at
    #    that point of the tree. Otherwise it stays a variable-sized extruded cut, and the reason goes to s.cut_report.
    def try_hole(s, part, leaf, mm, target, m_target):
        import numpy as np
        pr = s.pr
        if not isinstance(leaf, pr.Cyl): return ('cut', None)
        var = hvar(leaf.d)
        if var is None: return ('cut', None)                                   # not a screw hole size (recess, slot end, ...): a plain cut, not reported
        ax = 'xyz'.index(leaf.ax); j, k = [q for q in (0, 1, 2) if q != ax]; (c0, c1), (a0, a1), r = leaf.c, leaf.a, leaf.d / 2
        mir = mm != m_target                                                    # leaf mirrored relative to its target body (both() of a cut)
        def pts(t):
            t = np.atleast_1d(t); R = [0.0, 0.5 * r, 0.98 * r]; A_ = np.linspace(0, 2 * np.pi, 12, endpoint=False); Q = []
            for rr in R:
                for an in (A_ if rr else [0.0]):
                    q = np.zeros((len(t), 3)); q[:, ax] = t; q[:, j] = c0 + rr * np.cos(an); q[:, k] = c1 + rr * np.sin(an); Q.append(q)
            Q = np.vstack(Q)
            if mir: Q = Q * np.array([1.0, -1.0, 1.0])
            return Q
        def axis(t):
            q = np.zeros((len(t), 3)); q[:, ax] = t; q[:, j] = c0; q[:, k] = c1
            return q * np.array([1.0, -1.0, 1.0]) if mir else q
        ins = lambda Q: target.inside(Q) if len(Q) else np.zeros(0, bool)
        p0 = -s.dz if leaf.ax == 'z' else 0.0                                  # the default plane through the WORLD origin, in source coordinates
        lo, hi = target.bb[2 * ax], target.bb[2 * ax + 1]
        if mir and leaf.ax == 'y': lo, hi = -hi, -lo                           # target box in the leaf's frame
        step = 0.2
        T = np.arange(a0, a1 + 1e-9, step)
        if not ins(pts(T)).any(): s.cut_report.append(dict(part=part, d=leaf.d, var=var, axis=leaf.ax, at=[c0, c1], span=[a0, a1], reason='cuts nothing at this point of the tree (a Hole would fail HOLE_DISJOINT): kept as a cut')); return ('cut', None)
        why = []
        cands = [(sg, p0, 'default plane') for sg in (1, -1)] + [(1, a0, 'plane at the hole start'), (-1, a1, 'plane at the hole start')]
        for sg, p0, pn in cands:
            if pn != 'default plane' and ins(pts(np.array([p0 - sg * 0.05]))).any(): why.append(f'{"+" if sg > 0 else "-"}: start plane {p0:g} lies in material (O41)'); continue
            if sg > 0:
                if p0 > a0 + 1e-6: why.append(f'+: {pn} lies past the hole start (O41)'); continue
                ta = np.arange(max(p0, lo - 1), a1, step); hit = ins(axis(ta)); 
                if not hit.any(): why.append('+: axis meets no material'); continue
                e = ta[np.argmax(hit)]
                if np.argmax(hit) > 0:                                         # 12-13 EMU diff: refine the entry to the real face (the 0.2 grid left 0.05-0.15 membranes over the holes)
                    u0, u1 = e - step, e
                    for _ in range(14): um = (u0 + u1) / 2; (u0, u1) = (u0, um) if ins(axis(np.array([um]))).any() else (um, u1)
                    e = u0
                if e < a0 - 1e-6: why.append(f'+: material on the axis before the cylinder starts (entry {e:.2f} < {a0:.2f}; O41)'); continue
                pre = np.arange(max(p0, lo - 1), e - 1e-6, step); end = a1; depth = a1 - e; tip = np.array([a1 + 0.05, a1 + 0.3 * leaf.d])
            else:
                if p0 < a1 - 1e-6: why.append(f'-: {pn} lies past the hole start (O41)'); continue
                ta = np.arange(min(p0, hi + 1), a0, -step); hit = ins(axis(ta))
                if not hit.any(): why.append('-: axis meets no material'); continue
                e = ta[np.argmax(hit)]
                if np.argmax(hit) > 0:
                    u0, u1 = e + step, e
                    for _ in range(14): um = (u0 + u1) / 2; (u0, u1) = (u0, um) if ins(axis(np.array([um]))).any() else (um, u1)
                    e = u0
                if e > a1 + 1e-6: why.append(f'-: material on the axis before the cylinder starts (entry {e:.2f} > {a1:.2f}; O41)'); continue
                pre = np.arange(min(p0, hi + 1), e + 1e-6, -step); end = a0; depth = e - a0; tip = np.array([a0 - 0.05, a0 - 0.3 * leaf.d])
            if len(pre) and ins(pts(pre)).any(): why.append(f'{"+" if sg > 0 else "-"}: off-axis material before the entry plane (slanted / stepped entry face, O41)'); continue
            tipped = bool(ins(axis(tip)).any())          # blind end in material: still a Hole (main 12-12); its 118 deg tip cone is extra volume, listed (O140)
            w = 1.0 if (not mm or leaf.ax != 'y') else -1.0                     # world direction after the emit mirror (y-axis holes flip)
            u, v = (c0, c1)
            if mm and leaf.ax == 'x': u = -u
            if mm and leaf.ax == 'z': v = -v
            if leaf.ax == 'z': e_w = e + s.dz
            elif leaf.ax == 'y' and mm: e_w = -e
            else: e_w = e
            if leaf.ax in ('x', 'y'): v = v + s.dz
            pw = None
            if pn != 'default plane': pw = p0 + s.dz if leaf.ax == 'z' else (-p0 if (leaf.ax == 'y' and mm) else p0)
            return ('hole', dict(axis=leaf.ax, dir=int(sg * w), var=var, d=leaf.d, depth=round(depth, 4), entry=round(e_w, 4), pt=(r5(u), r5(v)), plane_off=None if pw is None else r5(pw),
                                 tip_mm3=round(math.pi * r * r * (r / math.tan(math.radians(59))) / 3, 2) if tipped else 0.0))
        s.cut_report.append(dict(part=part, d=leaf.d, var=var, axis=leaf.ax, at=[c0, c1], span=[a0, a1], reason='; '.join(why)))
        return ('cut', None)

    def hole_ops(s, part, holes, scope):
        g = collections.OrderedDict()
        for x in holes: g.setdefault((x['axis'], x['dir'], x['var'], x['depth'], x['plane_off']), []).append(x)
        for (ax, dr, var, depth, poff), xs in g.items():
            pl = PLANE[ax] if poff is None else ('off', s.plane(ax, poff), ax, poff)      # offset plane only when the default plane can't start the Hole (O5: justified, memoized)
            sk = s.key(part, 'hp'); hk = s.key(part, 'hole')
            s.ops.append(dict(op='points', key=sk, part=part, plane=pl, pts=[x['pt'] for x in xs], name=f'{part}: hole points {var} ({PLANE[ax] if poff is None else f"{PLANE[ax]} {poff:+g}"})'))
            s.ops.append(dict(op='hole', key=hk, part=part, sk=sk, axis=ax, dir=dr, var=var, d=xs[0]['d'], depth=depth, entries=[x['entry'] for x in xs], pts=[x['pt'] for x in xs], tips=[x['tip_mm3'] for x in xs], plane_at=(0.0 if poff is None else poff),
                              scope=list(scope), name=f'{part}: Hole {var} x{len(xs)} BLIND {depth:g} along {"+" if dr > 0 else "-"}{ax} (start PART)'))
            s.holes.append(dict(part=part, var=var, n=len(xs), axis=ax, dir=dr, depth=depth, start_plane=poff, tip_in_material_mm3=round(sum(x['tip_mm3'] for x in xs), 2)))

    def part(s, part, tree):
        h = s.emit(part, tree)
        if len(h) > 1 or any(x in s.multi for x in h):
            k = s.key(part, 'unite'); s.ops.append(dict(op='boolean', key=k, part=part, kind='UNION', tools=h, targets=[], name=f'{part}: unite every body of the part (one solid, O59)'))
        s.ops.append(dict(op='meta', key=f'{part} meta', part=part, bodies=h, name=f'{part}: name / colour / material'))
        return h


def mir_targets(pr, trees):
    """ids of nodes that are the operand of a Mir somewhere and also appear un-mirrored in an EARLIER part (shell_L / shell_R share S)"""
    seen, out = {}, set()
    def walk(n, part, acc):
        acc.add(id(n))
        if isinstance(n, pr.Mir): mirs.append((part, n.a))
        for a in ('a', 'b'):
            c = getattr(n, a, None)
            if isinstance(c, pr.N): walk(c, part, acc)
    order = list(trees)
    for i, p in enumerate(order):
        acc = set(); mirs = []; walk(trees[p], p, acc); seen[p] = (acc, mirs)
    for i, p in enumerate(order):
        for _, tgt in seen[p][1]:
            if any(id(tgt) in seen[q][0] for q in order[:i]) and not any(isinstance(x, pr.Op) and x.k == '+' and x.a is tgt for x in []): out.add(id(tgt))
    return out


# ------------------------------------------------------------------ source loading (read only; never builds)
def load(src, mods):
    sys.path.insert(0, src); cwd = os.getcwd(); os.chdir(src)
    try:
        import prims as pr
        M = {m: __import__(m) for m in mods}
        if 'carriage' not in M and 'carriage' in sys.modules: M['carriage'] = sys.modules['carriage']
    finally: os.chdir(cwd)
    return pr, M


def batch_ops(b, src, only=None):
    names = [n for n, v in P.items() if v['batch'] == b and v['how'] == 'csg' and (not only or n == only)]
    if not names: return None, [], {}
    mods = sorted({P[n]['mod'] for n in names})
    pr, M = load(src, mods + (['carriage'] if 'carriage' not in mods else []))
    allp = {}
    for m in mods: allp.update(M[m].parts()); allp.update(M[m].internals() if hasattr(M[m], 'internals') else {})
    trees = collections.OrderedDict((n, allp[n]['s']) for n in names)
    dz = BAR0 if mods == ['carriage'] else 0.0
    E = Emitter(pr, dz, M); E.mir_targets = mir_targets(pr, trees)
    for n, t in trees.items(): E.part(n, t)
    return E, E.ops, trees


# ------------------------------------------------------------------ dry run: every REST call, nothing sent
def doc_ids():
    d = json.load(open(os.path.join(OP, 'state', 'doc.json'))); e = json.load(open(os.path.join(OP, 'encl', 'state', 'doc.json')))
    return d, e


def calls_for(op, ps):
    if op['op'] in ('sketch', 'extrude', 'loft', 'boolean', 'mirror', 'delete', 'plane', 'points', 'hole'):
        return [('POST', f'{ps}/features', op['op'], op['key'], op['name'])]
    if op['op'] == 'meta':
        return [('GET', f'{ps}/parts', 'part list (find the new partId by the unite feature)', op['key'], ''),
                ('POST', f"/api/v6/metadata/d/<did>/w/<wid>/e/<eid>/p/<partId>", 'name + appearance + material', op['key'], P[op['part']]['label'])]
    return []


def dry(b, src, only=None, jf=None):
    d, e = doc_ids(); did, wid = d['did'], d['wid']
    E, ops, trees = batch_ops(b, src, only)
    out = []; studio = None
    names = [n for n, v in P.items() if v['batch'] == b and (not only or n == only)]
    if names: studio = STUDIO[P[names[0]]['studio']]
    print(f'# batch {b}: {BATCH[b]["title"]}\n# prerequisites: {BATCH[b]["pre"]}\n# document {did} workspace {wid}; studio "{studio}" (new studios are created by ecore.ensure_studio + Hole sizes reference)')
    ps = f'/api/v6/partstudios/d/{did}/w/{wid}/e/<{studio}>'
    pre = [('POST', f'/api/v6/documents/{did}/versions', 'named version', 'pre', f'pre covers26 batch {b} <date>'),
           ('GET', f'/api/v6/documents/d/{did}/w/{wid}/elements', 'tab list: studio / asm ids by name', 'pre', ''),
           ('GET', f'/api/v6/assemblies/d/{did}/w/{wid}/e/<{BATCH[b]["asm"]}>', 'asm definition: instances to retire, ground, Main interface (O56)', 'pre', '')]
    for c in pre: out.append(c)
    for op in ops: out.extend(calls_for(op, ps))
    for n in names:
        if P[n]['how'] == 'sm': out += [('POST', f'{ps}/features', 'sheet metal', f'{n} sm', ln) for ln in SM_STEPS[n]]
        if P[n]['how'] == 'inplace': out += [('POST' if not ln.startswith('GET') else 'GET', f'<{STUDIO[P[n]["studio"]]}>/features', 'in-place delta', f'{n} inplace', ln) for ln in INPLACE[n]]
    for c in out: print('%-5s %-70s %-14s %-28s %s' % (c[0], c[1][-70:], c[2], c[3][:28], c[4][:110]))
    cnt = collections.Counter(c[0] for c in out); feats = sum(1 for o in ops if o['op'] in ('sketch', 'extrude', 'loft', 'boolean', 'mirror', 'delete', 'plane', 'points', 'hole'))
    print(f'# {len(out)} calls ({dict(cnt)}), {feats} studio features from the CSG trees, {len(E.planes) if E else 0} offset planes; asm / screws / gate calls: see plan')
    if E: hole_report(b, E, only)
    if jf: json.dump(dict(batch=b, ops=ops, calls=out), open(jf, 'w'), indent=0, default=str)
    return out, ops


def hole_report(b, E, only=None):
    """main 12-12: the port report lists every screw-size hole that is NOT a Hole feature, with its reason"""
    nh = sum(x['n'] for x in E.holes); tip = round(sum(x['tip_in_material_mm3'] for x in E.holes), 2)
    rep = dict(batch=b, hole_features=E.holes, holes_as_hole_feature=nh, tip_cones_in_material_mm3=tip, cuts_instead_of_hole=E.cut_report)
    f = os.path.join(OUTD, f'hole_report_b{b}' + (f'_{only}' if only else '') + '.json'); json.dump(rep, open(f, 'w'), indent=1, default=str)
    print(f'# holes: {nh} as Hole features ({len(E.holes)} Hole ops; drill tips in material add {tip} mm3, O140); {len(E.cut_report)} screw-size holes kept as variable-sized cuts -> {f}')
    for c in E.cut_report: print(f"#   CUT {c['part']:12s} {c['var']:9s} d{c['d']} axis {c['axis']} at {c['at']} span {c['span']}: {c['reason']}")


# ------------------------------------------------------------------ sheet metal and in-place steps (spec; the writer follows them in order)
SM_STEPS = {
    'front_panel': [
        'sketch Right plane: plate outline x XP 109.25 (back face): y -103.5..103.5 z 336..1202.5, y -134.6..134.6 z 1202.5..1249.5, top notch y -72.5..72.5 z 1240..1249.5, '
        '+ flange-end relief notches at z 364 / 1188 on the y +-103.5 edges (O34; size per SCS .187 reliefs: the sharp model has none -> dv_design)',
        "sheetMetalStart THICKEN (col_native.thicken) 4.75 mm toward +x (front face x 114), radius 6.35, k 0.43 (lift_frame AL187 = fab.py SHEET[4.75])",
        'sheetMetalFlange x2 on the y +-103.5 edge segments z 364..1188: 25 mm back (-x), OUTER, 90 deg',
        'Hole x2 simple #m4Med (4.5; LESSONS F6 in sheet, the CadQuery source still has 4.2 -> dv_design until its next rebuild) at (y +-128, z 1226), start PART, BLIND 5.25 (O158: never THROUGH on a folded part), scope panel',
        'Hole x2 countersink 90 deg, countersink diameter 9.2 mm (screws(): "front_panel (90 deg countersink d9.2)", ORDER_LIST Codex V15; was d8 here), over #m4Med 4.5 at (y +-85, z 346), from the front face (x 114): the sharp model has a plain d4.5 -> dv_design',
        'flat pattern: check it appears; export DXF only after the gate'],
    'foot_bracket': [
        'sketch Right plane at x XF 104.5 (back face): front plate y -103.5..103.5 z 150..356 + wings to |y| 142 z 133.5..158 (+ the 83..90 step z 139..158), '
        'with the 4 bend reliefs 3 wide x 11.6 deep at |y| 49..52 and 80..83 cut in the outline (O34 / O49 inner loop)',
        'sheetMetalStart THICKEN 4.75 toward +x (front face x 109.25), radius 6.35, k 0.43',
        'sheetMetalFlange x2 arms: plate bottom edge |y| 52..80 at z 150, back (-x) to x 46.35 (ARMZ 150..154.75), OUTER',
        'sheetMetalFlange x2 arm tabs: arm end edge, down to z 119 (TABZ 119..154.2), then cut the tab outline (Prism in column.foot(): 52..80 / 143 / 92 / 133 / 141) as an inner sketch cut',
        'sheetMetalFlange x2 ears: wing side edges at |y| 142, back (-x) to x 68 (z 133.5..158), then the ear tab up to z 330 over x 68..98 (sheetMetalTab on the flange face)',
        'Hole x2 simple #m8Med (9.0) at (y +-80, z 130.95) BLIND 5.25 in the arm tabs (O158) (M8x22 lift end-angle screw, existing, + 1 washer: column.screws(); 2 washers leave 3.2 engaged, LESSONS)',
        'Hole x2 Tapped M4 (#m4Tap 3.41, col_native.tapped) at (y +-85, z 346), BLIND 5.25 / tapped to depth (O158) (panel bottom countersunk screws)',
        'Hole x4 Tapped M4 (#m4Tap) at (x 82, z 300 / 320), BLIND 5.25 in the ears (O158) (tier 1 foot screws)',
        'flat pattern: check reliefs 3 x 11.6 beside every arm bend; export DXF only after the gate, from the whole flat (O179: export.py takes the largest face only)'],
}
INPLACE = {
    'dome_L': ['GET Base cover features filtered to the dm* keys (base_ps.json ledger): confirm DM = base_v2 battery_dome with the pad at DOME_PAD (-152.2, 166.0), hole #m4',
               'split at y 0 (splitPart keepType KEEP_ALL, O59) if the live DM is not split yet; list every body',
               "ADD fins: Box F['roof'] / F['front'] (base_v2 enc_params.DOME_LT50['fin']) y 0..t, scoped to DM-L",
               "REMOVE screw holes y-axis at F['screws'] (not 'rear'): d #m4 on L", 'ADD lip boss x -399.2..-388.2 y 130+-7 z 250..266.5, REMOVE pilot #m4Self x-axis at (130, 258)',
               'ADD fill Cyl z at (-165, +-166) z 292.125..297.1 d19.2 (Codex V14 / CB05 12-13: the dead d19 pocket filled)',
               'REMOVE Box x -403..-400, y 0..0.05 (dome_R: -0.05..0), z 262..266.25 (12-13 gaps.py lip notch -> 0.30 lap)'],
    'dome_R': ['as dome_L mirrored, holes #m4Self (pilots) instead of #m4'],
    'crown': ['GET Column cover: C2 crown volume vs ci_r3.crown_new() STEP (r3a landed?) -> if not, the crown r3a delta first (crown porter, gap item 7)',
              'boolean UNION C2 crown + H1 carry handle (both native in Column cover; H1 ledger column_printed.json h1*) -> one part "C2 crown + H1 handle"',
              'gate vs out/crown.step; then splash items from crown_int (speaker grille, vent louvers, mic-port rings) only once released'],
    'shroud_front': ['REMOVE extrude box x 108.85..114.5, y -90..90, z 1230..1249.9 scoped to C2f (panel top clearance)'],
    'shroud_rear': ['boolean UNION C2r + C2rmw rear slot plug', 'REMOVE the 3 camera-screw bores again (cams.screws() "rear": d3.0 x 4 at the seat (Codex V11 12-13, column._bores; was d2.4), d4.5 x 75 back along -d)'],
    'led_rail_+Y': ['GET rail features: the keeper-finger features (they reached into the deleted ring): REDEFINE to zero depth / empty (O96: never delete mid-tree)',
                    'boolean UNION C4w Wi-Fi bulkhead bracket into the +Y rail (column.rf_bracket)', 'ADD Box x 20..43.5 y 111.1..114.6 z 1274..1282',
                    'ADD rail_tongue(): Box 2..53 x 111.1..118 x 1204..1272 + Box 20..43.5 x 111.1..114.6 x 1271..1282, REMOVE 2 y-holes d4.6 at (10 / 45, 1208)'],
    'led_rail_-Y': ['GET rail features: keeper fingers REDEFINE to zero (as +Y)'],
}


# ------------------------------------------------------------------ plan / ETA
SEC_PER_CALL = 6.0            # [E] POST /features on a growing studio incl. the 1.8-3 s throttle, regen and ledger write (spal1212 / c4 logs: 3-8 s)
FIXED_MIN = {'1': 45, '1b': 15, '1c': 30, '2': 75, '3': 90, '4': 90, '5': 170}      # [E] version, pre reads, EMU fixes, asm + screws + retire + gate, per batch
ASM_CALLS = {'1': 150, '1b': 30, '1c': 60, '2': 260, '3': 140, '4': 90, '5': 120}    # [E] inserts, mates, std inserts, replicates, deletes (nasm / nfast scale)


def plan(src):
    rows = []; tot = 0.0
    for b, v in BATCH.items():
        feats = None
        try:
            E, ops, _ = batch_ops(b, src)
            feats = sum(1 for o in ops if o['op'] not in ('meta',)) + 2 * sum(1 for o in ops if o['op'] == 'meta')
        except Exception as ex:
            print(f'# batch {b}: source not loadable ({type(ex).__name__}: {ex}); counts from the static table only')
        sm = sum(len(SM_STEPS.get(n, [])) for n, p in P.items() if p['batch'] == b)
        ip = sum(len(INPLACE.get(n, [])) for n, p in P.items() if p['batch'] == b) * 4
        calls = (feats or 0) + sm + ip + ASM_CALLS[b]
        h = (calls * SEC_PER_CALL / 60 + FIXED_MIN[b]) / 60; tot += h
        rows.append((b, v['title'], feats, sm, ip, ASM_CALLS[b], calls, round(h, 1)))
    print('| batch | parts | CSG features | SM steps | in-place calls | asm calls | calls | writer-slot h [E] |\n|---|---|---|---|---|---|---|---|')
    for r in rows: print('| ' + ' | '.join(str(x) for x in r) + ' |')
    print(f'| all | | | | | | | {round(tot, 1)} |')


# ------------------------------------------------------------------ EMU: CadQuery replay of the op list (no Onshape)

def xor_robust(A, B, nslab=None, tag='', fz=0.05):
    """|A xor B| measured slab by slab along the longest axis (slabs also keep the boolean memory small: base_FL/FR step ref OOM).
    12-14 b2v5 (base_FL/FR/RL/RR xor 0.7-1.3e6 with dvol 0.001 %): on near-coincident faces (~0.02 mm apart) the PLAIN cuts return the whole slab
    both ways and the common returns 0, a self-consistent "disjoint" answer, and the old common fallback accepted a common of 0. Point sampling of
    RR slab 0 (120k points, 0 disagree) showed the true xor is ~0. Now: FUZZY cuts both ways (fuzzy value fz = 0.05 mm = the accepted sliver rule:
    differences thinner than that are not counted), checked by the volume balance |A_i| - |A_i - B_i| == |B_i| - |B_i - A_i| (both are |A_i & B_i|,
    so a cut that fails to empty or to full breaks it; the unreliable common is never used). If the fuzzy pair fails the balance, the plain pair is
    tried with the same check; a slab where neither balances is a bad slab and the whole measurement is None (the gate fails it).
    Returns (xor, info)."""
    import cadquery as cq
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut; from OCP.TopTools import TopTools_ListOfShape
    vol = lambda sh: sum(q.Volume() for q in sh.Solids()) if sh is not None else 0.0
    def fcut(x, y):
        op_ = BRepAlgoAPI_Cut(); la, lb = TopTools_ListOfShape(), TopTools_ListOfShape(); la.Append(x.wrapped); lb.Append(y.wrapped)
        op_.SetArguments(la); op_.SetTools(lb); op_.SetFuzzyValue(fz); op_.Build()
        if not op_.IsDone() or op_.Shape().IsNull(): return None
        return vol(cq.Shape.cast(op_.Shape()))
    a, b = A.BoundingBox(), B.BoundingBox()
    lo = [min(a.xmin, b.xmin) - 1, min(a.ymin, b.ymin) - 1, min(a.zmin, b.zmin) - 1]; hi = [max(a.xmax, b.xmax) + 1, max(a.ymax, b.ymax) + 1, max(a.zmax, b.zmax) + 1]
    ax = max(range(3), key=lambda i: hi[i] - lo[i]); n = nslab or max(1, min(12, int((A.Volume() + B.Volume()) / 1.5e5)))
    tot, bad, how = 0.0, [], collections.Counter()
    for i in range(n):
        l_, h_ = list(lo), list(hi); l_[ax] = lo[ax] + (hi[ax] - lo[ax]) * i / n; h_[ax] = lo[ax] + (hi[ax] - lo[ax]) * (i + 1) / n
        bx = cq.Solid.makeBox(*(h_[k] - l_[k] for k in range(3)), cq.Vector(*l_))
        ai, bi = A.intersect(bx), B.intersect(bx); va, vb = vol(ai), vol(bi)
        if va < 1e-6 and vb < 1e-6: continue
        if va < 1e-6 or vb < 1e-6: tot += va + vb; how['one-sided'] += 1; continue
        tl = max(5.0, 5e-5 * (va + vb))      # tl: STEP surface re-approximation (rail -Y: |dV| 4.3, no cut volume)
        got = None
        for nm, f_ in (('fuzzy', lambda: (fcut(ai, bi), fcut(bi, ai))), ('plain', lambda: (vol(ai.cut(bi)), vol(bi.cut(ai))))):
            xa, xb = f_()
            if xa is None or xb is None or xa < -tl or xb < -tl or xa > va + tl or xb > vb + tl: continue
            if abs((va - xa) - (vb - xb)) <= tl: got = max(xa + xb + abs((va - xa) - (vb - xb)), abs(va - vb)); how[nm] += 1; break     # mismatch counted; |A xor B| >= ||A| - |B||
        if got is None: bad.append(i); how['invalid'] += 1
        else: tot += got
    info = dict(slabs=n, axis='xyz'[ax], fuzzy=fz, how=dict(how), bad_slabs=bad)
    if tag: print(f'   {tag}: xor {tot:.2f} mm3 via {info}', flush=True)
    return (None if bad else max(0.0, tot)), info

def emu(b, src, only=None):
    import cadquery as cq
    E, ops, trees = batch_ops(b, src, only); B = {}; SK = {}; res = {}
    def wire(plane, loop, off=None):
        def V(u, v, a=0.0):
            return cq.Vector(*({'Top': (u, v, a), 'Front': (u, a, v), 'Right': (a, u, v)}[plane]))
        if loop[0][0] == 'C': g = loop[0]; return 'C', (g[1], g[2], g[3])
        es = []
        for g in loop:
            if g[0] == 'L': es.append(cq.Edge.makeLine(V(g[1], g[2], off or 0), V(g[3], g[4], off or 0)))
            else:
                u0, v0, u1, v1, cu, cv, r, ccw = g[1:]; a0 = math.atan2(v0 - cv, u0 - cu); a1 = math.atan2(v1 - cv, u1 - cu)
                da = (a1 - a0) % (2 * math.pi) if ccw else -((a0 - a1) % (2 * math.pi)); am = a0 + da / 2
                es.append(cq.Edge.makeThreePointArc(V(u0, v0, off or 0), V(cu + r * math.cos(am), cv + r * math.sin(am), off or 0), V(u1, v1, off or 0)))
        return 'W', cq.Wire.assembleEdges(es)
    def solid_ext(op):
        sk = SK[op['sk']]; ax = op['axis']; d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax]; L = op['a1'] - op['a0']; out = None
        for kind, w in sk['w']:
            if kind == 'C':
                u, v, dd = w; o = {'x': (op['a0'], u, v), 'y': (u, op['a0'], v), 'z': (u, v, op['a0'])}[ax]
                s = cq.Solid.makeCylinder(dd / 2, L, cq.Vector(*o), cq.Vector(*d))
            else:
                s = cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(*d) * L).translate(cq.Vector(*d) * op['a0'])
            s = cq.Workplane(obj=s); out = s if out is None else out.union(s)
        return out
    def U(keys):
        out = None
        for k in keys:
            if k in B and B[k] is not None: out = B[k] if out is None else out.union(B[k])
        return out
    for op in ops:
        k = op['op']
        if k == 'plane': continue
        if k == 'sketch':
            pl = op['plane'] if isinstance(op['plane'], str) else PLANE[op['plane'][2]]
            off = None if isinstance(op['plane'], str) else op['plane'][3]
            SK[op['key']] = dict(w=[wire(pl, l, off) for l in op['loops']], plane=pl)
        elif k == 'extrude':
            s = solid_ext(op)
            if op['mode'] == 'NEW': B[op['key']] = s
            else: _apply(B, op, s)
        elif k == 'loft':
            ws = [SK[p]['w'][0][1] for p in op['profiles']]; s = cq.Workplane(obj=cq.Solid.makeLoft(ws, True))
            if op['mode'] == 'NEW': B[op['key']] = s
            else: _apply(B, op, s)
        elif k == 'points': continue
        elif k == 'hole':                                     # a Hole = the cylinder from its entry plane to its end (BLIND; the tip was checked to cut nothing)
            ax = op['axis']; d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax]; s_ = None
            for (u, v), e in zip(op['pts'], op['entries']):
                a = e if op['dir'] > 0 else e - op['depth']; o = {'x': (a, u, v), 'y': (u, a, v), 'z': (u, v, a)}[ax]
                c = cq.Workplane(obj=cq.Solid.makeCylinder(op['d'] / 2, op['depth'], cq.Vector(*o), cq.Vector(*d)))
                if op.get('tips') and any(op['tips']):          # 118 deg drill tip at the blind end (O140)
                    r_ = op['d'] / 2; h_ = r_ / math.tan(math.radians(59)); t_end = e + op['dir'] * op['depth']; dd = tuple(op['dir'] * q for q in d)
                    oe = {'x': (t_end, u, v), 'y': (u, t_end, v), 'z': (u, v, t_end)}[ax]
                    c = c.union(cq.Workplane(obj=cq.Solid.makeCone(r_, 0.0, h_, cq.Vector(*oe), cq.Vector(*dd))))
                s_ = c if s_ is None else s_.union(c)
            _apply(B, dict(op, mode='REMOVE'), s_)
        elif k == 'mirror': B[op['key']] = U(op['bodies']).mirror('XZ')
        elif k == 'delete':
            for x in op['bodies']: B[x] = None
        elif k == 'boolean':
            if op['kind'] == 'UNION':
                u = U(op['tools'])
                for x in op['tools']: B[x] = None
                B[op['tools'][0]] = u
            elif op['kind'] == 'SUBTRACTION':
                t = U(op['tools']); g = U(op['targets'])
                for x in op['tools'] + op['targets']: B[x] = None
                B[op['targets'][0]] = g.cut(t)
            else:
                ks = op['tools']; r = B[ks[0]]
                for x in ks[1:]: r = r.intersect(B[x]) if B.get(x) is not None else r
                for x in ks: B[x] = None
                B[ks[0]] = r
        elif k == 'meta':
            w = U(op['bodies']); v = w.val(); bb = v.BoundingBox()
            if REF_TREE: ref = trees[op['part']].cq()                     # --ref tree: emitter self-check against the source tree itself (no STEP needed)
            else: ref = cq.importers.importStep(os.path.join(H, 'out', op['part'] + '.step'))
            if E.dz: ref = ref.translate((0, 0, E.dz))
            rv = ref.val(); rb = rv.BoundingBox()
            dv = (v.Volume() / rv.Volume() - 1) * 100; db = max(abs(a - c) for a, c in zip((bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax), (rb.xmin, rb.ymin, rb.zmin, rb.xmax, rb.ymax, rb.zmax)))
            xo, xinfo = xor_robust(v, rv, tag=op['part']); ex = ms = None      # 12-14: slab xor with per-slab consistency checks (replaces whole-part cut + glitch fallbacks)
            xtol = max(25.0, 1e-4 * rv.Volume())      # 12-13 main: xor is part of the gate (tier_2 --ref step had dvol ok but xor 3.86e6); 25 mm3 floor covers drill tips (<= 4.3 each, O140) + tessellation
            ok = abs(dv) <= 0.1 and db <= 0.01 and len(w.solids().vals()) == 1 and xo is not None and 0 <= xo <= xtol
            if (xo is None or xo > xtol or os.environ.get('EMU_DIFF')) and os.environ.get('EMU_DIFF', '1') != '0':
                ex, ms = w.cut(ref), ref.cut(w)
                for tag_, o_ in (('extra in emu', ex), ('missing in emu', ms)):
                    for sd in o_.solids().vals():
                        if sd.Volume() > 0.5: bx = sd.BoundingBox(); print(f'   {op["part"]} {tag_}: {sd.Volume():.1f} mm3 bbox x {bx.xmin:.2f}..{bx.xmax:.2f} y {bx.ymin:.2f}..{bx.ymax:.2f} z {bx.zmin:.2f}..{bx.zmax:.2f}', flush=True)
            res[op['part']] = dict(vol=round(v.Volume(), 2), ref=round(rv.Volume(), 2), dvol_pct=round(dv, 4), dbbox=round(db, 4), xor_mm3=None if xo is None else round(xo, 2), xor_how=xinfo, xor_tol=round(xtol, 1), solids=len(w.solids().vals()), PASS=ok)
            print(('PASS ' if ok else 'FAIL ') + op['part'], res[op['part']], flush=True)
    json.dump(res, open(os.path.join(OUTD, f'emu_b{b}' + ('_tree' if REF_TREE else '') + (f'_part_{only}' if only else '') + '.json'), 'w'), indent=1)      # 12-13 Astra 14: a --part replay no longer overwrites the batch result
    print('EMU', 'ALL PASS' if res and all(r['PASS'] for r in res.values()) else 'NOT ALL PASS')


def _apply(B, op, s):
    scope = [k for k in op['scope'] if B.get(k) is not None]
    if op['mode'] == 'ADD':
        hit = [k for k in scope if B[k].intersect(s).val().Volume() > 1e-6 or B[k].val().distance(s.val()) < 1e-6]
        if not hit: B[op['key']] = s; return                        # Onshape leaves a non-touching ADD as its own body: the final unite joins it
        B[hit[0]] = B[hit[0]].union(s)
        for k in hit[1:]: B[hit[0]] = B[hit[0]].union(B[k]); B[k] = None
    elif op['mode'] == 'REMOVE':
        for k in scope: B[k] = B[k].cut(s)
    else:
        for k in scope: B[k] = B[k].intersect(s)


# ------------------------------------------------------------------ WRITE back end (only with --write; never run in this session)
def write(b, src, stage, only=None):
    sys.path[:0] = [os.path.join(OP, 'encl'), OP, '/Users/yl526/Documents/ChatGPT/cad/products/onshape-workshop/tools']
    os.environ.setdefault('WS_ROUTE', 'session'); os.environ['OSH_SINGLE_TRY'] = '1'
    assert os.environ.get('OSH_PROFILE') in ('main', 'mates', 'station', 'review', 'night', 'acrylic-port'), 'export OSH_PROFILE first (O32)'   # 12-14: acrylic-port (covers, uncapped account)
    emuf = os.path.join(OUTD, f'emu_b{b}.json'); pf = os.path.join(OUTD, f'emu_b{b}_part_{only}.json'); tf = os.path.join(OUTD, f'emu_b{b}_tree.json')
    whole = os.path.exists(emuf) and all(r['PASS'] for r in json.load(open(emuf)).values())
    part = bool(only) and all(os.path.exists(x) and json.load(open(x)).get(only, {}).get('PASS') and (json.load(open(x))[only].get('xor_mm3') or 0) >= 0 for x in (pf, tf))      # 12-14: per-part step + tree replays (b2v4 ran one part per process); a negative xor is not a pass
    assert stage == 'meta' or whole or part, f'{emuf} (or {pf} + {tf} for --part): EMU replay must PASS first'      # meta only reads, gates each part itself and names only on PASS
    import osh, fb as FB, ecore as E, flatb, ws
    sub = {'Carriage cover 26': 'carriage26', 'Base cover 26': 'base26', 'Column cover 26': 'column26', 'Column cover': 'column', 'Base cover': 'base'}
    names = [n for n, v in P.items() if v['batch'] == b and (not only or n == only)]
    st = STUDIO[P[names[0]]['studio']]; E.NAMES.update({'carriage26': 'Carriage cover 26', 'base26': 'Base cover 26', 'column26': 'Column cover 26'})
    E.use(sub[st], ledger=f'covers26_{sub[st]}_ps')
    from ecore import add, fid
    Q = FB.Q
    def bodies(keys): return Q('qUnion([' + ', '.join(f'qCreatedBy(makeId("{fid(k)}"), EntityType.BODY)' for k in keys) + '])')
    def sketch(op):
        if isinstance(op['plane'], str): pq = FB.plane(op['plane'])
        else: pq = FB.created(fid(op['plane'][1]), 'FACE')
        s = E.S(op['name'], pq); segs = [l for l in op['loops'] if l[0][0] != 'C']
        if segs: flatb.sketch_loops(s, segs)
        for i, l in enumerate(op['loops']):
            if l[0][0] == 'C':
                _, u, v, d, var = l[0]; e = f'c{i}'; s.circle(e, (u, v), d / 2); s.at(e + '.center', u, v); s.diameter(e, var or f'{d} mm')
        return s.build()
    def extrude(op):
        a0, a1, ax = op['a0'], op['a1'], op['axis']
        scope = bodies(op['scope']) if op['scope'] else None; mode = op['mode'] if op['mode'] != 'INTERSECT' else 'INTERSECT'
        if ax == 'y':        # Front plane (normal -Y): start at y1, extrude toward -Y (base_native.yext)
            so = (f'{abs(r5(a1))} mm', a1 > 0) if abs(a1) > 1e-9 else None
        else:                # Top (+Z) / Right (+X): base_native.zext / xext
            so = (f'{abs(r5(a0))} mm', a0 < 0) if abs(a0) > 1e-9 else None
        return FB.extrude(op['name'], Q(f'qSketchRegion(makeId("{fid(op["sk"])}"), false)'), f'{r5(a1 - a0)} mm', op=mode, start_offset=so, scope=scope)   # all regions (O93)
    def loft(op, rev=False):
        ps = [FB.p_enum('bodyType', 'ExtendedToolBodyType', 'SOLID'), FB.p_enum('operationType', 'NewBodyOperationType', op['mode']),
              {"btType": "BTMParameterArray-2025", "parameterId": 'sheetProfilesArray', "items": [{"btType": "BTMArrayParameterItem-1843", "parameters": [FB.p_q('sheetProfileEntities', Q(f'qSketchRegion(makeId("{fid(k)}"), false)'))]} for k in (op['profiles'][::-1] if rev else op['profiles'])]}]
        ps += FB._scope(op['mode'], bodies(op['scope']) if op['scope'] else None); return FB.feature('loft', op['name'], ps)
    if stage == 'parts':
        E_, ops, _ = batch_ops(b, src, only)
        done = set(E.led().keys())
        for op in ops:
            if op['key'] in done: continue                         # resumable: the ledger holds every feature already landed (O23: one process only)
            k = op['op']
            if k == 'plane': add(op['key'], FB.offset_plane(op['key'], FB.plane(op['base']), f"{abs(op['offset'])} mm", flip=(op['offset'] < 0) != (op['base'] == 'Front')))   # 12-13 probe: flip moves the plane to the other side of its base, keeps the base normal + sketch axes; Front's normal is -y, so +y needs flip
            elif k == 'sketch': add(op['key'], sketch(op))
            elif k == 'extrude': add(op['key'], extrude(op))
            elif k == 'loft':
                try: add(op['key'], loft(op))
                except ws.WSError as e_:                         # 12-14 base_ML#0009: a ruled loft that ERRORs from the lower section regenerates OK from the upper one (O-LOFTREV1)
                    if '-> ERROR' not in str(e_): raise
                    E.delete(op['key']); add(op['key'], loft(op, rev=True)); print('   loft retried with the profiles reversed:', op['key'], flush=True)
            elif k == 'points':
                sp = E.S(op['name'], FB.plane(op['plane']) if isinstance(op['plane'], str) else FB.created(fid(op['plane'][1]), 'FACE'))
                for i, (u, v) in enumerate(op['pts']): sp.point(f'h{i}', (u, v)); sp.at(f'h{i}', u, v)
                add(op['key'], sp.build())
            elif k == 'hole':                                  # Hole sizes variable, start SKETCH, BLIND to the same end; drill sense per O169: the default drills AGAINST the plane normal
                # 12-13 first write: start PART + BLIND regenerates ERROR in Onshape (THROUGH or SKETCH work). try_hole already proved no material of the part lies
                # between the sketch plane and the entry (O41 'pre' check), so a SKETCH-start BLIND to |entry - plane| + depth cuts exactly the same solid.
                nsign = {'z': 1, 'x': 1, 'y': -1}[op['axis']]; pa = op.get('plane_at', 0.0); grp = collections.OrderedDict()
                for i, e in enumerate(op['entries']): grp.setdefault(round(abs(e - pa) + op['depth'], 4), []).append(i)
                for j, (dsk, idx) in enumerate(grp.items()):
                    add(op['key'] + ('' if j == 0 else f' e{j}'), FB.hole(op['name'].replace('(start PART)', f'(start SKETCH, {dsk:g} from the plane)'), [FB.skpoint(fid(op['sk']), f'h{i}') for i in idx],
                                       [bodies(op['scope'])], op['var'], flip=(op['dir'] == nsign), start='SKETCH', end='BLIND', depth=f"{dsk} mm"))
            elif k == 'boolean':
                if op['kind'] == 'SUBTRACTION': add(op['key'], FB.boolean(op['name'], 'SUBTRACTION', bodies(op['tools']), bodies(op['targets'])))
                else:                                          # 12-13: Onshape ADD extrudes already merge every scope body they touch, so the part may be one body here and a
                    # UNION of one body regenerates ERROR. Drop it (ledger 'SKIP'); the gate's one-body-per-part check catches a real failure.
                    import bcore, ws
                    try: add(op['key'], FB.boolean(op['name'], op['kind'], bodies(op['tools'])))
                    except ws.WSError as x_:
                        if '-> ERROR' not in str(x_): raise
                        E.delete(op['key']); bcore.osh.state(bcore.LEDGER, {op['key']: 'SKIP'}); print('skip', op['key'], '(one body already: ADD merged it)', flush=True)
            elif k == 'mirror': add(op['key'], FB.mirror_bodies(op['name'], bodies(op['bodies']), FB.plane('Front'), merge=False))
            elif k == 'delete': add(op['key'], FB.feature('deleteBodies', op['name'], [FB.p_q('entities', bodies(op['bodies']))]))
            elif k == 'meta': E.st(f'covers26_{sub[st]}_parts', {op['part']: op['bodies']})        # partId looked up by body at the meta stage (O12 / O88)
            print('landed', op['key'], flush=True)
        return
    if stage == 'meta':                                          # 12-13: part gate + name / colour / material. Each covers26 part is matched to the Onshape part whose
        import cadquery as cq, urllib.parse as U_                # precise bbox is nearest its reference STEP; PASS = dvol <= 0.05 % and dbbox <= 0.05 mm, and exactly one
        E_, _o, _ = batch_ops(b, src, only)                       # studio part inside the reference bbox (one body per part). Metadata only on PASS.
        c, ps = osh.api('GET', f"/api/v6/parts/d/{E.DID}/w/{E.WID}/e/{E.D['ps']}"); assert c == 200, (c, ps)
        c, mp = osh.api('GET', E.PS + '/massproperties', {'massAsGroup': 'false'}); assert c == 200, (c, str(mp)[:300])
        vol = {k: v['volume'][0] * 1e9 for k, v in mp['bodies'].items()}; bbs = {p['partId']: E.bbox(p['partId']) for p in ps}
        mf = os.path.join(OUTD, f'meta_b{b}.json'); res = json.load(open(mf)) if os.path.exists(mf) else {}; ok = True
        for n in [x for x in names if P[x]['how'] == 'csg']:          # sheet metal / in-place parts have their own stages and gates
            ref = cq.importers.importStep(os.path.join(H, 'out', n + '.step'))
            if E_.dz: ref = ref.translate((0, 0, E_.dz))
            rv = ref.val(); rb = rv.BoundingBox(); R = [rb.xmin, rb.ymin, rb.zmin, rb.xmax, rb.ymax, rb.zmax]
            dist = lambda p: max(abs(x - y) for x, y in zip(bbs[p], R))
            pid = min(bbs, key=dist); db = dist(pid); dv = (vol[pid] / rv.Volume() - 1) * 100
            pn = {p['partId']: p.get('name', '') for p in ps}             # 12-14: a named neighbour (curtain_L sits inside shell_L's bbox) is not a stray body; strays are unnamed 'Part N'
            inside = [p for p in bbs if all(bbs[p][i] >= R[i] - 0.1 for i in range(3)) and all(bbs[p][i] <= R[i] + 0.1 for i in range(3, 6)) and (p == pid or pn[p].startswith('Part '))]
            xo = None; xtol = max(25.0, 1e-4 * rv.Volume())
            if (abs(dv) <= 0.05 or abs(vol[pid] - rv.Volume()) <= xtol) and db <= 0.1 and inside == [pid]:       # coarse filter (Onshape mass properties / precise bbox carry ~0.005 % / ~0.08 mm slack: collar 12-13)
                import time as T_                                         # then the real check: export the Onshape part as STEP and xor it with the reference (EMU tolerance)
                c, t_ = osh.api('POST', f"/api/v6/partstudios/d/{E.DID}/w/{E.WID}/e/{E.D['ps']}/translations", body={'formatName': 'STEP', 'partIds': pid, 'storeInDocument': False}); assert c == 200, (c, str(t_)[:300])
                for _ in range(40):
                    T_.sleep(6); c, t2 = osh.api('GET', f"/api/v9/translations/{t_['id']}")
                    if isinstance(t2, dict) and t2.get('requestState') not in (None, 'ACTIVE'): break
                assert t2.get('requestState') == 'DONE', t2
                c, fx = osh.api('GET', f"/api/v6/documents/d/{t2['documentId']}/externaldata/{t2['resultExternalDataIds'][0]}")
                xf = os.path.join(OUTD, 'xport', f'{n}.step'); os.makedirs(os.path.dirname(xf), exist_ok=True); open(xf, 'w').write(fx if isinstance(fx, str) else json.dumps(fx))
                A_ = cq.importers.importStep(xf).val(); ab = A_.BoundingBox()
                if max(ab.xlen, ab.ylen, ab.zlen) < 2: A_ = A_.scale(1000.0)
                xo, _xi = xor_robust(A_, rv, tag=n)      # 12-14: same slab xor as the EMU
                if xo is None or xo > max(25.0, 1e-4 * rv.Volume()):      # 12-14 base_MR (4 reversed lofts): slab fallbacks read 534 on 0.023-mm slivers. Surface-noise rule:
                    pcs = [q for q in list(A_.cut(rv).Solids()) + list(rv.cut(A_).Solids()) if q.Volume() > 0.05]      # pass only if every plain-cut piece is a sliver
                    th = max([2 * q.Volume() / max(1e-9, sum(f_.Area() for f_ in q.Faces())) for q in pcs] or [0.0]); xp = sum(q.Volume() for q in pcs)
                    print(f'   {n}: plain-cut pieces {len(pcs)}, total {xp:.2f} mm3, thickest mean {th:.4f} mm', flush=True)
                    if th <= 0.05: xo = xp; print(f'   {n}: every difference is a sliver <= 0.05 mm thick (STEP spline re-approximation): xor taken as the plain-cut total', flush=True)
            xtol = max(25.0, 1e-4 * rv.Volume())
            g = xo is not None and 0 <= xo <= xtol and len(A_.Solids()) == 1; ok = ok and g      # fuzzy-common xor can read slightly negative (precision ~1e-4 vol)
            row = dict(pid=pid, vol=round(vol[pid], 2), ref=round(rv.Volume(), 2), dvol_pct=round(dv, 5), dbbox=round(db, 4), parts_in_bbox=len(inside), xor_mm3=None if xo is None else round(xo, 2), xor_tol=round(xtol, 1), PASS=g)
            if g:
                mname, dens, rgb = MAT[P[n]['mat']]
                m = {'id': mname.replace(' ', ''), 'displayName': f"{mname} ({P[n]['mat']})", 'libraryName': '', 'properties': [{'name': 'DENS', 'value': str(round(dens * 1000)), 'units': 'kg/m^3', 'description': 'Density'}]}
                props = [{'propertyId': '57f3fb8efa3416c06701d60d', 'value': P[n]['label']}, {'propertyId': '57f3fb8efa3416c06701d60c', 'value': {'color': {'red': rgb[0], 'green': rgb[1], 'blue': rgb[2]}, 'opacity': 255}},
                         {'propertyId': '57f3fb8efa3416c06701d615', 'value': m}]
                c, r_ = osh.api('POST', f"/api/v6/metadata/d/{E.DID}/w/{E.WID}/e/{E.D['ps']}/p/{U_.quote(pid, safe='')}", body={'jsonType': 'metadata-part', 'partId': pid, 'properties': props})
                row['meta'] = c; ok = ok and c == 200
            res[n] = row; print(('GATE PASS' if g else 'GATE FAIL'), n, row, flush=True)
        json.dump(res, open(mf, 'w'), indent=1)
        if not ok: raise SystemExit(f'meta b{b}: gate FAILED, stop before the asm stage')
        return
    raise SystemExit(f'stage {stage}: run the existing tool named in ONSHAPE_PORT_PLAN.md (meta: spal1212/meta.py pattern; asm: encl/nasm.py with SPEC from '
                     f'out/onshape/nasm_spec_b{b}.json; screws: encl/nfast.py seeds + UI-born Replicates (O86); retire: delete old instances + mates (O38); gate: gate_onshape.py)')


# ------------------------------------------------------------------ asm / screw spec (written by dry for the nasm / nfast stages)
def owner(joins):
    """12-13 Astra B7: a screw belongs to the ONE part on the left of its 'a > b' joins text (was: any name token anywhere, so tier_3 > estop_frame landed in batches 3 and 4)"""
    tok = joins.split('>')[0].split('(')[0].split('+')[0].strip().split()[0]
    tok = {'lead': 'curtain'}.get(tok, tok)      # 12-14: 'lead grommet > deck guard roof boss' = part key curtain (the LT-floor deck-guard hang screws stay with the arm: owner None)
    hits = [n for n in P if n == tok or n.startswith(tok) or tok in n]
    return hits[0] if len(hits) >= 1 else None


def asm_spec(b, src):
    names = [n for n, v in P.items() if v['batch'] == b]
    mods = sorted({P[n]['mod'] for n in names}); pr, M = load(src, mods)
    scr = []
    for m in mods:
        for row in M[m].screws():
            nm, joins, key, p, d = row
            if owner(joins) in names: scr.append(dict(name=nm, joins=joins, screw=key, seat=[round(float(x) + (BAR0 if (m == 'carriage' and i == 2) else 0.0), 3) for i, x in enumerate(p)], dir=[float(x) for x in d]))      # 12-13 Astra B7: carriage seats in the studio frame (+BAR0, as the solids)
    inst = {n: [[0.0, 0.0, 0.0]] for n in names}                   # 12-13 Astra B7: explicit instance manifest (translation from the modelled pose)
    if 'curtain' in inst: import carriage as _CAR; inst['curtain'].append(dict(rotz_deg=round(_CAR.GRM_ROT[0], 4), about=[round(_CAR.GRM_ROT[1][0], 4), 0.0]))   # 12-14 s5 swap: carriage.GRM_ROT (roof grommets on the lean line; was -124 about (262.5404, 0))      # 12-14: the -Y grommet is the y mirror = this rotation (part symmetric about its lead line)
    if 'mic_disc' in inst:
        (x0, y0), *_ = M['column'].MIC_PORTS; inst['mic_disc'] = [[float(x - x0), float(y - y0), 0.0] for x, y in M['column'].MIC_PORTS[:4]]
    spec = dict(batch=b, asm=BATCH[b]['asm'], insert_at_identity=names, instances=inst, colour_material={n: MAT[P[n]['mat']] for n in names}, screws=scr,
                rule='one Fastened implicit mate per instance on its first screw axis to its carrier (nasm axis rule); screws: nfast seed + Replicate on the carrier circles')
    f = os.path.join(OUTD, f'nasm_spec_b{b}.json'); json.dump(spec, open(f, 'w'), indent=1, default=str); print('wrote', f, len(scr), 'screws')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['plan', 'dry', 'emu', 'run', 'spec'])
    ap.add_argument('--batch', default='1'); ap.add_argument('--part'); ap.add_argument('--src', default=H); ap.add_argument('--json')
    ap.add_argument('--stage', choices=STAGES); ap.add_argument('--write', action='store_true'); ap.add_argument('--slot-from-main'); ap.add_argument('--ref', choices=['step', 'tree'], default='step')
    a = ap.parse_args()
    if a.cmd == 'plan': plan(a.src)
    elif a.cmd == 'dry': dry(a.batch, a.src, a.part, a.json)
    elif a.cmd == 'spec': asm_spec(a.batch, a.src)
    elif a.cmd == 'emu': REF_TREE = a.ref == 'tree'; emu(a.batch, a.src, a.part)
    elif a.cmd == 'run':
        if not (a.write and a.slot_from_main and a.stage):
            print('run without --write --slot-from-main <msg> --stage <stage> is a dry run:'); dry(a.batch, a.src, a.part, a.json)
        else: write(a.batch, a.src, a.stage, a.part)
