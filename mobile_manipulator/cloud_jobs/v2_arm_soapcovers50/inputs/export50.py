"""Job 50 export: every cover STEP in <src> -> <dst>/step (copy, gzip over 90 MB), <dst>/stl (left arm, as built) and <dst>/stl_R (mirrored, right arm).
Prints one PART line per part and a volume check against the values of the gated runs (jobs 47 / 48 / 49). Builds nothing, changes no geometry.
Run: python3 -u export50.py <src out/soap> <dst>"""
import sys, os, gzip, shutil, hashlib, json
import cadquery as cq
src, dst = sys.argv[1], sys.argv[2]
PARTS = ('CV1_hub', 'CV1_front', 'CV1_rear', 'CV1_cheek', 'CV2_in', 'CV2_out', 'CV2_knuckle', 'CV3_in', 'CV3_out', 'CV4_in', 'CV4_out', 'CV4_top', 'CV5_L', 'CV5_R')
GATED = dict(CV2_in=22902.7, CV2_out=19905.5, CV5_L=12074.0, CV5_R=11379.2, CV4_out=5313.4, CV4_in=7853.2, CV4_top=3124.8)   # mm3, from the passing runs
for d in ('step', 'stl', 'stl_R'): os.makedirs(os.path.join(dst, d), exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
tab = {}; bad = []
for n in PARTS:
    p = os.path.join(src, n + '.step')
    if not os.path.exists(p): print('PART', n, 'MISSING STEP', flush=True); bad.append(n); continue
    try:
        s = cq.importers.importStep(p).val(); bb = s.BoundingBox(); vol = s.Volume()
        t = dict(solids=len(s.Solids()), valid=bool(s.isValid()), vol_mm3=round(vol, 1), g_PETG=round(vol / 1000 * 1.27, 1),
                 bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], step_md5=md5(p), step_bytes=os.path.getsize(p))
        if n in GATED: t['gated_vol_mm3'] = GATED[n]; t['vol_matches_gated_run'] = abs(vol - GATED[n]) <= 1.0
        f = os.path.join(dst, 'stl', n + '.stl'); cq.exporters.export(cq.Workplane(obj=s), f, tolerance=0.01, angularTolerance=0.1); t['stl_bytes'] = os.path.getsize(f)
        m = s.mirror('XZ'); t['R_vol_mm3'] = round(m.Volume(), 1); t['R_valid'] = bool(m.isValid())
        f = os.path.join(dst, 'stl_R', n + '_R.stl'); cq.exporters.export(cq.Workplane(obj=m), f, tolerance=0.01, angularTolerance=0.1); t['stl_R_bytes'] = os.path.getsize(f)
        if os.path.getsize(p) > 90e6:
            with open(p, 'rb') as a, gzip.open(os.path.join(dst, 'step', n + '.step.gz'), 'wb') as b: shutil.copyfileobj(a, b)
            t['step_file'] = n + '.step.gz'
        else: shutil.copy(p, os.path.join(dst, 'step', n + '.step')); t['step_file'] = n + '.step'
        if t['solids'] != 1 or not t['valid'] or not t['R_valid'] or t.get('vol_matches_gated_run') is False: bad.append(n)
        tab[n] = t; print('PART', n, t, flush=True)
    except Exception as e:
        bad.append(n); print('PART', n, 'ERROR', repr(e), flush=True)
tot = round(sum(t['g_PETG'] for t in tab.values()), 1)
json.dump(dict(parts=tab, total_g_PETG_one_arm=tot, not_ok=bad), open(os.path.join(dst, 'export50.json'), 'w'), indent=1)
print('EXPORT50', 'parts', len(tab), 'of', len(PARTS), '| total g PETG one arm', tot, '| not ok:', bad, '| export_ok', not bad, flush=True)
