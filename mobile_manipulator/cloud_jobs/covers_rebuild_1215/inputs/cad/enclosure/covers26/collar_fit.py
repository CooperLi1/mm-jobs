"""Collar from behind, carriage raised above tier 1 (tiers 2 and 3 off): against the fixed lift, C4 brackets and tier 1. Prints the bar heights that work."""
import numpy as np, ctx, column, carriage
from light import thin, box6
c=carriage.collar(); b=np.array(c.bb); T=column.tier(0); L=[(n,thin(ctx.sample(P,t,3.0),2.0)) for n,m,P,t in ctx.lift() if not m]+[(n,thin(ctx.sample(*column._mesh(n),3.0),2.0)) for n in ('C4 crown','C2f')]
r=np.random.default_rng(1); tb=np.array(T.bb); q=r.uniform(tb[::2],tb[1::2],(600000,3)); L.append(('tier_1',q[T.inside(q.copy())]))
for bar in (830.,860.,900.,950.,1000.,1050.,1100.,1150.):
    H={}
    for o in [np.array([-t,0,-33.5]) for t in np.arange(0,360,4.0)]+[np.array([0,0,-z]) for z in range(0,34)]:
        for n,Q in L:
            p=Q-o-[0,0,bar]; p=p[((p>b[::2])&(p<b[1::2])).all(1)]
            if len(p):
                h=c.inside(p.copy())
                if h.any(): H.setdefault(n[:40],[0,None]); H[n[:40]][0]+=int(h.sum()); H[n[:40]][1]=box6(Q[((Q-o-[0,0,bar]>b[::2])&(Q-o-[0,0,bar]<b[1::2])).all(1)][h])
    print('bar',bar,H or 'CLEAR',flush=True)
