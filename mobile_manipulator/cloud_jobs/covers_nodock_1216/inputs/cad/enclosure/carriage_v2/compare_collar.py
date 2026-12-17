"""renders/collar_tall_vs_short.png: TALL collar (dives into the lined base pocket) vs SHORT-collar fallback (collar ends at the belt line dz -62,
base deck closed round the column: visual mock, white slab). Same two views: front 3/4 lift HIGH, front 3/4 lift LOW.
The short version cannot use today's low stop: the lift's own gussets / tray reach dz -217.6 and would hit a closed deck, so its LOW view is at the
raised low stop bar 535 (gusset bottom + keel 25 over the deck) - that costs ~150 mm of floor reach."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
import cadquery as cq
import g2 as G, scene2 as SC, sleeve2 as S2, render2 as R2
OUT = R2.OUT
def tess(w): return SC.tess(w)
short_parts = {'CL': tess(S2.collar_side(False)), 'CR': tess(S2.mirror(S2.collar_side(False))), 'CB': tess(S2.collar_rear(False))}
# closed deck mock: fill the base well at deck level, leaving the column + 5 mm
deck = S2.box(-140.0, 399.0, -179.0, 179.0, G.DECK_TOP - 3.0, G.DECK_TOP).cut(S2.rrect(G.COL['x0'] - 5, G.COL['x1'] + 5, G.COL['hy'] + 5, G.COL['r'] + 5, 0, 400))
band_fill = S2.box(396.0, 402.5, -179.0, 179.0, 222.0, G.DECK_TOP - 3.0)
DECK = tess(deck); BANDF = tess(band_fill)
LOW_SHORT = G.L.WEB_BOT * -1 + G.DECK_TOP + 25.0 - 0.0
def items(bar, short):
    o = R2.robot(bar)
    if not short: return o
    S = SC.sleeve('B'); names = [p['name'].split()[0] for p in S['parts'] if not (p['name'].startswith('PL'))]
    o2 = []
    for it in o:
        o2.append(it)
    # replace the collar meshes: rebuild the list without CL/CR/CB, then add the short ones
    keep = []
    for it in o2:
        keep.append(it)
    return keep
def scene(bar, short):
    S = SC.sleeve('B'); o = []
    base = R2.robot(bar)
    # robot() appends sleeve parts in S['parts'] order after the mechanics; drop the collar items by matching their vertex arrays
    coll = {p['name'].split()[0]: p for p in S['parts']}
    ids = {id(None)}
    o = [it for it in base]
    if short:
        o = [it for it in o if not any(it['T'] is coll[k]['T'] for k in ('CL', 'CR', 'CB'))]
        o = [it for it in o if not (it.get('color') == R2.C['dgrey'])]                                   # no well dock
        for k, (P, T) in short_parts.items(): o.append(dict(P=P + [0, 0, bar], T=T, color=R2.C['tpu']))
        o.append(dict(P=DECK[0], T=DECK[1], color=R2.C['deck'])); o.append(dict(P=BANDF[0], T=BANDF[1], color=R2.C['grey']))
    return o
views = [('high', G.B_HIGH, G.B_HIGH), ('low', G.B_LOW, 535.0)]
tiles = []
for tag, bt, bs in views:
    for short, bar in ((False, bt), (True, bs)):
        fn = os.path.join(OUT, f'_cmp_{tag}_{"short" if short else "tall"}.png')
        R2.shot(scene(bar, short), fn, (1.0, -0.62, 0.30), size=(900, 1100), zoom=1.12, fov=16,
                bounds=[[-420, -420, 0], [420, 420, 1800]],
                labels=[('SHORT collar (closed deck mock)' if short else 'TALL collar (dives into the lined base pocket)'),
                        f'lift {tag.upper()}: crossbar top z {bar:.0f}' + (' (raised low stop: -150 mm floor reach)' if short and tag == 'low' else '')])
        tiles.append(fn)
W, H = 900, 1100; im = Image.new('RGB', (2 * W, 2 * H), (221, 221, 221))
for i, fn in enumerate(tiles):
    im.paste(Image.open(fn), ((i % 2) * W, (i // 2) * H)); os.remove(fn)
im.save(os.path.join(OUT, 'collar_tall_vs_short.png')); print(os.path.join(OUT, 'collar_tall_vs_short.png'))
