"""rev 5.2g: draw-wire sensor close-ups with the parts in front of it hidden (chain, end angles, motor bracket web). python render_dw.py"""
import os
import params_lift as P, assembly as A, render_lift as RL
HIDE = ('drag_chain', 'chain_fix_adapter', 'end_angle', 'foot_bracket', 'motor_bracket', 'REF', 'upright_4080_R', 'support', 'bk12', 'motor', 'coupler', 'screw')
def main():
    parts = [p for p in A.build(P.Z_MIN) if not p.name.startswith(HIDE)]
    items = RL.scene(parts); out = os.path.join(P.HERE, 'renders')
    vt = RL.vtk_scene(items, (1100, 900))
    for nm, d, f, s in (('drawwire_closeup', (-1.0, -0.6, 0.45), (-14, 25, 115), 70), ('drawwire_under', (-1.0, -0.5, -0.25), (-14, 30, 70), 45)):
        RL.shot(vt, os.path.join(out, nm + '.png'), d, focus=f, scale=s); print('wrote', nm)
if __name__ == '__main__':
    main()
