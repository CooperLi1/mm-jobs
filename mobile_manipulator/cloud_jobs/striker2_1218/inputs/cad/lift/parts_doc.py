"""PARTS.md generator for the lift, rev 5. python parts_doc.py  (reads the assembly at mid height and out/checks.json)."""
import collections
import json
import os

import params_lift as P
import assembly as A

chk = json.load(open(os.path.join(P.HERE, 'out', 'checks.json')))
parts = A.build(P.Z_MIN + P.STROKE / 2, chain_links=False)
L = []
def w(s=""): L.append(s)

BUY = {   # name prefix -> (description, source, note)
    'upright_4080': ('T-slot extrusion 40 x 80, slot 8: **80/20 40-4080-Lite**, 3.38 kg/m, cut to %.0f mm, no end machining' % P.COL_L,
                     '80/20 cut to length: https://8020.net/40-4080-lite.html (40-4080: $0.0821/mm + $3.79 per cut). Amazon stock, unverified equivalent: "4080 T-slot European standard 1220 mm, 2 pack" B0CV3ZNNGF (cut one end; cut end goes up); **VENDOR (2026-12-02 audit): Amazon 80/20 storefront, 40-4080-LITE fixed lengths, we cut: black 1220 B01LXIZXDL (x 2, cut to 1155; check). B001F0F1N0 (named here before) is STANDARD 40-4080, NOT Lite: do not order it.** DigiKey (80/20 LLC) is the fallback if it lists 40-4080-LITE',
                     'NOT Misumi HFS8-4080 (10 mm slot). End taps are not used; they can be ordered (two-hole M8 x 1.25, 31.75 deep, $7.17 per end) if the enclosure wants them'),
    'crossbar_4080': ('same profile, cut to %.0f mm, plain ends' % P.CROSSBAR_L, 'Amazon 80/20 storefront, 40-4080-LITE clear 610 B001F0G6V6 (if cut to 606/608) or clear 915 B00CIX5U16 (if cut to 636); we cut (check). **OPEN (lift owner): crossbar length conflict 606 (ARM_INTERFACE / CROSSBAR_STUDY) vs 636 (this list) vs CROSSBAR_L 608 (params); close it before ordering. Clear 610 vs black 1220 uprights: pick one finish.**', ''),
    'rail_hgr15': ('HGR20 rail 1000 mm (in the ANWOK kit: 2 x HGR20-1000 + 4 x HGH20CA + SFU1605-1000 + BK12/BF12 + DSG16H + coupler)', 'Amazon B09DY2RWQ1 (ANWOK, $108.02)', 'rev 5.2 kit; part names in the model kept from rev 5 (rail_hgr15 / block_hgh15ca = HGR20 / HGH20CA geometry)'),
    'block_hgh15ca': ('HGH20CA block (in the kit)', 'in B09DY2RWQ1', 'clone of HIWIN HG20: check H 30, B 32 x C 36, M5 x 6'),
    'ballscrew_sfu1610': ('SFU1605 ball screw 1000 mm (lead 5) with BK12 / BF12 / DSG16H (in the kit)', 'in B09DY2RWQ1', 'measure the root dia (critical speed at 2100 rpm)'),
    'ballnut_sfu1610': ('SFU1605 ball nut (in the kit)', 'kit', 'LN 50'), 'nut_housing_16h': ('DSG16H nut housing (in the kit)', 'kit', ''),
    'bk12': ('BK12 fixed support (in the kit)', 'kit', ''), 'bf12': ('BF12 floating support (in the kit)', 'kit', ''),
    'coupler': ('jaw coupler 10 x 14 (keyed 14 bore), D30 L35 class', 'Amazon / StepperOnline jaw coupler 10-14 (UNVERIFIED listing); the kit coupler does not fit the d14 keyed servo shaft', 'rev 5.2'),
    'motor_nema24': ('StepperOnline DSY-RS400L2B2-M17S 48 V 400 W servo with 24 V brake + drive', 'https://www.omc-stepperonline.com ($170.19 with drive)', '60 flange, 4 x d5.5 on PCD 70, pilot d50, shaft d14 x 30 keyed; drive in the base electronics bay; flange thickness / connectors UNVERIFIED (drawing access denied)'),
    'drag_chain': ('uxcell drag chain R55 25 x 25 mm, open type, 1 m, with end connectors: %d links used' % P.CHAIN_LINKS, 'Amazon B07MCJCTWQ', ''),
    'limit_switch': ('Omron V-156-1C25 hinge-roller-lever switch', 'DigiKey https://www.digikey.com/en/products/detail/omron-electronics-inc-emc-div/V-156-1C25/5237043 (~$5.6)', 'no Amazon listing confirmed; #187 quick-connect tabs'),
    'tof400c': ('TOF400C VL53L1X 4 m ToF module', 'Amazon B0CLDKMGZR (Teyleten, 3 pcs) or B09LCHPTNM', 'no dimension drawing: measure outline / holes, reprint the boom'),
    'usb_carrier': ('USB carrier PCB 15.6 x 18 x 1.6, 2 layers (electrical designs it: receptacle C456015 footprint + 4 wire pads on the bar side)', 'JLCPCB (electrical)', 'rev 5.2u; sits in the bar_conn_bracket pocket, trapped by the bar rear face'),
    'usb_rcpt': ('USB-A female receptacle, vertical 180 deg through-hole, 13.7 high, soldered shell legs: SHOU HAN AF 180 ZJB13.7', 'LCSC C456015 ($0.0389, min 10)', 'rev 5.2u; mating face (x %.1f) 7.3 proud of the bracket rear face' % (P.BAR_X0 - P.USB_PCB['t'] - P.USB_RCPT['l'])),
    'camera_top': ('ELP-USBFHD01M-L28 USB board camera, 38 x 38, M2 holes on 34 x 34 and 28 x 28, M12 2.8 mm lens', 'electrical/CAMERAS.md (ELP)', 'header on the back near one edge: the bracket\'s open side'),
    'camera_rear': ('ELP-USBFHD01M-L28 (same 2.8 mm M12 lens as the front, rev 5.2v)', 'electrical/CAMERAS.md', 'USB leads of both top cameras run down the column (static) to the base'),
    'camera_stereo': ('Waveshare AR0144 2MP Stereo USB Camera (global shutter), 66 x 30, baseline 52, 65 x 43 deg', 'Amazon (Waveshare, $82.99); drawing electrical/ref_images/waveshare_ar0144_stereo_drawing.jpg', 'USB-C on the back: right-angle plug, short lead to the carriage relay board; 3 x M3 x 15 M-F standoffs + 3 x M3x6'),
    'relay_board': ('carriage camera-relay board (electrical, ~80 x 60 x 20, 3 USB in, Ethernet + 12 V via the chain)', 'electrical session', 'envelope; inside the sleeve keel on the -Y gusset inner face (x 170..250, dz -60..-120); 4 x M3 x 10 F-F hex standoffs (rev 5.2x L7, was x 11) on d3.2 THROUGH holes (no taps), held by 4 x M3x10 ISO 7380 from the gusset outer face; board on 4 x M3x6'),
    'estop_top': ('22 mm mushroom e-stop, latching, twist release, 1NC', 'Amazon B0B7H6GX3H (STARELO LA38M-01ZS-60)', ''),
    'estop_rear': ('22 mm e-stop, d40 red mushroom, latching turn-to-release, 1 NC: **COMOK ZB2-BE102C** (XB2-BS542 clone), ~$9-12 (search snippets; USER TO CONFIRM listing + price)', '[Amazon B07MJPRMRL](https://www.amazon.com/dp/B07MJPRMRL); no maker CAD: modelled from listing drawing, vendor_models/estop/B07MJPRMRL/', 'hole 22.3 +0.4/0 (cut 22.4); panel 1-6 mm: bracket 4.75 + ring 1.0 = 5.75; 1 NC only (no monitoring NO)'),
    'estop_ring': ('e-stop ring, printed white PETG (user 12-15: either colour; was yellow), 48 OD / 22.4 bore, 1.0 thick (user 2026-11-28: replaces the uxcell B07FKSWSB4)', 'print', 'under the e-stop panel nut; red-on-yellow per ISO 13850; flat print, no supports'),
    'bumper': ('polyurethane 90A sheet 1/8" (3.2 mm), adhesive back; cut 2 pads: bottom 10 x 40 (bonded on the BK12), top 26 x 16 with 2 x d3.4 punched at the screw marks', 'Amazon B0BYXMXPKP: cast polyurethane sheet 1/8 x 6 x 6 in, 90A, dark blue (user 2026-12-03: Amazon instead of McMaster 8997K11). UNVERIFIED listing (Amazon blocks automated reads; its spec table gives the thickness inconsistently): measure 3.2 +-0.3 on arrival. Plain back (no adhesive): the bonded bottom pad needs a contact adhesive', 'rev 5.2x (coordinator 2026-12-02, screws-only): TOP pad screwed under the printed stop block (2 x M3x35 + DIN 125-A + DIN 985 from the cap top); BOTTOM pad bonded on the BK12 = NAMED EXCEPTION (bought bearing block, no screw receiver; stud bumpers are too soft and would crush the 1.2 mm-trip switch)'),
}
FAB = {
    'foot_bracket': ('mild steel .250', '1', '0', 'ONE symmetric part, used on both sides'),
    'end_angle': ('mild steel .250', '1', '0', '2 front (92 tall, 3 x M8 + 1 x M5 tapped hook point) + 2 rear (140 tall, 5 x M8); all T-nut joints 80/20 40-3915'),
    'support_plate_bk': ('5052 .375', '0', '4 x M6 (BK12 base: 4 x M6x40)', 'flat; leg down to the base plate = positive stop'),
    'support_shim': ('5052 .250', '0', '0', 'full-contact shim between the BK12 plate and the -Y upright inner face (6 x d9 for the plate T-nut screws)'),
    'foot_inner': ('mild steel A36 .187 (rev 5.3b)', '1', '0', 'nested inner angle inside each foot bracket (foot_inner_L / _R), clamped by the same foot screws'),
    'motor_bracket': ('5052 .250', '1', '4 x M5 (motor: 4 x M5x16 DIN 7984 from below)', 'rev 5.1c: ToF tab removed'),
    'top_cap_plate': ('5052 .187', '2', '0', 'side flanges on the uprights\' outer-face slots (no end taps); rev 5.2x: nose extension (x 58..87, y to 18) for the top stop block (2 x d3.4), 2 more SCS-tapped M4 (rev 5.3a: all 10 cap M4 are vendor taps, no PEM) + d11 guide hole for the draw-wire bracket'),
    'carriage_plate': ('5052 .187', '2', '0', 'web + two 100 mm flanges; no windows'),
    'gusset': ('5052 .250', '1', '8 x M5 per part (sleeve 4 + front-deck 2 + hull wings 2); gusset_R also 4 x d3.2 for the relay board', 'rev 5.1d (DFA): ORDER AS TWO PART NUMBERS (gusset_L / gusset_R: same flat, opposite bend direction); seat tab outward; tail to the chain / striker'),
    'seat_plate_L': ('mild steel A36 .375', '0', '2 x M8', 'HANDED: +Y plate, mirror of seat_plate_R (the crossbar holes at x 279 / 319 and the 4 M5 are off the plate centre x 291.5, so one part cannot be turned over); 8 x d8.5 seat M8, 4 x d5.3; mark L'),
    'seat_plate_R': ('mild steel A36 .375', '0', '2 x M8', 'HANDED: -Y plate, mirror of seat_plate_L; mark R'),
    'estop_bracket': ('5052 .187', '2 (90 + 45 deg, same direction)', '0 (2 x M8 into 40-3915)', '300 N strike: see out/estop_check.json'),
    'drawwire_bracket': ('5052 .187', '2 (same direction, C)', '0 (2 x M4 into the SCS-tapped M4 in the cap; 2 x M5x10 DIN 7984 down into the sensor)', 'rev 5.2x: sensor moved to the TOP of the cap (service from the top, crown off; SERVICE.md); d11 wire-guide hole'),
    'drawwire_base': ('5052 .187', '1', '0', 'draw-wire sensor shelf on the +Y upright inner face (2 x M8 into 40-3915); sensor on 2 x M5x10 DIN 7984 from under the shelf into the sensor body'),
    'drawwire_clamp': ('5052 .250', '1', '3 x M4 (2 clamp -> carriage web, 1 wire end ring)', 'carriage clamp for the draw-wire end'),
    'camera_bracket_strip': ('5052 .187', '4 (90 up + 40 out, each end)', '0 (4 x M4 into the SCS-tapped M4 in the cap; 2 x 4 M2 to hex standoffs)', 'rev 5.2u (consolidation 2a): the front and rear brackets joined into ONE strip (shared flange on the cap); WINDOW: 4 slot pads + frame, 16 wide slot open to the plate end + 28 x 16 cross band behind the board (cable drops in); both M4 holes round'),
}
HANDED = ('seat_plate', 'gusset_nut_keeper')   # rev 5.2p: handed pairs, two part numbers (the crossbar rows at x 279 / 319 are off the plate centre)
groups = collections.OrderedDict()
for p in parts:
    if p.kind == 'hw': continue
    key = p.name if p.name.startswith('slider_') else p.name.rstrip('0123456789').rstrip('_')     # rev 5.2p: sliders keep their own label (G3 ...)
    for suf in ('_R', '_L', '_front', '_rear', '_lo', '_hi'):
        if key.endswith(suf) and not key.startswith(HANDED): key = key[:-len(suf)]
    for suf in ('_front', '_rear'):
        if key.endswith(suf): key = key[:-len(suf)]
    g = groups.setdefault(key, dict(kind=p.kind, n=0, mass=0.0, item=p.item, moving=p.moving, meta=p.meta))
    g['n'] += 1; g['mass'] += p.mass

w('# Lift module rev 5 (layout G, narrow column): parts')
w()
w('Generated by `parts_doc.py` from the assembly and `out/checks.json`. Rev 4d list: `rev4d/PARTS.md`. Sourcing rule (user): standard parts from Amazon first, McMaster second; anything not opened / not verified is marked.')
w(f'Lengths: **ball screw and rails {P.LIFT_L:.0f} mm (stock), stroke {P.STROKE:.0f}, uprights cut to {P.COL_L:.0f}, crossbar {P.CROSSBAR_L:.0f}, {P.CHAIN_LINKS} chain links.** Code and this file agree (model audit R4).')
w()
w('## 1. Bought parts')
w()
w('| Part | qty | kg (all) | what to buy | source | note |')
w('|---|---|---|---|---|---|')
for k, g in groups.items():
    if g['kind'] != 'buy' or k in ('switch_lever', 'estop_rear_body'): continue
    d = next((v for kk, v in BUY.items() if k.startswith(kk) and v), (g['item'], 'TBD', ''))
    w(f'| {k} | {g["n"]} | {g["mass"]:.2f} | {d[0]} | {d[1]} | {d[2]} |')
w(f'| T-nuts M5, slot 8 (rails ONLY) | see section 4 | | **80/20 40-3913** M5 roll-in T-nut with ball spring, same 22.0 x 13.7 x 7.0 body as 40-3915. The ONLY secondary nut (T-nut rule, rev 5.2q): M5 forced by the HGR20 rail counterbores (d6 / 9.5) | Zoro G0831122 (80/20 40-3913); Neff Power 40-3913 | M4 Amazon spring nuts and every M5 elsewhere are gone (rev 5.2q) |')
w(f'| T-nuts M8, slot 8 (PROJECT STANDARD) | see section 4 | | **80/20 40-3915** M8 roll-in T-nut with ball spring, 22.0 x 13.7 x 7.0 (A 22.0, B 5.9, C 13.7, E 8.7, F 7.0), for the 40-series 8.13 slot opening. EVERY lift slot joint except the rails (rev 5.2q T-nut rule): seat, cap, feet, end angles, BK12 plate, motor bracket, switch mounts, chain adapter, cable clips, connector brackets, e-stop, draw-wire | 80/20 40-3915: Zoro G0831159 (about $2.75-3.15 ea, multiples of 3), Steiner Electric 590234 (about $2.47 ea, non-stock), Teco Technology; equivalents: 80/20 13035 self-aligning SS M8 roll-in (15 and 40 series, Zoro G0814167); generic uxcell M8 spring-ball roll-in for 4040 slot 8 (15-pack; fit in the 80/20 profile UNVERIFIED: buy 80/20 or check one first) | one nut part number for the whole lift |')
w(f'| Camera standoffs | 8 | | M2 x 12 brass hex standoff F-F + 16 x M2x8 ISO 4762 black oxide, 1.5 key (8 behind the bracket, 8 through the board; consolidation L4) | Amazon M2 standoff assortment (unverified listing) | M2 forced by the camera board holes |')
w(f'| Press-in nuts | 0 | | rev 5.3a (user 2026-12-03: no special nuts): the 10 PEM CLS-M4-2 in the top cap (4 BF12, 4 camera, 2 draw-wire bracket) are now SendCutSend-tapped M4 in the 4.75 cap (1.19 D) | SCS tapping, in the cap quote line | same screws and positions |')
w(f'| Draw-wire sensor | 1 | 0.6 | 1000 mm draw-wire displacement sensor, CALT CWP-S1000, 0-5 kOhm potentiometer output | **Amazon B0FR4M317B, ~$197.25** (rev 5.3c, electrical choice; NOT B0FR4M12NF, which is the "Protection Box" accessory). Modelled from the CALT lettered drawing (vendor_models/drawwire_cwp_s1000): body 48 x 48 x 40, pot d38 to 78, guide tube d13.5 x 20 + brass end fitting d10 x 26 | lift height with the stepper encoder; lower switch = homing reference |')
w(f'| Tool: gusset squaring jig | 1 | | printed PETG jig that sets the crossbar square to the rails while the 12 gusset M8 are torqued (DFA review) | print | tool, not on the robot |')
w(f'| Spare T-nuts (DFA H6, 2026-12-02) | 8 x 40-3915 M8 + 2 x 40-3913 M5 | | recovery stock for a lost / damaged / missed slider nut (same 80/20 roll-in nuts, they also drop in from the slot face where no slider covers it); see the T-nut loading checklist (section 7) | 80/20 40-3915: Zoro G0831159; 40-3913: Zoro G0831122 (multiples of 3: order 9 + 3) | about $30 |')
w()
w('Amazon listings could not be opened by the research agent (bot block): titles and ASINs are from search results, prices not seen. Opened and read directly: 80/20, StepperOnline, McMaster, DigiKey.')
w('**Vendor swaps (2026-12-02, cad/review/vendor_audit_2026-12-02.md; allowed vendors only):** 80/20 Lite bars from the Amazon 80/20 storefront in fixed lengths, cut in house (see the upright / crossbar rows); M8x22 DIN 912 from McMaster 91290A428 (12.9 black oxide; PN inferred from a reseller, **VERIFY** on mcmaster.com before ordering), not Zoro / MRO Supply.')
w()
w('## 2. Laser-cut / bent parts (SendCutSend)')
w()
w('| Part | qty | material | bends | vendor taps | kg (all) | note | internal corners |')
w('|---|---|---|---|---|---|---|---|')
ntap = 0
for k, g in groups.items():
    if g['kind'] != 'fab': continue
    d = next((v for kk, v in FAB.items() if k.startswith(kk)), ('?', '?', '?', ''))
    c = (g['meta'] or {}).get('corners', {})
    w(f'| {k} | {g["n"]} | {d[0]} | {d[1]} | {d[2]} | {g["mass"]:.2f} | {d[3]} | {c.get("n", 0)} rounded ({c.get("r", 0)} at r 3, {c.get("rmin", 0)} at r 1.5) |')
w()
w('Vendor taps per lift (see the quote manifest): top cap 10 x M4 (rev 5.3a), BK12 plate 4 x M6, motor bracket 4 x M5, seat plates 2 x M8 each, gussets 8 x M5 each, end angles 1 x M5 each, draw-wire clamp 3 x M4 (the draw-wire shelf has none); plus 8 x PEM CLS-M4-2 in the cap. No hand tapping, no end-tapped extrusion, no pins.')
w('Every bent part has at most 2 bends, all in one direction per part; the carriage is a U-channel with base 242 >= 2 x 100 flange.')
w()
w('## 3. Printed parts (PETG, in-house)')
w()
w('| Part | qty | g (all) | what | adjustment |')
w('|---|---|---|---|---|')
ADJ = {'switch_mount': '2 x M8 in round d9.0 holes; continuous along the T-slot (rev 5.2q)', 'tof_boom': '2 x M4 in 10 mm x-slots; hole pattern and chip position are parameters', 
       'tie_holder': '2 x M8 in round d9.0 holes, along the T-slot (exact height not critical, user 2026-12-03)', 'top_stop_block': '-',
       'striker': '-', 'chain_fix_adapter': 'along the T-slot', 'tof_target_pan': '-', 'bar_conn_bracket': 'along the bar slot'}
import sliders as _SL0
_rows0 = _SL0._rows(); _lab0 = _SL0.labels(_rows0); _seg_n = {}
for _r in _rows0:
    for _sg in _SL0.segments(_r, _lab0): _seg_n['slider_' + _sg['label']] = (_sg['nuts'], len(_r['s']))
ITEM_FIX = {'cable_clip': 'cable clip, printed PETG base, 2 x M8x16 ISO 4762 into 40-3915 roll-in T-nuts, zip-tie tunnel (+Y upright outer face, under C7)'}
for k, g in groups.items():
    if g['kind'] != 'print': continue
    it_ = ITEM_FIX.get(k, g['item'])
    if k in _seg_n:      # 2026-12-02 (DFA H6): per-SEGMENT nut count (the old text gave the whole row's count on every segment: the column summed to 152, real 106)
        import re as _re
        it_ = _re.sub(r', \d+ nuts in the row\)', f', {_seg_n[k][0]} nuts in this segment of a {_seg_n[k][1]}-nut row)', it_)
    w(f'| {k} | {g["n"]} | {g["mass"]*1e3:.0f} | {it_} | {ADJ.get(k, "-")} |')
w()
w('**T-slot slider labels (rev 5.2p, user):** each slider is engraved LETTER + NUMBER. The letter is the slot line it sits in; the number is its order along that slot, **1 at the bottom counting up** on the uprights, and **1 at the -Y end counting toward +Y** on the crossbar. I and O are not used.')
w()
w('| Letter | Slot |')
w('|---|---|')
import sliders as _SL
for _L, _k, _d in _SL.SLOT_LETTERS:
    w(f'| {_L} | {_d} |')
w()
w('Rule (user): every sensor / switch sits on a printed, adjustable mount: both limit switches. Exception (user, rev 5.1c): the two column-top cameras sit on bent 5052 brackets (tilt fixed at 40 deg down).')
w()
w('Removed in rev 5.1b (user): the top e-stop, its cap tongue and hole (a second e-stop is still planned: OPEN_ISSUES).')
w()
w('## 4. Screws')
w()
w('| Screw | qty | where | T-nut |')
w('|---|---|---|---|')
by = collections.OrderedDict()
for r in chk['screws']:
    by.setdefault(r['screw'], []).append(r)
tot = 0; tn = collections.Counter()
for sc, rows in sorted(by.items()):
    q = sum(r['qty'] for r in rows); tot += q
    nt = sum(r['qty'] for r in rows if 'lip' in r['note'])
    if nt: tn[sc.split('x')[0]] += nt
    w(f'| {sc} | {q} | ' + '; '.join(f'{r["group"]} ({r["qty"]})' for r in rows) + f' | {nt or ""} |')
w()
ny = collections.Counter()
for r in chk['screws']:
    if ('nyloc' in r['note'] or 'DIN 985' in r['note']) and 'captive' not in r['group']:      # 12-16: the coax saddle and top stop notes say 'DIN 985' only (count was 6 x M3, real 10) ny[r['screw'].split('x')[0]] += r['qty']
cap_n = sum(r['qty'] for r in chk['screws'] if 'captive' in r['group'])
w(f'**{tot} screws, {len(by)} specifications**, ISO 4762 socket head cap except: DIN 7984 low-head 10.9 (LHCS) on every M5 (rev 5.2x consolidation L1 / L2: rails and striker too) and the M8 back-face / switch-mount / chain-fix screws; ISO 7380 button head (BHCS, 10.9 black oxide) on every M4 (camera, BF12, draw-wire) and the M3 switch / relay / top-board screws. The M3x16 coax saddle screws stay ISO 4762; the 2 x M3x20 top-stop screws are ISO 7380 (rev 5.3c). T-nuts: ' + ', '.join(f'{v} x {k}' for k, v in tn.items()) + '. Nylocs DIN 985: ' + ', '.join(f'{v} x {k}' for k, v in ny.items()) + f' (the 4 x M3 are the switch nylocs, captive in the mount; the 4 x M5 are in the striker / chain-adapter pockets); {cap_n} x loose hex nuts (no heat-set inserts, user rule). Slot nuts in the sliders: see section 7 (rev 5.2x: rows Q / R deleted with the arm bolt-on module, whose M6 tips enter the top slots; 2 + 2 + 8 nuts rolled in without a slider: carriage_v2 bridge, carriage_v2 stereo mast and the arm-module AB brackets). Washers DIN 125 M5 under the 16 block screws, DIN 125 M5 under the 4 housing screws, DIN 125-A M4 (4.3 / 9 / 0.8) under the 4 BF12 screw heads (rev 5.2t).')
w('rev 5.2q (user T-nut rule, DESIGN_NOTES 2026-11-29): ONE slot-8 nut project-wide, the 80/20 40-3915 M8 roll-in; the only secondary is the 40-3913 M5 under the HGR20 rails (forced by the rail counterbores). M4 / M5 joints moved to M8 into round d9.0 holes: motor bracket (Y-slot kept for screw alignment), switch mounts (were 6 mm Z-slots), chain adapter, cable clips, connector brackets.')
w('rev 5.1c (SCREW_TYPES tier a/b): **no M6 left**: every slot-8 joint that carried M6 now uses an 80/20 40-3915 M8 roll-in nut + M8 (holes 8.5, 12 N.m cap); BK12 on 4 x M6x40 into the SCS-tapped M6 support plate (current; the rev 5.1c M5x40 note is superseded). M2 only for the camera boards, M3 only for the switches, M5 only where the kit housing, BK12 and the drag-chain connectors force it.')
w('Clearance holes (rev 5.2q, ISO 273 medium + deburr / edge break on every clearance hole, supersedes the 2026-11-26 fine table): M3 3.4, M4 4.5, M5 5.5, M6 6.6, M8 9.0. Slots kept on purpose (hole_reg.py SLOT_OK): motor bracket T-nut holes (Y, motor-to-screw alignment), slave-rail block holes (Y, parallel-rail float). Every other hole is round.')
bad = [r for r in chk['screws'] if not r['ok']]
if bad:
    w()
    w('Screw-stack checks failing:')
    for r in bad: w(f'- {r["group"]} {r["screw"]}: {r["note"]}')
w()
w('## 5. Cost-down items (research/mfg_costdown/REPORT.md) applied in this revision')
w()
w('| Item | applied | modelled effect at quantity 1 (report\'s model, +-35 %) |')
w('|---|---|---|')
w('| Carriage with 330 mm gusset flanges (L6: $227, 5 bends, 8 taps, flat over the 44 in bend limit) | **split**: carriage plate (2 bends, 0 taps) + 2 gusset plates (1 bend each, 0 taps) | my estimate from the report\'s per-part rates: about $60 + 2 x $55 = $170, i.e. about -$55, and it becomes formable at all |')
w('| ToF target pan (L9, 5052 .063, $49) | **printed** tray | -$47 |')
w('| Chain fixed-end plate (L8, $30) | **printed** adapter | -$29 |')
w('| Foot brackets: one symmetric part (R11) | **yes** (x -70..+70, screws -55 / 0 / +55) | -$12 |')
w('| Motor screws on nylocs (R8), ToF boom screws too | **yes**: motor bracket has no taps (was 6) | about -$13 |')
w('| Seat: bent A36 angle + A36 doubler per side | **one flat A36 plate per side** | about -$15 |')
w('| Lightening windows | **all removed** (carriage web, gussets) | a few $ of cut time; +0.15 kg |')
w('| Carriage taps 8 -> 4 | **8 -> 0** (chain and striker on nylocs / inserts) | about -$17 |')
w('| BK12 support plate 5052 .375 -> mild steel .250 | **no**: BK12\'s 31 mm bolt grip needs >= 9 mm of thread for a flush stock M6x40 (OPEN_ISSUES C12) | 0 |')
w('| .313 aluminium | none used (5052 .187 / .250 / .375 only) | - |')
w('| BF12 finger guard (printed) | deleted (no trap any more) | - |')
w()
w('Net against the report\'s $657 lift snapshot: roughly **-$190** at quantity 1 (modelled, not quoted). Added in the same pass: motor bracket .187 -> .250 (+$5), gussets in .250.')
w()
w('## 6. Assembly order (short)')
w()
w('0. T-slot sliders: load every row with the **T-nut loading checklist (section 7)**, in its order, before the end it enters from is closed: the letter must match the slot (legend in section 3), number 1 at the bottom / -Y end. They stay in for good. Count the nuts through the neck holes before closing each end.')
w('1. Bench: rails on the uprights (M5 into 40-3913 every second hole, master rail on the -Y upright gauged straight). BK12 plate, motor bracket, chain adapter and switch mounts on the -Y upright; foot brackets and end angles on both, upright ends flush with the bracket undersides on a flat surface.')
w('2. Carriage plate on the four blocks (washers under the M5s, +Y side in its slots), nut housing, ball nut. Screw into BK12, BF12 on the cap, cap flanges onto the uprights\' side slots (4 x M8x22, clamping the enclosure C4 brackets).')
w('3. Lower the column onto the base plate (motor through the cut-out), 3-point first, no shims: 6 x M8x22 (foot bracket + nested inner angle -> plate) + 4 x M8x16 (end angles -> plate); foot and end-angle T-nut screws torqued LAST (DFA). Fit the lift before the base rear panel, trays and battery.')
w('4. Gusset plates on the carriage flanges: per bar: drop 3 DIN 985 M8 into a printed nut keeper bar (rev 5.2z: 2 bars per side, handed L / R, open flats toward the FRONT, +x), hook it over the flange top edge from above (rev 5.3e-b: the lip of the bar rests on the flange top edge and hangs down the gusset outer face, so the bar and its nuts stay in place with no hand in the channel), drive its 3 x M8x22 from outside with one key (snug; no spanner in the channel), seat plates under the tabs (2 x M8 each from above), crossbar slid on from one end over its loaded N / P sliders (16 seat nuts + 2 connector-bracket nuts, 40-3915 M8): 16 x M8x25 from below, then tighten the gusset bolts with the bar square to the rails.')
w('5. Striker, drag chain (terminals from inside), draw-wire clamp; then ON THE CAP IN THIS ORDER (each blocks the screws of the one before): top stop block (rev 5.3c: printed PA12-CF, no pad; 2 x M3x20 ISO 7380 UP from its counterbores, DIN 125-A + DIN 985 on the cap top; the front camera sits over these nuts), camera strip (4 x M4 into the cap M4 taps; the draw-wire sensor pot sits over 2 of them), draw-wire sensor on its C bracket (2 x M4 into the cap M4 taps; wire down through the cap hole to the clamp end ring, M4 from above); rear e-stop bracket, coax saddles (cradle + lid, 2 x M3x16 each (rev 5.3c), from the +x side). Stroke the carriage once and tighten the +Y block screws. Set each limit switch with a 1.2 mm feeler on the pad.')
w()
_md, _tot = _SL0.checklist(_rows0, _lab0, _SL0.nut_detail(_rows0))
w(_md.replace('## T-nut loading checklist', '## 7. T-nut loading checklist', 1))
w()
_svc = os.path.join(P.HERE, 'SERVICE.md')
if os.path.exists(_svc):
    w('## 8. Service')
    w()
    w('Routine-service procedures (A14 service table, DFA H1) are in `SERVICE.md`, checked by `service_access.py` (out/service_access.json).')
# ---- section 9 (user cost decision 2026-12-02 night, via the coordinator): generic 4080 slot-8 extrusion + generic slot-8 roll-in T-nuts from Amazon
w()
w('## 9. Generic extrusion and T-nuts (user cost decision 2026-12-02): buy list and one-sample check')
w()
w('**Decision:** the uprights and the crossbar are generic "European standard" 4080 slot-8 extrusion and the T-nuts are generic slot-8 spring-ball roll-in nuts, both from Amazon. '
  'This replaces the 80/20 40-4080-Lite and 80/20 40-3915 / 40-3913 named in sections 1-4 (those rows stay as the dimensional reference the model was built on). No geometry was changed.')
w()
w('**Status of the listings: UNVERIFIED.** Amazon refuses automated page reads, so no listing drawing was read. The listings below were found by title only; '
  'their slot dimensions are NOT confirmed. Buy ONE piece / ONE small pack first, run the sample check below, then buy the rest.')
w()
w('| Item | Need | Candidate Amazon listing (ASIN) | What is known | Open |')
w('|---|---|---|---|---|')
w(f'| Uprights | 2 x {P.COL_L:.0f} mm | B0CV3ZNNGF: 4080 T-slot, European standard, anodized, black, 1220 mm, 2-pack | title says 40 x 80, 6063-T5, 1220 mm; cut each to {P.COL_L:.0f} (cut end up) | slot opening, lip, depth, cavity: not stated in what could be read |')
w(f'| Crossbar | 1 x {P.CROSSBAR_L:.0f} mm | B0CQSXYM5D: 4080 profile, 8 mm T-slot, 6063-T5, 800 / 900 / 1000 mm (take 800, cut to {P.CROSSBAR_L:.0f}) | title states the 8 mm slot. The 600 mm 2-packs (e.g. B0F8NDBHS1) are {P.CROSSBAR_L - 600:.0f} mm too short; the upright offcuts are 65 mm | same seller family as the uprights is NOT guaranteed: check both profiles; one finish (black vs silver) to pick |')
w('| T-nut M8 (project standard) | see section 4 + 8 spare | B09M6KMFH3: uxcell M8 roll-in spring T-nut with ball, carbon steel, 4040 series, 8 mm slot, 15 pcs (sample pack); bulk: B09S5W11VL Create idea 100 pcs, "European standard 4040 and 4080, 8 mm grooves" | similar listings state about 22 x 13 x 7.8-9 overall (with the ball); the 80/20 nut is 22.0 x 13.7 x 7.0, thread boss 5.9 | thread length and body width of the pack actually received |')
w('| T-nut M5 (rails only) | see section 4 + 2 spare | B09JZ1QCH9: uxcell M5 roll-in spring T-nut with ball, 4040 series, 8 mm slot, 15 pcs; or B0CG4WVWFK 30 pcs | similar listings state 22 x 13 x 7.8-9 | same |')
w()
w('Reference for the generic "I-type slot 8" profile family (Motedis / Alux data, not the Amazon sellers): slot opening 8.0 +0.3 / -0, slot depth 12, core 6.8. '
  f'The model uses the 80/20 drawing: opening {P.SLOT_OPEN}, lip {P.SLOT_LIP}, cavity width {P.SLOT_CAV_W}, depth {P.SLOT_DEPTH}.')
w()
w('### What in the lift depends on the exact slot (check each on the ONE sample)')
w()
w('| # | Dependency | Model value (80/20) | Sample check and accept limit | If it fails |')
w('|---|---|---|---|---|')
w(f'| 1 | Screw tip must not bottom in the slot: the longest tips are 11.25 (e-stop bracket), 11.22 (stereo-mast foot), 11.0 (rail M5x20, cable clips), 10.9 (cap) below the face | depth {P.SLOT_DEPTH}; rule tip <= 11.8 | depth gauge, face to slot floor at 3 places: >= 11.8. At exactly 12.0 the worst tip keeps 0.75 | shorten that screw one size or add a DIN 125 washer; re-run checks.py with SLOT_DEPTH set to the measured value |')
w(f'| 2 | Thread engagement in the nut: the shortest tips are 9.0 (switch mounts, chain adapter), 9.12 (seat, BK12 plate), 9.3 (feet) | lip {P.SLOT_LIP} + 0.75 x nut thread {P.TNUT_M8["t"]} = 8.9 minimum | measure the lip (face to the underside of the lip nose) and the nut thread length; need lip + 0.75 x thread <= 9.0 | longer screw from the existing list (M8x16 -> M8x22 with a washer), re-run checks.py |')
w(f'| 3 | Printed T-slot sliders (31, section 3) are shaped to the cavity | cavity {P.SLOT_CAV_W} wide, 45 deg taper, opening {P.SLOT_OPEN} | print ONE slider (the longest, and one with nut pockets), slide it the full length of the sample with the generic nuts loaded: free by hand, nuts held | scale the slider section in sliders.py to the measured cavity and neck; no other part changes |')
w('| 4 | Nut pocket in the sliders and nut pitch (rows at 22 + gap) | nut body 22.0 x 13.7 | calipers on the received nuts (rev 5.3e generic nuts, section 10): M8 length <= 20.3, width <= 12.7; M5 length <= 23.3, width <= 14.0 (80/20 fallback nuts: <= 22.3 x 13.9); the nut must roll in from the face with the slider absent (spares, arm-module and mast nuts are rolled in) | adjust the pocket in sliders.py; if the nut will not roll in, change the listing |')
w('| 5 | Clamp joints carry load by friction on the slot lips (feet, end angles, seat: CALCS 3.3 / 4, preload 7.5 kN at 12 N.m) | 80/20 nut and lip | torque one generic M8 nut to 12 N.m on the sample, 3 times: no stripped thread, no lip yielding, nut flat on both lips | drop to the torque the nut survives and re-run the CALCS slip lines, or buy 80/20 nuts for the seat / feet rows only |')
w('| 6 | HGR20 rails sit on the upright face over the slot at x +-20 from the centre; rail M5 counterbore d6 / 9.5 | slot centres 40 apart, 20 from the edge | measure 20.0 +-0.2 from each edge to the slot centre and 40.0 between slots; M5 nut under the rail every second hole | none expected (profile standard); a wrong pitch = wrong profile, return it |')
w('| 7 | Section stiffness and mass used in CALCS (column deflection, modes) | 3.38 kg/m, Ix 71.9 / Iy 18.8 cm4 | weigh the 1220 piece: >= 3.9 kg (3.2 kg/m). Lighter = thinner walls | re-run calcs.py with the measured kg/m and the seller I values; CALCS margins on the column are large, the carriage FEA does not use the upright |')
w('| 8 | Outside size and squareness: foot brackets, end angles and the cap seat on the faces; the carriage plate runs 0.49 from the BK12 plate | 40.00 x 80.00 | calipers 40.0 +-0.2 and 80.0 +-0.3; straightness < 0.5 over 1155 on a flat table; twist by eye with the rail laid on | reject the piece (rail straightness depends on it) |')
w('| 9 | Not dependent: no end taps, no core-bore thread (cap and feet are on side-slot nuts) | - | - | - |')
w()
w('Other modules that use the lift slots must do the same check on the same sample: column (C7 trough, cap frames, crown), carriage_v2 (stereo mast web and foot), arm bolt-on module (AB-F / AB-R M8 nuts; JB / CB1 M6 tips 3.3 deep in the crossbar top slots), enclosure.')
w()
w('## 10. Generic T-nuts, rev 5.3e (USER 2026-12-11: "Yes, use generic"; FREEZE_REGISTER)')
w()
w('The slot nuts are generic ROLL-IN slot-8 nuts with ball spring: **M8 = uxcell B0D5645X4J, 20 x 12.5 x 6.8 mm (listing drawing), every M8 slot nut (84 slider pockets, 82 filled on robot #1, plus the nuts rolled in from the face); M5 = uxcell B0D569ZHXS, 23 x 13.8 x 8.8 mm (listing), the 18 rail nuts, end-loaded in sliders.** They replace 80/20 40-3915 / 40-3913 wherever sections 1-7 name those. Counts, nut positions, screws, holes and every other lift part are unchanged; only the slider nut windows changed (sliders.py NUT_L / NUT_W / WIN_CLR_* / MIN_WALL / NECK_OPEN).')
w()
w(f'- M8 windows {_SL.NUT_L["M8"] + 2 * _SL.WIN_CLR_L:.1f} x {_SL.NUT_W["M8"] + 2 * _SL.WIN_CLR_W:.1f} (5.3d: 22.6 x 14.3), neck kept with its d9 hole, wall between windows at 24 pitch 3.4: no merged windows. M5 windows {_SL.NUT_L["M5"] + 2 * _SL.WIN_CLR_L:.1f} x {_SL.NUT_W["M5"] + 2 * _SL.WIN_CLR_W:.1f}, neck cut away over the window (the 8.8 high nut must stand at least 2.6 in the slot opening).')
w('- M8 paper check: 6.8 high fits under the lip even as a plain block (6.89 free at 12.5 wide on the 80/20 drawing; the Astra review of 2026-12-11 gets 6.67, less than the 6.8 body, so this is NOT settled on paper: the one-nut test below decides). Screws unchanged: tips 9.0 .. 11.25 below the face (limit 11.8); engagement 4.5 mm worst (9.0 tips), same as with the 80/20 nut, if the thread starts at the lip underside. Lip bearing 2 x 2.19 x 20 = 87 mm2 -> 86 MPa at 7.5 kN (12 N.m), against 61 MPa with the 80/20 nut; 6063-T5 yield about 145 MPa. Row L4 top nut (11.95 from the end) ends 1.95 inside the extrusion, slider end wall 1.65.')
w('- M5 DOUBTFUL on paper: at 13.8 wide the 80/20-drawing cavity takes 6.24 under the lip, so an 8.8 high nut enters only if at least 2.6 of it is neck / ball. Unpublished. No backup nut is bought (user 12-16 dropped the 80/20 40-3913 line): if the M5 nut fails the one-nut test on arrival, tell main.')
w('- Fallback if the M8 fails the one-nut test: genuine 80/20 40-3915 for every M8 (set NUT_L_M8=22 NUT_W_M8=13.7 and re-run run_sliders_generic.sh before printing).')
w('- Loading a row that has more than one segment: push in the segment that ends up FARTHEST from the open slot end first, then the next; the letters and numbers on the necks give the order.')
w('- **Before any slider is printed (user-approved gate, a fit trial):** push ONE M8 and ONE M5 nut into the end of the bought extrusion (B0BXNKXXFZ / B0BXNJ2WDH) and roll one M8 in from the face; then tighten one M8 through a .250 scrap to 12 N.m. If a nut does not enter or sits loose in its window, re-run run_sliders_generic.sh with corrected NUT_* values.')
open(os.path.join(P.HERE, 'PARTS.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
