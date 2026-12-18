"""After kicad-cli DRC: delete the GND stitch vias DRC calls dangling (pockets enclosed by tracks on both layers).
Text edit of the KiCad 10 file (KiCad 9 pcbnew cannot load it). Plain python3."""
import re
B = 'hub.kicad_pcb'; rpt = open('drc.rpt').read()
pts = set()
for blk in rpt.split('\n[')[1:]:
    if blk.startswith('via_dangling'):
        for x, y in re.findall(r'@\(([\d.]+) mm, ([\d.]+) mm\): Via \[GND\]', blk): pts.add((round(float(x), 3), round(float(y), 3)))
txt = open(B).read(); out = []; i = 0; n = 0
for m in re.finditer(r'\n\t\(via\n', txt):
    if m.start() < i: continue
    k = m.start() + 2; depth = 0; e = k
    while True:
        c = txt[e]; depth += (c == '(') - (c == ')'); e += 1
        if depth == 0: break
    blk = txt[k:e]; a = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', blk)
    if '(net "GND")' in blk and (round(float(a.group(1)), 3), round(float(a.group(2)), 3)) in pts:
        out.append(txt[i:m.start()]); i = e; n += 1
out.append(txt[i:]); open(B, 'w').write(''.join(out)); print('pruned', n, 'of', len(pts), 'dangling GND vias')
