"""Tessellate the CURRENT lift STEP (read only) into cache/lift.npz (same format as base_v1/cache_core.py) + carriage_v1 sleeve.step into cache/sleeve.npz."""
import os, sys, time, json
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.dirname(os.path.dirname(HERE)); C = os.path.join(HERE, 'cache')
SRC = dict(lift=f'{CAD}/lift/out/lift_module_CHECKED.step', sleeve=f'{CAD}/enclosure/carriage_v1/out/sleeve.step', sleeve2=f'{CAD}/enclosure/carriage_v2/out/sleeve2_B.step', base=f'{CAD}/out/base_assembly.step')   # base: 5.1h-2h assembly (review 2026-11-29)
def run(name, tol=0.5, ang=0.4):
    t = time.time(); src = SRC[name]; sol = cq.importers.importStep(src).val().Solids()
    Ps, Ts, Ss, Bs, off = [], [], [], [], 0
    for i, s in enumerate(sol):
        b = s.BoundingBox(); Bs.append([b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax]); v, tr = s.tessellate(tol, ang)
        if not tr: continue
        Ps.append(np.array([p.toTuple() for p in v])); Ts.append(np.array(tr) + off); Ss.append(np.full(len(tr), i)); off += len(v)
    np.savez_compressed(f'{C}/{name}.npz', P=np.concatenate(Ps).astype(np.float32), T=np.concatenate(Ts).astype(np.int32), S=np.concatenate(Ss).astype(np.int32), B=np.array(Bs, np.float32))
    st = os.stat(src); json.dump(dict(src=src, mtime=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(st.st_mtime)), size=st.st_size, solids=len(sol)), open(f'{C}/{name}.src.json', 'w'))
    print(name, len(sol), 'solids', round(time.time() - t), 's', flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:]: run(n)
