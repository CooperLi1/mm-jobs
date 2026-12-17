"""Crown audio + soft power switch, merged (2026-12-04, crown AV agent). col.py and audio_prop/ are imported read-only; nothing outside crown_av/ is written.
Robot frame, mm (+X forward, +Y left, +Z up).

Built here = audio_prop/prop.py look A (mic tray under the roof, speaker cup on the -Y wall, 8-slot grille); r3 (main ruling 2026-12-04 16:09): the +Y mirror grille
is cut THROUGH the wall as a crown air vent (same 8 slots), no longer a blind 1 mm dummy.
PLUS
  S2   : APIELE AP19BF-11EZ 19 mm maintained ring-LED pushbutton (maker spec APIELE_19mm_Spec_B.pdf md5 28c206fe) in the crown REAR wall at
         (y -55, z 1310): dia 19.2 through hole, dia 34 x 1.5 inner pad (45 deg chamfered rim, wall 4.0 of the part's 10 max), the part's own M19x1 nut.
  CH1  : printed connector holder (base + cap, 2 x M3x25 ISO 7380 through both into 2 rear-wall bosses) beside the switch. It holds the two
         CROWN-side halves of the lift-off joints: the USB-A plug of the A-to-C lead and the 4-way Micro-Fit plug of the switch pigtail.
         The column-side halves (USB extension A socket, W51 Micro-Fit receptacle) push on by hand from below with the crown held above its seat.
"""
import os, sys, math
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'audio_prop'))
import prop as A
box, cyl_x, cyl_y, cyl_z = A.box, A.cyl_x, A.cyl_y, A.cyl_z
CX0, T = A.CX0, A.T_CROWN
X_OUT, X_IN = CX0, CX0 + T                          # rear wall outer / inner face  -118.0 / -115.5

# ------------------------------------------------------------------ S2 (numbers from the maker spec p2 unless marked)
SW = dict(y=-55.0, z=1310.0, hole=19.2, pad_d=34.0, pad_t=1.5, head_d=21.8, head_h=1.6, thread_d=19.0, to_tips=33.0, tips=6.5,
          with_socket=41.5, socket_l=22.0, socket_d=22.0,     # socket_d: NOT dimensioned by the maker; 22 = bound (<= nut 25)
          nut_d=25.0, nut_t=4.0,                               # 25 = dimension on the hex view; nut thickness NOT given: 4.0 assumed
          bend=20.0, ko_d=28.0)                                # 5 x 0.5 mm2 leads leave axially: 20 mm bend zone (R >= 10 = 5 x d2), d28 keep-out
X_PAD = X_IN + SW['pad_t']                           # -114.0 nut seat
X_SOCK1 = X_OUT - SW['head_h'] + SW['with_socket']   # -78.1 back of the plugged-in socket
X_KO1 = X_SOCK1 + SW['bend']                         # -58.1 end of the wire bend zone

def sw_pad():
    s = SW; r = s['pad_d'] / 2; c = s['pad_t']
    return cq.Workplane('YZ', origin=(X_IN - 0.3, 0, 0)).center(s['y'], s['z']).circle(r).workplane(offset=0.3 + c).circle(r - c).loft(combine=True)
def sw_hole(): return cyl_x(SW['y'], SW['z'], SW['hole'] / 2, X_OUT - 2.0, X_PAD + 2.0)
def sw_parts():
    s = SW; y, z = s['y'], s['z']
    head = cyl_x(y, z, s['head_d'] / 2, X_OUT - s['head_h'], X_OUT)
    body = cyl_x(y, z, s['thread_d'] / 2, X_OUT, X_OUT - s['head_h'] + s['to_tips'] - s['tips'])            # threaded bush + base, to the terminal roots
    sock = cyl_x(y, z, s['socket_d'] / 2, X_SOCK1 - s['socket_l'], X_SOCK1)
    nut = cyl_x(y, z, s['nut_d'] / 2, X_PAD, X_PAD + s['nut_t']).cut(cyl_x(y, z, s['thread_d'] / 2, X_PAD - 1, X_PAD + s['nut_t'] + 1))
    return dict(sw_head=head, sw_body=body.union(sock), sw_nut=nut)
def sw_keepout(): return cyl_x(SW['y'], SW['z'], SW['ko_d'] / 2, X_IN, X_KO1)      # nut swing + socket + lead bend zone
def sw_wrench(): return cyl_x(SW['y'], SW['z'], 16.0, X_PAD, X_PAD + 12.0)          # ring spanner / socket OD 32 over the nut [E]: tool check only

# ------------------------------------------------------------------ CH1 connector holder
SCR25 = dict(d=3.0, L=25.0, head_d=5.7, head_h=1.65, pilot=2.8, clear=3.4)          # M3x25 ISO 7380-1 (same screw as the C3 bezel join)
USBA = dict(w=16.0, t=8.1, l=30.0, shell=(12.0, 4.5, 12.0), sock=(16.0, 8.5, 38.0), cable_d=3.1)
#   USB-A plug overmould of the 0.3 m lead (StarTech R2ACR-30C-USB-CABLE, cable OD 3.1 from its datasheet md5 81205a93): overmould NOT published
#   (only the 29 x 15 product envelope) -> 16 x 8.1 x 30 [E]; shell 12 x 4.5 x 12 (11.75 min exposed per the Same Sky / L-com drawings);
#   mating A socket overmould of the 3 m extension 16 x 8.5 x 38 [E; no extension with a dimensioned overmould was found].
#   Drawn alternative: Same Sky CBL-UA-UC-05BT (0.5 m only): A overmould 18 x 15.8 x 7.8 + 9.85 strain relief, cable OD 4.7 (md5 2c64f928 p2).
CONN = dict(w=9.6, t=9.6, l=17.0, mate=(6.85, 7.57, 7.77))
#   Molex Micro-Fit 3.0 2x2. Receptacle 43025-0400 (W51 side, female 43030): 6.85 wide x 7.57 high (with latch) x 14.00 long, mated pair 24.77
#   (Molex SD-43025-001 rev A8, md5 820ae239). Plug 43020-0401 (crown side, male 43031, no ears): outside NOT obtained (molex.com unreachable 2026-12-04)
#   -> 9.6 x 9.6 x 17.0 [E]: the cradle pocket for it is PROVISIONAL. mate = the part of the receptacle left outside the plug (24.77 - 17.0).
CH = dict(z=(1299.0, 1332.0), x_back=X_IN + 12.0, plate=3.5, rib=10.0, cap=3.0, y=(-119.0, -72.0), scr=((-100.7, 1313.0), (-76.0, 1326.0)),
          boss_l=12.0, boss_w=8.0, usb_y=(-97.0, -80.0), conn_y=None, web=7.4, end=4.0, lip=1.5, shoulder=1.2, play=0.3)
CH['conn_y'] = (CH['y'][0] + CH['end'], CH['y'][0] + CH['end'] + CONN['w'] + 1.0)      # -113.0 .. -102.4; screw 1 sits in the 7.4 web between the channels (driver path clear of the cup)
assert abs(CH['usb_y'][0] - CH['web'] - CH['conn_y'][1]) < 1e-9
XB = CH['x_back']                                   # -103.5 boss tips = holder back
XP = XB + CH['plate']                               # -100.0 channel floor
XR = XP + CH['rib']                                 # -90.0 rib tops = cap seat
XC = XR + CH['cap']                                 # -87.0 cap front = screw head seat

def ch_bosses():
    """2 bosses on the rear wall inner face, 45 deg underside (crown prints upright), tip at XB. Root starts 0.5 inside the wall."""
    w = None; h = CH['boss_w'] / 2; x0 = X_IN - 0.5
    for y, z in CH['scr']:
        pts = [(x0, z + h), (XB, z + h), (XB, z - h), (x0, z - h - (XB - x0))]
        b = cq.Workplane('XZ', origin=(0, y + h, 0)).polyline(pts).close().extrude(2 * h)
        w = b if w is None else w.union(b)
    return w
def ch_pilots():
    w = None
    for y, z in CH['scr']:
        p = cyl_x(y, z, SCR25['pilot'] / 2, XC - SCR25['L'] - 1.0, XB + 1.0)       # 1 mm past the screw tip (x -113): 2.5 of boss root + the 2.5 wall stay solid outside
        w = p if w is None else w.union(p)
    return w
def ch_base():
    """back plate on the 2 boss tips + 3 ribs = 2 channels open to +x. USB channel: top lip (cable slot 5.5) takes the push when the column socket is
    pushed on, two bottom shoulders (shell opening 13.0) take the pull when it is unplugged. Micro-Fit channel: housing between a bottom rim and a top lip."""
    c = CH; z0, z1 = c['z']; y0, y1 = c['y']; k = CONN
    o = box((XB, XR), (y0, y1), (z0, z1))
    u0, u1 = c['usb_y']; k0, k1 = c['conn_y']; uc = (u0 + u1) / 2; kc = (k0 + k1) / 2
    o = o.cut(box((XP, XR + 1), (u0, u1), (z0 - 1, z1 + 1))).cut(box((XP, XR + 1), (k0, k1), (z0 - 1, z1 + 1)))
    o = o.union(box((XP - 0.01, XR), (u0 - 0.01, u1 + 0.01), (z1 - c['lip'], z1)).cut(box((XP + 1.2, XR + 1), (uc - 2.75, uc + 2.75), (z1 - c['lip'] - 1, z1 + 1))))          # top lip, cable slot
    o = o.union(box((XP - 0.01, XR), (u0 - 0.01, u1 + 0.01), (z0, z0 + c['shoulder'])).cut(box((XP + 1.2, XR + 1), (uc - 6.5, uc + 6.5), (z0 - 1, z0 + c['shoulder'] + 1))))  # bottom shoulders
    zk1 = z0 + c['shoulder'] + k['l'] + c['play']
    o = o.union(box((XP - 0.01, XR), (k0 - 0.01, k1 + 0.01), (z0, z0 + c['shoulder'])).cut(box((XP, XR + 1), (kc - k['mate'][0] / 2 - 0.5, kc + k['mate'][0] / 2 + 0.5), (z0 - 1, z0 + c['shoulder'] + 1))))
    o = o.union(box((XP - 0.01, XR), (k0 - 0.01, k1 + 0.01), (zk1, zk1 + c['lip'])).cut(box((XP + 1.2, XR + 1), (kc - 3.5, kc + 3.5), (zk1 - 1, zk1 + c['lip'] + 1))))            # top lip, 4-wire slot
    for y, z in c['scr']: o = o.cut(cyl_x(y, z, SCR25['clear'] / 2, XB - 1, XR + 1))
    return o
def ch_cap():
    """flat cap on the rib tops with pads that reach down to 0.2 above each connector body (capture, not squeeze: the overmould sizes are not published)."""
    c = CH; z0, z1 = c['z']; y0, y1 = c['y']; u = USBA; k = CONN
    o = box((XR, XC), (y0, y1), (z0, z1))
    u0, u1 = c['usb_y']; k0, k1 = c['conn_y']
    o = o.union(box((XP + u['t'] + 0.2, XR + 0.01), (u0 + 0.3, u1 - 0.3), (z0 + c['shoulder'] + 0.3, z1 - c['lip'] - 0.3)))
    if k['t'] + 0.2 < c['rib'] - 1.0: o = o.union(box((XP + k['t'] + 0.2, XR + 0.01), (k0 + 0.3, k1 - 0.3), (z0 + c['shoulder'] + 0.3, z0 + c['shoulder'] + k['l'])))
    for y, z in c['scr']: o = o.cut(cyl_x(y, z, SCR25['clear'] / 2, XR - 12, XC + 1))
    return o
def _screw25(p):
    w = cq.Workplane(cq.Plane(origin=p, xDir=(0, 1, 0), normal=(-1, 0, 0)))
    return w.circle(SCR25['d'] / 2).extrude(SCR25['L']).union(w.circle(SCR25['head_d'] / 2).extrude(-SCR25['head_h']))
def usb_joint():
    """crown-side A plug in the channel (overmould top under the lip), its shell through the shoulders, and the column-side A socket overmould mated below."""
    c = CH; u = USBA; yc = sum(c['usb_y']) / 2; z1 = c['z'][1] - c['lip'] - 0.15; zp0 = z1 - u['l']
    plug = box((XP, XP + u['t']), (yc - u['w'] / 2, yc + u['w'] / 2), (zp0, z1))
    xs = XP + u['t'] / 2
    shell = box((xs - u['shell'][1] / 2, xs + u['shell'][1] / 2), (yc - u['shell'][0] / 2, yc + u['shell'][0] / 2), (zp0 - u['shell'][2], zp0))
    zs1 = c['z'][0] - 0.15
    sock = box((xs - u['sock'][1] / 2, xs + u['sock'][1] / 2), (yc - u['sock'][0] / 2, yc + u['sock'][0] / 2), (zs1 - u['sock'][2], zs1))
    return dict(usb_a_plug=plug.union(shell), usb_a_socket=sock.cut(shell))
def conn_joint():
    c = CH; k = CONN; yc = sum(c['conn_y']) / 2; z0 = c['z'][0] + c['shoulder'] + 0.15
    plug = box((XP, XP + k['t']), (yc - k['w'] / 2, yc + k['w'] / 2), (z0, z0 + k['l']))
    m = k['mate']; xs = XP + k['t'] / 2
    rec = box((xs - m[1] / 2, xs + m[1] / 2), (yc - m[0] / 2, yc + m[0] / 2), (z0 - m[2], z0))
    return dict(mf_plug=plug, mf_receptacle=rec)

# ------------------------------------------------------------------ harness inside the crown
ZONES = {'USB lead spare length (flat loop R >= 22 under the roof)': dict(box=((-97.0, -50.0), (-104.0, -32.0), (1334.0, 1341.0))),
         'S2 pigtail (5 x 0.5 mm2, 150 mm)': dict(box=((-84.0, -58.5), (-112.0, -41.0), (1296.0, 1334.0)), allow=('sw_body',))}
def usb_route(R=14.0):
    """centre line of the USB lead from the holder lip slot up, over to the board's USB-C plug tail (straight plug, pointing rearward). Returns (tube, length, R)."""
    r = USBA['cable_d'] / 2; xs = XP + USBA['t'] / 2; yc = sum(CH['usb_y']) / 2; z1 = CH['z'][1]
    zp = (A.USB['z'][0] + A.USB['z'][1]) / 2; xp = A.USB['x'][0]; yp = A.MIC['cy']
    zt = zp - 2.0                                                    # run height of the y leg (rises 2 mm in the last arc)
    pts = [(xs, yc, z1 - 1.0), (xs, yc, zt - R)]; n = 12
    for i in range(1, n + 1):                                        # arc 1, y-z plane: from +z to +y
        a = math.pi / 2 * i / n; pts.append((xs, yc + R * (1 - math.cos(a)), zt - R + R * math.sin(a)))
    y_end = yp - R; pts.append((xs, y_end, zt))
    for i in range(1, n + 1):                                        # arc 2, x-y plane: from +y to +x, rising zt -> zp
        a = math.pi / 2 * i / n; pts.append((xs + R * (1 - math.cos(a)), y_end + R * math.sin(a), zt + (zp - zt) * i / n))
    pts.append((xp, yp, zp))
    sol = []; L = 0.0
    for p, q in zip(pts[:-1], pts[1:]):
        v = cq.Vector(*q) - cq.Vector(*p); l = v.Length
        if l < 1e-6: continue
        L += l; sol.append(cq.Solid.makeCylinder(r, l, cq.Vector(*p), v)); sol.append(cq.Solid.makeSphere(r, cq.Vector(*q)))
    return cq.Compound.makeCompound(sol), L, R
def wall_table():
    c = CH; u0, u1 = c['usb_y']; k0, k1 = c['conn_y']; S = A.SCR
    return [('crown wall at S2 (2.5 + pad 1.5)', T + SW['pad_t'], 1.2), ('S2 panel max 10.0 minus wall (maker spec p2)', 10.0 - (T + SW['pad_t']), 0.0),
            ('S2 pad land round the hole (flat part)', (SW['pad_d'] - 2 * SW['pad_t'] - SW['hole']) / 2, 1.2),
            ('holder boss wall round the 2.8 pilot', (c['boss_w'] - SCR25['pilot']) / 2, 1.2), ('skin outside the holder pilot end (boss root + wall)', (XC - SCR25['L'] - 1.0) - X_OUT, 1.2),
            ('holder thread engagement in the boss / d (>= 1.5 d)', (XB - (XC - SCR25['L'])) / SCR25['d'], 1.5),
            ('CH base back plate', c['plate'], 1.2), ('CH base web between the channels (screw 1)', c['web'], 1.2), ('CH base end rib -Y', k0 - c['y'][0], 1.2), ('CH connector side rims', (k1 - k0 - CONN['mate'][0] - 1.0) / 2, 1.2), ('CH base outer rib +Y (screw 2)', c['y'][1] - u1, 1.2),
            ('CH web wall round the 3.4 clearance hole (screw 1)', min(c['scr'][0][0] - k1, u0 - c['scr'][0][0]) - SCR25['clear'] / 2, 1.2),
            ('CH rib wall round the 3.4 clearance hole (screw 2)', min(c['scr'][1][0] - u1, c['y'][1] - c['scr'][1][0]) - SCR25['clear'] / 2, 1.2),
            ('CH lips', c['lip'], 1.2), ('CH shoulders', c['shoulder'], 1.2), ('CH cap', c['cap'], 1.2),
            ('cup wall', A.CUP['wall'], 1.2), ('cup ledge', A.CUP['ledge'], 1.2), ('cup ear', A.CUP['ear_t'], 1.2), ('cup wall-boss wall round the pilot', (A.CUP['boss_w'] - S['pilot']) / 2, 1.2),
            ('tray ring radial', A.TRAY['r_out'] - A.TRAY['r_in'], 1.2), ('tray rim', A.TRAY['rim_r'] - A.TRAY['r_in'], 1.2), ('tray lug wall round the 3.4 hole', (A.TRAY['lug_d'] - S['clear']) / 2, 1.2),
            ('roof boss wall round the pilot', (A.BOSS['d'] - S['pilot']) / 2, 1.2), ('roof skin over the tray pilot', A.CZ1 - (A.BOSS['z0'] + 9.0), 1.2),
            ('grille web between slots', A.GRILLE['pitch'] - A.GRILLE['w'], 1.2), ('roof under the mic recess', T - A.MIC['recess'][1], 1.2),
            ('pilot M3 holder (must be 2.8)', SCR25['pilot'], 2.8), ('pilot M3 cup / tray (must be 2.8)', S['pilot'], 2.8)]

# ------------------------------------------------------------------ crown and parts
def vent_left(): return A.slot_field(+1, T + 0.5)          # +Y wall, y 149.0 .. 154.0: through the 2.5 wall (inner face 149.5)
def crown(look='A', base=None):
    c, n = A.crown_mod(look, base)
    return c.union(sw_pad()).union(ch_bosses()).cut(sw_hole()).cut(ch_pilots()).cut(vent_left())
def new_parts():
    N = A.new_parts()
    N.update(sw_parts()); N.update(usb_joint()); N.update(conn_joint())
    N['ch_base'] = ch_base(); N['ch_cap'] = ch_cap(); N['screws_ch'] = [_screw25((XC, y, z)) for y, z in CH['scr']]
    return N
PRINTS = ('cup', 'tray', 'ch_base', 'ch_cap')
CROWN_CARRIED = ('cup', 'driver', 'spk_gasket', 'screws_spk', 'tray', 'board', 'mic_gaskets', 'screws_mic', 'usb_plug', 'sw_head', 'sw_body', 'sw_nut',
                 'ch_base', 'ch_cap', 'screws_ch', 'usb_a_plug', 'mf_plug')
COLUMN_SIDE = ('usb_a_socket', 'mf_receptacle')      # rise with the crown until unplugged

if __name__ == '__main__':
    print('X_PAD', X_PAD, 'X_SOCK1', X_SOCK1, 'X_KO1', X_KO1, 'holder x', XB, XP, XR, XC, 'conn_y', CH['conn_y'])
    for k in ('ch_base', 'ch_cap'):
        s = globals()[k]().val(); b = s.BoundingBox()
        print(k, 'valid', s.isValid(), 'solids', len(s.Solids()), 'vol cm3', round(s.Volume() / 1e3, 2), 'bbox x %.1f %.1f y %.1f %.1f z %.1f %.1f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
