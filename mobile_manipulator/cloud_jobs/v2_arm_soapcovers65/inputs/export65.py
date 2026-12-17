"""Job 65 export (export52.py + Astra finding 8): STLs at 0.01 mm / 0.05 rad (was 0.1 rad), and an STL wall probe of the four wrist parts (stlwall.py beside this
file: plastic thickness along the inward normal at 4000 points per part, parallel faces only, gate >= 0.75 for the 0.8 skins; the crush ribs are declared boxes from
soap_wrist.json). New last line EXPORT65 with stl_walls_ok. Everything else is job 52's export: the forearm and wrist cover STEPs in <src> -> <dst>/step, <dst>/stl (left arm, as built) and <dst>/stl_R (mirrored, right arm).
Identity check (LESSONS K-KERNELVOL1): NO kernel volume against a fixed table. Each wrist part's re-read STEP is meshed at 0.005 and its volume is compared with the
fine-mesh volume the build printed for the in-memory solid (soap_wrist.json parts[..].vol_mesh_mm3, written by the SAME run that wrote the STEP). Builds nothing.
NEVER RUN (written without a CAD kernel): crashes here may be fixed freely.  Run: python3 -u export52.py <src out/soap> <dst>"""
import sys, os, shutil, hashlib, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stlwall
ANG = 0.05
import numpy as np
import cadquery as cq
from OCP.BRep import BRep_Tool
src, dst = sys.argv[1], sys.argv[2]
PARTS = ('CV3_in', 'CV3_out', 'CV4_in', 'CV4_out', 'CV5_L', 'CV5_R')
for d in ('step', 'stl', 'stl_R'): os.makedirs(os.path.join(dst, d), exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
def meshvol(s, tol=0.005, ang=0.05):
    vs, ts = s.tessellate(tol, ang); v = np.array([(p.x, p.y, p.z) for p in vs], float); t = np.array(ts, int)
    return float(np.einsum('ij,ij->i', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6.0)
def tolmax(s): return round(max([BRep_Tool.Tolerance_s(x.wrapped) for x in s.Vertices()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Edges()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Faces()]), 6)
try: built = json.load(open(os.path.join(src, 'soap_wrist.json')))
except Exception as e: built = {}; print('soap_wrist.json not read:', repr(e), flush=True)
bp = built.get('parts', {}); print('build of record: soap_wrist.py', built.get('script_md5'), 'rev', built.get('rev'), 'arm', built.get('arm'), 'SWEEPS', repr(built.get('SWEEPS')), flush=True)
tab = {}; bad = []
for n in PARTS:
    p = os.path.join(src, n + '.step')
    if not os.path.exists(p): print('PART', n, 'MISSING STEP', flush=True); bad.append(n); continue
    try:
        s = cq.importers.importStep(p).val(); bb = s.BoundingBox(); mv = meshvol(s)
        t = dict(solids=len(s.Solids()), valid=bool(s.isValid()), vol_mesh_mm3=round(mv, 3), vol_kernel_mm3=round(s.Volume(), 3), tol_max=tolmax(s), g_PETG=round(mv / 1000 * 1.27, 1),
                 bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], step_md5=md5(p), step_bytes=os.path.getsize(p))
        if n in bp and bp[n].get('vol_mesh_mm3') is not None:
            t['built_vol_mesh_mm3'] = bp[n]['vol_mesh_mm3']; t['built_tol_max'] = bp[n].get('tol_max'); t['mesh_volume_matches_build'] = bool(abs(mv - bp[n]['vol_mesh_mm3']) <= 0.5)
        elif n.startswith(('CV4', 'CV5')): t['mesh_volume_matches_build'] = None; t['note'] = 'no vol_mesh_mm3 for this part in soap_wrist.json'
        f = os.path.join(dst, 'stl', n + '.stl'); cq.exporters.export(cq.Workplane(obj=s), f, tolerance=0.01, angularTolerance=ANG); t['stl_bytes'] = os.path.getsize(f); t['stl_md5'] = md5(f)
        if n.startswith(('CV4', 'CV5')):
            try: t['stl_wall'] = stlwall.probe(stlwall.load(f), skip=(built.get('crush_rib_boxes') or {}).get(n, ()))
            except Exception as e: t['stl_wall'] = dict(ok=False, error=repr(e)[:120])
            print('STLWALL', n, t['stl_wall'], flush=True)
        m = s.mirror('XZ'); t['R_valid'] = bool(m.isValid()); t['R_vol_mesh_mm3'] = round(abs(meshvol(m)), 3)
        f = os.path.join(dst, 'stl_R', n + '_R.stl'); cq.exporters.export(cq.Workplane(obj=m), f, tolerance=0.01, angularTolerance=ANG); t['stl_R_bytes'] = os.path.getsize(f)
        shutil.copy(p, os.path.join(dst, 'step', n + '.step')); t['step_file'] = n + '.step'
        if t['solids'] != 1 or not t['valid'] or not t['R_valid'] or abs(t['R_vol_mesh_mm3'] - mv) > 0.5 or (n.startswith(('CV4', 'CV5')) and t.get('mesh_volume_matches_build') is not True): bad.append(n)
        tab[n] = t; print('PART', n, t, flush=True)
    except Exception as e:
        bad.append(n); print('PART', n, 'ERROR', repr(e), flush=True)
tot = round(sum(t['g_PETG'] for n, t in tab.items() if n.startswith(('CV4', 'CV5'))), 1)
json.dump(dict(parts=tab, wrist_g_PETG_one_arm=tot, not_ok=bad, build=dict(script_md5=built.get('script_md5'), rev=built.get('rev'), arm=built.get('arm'))), open(os.path.join(dst, 'export52.json'), 'w'), indent=1)
walls = {n: t.get('stl_wall', {}) for n, t in tab.items() if n.startswith(('CV4', 'CV5'))}; wbad = sorted(n for n, w in walls.items() if not w.get('ok'))
json.dump(dict(stl=dict(tolerance=0.01, angular=ANG), walls=walls, need=stlwall.NEED, not_ok=wbad, stl_walls_ok=bool(len(walls) == 4 and not wbad)), open(os.path.join(dst, 'export65.json'), 'w'), indent=1)
print('EXPORT52', 'parts', len(tab), 'of', len(PARTS), '| wrist g PETG one arm', tot, '| not ok:', bad, '| export_ok', not bad, flush=True)
print('EXPORT65 STL 0.01 mm / %g rad | wall probe (need %g): min wall per part' % (ANG, stlwall.NEED), {n: w.get('min_wall', w.get('error')) for n, w in walls.items()}, '| readings under the need', {n: w.get('under_need') for n, w in walls.items()}, '| not ok:', wbad, '| stl_walls_ok', bool(len(walls) == 4 and not wbad), flush=True)
