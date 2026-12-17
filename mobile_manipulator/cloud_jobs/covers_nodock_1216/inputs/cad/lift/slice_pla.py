"""Lift slider strips (rev 5.3f, 33 strips) -> PLA print plates for the H2S and the P1P, sliced headless with the Bambu Studio CLI (user 2026-12-13: "can u slice lift slider strips for pla today").
  python slice_pla.py prep     strip meshes from sliders.py (with labels), packed plates -> out/slice_pla/<printer>/plateN.stl + layout.json + plates_<printer>.png
  python slice_pla.py run      slice every plate -> out/slice_pla/<printer>/plateN.3mf + results.json
  python slice_pla.py report   out/slice_pla/PRINT.md
Orientation: NECK FACE DOWN (the designed print side, sliders.py header): the 7.6 mm neck is a continuous bed strip; the plate wings (5.2 mm each side, 2.9 up) and the
open-neck window rails print on build-plate supports; the label is engraved in the bed face (readable when the strip is taken off). Length along bed X (or the diagonal on the P1P)."""
import os, sys, json, re, zipfile, subprocess, time, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'out', 'slice_pla'); CFG = os.path.join(OUT, 'cfg')
sys.path.insert(0, os.path.join(H, '..', 'enclosure', 'covers26'))
BS = '/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'; PROF = '/Applications/BambuStudio.app/Contents/Resources/profiles/BBL'
MACHINE = dict(H2S='Bambu Lab H2S 0.4 nozzle', P1P='Bambu Lab P1P 0.4 nozzle'); PROCESS = dict(H2S='0.20mm Standard @BBL H2S', P1P='0.20mm Standard @BBL P1P')
FIL = dict(H2S='Bambu PLA Basic @BBL H2S', P1P='Bambu PLA Basic @BBL X1C')
BED = dict(H2S=(340.0, 320.0), P1P=(256.0, 256.0)); EDGE = dict(H2S=6.0, P1P=8.0); GAP = 5.0; W = 18.0
OVER = dict(wall_loops='3', sparse_infill_density='25%', sparse_infill_pattern='grid', top_shell_layers='4', bottom_shell_layers='4', layer_height='0.2',
            enable_support='1', support_type='normal(auto)', support_style='default', support_on_build_plate_only='1', support_top_z_distance='0.2', support_threshold_angle='30',
            enable_prime_tower='0', curr_bed_type='Textured PEI Plate', brim_type='no_brim')
def flat(kind, name):
    d = {}; chain = []
    while name:
        j = json.load(open(os.path.join(PROF, kind, name + '.json'))); chain.append(j); name = j.get('inherits')
    for j in reversed(chain): d.update(j)
    d.pop('inherits', None); d['from'] = 'system'; d['name'] = chain[0]['name']; d['type'] = chain[0].get('type', d.get('type')); return d
def cfg_file(kind, name, over, tag):
    os.makedirs(CFG, exist_ok=True); d = flat(kind, name); d.update(over); d['name'] = name; f = os.path.join(CFG, f'{kind}_{tag}.json'); json.dump(d, open(f, 'w'), indent=1); return f
def write_stl(path, tris):
    tris = np.asarray(tris, dtype='<f4'); n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]); l = np.linalg.norm(n, axis=1, keepdims=True); n = n / np.where(l > 0, l, 1)
    r = np.zeros(len(tris), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]); r['n'] = n; r['v'] = tris
    open(path, 'wb').write(b'lift slider strips PLA'.ljust(80, b' ') + len(tris).to_bytes(4, 'little') + r.tobytes())
def meshes():
    """label -> (triangles in the print frame: X along the strip from 0, Y across (centred), Z up from the neck face; length)"""
    cp = os.path.join(OUT, 'meshes.npz')
    if os.path.exists(cp):
        z = np.load(cp, allow_pickle=True); return {k: tuple(z[k]) for k in z.files}
    import cadquery as cq, sliders as S
    rows = S._rows(); lab = S.labels(rows); out = {}
    for r in rows:
        for k in range(S.slider_local(r, 0, '')[3]):
            L = lab[(r['id'], k)]; s, z0, z1, _ = S.slider_local(r, k, L); assert len(s.Solids()) == 1, L
            vs, ts = s.tessellate(0.01, 0.1); P = np.array([[v.z - z0, v.x, v.y - S.FACE_GAP] for v in vs]); T = np.array(ts)      # (X, Y, Z) = (z, x, y): a proper rotation
            out[L] = (P[T], round(z1 - z0, 2), round(s.Volume(), 2)); print(L, round(z1 - z0, 1), len(T), 'tris', flush=True)
    np.savez(cp, **{k: np.array(v, dtype=object) for k, v in out.items()}); return out
def pack(lengths, pr):
    """plates: list of [(label, x, y, angle_deg)]; x, y = strip start point (centre line), bed frame, origin at the bed's front-left corner"""
    bx, by = BED[pr]; e = EDGE[pr]; ux, uy = bx - 2 * e, by - 2 * e; todo = sorted(lengths.items(), key=lambda kv: -kv[1]); plates = []
    long_ = [kv for kv in todo if kv[1] > ux]; rest = [kv for kv in todo if kv[1] <= ux]
    while long_:      # diagonal plates (P1P only): strips at 45 deg on the front-right -> back-left diagonal (away from the front-left purge corner); chord at offset d = a*sqrt2 - 2|d|
        a = min(bx, by) - 2 * 5.0; pl = []      # diagonal plates use a 5 mm edge (a 320 strip needs a*sqrt2 >= 340); ds = [0.0]; k = 1
        while k * (W + GAP) + W / 2 < a / math.sqrt(2): ds += [k * (W + GAP), -k * (W + GAP)]; k += 1
        for d in ds:
            cap = a * math.sqrt(2) - 2 * (abs(d) + W / 2) - 2.0
            pick = next((kv for kv in long_ if kv[1] <= cap), None) or next((kv for kv in rest if kv[1] <= cap), None)
            if pick is None: continue
            (long_ if pick in long_ else rest).remove(pick); L = pick[1]
            cx, cy = bx / 2 + d / math.sqrt(2), by / 2 + d / math.sqrt(2)      # offset perpendicular to the (-1, 1) diagonal direction = along (1, 1)
            ux_, uy_ = -1 / math.sqrt(2), 1 / math.sqrt(2); pl.append((pick[0], cx - ux_ * L / 2, cy - uy_ * L / 2, 135.0))
        assert pl, ('strip too long for the bed', long_[:1]); plates.append(pl)
    while rest:       # shelf plates: rows along X, pitch W + GAP in Y
        pl = []; y = e + W / 2
        while y + W / 2 <= by - e + 1e-6 and rest:
            x = e
            while True:
                pick = next((kv for kv in rest if kv[1] <= e + ux - x + 1e-6), None)
                if pick is None: break
                rest.remove(pick); pl.append((pick[0], x, y, 0.0)); x += pick[1] + GAP
            y += W + GAP
        plates.append(pl)
    return plates
def prep():
    M = meshes(); lengths = {k: v[1] for k, v in M.items()}; lay = {}
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    for pr in ('H2S', 'P1P'):
        d = os.path.join(OUT, pr); os.makedirs(d, exist_ok=True); plates = pack(lengths, pr); lay[pr] = []
        fig, axs = plt.subplots(1, len(plates), figsize=(5.2 * len(plates), 5.6), squeeze=False)
        for i, pl in enumerate(plates):
            tris = []; ax = axs[0][i]; bx, by = BED[pr]; ax.plot([0, bx, bx, 0, 0], [0, 0, by, by, 0], 'k-', lw=1)
            for L, x, y, ang in pl:
                t = np.radians(ang); c, s_ = np.cos(t), np.sin(t); R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]]); T = M[L][0] @ R.T + np.array([x, y, 0]); tris.append(T)
                lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); assert lo[0] > 2 and lo[1] > 2 and hi[0] < bx - 2 and hi[1] < by - 2, (pr, i, L, lo, hi)
                q = np.array([[0, -W / 2], [lengths[L], -W / 2], [lengths[L], W / 2], [0, W / 2], [0, -W / 2]]) @ R[:2, :2].T + np.array([x, y]); ax.plot(q[:, 0], q[:, 1], 'b-', lw=0.8)
                m = np.array([lengths[L] / 2, 0]) @ R[:2, :2].T + np.array([x, y]); ax.text(m[0], m[1], L, ha='center', va='center', fontsize=7, rotation=ang if ang < 90 else ang - 180)
            write_stl(os.path.join(d, f'plate{i + 1}.stl'), np.concatenate(tris)); ax.set_aspect('equal'); ax.set_title(f'{pr} plate {i + 1}: {len(pl)} strips (front of the bed = bottom)', fontsize=8)
            lay[pr].append([dict(label=L, x=round(x, 1), y=round(y, 1), angle=ang, length=lengths[L]) for L, x, y, ang in pl])
        fig.tight_layout(); fig.savefig(os.path.join(OUT, f'plates_{pr}.png'), dpi=95); print(pr, 'plates', [len(p) for p in plates], 'strips', sum(len(p) for p in plates))
        assert sorted(L for p in plates for L, *_ in p) == sorted(M), 'a strip is missing or doubled'
    json.dump(dict(layout=lay, volume_mm3={k: v[2] for k, v in M.items()}, length={k: v[1] for k, v in M.items()}), open(os.path.join(OUT, 'layout.json'), 'w'), indent=1)
def run():
    lay = json.load(open(os.path.join(OUT, 'layout.json')))['layout']; rp = os.path.join(OUT, 'results.json'); R = json.load(open(rp)) if os.path.exists(rp) else {}
    for pr in ('H2S', 'P1P'):
        m = cfg_file('machine', MACHINE[pr], {}, pr); p = cfg_file('process', PROCESS[pr], OVER, pr); fil = cfg_file('filament', FIL[pr], {}, 'PLA_' + pr)
        for i in range(len(lay[pr])):
            tag = f'{pr}/plate{i + 1}'; d = os.path.join(OUT, pr); o = os.path.join(d, f'plate{i + 1}.3mf')
            if R.get(tag, {}).get('rc') == 0 and os.path.exists(o) and os.environ.get('SLICE_FORCE') != '1': continue
            t0 = time.time(); cmd = [BS, '--debug', '2', '--orient', '0', '--arrange', '0', '--load-settings', f'{m};{p}', '--load-filaments', fil, '--slice', '0', '--export-3mf', os.path.basename(o), '--outputdir', d, os.path.join(d, f'plate{i + 1}.stl')]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600); open(os.path.join(d, f'plate{i + 1}.cli.log'), 'w').write(r.stdout + r.stderr)
            res = dict(rc=r.returncode, s=round(time.time() - t0))
            if r.returncode == 0 and os.path.exists(o):
                z = zipfile.ZipFile(o); si = z.read('Metadata/slice_info.config').decode()
                res['pred_s'] = float(re.search(r'key="prediction" value="([\d.]+)"', si).group(1)); res['weight_g'] = float(re.search(r'key="weight" value="([\d.]+)"', si).group(1))
                for n in z.namelist():
                    if n.endswith('.png') and 'plate_1' in n and 'small' not in n and 'no_light' not in n and 'top' not in n and 'pick' not in n: open(os.path.join(d, f'plate{i + 1}_preview.png'), 'wb').write(z.read(n))
                    if n.endswith('.png') and 'top_1' in n: open(os.path.join(d, f'plate{i + 1}_top.png'), 'wb').write(z.read(n))
                g = z.read([n for n in z.namelist() if n.endswith('.gcode')][0]).decode(errors='ignore'); bb = re.findall(r'^; (?:first_layer_print_min|first_layer_print_max|first_layer_bed_temperature|nozzle_temperature) = .+$', g, re.M); res['hdr'] = bb[:6]
            else: res['error'] = (r.stdout + r.stderr)[-1200:]
            R[tag] = res; json.dump(R, open(rp, 'w'), indent=1); print(tag, res.get('rc'), res.get('s'), 's', res.get('pred_s'), res.get('weight_g'), res.get('error', '')[-300:], flush=True)
if __name__ == '__main__':
    {'prep': prep, 'run': run}[sys.argv[1]]()
