"""Crown audio + switch: paper estimates (no CAD). Thermal bound of the crown air, speaker box, SPL, USB current.
Every input carries its source: [S file p] = saved vendor document, [P] = project file, [E] = engineering estimate (declared), [U] = unsourced.
Run: python3 paper_calc.py > out/paper_calc.log"""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'electrical'))
import design_basis as DB
ROOM = DB.ROOM_MAX_C
print('design room', ROOM, 'C  (', DB.SOURCE, ')')

# ---------------------------------------------------------------- 1. speaker box (Visaton FRWS 5 4 ohm)
fs, Qts, Vas = 250.0, 1.24, 0.200          # [S visaton_frws5_4ohm_product_page.html a7a2e78c; fs also in visaton_FRWS5_2209_2210.pdf e92c4e0e p1]
Vb = 0.0689                                 # net cup volume, litres [P audio_prop/prop.py cup_net_volume(): gross 0.0937 - driver 0.0248]
a = Vas / Vb; fc = fs * math.sqrt(1 + a); Qtc = Qts * math.sqrt(1 + a)
peak_db = 20 * math.log10(Qtc * Qtc / math.sqrt(Qtc * Qtc - 0.25)); f_peak = fc / math.sqrt(1 - 1 / (2 * Qtc * Qtc))
hp = 700.0; att = -10 * math.log10(1 + (hp / f_peak) ** 4)     # 2nd-order Butterworth high-pass at 700 Hz (AUDIO.md limiter chain)
print(f'BOX  Vb {Vb:.3f} L (AUDIO.md rev 1.6 asked >= 0.15 L): fc {fc:.0f} Hz, Qtc {Qtc:.2f}, peak +{peak_db:.1f} dB at {f_peak:.0f} Hz; '
      f'700 Hz 2nd-order high-pass gives {att:.1f} dB there -> net {peak_db + att:+.1f} dB bump')
for V in (0.15,):
    a2 = Vas / V; print(f'     reference 0.15 L box: fc {fs * math.sqrt(1 + a2):.0f} Hz, Qtc {Qts * math.sqrt(1 + a2):.2f}')

# ---------------------------------------------------------------- 2. SPL at 1 m
sens = 84.0                                 # dB 1 W / 1 m [S visaton page / pdf p1]
for Pw, tag in ((1.5, 'long-term speech average (AUDIO.md limiter)'), (3.0, 'USB-limited sine-equivalent cap (section 3)'), (4.0, 'driver rated power')):
    on = sens + 10 * math.log10(Pw)
    print(f'SPL  {Pw:.1f} W {tag}: on-axis (robot right side) {on:.1f} dB at 1 m before grille; grille 0 to -1 dB [E]; '
          f'in FRONT of the robot (90 deg off axis) -2 to -6 dB in the 1-4 kHz band [E from the datasheet polar note: -6 dB at 4 kHz] -> {on - 7:.0f} to {on - 2:.0f} dB')
slots = 8 * (2.5 * (40 - 2.5) + math.pi * 1.25 ** 2); Sd = 1200.0
print(f'     grille open area {slots:.0f} mm2 = {100 * slots / Sd:.0f} % of the cone area Sd 12 cm2 [S visaton page]')

# ---------------------------------------------------------------- 3. USB current (board is USB powered)
P_xvf = 0.40                                # W typ, XVF3800 in USB mode [S xmos_XVF3800_Documentation_v3_2_0.pdf b3c6a716 p5 par 1.5]
P_rest = 0.30                               # W codec TLV320AIC3104 + LDOs + LEDs off [E, Seeed publishes no board current: UNVERIFIED]
eta = 0.80                                  # LM48511 efficiency at 1 W / 8 ohm [S ti_lm48511.pdf 067bb254 p6]; 4 ohm efficiency lower [U]
for Pout, tag in ((0.0, 'idle'), (1.5, 'speech average'), (3.0, 'proposed cap'), (5.4, 'amp max 4 ohm 1 % THD, PV1 7.8 V [S ti p6]')):
    Pin = P_xvf + P_rest + Pout / eta; print(f'USB  {tag:44s} out {Pout:.1f} W -> in {Pin:.2f} W = {Pin / 5.0:.2f} A at 5 V')
print('     USB 3 port limit 0.9 A: a sustained full-scale tone would ask 1.49 A -> the playback level must be capped at 3 W sine-equivalent (3.5 V rms into 4 ohm).')

# ---------------------------------------------------------------- 4. crown air, closed-crown bound (no credit for the open bottom, gaps or the grille)
A_side = (2 * (242.0 + 304.0) - (8 - 2 * math.pi) * (2 * 44.0 + 2 * 20.0) / 2) * 108.0 / 1e6     # outline 242 x 304, R44 rear / R20 front, 108 high
A_roof = 242.0 * 304.0 / 1e6 - 0.0036      # minus the two handle feet (40 x 60 each less ~1/4) [P col.py]
A = A_side + A_roof
k_petg, t = 0.20, 0.0025                    # W/mK [E typical PETG 0.19-0.21], wall 2.5 mm [P col.py T_CROWN]
loads = dict(led_ring=7.0,                  # W, 50 % cap [P electrical/carriage/README.md column-top camera block: 'LED ring up to about 7 W at the 50 % cap']
             cameras=2 * 0.22 * 5.0,        # W, 2 ELP at the vendor's 0.22 A [P same block]; they sit in the notch / bay shrouds, counted in full
             cam_regs=2 * 0.46,             # W, 2 x S9V11F5 loss bound [P same block]
             switch_led=12.0 * 0.02)        # W, ring LED, current not published: 20 mA assumed [U]
audio = dict(idle=P_xvf + P_rest, speech=P_xvf + P_rest + 1.5 / eta, cap=P_xvf + P_rest + 3.0 / eta)   # all input power ends as heat in the crown (amp loss + voice coil in the cup)
sig, eps = 5.67e-8, 0.90                    # PETG emissivity [E 0.85-0.95]
def U(hci, hco, rad):
    Tm = 273.15 + ROOM + 10; hr = 4 * sig * eps * Tm ** 3 if rad else 0.0
    return 1 / (1 / (hci + 0.6 * hr) + t / k_petg + 1 / (hco + hr))     # inside radiation exchange takes 0.6 of hr [E]
cases = (('nominal: free convection 3 in / 5 out W/m2K + radiation', U(3.0, 5.0, True)), ('conservative: 2 in / 3 out W/m2K, NO radiation', U(2.0, 3.0, False)))
print(f'THERM area sides {A_side:.3f} + roof {A_roof:.3f} = {A:.3f} m2; fixed loads {loads} = {sum(loads.values()):.2f} W')
lim = dict(XU316_commercial_ambient=70.0, visaton=70.0, apiele_switch=55.0, startech_r2acr_cable=50.0, startech_ext_cable=60.0, lm48511_ambient=85.0, jst_sm=85.0)
print('      limits C:', lim, ' [S xmos_XU316 p31 (grade fitted by Seeed UNVERIFIED), visaton page, APIELE spec p1, StarTech datasheets, TI p5, JST p1]')
for name, u in cases:
    for an, aw in audio.items():
        for with_led in (True, False):
            Q = aw + (sum(loads.values()) if with_led else loads['cameras'] + loads['cam_regs'] + loads['switch_led'])
            dT = Q / (u * A); Tair = ROOM + dT
            # board: 0.7 W spread over the 100 mm disc, both faces, h 5 conv + 5.5 rad nominal [E]
            dTb = (P_xvf + P_rest + (audio[an] - P_xvf - P_rest) * (1 - eta)) / (10.5 * 2 * math.pi * 0.05 ** 2)   # board electronics + amp loss; the voice-coil heat is in the cup
            bad = [k for k, v in lim.items() if Tair > v]
            print(f'      {name[:12]:12s} U {u:.2f} W/m2K  audio {an:6s} LED ring {"7 W" if with_led else "off"}: Q {Q:5.2f} W  crown air +{dT:4.1f} K = {Tair:5.1f} C; '
                  f'board mean about +{dTb:.0f} K over air = {Tair + dTb:5.1f} C; over limit: {bad if bad else "none"}')
print('      Audio alone adds (speech) %.1f K nominal / %.1f K conservative to the crown air.' % (audio['speech'] / (cases[0][1] * A), audio['speech'] / (cases[1][1] * A)))

# ---------------------------------------------------------------- 5. r3 rulings (main, 2026-12-04 16:09): left grille = THROUGH vent, LED ring stays 50 % (7 W), playback cap 1.7 W
# Vent = 8 slots 2.5 x 40 in the +Y wall, z 1290..1330 (same open area as the speaker grille). Two bounds for what it carries:
#   (a) vent alone, no intake credit: single-opening buoyancy exchange  V = Cd * A / 3 * sqrt(g * H * dT / T)   (H = slot height 0.040 m)  [textbook, E]
#   (b) intake from below fully available (crown open bottom / notch gaps, NOT measured [U]): stack flow V = Cd * A * sqrt(2 * g * h * dT / T), h = vent centre 1310 - crown bottom 1252 = 0.058 m
Cd, Av, g, rho, cp = 0.6, slots / 1e6, 9.81, 1.14, 1006.0
UA = cases[0][1] * A; Tk = 273.15 + ROOM + 10
def solve(Q, kv):
    lo, hi = 0.0, 200.0
    for _ in range(80):
        m = (lo + hi) / 2
        if UA * m + kv * m ** 1.5 > Q: hi = m
        else: lo = m
    return lo
k_a = rho * cp * Cd * Av / 3 * math.sqrt(g * 0.040 / Tk); k_b = rho * cp * Cd * Av * math.sqrt(2 * g * 0.058 / Tk)
audio3 = dict(idle=P_xvf + P_rest, speech_avg_0p8W=P_xvf + P_rest + 0.8 / eta, cap_1p7W=P_xvf + P_rest + 1.7 / eta)
print(f'R3   vent open area {slots:.0f} mm2; nominal wall UA {UA:.3f} W/K; LED ring 7 W (50 %); playback cap 1.7 W -> board input at the cap {audio3["cap_1p7W"]:.2f} W = {audio3["cap_1p7W"] / 5:.2f} A')
print(f'     SPL at the 1.7 W cap: on-axis {sens + 10 * math.log10(1.7):.1f} dB at 1 m; long-term average 0.8 W: {sens + 10 * math.log10(0.8):.1f} dB on-axis, {sens + 10 * math.log10(0.8) - 7:.0f} to {sens + 10 * math.log10(0.8) - 2:.0f} dB in front')
target = 48.0
for an, aw in audio3.items():
    Q = aw + sum(loads.values()); r = []
    for tag, kv in (('closed (r2)', 0.0), ('vent alone (a)', k_a), ('vent + free intake (b)', k_b)):
        dT = solve(Q, kv); r.append(f'{tag}: +{dT:.1f} K = {ROOM + dT:.1f} C (vent carries {kv * dT ** 1.5:.2f} W)')
    print(f'     nominal, audio {an:16s} Q {Q:5.2f} W: ' + '; '.join(r))
Qd = audio3['speech_avg_0p8W'] + sum(loads.values()); dTt = target - ROOM
need_k = (Qd - UA * dTt) / dTt ** 1.5
print(f'     to hold {target:.0f} C at the speech average the vent must carry {Qd - UA * dTt:.2f} W at +{dTt:.0f} K: open area needed {slots * need_k / k_b:.0f} mm2 with free intake (b), {slots * need_k / k_a:.0f} mm2 vent alone (a); built {slots:.0f} mm2')
print(f'     or, with the vent as built and free intake (b): LED ring <= {UA * dTt + k_b * dTt ** 1.5 - (Qd - loads["led_ring"]):.2f} W of 7 W; vent alone (a): <= {UA * dTt + k_a * dTt ** 1.5 - (Qd - loads["led_ring"]):.2f} W')

# ---------------------------------------------------------------- 6. r4 (USER 2026-12-04: "speaker plus 12-volt amplifier"): FRS 7 4 ohm + Adafruit 1752 MAX9744, 8 W playback cap in firmware
# Electrical figures [P electrical/review/CROWN_AMP_12V_CARRYTHROUGH_2026-12-04.md]: amp quiescent 0.66 W, efficiency 0.85 [E], speech average 2.0 W out, sustained 8 W tone;
# XVF3800 board on its USB <= 0.2 A x 5 V = 1.0 W bound (its own speaker amplifier is not used). All amplifier input power ends as heat in the crown (amp loss + voice coil in the cup).
q_amp, eta4, P_board = 0.66, 0.85, 1.0
audio4 = {'idle': (0.0, P_board + q_amp), 'speech avg 2.0 W out': (2.0, P_board + q_amp + 2.0 / eta4), 'sustained 8 W tone': (8.0, P_board + q_amp + 8.0 / eta4)}
fs7, Qts7, Vas7, sens7 = 220.0, 1.22, 0.3, 88.0          # [S visaton_FRS7_2011_2012.pdf 69efffeb]
for Vb7, tag in ((0.079, 'net min (driver as a full dia 62 cylinder)'), (0.122, 'net est (basket 45 % filled) [E]')):
    a7 = Vas7 / Vb7; fc7 = fs7 * math.sqrt(1 + a7); Q7 = Qts7 * math.sqrt(1 + a7); pk = 20 * math.log10(Q7 * Q7 / math.sqrt(Q7 * Q7 - 0.25)); fp = fc7 / math.sqrt(1 - 1 / (2 * Q7 * Q7))
    print(f'R4   FRS 7 box {Vb7:.3f} L {tag}: fc {fc7:.0f} Hz, Qtc {Q7:.2f}, peak +{pk:.1f} dB at {fp:.0f} Hz; 700 Hz high-pass gives {-10 * math.log10(1 + (hp / fp) ** 4):.1f} dB there')
for an, (Po, aw) in audio4.items():
    Q = aw + sum(loads.values()); r = []
    for tag, kv in (('closed', 0.0), ('vent alone (a)', k_a), ('vent + free intake (b)', k_b)):
        dT = solve(Q, kv); r.append(f'{tag}: +{dT:.1f} K = {ROOM + dT:.1f} C')
    spl = f'; on-axis {sens7 + 10 * math.log10(Po):.1f} dB at 1 m' if Po else ''
    print(f'R4   nominal, audio {an:22s} amp input {aw - P_board:5.2f} W = {(aw - P_board) / 12.0:.2f} A at 12 V, amp board loss {q_amp + Po * (1 / eta4 - 1):.2f} W, crown Q {Q:5.2f} W: ' + '; '.join(r) + spl)
print(f'R4   RESIDUAL (main ruling: not a blocker): at a {ROOM:.0f} C room with the LED ring at 7 W the crown air estimate is about {ROOM + solve(audio4["speech avg 2.0 W out"][1] + sum(loads.values()), k_a):.0f} C '
      f'(vent alone) while talking, against the 48 C target and the 50 C USB cable rating; ring off it is {ROOM + solve(audio4["speech avg 2.0 W out"][1] + sum(loads.values()) - loads["led_ring"], k_a):.0f} C.')
