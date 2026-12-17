"""Real slicer numbers for every printed cover: Bambu Studio CLI, headless, one part per plate (2026-12-12, filament check "do i really need that much white petg").
  python slice_all.py prep            flattened presets (out/slice/cfg) + the job list (out/slice/jobs.json) + orientation / split variants for crown, base shells, carriage shells
  python slice_all.py run [glob ...]  slice the jobs (skips jobs already in out/slice/results.json; SLICE_FORCE=1 redoes them)
  python slice_all.py report          SLICE_REPORT.md from results.json
Inputs: out/print/<printer>/<part>.stl from print_files.py (orientation = print_files.DOWN, printer = print_files' choice). Reads no design file except for mat / qty.
Grams: slicer total from the 3mf (slice_info.config); split into part / support / purge by summing E per '; FEATURE:' block of the gcode, scaled to the slicer total."""
import os, sys, json, glob, re, zipfile, subprocess, time, fnmatch, importlib, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'out', 'slice'); CFG = os.path.join(OUT, 'cfg'); VAR = os.path.join(OUT, 'variants')
BS = '/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'; PROF = '/Applications/BambuStudio.app/Contents/Resources/profiles/BBL'
MACHINE = dict(H2S='Bambu Lab H2S 0.4 nozzle', P1P='Bambu Lab P1P 0.4 nozzle'); PROCESS = dict(H2S='0.20mm Standard @BBL H2S', P1P='0.20mm Standard @BBL P1P')
FIL = {('PETG', 'H2S'): 'Bambu PETG HF @BBL H2S', ('PETG', 'P1P'): 'Bambu PETG HF @BBL P1P 0.4 nozzle', ('TPU', 'P1P'): 'Bambu TPU 95A HF @BBL P1P', ('TPU', 'H2S'): 'Bambu TPU 95A HF @BBL H2S'}
# PRINT.md slicer settings (the stiffness checks depend on them)
STD = dict(wall_loops='4', sparse_infill_density='15%', sparse_infill_pattern='gyroid', top_shell_layers='5', bottom_shell_layers='5', layer_height='0.2')
SET = dict(shroud=dict(wall_loops='2', sparse_infill_density='3%', top_shell_layers='3', bottom_shell_layers='3'), TPU=dict(wall_loops='3'))
SUP_ON = dict(enable_support='1', support_type='tree(auto)', support_style='default')
# 12-13 (adversarial review 3, main: fix it in the print setup, not the CAD): the base shells print deck DOWN (+z: 17-149 g support est.;
# every other orientation 408-3305 g), but the 2 mm splash collars and 1.5 mm deck flaps stand proud, so the deck face sits 1.5-2 mm above the bed.
# A flat grid support pedestal (build plate only, dense 3-layer top interface) fills that gap under the whole deck: full bed contact and a flat
# deck face (support-interface finish on the visible deck top: light sanding). Well tray (stands on its 286 mm edge): wider brim.
SUP_DECK = dict(support_type='normal(auto)', support_on_build_plate_only='1', support_interface_top_layers='3', support_interface_spacing='0', support_top_z_distance='0.2', brim_width='8')
SUP_PART = {'base_': SUP_DECK, 'well_tray': dict(brim_width='10'), 'deck_guard': dict(SUP_DECK, brim_width='5')}      # s5 reviews 12-14: the guards stand roof-down on 3 boss tops (~2 cm2), roof + dam need a bed pedestal
SUP_FORCE = ('deck_guard',)      # never take the support-off slice for these
SUP_OFF_BELOW = 15.0      # g: a part whose tree support comes out under this is also sliced with support off (bridges / small holes print without)


def flat(kind, name):
    d = {}; chain = []
    while name:
        j = json.load(open(os.path.join(PROF, kind, name + '.json'))); chain.append(j); name = j.get('inherits')
    for j in reversed(chain): d.update(j)
    d.pop('inherits', None); d['from'] = 'system'; d['name'] = chain[0]['name']; d['type'] = chain[0].get('type', d.get('type')); return d


def cfg_file(kind, name, over, tag):
    d = flat(kind, name); d.update(over); d['name'] = name; f = os.path.join(CFG, f'{kind}_{tag}.json'); json.dump(d, open(f, 'w'), indent=1); return f


def parts_info():
    I = {}
    for m in ('base', 'column', 'carriage'):
        M = importlib.import_module(m); P = dict(M.parts()); P.update(M.internals() if hasattr(M, 'internals') else {})
        for k, v in P.items(): I[k] = dict(mat=v['mat'], qty=v.get('qty', 1), bed=v.get('bed') or '')
    return I


def colour(mat): return 'TPU' if mat.startswith('TPU') else 'black' if 'black' in mat else 'white'


def variant_stl(name, npz, down, bed='H2S', cut=None):
    """orientation variant (and optional z cut in the robot frame: ('lo'|'hi', z)) -> STL bed side down, rotated to fit, at the bed origin"""
    import print_files as PF
    if cut:
        import cadquery as cq; from exact import tess
        s = cq.importers.importStep(os.path.join(H, 'out', npz + '.step')).val(); b = s.BoundingBox(); side, z = cut; e = 5.0
        box = cq.Solid.makeBox(b.xlen + 2 * e, b.ylen + 2 * e, (z - b.zmin + e) if side == 'lo' else (b.zmax - z + e), cq.Vector(b.xmin - e, b.ymin - e, (b.zmin - e) if side == 'lo' else z))
        P, T = tess(cq.Workplane().add(s.intersect(box))); P = P.astype(float)
    else:
        z = np.load(glob.glob(os.path.join(H, 'out', f'm_*_{npz}.npz'))[0]); P, T = z['P'].astype(float), z['T']
    p = PF.turn(P, down); p -= p.min(0); f = PF.fit(p, PF.BED[bed])
    if f is None or f[0] < PF.MARGIN[bed]: return None, f
    t = np.radians(f[1]); c, s_ = np.cos(t), np.sin(t); p = p @ np.array([[c, s_, 0], [-s_, c, 0], [0, 0, 1]]); p -= p.min(0)
    os.makedirs(VAR, exist_ok=True); out = os.path.join(VAR, name + '.stl'); PF.stl(out, p, T); return out, f


ZONE = {f'tier_{i}': ((-110.0, 114.5), (60.0, 170.0)) for i in (1, 2, 3)}      # p1 +Y wall stiffening (FEA_NOTES_1212, user-approved): robot-frame x, y; full height, printed solid (100 % infill)


def zone_stls(k):
    """tier -> (zone STL, rest STL) in the same print-frame placement as print_files.py (turn DOWN, fit angle of the whole part). The slicer CLI takes no modifier
    volumes from an STL, so the solid zone is sliced as its own body at 100 % infill and the rest at the standard settings; the two cut faces get extra perimeters (small, noted)."""
    import print_files as PF, cadquery as cq; from exact import tess
    z = np.load(os.path.join(H, 'out', f'm_column_{k}.npz')); P0 = PF.turn(z['P'].astype(float), PF.DOWN[k]); o1 = P0.min(0); f = PF.fit(P0 - o1, PF.BED['H2S'])
    t = np.radians(f[1]); c, s_ = np.cos(t), np.sin(t); Rz = np.array([[c, s_, 0], [-s_, c, 0], [0, 0, 1]]); o2 = ((P0 - o1) @ Rz).min(0)
    s = cq.importers.importStep(os.path.join(H, 'out', k + '.step')).val(); b = s.BoundingBox(); (x0, x1), (y0, y1) = ZONE[k]
    box = cq.Solid.makeBox(x1 - x0, y1 - y0, b.zlen + 10, cq.Vector(x0, y0, b.zmin - 5)); out = []
    for tag, sol in (('zone', s.intersect(box)), ('rest', s.cut(box))):
        P, T = tess(cq.Workplane().add(sol)); p = (PF.turn(P.astype(float), PF.DOWN[k]) - o1) @ Rz - o2
        os.makedirs(VAR, exist_ok=True); fn = os.path.join(VAR, f'{k}__{tag}.stl'); PF.stl(fn, p, T); out.append((tag, fn, round(sol.Volume() / 1000, 1)))
    return out


def prep():
    os.makedirs(CFG, exist_ok=True); I = parts_info(); J = []
    for pr in ('H2S', 'P1P'):
        for f in sorted(glob.glob(os.path.join(H, 'out', 'print', pr, '*.stl'))):
            k = os.path.basename(f)[:-4]; mat = I[k]['mat']; fam = 'TPU' if mat.startswith('TPU') else 'PETG'
            over = dict(STD); over.update(SET['shroud'] if k.startswith('shroud') else {}); over.update(SET['TPU'] if fam == 'TPU' else {})
            J.append(dict(job=k, part=k, printer=pr, fam=fam, mat=mat, qty=I[k]['qty'], bed=I[k]['bed'], stl=f, over=over, sup=True, kind='base'))
            if k in ZONE:
                J.pop()
                for tag, fn, vol in zone_stls(k): J.append(dict(job=f'{k}__{tag}', part=k, printer=pr, fam=fam, mat=mat, qty=I[k]['qty'], bed=I[k]['bed'], stl=fn, vol_cm3=vol, sup=True, kind='base', sub=tag, src_stl=f,
                                                                over=dict(over, sparse_infill_density='100%', sparse_infill_pattern='zig-zag') if tag == 'zone' else over))      # the CLI refuses gyroid at 100 %
    # variants (evaluation only, nothing changes on the parts): crown and base shells (task), carriage shells (largest support after the crown)
    import print_files as PF
    V = [('crown', d, None) for d in ('+x', '-y')] + [('crown', '+z', ('lo', 1360.0)), ('crown', '-z', ('hi', 1360.0))]      # crown slices take ~30 min each: side down, and the split at the roof top
    V += [('base_ML', d, None) for d in ('-z', '+y')]      # the base shell with the most support; +y = outer side face down (L side, R is the mirror)
    V += [('shell_L', d, None) for d in ('-x', '-y')]
    for k, d, cut in V:
        if d == PF.DOWN[k] and not cut: continue
        name = f"{k}__{d.replace('+', 'p').replace('-', 'm')}" + (f"__{cut[0]}{cut[1]:g}" if cut else ''); f, fit = variant_stl(name, k, d, cut=cut)
        if not f: print('variant does not fit', name, fit); continue
        base = next(j for j in J if j['job'] == k); J.append(dict(base, job=name, stl=f, kind='variant', down=d, cut=cut, printer='H2S'))
    json.dump(J, open(os.path.join(OUT, 'jobs.json'), 'w'), indent=1); print(len(J), 'jobs')


def gcode_split(g, dens, dia=1.75):
    E = {}; feat = 'start'; rel = True; last = 0.0
    for line in g.splitlines():
        if line.startswith('; FEATURE:'): feat = line[10:].strip(); continue
        if line.startswith('M83'): rel = True
        elif line.startswith('M82'): rel = False; last = 0.0
        elif line.startswith('G92') and ' E' in line: last = float(re.search(r'E([-\d.]+)', line).group(1))
        if line[:3] in ('G1 ', 'G0 ', 'G2 ', 'G3 ') and 'E' in line:
            m = re.search(r'\bE([-\d.]+)', line.split(';')[0])
            if not m: continue
            e = float(m.group(1)); de = e if rel else e - last; last = e if not rel else last
            E[feat] = E.get(feat, 0.0) + de      # signed: retract / unretract pairs cancel
    k = np.pi * (dia / 2) ** 2 * dens / 1000.0; return {f: v * k for f, v in E.items()}


def bucket(f):
    f = f.lower(); return 'support' if 'support' in f else 'purge' if f in ('start', 'custom', 'prime tower', 'flush', 'wipe tower') or 'prime' in f or 'flush' in f or 'purge' in f else 'part'


CENTRE = dict(H2S=(170.0, 160.0), P1P=(128.0, 128.0))      # bed centre; the CLI's own arrange keeps an edge gap and dropped parts wider than about 312 on the H2S ("Nothing to be sliced")


def md5(f):
    import hashlib; return hashlib.md5(open(f, 'rb').read()).hexdigest()[:12]


def centred(src, pr, dst):
    b = open(src, 'rb').read(); n = int.from_bytes(b[80:84], 'little'); r = np.frombuffer(b[84:84 + 50 * n], dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]).copy()
    v = r['v'].reshape(-1, 3); lo, hi = v.min(0), v.max(0); sh = np.array([CENTRE[pr][0] - (lo[0] + hi[0]) / 2, CENTRE[pr][1] - (lo[1] + hi[1]) / 2, -lo[2]], dtype='<f4')
    r['v'] += sh; open(dst, 'wb').write(b[:84] + r.tobytes()); return dst


def slice_one(j, sup):
    pr = j['printer']; tag = j['job'] + ('' if sup else '__nosup'); d = os.path.join(OUT, 'runs', tag); os.makedirs(d, exist_ok=True)
    over = dict(j['over']); over.update(SUP_ON if sup else dict(enable_support='0')); over.update(next((v for p_, v in SUP_PART.items() if j['job'].startswith(p_)), {}) if sup else {}); over['enable_prime_tower'] = '0'; over['curr_bed_type'] = 'Textured PEI Plate'
    m = cfg_file('machine', MACHINE[pr], {}, pr); p = cfg_file('process', PROCESS[pr], over, tag); fil = cfg_file('filament', FIL[(j['fam'], pr)], {}, f"{j['fam']}_{pr}")
    o = os.path.join(d, tag + '.3mf'); t0 = time.time(); stl = centred(j['stl'], pr, os.path.join(d, 'centred.stl'))
    cmd = [BS, '--debug', '2', '--orient', '0', '--arrange', '0', '--load-settings', f'{m};{p}', '--load-filaments', fil, '--slice', '0', '--export-3mf', os.path.basename(o), '--outputdir', d, stl]
    try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=float(os.environ.get('SLICE_TIMEOUT', 5400)))
    except subprocess.TimeoutExpired: return dict(job=j['job'], tag=tag, sup=sup, rc=-1, s=round(time.time() - t0), error=f'CLI timeout after {round(time.time() - t0)} s')
    log = (r.stdout + r.stderr)[-4000:]; open(os.path.join(d, 'cli.log'), 'w').write(r.stdout + r.stderr)
    R = dict(job=j['job'], tag=tag, sup=sup, rc=r.returncode, s=round(time.time() - t0), stl_md5=md5(j['stl']))
    if r.returncode or not os.path.exists(o): R['error'] = log[-1500:]; return R
    z = zipfile.ZipFile(o); si = z.read('Metadata/slice_info.config').decode()
    R['pred_s'] = float(re.search(r'key="prediction" value="([\d.]+)"', si).group(1)); R['weight_g'] = float(re.search(r'key="weight" value="([\d.]+)"', si).group(1))
    fl = re.findall(r'<filament [^>]*used_g="([\d.]+)"', si); R['used_g'] = sum(map(float, fl))
    gc = [n for n in z.namelist() if n.endswith('.gcode')]; g = z.read(gc[0]).decode(errors='ignore')
    hdr = {k: v for k, v in re.findall(r'^; (total estimated time|model printing time|total filament weight \[g\]|total filament length \[mm\]|filament_density): (.+)$', g, re.M)}; R['hdr'] = hdr
    dens = float(json.load(open(fil))['filament_density'][0]); F = gcode_split(g, dens); R['feat_g'] = {k: round(v, 2) for k, v in F.items()}
    B = {}; [B.__setitem__(bucket(f), B.get(bucket(f), 0) + v) for f, v in F.items()]; tot = sum(B.values()) or 1; sc = R['weight_g'] / tot
    R.update({f'{b}_g': round(B.get(b, 0) * sc, 1) for b in ('part', 'support', 'purge')}); R['split_scale'] = round(sc, 4)
    R['settings'] = {k: over[k] for k in ('wall_loops', 'sparse_infill_density', 'sparse_infill_pattern', 'top_shell_layers', 'bottom_shell_layers', 'layer_height', 'enable_support')}
    os.remove(o) if os.environ.get('SLICE_KEEP') != '1' and os.path.getsize(o) > 50e6 else None; return R


def run(pats):
    J = json.load(open(os.path.join(OUT, 'jobs.json'))); rf = os.path.join(OUT, 'results.json'); RES = json.load(open(rf)) if os.path.exists(rf) else {}
    J.sort(key=lambda j: j['part'] == 'crown')      # the crown takes 40+ min a slice: last
    for j in J:
        if pats and not any(fnmatch.fnmatch(j['job'], p) for p in pats): continue
        if os.environ.get('SLICE_KIND') and j['kind'] != os.environ['SLICE_KIND']: continue
        todo = [True] if j['kind'] == 'variant' else [True, False]
        for sup in todo:
            tag = j['job'] + ('' if sup else '__nosup')
            if not sup and (RES.get(j['job'], {}).get('support_g', 1e9) >= SUP_OFF_BELOW or j['part'].startswith(SUP_FORCE)): continue
            if tag in RES and 'error' not in RES[tag] and RES[tag].get('stl_md5') == md5(j['stl']) and os.environ.get('SLICE_FORCE') != '1': continue
            R = slice_one(j, sup); RES[tag] = R; json.dump(RES, open(rf, 'w'), indent=1)
            print(tag, {k: R.get(k) for k in ('rc', 's', 'weight_g', 'part_g', 'support_g', 'purge_g', 'pred_s', 'error')}, flush=True)


def backfill():
    """results sliced before stl_md5 was stored: give them the md5 of the STL as it is now (run this before any re-export)"""
    J = {j['job']: j for j in json.load(open(os.path.join(OUT, 'jobs.json')))}; rf = os.path.join(OUT, 'results.json'); RES = json.load(open(rf))
    for t, r in RES.items():
        j = J.get(r['job'])
        if j and 'stl_md5' not in r and 'error' not in r: r['stl_md5'] = md5(j['stl']); print('backfill', t)
    json.dump(RES, open(rf, 'w'), indent=1)


def report():
    """SLICE_REPORT.md + out/slice/summary.json (read by print_files.py). Per part: support off where tree support < SUP_OFF_BELOW g and the bed note does not ask for support;
    tiers = solid zone + rest summed. A result whose STL changed since slicing is listed as stale and left out of the totals."""
    J = json.load(open(os.path.join(OUT, 'jobs.json'))); RES = json.load(open(os.path.join(OUT, 'results.json'))); hh = lambda s: s / 3600.0
    VOL = {}
    for m in ('base', 'column', 'carriage'):
        b = os.path.join(H, 'out', f'build_{m}.json')
        if os.path.exists(b): VOL.update({k: v.get('volume_cm3') for k, v in json.load(open(b)).items()})
    G = {}; bad = []
    for j in (j for j in J if j['kind'] == 'base'):
        on = RES.get(j['job']); off = RES.get(j['job'] + '__nosup')
        if not on or 'error' in on: bad.append((j['job'], (on or {}).get('error', 'not sliced')[-200:])); continue
        if on.get('stl_md5') != md5(j['stl']): bad.append((j['job'], 'stale: STL changed since it was sliced')); continue
        keep = 'support' in j.get('bed', '').lower() or j['part'] in ZONE or j['part'].startswith(SUP_FORCE); use = off if (off and 'error' not in off and not keep) else on
        g = G.setdefault(j['part'], dict(part=j['part'], mat=j['mat'], printer=j['printer'], qty=j['qty'], sup='off' if use is off else 'on (' + ('grid' if next((v for p_, v in SUP_PART.items() if j['job'].startswith(p_)), {}).get('support_type', 'tree').startswith('normal') else 'tree') + ')', part_g=0, support_g=0, purge_g=0, weight_g=0, h=0, on_support_g=0, on_h=0, subs=[], md5=md5(j.get('src_stl', j['stl']))))
        for k in ('part_g', 'support_g', 'purge_g', 'weight_g'): g[k] += use[k]
        g['h'] += hh(use['pred_s']); g['on_support_g'] += on['support_g']; g['on_h'] += hh(on['pred_s']); g['subs'].append(j.get('sub', ''))
    for k, g in G.items():
        v = VOL.get(k); g['solid_g'] = round(v * 1.28, 0) if v else None; g['part_over_solid'] = bool(v and g['part_g'] > v * 1.28 * 1.02)
    T = {}; HR = {}; rows = []
    for k, g in G.items():
        c = colour(g['mat']); q = g['qty']; T[c] = T.get(c, 0) + g['weight_g'] * q; HR[g['printer']] = HR.get(g['printer'], 0) + g['h'] * q
        rows.append((c, -g['weight_g'] * q, f"| {k}{' (zone 100 % + rest)' if k in ZONE else ''} | {g['mat']} | {g['printer']} | {q} | {g['sup']} | {g['part_g']:.0f} | {g['support_g']:.0f} | {g['purge_g']:.1f} | {g['weight_g'] * q:.0f} | {g['h'] * q:.1f} | {g['solid_g'] if g['solid_g'] else ''}{' **over**' if g['part_over_solid'] else ''} | {g['on_support_g']:.0f} / {g['on_h']:.1f} |"))
    W = ['# Slicer numbers for the printed covers (slice_all.py: Bambu Studio CLI 02.08.02.61, headless)', '',
         '- Every part is sliced alone on one plate, as exported by print_files.py (orientation print_files.DOWN, printer = print_files choice), centred on the bed.',
         '**MUST: the tiers carry a 100 % infill solid zone on the +Y side wall (robot x -110..114.5, y 60..152, full height) for the 25 N side-wall rule; it is in these slice files only, not in the CAD / Onshape part.** Base shells: grid support pedestal under the deck (SUP_DECK); well tray brim 10.', '',
         '- Profiles: system presets 0.20mm Standard @BBL H2S / P1P, Bambu PETG HF, Bambu TPU 95A HF, Textured PEI plate, no prime tower.',
         '- Process: 0.2 layer, 4 walls, 15 % gyroid, 5 top / 5 bottom. Black shrouds: 2 walls, 3 %, 3 / 3. TPU: 3 walls. Support: tree (auto) = organic, 30 deg threshold.',
         f'- Support off where tree support came out under {SUP_OFF_BELOW:g} g (bridges, slot roofs), unless the bed note asks for support. The last column is the support-on run.',
         '- Tiers: the p1 +Y solid zone (robot x -110..114.5, y >= 60, full height) is sliced as its own body at 100 % infill and the rest at the standard settings, then summed. The CLI takes no modifier volume from an STL. The cut faces get a few extra perimeters, so the sum is a little high.',
         '- Grams = slicer total (slice_info.config, same as the gcode header). Split into part / support / purge by summing E per gcode FEATURE block (signed, so retracts cancel), scaled to the slicer total. Purge = start / custom gcode; one filament per plate, so no flush.',
         '- Hours = slicer prediction (total estimated time) x qty. "Solid g" = CAD volume x 1.28 g/cm3; a part over it is flagged.', '',
         '| Part | Material | Printer | Qty | Support | Part g | Support g | Purge g | Total g x qty | Hours x qty | Solid g | Support on: support g / h |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    W += [r[2] for r in sorted(rows)]
    W += ['', '| Colour | Slicer total kg | With 5 % spare kg | 1 kg spools |', '|---|---|---|---|'] + [f'| {c} | {v / 1000:.2f} | {v * 1.05 / 1000:.2f} | {int(np.ceil(v * 1.05 / 1000))} |' for c, v in sorted(T.items())]
    W += ['', '| Printer | Hours | Days at 20 h/day |', '|---|---|---|'] + [f'| {p} | {h:.0f} | {h / 20:.1f} |' for p, h in sorted(HR.items())]
    W += ['', '## Orientation / split variants (evaluation only; no part changed)', '', '| Variant | Bed side | Total g | Part g | Support g | Hours |', '|---|---|---|---|---|---|']
    for j in (j for j in J if j['kind'] == 'variant'):
        r = RES.get(j['job'])
        if not r or 'error' in r: W.append(f"| {j['job']} | {j['down']} | not sliced: {(r or {}).get('error', 'not run')[-80:]!r} | | | |"); continue
        W.append(f"| {j['job']} | {j['down']}{' cut ' + str(j['cut']) if j.get('cut') else ''} | {r['weight_g']:.0f} | {r['part_g']:.0f} | {r['support_g']:.0f} | {hh(r['pred_s']):.1f} |")
    if bad: W += ['', '## Not in the totals', ''] + [f'- {k}: {e!r}' for k, e in bad]
    json.dump(dict(parts=G, colour_g=T, hours=HR, missing=[k for k, _ in bad]), open(os.path.join(OUT, 'summary.json'), 'w'), indent=1)
    open(os.path.join(H, 'SLICE_REPORT.md'), 'w').write('\n'.join(W) + '\n'); print('\n'.join(W))


if __name__ == '__main__':
    a = sys.argv[1:] or ['report']; {'prep': lambda: prep(), 'backfill': lambda: backfill(), 'run': lambda: run(a[1:]), 'report': lambda: report()}[a[0]]()
