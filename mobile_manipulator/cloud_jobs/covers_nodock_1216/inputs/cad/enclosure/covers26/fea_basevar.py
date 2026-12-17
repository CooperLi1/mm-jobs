"""12-12 base FEA: counterfactual + fix variants for the 2 gate fails ('side above the shoe window' 16.35 mm / 33.7 MPa, 'rear' 11.56 mm; 12-11 10:34
run on the then geometry: 4.81 / 14.5 and 7.76 / 15.1). base.py untouched: variants monkeypatch it (or load the verbatim 12-11 copy).
  cf1211 : fea_cf_base_1211.py (base.py 12-11 10:31), COVERS_STRIPS=separate as then; its seam screws at x +-(XS + 8)
  slots  : today's base, side vents back to the 12-11 vertical slots (4 wide, pitch 8), same fields          -> is it the louvers?
  w2     : today's base, field 'fan L intake' (x -96..-16, the one over the window) with louver posts every ~25 instead of 55 (3 bays of 24.6):
           free area 3130 mm2 vs floor 2926, side L 19620 vs 18642 (formula, vent_table). (Dropping the lowest row for a lintel gives 2714 < 2926: rejected.)
  b1     : today's base + the 12-11 post-to-skin web restored where it fits: base_M arm off the post (-145, 278) + web x -132.5..-129.5 to the 8 mm skin (y 314.7), z 103.5..188 and 264..deck
  r1     : today's base + inner rib on the rear wall of base_RL at y 146..154, x -394.5..-384.5, z 160..287 (to the deck)  [clearance: see FEA_NOTES]
Builds out/x_bv_<v>_base_{FL,ML,RL}.step (one CadQuery process per variant), then fea_base.py on each (FEA python).
usage: CQ python fea_basevar.py all [FEA python] [variants,...]     (internal: fea_basevar.py build <v>)"""
import os, sys, subprocess
H = os.path.dirname(os.path.abspath(__file__)); CQ = sys.executable
V = ['cf1211', 'slots', 'w2', 'r1', 'b1']
WEB = [(-137.0, -129.5, 280.0, 291.0), (-132.5, -129.5, 280.0, 314.7)]      # b1: arm off the post (-145, 278, d 18.9) + web to the full 8 mm skin just forward of the seam relief (x > -132.5)
WEB_Z = [(103.5, 188.0), (264.0, None)]      # skips the 'lift drive L' louvers (z 192..~261, they start at x -132.25)
def build(v):
    import importlib.util as IU
    if v == 'cf1211':
        s = IU.spec_from_file_location('base', os.path.join(H, 'fea_cf_base_1211.py')); B = IU.module_from_spec(s); sys.modules['base'] = B; s.loader.exec_module(B)
    else:
        import base as B
    from prims import Box
    if v == 'slots':
        old = B.slot
        def vents(side, seg):
            out = []
            for s_, (x0, x1), (z0, z1) in B.VENTS:
                if s_ != side: continue
                n = int((x1 - x0 - 4) // 8) + 1; a = (x0 + x1) / 2 - (n - 1) * 4; z1 = min(z1, 258.0)
                out += [old('y', (a + 8 * i, (z0 + z1) / 2), z1 - z0, 4.0, 300, 340) for i in range(n) if seg(a + 8 * i)]
            return out
        B.vents = vents
    if v == 'w2':
            S0 = B.louver_segs
            def segs(i, seg_ok, zlo):
                if i != 2: return S0(i, seg_ok, zlo)
                k = B.LSPAN; B.LSPAN = 25.0
                try: return S0(i, seg_ok, zlo)
                finally: B.LSPAN = k
            B.louver_segs = segs
    if v == 'r1':
        sh0 = B.shell
        def shell(seg, side, raw=False):
            w = sh0(seg, side, raw)
            return w + Box(-394.5 - 0.5, -384.5, 146.0 * side if side > 0 else -154.0, 154.0 if side > 0 else -146.0, 160.0, B.DIN + 0.5) if (seg == 'R' and not raw) else w
        B.shell = shell
    if v == 'b1':
        sh1 = B.shell
        def shell(seg, side, raw=False):
            w = sh1(seg, side, raw)
            if seg != 'M' or raw or side < 0: return w
            for a, b, c, d in WEB:
                for z0, z1 in WEB_Z: w = w + Box(a, b, c, d, z0, z1 if z1 else B.DIN + 0.5)
            return w
        B.shell = shell
    import cadquery as cq
    for g in 'FMR':
        w = B.shell(g, 1).cq(); print(v, f'base_{g}L', w.val().isValid(), len(w.solids().vals()), round(w.val().Volume() / 1000, 1), flush=True)
        cq.exporters.export(w, os.path.join(H, 'out', f'x_bv_{v}_base_{g}L.step'))
if __name__ == '__main__':
    if sys.argv[1] == 'build': build(sys.argv[2]); sys.exit(0)
    FEA = sys.argv[2] if len(sys.argv) > 2 else '/Users/yl526/helpfulcad/mobile_manipulator/cad/review/fea/.venv/bin/python'
    vs = sys.argv[3].split(',') if len(sys.argv) > 3 else V
    for v in vs:
        if v.startswith('exp_'):      # FEA-only bisect on today's out/base_*L.step (fea_base FB_EXP): exp_web, exp_seamfull
            print('=== fea_base', v, flush=True); subprocess.run([FEA, os.path.join(H, 'fea_base.py')], cwd=H, env=dict(os.environ, FB_EXP=v[4:], FB_OUT=f'fea_base_{v}.json')); continue
        env = dict(os.environ, **({'COVERS_STRIPS': 'separate'} if v == 'cf1211' else {}))
        r = subprocess.run([CQ, os.path.abspath(__file__), 'build', v], cwd=H, env=env)
        if r.returncode: print('BUILD FAILED', v, flush=True); continue
        print('=== fea_base', v, flush=True)
        subprocess.run([FEA, os.path.join(H, 'fea_base.py')], cwd=H, env=dict(env, FB_STEP=f'x_bv_{v}_', FB_OUT=f'fea_base_{v}.json', **({'FB_BASE': 'fea_cf_base_1211.py'} if v == 'cf1211' else {})))
