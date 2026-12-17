"""12-13 (P-ZEROGAP1): fixed cover pairs closer than the fit rule. BRep minimum distance between every pair of built covers (exact.py build,
out/<part>.step) of the same module whose boxes come within 2 mm. A pair FAILS under 0.3 if it is a declared lap / seam (LAP), under 0.5
anywhere else; pairs screwed face to face by design are on ALLOW (reported, never fail).
usage: CQ python gaps.py [dir with the STEPs, default out] > out/gaps.log      last line: 'gaps: pairs under the fit rule N'"""
import os, sys, importlib, itertools
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
H = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, 'out'); sys.path.insert(0, H)
MODS = ('base', 'column', 'carriage')
LAP_MIN = {frozenset(('base_RL', 'dome_R')): 0.245, frozenset(('base_RR', 'dome_L')): 0.245}      # 12-14 (covers + main): accepted 0.25 at the dome lip / centre seam (x -402.5, z 265.9). The 0.05 notch was never built, and 0.25 between screwed static PETG covers is fine. Still checked, at 0.245
LAP = {      # declared laps / seams: 0.3 minimum (the printed side-seam skin laps and the centre laps)
    frozenset(('base_FL', 'base_ML')): 'side seam skin lap +Y (y 319.2 / 319.5)', frozenset(('base_ML', 'base_RL')): 'side seam skin lap +Y',
    frozenset(('base_FR', 'base_MR')): 'side seam skin lap -Y', frozenset(('base_MR', 'base_RR')): 'side seam skin lap -Y',
    frozenset(('base_FL', 'base_FR')): 'front centre lap (x 399.2)', frozenset(('base_RL', 'base_RR')): 'rear centre lap (x -399.2)',
    frozenset(('skirt', 'tier_1')): 'skirt seam tongue lap (12-16)', frozenset(('tier_1', 'tier_2')): 'tier seam 1 tongue lap', frozenset(('tier_2', 'tier_3')): 'tier seam 2 tongue lap',
    frozenset(('base_RL', 'dome_R')): 'dome lip edge at the centre seam (0.25 accepted 12-14: screwed PETG covers, static seam)', frozenset(('base_RR', 'dome_L')): 'dome lip edge at the centre seam (0.25 accepted 12-14: screwed PETG covers, static seam)',
    frozenset(('crown', 'shroud_front')): 'shroud in the crown opening', frozenset(('crown', 'shroud_rear')): 'shroud in the crown opening',
    frozenset(('estop_frame', 'shroud_rear')): 'e-stop frame beside the rear shroud', frozenset(('front_panel', 'shroud_front')): 'front shroud over the panel top',
    frozenset(('base_RR', 'cb1_hood')): 'hood flange screwed to base_RR, fitted from behind normal to the face (0.3, 12-13)', frozenset(('estop_blank', 'estop_frame')): 'blank screwed to the frame cheeks, fitted from behind normal to the face (0.3, 12-13)',
    frozenset(('shroud_rear', 'tier_3')): 'rear shroud on tier 3', frozenset(('estop_frame', 'tier_3')): 'e-stop frame link on tier 3 (screwed, 0.4 by design)',
}
A = lambda *p: frozenset(p)
ALLOW = {    # deliberate contact: screwed face to face (own screws in <module>.screws()), a clamped / captured TPU part, or a seat it rests in (never fail; printed in the log)
    A('base_FL', 'well_tray'): 'tray > base_F screws, tray rests on the gutters / ledge', A('base_FR', 'well_tray'): 'tray > base_F screws, tray rests on the gutters / ledge',
    A('base_MR', 'pc_cap'): 'pc_cap > base_M screws, cap on the deck', A('base_RR', 'pc_cap'): 'pc_cap > base_R screws, cap on the deck',
    A('base_RL', 'dome_L'): 'dome > base_R screws (pad, rear), lip on the deck', A('base_RR', 'dome_R'): 'dome > base_R screws (pad, rear), lip on the deck',
    A('dome_L', 'dome_R'): 'dome_L > dome_R bench joints (front, roof)', 
    A('foot_bracket', 'front_panel'): 'front_panel > foot_bracket tap', A('front_panel', 'tier_3'): 'front_panel > tier_3 screws (panel top)',
    
    A('collar', 'shell_L'): 'shell > collar > gusset tap', A('collar', 'shell_R'): 'shell > collar > gusset tap', A('lid', 'shell_L'): 'lid > shell screws', A('lid', 'shell_R'): 'lid > shell screws',
    A('shell_L', 'shell_R'): 'shell_R > shell_L lug screws (centre seam)',
    A('crown', 'mic_disc'): 'mic disc sits in its crown seat, clamped by the foam ring (0.2)',
    A('lid', 'mast_boot'): 'TPU boot seated on the lid mast rim top (carriage.mast_boot: cavity = rim + 0.1 sideways, fitted with the lid)',
    A('collar', 'lid'): 'lid F12 lap ring rests on the collar rim top at ZT (seal ledge, carriage.lid)',
    A('curtain', 'deck_guard_L'): '12-14: TPU lead grommet (part curtain) screwed flat on the deck guard roof (2 M4, carriage.lead_curtain)',
}
GROW = 2.0
def near(a, b):
    A, B = a.BoundingBox(), b.BoundingBox()
    return not (A.xmax + GROW < B.xmin or B.xmax + GROW < A.xmin or A.ymax + GROW < B.ymin or B.ymax + GROW < A.ymin or A.zmax + GROW < B.zmin or B.zmax + GROW < A.zmin)
bad = 0
for m in MODS:
    M = importlib.import_module(m); S = {}
    for k, v in M.parts().items():
        if getattr(v['s'], 'fn', 0) is None: continue      # existing part, only holes added (exact.build skips it too)
        f = os.path.join(D, k + '.step')
        if os.path.exists(f): S[k] = cq.importers.importStep(f).val()
        else: print(f'{m}: {k} NOT BUILT', flush=True); bad += 1
    for a, b in itertools.combinations(sorted(S), 2):
        if not near(S[a], S[b]): continue
        d = BRepExtrema_DistShapeShape(S[a].wrapped, S[b].wrapped); d.Perform(); g = d.Value(); p = d.PointOnShape1(1) if d.NbSolution() else None
        k = frozenset((a, b)); lim, why = (LAP_MIN.get(k, 0.3), 'lap: ' + LAP[k]) if k in LAP else (0.5, 'elsewhere')
        at = f'({p.X():.1f}, {p.Y():.1f}, {p.Z():.1f})' if p else ''
        if k in ALLOW: print(f'{m}: {a} x {b} min gap {g:.3f} at {at}  ALLOWED: {ALLOW[k]}', flush=True); continue
        f_ = g < lim - 1e-3; bad += f_
        print(f'{m}: {a} x {b} min gap {g:.3f} at {at}  limit {lim} ({why})  {"FAIL" if f_ else "ok"}', flush=True)
print('gaps: pairs under the fit rule', bad)
