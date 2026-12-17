"""12-14 (main: what does fuse access with the lift low need?): lowest bar at which the well tray comes out, all covers fitted and with the
carriage lid + shells off; and the lowest bar for each carriage shell. Read-only, same rig as svc_low.py. Writes out/svc_sweep.json."""
import json, os, fitting as F
r = F.Rig(); F.build(r)
rev = lambda w: w[::-1]; T = lambda w, b: [(b, rev(w))]
car = ('lid', 'mast_boot', 'curtain_L', 'curtain_R')
BARS = [385.0, 450.0, 500.0, 550.0, 600.0, 650.0, 700.0, 800.0, 900.0, 1000.0, 1100.0, 1184.0]
cases = [('tray, all fitted', 'well_tray', F.TRAY, (), ()),
         ('tray, carriage lid + shells off', 'well_tray', F.TRAY, car + ('shell_L', 'shell_R'), ()),
         ('shell_R, lid off', 'shell_R', F.shell(-1), car, (F.STEREO,)),
         ('shell_L, lid + shell_R off', 'shell_L', F.shell(1), car + ('shell_R',), (F.STEREO,))]
out = []
for what, name, way, gone, skip in cases:
    lowest = None
    for b in BARS:
        r.remove(what, name, T(way, b), gone, skip=skip); h = r.log[-1]['hits']
        out.append(dict(case=what, bar=b, hits=len(h), names=[x[1][:60] for x in h][:12])); print(what, b, len(h), flush=True)
        if not h: lowest = b; break
    out.append(dict(case=what, lowest_clear_bar=lowest)); print('LOWEST', what, lowest, flush=True)
json.dump(out, open(os.path.join(F.H, 'out/svc_sweep.json'), 'w'), indent=1)
