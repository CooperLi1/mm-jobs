"""P1P plates for the parts needed first to build the core lift (user 2026-12-15: "slice a new file for the p1p that has all the things ill need
urgently to build the core base + lift assembly tmrw (sliders come to mind, make sure they're labelled)" + "add brims btw").
  python slice_p1p_urgent.py prep    layout -> out/slice_lift_base_pla/P1PU/plateN_in.3mf (one NAMED object per part), layout.json, plates_P1PU.png
  python slice_p1p_urgent.py run     Bambu Studio CLI (through handoff/local_run.sh) -> plateN.gcode.3mf, previews, results.json
Machine Bambu Lab P1P 0.4, 0.20 Standard (user 12-15), black Elegoo PETG (_EL overrides), CLAMP walls / infill (slice_lift_base.py), brim outer 4 mm.
Strips are up to 320 long and the bed is 256: every long part lies on the diagonal front-right -> back-left (the P1P exclusion is front-left).
Parts and meshes come from slice_lift_base_parts.json / slice_lift_base.mesh (strip cache out/slice_pla/meshes.npz, engraved label on the neck face)."""
import os, sys, json, re, zipfile, subprocess, time, numpy as np
import slice_lift_base as SL
S = os.environ.get('P1P_SET', 'P1PU'); OUT = os.path.join(SL.OUT, S); BED = 256.0; BRIM = 4.0; EXC = (18.0, 28.0)      # bed_exclude_area 0..18 x 0..28 (front-left)
INFL = BRIM + 0.4; EDGE = 7.0      # brims must NOT overlap (Bambu: 'gcode path conflicts' with a 6 mm gap, 12-15). EDGE 7: the wing supports print 4.35 mm outside the part outline (plate 1 first slice: support moves at X 256.095 / Y -0.337, off the bed)
# urgency = build order (BUILD_ROBOT1 step 4 / 11; TNUT_CHECKLIST): bottom-entry upright strips, crossbar strips + gusset keepers, top-entry strips, then the clamp-on parts
# user 12-15: 'first im gonna build the lift base interface + mount rails' -> first the strips for the foot brackets and end angles (E1 L1 F1 M1, A1 B1 G1 H1), then the
# rail strips (F2-F4, M2-M4), then the rest in build order (BK12 plate C1 D1, crossbar + keepers, the other top-entry strips, clamp-on parts)
ORDER = ['E1', 'L1', 'F1', 'M1', 'A1', 'B1', 'G1', 'H1', 'F2', 'M2', 'F3', 'M3', 'F4', 'M4',
         'C1', 'D1', 'L2', 'N1', 'N2', 'P1', 'P2', 'Q1', 'Q2', 'R1', 'R2', 'keeper Lp', 'keeper R1', 'keeper L2', 'keeper R2',
         'A2', 'G2', 'E3', 'E2', 'L4', 'L3', 'B2', 'H2',
         'switch mount', 'tie holder', 'chain adapter']
if S == 'P1PM':      # skipped: foot / end-angle / rail / cable-holder strips (the bracket sits on the base plate, or the rail's own holes space the nuts)
    ORDER = ['E1', 'C1', 'D1', 'N1', 'N2', 'P1', 'P2', 'keeper Lp', 'keeper R1', 'keeper L2', 'keeper R2', 'A2', 'G2', 'B2', 'H2', 'Q1', 'Q2', 'R1', 'R2', 'switch mount', 'tie holder', 'chain adapter']
U = np.array([-1.0, 1.0]) / np.sqrt(2); N = np.array([1.0, 1.0]) / np.sqrt(2); C0 = np.array([BED / 2, BED / 2])
def rect(c, hw, hd, a, infl=0.0):
    ca, sa = np.cos(a), np.sin(a); ax = np.array([[ca, sa], [-sa, ca]]); h = np.array([hw + infl, hd + infl])
    return c, ax, h, np.array([c + sx * h[0] * ax[0] + sy * h[1] * ax[1] for sx in (-1, 1) for sy in (-1, 1)])
def sat(A, B):
    for ax in (A[1][0], A[1][1], B[1][0], B[1][1]):
        pa = A[3] @ ax; pb = B[3] @ ax
        if pa.max() <= pb.min() or pb.max() <= pa.min(): return False
    return True
EXR = rect(np.array([EXC[0] / 2, EXC[1] / 2]), EXC[0] / 2, EXC[1] / 2, 0.0)
def ok(c, hw, hd, a, placed):
    e = rect(c, hw, hd, a, EDGE)
    if e[3].min() < 0 or e[3].max() > BED or sat(e, EXR): return False
    r = rect(c, hw, hd, a, INFL)
    return not any(sat(r, q) for q in placed)
PG, TG = np.meshgrid(np.arange(-176, 176.01, 0.5), np.arange(-176, 176.01, 1.0), indexing='ij'); CG = C0 + PG[..., None] * N + TG[..., None] * U      # candidate centres
def place(hw, hd, placed):
    """best (score, centre, angle): farthest from the main diagonal first, so the inner lanes stay free for longer strips. Vectorised SAT over the grid."""
    best = None
    for a in ([3 * np.pi / 4] if hw > 60 else [0.0, np.pi / 2, 3 * np.pi / 4]):
        def corners(infl):
            ca, sa = np.cos(a), np.sin(a); ax = np.array([[ca, sa], [-sa, ca]]); h = (hw + infl, hd + infl)
            return ax, np.stack([CG + sx * h[0] * ax[0] + sy * h[1] * ax[1] for sx in (-1, 1) for sy in (-1, 1)], axis=2)      # (P, T, 4, 2)
        ax, K = corners(EDGE); good = (K.min(axis=(2, 3)) >= 0) & (K.max(axis=(2, 3)) <= BED)
        def hits(K, ax, q):      # q = rect tuple; True where the candidate overlaps q
            sep = np.zeros(K.shape[:2], bool)
            for v in (ax[0], ax[1], q[1][0], q[1][1]):
                pa = K @ v; pb = q[3] @ v; sep |= (pa.max(-1) <= pb.min()) | (pb.max() <= pa.min(-1))
            return ~sep
        good &= ~hits(K, ax, EXR); ax, K = corners(INFL)
        for q in placed: good &= ~hits(K, ax, q)
        if not good.any(): continue
        sc = np.where(good, np.abs(PG) * 1000 - np.abs(TG), -1e9); i = np.unravel_index(np.argmax(sc), sc.shape)
        if best is None or sc[i] > best[0]: best = (float(sc[i]), CG[i].copy(), a)
    return best
PAIR = 2 if S == 'P1PM' else 7      # plate that takes the C1 + D1 pair
def items():
    strips = {}; z = np.load(os.path.join(SL.H, 'out', 'slice_pla', 'meshes.npz'), allow_pickle=True); strips = {k: tuple(z[k]) for k in z.files}
    P = {p['name']: p for p in SL.PARTS if p['set'] == 'CLAMP'}; out = []
    for n in ORDER:
        p = P['strip ' + n] if 'strip ' + n in P else P[n]; T = SL.mesh(p, strips); hi = T.reshape(-1, 3).max(0)
        for i in range(p['qty']): out.append((n + (f' {i + 1}' if p['qty'] > 1 else ''), T, hi, p['what']))
    return out
def write_3mf(path, objs):
    """objs: [(name, tris in bed coordinates)] -> core 3MF, one named object each (Bambu keeps the names and positions)"""
    X = ['<?xml version="1.0" encoding="UTF-8"?>', '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">', ' <resources>']
    for i, (name, T) in enumerate(objs):
        V, inv = np.unique(np.round(T.reshape(-1, 3), 4), axis=0, return_inverse=True); F = inv.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        X.append(f'  <object id="{i + 1}" name="{name}" type="model"><mesh><vertices>'); X.append(''.join(f'<vertex x="{v[0]:.4f}" y="{v[1]:.4f}" z="{v[2]:.4f}"/>' for v in V))
        X.append('</vertices><triangles>'); X.append(''.join(f'<triangle v1="{f[0]}" v2="{f[1]}" v3="{f[2]}"/>' for f in F)); X.append('</triangles></mesh></object>')
    X.append(' </resources>'); X.append(' <build>' + ''.join(f'<item objectid="{i + 1}"/>' for i in range(len(objs))) + '</build>'); X.append('</model>')
    z = zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED)
    z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr('3D/3dmodel.model', '\n'.join(X)); z.close()
def prep():
    os.makedirs(OUT, exist_ok=True); IT = items(); plates = []; left = list(IT)
    def put(pl, it, b):
        name, T, hi, what = it; hw, hd = hi[0] / 2, hi[1] / 2; _, c, a = b; ca, sa = np.cos(a), np.sin(a); R = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]); Tc = (T - np.array([hw, hd, 0.0])) @ R.T + np.array([c[0], c[1], 0.0])
        pl['rects'].append(rect(c, hw, hd, a, INFL)); pl['objs'].append(dict(name=name, what=what, size=[round(float(v), 1) for v in hi], c=[round(float(v), 1) for v in c], deg=round(float(np.degrees(a))), T=Tc))
        print(name, 'plate', len(plates), [round(float(v), 1) for v in c], round(float(np.degrees(a))), flush=True)
    while left:      # one plate: the first long strip (only the centre diagonal takes > 272) goes in first, then everything else in urgency order, corners first
        pl = dict(rects=[], objs=[]); plates.append(pl); n0 = len(left)
        nm = {it[0]: it for it in left}
        if len(plates) == PAIR and 'C1' in nm and 'D1' in nm:      # the two 271.5 strips fit only within 22 mm of the diagonal: they share plate 7 (after the 6 plates of interface + rail strips)
            for n_, p_ in (('C1', -13.5), ('D1', 13.5)): put(pl, nm[n_], ((0, 0), C0 + p_ * N, 3 * np.pi / 4))
            left = [it for it in left if it[0] not in ('C1', 'D1')]
        else:
            lg = [it for it in left if it[2][0] > 272]
            if lg: put(pl, lg[0], ((0, 0), C0.copy(), 3 * np.pi / 4)); left = [it for it in left if it is not lg[0]]
        for lo in (225.0, 170.0, 110.0, 0):      # longest class first (inner lanes), urgency order inside a class
            for it in list(left):
                if it[2][0] <= lo or (it[0] in ('C1', 'D1') and len(plates) < PAIR): continue
                b = place(it[2][0] / 2, it[2][1] / 2, pl['rects'])
                if b: put(pl, it, b); left = [x for x in left if x is not it]
        assert len(left) < n0, ('nothing fits an empty bed', left[0][0])
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, (len(plates) + 1) // 2, figsize=(5.2 * ((len(plates) + 1) // 2), 10.6), squeeze=False)
    for i, pl in enumerate(plates):
        ax = axs[i % 2][i // 2] if False else axs.flat[i]; ax.plot([0, BED, BED, 0, 0], [0, 0, BED, BED, 0], 'k-', lw=1); ax.fill([0, EXC[0], EXC[0], 0], [0, 0, EXC[1], EXC[1]], color='0.8')
        for o, r in zip(pl['objs'], pl['rects']):
            q = r[3][[0, 1, 3, 2, 0]]; ax.plot(q[:, 0], q[:, 1], 'r-', lw=0.4); xy = o['T'][:, :, :2].reshape(-1, 2); ax.plot(xy[::7, 0], xy[::7, 1], 'b,', alpha=0.5)
            ax.text(o['c'][0], o['c'][1], o['name'], ha='center', va='center', fontsize=7, rotation=(o['deg'] if o['deg'] != 135 else -45), color='k', bbox=dict(fc='w', ec='none', pad=0.5))
        ax.set_aspect('equal'); ax.set_xlim(-4, BED + 4); ax.set_ylim(-4, BED + 4); ax.set_title(f'P1P urgent plate {i + 1}: {len(pl["objs"])} pieces (front of the bed = bottom; red = brim zone)', fontsize=8)
        write_3mf(os.path.join(OUT, f'plate{i + 1}_in.3mf'), [(o['name'], o['T']) for o in pl['objs']])
    for ax in axs.flat[len(plates):]: ax.axis('off')
    fig.tight_layout(); fig.savefig(os.path.join(SL.OUT, f'plates_{S}.png'), dpi=95)
    json.dump([[{k: v for k, v in o.items() if k != 'T'} for o in pl['objs']] for pl in plates], open(os.path.join(OUT, 'layout.json'), 'w'), indent=1); print('plates', [len(p['objs']) for p in plates], 'pieces', len(IT))
def run():
    SL.setm('P1PL'); lay = json.load(open(os.path.join(OUT, 'layout.json'))); rp = os.path.join(OUT, 'results.json'); R = json.load(open(rp)) if os.path.exists(rp) else {}
    over = dict(SL.OVER['CLAMP'], layer_height='0.2', brim_type='outer_only', brim_width=str(int(BRIM)), brim_object_gap='0.1', support_object_first_layer_gap='4.6')      # 12-15 review: at the default 0.2 the wing supports took the brim's place on layer 1 (E3: 0 brim moves); 4.6 leaves room for the 4 mm brim
    pass
    over.update(json.loads(os.environ.get('P1P_OVER', '{}')))      # trial overrides (12-15 review: brim under the strips)      # user 12-15 via main: 'do 2.0 for the p1p' = 0.20 mm layers
    m = SL.cfg_file('machine', SL.MACHINE, {}, 'P1P'); p = SL.cfg_file('process', '0.20mm Standard @BBL P1P', over, S); fil = SL.cfg_file('filament', SL.FIL['P1PL'], SL.FOVER['CLAMP'], S)
    only = [int(a) for a in sys.argv[2:]]
    for i in range(len(lay)):
        if only and i + 1 not in only: continue
        tag = f'plate{i + 1}'; src = os.path.join(OUT, tag + '_in.3mf'); o = os.path.join(OUT, tag + '.gcode.3mf'); key = f'{os.path.getsize(src)} L0.20'
        if R.get(tag, {}).get('rc') == 0 and R[tag].get('src') == key and R[tag].get('gap') == over.get('support_object_first_layer_gap') and os.path.exists(o) and not os.environ.get('P1P_FORCE'): continue
        t0 = time.time(); cmd = [SL.BS, '--debug', '2', '--orient', '0', '--arrange', '0', '--load-settings', f'{m};{p}', '--load-filaments', fil, '--slice', '0', '--export-3mf', tag + '.gcode.3mf', '--outputdir', OUT, src]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=5400); open(os.path.join(OUT, tag + '.cli.log'), 'w').write(r.stdout + r.stderr); res = dict(rc=r.returncode, s=round(time.time() - t0), src=key)
        if r.returncode == 0 and os.path.exists(o):
            z = zipfile.ZipFile(o); si = z.read('Metadata/slice_info.config').decode(); res['pred_s'] = float(re.search(r'key="prediction" value="([\d.]+)"', si).group(1)); res['weight_g'] = float(re.search(r'key="weight" value="([\d.]+)"', si).group(1))
            res['objects'] = sorted(set(re.findall(r'key="name" value="([^"]*)"', z.read('Metadata/model_settings.config').decode())))
            for n in z.namelist():
                b = os.path.basename(n)
                if b in ('plate_1.png', 'top_1.png'): open(os.path.join(OUT, f'{tag}_{b[:-6]}.png'), 'wb').write(z.read(n))
            g = z.read([n for n in z.namelist() if n.endswith('.gcode')][0]).decode(errors='ignore'); res['feat'] = sorted(set(re.findall(r'^; FEATURE: (.+)$', g, re.M)))
            xy = np.array(re.findall(r'^G1 X([\d.]+) Y([\d.]+) .*E[\d.]', g, re.M), dtype=float); res['gcode_xy'] = [float(xy[:, 0].min()), float(xy[:, 0].max()), float(xy[:, 1].min()), float(xy[:, 1].max())] if len(xy) else None
        else: res['error'] = (r.stdout + r.stderr)[-1500:]
        res['gap'] = over.get('support_object_first_layer_gap'); R[tag] = res; json.dump(R, open(rp, 'w'), indent=1); print(S, tag, res.get('rc'), res.get('s'), 's', res.get('pred_s'), res.get('weight_g'), res.get('gcode_xy'), res.get('error', '')[-400:], flush=True)
if __name__ == '__main__':
    {'prep': prep, 'run': run}[sys.argv[1]]()
