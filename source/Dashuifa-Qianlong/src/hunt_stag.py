"""Four natural tines per side with a small bored terminal at each casting."""
import numpy as np
from math import pi,tau,cos,sin
from hunt_mesh import X,Y,Z,unit,vec,cinterp,arc
from hunt_layout import TINES,TIPS

def crown(at):
    g=at.g
    for s in (-1,1):
        def side(p):return vec(p)*[1,s,1]
        for j in (3,0,1,2):
            target=side(TINES[j]);axis=unit(side(TIPS[j]))
            if j==3:
                main=[(.748,.093,2.199),(.751,.122,2.273),(.708,.17,2.341),
                      (.622,.282,2.421),(.541,.398,2.512),(.451,.477,2.604),
                      (.368,.546,2.698),(.305,.57,2.809),(.292,.558,2.913)]
                radius=[.057,.057,.051,.044,.041,.037,.033,.029,.023]
            elif j==0:
                main=[(.716,.157,2.327),(.789,.146,2.362),(.868,.113,2.397),
                      (.916,.096,2.441),(.939,.107,2.498)]
                radius=[.039,.036,.031,.027,.022]
            elif j==1:
                main=[(.516,.416,2.531),(.548,.409,2.604),(.614,.366,2.655),(.68,.34,2.714)]
                radius=[.032,.031,.028,.023]
            else:
                main=[(.381,.538,2.683),(.402,.615,2.735),(.471,.677,2.793),(.517,.71,2.854)]
                radius=[.0295,.028,.024,.0214]
            p=[side(c) for c in main]+[target-axis*.039,target-axis*.008]
            rr=radius+[.0193,.01655]
            n=22 if j==3 else 17
            rows=at.tube(p,rr,g.bronze,n,4,noise=.037 if j==3 else .026)
            at.spout(target,axis,.0135,.052)
            # The long grain follows the actual beam, with ridges breaking up
            # before the polished terminal. Avoid plain smooth cylinder antlers.
            for k in range(1,n,3):
                i0=int(at.r(1.,4.))
                end=len(rows)-int(at.r(4.,8.))
                coords=rows[i0:end,k]
                if len(coords)<3:continue
                r=.00036+(.00153 if j==3 else .00105)*np.sin(np.linspace(0,pi,len(coords)))**.58
                at.tube(coords,r,g.bronzelight if k%2 else g.copper,5,1)
            if j!=3:
                tangent=unit(p[1]-p[0]);u=unit(np.cross(tangent,X));v=np.cross(tangent,u)
                at.oval(p[0]+tangent*.016,u*rr[0]*1.04,v*rr[0],tangent*(.039 if j==0 else .029),g.bronze,14,8)
            else:
                for k in range(47):
                    i=int(at.r(2,18));l=int(at.r(0,n));q=rows[i,l]
                    tangent=unit(rows[i+1,l]-rows[i-1,l])
                    t=unit(rows[i,(l+1)%n]-rows[i,l-1]);r=at.r(.0022,.006)
                    axis=unit(np.cross(t,tangent))
                    at.oval(q-.00094*axis,t*r,tangent*(r*1.56),axis*r*.878,g.bronze if k%3 else g.copper,7,4)
        # Corrugated coronet above each pedicle.
        o=side((.744,.123,2.277))
        w=unit(side((-.237,.431,1.)))
        a=unit(np.cross(w,Y));b=np.cross(w,a)
        for j in range(2):
            pts=[o+(a*cos(t)+b*sin(t))*(.058+.004*sin(12*t+j)) +w*(.006*(j*2-1)+.004*sin(5*t)) for t in np.linspace(0,tau,49)]
            at.tube(pts,.009 if j==0 else .007,g.copper if j else g.bronze,8,1)
        for k in range(23):
            t=k*tau/23.
            q=o+(cos(t)*a+sin(t)*b)*.056+w*at.r(-.008,.009)
            at.oval(q,a*.009,b*.009,w*at.r(.008,.016),g.bronze if k%3 else g.bronzelight,8,5)

def cloven(at):
    g=at.g
    for hoof,s,back in at.feet:
        for j in (-1,1):
            rows=[]
            a,b=arc(17)
            for z,dx,w,d in [(-.006,.048,.087,.025),(.005,.05,.091,.028),(.026,.048,.088,.03),
                             (.054,.031,.077,.029),(.083,.019,.06,.027),(.1,.002,.033,.021)]:
                xy=np.column_stack((w*a+dx,j*(.023+(.028-z*.164)*a*.378)+d*b*(1.-.14*a),np.full(17,z)))
                rows.append(xy+hoof*[1,1,0])
            at.skin(rows,g.bronze)
            at.tube(rows[-2][1:12],.0023,g.bronzelight,5,1)
            at.tube([hoof-.04*X+j*.022*Y+.072*Z,hoof-.051*X+j*.024*Y+.041*Z,hoof-.049*X+j*.021*Y+.022*Z],
                    [.009,.014,.003],g.bronze,9,3)
        line=[hoof*[1,1,0]+vec((a,0,b)) for a,b in ((.129,.003),(.136,.019),(.118,.044),(.091,.071),(.038,.091))]
        at.tube(line,[.002,.0029,.003,.0034,.00062],g.dark,7,2)
def coat(at):
    g=at.g;f=at.field
    # Shallow uneven almond-shaped spots set into the side of the copper,
    # spaced along the three long hair tracts of the sika's summer coat.
    for side in (-1,1):
        samples=[]
        for j in range(4):
            for k in range(19-j):
                x=-.795+.066*k+.016*j+at.r(-.024,.024)
                z=1.54-.078*j+.041*sin(4.46*x-1.3)+at.r(-.027,.027)
                if x<-.73:z-=.06
                if at.r()<.097:continue
                samples.append((x,.233*side,z))
        loc,ok=f.hit(samples,Y*side,.194)
        loc=loc[ok]
        normals=np.column_stack([(f.sample(loc+b*.004)-f.sample(loc-b*.004))/.008 for b in (X,Y,Z)])
        for p,n in zip(loc,normals):
            n=unit(n);u=unit(np.cross(n,Z));v=np.cross(n,u)
            a=at.r(-.57,.203);w=at.r(.012,.023)
            L=u*cos(a)+v*sin(a);B=-u*sin(a)+v*cos(a)
            if abs(n[1])<.3:continue
            m=g.bronzelight if at.r()<.79 else g.bronze
            at.oval(p-n*.0034,L*w,B*w*at.r(.46,.88),n*.00448,m,11,5)
        curves=[];dirs=[];rr=[];mats=[]
        for patch,reps in enumerate((73,37,38)):
            for j in range(reps):
                if patch==0:
                    z=at.r(1.345,2.016);x=.516+(z-1.34)*.24+at.r(-.108,.108);u=vec((-.014,0,-.057))
                    p=vec((x,(.209-(z-1.345)*.13)*side,z));n=Y*side
                elif patch==1:
                    p=vec((at.r(-.815,-.471),.239*side,at.r(1.06,1.53)));u=vec((-.033,0,-.056));n=Y*side
                else:
                    p=vec((at.r(.24,.555),.247*side,at.r(1.092,1.49)));u=vec((.016,0,-.059));n=Y*side
                u=(u+X*at.r(-.012,.012))*at.r(.47,1.34)
                curves.append(vec([p,p+.47*u+.004*X,p+u]));dirs.append(n)
                rr.append([.00024,at.r(.00074,.00137),.0002]);mats.append(g.bronze if j%4 else g.dark)
        at.marks(f,curves,dirs,rr,mats,.00004,.15,4)
    # A short flagged tail and hair cut into the throat.
    pts=[(-.764,.002,1.55),(-.868,.005,1.492),(-.923,.028,1.379),(-.924,.062,1.268),(-.897,.073,1.213)]
    main=at.tube(pts,[.057,.078,.083,.055,.003],g.copper,18,5,norm=-X,depth=[.068,.073,.051,.027,.007])
    for j in range(0,17,2):
        at.tube(main[4:-1,j],.0021*np.sin(np.linspace(.07,3.,len(main)-5)),g.bronze,5,1)
    curves=[];dirs=[];rr=[]
    for j in range(-14,15):
        y=j*.0096;z=1.861+at.r(-.09,.075)
        a=at.r(.093,.282)
        curves.append(vec([(.765,y,z),(.766,y*.95,z-a*.33),(.763,y*1.08,z-a*.67),(.746,y*1.19,z-a)]))
        dirs.append(X)
        rr.append([.00045,.0018,.0024,.00027])
    at.marks(f,curves,dirs,rr,g.bronze,0.,.153,6)
def decorate(at):
    cloven(at);crown(at);coat(at)
