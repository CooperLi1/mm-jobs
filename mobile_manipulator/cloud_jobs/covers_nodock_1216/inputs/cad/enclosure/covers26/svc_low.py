"""12-13 (Astra B5, main: fuse access is a service procedure): can the well tray come out with the lift parked LOW (bar 385), and what must come off first? Read-only check on fitting.py's rig."""
import json, os, fitting as F
r = F.Rig(); F.build(r); a = r.bad
rev = lambda w: w[::-1]; T = lambda w, *bars: [(b, rev(w)) for b in bars]
out = []
def go(what, name, ways, gone, **k):
    b0 = r.bad; r.remove(what, name, ways, gone, **k); out.append(dict(step=what, part=name, hits=r.log[-1]['hits'], bar=r.log[-1]['bar']))
go('tray, bar 385, all fitted', 'well_tray', T(F.TRAY, 385.0), ())
car = ('lid', 'mast_boot', 'curtain_L', 'curtain_R')
go('lid at bar 385', 'lid', T(F.LID, 385.0), ('mast_boot',), skip=(F.STEREO,))
go('shell_R at bar 385, lid off', 'shell_R', T(F.shell(-1), 385.0), car, skip=(F.STEREO,))
go('shell_L at bar 385, lid + shell_R off', 'shell_L', T(F.shell(1), 385.0), car + ('shell_R',), skip=(F.STEREO,))
go('tray, bar 385, carriage lid + both shells off', 'well_tray', T(F.TRAY, 385.0), car + ('shell_L', 'shell_R'))
json.dump(dict(fit_pairs=a, rows=out), open(os.path.join(F.H, 'out/svc_low.json'), 'w'), indent=1)
for o in out: print(o['step'], '->', 'CLEAR' if not o['hits'] else f"{len(o['hits'])} hits {o['hits'][:4]}")
