"""Tapered glazed crests, one piece per course. The placement follows arc length on the swept eave."""
from math import *
from mathutils import Vector
import numpy as np
import craft as C
from craft import Batch,res
from carver import flower
def medallion(b,x,y,z,r,k):
    # Make the profile about +Z and turn that axis to face out of the eave.
    work=len(b.v)
    glaze='blue'if k%4 else 'tile2'
    bands=[(-.681,.69),(-.417,.83),(-.342,.895),(-.204,.91),(-.087,.969),(-.042,1.002),
           (.026,1.),(.068,.982),(.102,.928),(.115,.882),(.096,.82),(.068,.811),(.047,.774),(.045,.715),(.053,.643)]
    b.turn(0.,0.,[(h*r,rad*r)for h,rad in bands],glaze,48)
    b.ring(0,0,r*.094,r*.914,r*.047,'honey'if k%5==0 else'aqua',46,11)
    b.ring(0,0,r*.058,r*.688,r*.031,'ivory',44,9)
    if C.QUALITY>=.59:
        for j in range(7):
            p=len(b.v)
            b.bead(.342*r,0.,r*.079,.257*r,'ivory'if k%3==0 else'aqua',ry=.107*r,rz=.079*r,n=16,m=8,tilt=.086)
            b.xy_transform(p,tau*j/7.+.104)
        b.bead(0,0,.117*r,.153*r,'honey',rz=.137*r,n=21,m=9)
        for j in range(14):
            a=tau*j/14.+.058
            b.bead(.757*r*cos(a),.757*r*sin(a),.08*r,.039*r,'aqua',rz=.036*r,n=10,m=5)
    else:b.bead(0,0,r*.025,.471*r,'ivory',rz=.201*r,n=13,m=7)
    for j in range(work,len(b.v)):
        X,Y,H=b.v[j]
        b.v[j]=(x+X,y-H,z+Y)
def ridges(b,seams,upper,N,point):
    def p(t,u):return Vector(point(t,u,upper))
    lanes=6 if upper else 10
    steps=np.linspace(0.,1.,191)
    main=np.array([p(t,0.)for t in steps])
    dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(main,axis=0),axis=1))]
    end=float(dist[-1])
    con=np.linspace(0.,end,lanes+1)
    def t0(s):return float(np.interp(s,dist,steps))
    def frame(s,k):
        t=t0(s);u=k*2./N-1.
        a=p(t,u);v=(p(min(1.,t+.00037),u)-p(max(0.,t-.00037),u)).normalized()
        side=p(t,u+.00037)-p(t,u-.00037)
        norm=side.cross(v).normalized()
        side=v.cross(norm).normalized()
        spacing=(p(t,u+1./N)-p(t,u-1./N)).length
        width=spacing*(.408 if not upper else .39)
        return a+v*min(s,0.),v,side,norm,width
    count=res(18,9)
    for k in range(N):
        lane=k*2./N-1.
        hip=k==0
        if hip:
            # The arris is a single binding ridge shared by the two adjacent roof sectors.
            m=res(53,19);curve=[];rad=[]
            for j in range(m+1):
                t=j/m;v=p(t,lane);curve.append(tuple(v+Vector((0,0,.022 if upper else .036))))
                rad.append((.063 if upper else .087)*(1.-.613*t))
            b.pipe(curve,rad,'honey',18)
            for j in range(1,lanes):
                t=t0(con[j])
                v=p(t,lane)
                b.bead(v.x,v.y,v.z+(.023 if upper else .038),(.066 if upper else .089)*(1.-.585*t),'honey',n=21,m=11)
            continue
        P,V,W,H,r=frame(-.031,k)
        medallion(b,P.x,P.y-.009,P.z+.009,r*1.091,k)
        for j in range(lanes):
            start=con[j]-(.031 if j==0 else .013)
            stop=con[j+1]+(.009 if j<lanes-1 else 0.)
            def generate(s,lip,adjust=0.):
                center,v,t,norm,r=frame(s,k)
                center+=(adjust-.147*r)*norm
                ww=r*(1.+lip)
                row=[]
                for kk in range(count+1):
                    q=pi*kk/count
                    row.append(tuple(center-ww*cos(q)*t+norm*sin(q)*ww*.906))
                # The closed foot is sunk beneath the ceramic pan. No hollow open ends.
                row.extend([tuple(center+t*ww*.879-norm*r*.321),tuple(center-t*ww*.879-norm*r*.321)])
                return row
            if C.QUALITY<.5:
                rings=[generate(start,.038),generate(.5*(start+stop),.006),generate(stop,-.012)]
            else:
                rings=[generate(start,.002),generate(start+.0037,.058),generate(start+.0087,.099),
                   generate(start+.0152,.088),generate(start+.023,.059),generate(start+.032,.018)]
                for f in (.273,.488,.715,.87,1.):rings.append(generate(start+(stop-start)*f,.014-.064*f))
            hue='tile2'if (k+3*j)%7==0 else ('blue'if upper else 'tile')
            b.skin(rings,hue,True)
        if C.QUALITY>=.5:
            for j in range(1,lanes):
                t=t0(con[j])
                # A transverse roll covers the reclaimed ends of each flat pan.
                pts=[]
                for w in (0.,.25,.50,.75,1.):
                    u=lane+(w*.947+.026)*2/N
                    pos=p(t,u)
                    pts.append((pos.x,pos.y,pos.z+.0027))
                if k<N-1:seams.pipe(pts,.0042 if upper else .0061,'tile2',8)
    # Fill the segment between the hip and the first full crest.
    if C.QUALITY>=.5:
        for j in range(1,lanes):
            t=t0(con[j])
            for k in (0,N-1):
                pts=[tuple(p(t,-1.+(k+q)*2/N)+Vector((0,0,.0027)))for q in (.025,.285,.5,.721,.973)]
                seams.pipe(pts,.0042 if upper else .0061,'tile2',8)
