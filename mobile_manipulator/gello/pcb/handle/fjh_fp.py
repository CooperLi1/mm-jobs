"""Custom KiCad footprint for the Favor Union FJH10K-S3D Hall thumbstick (vendor drawing FJH10K-S3D.pdf, 2024-04-19,
cad/gello/vendor/favor_FJH10K-S3D/). Written in the HANDLE BOARD frame: footprint origin = stick axis, the stick's own Y+ (VR2 side)
points to footprint +X, its X+ (VR1 side) to footprint +Y (KiCad y down) -> SW tab toward -X (handle rear), VR1 toward +Y (= grip -y).
Drawing (stick frame, mm): VR2 pins 3/2/1 at (-2.5/0/+2.5, +8.73); VR1 pins 3'/2'/1' at (+8.73, +2.5/0/-2.5); 6 x d1.0 (+0.1);
pegs 4 x d1.5 (+0.1) at (+-6.325, +-5); switch a/c at (-/+3.25, -5.75), b/d at (-/+3.25, -10.25), 4 x d1.2 (+0.1).
Pins: 3 VDD, 2 VOUT, 1 GND (both pots, 'VR' = Hall channel); switch: a-c common, b-d common.
Map stick (sx, sy) -> footprint (X, Y) = (sy, sx)  [KiCad y down: grip y = -Y]."""
PADS = []      # (num, X, Y, drill, pad, kind)
for num, sx in (('3', -2.5), ('2', 0.0), ('1', 2.5)):
    PADS.append(('V2_' + num, 8.73, sx, 1.0, 1.6, 'tht'))
for num, sy in (('3', 2.5), ('2', 0.0), ('1', -2.5)):
    PADS.append(('V1_' + num, sy, 8.73, 1.0, 1.6, 'tht'))
for (sx, sy) in ((-6.325, -5), (6.325, -5), (-6.325, 5), (6.325, 5)):
    PADS.append(('', sy, sx, 1.6, 1.6, 'npth'))
for num, sx, sy in (('a', -3.25, -5.75), ('c', 3.25, -5.75), ('b', -3.25, -10.25), ('d', 3.25, -10.25)):
    PADS.append(('S_' + num, sy, sx, 1.2, 1.9, 'tht'))
BODY = (-11.6, 9.8, -7.6, 9.8)     # X0 X1 Y0 Y1 (stick frame: sy -11.6..9.8, sx -7.6..9.8)

def write(path):
    L = ['(footprint "FJH10K-S3D_Hall_Thumbstick" (version 20240108) (generator "gello") (layer "F.Cu")',
         '  (descr "Favor Union FJH10K-S3D Hall thumbstick, drawing 2024-04-19 (handle-board frame)")',
         '  (attr through_hole)',
         '  (fp_text reference "REF**" (at 0 -13) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
         '  (fp_text value "FJH10K-S3D" (at 0 13) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))']
    X0, X1, Y0, Y1 = BODY
    for (a, b, c, d) in ((X0, Y0, X1, Y0), (X1, Y0, X1, Y1), (X1, Y1, X0, Y1), (X0, Y1, X0, Y0)):
        L.append(f'  (fp_line (start {a} {b}) (end {c} {d}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
        L.append(f'  (fp_line (start {a} {b}) (end {c} {d}) (stroke (width 0.05) (type solid)) (layer "F.CrtYd"))')
    for num, x, y, dr, pd, kind in PADS:
        if kind == 'npth':
            L.append(f'  (pad "" np_thru_hole circle (at {x} {y}) (size {pd} {pd}) (drill {dr}) (layers "*.Cu" "*.Mask"))')
        else:
            L.append(f'  (pad "{num}" thru_hole circle (at {x} {y}) (size {pd} {pd}) (drill {dr + 0.1:.2f}) (layers "*.Cu" "*.Mask"))')
    L.append(')')
    open(path, 'w').write('\n'.join(L) + '\n')

if __name__ == '__main__':
    import os
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gello.pretty'); os.makedirs(d, exist_ok=True)
    write(os.path.join(d, 'FJH10K-S3D_Hall_Thumbstick.kicad_mod')); print('ok')
