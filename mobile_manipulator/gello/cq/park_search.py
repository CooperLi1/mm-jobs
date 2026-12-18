"""Find PARK for rev3: tool line level (J2 + J3 + J4 = 0) so the Nunchuk hangs upright; D-guard bottom bar low, ahead of the base."""
import sys; sys.argv = sys.argv[:1]
import leader_arm as LA, cadquery as cq
zbar = LA.ZB - 4.0 - LA.FS / 2 - 1.0; x0, x1 = LA.XB + 6.0, LA.XF + LA.FS / 2
def wp(p, loc): v = cq.Vertex.makeVertex(*p).moved(loc); return (v.X, v.Y, v.Z)
res = []
for j2 in range(0, 184, 5):
    for j3 in range(-175, -9, 5):
        j4 = -(j2 + j3)
        if not (-93 <= j4 <= 83): continue
        L = LA.pose_locs({'J2': j2, 'J3': j3, 'J4': j4})
        b0 = wp((LA.XS + x0, 0, LA.ZJ4 + zbar - LA.FS / 2), L[6]); b1 = wp((LA.XS + x1, 0, LA.ZJ4 + zbar - LA.FS / 2), L[6])
        j3o = wp(LA.J['J3']['O'], L[2]); j4o = wp(LA.J['J4']['O'], L[3])
        # bar bottom above the foot (Z_MOUNT) by 30..110, whole bar ahead of the base walls/ribs (x > 60), elbow above the base
        if b0[0] < 40 or not (LA.Z_MOUNT + 30 < b0[2] < LA.Z_MOUNT + 320): continue
        if j3o[2] < 80 or j4o[2] < b0[2] + 120: continue
        res.append((round(b1[0] - 0, 0), j2, j3, j4, [round(v) for v in b0], [round(v) for v in j3o], [round(v) for v in j4o]))
res.sort()
for r in res[:25]: print(r)
print(len(res))
