"""r3 port helper (12-07): the r3 crown screw table (ci_r3.screws) -> out/ci3_screws.json (seat, head->tip dir, length)"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ci_r3 as M
S = M.screws()
json.dump({g: [[list(map(float, p)), list(map(float, d)), float(L)] for p, d, L in v] for g, v in S.items()}, open('out/ci3_screws.json', 'w'), indent=1)
for g, v in S.items(): print(g, [(tuple(round(c, 2) for c in p), d, L) for p, d, L in v])
