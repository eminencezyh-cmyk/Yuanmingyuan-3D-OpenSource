"""Stone-carving and assembly tools for Yuanyingguan. Inherited moulding profiles
are shared with the Haiyantang study and included locally for portability.
Distances in metres, positive face depth d is -local y.
"""
import math, random
from math import pi,tau,sin,cos,atan2,sqrt
from functools import partial
from mathutils import Vector as V
import common as g
from common import (stone, lite, deep, grey, wall, inset, teal, jade, roof,
                    tile, tile2, gold, bronze, oxide, patina, dark, shadow, eye,
                    glass, pane, wood, redwood, brick, slate, limestone,
                    marble, rose, bronzelight, cream, umber, celadon,
                    timber, copper, eavegold)
from common import (add, cube, prism, frieze, skin, lathe, cyl, line, rod, orb,
                    stripe, lerp, group, flush, frame)
# Plan u east, v north measured from the front of the two end bays.
# The frame passed to set_piece is centred at the bottom of the dressed face.
PLAZA=4.50
X0=-34.
END=13.80
RETURN=6.94
CENTRE=5.27
BACK=20.15
SIDE=19.45
BAY=(END+RETURN)*.5
ROOM=6.208
WING=8.09
WING_END=12.474
REAR_IN=18.21
SOUTH_IN=1.49
MID_IN=6.548
FLOOR=.54
CEILING=5.78
CORNICE=6.98
WINDOW_SILL=1.01
GATE_AXIS=4.665
SHAFT_AXIS=2.793
TOWER_V=3.41
_CACHE={}
_PARTS=[]
def clear():
    _CACHE.clear()
    _PARTS.clear()
    frame()
def place(key,name,fn,u=0,v=0,z=0,a=0,bev=0):
    """One physically modelled piece per prototype, linked replicas and local join origins."""
    if key in _CACHE:
        ob=_CACHE[key].copy()
        g.col.objects.link(ob)
        ob.name=name
    else:
        if g.pts: raise ValueError('geometry still pending before '+name)
        frame()
        fn()
        frame()
        ob=flush(name,bev)
        if ob is None: raise ValueError('empty piece '+name)
        if bev:
            mod=ob.modifiers[-1]
            mod.segments=1
            mod.angle_limit=.86
            mod.use_clamp_overlap=True
        _CACHE[key]=ob
    ob.location=(X0-v,u,PLAZA+z)
    ob.rotation_euler[2]=pi*.5+a
    _PARTS.append(ob)
    return ob
def at(key,name,fn,face,x=0,d=0,z=0,bev=0):
    u,v,t=face
    return place(key,name,fn,u+x*cos(t)+d*sin(t),v+x*sin(t)-d*cos(t),z,t,bev)
def cornice(x,d,z,w,steps,m=stone):
    """Solid shaped trim. Section is height, width adjustment per side, front projection."""
    rings=[]
    for h,di,p in steps:
        rings.append([(x+sx*(w*.5+di),-d-u,z+h) for sx,u in ((-1,p),(1,p),(1,-.046),(-1,-.046))])
    skin(rings,m,True,True,False)
def capsule(path,rad,m,n=8):
    line(path,rad,m,n)
def bezier3(ctrl,n=8):
    p=[V(pt) for pt in ctrl]
    return [p[0]*(1-t)**3+p[1]*(3*t*(1-t)**2)+p[2]*(3*t*t*(1-t))+p[3]*(t*t*t) for t in (i/n for i in range(n+1))]
def block(x,d,z,w,th,h,m=stone):
    cube(x,-d,z,w,th,h,m)
def plate(poly,d,th,m):
    frieze(poly,-d,th,m)
def clean(poly):
    res=[]
    for x,z in poly:
        if not res or (x-res[-1][0])**2+(z-res[-1][1])**2>1.e-12:res.append((x,z))
    if len(res)>2 and abs(res[0][0]-res[-1][0])+abs(res[0][1]-res[-1][1])<1.e-6:res.pop()
    return res
def bez(p0,p1,p2,p3,n=8):
    ax,az=p0;bx,bz=p1;cx,cz=p2;dx,dz=p3
    return [((1-u)**3*ax+3*u*(1-u)**2*bx+3*u*u*(1-u)*cx+u**3*dx,
             (1-u)**3*az+3*u*(1-u)**2*bz+3*u*u*(1-u)*cz+u**3*dz)
            for u in [i/n for i in range(n+1)]]
def route(ctrl,n=7):
    n=max(n,round(n*1.13))
    return clean([q for i in range(0,len(ctrl)-3,3) for q in bez(*ctrl[i:i+4],n)])
def mirrorhalf(p):
    """Half-outline, with first and last points on the vertical axis."""
    return clean(p+[(-x,z) for x,z in p[-2:0:-1]])
def move(poly,x=0,z=0,sx=1,sz=None):
    sz=sx if sz is None else sz
    return [(x+a*sx,z+b*sz) for a,b in poly]
def oval(x,z,rx,rz,n=28,a=0,b=tau):
    return clean([(x+rx*cos(a+(b-a)*i/n),z+rz*sin(a+(b-a)*i/n)) for i in range(n+1)])
def corner(x,z,w,h,k=0):
    a=w*.5;b=h*.5;k=min(k,a*.95,b*.95)
    return clean([(x-a+k,z-b),(x+a-k,z-b),(x+a,z-b+k),(x+a,z+b-k),
                  (x+a-k,z+b),(x-a+k,z+b),(x-a,z+b-k),(x-a,z-b+k)])
# Bed and crown of a classical moulding. Cross sections are drawn from their
# backing toward the visible fillet. Type 's' is a double-sloped ogee.
def roll(path,d,w,m=lite,h=None,profile='b',closed=False,smooth=False,scale=None):
    p=clean(path)
    h=w*.67 if h is None else h
    if len(p)<2:return
    if profile=='b':pr=[(-.5,0),(.5,0),(.5,.63),(.30,1),(-.30,1),(-.5,.63)]
    elif profile=='s':pr=[(-.5,0),(.5,0),(.5,.5),(.405,.5),(.405,.63),(.16,.69),(-.105,1),(-.28,.93),(-.382,.65),(-.50,.62)]
    elif profile=='t':pr=[(-.5,0),(.5,0),(0,1)]
    elif profile=='r':pr=[(-.5,0),(.5,0),(.36,.75),(0,1),(-.36,.75)]
    elif profile=='q':pr=[(-.5,0),(.5,0),(.5,1),(-.5,1)]
    else:pr=profile
    pr=[(u,(-.247 if closed else -.312) if v==0 else v) for u,v in pr]
    ring=[];n=len(p)
    for i,(x,z) in enumerate(p):
        v0=p[(i-1)%n] if i or closed else p[0]
        v1=p[(i+1)%n] if i<n-1 or closed else p[-1]
        a=x-v0[0];b=z-v0[1];c=v1[0]-x;e=v1[1]-z
        u=math.hypot(a,b);v=math.hypot(c,e)
        if u<1e-7:a,b,u=c,e,v
        if v<1e-7:c,e,v=a,b,u
        a/=u;b/=u;c/=v;e/=v
        div=max(.42,1+a*c+b*e)
        nx=-(b+e)/div;nz=(a+c)/div
        k=1 if scale is None else scale(i/(n-1))
        ring.append([(x+nx*o*w*k,-d-r*h*k,z+nz*o*w*k) for o,r in pr])
    if not closed:
        skin(ring,m,True,True,smooth)
    else:
        cnt=len(pr)
        fs=[(i*cnt+j,i*cnt+(j+1)%cnt,((i+1)%n)*cnt+(j+1)%cnt,((i+1)%n)*cnt+j) for i in range(n) for j in range(cnt)]
        add([p for r in ring for p in r],fs,m,smooth)
def contour(p,d,w,m=stone,h=None,s='b'):
    roll(p,d,w,m,h,s,True)
def border(x,d,z,w,h,wid,m=lite,k=0,prof='b'):
    contour(corner(x,z,w,h,k),d,wid,m,None,prof)
def scroll(x,d,z,w,h,r,m=lite,rev=1,start=0,turns=1.08,n=19,k=.67):
    # Tapered stepped scroll. Visible faces are chamfered, not round tubes.
    p=[]
    n=round(n*(1.31 if w>.16 else 1.07))
    for i in range(n+1):
        t=i/n;a=start+tau*t*turns;l=(1-.945*t)**1.35
        p.append((x+rev*w*cos(a)*l,z+h*sin(a)*l))
    roll(p,d,r,m,r*k,'b',False,False,lambda t:(1.071-.766*t))
def leaf(x,d,z,dx,dz,w,relief,m=lite,bend=0,saw=False,rib=False,n=6):
    """Carved lanceolate leaf with a convex central vein, recurved lip and fluting."""
    l=max(.00001,math.hypot(dx,dz));nx=-dz/l;nz=dx/l
    rings=[];ribpath=[]
    n=round(n*(1.12 if l>.158 else .94))
    for i in range(n+1):
        t=i/n;wave=sin(pi*t);w1=w*(.012+wave**.72)*(.57+.72*t)
        if saw and i%2:w1*=.823
        q=bend*wave
        a=x+dx*t+nx*q;c=z+dz*t+nz*q
        height=relief*(.1+.94*wave**.75+.18*t)
        sec=[(-1,.18),(-.79,.473),(-.423,.631),(-.114,.926),(0,1),(.114,.926),(.423,.631),(.79,.473),(1,.18),(0,-.17)] if saw else [(-1,.12),(-.636,.718),(0,1),(.636,.718),(1,.12),(0,-.17)]
        rings.append([(a+nx*uv*w1,-d-height*h+(.384*height+.151*relief if h<0 else 0),c+nz*uv*w1) for uv,h in sec])
        ribpath.append((a,-d-height,c))
    skin(rings,m,True,True,True,True)
    if rib:line(ribpath,[max(.0012,w*.079)*(.4+.6*sin(pi*i/n)) for i in range(n+1)],m,5)
def blossom(x,d,z,r,m=lite,k=7,centre=None,flute=False):
    for i in range(k):
        a=tau*i/k
        leaf(x,d,z,r*cos(a),r*sin(a),r*(.86*pi/k),r*.34,m,.054*r,flute,False,5 if flute else 4)
    orb(x,-d+r*.154,z,r*.364,r*.321,r*.344,m,8,4)
    orb(x,-d-r*.187,z,r*.276,r*.237,r*.276,m if centre is None else centre,15 if flute else 12,8 if flute else 6)
def palmette(x,d,z,w,h,m=lite,count=9):
    """Ribbed half-shell with a pointed base and a notched outer rim."""
    n=count*4
    rows=[]
    for i,t in enumerate((0,.21,.59,.84,1)):
        row=[]
        for j in range(n+1):
            u=j/n;a=(u-.5)*2.80
            s=(.06+.94*t)*(.972+.028*cos(tau*u*count+pi))
            r=.034+.134*w*(1-(t-.73)**2)+.054*w*(.26+.74*t)*(-cos(tau*u*count))
            row.append((x+w*s*sin(a),-d-r,z+h*s*(.069+.931*cos(a))))
        rows.append(row)
    skin(rows,m,False,False,True)
    for j in range(count):
        a=((j+.5)/count-.5)*2.8
        leaf(x,d+.05,z,w*.965*sin(a),h*(.157+.81*cos(a)),w*.106,w*.148,m,.012*sin(a),False,False,5)
def casing(x,d,z,w,h,m=stone):
    block(x,d,z,w,.046,h,m)
    border(x,d+.021,z,w-.043,h-.045,.056,lite,.021)
def xrun(x,z,width,d0,profile,m):
    # A moulded horizontal sill extruded with a continuous section.
    # profile of (outward projection relative to d0, height above z)
    points=clean(profile)
    if sum(points[i-1][0]*points[i][1]-points[i][0]*points[i-1][1] for i in range(len(points)))>0:points.reverse()
    r=[[(x+t*width/2,-d0-d,z+h) for d,h in points] for t in (-1,1)]
    skin(r,m,True,True,False)
def splay_foot(x,d,z,pairs,m):
    skin([[(x-w/2,-d-r/2,z+h),(x+w/2,-d-r/2,z+h),(x+w/2,-d+r/2,z+h),(x-w/2,-d+r/2,z+h)] for h,w,r in pairs],m,True,True,False)
