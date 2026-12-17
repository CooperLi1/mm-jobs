"""Print files from the true solids (out/m_*.npz): turns every part bed side down, checks the spare room on the bed (MARGIN), estimates support and writes out/print/<printer>/<part>.stl + PRINT.md. Plain numpy, runs anywhere."""
import glob, os, json, struct, importlib, hashlib, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'out', 'print')
BED = dict(H2S=(340, 320, 340), P1P=(256, 256, 256)); MARGIN = dict(H2S=3.0, P1P=8.0)      # user 12-11: printers are an H2S and a P1P (no A2L). Spare mm in total on the bed; a brim needs about 8
DAY_H = 20.0      # print hours a day per printer (main 12-11, estimate)
RATE, RATE_TPU, RHO, RHO_TPU, WASTE = 15.0, 4.0, 1.27, 1.21, 1.15      # as tables.py (rates and the 15 % are estimates)
DOWN = dict(base_FL='+z', base_FR='+z', base_ML='+z', base_MR='+z', base_RL='+z', base_RR='+z', dome_L='+z', dome_R='+z', strip_L='-z', strip_R='-z', pc_cap='-z', well_tray='+y',
            tier_1='-z', skirt='-z', tier_2='-z', tier_3='-z', crown='-z', shroud_front='+x', shroud_rear='-y', estop_frame='-x', collar='+z', shell_L='+x', shell_R='+x', lid='+z')
DOWN['led_rail_+Y'], DOWN['led_rail_-Y'] = '+y', '-y'
DOWN['guard_L'], DOWN['guard_R'] = '+y', '-y'      # outer face down
DOWN['estop_plate'] = (-0.7071068, 0.0, 0.7071068)      # 12-16 night: the tilted e-stop face plate, its outer face down (flat 1 mm plate)
DOWN.update(mic_disc='-z', cb1_hood='+x', estop_blank='-x', mast_boot='+z', curtain='+z', deck_guard_L='+z', deck_guard_R='+z')      # 12-14 LT notch: guards roof down, the grommet (part curtain) is now a flat plate      # splash parts 12-12: hood flange down, blank flat, boot top down, curtains flat
ONSHAPE_MASTER = ('crown', 'shroud_front', 'shroud_rear', 'guard_L', 'guard_R')      # 12-16: window guards trimmed to the rear corner in Onshape (tail features gc trim / gc skin), out/guard_*_onshape.step
_OM_1215 = ('crown', 'shroud_front', 'shroud_rear')      # 12-15 night: shrouds too (B1-B3 landed in Onshape on the final bodies, ci7_shroud.py; out/shroud_*_onshape.step)      # 12-15 (covers + main): crown printed from the Onshape export out/crown_onshape.step (part R1FD); the CadQuery crown differs only inside the rear bay (pre-existing, accepted 12-06) and in the #m5Med handle holes
SPARSE = dict(tier=0.47, base=0.78)      # printed weight / solid weight where walls are 8 to 14 thick: 2 x 1.6 skins + 15 % gyroid (estimate from the wall areas; slice to confirm)
# 12-12 (user-approved p1, FEA_NOTES_1212.md): each tier prints SOLID (100 % infill modifier) over zone A2 = robot frame x -110..114.5, y 60..152, full height
# (the +Y side wall: cable-tie groove inside, 1.5 outward step outside). cm3 = solid volume of the tier inside the zone (fea_wallvar5 split of the p1 solids; [E] recompute if the tier changes).
SOLID_ZONES = dict(tier_1=723.0, tier_2=722.0, tier_3=792.0)
def turn(P, d):
    if not isinstance(d, str):      # 12-16: a tilted part (estop_plate): d = the face normal that goes down, as a vector
        n = -np.asarray(d, float) / np.linalg.norm(d); u = np.cross(n, [0, 1.0, 0] if abs(n[1]) < .9 else [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u); return P @ np.array([u, v, n]).T
    a = 'xyz'.index(d[1]); q = 1 if d[0] == '-' else -1; n = np.zeros(3); n[a] = q; u = np.roll(abs(n), 1); v = np.cross(n, u); return P @ np.array([u, v, n]).T      # proper rotation, n is up
def fit(P, bed):
    xy = P[:, :2]; h = np.ptp(P[:, 2]); best = None
    if h > bed[2]: return None
    for t in np.radians(np.arange(0, 180, 1.0)):
        c, s = np.cos(t), np.sin(t); Q = xy @ np.array([[c, s], [-s, c]]); e = np.ptp(Q, 0); m = min(bed[0] - e[0], bed[1] - e[1])
        if best is None or m > best[0] + 1e-6: best = (m, np.degrees(t))
    return best
def stl(f, P, T):
    A = P[T].astype('<f4'); N = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; r = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]); r['n'], r['v'] = N, A
    with open(f, 'wb') as o: o.write(b'covers26'.ljust(80)); o.write(struct.pack('<I', len(T))); r.tofile(o)
def main():
    R = []
    for m in ('base', 'column', 'carriage'):
        M = importlib.import_module(m); P = dict(M.parts()); P.update(M.internals() if m == 'column' else {})
        for k, v in P.items():
            f = os.path.join(H, 'out', f'm_{m}_{k}.npz')
            if k in ONSHAPE_MASTER: f = os.path.join(H, 'out', f'm_{m}_{k}_onshape.npz')      # 12-15 main: Onshape is the master for these, print from its export
            if k not in DOWN or not os.path.exists(f): continue
            z = np.load(f); p, T = turn(z['P'].astype(float), DOWN[k]), z['T']; p -= p.min(0); A = p[T]; N = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); a = np.linalg.norm(N, axis=1) / 2; nz = N[:, 2] / np.maximum(2 * a, 1e-12)
            vol = abs(np.einsum('ij,ij->i', A[:, 0], np.cross(A[:, 1], A[:, 2])).sum()) / 6000; low = A[:, :, 2].max(1) < .35; bed = a[low & (nz < -.99)].sum() / 100; ov = a[(nz < -.72) & ~low].sum() / 100
            sp = next((f for a, f in SPARSE.items() if k.startswith(a)), 1.0); vol = vol * sp + SOLID_ZONES.get(k, 0.0) * (1.0 - sp); tpu = v['mat'].startswith('TPU'); g = vol * (RHO_TPU if tpu else RHO) * v.get('qty', 1); h = vol * 1000 / (RATE_TPU if tpu else RATE) / 3600 * v.get('qty', 1)      # qty: identical copies (mic_disc x 4)
            m_ = (nz < -.72) & ~low; sup = (a[m_] * -nz[m_] * A[m_][:, :, 2].mean(1)).sum() / 1000 * 0.12 * RHO
            R.append(dict(part=k, sup=sup, mat=v['mat'], down=DOWN[k], g=g, h=h, size=np.ptp(p, 0), bed=bed, over=ov, fit={b: fit(p, B) for b, B in BED.items()}, p=p, T=T))
    L = dict(H2S=0.0, P1P=0.0); ok = lambda r, b: r['fit'][b] is not None and r['fit'][b][0] >= MARGIN[b]
    for r in R: r['on'] = 'P1P' if ok(r, 'P1P') else 'H2S' if ok(r, 'H2S') else None; L[r['on'] or 'H2S'] += r['h']      # every part that fits the P1P goes there (PETG and TPU both fine on it); parts are never split for it
    W = ['# Print files (generated by print_files.py from the built solids)', '', '**MUST, tiers 1-3: print the +Y side-wall zone SOLID (100 % infill; robot frame x -110..114.5, y 60..152, full height). The 25 N side-wall rule depends on it: with the standard 15 % infill there the wall touches at about 18-21 N. It is a slicer setting only (not in the CAD or the Onshape part), so never drop it: in Bambu Studio add a modifier box over that zone (steps below) with sparse infill 100 %. Each tier is over 1 kg of PETG: start it on a full spool or plan a spool change mid-print (pause at a layer, swap, resume).**', '', '**Base shells (base_FL/ML/RL/FR/MR/RR) print deck DOWN on a flat grid-support pedestal:** the 2 mm splash collars and 1.5 mm deck flaps stand proud of the deck, so use normal (grid) support on build plate only, 3 dense top-interface layers, top z-gap 0.2, brim 8 (slice_all.py SUP_DECK); every other orientation needs 3 to 30 times the support. The visible deck top gets a support-interface finish: sand lightly. Well tray: brim 10 (it stands on its 286 mm edge).', '', '**Clearance holes:** printed holes come out about 0.1-0.2 mm small. Before assembly, run a hand drill of the modelled size (M8 8.5, M6 6.4, M5 5.3, M4 4.2: the user\'s 12-04 hole-size ruling) through the printed clearance holes (not the 3.8 / 2.8 pilots) and deburr, so the screws pass and the heads seat flat. Do not drill them larger.', '', 'Hours and the 15 % allowance are estimates; slice before buying filament. "Overhang" is the area steeper than 46 deg that faces down off the bed (bridges and slot roofs included).', '', '| Part | Material | Printer | Bed side | Turn deg | Size on bed mm | Margin mm | Bed contact cm2 | Overhang cm2 | Weight g | Support g (at most) | Hours | Sliced g x qty | Sliced support g | Sliced h x qty |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']; KG = {}; SU = {}
    SF = os.path.join(H, 'out', 'slice', 'summary.json'); SL = json.load(open(SF))['parts'] if os.path.exists(SF) else {}; SC = {}; SH = {}; STALE = []      # slicer numbers (slice_all.py), used only where the STL is unchanged
    for q in ('H2S', 'A2L', 'P1P'):      # no outdated files from an earlier split
        for f in glob.glob(os.path.join(OUT, q, '*.stl')): os.remove(f)
    for r in sorted(R, key=lambda r: (str(r['on']), -r['h'])):
        if not r['on']: W.append(f"| {r['part']} | {r['mat']} | **DOES NOT FIT** | {r['down']} | | {r['size'].round()} | {r['fit']} |"); continue
        mg, deg = r['fit'][r['on']]; t = np.radians(deg); c, s = np.cos(t), np.sin(t); p = r['p'] @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); p -= p.min(0); d = os.path.join(OUT, r['on']); os.makedirs(d, exist_ok=True); fn = os.path.join(d, r['part'] + '.stl'); stl(fn, p, r['T']); e = np.ptp(p, 0)
        sl = SL.get(r['part']); ok_ = bool(sl) and sl['md5'] == hashlib.md5(open(fn, 'rb').read()).hexdigest()[:12]; q = sl['qty'] if sl else 1
        if ok_: SC[r['mat']] = SC.get(r['mat'], 0) + sl['weight_g'] * q / 1000; SH[r['on']] = SH.get(r['on'], 0) + sl['h'] * q
        else: STALE.append(r['part'] + (' (STL changed since slicing)' if sl else ' (not sliced)'))
        W.append(f"| {r['part']} | {r['mat']} | {r['on']} | {r['down']} | {deg:.0f} | {e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} | {mg / 2:.1f} | {r['bed']:.0f} | {r['over']:.0f} | {r['g']:.0f} | {r['sup']:.0f} | {r['h']:.1f} | " + (f"{sl['weight_g'] * q:.0f} | {sl['support_g']:.0f} | {sl['h'] * q:.1f} |" if ok_ else 're-slice | | |')); KG[r['mat']] = KG.get(r['mat'], 0) + r['g'] / 1000; SU[r['mat']] = SU.get(r['mat'], 0) + r['sup'] / 1000
    W += ['', 'Tiers: add a 100 % infill modifier box over zone A2 on each tier (robot frame x -110..114.5, y 60..152, full height: the whole +Y side wall, the side with the cable-tie groove inside and the 1.5 mm outward step outside; in the print, a box over that side wall from 60 mm outside the tier centre plane past the outer face, full length and height). Weights and hours above include it (estimate).']
    W += ['', f"Hours: H2S {L['H2S']:.0f}, P1P {L['P1P']:.0f}. At about {DAY_H:.0f} h a day each, both in parallel: H2S {L['H2S'] / DAY_H:.1f} days, P1P {L['P1P'] / DAY_H:.1f} days; the job is done in about {max(L.values()) / DAY_H:.1f} days. The P1P is slower than the H2S, so its hours (same rate model) are low; slice to confirm.", '', '| Filament | Parts kg | With 15 % kg | Support kg (at most) | 1 kg spools |', '|---|---|---|---|---|'] + [f'| {k} | {v:.2f} | {v * WASTE:.2f} | {SU[k]:.2f} | {int(np.ceil(v * WASTE + SU[k]))} |' for k, v in KG.items()] + ['', '## Slicer numbers (slice_all.py, Bambu Studio CLI; detail in SLICE_REPORT.md): buy from these', '', '| Filament | Sliced kg (parts + support + purge) | With 5 % spare kg | 1 kg spools |', '|---|---|---|---|'] + [f'| {k} | {v:.2f} | {v * 1.05:.2f} | {int(np.ceil(v * 1.05))} |' for k, v in SC.items()] + ['', 'Sliced hours: ' + ', '.join(f'{k} {v:.0f}' for k, v in SH.items()) + '.'] + ([f"**Not in the sliced totals (re-run slice_all.py):** {', '.join(STALE)}."] if STALE else []) + ['', '## Slicer settings (the stiffness checks depend on them)', '', '| Parts | Settings |', '|---|---|', '| tiers, base shells | 0.4 nozzle, wall loops 4 (1.6 thick skins), 15 % gyroid, 5 top / bottom layers; tiers: modifier box at 100 % infill over the p1 +Y zone (robot x -110..114.5, y >= 60, full height) |', '| collar, carriage shells, lid, tray, PC cap, domes, crown | 4 loops: 3 thick walls come out solid; 15 % gyroid in the thick spots |', '| black shrouds | as before: 2 loops, 3 top / bottom layers, 3 % gyroid (the front one must stay under 60 g; weights in the table above are for solid parts) |', '| TPU strips | 3 loops, 15 % gyroid |']
    open(os.path.join(H, 'PRINT.md'), 'w').write('\n'.join(W) + '\n'); print('\n'.join(W))
if __name__ == '__main__': main()
