"""FROZEN export of base_v2 (for the Onshape port): one STEP per made part (robot frame, as installed), DXF of every flat sheet part (top face),
standoffs + screws STEP, a combined assembly STEP, and out/frozen/parts.json (name, material, process, bbox, volume). -> out/frozen/"""
import os, json
import cadquery as cq, enclosure as EN, enc_params as EP
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'frozen'); os.makedirs(OUT, exist_ok=True)
def slug(n): return ''.join(c if c.isalnum() else '_' for c in n.split(' (')[0]).strip('_')
def main():
    rows = []; asm = cq.Assembly(name='base_v2')
    for p in EN.parts():
        s = p['shape']; f = slug(p['name']); cq.exporters.export(cq.Workplane(obj=s), os.path.join(OUT, f + '.step'))
        bb = s.BoundingBox(); r = dict(name=p['name'], file=f + '.step', mat=p['mat'], bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], vol_cm3=round(s.Volume() / 1000, 2), valid=s.isValid())
        if p['mat'] == 'SHEET':                                   # flat 3 mm sheet: DXF of the top face
            top = cq.Workplane(obj=s).faces('>Z').val(); w = cq.Workplane('XY').add(top).toPending()
            sec = cq.Workplane(obj=s).section(bb.zmax - 0.5); cq.exporters.export(sec, os.path.join(OUT, f + '.dxf')); r['dxf'] = f + '.dxf'
        rgb = (215, 217, 220) if p['name'].startswith(('BF', 'BM', 'BR')) else (238, 238, 235)      # user palette 2026-11-30 (APPEARANCE.md)
        r['rgb'] = list(rgb); rows.append(r); asm.add(s, name=f, color=cq.Color(*[c / 255 for c in rgb])); print(r, flush=True)
    hw = EN.hardware(); hc = cq.Compound.makeCompound([h['shape'] for h in hw]); cq.exporters.export(cq.Workplane(obj=hc), os.path.join(OUT, 'hardware_standoffs_screws.step'))
    asm.add(hc, name='hardware', color=cq.Color(175 / 255, 177 / 255, 180 / 255)); asm.save(os.path.join(OUT, 'base_v2_assembly.step'))
    json.dump(dict(parts=rows, studs=[dict(x=x, y=y, role=r_, note=n) for x, y, r_, n in EP.studs()], dome=EP.DOME, seam_lock=EP.SEAM_LOCK,
                   vents=EP.VENT_FIELDS, dock_window=dict(EP.DOCK_SHOES, steps=None), rod_top_below_nut=EP.E['rod_top_below_nut']),
              open(os.path.join(OUT, 'parts.json'), 'w'), indent=1, default=str)
if __name__ == '__main__': main()
