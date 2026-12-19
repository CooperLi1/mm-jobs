"""Render AQ2 from out/mesh.npz: iso, rear iso, half-section side, section iso."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import viz
OUT = sys.argv[1]; R = os.path.join(OUT, "renders"); os.makedirs(R, exist_ok=True)
m = np.load(os.path.join(OUT, "mesh.npz")); col = json.load(open(os.path.join(OUT, "colors.json")))
def items(tag, skip=()):
    it = []
    for k in m.files:
        t, n, kind = k.split("::")
        if t != tag or kind != "P" or any(s in n for s in skip): continue
        # rotate so the actuator axis (Z) lies along world X (output to +X), keep Z up
        Q = m[k]; P = np.stack([Q[:, 2], -Q[:, 1], Q[:, 0]], 1)   # rotation: model Z -> world X, model X -> world Z
        it.append(dict(P=P, T=m[f"{t}::{n}::T"], color=tuple(col[n])))
    return it
shots = [("iso_front", "full", (1.0, -0.9, 0.6), ()), ("iso_rear", "full", (-1.0, -0.9, 0.6), ()),
         ("iso_rear_open", "full", (-1.0, -0.9, 0.6), ("rear_cap",)),
         ("section_side", "sec", (0, -1, 0), ()), ("section_iso", "sec", (0.6, -1.0, 0.5), ()),
         ("gears_only", "full", (1.0, -0.7, 0.8), ("front_housing", "stator_housing", "bearing_cover", "tie_screw", "rear_housing", "rear_cap", "rotor_cup", "rotor_ring", "stator", "moteus", "drv_spacer", "crossed_roller", "output_flange", "carrier", "output_magnet", "output_encoder", "b684", "b6803", "rotor_magnet", "b3803", "snap_ring", "dowel", "phase_leads", "encoder_cable", "clamp_washer", "stator_hub", "ring_retainer", "bearing_retainer", "coupling", "rotor_nut", "thrust_button", "heat_spreader", "ring_key", "carrier_plate"))]
for name, tag, d, skip in shots:
    p = viz.shot(items(tag, skip), os.path.join(R, f"{name}.png"), d, persp=(name != "section_side"), size=(1100, 900), ss=2, ground=False)
    print(p)
