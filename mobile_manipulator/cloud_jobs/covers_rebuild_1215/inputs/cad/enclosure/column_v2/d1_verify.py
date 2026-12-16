"""D1 well dock: validity and front extent after the 2026-11-29 lap move (base_v2 BF-L/R start at x 398.5)."""
import col
p = [q for q in col.fixed_parts() if q['name'].startswith('D1')][0]
s = p['shape'].val(); b = s.BoundingBox()
print('D1 valid', s.isValid(), 'xmax', round(b.xmax, 2), 'vol', round(s.Volume()), flush=True)
