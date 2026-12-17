"""V2 arm shoulder hat B0 + J1 motor (cad/v2_arm_r14/arm_v2b.py l.95-101, J1 6248 stand-in), as surface points in the carriage frame (bar top z 0), both sides.
Square corners where the sheet has R8/R12 (conservative). J1 leads not modelled (no route in the arm source)."""
import numpy as np
def box_pts(x0,x1,y0,y1,z0,z1,h=1.5):
    g=lambda a,b: np.linspace(a,b,max(2,int((b-a)/h)+1))
    X,Y,Z=g(x0,x1),g(y0,y1),g(z0,z1); P=[]
    for zz in (z0,z1): P+= [(x,y,zz) for x in X for y in Y]
    for yy in (y0,y1): P+= [(x,yy,z) for x in X for z in Z]
    for xx in (x0,x1): P+= [(xx,y,z) for y in Y for z in Z]
    return np.array(P,float)
def cyl_pts(d,z0,z1,h=1.5):
    r=d/2; a=np.linspace(0,2*np.pi,int(np.pi*d/h)+1); z=np.linspace(z0,z1,max(2,int((z1-z0)/h)+1))
    P=[(r*np.cos(t),r*np.sin(t),zz) for t in a for zz in z]
    for zz in (z0,z1):
        for rr in np.arange(0,r,h): P+=[(rr*np.cos(t),rr*np.sin(t),zz) for t in a]
    return np.array(P,float)
def b0j1(grow=0.0):
    g=grow; T=3.18; Z=50.0
    P=[box_pts(-50-g,50+g,-48-g,48+g,Z-T-g,Z+g), box_pts(-40-g,40+g,-80-g,80+g,-g,T+g)]
    for a,b in ((44.82,48),(-48,-44.82)): P.append(box_pts(-50-g,50+g,a-g,b+g,0,Z))
    o=Z-T+21.75; P += [cyl_pts(76+2*g,o-62.5,o-21.75), cyl_pts(61+2*g,o-21.75,o+g)]
    return np.vstack(P)
J=np.array([299.0,238.0,0.0])
def placed(grow=0.0):
    Q=b0j1(grow); return np.vstack([(Q+J)*[1,q,1] for q in (1,-1)])
