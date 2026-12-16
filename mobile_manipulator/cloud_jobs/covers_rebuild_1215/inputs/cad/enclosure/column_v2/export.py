"""Export the current column_v2 enclosure (fixed parts only; no blinds, no proxies) as one named, coloured STEP for Onshape:
out/column_v2.step (written to a temp file, then renamed: readers never see a half-written file)."""
import os, sys, time
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col
C = dict(acrylic_grey=(0.80, 0.81, 0.81), petg_white=(0.93, 0.925, 0.90), petg_grey=(0.55, 0.56, 0.56), petg_grey_dark=(0.40, 0.41, 0.42),
         petg_dark=(0.36, 0.37, 0.38), alu=(0.76, 0.77, 0.79), panel_grey=(0.80, 0.81, 0.81), led=(1.0, 0.95, 0.8))
asm = cq.Assembly(name='column_v2')
n = 0
for p in col.fixed_parts():
    if p.get('lift') or p['name'].startswith('WIFI'): continue        # coax is electrical's (check / render only)
    nm = p['name'].split(' (')[0].replace(' ', '_').replace('/', '_').replace('+', 'p').replace('-', 'm')
    asm.add(p['shape'], name=nm, color=cq.Color(*C.get(p['mat'], (0.7, 0.7, 0.7)))); n += 1
out = os.path.join(HERE, 'out', 'column_v2.step'); tmp = out + '.tmp'
asm.save(tmp, exportType='STEP'); os.replace(tmp, out)
print(out, n, 'parts', time.strftime('%Y-%m-%d %H:%M:%S'))
