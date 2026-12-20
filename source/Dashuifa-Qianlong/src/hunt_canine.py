"""Crouched hounds, cast collars, clawed paws and two larger scroll-tail beasts."""
from math import sin,cos,pi,tau
import numpy as np
from hunt_mesh import vec,unit,cinterp,arc,X,Y,Z
from hunt_face import leaf

def pads(at):
    g=at.g
    for p,t,s,ground in at.feet:
        d=unit(X+Y*.115*s) if ground else unit(t-.133*Z)
        y=unit(np.cross(Z,d));z=unit(np.cross(d,y))
        wide=1.18 if at.big else 1.
        center=p+d*(.028 if ground else .037)
        at.oval(center,d*.071,y*.056*wide,z*.049,g.copper,18,9)
        if not ground:
            at.oval(center-.033*z-.004*d,d*.042,y*.044*wide,z*.019,g.bronze,12,7)
        for j in (-1.5,-.5,.5,1.5):
            u=unit(d+y*(.104*j)-z*(.066 if ground else .18+.084*abs(j)))
            q=center+d*(.053-.013*abs(j))+y*(j*.0267*wide)
            q=q-z*(.013 if ground else .007*abs(j))
            a=.051-.0055*abs(j)
            at.oval(q,u*a,y*.0223*wide,z*(.0378 if ground else .033),g.copper,13,8)
            if not ground:at.oval(q-z*.024,u*.023,y*.016*wide,z*.013,g.bronze,10,6)
            claw=q+a*.744*u
            at.tube([claw+.012*z,claw+u*.014+.013*z,claw+u*.023,claw+u*.03-z*.011],
                    [.008,.009,.0062,.00095],g.bronze,8,2,norm=y,depth=[.004,.006,.004,.0007])
        for j in (-1,0,1):
            a=center+y*(j*.027*wide)
            size=.083-.009*abs(j)
            pts=[a+.03*d+z*.024,a+d*.051+z*.024,a+d*(size-.006)+z*.016,a+d*size-z*.002]
            if ground:pts=[q-z*.009 for q in pts]
            at.tube(pts,[.0007,.0012,.0019,.001],g.oxide,5,2)
        if not ground:
            a=p-.058*d-s*y*.034
            at.oval(a,d*.031,y*.017,z*.021,g.copper,9,6)
            at.tube([a-.011*z,a+.015*d-.023*z,a+.033*d-.028*z],[.008,.009,.00087],g.bronze,7,2)
def collar(at):
    g=at.g
    # Sections follow the oblique neck so the band cannot float above the coat.
    w=unit((.572,0,.82));v=Y;u=np.cross(v,w)
    origin=vec((.481,0.,at.s['headpivot'][2]-.083))
    n=64;ca,sa=arc(n);direc=ca[:,None]*u+sa[:,None]*v
    def section(offset):
        c=origin+w*offset
        ts=np.linspace(0.,.31,32)
        f=at.field.sample((c+ts[None,:,None]*direc[:,None,:]).reshape(-1,3)).reshape(n,-1)
        outside=f>=0.;i=outside.argmax(axis=1)
        assert np.all(i>0),('open collar',at.s['id'])
        lo=ts[i-1];hi=ts[i]
        for _ in range(12):
            mid=(lo+hi)*.5
            out=at.field.sample(c+direc*mid[:,None])>=0.
            hi=np.where(out,mid,hi);lo=np.where(out,lo,mid)
        r=(hi+lo)*.5
        for _ in range(2):r=.6*r+.2*(np.roll(r,1)+np.roll(r,-1))
        return c+direc*r[:,None]
    width=.046 if at.big else .0325
    neg=section(-width);pos=section(width);center=section(0.)
    rows=np.vstack([neg-.004*direc,neg+.009*direc,center+.011*direc,pos+.009*direc,pos-.004*direc])
    a=np.arange(len(rows));b=a+1-(a%n==n-1)*n
    at.add(rows,np.column_stack((a,b,(b+n)%len(rows),(a+n)%len(rows))),g.bronze)
    for i,row in enumerate((neg,pos)):
        path=row+.011*direc
        at.tube(np.vstack((path,path[:1])),.0056,g.bronzelight,7,1)
        path=row+.011*direc+w*(.01 if not i else -.01)
        at.tube(np.vstack((path,path[:1])),.0019,g.oxide,5,1)
    for j in range(0,n,4):
        if j in (0,16,48):continue
        a=unit(np.cross(w,direc[j]))
        p=center[j]+.011*direc[j]
        at.oval(p,a*.009,w*.009,direc[j]*.0057,g.bronzelight,10,6)
    for j in (16,48):
        normal=direc[j];ax=unit(np.cross(w,normal))
        p=center[j]+.011*normal
        at.oval(p,ax*.047,w*.035,normal*.009,g.bronzelight,18,8)
        at.oval(p+normal*.004,ax*.037,w*.028,normal*.007,g.oxide,18,7)
        for i in range(6):
            a=tau*i/6.;t=cos(a)*ax+sin(a)*w
            at.oval(p+normal*.012+t*.011,t*.012,np.cross(normal,t)*.0058,normal*.0049,g.bronzelight,8,5)
        at.oval(p+normal*.011,ax*.008,w*.008,normal*.009,g.copper,10,6)
    p=center[0]+u*.016
    at.oval(p,u*.014,Y*.021,w*.016,g.bronzelight,12,6)
    a=p+.019*u-Z*.022
    at.tube([a+(u*cos(t)+Z*sin(t))*.025 for t in np.linspace(0,tau,26)],.0045,g.bronzelight,7,1)
def tail(at):
    g=at.g;phase=at.phase
    drift=.127*cos(phase)
    up=.102*sin(phase)
    if at.big:
        # Broad counter-curved sea-beast terminal, distinguished at a distance.
        p=[(-.928,.05,.778),(-1.034,.051,.881),(-1.116,.049,1.04),(-1.132,.07,1.25),
           (-1.027,.111,1.411),(-.858,.119,1.443),(-.726,.113,1.297),
           (-.757,.087,1.18),(-.854,.068,1.141),(-.936,.06,1.193),(-.907,.069,1.25)]
        rr=[.129,.128,.114,.091,.081,.073,.061,.052,.043,.031,.012]
        rows=at.tube(p,rr,g.copper,24,4,norm=Y,depth=[r*.92 for r in rr],noise=.026)
        for j in range(0,24,3):
            line=rows[4:-2,j]
            at.tube(line,.00061+.00429*np.sin(np.linspace(0,pi,len(line))),g.bronzelight,6,1)
        for s in (-1,1):
            main=[(-1.069,.07+s*.037,1.11),(-1.206,.061+s*.085,1.244),
                  (-1.208,.069+s*.168,1.429),(-1.084,.048+s*.226,1.552),(-.971,.05+s*.196,1.564)]
            norms=[s*Y-.1*X,s*Y-.32*X,s*Y-.21*X,s*Y+.15*X,s*Y+.316*X]
            leaf(at,main,[.034,.099,.108,.071,.004],norms,.015,.019,g.bronze,n=20,sub=4)
            q=[(-1.108,.081+s*.031,1.291),(-1.145,.055+s*.073,1.492),(-1.077,.056+s*.08,1.643),(-.934,.064+s*.052,1.687)]
            at.tube(q,[.033,.058,.044,.0013],g.copper,13,5,norm=s*Y,depth=[.016,.036,.026,.002])
            for i in range(7):
                # Folds grow from the actual tangential contours of the tail.
                k=3+i*2
                a=rows[k]
                idx=np.argmax((a-(a.mean(0)))@(Y*s+.48*X))
                q=[rows[k-2,idx],rows[k,idx]+(.027*s)*Y,rows[k+2,idx]+(.022*s)*Y,rows[k+3,idx]]
                at.tube(q,[.012,.021,.015,.001],g.bronze,9,3,norm=s*Y,depth=[.023,.02,.014,.001])
    else:
        p=[(-.574,.01,.887),(-.69,.026,.868),(-.808,.057+drift*.3,.79+up*.404),
           (-.967,.097+drift*.71,.79+up*.55),(-1.107,.117+drift,.9+up*.93),
           (-1.125,.136+drift,1.054+up),(-1.024,.112+drift,1.154+up),
           (-.905,.096+drift,1.134+up),(-.868,.11+drift,1.042+up),(-.932,.106+drift,.987+up)]
        if at.s['k']==2:
            p[4:]=[(-1.162,.161,.719),(-1.272,.169,.779),(-1.309,.178,.903),(-1.236,.167,.982),(-1.123,.124,.967),(-1.117,.106,.894)]
        rr=[.044,.049,.043,.036,.034,.029,.024,.018,.012,.0029]
        rows=at.tube(p,rr,g.copper,16,5,norm=Y,depth=rr,noise=.037)
        for j in (0,4,8,12):
            pts=rows[5:-3,j]
            at.tube(pts,.00023+.00112*np.sin(np.linspace(0,pi,len(pts))),g.bronze,5,1)
def coat(at):
    g=at.g;curves=[];dirs=[];width=[];mats=[]
    for s in (-1,1):
        for region,n in ((0,29),(1,20),(2,18),(3,9)):
            for i in range(n):
                if region==0:
                    start=vec((at.r(.251,.441),.186*s,at.r(.76,1.007)));v=vec((-.021,0,-.054))
                elif region==1:
                    start=vec((at.r(-.56,-.395),.182*s,at.r(.604,.887)));v=vec((-.038,0,-.044))
                elif region==2:
                    start=vec((at.r(-.206,.118),.139*s,at.r(.744,.875)));v=vec((-.054,0,-.02))
                else:
                    start=vec((at.r(.38,.57),.115*s,at.r(.969,1.073)));v=vec((-.033,0,-.038))
                v=v*at.r(.44,1.05)+X*at.r(-.006,.005)
                curves.append(vec([start,start+v*.57+.003*X,start+v]))
                dirs.append(Y*s);width.append([.00023,at.r(.00047,.00091),.00014])
                mats.append(g.bronze if i%4 else g.dark)
    at.marks(at.field,curves,dirs,width,mats,.00002,.136,4)
def decorate(at):
    pads(at);collar(at);tail(at);coat(at)
