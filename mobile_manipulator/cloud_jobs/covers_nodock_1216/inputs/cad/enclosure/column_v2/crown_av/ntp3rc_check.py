"""Neutrik NTP3RC right-angle 3.5 mm plug in the Adafruit 1752 (MAX9744) line-in jack X2 (4UCON 19269), crown r4: conservative envelope
from the maker drawings (no physical measurement). Read-only on cav_r4.py: a variant with the amplifier board lowered by DZ is built by
exec of the cav_r4 source with AMP z0 - DZ (amp base / cap / board / isolator follow; cup and its pad screws unchanged).
usage (second Mac): python ntp3rc_check.py <DZ> <TAG>  -> out/ntp3rc_<TAG>.json / .log, renders/ntp3rc_<TAG>_*.png

Sources (electrical/datasheets/):
  neutrik_ntp3rc/st-ntp3rc-1.pdf (Neutrik ST-NTP3RC rev A 30.07.12, md5 5a869072) + st-ntp3rc.dxf (md5 e66af483): pin 14 from the
     shoulder, 29 tip to body back (body 15.0 above the shoulder), body / strain relief 8.4 wide, 31.7 - 33.7 from the head top to the
     strain-relief end (head top 4.2 above the pin axis -> arm reach 29.5 max from the pin axis), arm axis 10.8 above the shoulder (DXF).
     General tolerance ISO 2768-m (+-0.2 on 6-30 mm).
  neutrik_ntp3rc/neutrik_ntp3rc.pdf: cable OD 2 - 4.5.  belden_9451_dl/belden_9451_techdata.pdf: 9451 OD 3.43, bend radius 36 mm stationary.
  jack_4uconn_19269/4uconn_19267_series.pdf (4UCON drawing 19267 rev B2, family 19267/68/69): bushing d5 +-0.15, axis 2.5 +-0.2 above
     the board, 17.00 long, bushing front 2.50 + 3.50 = 6.0 ahead of the first peg; Adafruit .brd package 4UCONN_19269: pegs at x 3.5 / 10.5,
     bushing to x -2.5 -> mouth 2.5 proud of the board edge (Adafruit STEP 1752_MAX9744.step box: 2.0 proud; the drawing value is used).
Envelope (conservative): mouth = board top edge + 2.5 + 0.2 (jack placement) + 0.2 (board pocket play) ; head d8.8 (8.4 + 0.4) from the
mouth to 15.4 (15.0 + 0.4); arm d8.8 to 29.8 from the pin axis, its top flush with the head top; then a straight cable stub d4.5 x 10
(no bend before it). Arm azimuth swept every 15 deg. Need: 1.5 (static 0.5 + 1.0 extra) to every rigid part.
"""
import os, sys, json, math, types, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
DZ = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0; TAG = sys.argv[2] if len(sys.argv) > 2 else 'dz%g' % DZ
SRC = sys.argv[3] if len(sys.argv) > 3 else 'cav_r4.py'        # r5n: optional model source (DZ then normally 0)
src = open(os.path.join(HERE, SRC)).read(); key = 'y0=-141.0, z0=1285.9,'
if DZ: assert src.count(key) == 1; src = src.replace(key, 'y0=-141.0, z0=%r,' % (1285.9 - DZ))
C = types.ModuleType('cav_r4v'); C.__file__ = os.path.join(HERE, 'cav_r4v.py')
exec(compile(src, C.__file__, 'exec'), C.__dict__)
A = C.A; import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
V = cq.Vector
def sh(o): return o.val() if hasattr(o, 'val') else o
def dist(a, b):
    m = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); m.Perform(); return m.Value() if m.IsDone() else float('nan')
def ivol(a, b):
    try: return float(sh(a).intersect(sh(b)).Volume())
    except Exception: return float('nan')
P = dict(head_d=8.8, body=15.4, arm_reach=29.8, stub=10.0, cab_d=4.5, mouth_proud=2.5, jack_tol=0.2, pocket_play=0.2, axis_h=2.5, need=1.5)
JY = C.AY0 + 16.891                       # X2 at board (x 0, y 16.891): board y -> crown y (AY0 + y); board x 0 = top edge AZ1
JX = C.AXT + P['axis_h']                  # pin axis, 2.5 above the board front face
Z_FACE_NOM = C.AZ1 + P['mouth_proud']; Z_FACE = Z_FACE_NOM + P['jack_tol'] + P['pocket_play']
def plug(phi_deg, zf=Z_FACE):
    r = P['head_d'] / 2; zt = zf + P['body']; za = zt - r                     # arm axis: arm top flush with the head top
    head = cq.Solid.makeCylinder(r, P['body'], V(JX, JY, zf), V(0, 0, 1))
    u = V(math.cos(math.radians(phi_deg)), math.sin(math.radians(phi_deg)), 0)
    arm = cq.Solid.makeCylinder(r, P['arm_reach'], V(JX, JY, za), u)
    stub = cq.Solid.makeCylinder(P['cab_d'] / 2, P['stub'], V(JX, JY, za) + u * P['arm_reach'], u)
    return head.fuse(arm).fuse(stub).clean(), head
crown = sh(C.crown('A')); N = C.new_parts()
rigid = {'crown': crown}
for k, v in N.items():
    if k in ('iso_env',): continue
    rigid[k] = cq.Compound.makeCompound([sh(q) for q in v]) if isinstance(v, list) else sh(v)
for k in ('col_C2s_a', 'col_C2s_b', 'col_C2f', 'col_C2r', 'col_C2rw', 'col_C4_pY', 'col_C4_mY', 'col_C4w', 'col_H1', 'col_LED', 'col_COAX', 'col_C3a', 'col_C3b'):
    try: rigid[k] = sh(A.load(k))
    except Exception as e: print('ref missing', k, e, flush=True)
iso = sh(N['iso_env'])                  # isolator body (soft, but reserved): own row
R = dict(DZ=DZ, tag=TAG, params=P, jack=dict(x=JX, y=JY, z_face_nom=Z_FACE_NOM, z_face_worst=Z_FACE, board_top=C.AZ1), rows={}, phi={})
_, head = plug(0.0)
R['head_top_worst'] = Z_FACE + P['body']; R['head_top_nom'] = Z_FACE_NOM + 15.0
for k, s in rigid.items():
    if k in ('amp_board', 'amp_env'): continue                               # the jack sits on the board; amp_env is the component box under the jack
    R['rows'][k] = round(dist(head, s), 3)
R['head_min'] = min(R['rows'].items(), key=lambda kv: kv[1])
print('jack', R['jack'], 'head top worst', round(R['head_top_worst'], 2), 'nominal', round(R['head_top_nom'], 2), flush=True)
print('head (azimuth-free) min distance', R['head_min'], 'crown', R['rows'].get('crown'), flush=True)
for phi in range(0, 360, 15):
    p, _ = plug(float(phi)); row = {}
    for k, s in list(rigid.items()) + [('iso_env', iso)]:
        if k in ('amp_board', 'amp_env'): continue
        bb, bp = s.BoundingBox(), p.BoundingBox()
        if bb.xmin > bp.xmax + 3 or bp.xmin > bb.xmax + 3 or bb.ymin > bp.ymax + 3 or bp.ymin > bb.ymax + 3 or bb.zmin > bp.zmax + 3 or bp.zmin > bb.zmax + 3: continue
        row[k] = round(dist(p, s), 3)
    mk = min(row.items(), key=lambda kv: kv[1]) if row else ('-', 99)
    R['phi'][phi] = dict(min=mk, ok=bool(mk[1] >= P['need'] - 1e-6), rows=row)
    print('phi %3d  min %-14s %7.3f  %s' % (phi, mk[0], mk[1], 'OK' if mk[1] >= P['need'] - 1e-6 else 'FAIL'), flush=True)
okphi = [ph for ph, v in R['phi'].items() if v['ok']]
R['head_ok'] = bool(R['head_min'][1] >= P['need'] - 1e-6); R['ok_azimuths'] = okphi
R['PASS'] = R['head_ok'] and bool(okphi)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(R, open(os.path.join(HERE, 'out', f'ntp3rc_{TAG}.json'), 'w'), indent=1, default=str)
print('NTP3RC', TAG, 'PASS' if R['PASS'] else 'FAIL', 'head min', R['head_min'], 'ok azimuths', okphi, flush=True)
# renders: section x = JX (through the pin axis) and y = JY, with the best azimuth plug
try:
    sys.path.insert(0, '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop'); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'gripper_light', 'out', 'rev1n4', 'tools'))
    from secplot import secplot
    best = max(R['phi'].items(), key=lambda kv: kv[1]['min'][1])[0]
    pb, _ = plug(float(best))
    parts = [('crown', crown, '#bdbdbd'), ('amp_board', rigid['amp_board'], '#31a354'), ('amp_cap', rigid['amp_cap'], '#fdae6b'), ('amp_base', rigid['amp_base'], '#fdd0a2'),
             ('cup', rigid['cup'], '#9ecae1'), ('iso_env', iso, '#c6dbef'), ('screws_amp', rigid['screws_amp'], '#636363'), ('NTP3RC envelope (phi %d)' % best, pb, '#e31a1c')]
    O = (JX, JY, Z_FACE)                 # secplot's cutting face is 400 x 400 about its origin: the origin must sit at the jack (z 1340), not at 0
    zw = (C.AZ1 - 25 - Z_FACE, 1362 - Z_FACE)
    secplot(parts, O, (1, 0, 0), (0, 1, 0), (0, 0, 1), os.path.join(HERE, 'renders', f'ntp3rc_{TAG}_sec_x.png'), win=(-45, 45) + zw,
            title='%s (%s, DZ %g): section x = %.1f through the jack axis. Axes from the worst-case jack mouth (y %.1f, z %.2f); roof inner at %.2f' % (TAG, SRC, DZ, JX, JY, Z_FACE, 1357.5 - Z_FACE))
    secplot(parts, O, (0, 1, 0), (1, 0, 0), (0, 0, 1), os.path.join(HERE, 'renders', f'ntp3rc_{TAG}_sec_y.png'), win=(-45, 45) + zw,
            title='%s (%s, DZ %g): section y = %.1f through the jack axis. Axes from the worst-case jack mouth (x %.1f, z %.2f); roof inner at %.2f' % (TAG, SRC, DZ, JY, JX, Z_FACE, 1357.5 - Z_FACE))
    print('renders written, best phi', best, flush=True)
except Exception as e:
    print('render failed', repr(e), flush=True)
