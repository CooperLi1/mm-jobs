"""Slide-on sweep (dock rev 1.2, MECHANICAL_REQUESTS item 7): each band segment, moved out in y by 40 / 15 / 6 / 2 / 0 mm (its slide-on
direction: L pieces +y, R pieces -y), must not intersect the bolted guide-shoe stacks. -> out/slide_sweep.json"""
import os, json
import cadquery as cq, enclosure as EN
HERE = os.path.dirname(os.path.abspath(__file__))
def main():
    sh = EN.dock_shoes(); res = {}
    for n, w in EN.segments(EN.band_full()):
        s = w.val(); sy = 1 if '-L' in n else -1; r = {}
        for d in (40.0, 15.0, 6.0, 2.0, 0.0):
            m = s.translate(cq.Vector(0, sy * d, 0)); v = 0.0
            for k in sh:
                bb, kb = m.BoundingBox(), k.BoundingBox()
                if bb.xmax < kb.xmin or kb.xmax < bb.xmin or bb.ymax < kb.ymin or kb.ymax < bb.ymin: continue
                v += m.intersect(k).Volume()
            r[f'{d:g}'] = round(v, 3)
        res[n] = r; print(n, r, flush=True)
    json.dump(dict(shoes='electrical/dock/out/robot_side/guide_shoe_stack_L/R.step', overlap_mm3=res, ok=all(v < 0.01 for r in res.values() for v in r.values())),
              open(os.path.join(HERE, 'out', 'slide_sweep.json'), 'w'), indent=1)
if __name__ == '__main__': main()
