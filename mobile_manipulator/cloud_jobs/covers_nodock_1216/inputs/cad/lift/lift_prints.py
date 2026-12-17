"""Export the small printed lift parts (fab.py builders, frozen 5.3d geometry) as one STEP + STL each, robot frame, for slicing (2026-12-14).
NOT here: tie holder and gusset nut keepers (their current geometry is only in Onshape), slider strips (slice_pla.py)."""
import os, sys, json
import cadquery as cq, params_lift as P, fab as F
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'slice_lift_base_pla', 'parts'); os.makedirs(O, exist_ok=True)
def sol(x): return x.val() if isinstance(x, cq.Workplane) else x
jobs = dict(striker=lambda: F.striker0(), switch_mount=lambda: F.switch_mount(sys.argv[1] if len(sys.argv) > 1 else 'lo'), chain_fix_adapter=lambda: F.chain_fix_plate()[0],
            top_stop_block=lambda: F.top_stop()[0], estop_ring=lambda: F.estop_ring_printed(),
            coax_saddle=lambda: F.coax_saddle(P.COAX_SADDLES['z'][0]), coax_lid=lambda: F.coax_lid(P.COAX_SADDLES['z'][0]))
R = {}
for n, f in jobs.items():
    try:
        s = sol(f()); bb = s.BoundingBox(); cq.exporters.export(cq.Workplane(obj=s), os.path.join(O, n + '.step')); cq.exporters.export(cq.Workplane(obj=s), os.path.join(O, n + '.stl'), tolerance=0.01, angularTolerance=0.1)
        R[n] = dict(vol=round(s.Volume(), 1), solids=len(s.Solids()), bb=[round(v, 2) for v in (bb.xlen, bb.ylen, bb.zlen)]); print(n, R[n], flush=True)
    except Exception as e: R[n] = dict(error=repr(e)[:300]); print(n, 'ERROR', repr(e)[:300], flush=True)
json.dump(R, open(os.path.join(O, 'lift_parts.json'), 'w'), indent=1)
