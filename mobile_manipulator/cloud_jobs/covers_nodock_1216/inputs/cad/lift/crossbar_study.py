"""Crossbar strength study (user 2026-11-26: "unconvinced this crossbar structure is strong enough ... just make the crossbar thicker").
Analysis only: nothing in the CAD changes. python crossbar_study.py -> CROSSBAR_STUDY.md + renders/crossbar_options.png
Sources for the section / price / rating data: 8020.net product pages, McMaster-Carr, Bosch Rexroth and item T-nut sheets, SendCutSend tapping pages
(read 2026-11-26 by a research agent; URLs in the markdown). Everything marked EST is my estimate."""
import math
import os

import params_lift as P

L = []
def w(s=''): L.append(s)

REACH = 767.6                       # mm, J1 -> grip (arm rev 7)
A_ARM = P.J1_Y - P.SEAT_ROWS_Y[-1]   # 59.3 mm: J1 axis outboard of the last seat screw row (conservative: the whole arm load enters the bar at J1)
OVERHANG = P.CROSSBAR_L / 2 - (P.SEAT_TAN_Y + P.SEAT['in0'] + P.SEAT['w'])
J2_ABOVE = P.SHOULDER_ABOVE_BAR
YAW_CAP = 120.0                     # N.m: J1 RS04 peak (the joint back-drives above it)

CASES = [  # name, Fz N, tilt N.m (applied once about X = bar bending, once about Y = bar torsion), yaw N.m, extra moment about X N.m
    ('static, 4 kg per arm', 139.6, 55.2, 0.0, 0.0),
    ('e-stop (1.4 x static)', 1.4 * 139.6, 1.4 * 55.2, 0.0, 0.0),
    ('300 N sideways shove at the hand + static', 139.6, 55.2, min(300.0 * REACH / 1e3, YAW_CAP), 300.0 * J2_ABOVE / 1e3),
    ('3 g crash', 418.9, 165.7, YAW_CAP, 0.0),
]

def rect_J(b, t):
    """torsion constant and max-shear factor of a solid rectangle b x t (b >= t)"""
    r = b / t; beta = 1 / 3 - 0.21 / r * (1 - 1 / (12 * r ** 4)); alpha = 1 / (3 + 1.8 / r)
    return beta * b * t ** 3, alpha * b * t ** 2

def tube(bo, ho, t):
    Iv = (bo * ho ** 3 - (bo - 2 * t) * (ho - 2 * t) ** 3) / 12; Ih = (ho * bo ** 3 - (ho - 2 * t) * (bo - 2 * t) ** 3) / 12
    Ae = (bo - t) * (ho - t); J = 4 * Ae ** 2 * t / (2 * ((bo - t) + (ho - t))); A = bo * ho - (bo - 2 * t) * (ho - 2 * t)
    return Iv, Ih, J, 2 * Ae * t, A

Jd, Wd = rect_J(80.0, 19.05)
Ive, Ihe, Je, Wte, Ae_ = tube(76.2, 38.1, 3.05)
OPT = {
    'a': dict(name='(a) AS IS: 80/20 40-4080-Lite, flat (80 x 40)', Iv=18.7791e4, cv=20.0, Ifa=71.8926e4, cfa=40.0, J=1.0e5, Wt=2 * 860.0 * 2.5, E=68.9e3, G=26.0e3, fy=172.0, kgm=3.38,
              h=40.0, cost='$47 cut to length (8020.net, read)', lead='2-5 working days + carrier (8020.net shipping page)', Jsrc='EST: not published; closed-cell estimate 0.5e5..1.5e5',
              joint='slot-8 T-nuts, M6 (arm) / M6 (seat)', thread='slot'),
    'b': dict(name='(b) 80/20 40-4080 standard weight, flat', Iv=25.2917e4, cv=20.0, Ifa=97.6617e4, cfa=40.0, J=1.3e5, Wt=2 * 860.0 * 3.2, E=68.9e3, G=26.0e3, fy=172.0, kgm=4.14,
              h=40.0, cost='$54', lead='as (a)', Jsrc='EST (walls ~30 % thicker than Lite)', joint='same slots and T-nuts as (a)', thread='slot'),
    'c': dict(name='(c) 80/20 40-8080 (80 x 80)', Iv=171.6341e4, cv=40.0, Ifa=171.6341e4, cfa=40.0, J=5.0e5, Wt=2 * 3080.0 * 3.0, E=68.9e3, G=26.0e3, fy=172.0, kgm=6.36,
              h=80.0, cost='$79', lead='as (a)', Jsrc='EST', joint='same slots and T-nuts as (a); bar 40 mm taller', thread='slot'),
    'd': dict(name='(d) solid 6061-T6 plate bar 606 x 80 x 19.05 (.750"), SendCutSend cut + vendor-tapped M8', Iv=80.0 * 19.05 ** 3 / 12, cv=19.05 / 2, Ifa=19.05 * 80.0 ** 3 / 12, cfa=40.0, J=Jd, Wt=Wd,
              E=68.9e3, G=26.0e3, fy=240.0, kgm=80.0 * 19.05 * 2.70e-3, h=19.05, cost='EST $90-130 at qty 1 (no public SCS price for this size; McMaster 3/4 x 3 x 24 in bar alone is $73.46)',
              lead='SendCutSend 2-4 days + 1-2 days tapping (base lead from memory; tapping adder read)', Jsrc='formula (solid rectangle)', joint='M8 screws into tapped holes, 19 mm = 2.4 D of thread', thread='tap'),
    'e': dict(name='(e) steel rectangular tube 3 x 1.5 x 0.120 in (A513), through bolts + nuts', Iv=Ive, cv=19.05, Ifa=Ihe, cfa=38.1, J=Je, Wt=Wte, E=200.0e3, G=79.0e3, fy=220.0, kgm=Ae_ * 7.85e-3,
              h=38.1, cost='$52 for 3 ft (McMaster 6527K409, no 2 ft length) + sleeves', lead='McMaster stock (next-day typical, not confirmed)', Jsrc='formula (closed thin wall)',
              joint='M8 through both walls + nut, crush sleeves needed', thread='through'),
}

def bar_case(o, Fz, Mt, Mz, Mx_extra):
    """stresses at the seat edge and what the bar alone adds at the grip, for the tilt about X (bending) and about Y (torsion)"""
    Mv = Fz * A_ARM + (Mt + Mx_extra) * 1e3            # N.mm about X, tilt taken about X
    Mv0 = Fz * A_ARM + Mx_extra * 1e3                  # tilt taken about Y instead
    T = Mt * 1e3
    s_bend = Mv * o['cv'] / o['Iv'] + Mz * 1e3 * o['cfa'] / o['Ifa']
    tau = T / o['Wt']; s_tor = math.sqrt((Mv0 * o['cv'] / o['Iv'] + Mz * 1e3 * o['cfa'] / o['Ifa']) ** 2 + 3 * tau ** 2)
    d_bend = Mv * A_ARM / (o['E'] * o['Iv']) * REACH   # arm pointing sideways: grip drops
    d_tor = T * A_ARM / (o['G'] * o['J']) * REACH      # arm pointing forward: grip drops
    d_yaw = Mz * 1e3 * A_ARM / (o['E'] * o['Ifa']) * REACH
    return dict(s=max(s_bend, s_tor), s_bend=s_bend, s_tor=s_tor, tau=tau, d_bend=d_bend, d_tor=d_tor, d_yaw=d_yaw)

# ---- joints
LIP = dict(rex=4000.0, item=5000.0)   # N permissible tensile load of a slot-8 T-nut joint: Bosch Rexroth slot 8 (4000 N), item T-slot nut 8 St M8 (5000 N). NOT 80/20 figures
PRE6, PRE8, MU = 5000.0, 12000.0, 0.15
M8_PROOF = 36.6 * 580.0               # N, M8 class 8.8 proof load
STRIP_6061 = math.pi * 7.19 * 19.05 * 0.6 * 0.577 * 240.0   # N, M8 internal thread in 19 mm of 6061-T6 (60 % of the pitch cylinder, shear yield)

def joints(Fz, Mt, Mz):
    """arm bracket (rev 7: top-slot screws at x 0 and +40 from J1, front-slot screws on the front face 60 ahead of J1) and seat (4 x M6, rows 40 apart in x)."""
    t_rear_60 = Mt * 1e3 / 60.0 + Fz / 5          # pitch about Y: the single rear top screw against the front leg, 60 mm lever
    t_rear_40 = Mt * 1e3 / 40.0 + Fz / 5          # same if the front leg does not bear and the x +40 screws are the pivot
    t_roll = Mt * 1e3 / 123.0 + Fz / 5            # tilt about X: outboard screw (y +55) against the inboard pair (y -68 / -55)
    r = [68.0, 68.0, 68.0, 78.0, 75.0]            # screw radii about J1 for yaw
    f_yaw = Mz * 1e3 / sum(r)
    t_seat = (Mt * 1e3 + Fz * 20.0) / 40.0 / 2    # per seat M6: arm tilt + Fz x 20 mm (J1 behind the bar centre) over the 40 mm between the bottom slots, 2 screws per row
    return dict(t_rear_60=t_rear_60, t_rear_40=t_rear_40, t_roll=t_roll, f_yaw=f_yaw, t_seat=t_seat)

w('# Crossbar strength study, lift rev 5 (analysis only: no geometry was changed)')
w()
w('User (2026-11-26): "unconvinced this crossbar structure is strong enough"; idea: "just make the crossbar thicker ... much more reliable to thread into". Generated by `crossbar_study.py`.')
w()
w('## 1. What is there now')
w()
w(f'- Bar: 80/20 40-4080-Lite laid flat (80 along x, 40 tall), {P.CROSSBAR_L:.0f} long, 6063-T6 (yield 172 MPa, E 68.9 GPa: 8020.net), Ix 71.89 / Iy 18.78 cm4, 3.38 kg/m.')
w(f'- Seats: at |y| {P.SEAT_TAN_Y + P.SEAT["in0"]:.0f}..{P.SEAT_TAN_Y + P.SEAT["in0"] + P.SEAT["w"]:.0f}; 4 x M6 per side up into T-nuts in the two BOTTOM slots (rows |y| {P.SEAT_ROWS_Y[0]:.1f} / {P.SEAT_ROWS_Y[-1]:.1f}, slots 40 apart).')
w(f'- Arm rev 7 J1 bracket (cad/arm/LIFT_INTERFACE.md): J1 at |y| {P.J1_Y:.0f}; 3 x M6 down into the TOP slots at |y| 170, 183 and 293; 2 x M6 through the front leg into the FRONT slot at |y| 188 and 283.')
w(f'- So the bracket\'s inboard screws sit directly over the seat, and the bar only overhangs the seat by {OVERHANG:.0f} mm. For the bar itself the study puts the whole arm load at J1, {A_ARM:.1f} mm outboard of the last seat screw row (conservative).')
w()
w('## 2. Present design: the bar itself')
w()
o = OPT['a']
w('| Case (per arm) | Fz N, tilt N.m, yaw N.m | bar stress at the seat edge MPa (tilt as bending / as torsion) | margin on 172 MPa | bar adds at the grip: tilt as bending / as torsion / yaw (mm) |')
w('|---|---|---|---|---|')
for nm, Fz, Mt, Mz, Mxe in CASES:
    r = bar_case(o, Fz, Mt, Mz, Mxe)
    w(f'| {nm} | {Fz:.0f}, {Mt:.0f}, {Mz:.0f} | {r["s_bend"]:.0f} / {r["s_tor"]:.0f} | **{o["fy"]/r["s"]:.1f}** | {r["d_bend"]:.2f} / {r["d_tor"]:.2f} / {r["d_yaw"]:.2f} |')
w()
w(f'- **The bar is not the weak part.** Lowest margin {min(o["fy"]/bar_case(o, *c[1:])["s"] for c in CASES):.1f} on yield at the 3 g crash; in the static case it adds 0.2 mm at the grip in bending and up to about 1 mm in torsion (on the estimated torsion constant, with the whole load put at J1; the bracket\'s inboard screws sit over the seat, so the real figure is lower).')
w(f'- Unsourced inputs here: the torsion constant (80/20 does not publish one; 1.0e5 mm4 used, plausible range 0.5e5..1.5e5, so the "as torsion" grip figure could be double) and the wall thickness used for the torsional shear stress (2.5 mm).')
w()
w('## 3. Present design: slot lips and T-nuts (this is where the doubt is justified)')
w()
w('**No strength figure for the 40-series slot is published by 80/20** (no pull-out, slip or torque value on 8020.net; lip thickness and cavity depth are only in a flipbook catalogue / CAD behind a login). The only published slot-8 figures found are from other makers, used here as proxies:')
w('- Bosch Rexroth, T-bolt / flange nut in slot 8: **4000 N** permissible tensile load (docs.rs-online.com/73e8/A700000009543123.pdf); tightening torque M6 in slot 8: 10 N.m.')
w('- item, T-slot nut 8 St M8: **5000 N** permissible, 25 N.m (aluflex.com reseller page).')
w('- IPS (40-series clone), pull test of a heavy 40 x 40 with M8: 25.4 kN, the profile failed first; "safe load" with a T-nut on a Light profile 181 kg (1.8 kN), Standard 254 kg, Heavy 510 kg (load direction not stated).')
w('- Slip (friction) load per T-nut: no vendor publishes one; mu 0.15 at 5 kN preload is assumed.')
w()
w('| Case | arm bracket: rear top-slot screw, tension N (front leg bearing, 60 mm lever / not bearing, 40 mm) | x on 4000 N / 5000 N | arm tilt sideways: outboard screw N | yaw: shear per screw N (x on 750 N friction) | seat: tension per M6 N | x on 4000 / 5000 |')
w('|---|---|---|---|---|---|---|')
for nm, Fz, Mt, Mz, Mxe in CASES:
    j = joints(Fz, Mt + Mxe, Mz)
    w('| {} | {:.0f} / {:.0f} | **{:.1f} / {:.1f}** ({:.1f} / {:.1f} without the leg) | {:.0f} | {:.0f} ({}) | {:.0f} | {:.1f} / {:.1f} |'.format(
          nm, j['t_rear_60'], j['t_rear_40'], LIP['rex'] / j['t_rear_60'], LIP['item'] / j['t_rear_60'], LIP['rex'] / j['t_rear_40'], LIP['item'] / j['t_rear_40'], j['t_roll'], j['f_yaw'],
          '-' if j['f_yaw'] < 1 else '{:.1f}'.format(MU * PRE6 / j['f_yaw']), j['t_seat'], LIP['rex'] / j['t_seat'], LIP['item'] / j['t_seat']))
w()
jc = joints(418.9, 165.7, YAW_CAP); js = joints(139.6, 55.2, 0.0)
w(f'- **Static: {LIP["rex"]/js["t_rear_60"]:.1f} x or better everywhere.** **3 g crash: the arm bracket\'s single rear top-slot screw sees {jc["t_rear_60"]:.0f} N, i.e. {LIP["rex"]/jc["t_rear_60"]:.1f}-{LIP["item"]/jc["t_rear_60"]:.1f} x on other makers\' PERMISSIBLE slot loads, and only {LIP["rex"]/jc["t_rear_40"]:.1f}-{LIP["item"]/jc["t_rear_40"]:.1f} x if the front leg does not share.** Those ratings already contain a safety factor, so nothing is predicted to break, but the claim rests on proxy data for a clone-able profile. The seats ({jc["t_seat"]:.0f} N per M6 at the crash) are {LIP["rex"]/jc["t_seat"]:.1f}-{LIP["item"]/jc["t_seat"]:.1f} x.')
w('- So the user\'s instinct is right about WHERE the weakness is: not the beam, the thread it screws into. A thicker extrusion (b, c) has the same slots and does not fix that.')
w()
w('## 4. Options, same load cases')
w()
w('| Option | kg (606 mm) | vertical bending I mm4 (EI vs a) | torsion GJ vs a | crash stress MPa (margin on yield) | bar adds at the grip, static: bending / torsion mm | how the arms and seats screw on | crash margin of the worst arm-bracket screw | cost | lead time (need: in hand Dec 12) |')
w('|---|---|---|---|---|---|---|---|---|---|')
EIa, GJa = OPT['a']['E'] * OPT['a']['Iv'], OPT['a']['G'] * OPT['a']['J']
ROWS = {}
for k, o in OPT.items():
    rc = bar_case(o, *CASES[3][1:]); rs = bar_case(o, *CASES[0][1:])
    if o['thread'] == 'slot':
        jm = '{:.1f}-{:.1f} x on proxy slot ratings (same slots as today)'.format(LIP['rex'] / jc['t_rear_60'], LIP['item'] / jc['t_rear_60'])
    elif o['thread'] == 'tap':
        t = 165.7e3 / 40.0 / 2 + 418.9 / 5             # two M8 per row, rows 40 apart (front leg replaced by a second rear screw)
        jm = '{:.0f} x on M8 8.8 proof ({:.0f} N per screw; thread strip in 19 mm 6061: {:.0f} kN)'.format(M8_PROOF / t, t, STRIP_6061 / 1e3)
    else:
        t = 165.7e3 / 40.0 / 2 + 418.9 / 5
        jm = '{:.0f} x on M8 8.8 proof (through bolts)'.format(M8_PROOF / t)
    ROWS[k] = (rc, rs)
    w(f'| {o["name"]} | {o["kgm"]*P.CROSSBAR_L/1e3:.2f} | {o["Iv"]:.3g} ({o["E"]*o["Iv"]/EIa:.2f} x) | {o["G"]*o["J"]/GJa:.1f} x ({o["Jsrc"]}) | {rc["s"]:.0f} ({o["fy"]/rc["s"]:.1f}) | {rs["d_bend"]:.2f} / {rs["d_tor"]:.2f} | {o["joint"]} | {jm} | {o["cost"]} | {o["lead"]} |')
w()
w('Notes on the options:')
w('- **(b)** drops in with no other change (+0.46 kg). 30 % more beam stiffness, same slot lips: it does not address the joint.')
w('- **(c)** 8080 is 9 x stiffer in vertical bending but the bar is not where the deflection or the risk is; +1.8 kg on the carriage, the bar is 40 mm taller (J2 moves up 40 or the seats move down), the arm\'s front leg changes. The 4080 is already laid with its 80 face up. Turned on edge (40 wide on top) it has ONE top slot, and the arm bracket needs two.')
w('- **(d)** solid plate bar: the beam is 4 x softer than the extrusion in vertical bending (19 mm deep instead of 40) but the arm only overhangs the seat by 59 mm, so that costs about {:.1f} mm at the grip in the static sideways case and the crash stress margin is still {:.1f}. In torsion it is as stiff as the (estimated) extrusion, with a formula instead of a guess. Every screw goes into 19 mm of vendor-cut thread: M8, 2.4 D, stronger than the screw. SendCutSend taps 6061 up to .750" (FAQ, read); cut + tap fits the Dec 12 date.'.format(ROWS['d'][1]['d_bend'], OPT['d']['fy'] / ROWS['d'][0]['s']))
w('- **(e)** steel tube is the stiffest per dollar, but the 14 holes have to be drilled by hand through two walls and every bolt needs a crush sleeve; SendCutSend does not process tube. +1.1 kg.')
w('- A36 / 1018 flat bar 1/2 x 3 in (McMaster 8910K702, $51.88): EI in vertical bending {:.2f} x of (a), 3.6 kg; worse than (d) on every count.'.format(200e3 * 76.2 * 12.7 ** 3 / 12 / EIa))
w()
w('## 5. Ranking and recommendation')
w()
w('| Rank | Option | why |')
w('|---|---|---|')
w('| 1 | **(d) solid 6061 .750" plate bar, vendor-tapped M8** | removes every unsourced input (slot lip, T-nut, torsion constant); thread stronger than the screw; fewer parts (no T-nuts: 18 fewer loose nuts); one vendor, about a week; +0.4 kg; costs some beam stiffness that the 59 mm overhang does not need |')
w('| 2 | (a) as is, with two cheap changes | passes on proxy data (static 4 x, crash 1.4-1.8 x on permissible loads). Make it robust without changing the bar: 80/20 M8 roll-in T-nuts (40-3915) instead of M6 in the arm and seat joints, and a second screw in the arm bracket\'s rear top slot (halves the governing tension) |')
w('| 3 | (b) standard 40-4080 | only if more beam stiffness is wanted; joints unchanged |')
w('| 4 | (e) steel tube + through bolts | strong and cheap, but hand-drilled holes and sleeves; heavier |')
w('| 5 | (c) 40-8080 | heaviest, changes the arm height, fixes nothing that is weak |')
w()
w('**Recommendation: (d).** It is what the user proposed, it is the only option whose joint strength can be calculated from sourced numbers, and it is simpler to assemble. If the T-slots are worth keeping for adjustability during the first build, option 2 (as is + M8 nuts + a second rear screw) is the fallback and needs no new part.')
w()
w('### What would change for (d) (nothing has been changed yet: the arm owns the J1 bracket)')
w()
w('- **Bar:** one SendCutSend part, 6061-T6 .750", 606 x 80, all holes vendor-tapped M8 through (19 mm). Per side: 4 for the seat (same positions as today\'s T-nut screws: x 299 / 339, |y| {:.1f} / {:.1f}) and 5 for the arm bracket; 2 x M4-class holes are not tappable in .750 stock, so the harness connector bracket clamps round the bar or uses one of the M8s. Check the SCS quote tool for M8 in .750 6061 and for the tapped-part size limit before ordering.'.format(*P.SEAT_ROWS_Y))
w('- **Seat (lift):** the bar is 19.05 tall instead of 40, so with J2 kept where it is the gusset tabs rise by 20.95 mm (one parameter, `BAR_H`; the gusset top edge and the tab bend move up, the gusset gets 21 mm deeper under the seat). 4 x M8x30 per side from below through the steel seat plate (d9) and the tab (d9) into the bar replace the 4 x M6 + T-nuts. The steel seat plate and its two M8 stay. No T-nuts left in the carriage.')
w('- **Arm J1 bracket (arm agent):** the 3 top screws become M8 into tapped holes at the same (x, y); the front leg and its 2 front-slot screws go (a plate has no front slot) and are replaced by 2 more top screws, one of them a second screw in the rear row. Crash tension per screw then {:.0f} N against {:.0f} N proof. The bracket becomes a flat plate with spacers: simpler than today. The bar top is 80 wide as now, so the J1 position and the plate outline do not change.'.format(165.7e3 / 40 / 2 + 418.9 / 5, M8_PROOF))
w('- **Costs:** about +0.4 kg moving mass; about +$50-80 over the extrusion (estimate, no public price); the bar loses slot adjustability (hole positions are fixed at order time).')
w()
w('## 6. Sources and what is unsourced')
w()
w('- Read on the vendor page: 80/20 section properties, material, price, lead time (8020.net/40-4080.html, /40-4080-lite.html, /40-8080.html, /shipping-information); 80/20 T-nut part numbers 40-3914 (M6) / 40-3915 (M8); Rexroth slot-8 4000 N and torques; item 5000 N (reseller page); IPS pull test; McMaster prices; SendCutSend tapping range (6061 to .750", mild steel to .500", +1-2 days).')
w('- **Unsourced / estimated:** 80/20 slot lip thickness, cavity size, pull-out and slip strength, tightening torque (not published); torsion constants of all three extrusions; T-nut friction 0.15 at 5 kN; SendCutSend price and base lead time for the plate bar; McMaster stock status. Amazon listings were not opened (bot block).')
w()
w('Renders: `renders/crossbar_options.png` (sections to scale with the key numbers), `renders/crossbar_plate_concept.png` (option d on the present carriage).')
open(os.path.join(P.HERE, 'CROSSBAR_STUDY.md'), 'w').write('\n'.join(L) + '\n')


def picture():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    fig, ax = plt.subplots(1, 5, figsize=(17, 4.6))
    def tslot(a, W, H):
        a.add_patch(Rectangle((-W / 2, -H / 2), W, H, fc='#cfd6e6', ec='k'))
        nx, ny = int(W // 40), int(H // 40)
        for i in range(nx):
            cx = -W / 2 + 20 + 40 * i
            for sg in (1, -1):
                a.add_patch(Rectangle((cx - 4, sg * H / 2 - (4.5 if sg > 0 else 0)), 8, 4.5, fc='w', ec='k', lw=0.5)); a.add_patch(Rectangle((cx - 10, sg * (H / 2 - 4.5) - (7.75 if sg > 0 else 0)), 20, 7.75, fc='w', ec='k', lw=0.5))
            for j in range(ny):
                a.add_patch(Circle((cx, -H / 2 + 20 + 40 * j), 3.4, fc='w', ec='k', lw=0.5))
        for j in range(ny):
            cy = -H / 2 + 20 + 40 * j
            for sg in (1, -1):
                a.add_patch(Rectangle((sg * W / 2 - (4.5 if sg > 0 else 0), cy - 4), 4.5, 8, fc='w', ec='k', lw=0.5)); a.add_patch(Rectangle((sg * (W / 2 - 4.5) - (7.75 if sg > 0 else 0), cy - 10), 7.75, 20, fc='w', ec='k', lw=0.5))
    for a, k in zip(ax, 'abcde'):
        o = OPT[k]
        if k in 'ab': tslot(a, 80, 40)
        elif k == 'c': tslot(a, 80, 80)
        elif k == 'd':
            a.add_patch(Rectangle((-40, -9.5), 80, 19.05, fc='#b9c3d9', ec='k'))
            for x in (-20, 20): a.add_patch(Rectangle((x - 4, -9.5), 8, 19.05, fc='#e8a23a', ec='k', lw=0.5))
            a.text(0, -22, 'M8 tapped through, 19 mm', ha='center', fontsize=8, color='#a0600a')
        else:
            a.add_patch(Rectangle((-38.1, -19.05), 76.2, 38.1, fc='#8a8f99', ec='k')); a.add_patch(Rectangle((-35.05, -16), 70.1, 32, fc='w', ec='k'))
            for x in (-20, 20): a.add_patch(Rectangle((x - 4, -30), 8, 60, fc='#e8a23a', ec='k', lw=0.5))
            a.text(0, -40, 'M8 through + nut + sleeve', ha='center', fontsize=8, color='#a0600a')
        rc = bar_case(o, *CASES[3][1:])
        a.set_title(o['name'].split(',')[0][:44], fontsize=9)
        a.text(0, 58, f'{o["kgm"]*P.CROSSBAR_L/1e3:.2f} kg   EI x{o["E"]*o["Iv"]/EIa:.2f}   GJ x{o["G"]*o["J"]/GJa:.1f}\ncrash stress margin {o["fy"]/rc["s"]:.1f}', ha='center', fontsize=8)
        a.set_xlim(-60, 60); a.set_ylim(-50, 75); a.set_aspect('equal'); a.axis('off')
    fig.suptitle('Crossbar options, sections to scale (x forward, z up). Joint margin at the 3 g crash: slots 1.4-1.8 x on proxy ratings (a, b, c); tapped M8 / through M8 > 9 x (d, e)', fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(P.HERE, 'renders', 'crossbar_options.png'), dpi=110)


if __name__ == '__main__':
    picture()
    print('\n'.join(L))
