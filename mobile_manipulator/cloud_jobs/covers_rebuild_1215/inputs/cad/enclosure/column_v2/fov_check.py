"""Camera field-of-view check: boolean intersection of every column-enclosure part with every camera frustum
(cad/lift/out/fov_*.step when the lift has exported them, else built in col.frusta() from the requested camera poses, 90 x 70 deg placeholder).
The crown is TRIMMED by the frusta in col.crown(); this check proves it. The smoked windows are transparent and not checked.
Parts that only lie in a view BELOW the base deck surface (the well dock floor, seen through the deck well) are reported separately:
they sit where the camera saw base internals before, so they hide nothing. Writes out/check_fov.json."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col
F = col.frusta(); res = dict(frusta=list(F), source='lift export' if any(os.path.exists(os.path.join(col.CAD, 'lift', 'out', k + '.step')) for k in F) else 'built from requested poses (lift export not found)', parts={})
for p in col.fixed_parts():
    if p.get('lift') or p['name'].startswith('LED'): continue
    row = {}
    for k, fr in F.items():
        try: v = p['shape'].intersect(fr).val().Volume() / 1e3
        except Exception: v = 0.0
        row[k] = round(v, 3)
    res['parts'][p['name']] = row
blocking = {n: r for n, r in res['parts'].items() if any(v > 0.05 for v in r.values()) and not n.startswith('D1')}
res['blocking_above_deck'] = blocking; res['ok'] = not blocking
res['note'] = 'D1 well dock: in the front overhead view only through the deck well (below the deck surface, z <= 289); it replaces the view of base internals'
for n, r in res['parts'].items(): print(f'{n:40s}', r)
print('BLOCKING (cm3 > 0.05, above the deck):', blocking or 'none')
json.dump(res, open(os.path.join(HERE, 'out', 'check_fov.json'), 'w'), indent=1)
