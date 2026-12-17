"""r6, plan 2: bent shape of every moving cable loop, all joints. Run: python rod_joints.py J5L J4X J3 J2 J1 J5X J6X"""
import sys,math,numpy as np,time; from rod3d import *
X3,Z3,X4,Z4,X5,Z2=264.,162.2,509.,292.2,595.,162.2
AX={1:((0,0,0),(0,0,1)),2:((0,0,Z2),(0,-1,0)),3:((X3,0,Z3),(0,-1,0)),4:((X4,0,Z4),(0,-1,0)),5:((X5,0,0),(0,0,1)),6:((0,0,Z4),(1,0,0))}
Y=(0,1,0); dirv=lambda deg:(math.cos(math.radians(deg)),0,math.sin(math.radians(deg)))
# link 3 inside: bottom web, top web, J4 motor, walls
L3=[(364,505,-44,41,248.2,251.4),(240,477,-41,46,331.4,336.2),((X4,31.4,Z4),Y,38.,31.2),(220,553,-44.2,-41,248,336),(220,553,40.9,45.6,248,336)]
L4=[(555,559.8,-56,-20,247,322),(555,559.8,0,67,247,322),(555,559.8,-20,0,247,306),((X5,0,264.),(0,0,1),28.5,26.)]
def rep(n,rows,sh=None):
    w=worst(rows); print(f'{n}: min R {w["minR"]}, min clearance {w["minclr"]}, stretch {w["stretch"]}',flush=True); return w
if __name__=='__main__':
    t0=time.time()
    for k in sys.argv[1:]:
        if k=='J5L':
            for L in (155,165,175):
                r,s=solve((X4-115,-20,Z4+34),dirv(-40),(523.9,-19,313.8),(.966,.259,0),L,AX[4],list(np.linspace(-100,92,17)),L3,L4,d=6.2); rep(f'J5 lead over J4, free {L}',r)
        if k=='J4X':
            best=[]
            for pa,ta,nm in (((500,-20,259),(1,0,0),'A4 lid'),((450,-25,262),(1,0,0),'lid, 50 back'),((394,-28,322),dirv(-40),'top web beside the J5 lead')):
                for pb,tb,nb in (((566,45,255),(0,.5,.85),'B4p front outboard'),((566,-40,262),(.3,0,.95),'web front inboard, up'),((545,-38,262),(0.2,0,-1),'web rear inboard, down')):
                    for L in (110,150,190,230):
                        if L<np.linalg.norm(np.subtract(pa,pb)): continue
                        r,s=solve(pa,ta,pb,tb,L,AX[4],list(np.linspace(-100,92,13)),L3,L4,d=6.2,N=40); w=worst(r); best.append((w['minR'][0],w['minclr'][0],nm,nb,L,w))
            for b in sorted(best,key=lambda b:-min(b[0]/25,(b[1]+3)/3))[:6]: print(b)
    print(round(time.time()-t0),'s')
