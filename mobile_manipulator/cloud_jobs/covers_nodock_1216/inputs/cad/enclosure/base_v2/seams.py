"""Close-ups of every seam on the base enclosure, BEFORE (cache/enc_before_smooth.pkl) and AFTER (current model): band seams (sides,
front, rear), deck shadow lines (dome / wing, deck / band), dome, vents, rear opening. -> renders/seam_<n>_before/after.png + renders/seam_sheet.png"""
import os, pickle
import numpy as np
import render as R, mesh as M
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'renders')
W = (238/255, 238/255, 235/255); G = (215/255, 217/255, 220/255)                     # user palette 2026-11-30: white covers, light-grey band
SPOTS = [('side seam x 150 (left)', (150, 322, 150), (0.25, 1.0, 0.35), 70),
         ('side seam x -150 (left)', (-150, 322, 200), (0.25, 1.0, 0.45), 70),
         ('front seam y 0 (in the dip)', (403, 0, 160), (1.0, 0.25, 0.4), 70),
         ('rear seam y 0 (lintel)', (-403, 0, 240), (-1.0, 0.3, 0.5), 70),
         ('dome toe / wing shadow line', (-250, 169, 300), (-0.3, 0.7, 0.8), 60),
         ('dome front corner at the well', (-142, 168, 300), (0.6, 0.6, 0.8), 45),
         ('dome rear face flush with the deck edge', (-370, 160, 330), (-1.0, 0.5, 0.45), 70),
         ('brake-resistor vents (right side)', (150, -323, 120), (0.3, -1.0, 0.25), 80),
         ('deck / band shadow line, front corner', (350, 285, 290), (0.6, 0.5, 0.8), 60),
         ('rear opening corner', (-403, 100, 160), (-1.0, 0.5, 0.35), 60)]
def items(E, c, r):
    o = []
    for e in E:
        if e['key'] == 'steel': continue
        P = e['P'].astype(float); m = np.all(np.abs(P[e['T']].mean(1) - c) < r * 1.4, axis=1)
        if m.any(): o.append(dict(P=P, T=e['T'][m], color=G if e['key'] == 'band' else W if e['key'] in ('deck', 'dome') else (0.35, 0.35, 0.35)))
    return o
def main():
    B = pickle.load(open(os.path.join(HERE, 'cache', 'enc_before_smooth.pkl'), 'rb')); A = M.enc()
    from PIL import Image
    tiles = []
    for k, (name, c, d, r) in enumerate(SPOTS, 1):
        c = np.array(c, float); bb = [list(c - r), list(c + r)]
        for tag, E in (('before', B), ('after', A)):                 # 'before' = the last verified (11-27) model
            p = f'{OUT}/seam_{k}_{tag}.png'; R.shot(items(E, c, r), p, d, size=(640, 520), zoom=1.0, bounds=bb, labels=[f'{tag.upper()}: {name}'])
        tiles.append(k)
    S = Image.new('RGB', (1280, 520 * len(tiles)), (255, 255, 255))
    for i, k in enumerate(tiles):
        S.paste(Image.open(f'{OUT}/seam_{k}_before.png'), (0, 520 * i)); S.paste(Image.open(f'{OUT}/seam_{k}_after.png'), (640, 520 * i))
    S.save(f'{OUT}/seam_sheet.png'); print(f'{OUT}/seam_sheet.png')
if __name__ == '__main__': main()
