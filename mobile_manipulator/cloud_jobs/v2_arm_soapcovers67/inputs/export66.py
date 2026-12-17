"""Job 67 copy of the job 66 script (file name and EXPORT66 tags kept; TWO CHECK CHANGES, see the end of this text). Job 66 export + STL wall probe for the band (CV2_out, CV2_in) and the forearm cover (CV3_out, CV3_in). NEVER RUN: it builds no cover, crashes may be fixed freely;
the gate number 0.75 and the declared boxes may not be changed.
Pattern: cloud_jobs/v2_arm_soapcovers64 export64.py (0.01 mm / 0.05 rad STL) + cloud_jobs/v2_arm_soapcovers65 stlwall.py (numpy probe, beside this file, unchanged).
1. Each STEP in <src> -> <dst>/step, binary STL at 0.01 mm / 0.05 rad -> <dst>/stl. Per part: solids, valid, kernel volume, fine-mesh volume, bounding box, md5.
2. stlwall.probe on that STL, 6000 points: plastic thickness along the inward normal, parallel faces only. Gate per part: no wall reading under 0.75 (0.8 skins).
   DECLARED non-wall boxes (readings that start inside are counted apart, not gated): the band's seam tongues, 0.6 thick by design (soap_upperarm.py 'tongue'):
   top seam: x 130..215, y -37..-23, z 207.0..208.3; bottom seam (only present with RAIL13=1): x 60..235, y 14..23, z 116.0..117.0.
   Forearm: the 0.2 sacrificial print membrane across each screw hole at the head seat (soap_forearm.py MEMB, header M5; cut away at assembly): boxes of +-4 mm in x and z
   round the seven hole centres as read off the job 61 STLs (30000 points per half: 25 / 26 readings of 0.20, all at the seven seats, |y| 48.6 .. 50.0; nothing else under 0.75).
   On the job 61 band STLs (rev 12, 0.3 mm picture meshes) this probe read only the tongues (0.6) and the hood-mouth feathers 0.04 .. 0.10 that rev 13 removes.
   A reading under 0.75 OUTSIDE the declared boxes is a FINDING: report its place, change nothing.
JOB 67 CHECK CHANGES (declared boxes only; the gate number 0.75 is unchanged):
   a) CV3_in, front top screw membrane box (hole centre 438.5, 320.0): x reach +4.0 -> +4.5 (to x 443.0). Astra 66 item 11: the real 0.2 membrane reaches x 442.699 and the guessed box
      stopped at 442.5, so 151 membrane readings of a denser probe fell outside it. A fault of the check, not of the part.
   b) OFF BY DEFAULT (coordinator 12-17: the forearm's edge-round relief is a trial switch, EDGEREL, default 0; with it unset this script declares NO groove box and the 0.8 skin there is
      gated at 0.75 like every other skin). Only with EDGEREL > 0 in the environment: CV3_in, box x 399..461, y -48.0..-45.3, z 245.3..247.9: the rev 14 relief groove in the bottom inside edge round (soap_forearm.py rev 14 item 2: up to 0.2 off the
      0.8 skin on a line about 1.8 wide, 0.60 left; declared by the cover author, coordinator 12-17). Readings in it are counted apart; a reading under 0.55 there is a FINDING (printed as GROOVE).
   The band tongue box is unchanged (tongues 0.6 as job 66).
Run: python3 -u export66.py <src out/soap> <dst>.   Exit 0 gate true for all four, 2 a part under 0.75, 3 a part missing / not one valid solid."""
import sys, os, json, shutil, hashlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import stlwall
src, dst = sys.argv[1], sys.argv[2]; t0 = time.time(); TOL, ANG, NP = 0.01, 0.05, 6000
PARTS = ('CV2_out', 'CV2_in', 'CV3_out', 'CV3_in')
TONGUE = ([130.0, 215.0, -37.0, -23.0, 207.0, 208.3], [60.0, 235.0, 14.0, 23.0, 116.0, 117.0])
def _mb(pts, y0, y1): return tuple([x - 4.0, x + 4.0, y0, y1, z - 4.0, z + 4.0] for x, z in pts)
MEMB_O = _mb(((296.5, 149.0), (226.5, 317.5), (479.0, 256.5)), 47.5, 51.0); MEMB_I = _mb(((308.5, 181.5), (438.5, 320.0), (236.0, 329.3), (337.5, 287.0)), -51.0, -47.5)
MEMB_I[1][1] = 443.0                                   # job 67 (a): the front top screw's membrane reaches x 442.699 (Astra 66)
GROOVE_ON = float(os.environ.get('EDGEREL', '0') or 0) > 0   # job 67 (b): OFF by default, as soap_forearm.py's trial relief (same variable): no groove, no box
GROOVE_I = [399.0, 461.0, -48.0, -45.3, 245.3, 247.9]
if GROOVE_ON: MEMB_I = MEMB_I + (GROOVE_I,)
SKIP = dict(CV2_out=TONGUE, CV2_in=TONGUE, CV3_out=MEMB_O, CV3_in=MEMB_I)
for d in ('step', 'stl'): os.makedirs(os.path.join(dst, d), exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
RES = {}; bad = []; miss = []
for n in PARTS:
    p = os.path.join(src, n + '.step')
    if not os.path.exists(p): print('EXPORT66 PART', n, 'MISSING STEP', flush=True); miss.append(n); continue
    try:
        import cadquery as cq
        s = cq.importers.importStep(p).val(); bb = s.BoundingBox(); f = os.path.join(dst, 'stl', n + '.stl')
        cq.exporters.export(cq.Workplane(obj=s), f, tolerance=TOL, angularTolerance=ANG); shutil.copy(p, os.path.join(dst, 'step', n + '.step'))
        T = stlwall.load(f); mv = abs(float(np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6.0))
        e = dict(solids=len(s.Solids()), valid=bool(s.isValid()), vol_kernel_mm3=round(s.Volume(), 1), vol_stl_mm3=round(mv, 1), g_PETG=round(mv / 1000 * 1.27, 1), bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                 step_md5=md5(p), stl_md5=md5(f), stl_bytes=os.path.getsize(f), triangles=int(len(T)))
        try:
            e['stl_wall'] = stlwall.probe(T, npts=NP, skip=SKIP[n])
            if n == 'CV3_in' and GROOVE_ON:                    # job 67 (b): the groove alone, gated at 0.55 (design 0.60)
                gr = stlwall.probe(T, npts=NP, need=0.55, skip=tuple(b_ for b_ in SKIP[n] if b_ is not GROOVE_I)); glow = [l_ for l_ in gr.get('lowest', []) if GROOVE_I[0] <= l_['at'][0] <= GROOVE_I[1] and GROOVE_I[2] <= l_['at'][1] <= GROOVE_I[3] and GROOVE_I[4] <= l_['at'][2] <= GROOVE_I[5]]
                e['groove'] = dict(need=0.55, design=0.60, readings_under_0p55_in_the_groove_box=len(glow), lowest=glow[:5]); print('EXPORT66 GROOVE CV3_in', e['groove'], flush=True)
        except Exception as ex: e['stl_wall'] = dict(ok=False, error=repr(ex)[:160])
        RES[n] = e; print('EXPORT66 PART', n, {k: v for k, v in e.items() if k != 'stl_wall'}, flush=True); print('STLWALL', n, e['stl_wall'], round(time.time() - t0), 's', flush=True)
        if e['solids'] != 1 or not e['valid'] or abs(mv - e['vol_kernel_mm3']) > 0.01 * e['vol_kernel_mm3']: miss.append(n)
        elif not e['stl_wall'].get('ok'): bad.append(n)
    except Exception as ex: print('EXPORT66 PART', n, 'ERROR', repr(ex)[:300], flush=True); miss.append(n)
json.dump(dict(stl=dict(tolerance=TOL, angular=ANG), need=stlwall.NEED, declared_boxes=SKIP, parts=RES, under_need=bad, missing_or_invalid=miss), open(os.path.join(dst, 'export66.json'), 'w'), indent=1)
print('EXPORT66 STL %g mm / %g rad | wall probe need %g | min wall per part' % (TOL, ANG, stlwall.NEED), {n: e['stl_wall'].get('min_wall', e['stl_wall'].get('error')) for n, e in RES.items()},
      '| readings under the need', {n: e['stl_wall'].get('under_need') for n, e in RES.items()}, '| in declared tongue boxes', {n: e['stl_wall'].get('in_declared_non_wall_boxes') for n, e in RES.items()},
      '| stl_walls_ok', bool(len(RES) == len(PARTS) and not bad and not miss), '| under need:', bad, '| missing / invalid:', miss, '|', round(time.time() - t0), 's', flush=True)
sys.exit(3 if miss else 2 if bad else 0)
