"""Stone carvers' repeated profiles. Horizontal drawings use U east, V north. Metres."""
from math import *
from mathutils import Vector as V
import common as g
from common import stone,lite,deep,grey,limestone,cream,slate,wetstone,teal,celadon,gold,bronze,oxide
from common import cube,prism,frieze,skin,orb,cyl,lathe,rod,line,arc,loop,flush
def bay(u=0,v=0,z=0,a=0):
    g.frame(-v,u,z,pi/2+a)
def local(u,v,z=0):return [-v,u,z]
def release():g.frame()
def flip(P):return [(-u,z) for u,z in P[::-1]]
def lr(P):return flip(P[1:] if abs(P[0][0])<1e-7 else P)+P
def spline(P,m=5,closed=False,tight=.5):
    P=[V(p) for p in P]
    out=[]
    for i in range(len(P) if closed else len(P)-1):
        p=P[i];q=P[(i+1)%len(P)]
        v=tight*(q-(P[i-1] if i or closed else p))
        w=tight*((P[(i+2)%len(P)] if i+2<len(P) or closed else q)-p)
        for k in range(m):
            t=k/m;h=t*t;f=t*h
            out.append(tuple((2*f-3*h+1)*p+(f-2*h+t)*v+(3*h-2*f)*q+(f-h)*w))
    if not closed:out.append(tuple(P[-1]))
    return out
def offset(P,d,closed=False):
    a=[V(p) for p in P];Q=[]
    for i,b in enumerate(a):
        u=b-a[i-1] if i or closed else a[1]-b
        v=a[(i+1)%len(a)]-b if closed or i<len(a)-1 else u
        u=u.normalized();v=v.normalized()
        n=V((u.y+v.y,-u.x-v.x))/max(.45,1+u.dot(v))
        Q.append(tuple(b+n*d))
    return Q
def rail(P,y,r,m=lite,n=7,closed=False):
    line([(x,y,z) for x,z in (P+[P[0]] if closed else P)],r,m,n)
def edge(P,y,d,w,m=stone):
    frieze(offset(P,w/2)+offset(P,-w/2)[::-1],y,d,m)
def relief(P,y,w,h,m=stone,back=deep,lips=True):
    edge(P,y+h*.20,h*.82,w,m)
    edge(P,y-h*.21,h*.19,w*.727,back)
    for k in (-1,1):
        rail(offset(P,w*k*.442),y-h*.187,w*.071,lite)
        if lips:rail(offset(P,w*k*.301),y-h*.302,w*.038,m,6)
def pad(x,y,z,w,d,h,ma=stone,t=.12):
    a=w*.5;b=d*.5;k=min(t,a*.8,b*.8)
    pp=[(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)]
    prism([(x+u,y+v) for u,v in pp],z,z+h,ma)
def rosette(x,y,z,r,m=lite,n=8,base=limestone):
    orb(x,y+.021*r,z,r*.92,.18*r,r*.92,base,max(n*2,12),6)
    for j in range(n):
        a=tau*j/n
        orb(x+sin(a)*r*.559,y-r*.145,z+cos(a)*r*.559,r*.88*sin(pi/n)*.61,r*.204,r*.432,m,8,4,a)
    arc(x,y-.2*r,z,r*.915,r*.915,.054*r,m,0,tau,max(22,3*n))
    orb(x,y-r*.315,z,.285*r,.192*r,.285*r,cream,10,6)
def shell(x,y,z,w,h,m=lite,n=11,opening=1.36,up=1):
    # One continuous face, a closed return and a dressed back bedded into the pier.
    nc=8*n+1;dx=2*opening/(nc-1);ny=12
    def at(t,k,back=False):
        a=-opening+k*dx
        lobe=(.5-.5*cos(k*pi/4))**.714
        r=t*(.96+.084*lobe)
        y0=y-h*(.124*sin(pi*t)+.121*lobe*sqrt(t)+.015)
        if back:y0+=h*(.105+.055*(1-t)+.086*lobe)+.011
        return (x+w*.485*sin(a)*r,y0,z+up*h*(.23+.714*cos(a))*r)
    grid=[.071+.929*i/(ny-1) for i in range(ny)]
    vt=[at(t,k,back) for back in (False,True)for t in grid for k in range(nc)]
    xf=[];N=ny*nc
    for j in range(ny-1):
        for k in range(nc-1):
            i=j*nc+k
            f=(i,i+1,i+1+nc,i+nc);xf.extend((f,tuple(u+N for u in f[::-1])))
    border=(list(range(nc-1))+[j*nc+nc-1 for j in range(ny-1)]+
        list(range(N-1,N-nc,-1))+[j*nc for j in range(ny-1,0,-1)])
    xf.extend((a,a+N,b+N,b)for a,b in zip(border,border[1:]+border[:1]))
    g.add(vt,xf if up>0 else [p[::-1] for p in xf],m,True)
    line([at(1,k) for k in range(nc)],h*.033,stone,9)
    for k in range(4,nc,8):
        line([at(t,k)for t in grid],[h*(.012+.018*max(0.,sin(t*pi))**.8)for t in grid],cream,8)
    orb(x,y-.07*h,z+up*h*.078,w*.141,h*.142,h*.124,limestone,18,9)
def feather(P,y,r,m=lite,alt=cream):
    Q=spline(P,4)
    pts=[];l=len(Q)
    for j,(x,z) in enumerate(Q):
        f=j/(l-1);w=r*(.042+sin(pi*(f**1.21))**.68)
        a,b=Q[max(j-1,0)];c,d=Q[min(j+1,l-1)]
        t=atan2(d-b,c-a);b=sin(t)*w;c=-cos(t)*w
        pts.append([(x+b*s,y-w*e,z+c*s) for s,e in ((-1,0),(-.7,.4),(-.13,.49),(0,.72),(.13,.49),(.7,.4),(1,0),(0,-.17))])
    skin(pts,m,True,True,True)
    line([q[3] for q in pts],r*.057,alt,5)
def scroll(x,y,z,a,b,r,sign=1,rot=0,m=lite,turns=1.26,leaf=True):
    P=[];R=[]
    for i in range(34):
        f=i/33;t=f*tau*turns;v=1-.923*f
        q=sign*cos(t)*a*v;w=sin(t)*b*v
        P.append((x+q*cos(rot)-w*sin(rot),y+r*.15-r*(.34*f+.224*sin(pi*f)),z+q*sin(rot)+w*cos(rot)))
        R.append(r*(1.19-.74*f+.13*sin(pi*f)))
    line(P,R,m,8)
    if leaf:
        for k in (-1,1):
            Q=offset([(X,Z)for X,Y,Z in P],k*r*.55)
            line([(X,p[1]-w*.796,Z)for (X,Z),p,w in zip(Q,P,R)],[s*.124 for s in R],cream,6)
        orb(*P[-1],r*.67,r*.61,r*.67,m,8,5)
def oval(x,y,z,r,m=lite):
    orb(x,y,z,.69*r,.55*r,r,m,14,7)
    for k in (-1,1):
        feather([(x,y0)for y0 in (z-r*.78,z,z+r*.74)] if not k else [(x+k*r*.12,z-r*.91),(x+k*r*.73,z-r*.41),(x+k*r*.86,z+r*.36),(x+k*r*.29,z+r*.84)],y-.22*r,r*.22,m)
def drops(x,y,z,k=1,m=lite):
    for j in range(3):
        w=k*(.253-.031*j);h=z-k*(.26+.493*j)
        for s in (-1,1):
            orb(x+s*w*.42,y,h,w*.48,w*.7,w,m,8,6,-s*.35)
        orb(x,y-w*.27,h-w*.23,w*.41,w*.586,w*1.01,cream,9,5)
        orb(x,y,h+w*.91,w*.336,w*.36,w*.31,deep,8,4)
    line([(x,y-k*.035,z-k*1.392),(x,y,z-k*1.517),(x,y+.006*k,z-k*1.731)],[k*.059,k*.029,k*.041],m,9)
    orb(x,y,z-k*1.8,k*.058,k*.062,k*.195,m,14,8)
def cone(x,y,z,k,m=stone):
    # Pinecone finial with staggered scales.
    orb(x,y,z+.335*k,.242*k,.242*k,.367*k,m,12,7)
    for j in range(5):
        h=.134+.099*j;d=.246*sqrt(max(.02,1-((h-.307)/.37)**2))
        for i in range(8):
            a=tau*(i+.5*(j%2))/8
            orb(x+cos(a)*k*d*.934,y+sin(a)*k*d*.934,z+k*h,.052*k,.085*k,.104*k,lite,6,4,.18-.098*j,a)
    orb(x,y,z+.668*k,.073*k,.073*k,.116*k,m,9,5)
def vase(x,y,z,k=1,m=stone,finish='bud'):
    profile=[(0,.35),(.07,.37),(.12,.325),(.16,.26),(.24,.19),(.285,.2),(.33,.31),(.39,.33),(.46,.314),(.55,.393),(.69,.44),(.92,.386),(1.02,.254),(1.09,.203),(1.174,.246),(1.214,.32),(1.265,.349),(1.31,.316)]
    lathe(x,y,z,[(t*k,r*k)for t,r in profile],m,24,1,.038)
    for j in range(10):
        a=tau*j/10
        orb(x+k*.367*cos(a),y+k*.367*sin(a),z+k*.646,k*.083,k*.133,k*.243,lite,7,5,.21,a)
    for v,r in [(.17,.247),(.366,.325),(1.088,.235),(1.242,.331)]:loop(x,y,z+v*k,r*k,r*k,.029*k,cream)
    if finish=='bud':cone(x,y,z+1.31*k,k*.93,m)
    elif finish=='fern':
        for i in range(9):
            a=tau*i/9
            path=[(x+k*cos(a)*d,y+k*sin(a)*d,z+k*h) for d,h in [(0,1.28),(.076,1.57),(.25,1.76+.15*sin(i*9)),(.44,1.88+.21*sin(i*9))]]
            line(path,[k*w for w in (.04,.088,.102,.008)],g.leaves[2+i%4],6)
def baluster(x,y,z,k=1,n=12):
    lathe(x,y,z,[(u*k,v*k) for u,v in ((0,.124),(.064,.124),(.093,.097),(.15,.056),(.253,.105),(.342,.126),(.427,.104),(.503,.056),(.538,.051),(.582,.082),(.62,.107),(.65,.106))],stone,n)
def railing(a,b,h,n=0,finials=True):
    # Straight stretches, split on real pier centres; k spans 1m including rails.
    length=dist(a,b);theta=atan2(b[1]-a[1],b[0]-a[0])
    u=(b[0]-a[0])/length;v=(b[1]-a[1])/length
    N=n or max(1,round(length/3.12))
    for j in range(N+1):
        x=a[0]+length*u*j/N;y=a[1]+length*v*j/N
        for t,W,H,ma in ((.12,.53,.24,limestone),(.54,.38,.65,lite),(.885,.46,.085,deep),(.996,.562,.14,stone)):
            cube(x,y,h+t,W,W,H,ma,theta)
        if finials:vase(x,y,h+1.072,.486,stone)
        if j==N:continue
        w=length/N
        for t,dz,wd,ma in ((.092,.182,.381,stone),(.21,.056,.315,deep),(.934,.113,.34,stone),(1.017,.055,.379,lite)):
            cube(x+w*u*.5,y+w*v*.5,h+t,w,wd,dz,ma,theta)
        nn=max(1,round((w-.39)/.334))
        for i in range(nn):
            lam=.195+(i+.5)*(w-.39)/nn
            baluster(x+u*lam,y+v*lam,h+.235)
def torus3(c,n,r,t,m,seg=28,q=6):
    a=V(n).normalized();b=a.orthogonal().normalized();d=a.cross(b)
    line([V(c)+(b*cos(j*tau/seg)+d*sin(j*tau/seg))*r for j in range(seg+1)],t,m,q)
def threeframe(o,a,b):
    x=V(a).normalized();z=x.cross(V(b)).normalized();y=z.cross(x)
    return lambda u,v,w:tuple(V(o)+x*u+y*v+z*w)
