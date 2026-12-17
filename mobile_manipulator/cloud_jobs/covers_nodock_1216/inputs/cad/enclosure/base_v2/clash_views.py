"""Close-ups of every interference found by asm.py check: BEFORE (out/interference_before.json + cache/enc_before.pkl) and AFTER (current model).
    <cqw venv>/bin/python clash_views.py   -> renders/clash_<n>_before.png / _after.png + renders/clash_sheet.png"""
import os, sys, json, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'renders'); C = os.path.join(HERE, 'cache')
import render as R, mesh as M
GC = dict(base=(0.36, 0.40, 0.46), wheels=(0.14, 0.15, 0.16), lift_fixed=(0.70, 0.71, 0.73), lift_moving=(0.60, 0.48, 0.40), arms=(0.22, 0.23, 0.25), sleeve=(0.85, 0.55, 0.30), column=(0.55, 0.60, 0.70))
def crop(P, T, c, r):
    m = np.all(np.abs(P[T].mean(1) - c) < r, axis=1); return T[m]
def scene(enc, c, r=90.0):
    its = []
    for e in enc:
        T = crop(e['P'].astype(float), e['T'], c, r)
        if len(T): its.append(dict(P=e['P'].astype(float), T=T, color=(0.93, 0.90, 0.60) if e['key'] in ('band', 'deck', 'dome') else (0.25, 0.25, 0.25)))
    for g, (P, T) in M.mech().items():
        T2 = crop(P, T, c, r)
        if len(T2): its.append(dict(P=P, T=T2, color=GC.get(g, (0.5, 0.5, 0.5))))
    return its
def main():
    before = json.load(open(f'{HERE}/out/interference_before.json'))['clashes']
    after = json.load(open(f'{HERE}/out/interference.json'))['clashes']
    eb = pickle.load(open(f'{C}/enc_before.pkl', 'rb')); ea = M.enc()
    seen = []; tiles = []
    for k, c in enumerate(before):
        p = np.array(c['at'], float)
        if any(np.linalg.norm(p - q) < 40 for q in seen): continue
        seen.append(p); b = [[*(p - 90)], [*(p + 90)]]; d = (1.0, -0.8, 0.7) if p[1] < 0 else (1.0, 0.8, 0.7)
        if p[0] < -200: d = (-d[0], d[1], d[2])
        lab = f"{c['part']} x {c['group']}: {c['vol_mm3']} mm3 at {c['at']}"
        if len(seen) > 8: break
        R.shot(scene(eb, p), f'{OUT}/clash_{len(seen)}_before.png', d, size=(700, 600), zoom=1.0, bounds=b, labels=['BEFORE', lab], ground=False)
        still = [a for a in after if a['at'] and np.linalg.norm(np.array(a['at']) - p) < 60]
        R.shot(scene(ea, p), f'{OUT}/clash_{len(seen)}_after.png', d, size=(700, 600), zoom=1.0, bounds=b, labels=['AFTER', 'clash gone' if not still else f'STILL {len(still)} clash(es)'], ground=False)
        tiles.append(len(seen))
    from PIL import Image
    if tiles:
        S = Image.new('RGB', (1400, 600 * len(tiles)), (255, 255, 255))
        for i, n in enumerate(tiles):
            S.paste(Image.open(f'{OUT}/clash_{n}_before.png'), (0, 600 * i)); S.paste(Image.open(f'{OUT}/clash_{n}_after.png'), (700, 600 * i))
        S.save(f'{OUT}/clash_sheet.png'); print(f'{OUT}/clash_sheet.png', len(tiles), 'locations')
if __name__ == '__main__': main()
