"""Refresh cache/column.npz from column_v2/col.py fixed parts (their file changes often; read only)."""
import os, sys, time, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ENC, 'column_v2')); cwd = os.getcwd(); os.chdir(os.path.join(ENC, 'column_v2'))
import col
items = [s for p in col.fixed_parts() for s in p['shape'].val().Solids()]
os.chdir(cwd)
Ps, Ts, Ss, Bs, off = [], [], [], [], 0
for i, s in enumerate(items):
    v, t = s.tessellate(0.5, 0.4); b = s.BoundingBox(); Bs.append([b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax])
    if not t: continue
    Ps.append(np.array([p.toTuple() for p in v])); Ts.append(np.array(t) + off); Ss.append(np.full(len(t), i)); off += len(v)
np.savez_compressed(os.path.join(HERE, 'cache', 'column.npz'), P=np.concatenate(Ps).astype(np.float32), T=np.concatenate(Ts).astype(np.int32), S=np.concatenate(Ss).astype(np.int32), B=np.clip(np.array(Bs), -1e6, 1e6).astype(np.float32))
print('column', len(items), 'solids; col.py', time.ctime(os.path.getmtime(os.path.join(ENC, 'column_v2', 'col.py'))))
