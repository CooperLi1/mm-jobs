"""rev 5.2p (coordinator: a clash reached Onshape from a STEP whose checks had not finished): gate the STEP on checks.
Run after checks.py. If checks.json is newer than out/lift_module.step and has no unallowed interference and no failed DFM / screw-stack rule,
copy the STEP to out/lift_module_CHECKED.step and write out/CHECKED.txt (STEP time, summary). Downstream (Onshape port, column, carriage) use
the CHECKED file only. Exit 1 (no copy) otherwise."""
import json, os, shutil, sys, time
import params_lift as P
OUT = os.path.join(P.HERE, 'out'); stp = os.path.join(OUT, 'lift_module.step'); js = os.path.join(OUT, 'checks.json')
if os.path.getmtime(js) < os.path.getmtime(stp):
    print('checks.json is older than the STEP: run checks.py first'); sys.exit(1)
stale = [f for f in ('params_lift.py', 'fab.py', 'assembly.py', 'bought.py', 'lib.py', 'checks.py', 'hole_reg.py', 'edge_rule.py') if os.path.getmtime(os.path.join(P.HERE, f)) > os.path.getmtime(stp)]
if stale:   # rev 5.2q: a source edited after the STEP was built = mixed state (the stray 5.2p run lesson)
    print('sources newer than the STEP:', stale, '-> NOT published'); sys.exit(1)
rep = json.load(open(js))
bad_i = [r for r in rep['interference'] if not r.get('allowed')]
bad_d = [r for r in rep['dfm'] if not r['ok']]
# Screw-stack acceptances: NAMED exceptions only (coordinator rule 2026-11-29: never a general relax). Key = (group, screw), value = reason + who accepted.
STACK_EXCEPTIONS = {}   # rev 5.2q: empty (cap M8x20 -> M8x22, chain mobile terminal M5x16 -> M5x10 DIN 7984: both fixed with existing specs)
bad_s = [r for r in rep['screws'] if not r.get('ok', True) and (r['group'], r['screw']) not in STACK_EXCEPTIONS]
hr = rep.get('hole_reg')
bad_h = ['hole_reg section missing (old checks.py)'] if hr is None else [f"{r['screw']} | {r['group']} | {r['pos']} | {'; '.join(r['defects'])}" for r in hr['fails']] + [f"hole without fastener {u['part']} d{u['d']} at {u['at']}" for u in hr['unused_bad']]
warn = [r for r in rep['dfm'] if r.get('warn')]
for r in bad_i: print('CLASH', r['at'], r['a'], r['b'], r['volume'])
for r in bad_d: print('DFM FAIL', r['part'], r['check'])
for r in bad_s: print('SCREW FAIL', r)
for r in bad_h: print('HOLE-REG FAIL', r)
bad_sl = ['sliders section missing'] if 'sliders' not in rep else rep['sliders']['fails']      # rev 5.2s: printed sliders one solid, no overlap
for r in bad_sl: print('SLIDER FAIL', r)
if bad_i or bad_d or bad_s or bad_h or bad_sl:
    print('NOT published'); sys.exit(1)
# rev 5.3c (main 2026-12-03: never overwrite a released CHECKED STEP): keep a labelled copy of every release in out/released/ (STEP + the quote set)
import glob as _glob, hashlib as _hl
_lab = os.environ.get('LIFT_REV', 'nolabel'); _rel = os.path.join(OUT, 'released'); os.makedirs(_rel, exist_ok=True)
def _md5(p):
    h = _hl.md5()
    with open(p, 'rb') as fh:
        for ch in iter(lambda: fh.read(1 << 20), b''): h.update(ch)
    return h.hexdigest()
_old = os.path.join(OUT, 'lift_module_CHECKED.step')
if os.path.exists(_old):
    try: _oldlab = open(os.path.join(OUT, 'CHECKED.txt')).read().split('Label:')[-1].strip() or 'old'
    except Exception: _oldlab = 'old'
    _dst = os.path.join(_rel, f'lift_module_CHECKED_{_oldlab}_{_md5(_old)[:8]}.step')
    if not os.path.exists(_dst): shutil.copyfile(_old, _dst)
shutil.copyfile(stp, os.path.join(OUT, 'lift_module_CHECKED.step') + '.tmp'); os.replace(os.path.join(OUT, 'lift_module_CHECKED.step') + '.tmp', os.path.join(OUT, 'lift_module_CHECKED.step'))
t = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(stp)))
open(os.path.join(OUT, 'CHECKED.txt'), 'w').write(f'lift_module.step of {t} passed checks.py: {len(rep["interference"])} overlaps all allowed, DFM {len(rep["dfm"])} rows ok ({len(warn)} WARN), screw stacks ok, hole registration {hr["n_screws"]} screws ok. Label: {os.environ.get("LIFT_REV", "")}\n')
_new = os.path.join(OUT, 'lift_module_CHECKED.step'); _m = _md5(_new)
shutil.copyfile(_new, os.path.join(_rel, f'lift_module_CHECKED_{_lab}_{_m[:8]}.step'))
_qd = os.path.join(P.HERE, '..', 'quote', 'lift'); _qr = os.path.join(_rel, f'quote_{_lab}_{_m[:8]}'); os.makedirs(_qr, exist_ok=True)
for _q in _glob.glob(os.path.join(_qd, 'lift_*')) + _glob.glob(os.path.join(_qd, 'manifest.csv')):
    if os.path.isfile(_q): shutil.copyfile(_q, os.path.join(_qr, os.path.basename(_q)))
print('published lift_module_CHECKED.step, STEP time', t, f'({len(warn)} DFM WARN rows)')
