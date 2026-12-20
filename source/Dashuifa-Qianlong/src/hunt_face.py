"""Facial planes, carved eyes, folded pinnae, nostrils, and mouth castings."""
from math import pi,cos,sin,tau
import numpy as np
from hunt_layout import mouths
from hunt_mesh import X,Y,Z,vec,unit,cinterp,arc

def eyes(at):
    g=at.g
    for s,c,n,l,d,r in at.orbits:
        # Swollen tear duct, separate darkened eye and small polished iris.
        c=c-.0012*d
        at.oval(c-.233*r*n,l*r*1.22,d*r*.804,n*r*.762,g.dark,26,13)
        at.oval(c+.15*r*n+l*.157*r,l*r*.783,d*r*.571,n*r*.479,g.eye,22,10)
        if at.deer:
            at.oval(c+.486*r*n+l*.199*r,l*r*.555,d*r*.193,n*r*.157,g.eye,22,8)
        else:
            at.oval(c+.425*r*n+l*.203*r,l*r*.421,d*r*.433,n*r*.219,g.eye,18,9)
        for side in (1,-1):
            ts=np.linspace(0,pi,21)
            t=np.sin(ts)**1.12;z=np.cos(ts)
            path=c+r*(l*(1.135*z[:,None])+d*(side*t[:,None]*(.58 if side>0 else .492)+(.135 if at.deer else -.16)*z[:,None])+n*(.19+.058*t[:,None]))
            at.tube(path,r*(.041+.097*t),g.oxide,7,1)
            at.tube(path+r*(side*d*(.175+.041*t[:,None])-n*.139),r*(.126+.098*t),g.bronze if at.deer else g.copper,9,1)
            fold=path+r*(side*d*(.331+.159*t[:,None])-n*(.271+.053*t[:,None]))
            if side==1:
                at.tube(fold,r*(.051+.154*t),g.copper,8,1)
                at.tube(fold+r*(.054*n-.147*d),r*(.012+.046*t),g.dark,6,1)
        at.oval(c+r*(1.011*l-.148*d-.097*n),l*.31*r,d*.195*r,n*.259*r,g.bronze,11,6)
        curves=[];width=[];dirs=[]
        for j in range(4):
            p0=c+r*(l*(-1.09-.282*j)+d*(.012-.169*j))
            p1=p0+r*(-.984*l-d*(.467+.066*j))
            p2=p1+r*(-.768*l-.95*d)
            curves.append(cinterp([p0,p1,p2],4));dirs.append(n)
            width.append([.0002,.0009,.0012,.0012,.0011,.0009,.0007,.00053,.00017])
        at.marks(at.field,curves,dirs,width,g.bronze,.00014,.084,5)
def leaf(at,path,width,normals,depth,wall,m=None,n=24,sub=5,vein=True):
    g=at.g
    p=cinterp(path,sub);w=cinterp(width,sub);N=cinterp(normals,sub)
    tangent=np.gradient(p,axis=0);tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    u=np.cross(N,tangent);u/=np.linalg.norm(u,axis=1)[:,None]
    N=np.cross(tangent,u)
    # Elliptical wall with a raised helix and a hollow inner bowl.
    a,b=arc(n)
    s=np.linspace(0,1,len(p))
    sides=a[:,None];inward=b[:,None]
    bowl=(.65+.57*np.sin(pi*s))[:,None,None]*depth*np.minimum(w/.023,1)[:,None,None]
    thick=wall*(1.2-.52*s)*np.minimum(w/.015,1)
    row=p[:,None,:]+w[:,None,None]*u[:,None,:]*sides
    row+=N[:,None,:]*(bowl*(sides**2+.105*sides**3)+thick[:,None,None]*inward)
    at.skin(row,g.copper if m is None else m)
    for edge in (0,n//2):
        at.tube(row[:,edge],.00047+wall*.63*np.sin(pi*s)**.66,g.bronzelight if not at.big else g.bronze,7,1)
    if vein:
        at.tube(row[:len(p)*2//3,n//4]+N[:len(p)*2//3]*.00036,
                np.linspace(wall*.77,.00019,len(p)*2//3),g.bronze,8,1)
        for j in (-1,1):
            a=int(n*(.25+j*.128));pp=row[2:-3,a]+N[2:-3]*.00055
            at.tube(pp,.0005+.0028*np.sin(np.pi*s[2:-3]),g.bronze,6,1)
    return row

def ears(at):
    g=at.g
    for s in (-1,1):
        y=Y*s
        if at.deer:
            path=[(.719,s*.082,2.129),(.674,s*.159,2.159),(.625,s*.26,2.19),
                  (.574,s*.351,2.239),(.532,s*.416,2.279),(.515,s*.449,2.293)]
            norms=[X+.97*y+.132*Z,X+.656*y+.177*Z,X+.401*y+.252*Z,X+.232*y+.335*Z,X+.321*Z,X+.41*Z]
            rows=leaf(at,path,[.036,.065,.083,.067,.036,.0026],norms,.041,.01,n=28)
            for i in range(11):
                k=2+i%6
                a=2+i%11
                pts=[rows[j,a] for j in (k,k+2,k+4,k+7)]
                at.tube(pts,[.00036,.00118,.00087,.00024],g.bronze,5,1)
        else:
            sig=sin(at.phase+1.58*s);v=cos(at.phase+2.5*s)
            h=at.face;u,t,w=at.axes;t=t*s
            extra=.018 if at.big else 0.
            flap=.105+.039*sig
            path=[h(-.023,s*(.065+extra),.069),h(-.057,s*(.101+extra),.091),
                  h(-.105,s*(.137+extra),.108+.033*v),h(-.161,s*(.145+extra+.019*sig),.061+.03*v),
                  h(-.202-.009*sig,s*(.15+extra),.021+.03*v),
                  h(-.239-.021*sig,s*(.147+extra),-.014-.29*(flap-.105)+.026*v)]
            norms=[t+u*.69,t+u*.84,t+u*.54+w*.152,t-.12*w,t-u*.19-.067*w,t-.183*w]
            leaf(at,path,[.023,.044,.06+extra,.052+extra,.039,.006],norms,.024,.0095)
            pts=[h(-.022,s*(.084+extra),.035),h(-.064,s*(.109+extra),.047),h(-.11,s*(.14+extra),.079+.033*v)]
            at.tube(pts,[.019,.018,.0026],g.bronze,10,4)
            if at.big:
                for j in range(3):
                    path=[h(.027,s*.101,.077-.041*j),h(-.047,s*.144,.055-.046*j),
                          h(-.107,s*.138,.017-.047*j),h(-.174,s*.082,.011-.044*j)]
                    at.tube(path,[.001,.023,.022,.003],g.copper,11,4,norm=t,depth=[.005,.022,.032,.007])
def nose(at):
    g=at.g;h=at.face
    u,v,w=at.axes
    if at.deer:length=.406;height=-.019;sw=.084;sz=.047;depth=.044
    elif at.big:length=.361;height=.051;sw=.102;sz=.059;depth=.054
    else:length=.342;height=.048;sw=.064;sz=.044;depth=.037
    c=h(length,0,height)
    mat=g.bronze
    at.oval(c,u*depth,v*sw,w*sz,mat,30,14)
    for s in (-1,1):
        # Alar fold, recessed nasal aperture and short cleft to the upper lip.
        n=unit(u*.748+v*s*.668+w*.163)
        axis=unit(v*s-(n@(v*s))*n+.127*w)
        up=unit(np.cross(n,axis)*s)
        center=c+.668*sw*v*s+.779*depth*u+.112*sz*w
        at.ring(center,axis*.307*sw,up*.31*sz,n,[
            (-.015,1.56,mat),(-.003,1.31,mat),(.0027,1.11,g.bronze),
            (.0022,.97,g.oxide),(-.004,.85,g.dark)],22)
        at.oval(center+n*.0003,axis*.274*sw,up*.287*sz,n*.00203,g.shadow,18,8)
        at.tube([center+axis*sw*.304,center+axis*sw*.347-.14*sz*up-.004*n,center+axis*sw*.425-.022*u-.17*sz*up],
                [.00112,.00159,.00021],g.oxide,7,3)
    at.tube([c+.975*depth*u+.09*sz*w,c+.981*depth*u-.163*sz*w,c+.866*depth*u-.506*sz*w,c+.51*depth*u-.811*sz*w],
            [.00039,.00191,.00162,.00048],g.oxide,7,3)
def mouth(at):
    g=at.g;h=at.face;u,v,w=at.axes
    if at.deer:
        for s in (-1,1):
            path=[h(.19,.069*s,-.092),h(.231,.07*s,-.078),h(.319,.072*s,-.088),
                  h(.374,.067*s,-.084),h(.395,.051*s,-.082),h(.417,0,-.08)]
            normals=[s*v,s*v,s*v,unit(s*v+.43*u),unit(s*v+.78*u),u]
            points=cinterp(path,4);dirs=cinterp(normals,4)
            hits,ok=at.field.hit(points,dirs,.075)
            if ok.sum()>5:
                n=ok.sum()
                at.tube(hits[ok]+.00018*dirs[ok],.00024+.00278*np.sin(np.linspace(0,pi,n)*.85),g.dark,7,1)
                at.tube(hits[ok]-.0064*w-.0027*dirs[ok],.00042+.0063*np.sin(np.linspace(0,pi,n)*.85),g.bronze,7,1)
        return
    at.spout(mouths(at.s)[0],u,.0217 if not at.big else .0238,.214)
    # Tongue cradles the concealed supply pipe. It rejoins the lower jaw.
    pts=[h(.08,0,-.07),h(.127,0,-.067),h(.213,0,-.073),h(.28,0,-.076),h(.317,0,-.082)]
    at.tube(pts,[.046,.059,.05,.042,.026],g.bronze,18,4,norm=w,depth=[.045,.029,.021,.014,.008])
    for s in (-1,1):
        wide=1.272 if at.big else 1.
        for lower in (True,False):
            line=[(.115,.067,-.061),(.164,.059,-.08),(.229,.046,-.086),(.285,.039,-.09),(.317,.022,-.09)] if lower else [
                  (.126,.074,-.022),(.177,.052,-.006),(.23,.048,-.004),(.29,.045,-.003),(.331,.038,.004)]
            pts=[h(x,y*s*wide,z) for x,y,z in line]
            at.tube(pts,[.0067,.0084,.0082,.0067,.003],g.bronze,9,3)
            at.tube([p+w*(.005 if lower else -.0046) for p in pts],[.0029,.0027,.0035,.0029,.0024],g.dark,7,3)
        for i in range(5):
            t=i/4;d=.149+.022*i
            center=h(d,(.052-.008*t)*s*wide,-.008)
            at.tube([center+w*.032,center,center-.012*w-.004*u],[.009,.0098,.001],g.bronzelight,8,2)
        for j in (0,1):
            p=h(.277-.022*j,s*(.041-.010*j)*wide,.015 if not j else -.095)
            v0=(1 if j else -1)*w
            at.tube([p,p+.012*v0,p+(.034-.009*j)*v0-.003*u,p+(.052-.018*j)*v0-.009*u],
                    [.008,.0106-.0021*j,.0079-.0022*j,.0009],g.bronzelight,12,3)
        corners=[h(.106,s*.062*wide,-.083),h(.134,s*.065*wide,-.067),h(.156,s*.057*wide,-.029),h(.119,s*.085*wide,-.013)]
        at.tube(corners,[.003,.008,.007,.002],g.copper,8,3)
def engraved_fur(at):
    g=at.g;u,v,w=at.axes;h=at.face
    curves=[];dirs=[];rr=[];mats=[]
    for s in (-1,1):
        for region in ('cheek','brow','jaw'):
            for i in range(31 if region=='cheek' else 17):
                a=i/(31 if region=='cheek' else 17)
                if region=='cheek':
                    c=h(at.r(-.042,.122),.109*s,.04-.123*a);t=-u*.028-w*at.r(.007,.027)
                elif region=='brow':
                    c=h(.019+.115*a,.083*s,.084+at.r(-.013,.021));t=-u*.029+w*.009
                else:
                    c=h(.16+.139*a,.071*s,(-.036 if at.deer else .055)+at.r(-.013,.012))
                    t=-u*.018-w*.009
                if region=='brow':n=unit(s*v+.475*w)
                else:n=unit(s*v+.11*u)
                t=t*at.r(.61,1.38)
                curves.append(vec([c,c+t*.45+.0015*w,c+t]));dirs.append(n)
                rr.append([.00017,at.r(.00044,.0009),.00016]);mats.append(g.bronze if i%4 else g.dark)
    at.marks(at.field,curves,dirs,rr,mats,.00008,.116,4)
def portrait(at):
    eyes(at);nose(at);mouth(at);ears(at);engraved_fur(at)
