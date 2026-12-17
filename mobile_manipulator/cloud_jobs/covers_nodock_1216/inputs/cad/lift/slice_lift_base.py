"""All functional lift + base prints for robot #1 -> H2S plates (user 2026-12-14: "slice all the prints ill need for the lift + base ... one h2s plate, white PLA if that works").
  python slice_lift_base.py prep [SET]    oriented meshes, packed plates -> out/slice_lift_base_pla/<SET>/plateN.stl, layout.json, plates_<SET>.png
  python slice_lift_base.py run  [SET]    Bambu Studio CLI -> plateN.3mf, previews, results.json
SET = PLA (white PLA Basic) | PETG (the parts that should not be PLA) | PETG100 (PETG parts the owner asks to be solid). Parts table: PARTS below (source of each: INVENTORY.md).
Slider strips come from slice_pla.py's mesh cache (out/slice_pla/meshes.npz, rev 5.3f, neck face down)."""
import os, sys, json, re, zipfile, subprocess, time, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); MM = os.path.abspath(os.path.join(H, '..', '..')); OUT = os.path.join(H, 'out', 'slice_lift_base_pla'); CFG = os.path.join(OUT, 'cfg')
BS = '/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'; PROF = '/Applications/BambuStudio.app/Contents/Resources/profiles/BBL'
MACHINE = 'Bambu Lab H2S 0.4 nozzle'; XOFF = 0.0; PROCESS = '0.20mm Standard @BBL H2S'; BED = (340.0, 320.0); EDGE = 6.0; GAP = 3.0
FIL = dict(ALIGN='Generic PETG @BBL H2S', PLA='Bambu PLA Basic @BBL H2S', PETG='Bambu PETG HF @BBL H2S', PETG100='Bambu PETG HF @BBL H2S', TEST='Generic PETG @BBL H2S', TESTEL='Generic PETG @BBL H2S', P1PL='Generic PETG HF @BBL P1P',  TESTHQ='Generic PETG @BBL H2S', LIGHT='Generic PETG @BBL H2S', CLAMP='Generic PETG @BBL H2S')      # 2026-12-15 user: black Elegoo PETG -> Bambu's Generic PETG profile
BASE = dict(wall_loops='3', sparse_infill_density='25%', sparse_infill_pattern='grid', top_shell_layers='4', bottom_shell_layers='4', layer_height='0.2', enable_support='1', support_type='normal(auto)',
            support_style='default', support_on_build_plate_only='1', support_top_z_distance='0.2', support_threshold_angle='30', enable_prime_tower='0', curr_bed_type='Textured PEI Plate', brim_type='no_brim')
OVER = dict(TESTEL=dict(BASE, wall_loops='4', sparse_infill_density='40%', layer_height='0.16', top_shell_layers='5', bottom_shell_layers='5', reduce_crossing_wall='1', max_travel_detour_distance='0'), TEST=dict(BASE, wall_loops='4', sparse_infill_density='40%'), TESTHQ=dict(BASE, wall_loops='4', sparse_infill_density='40%', layer_height='0.16', top_shell_layers='5', bottom_shell_layers='5'), PLA=BASE, PETG=dict(BASE, wall_loops='4', sparse_infill_density='40%'), PETG100=dict(BASE, wall_loops='4', sparse_infill_density='100%', sparse_infill_pattern='zig-zag'),
            P1PL=dict(BASE, wall_loops='3', sparse_infill_density='15%', sparse_infill_pattern='gyroid', layer_height='0.2', reduce_crossing_wall='1', max_travel_detour_distance='0'),
            LIGHT=dict(BASE, wall_loops='3', sparse_infill_density='15%', sparse_infill_pattern='gyroid', layer_height='0.16'),      # 2026-12-15 main (user: 'this feels kinda ridiculous'): low-load parts
            CLAMP=dict(BASE, wall_loops='6', sparse_infill_density='30%', sparse_infill_pattern='gyroid', top_shell_layers='6', bottom_shell_layers='6', layer_height='0.16', reduce_crossing_wall='1', max_travel_detour_distance='0'))      # screw-clamped / nut-holding / warm parts: 6 walls = ~2.5 mm solid ring at every hole (ASSEMBLY B2a: '100 % infill or 6+ walls round the M8 holes')
OVER['ALIGN'] = dict(OVER['CLAMP'], layer_height='0.2')      # user 12-16: always Standard, not HQ      # 2026-12-16: alignment strips, same clamp walls as the CLAMP set
_EP = dict(nozzle_temperature=['245'], nozzle_temperature_initial_layer=['250'], filament_max_volumetric_speed=['10'])
_EL = dict(nozzle_temperature=['240'], nozzle_temperature_initial_layer=['245'], filament_max_volumetric_speed=['12'], filament_flow_ratio=['0.95'], enable_pressure_advance=['1'], pressure_advance=['0.03'], fan_min_speed=['30'], fan_max_speed=['40'], filament_retraction_length=['1.0'], filament_retraction_speed=['45'], filament_wipe=['1'])      # 2026-12-15 Elegoo PETG per Bambu-forum users (no official Elegoo profile): 240 C, fan 30-40, flow 0.95, PA 0.03, longer retraction vs stringing
FOVER = dict(TESTEL=_EL, P1PL=_EL, ALIGN=_EL, TESTHQ=_EP, LIGHT=_EP, CLAMP=_EL)      # Elegoo PETG runs 230-250: 245 C cuts stringing/blobs vs Generic's 255; lower flow cap = slower, cleaner walls
MACH = dict(P1PL=('Bambu Lab P1P 0.4 nozzle', (256.0, 256.0), 'P1P'))      # ALIGN (2026-12-16 user: only the rail + BK12 alignment strips F1-F4, M1-M4, C1, D1 + keeper Lp) runs on the H2S: the 320 strips don't fit the P1P      # 2026-12-15 user: 'u can print smth on the p1p' -> the LIGHT parts move to the P1P (256 bed)
SRC = dict(P1PL='LIGHT', TESTEL='TEST')
PROC = dict(ALIGN='0.20mm Standard @BBL H2S', TESTEL='0.16mm High Quality @BBL H2S', P1PL='0.20mm Standard @BBL P1P', TESTHQ='0.16mm High Quality @BBL H2S', LIGHT='0.16mm High Quality @BBL H2S', CLAMP='0.16mm High Quality @BBL H2S')      # user 12-15 on the HQ test: 'Better, use it'      # 2026-12-15 user: 'print quality is really low' -> Bambu's 0.16 High Quality process (slower outer walls, finer layers)
PARTS = json.load(open(os.path.join(H, 'slice_lift_base_parts.json')))      # [{name, qty, set, src ('strip:<label>' | path from MM, .stl or .step), down ('-z' = as exported), what}]
RX = lambda t: np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]]); RY = lambda t: np.array([[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]])
DOWN = {'-z': np.eye(3), '+z': RX(np.pi), '+x': RY(np.pi / 2), '-x': RY(-np.pi / 2), '+y': RX(-np.pi / 2), '-y': RX(np.pi / 2)}
def flat(kind, name):
    d = {}; chain = []
    while name:
        j = json.load(open(os.path.join(PROF, kind, name + '.json'))); chain.append(j); name = j.get('inherits')
    for j in reversed(chain): d.update(j)
    d.pop('inherits', None); d['from'] = 'system'; d['name'] = chain[0]['name']; return d
def cfg_file(kind, name, over, tag):
    os.makedirs(CFG, exist_ok=True); d = flat(kind, name); d.update(over); d['name'] = name if not over else f'{name} [mm {tag}]'; d['inherits'] = name if over else d.get('inherits', ''); f = os.path.join(CFG, f'{kind}_{tag}.json'); json.dump(d, open(f, 'w'), indent=1); return f
def read_stl(p):
    b = open(p, 'rb').read()
    if b[:5] == b'solid' and b'facet' in b[:400]:
        v = np.array(re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)', b), dtype=float); return v.reshape(-1, 3, 3)
    n = int.from_bytes(b[80:84], 'little'); r = np.frombuffer(b[84:84 + 50 * n], dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]); return r['v'].astype(float)
def write_stl(path, tris):
    tris = np.asarray(tris, dtype='<f4'); n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]); l = np.linalg.norm(n, axis=1, keepdims=True); n = n / np.where(l > 0, l, 1)
    r = np.zeros(len(tris), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]); r['n'] = n; r['v'] = tris; open(path, 'wb').write(b'lift + base prints'.ljust(80, b' ') + len(tris).to_bytes(4, 'little') + r.tobytes())
def mesh(p, strips):
    s = p['src']
    if s.startswith('strip:'): T = np.asarray(strips[s[6:]][0], dtype=float); return T - T.reshape(-1, 3).min(0)      # NECK face on the bed (as designed). Cross-section: neck 7.6 wide z 0..2.8, plate 18 wide z 2.8..5.0, blocks 13 wide to 8.7: no orientation is support-free; neck-down needs the least (tried the flip 2026-12-14: +70 g)
    f = os.path.join(MM, s)
    if f.endswith('.step'):
        g = os.path.join(OUT, 'parts', os.path.basename(f)[:-5] + '.stl')
        if not os.path.exists(g) or os.path.getmtime(g) < os.path.getmtime(f):
            import cadquery as cq; os.makedirs(os.path.dirname(g), exist_ok=True); cq.exporters.export(cq.importers.importStep(f), g, tolerance=0.01, angularTolerance=0.1)
        f = g
    T0 = read_stl(f); dn = p.get('down', '-z')
    if dn == 'auto':      # the face with the largest flat contact on the bed; ties -> the lowest part
        def score(k):
            T = T0 @ DOWN[k].T; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); z0 = T[:, :, 2].min(); m = (T[:, :, 2].max(1) < z0 + 0.05) & (n[:, 2] < 0)
            return (round(float(np.linalg.norm(n[m], axis=1).sum() / 2), 0), -float(T[:, :, 2].max() - z0))
        dn = max(DOWN, key=score); print('  auto down', p['name'], dn, score(dn), flush=True)
    T = T0 @ DOWN[dn].T; lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    if hi[1] - lo[1] > hi[0] - lo[0] and not p.get('keep_xy'): T = T @ np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).T      # long side along bed X
    lo = T.reshape(-1, 3).min(0); return T - lo
def pack(items):
    """items: [(key, w, d)]; first-fit decreasing by depth onto shelves; returns plates [[(key, x, y)]]"""
    ux, uy = BED[0] - 2 * EDGE - XOFF, BED[1] - 2 * EDGE; plates = []      # plate = list of shelves [y0, depth, x_used, [(key, x)]]
    for k, w, d in sorted(items, key=lambda t: (-t[2], -t[1])):
        assert w <= ux and d <= uy, ('too big for the bed', k, w, d); done = False
        for pl in plates:
            for sh in pl:
                if d <= sh[1] + 1e-6 and sh[2] + w <= ux + 1e-6: sh[3].append((k, sh[2])); sh[2] += w + GAP; done = True; break
            if done: break
            y = sum(s[1] + GAP for s in pl)
            if y + d <= uy + 1e-6: pl.append([y, d, w + GAP, [(k, 0.0)]]); done = True; break
        if not done: plates.append([[0.0, d, w + GAP, [(k, 0.0)]]])
    return [[(k, EDGE + XOFF + x, EDGE + sh[0]) for sh in pl for k, x in sh[3]] for pl in plates]
def setm(S):
    global MACHINE, BED, XOFF; MACHINE, BED = (MACH[S][0], MACH[S][1]) if S in MACH else ('Bambu Lab H2S 0.4 nozzle', (340.0, 320.0)); XOFF = 25.0 if S in MACH else 0.0      # P1P bed_exclude_area 0..28 x at the front-left
def prep(S):
    setm(S)
    strips = {}; cp = os.path.join(H, 'out', 'slice_pla', 'meshes.npz')
    if any(p['src'].startswith('strip:') and p['set'] == SRC.get(S, S) for p in PARTS): z = np.load(cp, allow_pickle=True); strips = {k: tuple(z[k]) for k in z.files}
    M = {}; info = {}
    for p in PARTS:
        if p['set'] != SRC.get(S, S): continue
        T = mesh(p, strips); hi = T.reshape(-1, 3).max(0); print(p['name'], 'x', p['qty'], [round(v, 1) for v in hi], len(T), 'tris', flush=True)
        for i in range(p['qty']): k = p['name'] + (f'#{i + 1}' if p['qty'] > 1 else ''); M[k] = T; info[k] = dict(part=p['name'], size=[round(float(v), 1) for v in hi])
    for k in M:      # turn a part 90 deg about z when it is too wide for the usable width but fits turned
        w, dd = info[k]['size'][0], info[k]['size'][1]
        if w > BED[0] - 2 * EDGE - XOFF and dd <= BED[0] - 2 * EDGE - XOFF:
            T = M[k] @ np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]).T; T = T - T.reshape(-1, 3).min(0); M[k] = T; info[k]['size'] = [round(float(v), 1) for v in T.reshape(-1, 3).max(0)]; print('turned', k, info[k]['size'])
    plates = pack([(k, info[k]['size'][0], info[k]['size'][1]) for k in M]); d = os.path.join(OUT, S); os.makedirs(d, exist_ok=True)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, len(plates), figsize=(6.4 * len(plates), 6.4), squeeze=False); lay = []
    for i, pl in enumerate(plates):
        ax = axs[0][i]; ax.plot([0, BED[0], BED[0], 0, 0], [0, 0, BED[1], BED[1], 0], 'k-', lw=1); tris = []
        for k, x, y in pl:
            w, dd, hh = info[k]['size']; tris.append(M[k] + np.array([x, y, 0.0])); ax.plot([x, x + w, x + w, x, x], [y, y, y + dd, y + dd, y], 'b-', lw=0.8)
            ax.text(x + w / 2, y + dd / 2, k.replace('strip ', ''), ha='center', va='center', fontsize=6 if w > 40 else 4.5)
        write_stl(os.path.join(d, f'plate{i + 1}.stl'), np.concatenate(tris)); ax.set_aspect('equal'); ax.set_title(f'{S} plate {i + 1}: {len(pl)} pieces (front of the bed = bottom)', fontsize=9)
        lay.append([dict(key=k, x=round(x, 1), y=round(y, 1), **info[k]) for k, x, y in pl])
    fig.tight_layout(); fig.savefig(os.path.join(OUT, f'plates_{S}.png'), dpi=90); json.dump(lay, open(os.path.join(d, 'layout.json'), 'w'), indent=1); print(S, 'plates', [len(p) for p in plates], 'pieces', len(M))
def run(S):
    setm(S)
    d = os.path.join(OUT, S); lay = json.load(open(os.path.join(d, 'layout.json'))); rp = os.path.join(d, 'results.json'); R = json.load(open(rp)) if os.path.exists(rp) else {}
    m = cfg_file('machine', MACHINE, {}, MACH[S][2] if S in MACH else 'H2S'); p = cfg_file('process', PROC.get(S, PROCESS), OVER[S], S); fil = cfg_file('filament', FIL[S], FOVER.get(S, {}), S)
    for i in range(len(lay)):
        tag = f'plate{i + 1}'; o = os.path.join(d, tag + '.3mf'); stl = os.path.join(d, tag + '.stl'); key = f'{os.path.getsize(stl)}'
        if R.get(tag, {}).get('rc') == 0 and R[tag].get('stl') == key and os.path.exists(o): continue
        t0 = time.time(); cmd = [BS, '--debug', '2', '--orient', '0', '--arrange', '0', '--load-settings', f'{m};{p}', '--load-filaments', fil, '--slice', '0', '--export-3mf', tag + '.3mf', '--outputdir', d, stl]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=5400); open(os.path.join(d, tag + '.cli.log'), 'w').write(r.stdout + r.stderr); res = dict(rc=r.returncode, s=round(time.time() - t0), stl=key)
        if r.returncode == 0 and os.path.exists(o):
            z = zipfile.ZipFile(o); si = z.read('Metadata/slice_info.config').decode(); res['pred_s'] = float(re.search(r'key="prediction" value="([\d.]+)"', si).group(1)); res['weight_g'] = float(re.search(r'key="weight" value="([\d.]+)"', si).group(1))
            res['png'] = [n for n in z.namelist() if n.endswith('.png')]
            for n in res['png']:
                b = os.path.basename(n)
                if b in ('plate_1.png', 'top_1.png'): open(os.path.join(d, f'{tag}_{b[:-6]}.png'), 'wb').write(z.read(n))
            g = z.read([n for n in z.namelist() if n.endswith('.gcode')][0]).decode(errors='ignore'); res['feat'] = sorted(set(re.findall(r'^; FEATURE: (.+)$', g, re.M)))
        else: res['error'] = (r.stdout + r.stderr)[-1500:]
        R[tag] = res; json.dump(R, open(rp, 'w'), indent=1); print(S, tag, res.get('rc'), res.get('s'), 's', res.get('pred_s'), res.get('weight_g'), res.get('error', '')[-400:], flush=True)
if __name__ == '__main__':
    {'prep': prep, 'run': run}[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else 'PLA')
