"""3-D bent-shape check for a cable loop over one joint (numpy/scipy, no CAD). Inextensible rod, clamped tangents at both ties, minimum bending energy,
penalty contact against simple obstacles (boxes / cylinders) fixed to either link. Warm-started through the joint range (both ways).
solve(pa, ta, pb, tb, L, joint axis (c, a), qs, obsA, obsB, d) -> rows (q, min R, min clearance). ta / tb point ALONG the cable from a to b."""
import numpy as np
from scipy.optimize import minimize
KC=(2.,20.,80.); MAXIT=1500                        # quick search: rod3d.KC=(5.,40.); rod3d.MAXIT=300
def Rm(a,deg):
    a=np.asarray(a,float)/np.linalg.norm(a); t=np.radians(deg); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def sd_box(p,b):
    lo,hi=np.array(b[0::2],float),np.array(b[1::2],float); c,h=(lo+hi)/2,(hi-lo)/2; q=p-c; e=np.abs(q)-h; o=np.maximum(e,0); n=np.linalg.norm(o,axis=1); s=np.sign(q)
    k=np.argmax(e,1); ins=np.zeros_like(p); ins[np.arange(len(p)),k]=s[np.arange(len(p)),k]
    out=n>1e-9; g=np.where(out[:,None],o*s/np.maximum(n,1e-9)[:,None],ins); return np.where(out,n,e.max(1)),g
def sd_cyl(p,c):                                   # (point, axis unit, r, half length): solid cylinder
    p0,a,r,h=np.array(c[0],float),np.array(c[1],float),c[2],c[3]; v=p-p0; z=v@a; rad=v-z[:,None]*a; rr=np.linalg.norm(rad,axis=1); er=rad/np.maximum(rr,1e-9)[:,None]; ea=np.sign(z)[:,None]*a
    e=np.stack([rr-r,np.abs(z)-h],1); o=np.maximum(e,0); n=np.linalg.norm(o,axis=1); out=n>1e-9
    g=np.where(out[:,None],(o[:,[0]]*er+o[:,[1]]*ea)/np.maximum(n,1e-9)[:,None],np.where((e[:,0]>e[:,1])[:,None],er,ea)); return np.where(out,n,e.max(1)),g
def sd_ring(p,o):                                   # (cx, cy, r) vertical wall seen from inside
    v=p-np.array([o[0],o[1],0.]); v[:,2]=0; r=np.linalg.norm(v,axis=1); return o[2]-r,-v/np.maximum(r,1e-9)[:,None]
def sd_ring2(p,o):                                  # (cx,cy,W,a,b,W2,0): wall r W for angle a..b deg, W2 elsewhere, 20 deg ramps
    v=p-np.array([o[0],o[1],0.]); v[:,2]=0; r=np.linalg.norm(v,axis=1); m=(o[3]+o[4])/2; t=np.abs((np.degrees(np.arctan2(v[:,1],v[:,0]))-m+180)%360-180)-(o[4]-o[3])/2
    w=o[2]+(o[5]-o[2])*np.clip(t/20,0,1); return w-r,-v/np.maximum(r,1e-9)[:,None]
def clr(p,O):
    d=np.full(len(p),1e9); g=np.zeros_like(p)
    for o in O:
        f,gg=sd_ring(p,o) if len(o)==3 else sd_ring2(p,o) if len(o)==7 else (sd_box if len(o)==6 else sd_cyl)(p,o); k=f<d; d[k]=f[k]; g[k]=gg[k]
    return d,g
def solve(pa,ta,pb,tb,L,ax,qs,obsA=(),obsB=(),d=6.2,N=48,init=None,plane=None,verbose=False,Rmin=25.0):
    c,a=np.asarray(ax[0],float),np.asarray(ax[1],float); pa,ta,pb,tb=[np.asarray(v,float) for v in (pa,ta,pb,tb)]; ta=ta/np.linalg.norm(ta); tb=tb/np.linalg.norm(tb); h=L/(N-1); rows=[]; shapes={}
    def run(q,x0):
        R=Rm(a,q); P,T=R@(pb-c)+c,R@tb; fix=np.array([pa,pa+h*ta,P-h*T,P])
        def full(z): return np.vstack([fix[:2],z.reshape(-1,3),fix[2:]])
        def E(z,kc):
            x=full(z); G=np.zeros_like(x)
            b=x[:-2]-2*x[1:-1]+x[2:]; kb=1.0/h**3*400; e=.5*kb*(b**2).sum(); G[:-2]+=kb*b; G[1:-1]-=2*kb*b; G[2:]+=kb*b
            s=x[1:]-x[:-1]; l=np.linalg.norm(s,axis=1); ks=60.0; e+=.5*ks*((l-h)**2).sum(); f=(ks*(l-h)/l)[:,None]*s; G[1:]+=f; G[:-1]-=f
            for O,Rr in ((obsA,None),(obsB,R)):
                if not O: continue
                y=x if Rr is None else (x-c)@Rr+c
                dd,g=clr(y,O); pen=np.minimum(dd-d/2-.5,0); pen[:2]=0; pen[-2:]=0; e+=.5*kc*(pen**2).sum(); gg=(kc*pen)[:,None]*g; G+=gg if Rr is None else gg@Rr.T
            if plane is not None: e+=.5*50*((x[:,1]-plane)**2).sum(); G[:,1]+=50*(x[:,1]-plane)
            return e,G[2:-2].ravel()
        z=x0[2:-2].ravel()
        for kc in KC: z=minimize(E,z,args=(kc,),jac=True,method='L-BFGS-B',options=dict(maxiter=MAXIT,maxcor=30,ftol=1e-12,gtol=1e-5)).x
        x=full(z); s=x[1:]-x[:-1]; l=np.linalg.norm(s,axis=1); u=s/l[:,None]; th=np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1)); rad=h/np.maximum(th,1e-6)
        rad=1/np.convolve(1/rad,np.ones(3)/3,'same'); cl=1e9
        for O,Rr in ((obsA,None),(obsB,R)):
            if O: cl=min(cl,(clr(x if Rr is None else (x-c)@Rr+c,O)[0][3:-3]-d/2).min())
        return x,rad[1:-1].min(),cl,l.sum()/L
    qs=sorted(qs); k0=int(np.argmin(np.abs(np.array(qs))))
    if init is None:
        t=np.linspace(0,1,N)[:,None]; init=pa*(1-t)+pb*t+(4*t*(1-t))*(ta-tb)*L*.15
    else:
        I=np.asarray(init,float); cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(I,axis=0),axis=1))]; t=np.linspace(0,cum[-1],N); init=np.stack([np.interp(t,cum,I[:,i]) for i in range(3)],1)
    for seq in (range(k0,len(qs)),range(k0,-1,-1)):
        x=init
        for k in seq:
            if qs[k] in shapes and k==k0: x=shapes[qs[k]]; continue
            x,r,cl,st=run(qs[k],x); shapes[qs[k]]=x; rows.append((qs[k],round(float(r),1),round(float(cl),1),round(float(st),3)))
            if verbose: print(rows[-1])
    return sorted(rows),shapes
def worst(rows): return dict(minR=min((r[1],r[0]) for r in rows),minclr=min((r[2],r[0]) for r in rows),stretch=max((r[3],r[0]) for r in rows))
if __name__=='__main__':
    # validation: J5 lead (planar elastica result 28.6 at tie (-115,+34), heading 40 deg down, free 165)
    import math,time; X4,Z4=509.,292.2; t0=time.time(); import io,contextlib,os
    h=math.radians(-40); pa=(X4-115,-20,Z4+34); ta=(math.cos(h),0,math.sin(h))
    import re; s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'j4_cross_elastica.py')).read(); print('\n'.join(s.split('\n')[:30]))
