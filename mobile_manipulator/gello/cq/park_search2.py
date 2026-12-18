"""PARK with the tool line pointing DOWN (J2 + J3 + J4 = -90, like rev2): the D-guard front post lies horizontal at the bottom."""
import sys; sys.argv = sys.argv[:1]
import leader_arm as LA, cadquery as cq
zbar = LA.ZB - 4.0 - LA.FS / 2 - 1.0
def wp(p, loc): v = cq.Vertex.makeVertex(*p).moved(loc); return tuple(round(c) for c in (v.X, v.Y, v.Z))
xo = LA.XF + LA.FS / 2
res = []
for j2 in range(0, 184, 5):
    for j3 in range(-175, -9, 5):
        j4 = -90 - (j2 + j3)
        if not (-93 <= j4 <= 83): continue
        L = LA.pose_locs({'J2': j2, 'J3': j3, 'J4': j4})
        p_top = wp((LA.XS + xo, 0, LA.ZJ4 + LA.FS / 2), L[6]); p_bot = wp((LA.XS + xo, 0, LA.ZJ4 + zbar - LA.FS / 2), L[6])
        nk = wp((LA.XS + LA.XB, 0, LA.ZJ4 + LA.ZB - 12), L[6])     # nunchuk cable end
        j3o = wp(LA.J['J3']['O'], L[2]); j4o = wp(LA.J['J4']['O'], L[3])
        lowest = min(p_top[2], p_bot[2], nk[2])
        if lowest < LA.Z_MOUNT + 25 or min(p_top[0], p_bot[0], nk[0]) < 40 or j3o[2] < 80: continue
        res.append((max(p_top[0], p_bot[0], nk[0]), j2, j3, j4, 'post', p_top, p_bot, 'nk', nk, 'J4', j4o))
res.sort()
for r in res[:15]: print(r)
