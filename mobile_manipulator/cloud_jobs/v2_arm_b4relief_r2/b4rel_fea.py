"""B4 corner-relief stress check (2026-12-17, V2 arm session; adapted from v2_arm_b4w5/b4cor_fea.py). Zone = web (x 554.5..562) within r of a relief corner C (tab-bend end wall meets leg-bend end floor): C (y -40.05, z 308.99) and (53.94, 308.99).
Original doc: B4 W5 stress check (2026-12-16, arm session). Runs cad/v2_arm_r14/fea_v2b.py B4 UNCHANGED, with three in-process patches:
  1. the B4 STEP = $B4STEP (the order STEP with W1-W5 cut, or the control with W1-W4 only), not out/v2b_B4.step;
  2. the J5 rear-face tie = the SH5 shim annulus r 15..25 ($J5TIE "R,rin"), was r 16..28 (pre-shim model: tab on the J5 rim);
  3. fea_core Model.stress records every case's element von Mises so per-case utilisation near W5 can be read (vm * need / SY, as fea_b's envelope).
Writes $OUTJ/<tag>.json: per case the peak stress + utilisation within 2 / 4 / 10 mm of the W5 hole edge, the global peak + location + its distance
to constrained nodes, and fea_b's own linearised verdict. Changes no design source.
usage: B4STEP=... TAG=_w5 OUTJ=... [H=.. RFP=.. TTT=6.35] python b4cor_fea.py"""
import os, sys, json, runpy
import numpy as np
MM = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
A = os.path.join(MM, 'cad', 'v2_arm_r14'); sys.path.insert(0, os.path.join(MM, 'cad', 'arm_b'))
import fea_b
CORN = [(-40.05, 308.99), (53.94, 308.99), (-37.25, 306.19), (51.14, 306.19), (-36.05, 304.99), (49.94, 304.99)]; XW = (547.5, 569.0)   # r2 (Astra 12-17): old corner C, moved-in corner K, bulb centre; whole relief region x 548.05..568.3
R_, RIN_ = map(float, os.environ.get('J5TIE', '25,15').split(','))
REC = {'vm': [], 'cent': None}
_st0 = fea_b.fc.Model.stress
def _st(self, *a, **k):
    r = _st0(self, *a, **k); REC['vm'].append(np.array(self.vm, copy=True)); REC['cent'] = self.cent; return r
fea_b.fc.Model.stress = _st
_run0 = fea_b.run
def _run(name, step, t, fixed, tie, cases, **kw):
    step = os.environ['B4STEP']; c0 = tie[0]
    tie = [(c0[0], c0[1], R_, c0[3], RIN_)] + list(tie[1:]); print('B4REL step', step, '| J5 tie', tie[0], flush=True)
    names = [k for k in cases if not k.startswith('_')]; needs = {k: cases[k][2] for k in names}
    res = _run0(name, step, t, fixed, tie, cases, **kw)
    C = REC['cent']; d_ax = np.min([np.hypot(C[1] - y, C[2] - z) for y, z in CORN], axis=0); inz = (C[0] > XW[0]) & (C[0] < XW[1])
    vms = REC['vm'][-len(names):]; out = {}
    for k, vm in zip(names, vms):
        u = vm * needs[k] / fea_b.SY; o = dict(need=needs[k])
        for r in (4, 10, 15):
            m = inz & (d_ax <= r)
            o[f'cor_{r}mm'] = dict(vm_max=round(float(vm[m].max()), 1) if m.any() else None, u_max=round(float(u[m].max()), 3) if m.any() else None, n=int(m.sum()))
        i = int(np.argmax(vm)); o['global'] = dict(vm=round(float(vm[i]), 1), u=round(float(u[i]), 3), at=C[:, i].round(1).tolist(), dist_to_corner=round(float(d_ax[i]), 2))
        o['fea_b'] = dict(verdict=res[k]['verdict'], margin_lin=res[k]['margin_lin'], margin_peak=res[k]['margin_peak'], hot=[(h['peak'], h['at']) for h in res[k]['hot']])
        out[k] = o
        print(f"B4REL {k:6s} need {needs[k]:.2f} | corner 4mm u {o['cor_4mm']['u_max']} 10mm {o['cor_10mm']['u_max']} 15mm {o['cor_15mm']['u_max']} | global {o['global']['vm']} MPa u {o['global']['u']} at {o['global']['at']} | {o['fea_b']['verdict']}", flush=True)
    od = os.environ.get('OUTJ', '.'); os.makedirs(od, exist_ok=True)
    json.dump(dict(name=name, step=step, j5tie=[R_, RIN_], cases=out), open(os.path.join(od, name + '.json'), 'w'), indent=1)
    return res
fea_b.run = _run
os.chdir(A); sys.argv = [os.path.join(A, 'fea_v2b.py'), 'B4']
runpy.run_path(os.path.join(A, 'fea_v2b.py'), run_name='__main__')
