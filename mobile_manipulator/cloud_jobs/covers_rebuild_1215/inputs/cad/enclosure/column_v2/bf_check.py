"""D1 vs base_v2 BF-L/R overlap (base_v2 interference report 2026-11-29: 6 + 29 mm3 at the front lap)."""
import sys
sys.path.insert(0, '/Users/yl526/helpfulcad/mobile_manipulator/cad/enclosure/base_v2'); import enclosure as EN
sys.path.insert(0, '/Users/yl526/helpfulcad/mobile_manipulator/cad/enclosure/column_v2'); import col
d = col.dock().val(); print('D1 valid', d.isValid(), flush=True)
for p in EN.parts():
    if str(p.get('name', '')).startswith('BF'):
        sh = p['shape'].val() if hasattr(p['shape'], 'val') else p['shape']; print('OVERLAP', p['name'], round(sh.intersect(d).Volume(), 3), flush=True)
