"""B4 corner-relief + J5 window stress check r2b (2026-12-17, V2 arm session; Astra review/b14_relief_1217/astra_r2.md section 6).
Runs cad/v2_arm_r14/fea_v2b.py B4 UNCHANGED via runpy (run.sh sets MAT_SY=159 TT3=1 TT3_N=30, the s17c basis), with in-process patches:
  1. the B4 STEP = $B4STEP (control = released c103a6b7, fix = r2 1b079d4e);
  2. J5 support tie r 25 / inner r 15 (SH5 annulus, as v2_arm_b4w5);
  3. fea_core Model.stress records every case's element von Mises.
Zones (unrounded utilisation u = vm * need / SY, the fea_b envelope measure):
  cA / cB: x 547.5..569, distance in y-z to the NEAREST of that side's 3 refs (old corner C, moved corner K, bulb centre) <= 4 / 10 / 15;
  j5: 3D distance to the J5-window jog / old PKA4 hot spot points (566.6, 1.6, 321.0), (565.2, 1.5, 323.9) <= 3 / 6 / 10.
Writes $OUTJ/<name>.json; prints one 'B4REL' line per case. usage: B4STEP=... TAG=_rel_fix OUTJ=... H=.. RFP=.. TTT=6.35 python b4rel_fea.py"""
import os, sys, json, runpy, math
import numpy as np
MM = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
A = os.path.join(MM, 'cad', 'v2_arm_r14'); sys.path.insert(0, os.path.join(MM, 'cad', 'arm_b'))
import fea_b
ZC = {'cA': [(-40.05, 308.99), (-37.25, 306.19), (-36.05, 304.99)], 'cB': [(53.94, 308.99), (51.14, 306.19), (49.94, 304.99)]}; XW = (547.5, 569.0); RC = (4, 10, 15)
J5P = [(566.6, 1.6, 321.0), (565.2, 1.5, 323.9)]; RJ = (3, 6, 10)
R_, RIN_ = map(float, os.environ.get('J5TIE', '25,15').split(','))
REC = {'vm': [], 'cent': None}
_st0 = fea_b.fc.Model.stress
def _st(self, *a, **k):
    r = _st0(self, *a, **k); REC['vm'].append(np.array(self.vm, copy=True)); REC['cent'] = self.cent; return r
fea_b.fc.Model.stress = _st
_run0 = fea_b.run
def _run(name, step, t, fixed, tie, cases, **kw):
    step = os.environ['B4STEP']; c0 = tie[0]
    tie = [(c0[0], c0[1], R_, c0[3], RIN_)] + list(tie[1:]); print('B4REL step', step, '| J5 tie', tie[0], '| SY', fea_b.SY, flush=True)
    names = [k for k in cases if not k.startswith('_')]; needs = {k: cases[k][2] for k in names}
    res = _run0(name, step, t, fixed, tie, cases, **kw)
    C = REC['cent']; inx = (C[0] > XW[0]) & (C[0] < XW[1])
    D = {z: np.min([np.hypot(C[1] - y, C[2] - zz) for y, zz in P], axis=0) for z, P in ZC.items()}
    D['j5'] = np.min([np.sqrt((C[0] - x) ** 2 + (C[1] - y) ** 2 + (C[2] - zz) ** 2) for x, y, zz in J5P], axis=0)
    vms = REC['vm'][-len(names):]; out = {}
    for k, vm in zip(names, vms):
        u = vm * needs[k] / fea_b.SY; o = dict(need=needs[k], zones={})
        for z in ('cA', 'cB', 'j5'):
            for r in (RJ if z == 'j5' else RC):
                m = (D[z] <= r) & (inx if z != 'j5' else True)
                o['zones'][f'{z}_{r}'] = dict(u_max=float(u[m].max()) if m.any() else None, vm_max=float(vm[m].max()) if m.any() else None, n=int(m.sum()))
        i = int(np.argmax(vm)); o['global'] = dict(vm=float(vm[i]), u=float(u[i]), at=C[:, i].round(2).tolist())
        o['fea_b'] = dict(verdict=res[k]['verdict'], margin_lin=res[k]['margin_lin'], margin_peak=res[k]['margin_peak'])
        out[k] = o
        print('B4REL', k, 'need', needs[k], '|', ' '.join(f"{z} {v['u_max'] if v['u_max'] is None else round(v['u_max'], 3)}" for z, v in o['zones'].items()), '| global', round(o['global']['vm'], 1), 'at', o['global']['at'], '|', o['fea_b']['verdict'], flush=True)
    od = os.environ.get('OUTJ', '.'); os.makedirs(od, exist_ok=True)
    json.dump(dict(name=name, step=step, sy=fea_b.SY, j5tie=[R_, RIN_], cases=out), open(os.path.join(od, name + '.json'), 'w'), indent=1)
    return res
fea_b.run = _run
os.chdir(A); sys.argv = [os.path.join(A, 'fea_v2b.py'), 'B4']
runpy.run_path(os.path.join(A, 'fea_v2b.py'), run_name='__main__')
