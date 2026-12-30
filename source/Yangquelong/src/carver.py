"""Short relief strokes, carved shell fans, rosettes, cartouches, cast finials and architectural orders.
All dimensions are in metres. A motif faces local -Y and can be instanced around a structure.
"""
import craft as C
from math import *
from craft import Batch,circle,ellipse,res,curve
def arc(x,y,z,rx,rz,start,stop,n=24):
    return [(x+rx*cos(start+(stop-start)*i/n),y,z+rz*sin(start+(stop-start)*i/n))for i in range(n+1)]
def cord(b,points,r,key='light',n=10,rend=None,m=9):
    p=curve(points,res(n,4));rs=r if rend is None else [r+(rend-r)*i/(len(p)-1)for i in range(len(p))]
    b.pipe(p,rs,key,m)
def scroll(b,x,y,z,r,sign=1,key='light',start=-.18,end=1.48,tube=.115,aspect=1.,angle=0):
    pts=[];widths=[];n=res(68,23)
    for i in range(n+1):
        t=i/n;u=(start+t*(end-start))*tau;rr=r*(.069+.94*(1-t)**1.29)
        q=sign*rr*cos(u);h=rr*sin(u)*aspect
        pts.append((x+q*cos(angle)-h*sin(angle),y-.061*r*sin(pi*t),z+q*sin(angle)+h*cos(angle)))
        widths.append(r*tube*(1.05-.72*t))
    b.pipe(pts,widths,key,10)
    b.bead(*pts[-1],widths[-1]*1.55,key,n=12,m=6)
def leaf(b,x,y,z,length,width,angle,key='ivory',bend=0.,roll=0.,lobes=0,ridge=False):
    """A relief leaf with a curled tip, a thick median rib and small side lobes."""
    n=res(16 if lobes else 10,5);m=res(12,6)
    a=cos(angle);h=sin(angle)
    rows=[];vein=[]
    for j in range(n+1):
        t=.012+.976*j/n
        q=length*t;w=width*(sin(pi*t)**.64)*(.87+.21*t)
        if lobes:w*=.89+.11*cos(lobes*tau*t)
        v=width*bend*sin(pi*t)
        d=width*(.28+.49*sin(pi*t)+roll*t**3)
        px=x+a*q-h*v;pz=z+h*q+a*v
        row=[]
        for k in range(m):
            u=cos(tau*k/m)*w
            out=width*.29*sin(tau*k/m)*sin(t*pi)**.58
            ay=y-d-out+.25*w*abs(u/w)**.8
            row.append((px-h*u,ay,pz+a*u))
        rows.append(row);vein.append((px,y-d-.274*w,pz))
    b.skin(rows,key,True)
    if ridge and C.QUALITY>=.60:
        b.pipe(vein,[width*(.078-.047*j/n)for j in range(n+1)],'light'if key in ('ivory','stone','light')else 'honey',7)
def flower(b,x,y,z,r,key='ivory',heart='honey',count=8,amp=.01):
    for k in range(count):
        a=tau*k/count+amp
        leaf(b,x+.089*r*cos(a),y,z+.089*r*sin(a),.91*r,r*.242,a,key,bend=.22)
    b.bead(x,y-.226*r,z,.239*r,heart,ry=.188*r,n=17,m=9)
def shell(b,x,y,z,r,key='light',fillet='ivory',gold='honey',count=9,side='ink'):
    """Fan with fluted tapered lobes and rolled outer lip."""
    if side:
        p=[(x,z+.03*r)]
        p.extend([(x+r*cos(t),z+1.06*r*sin(t))for t in [.185*pi+.63*pi*j/32 for j in range(33)]])
        b.front(p,y+.032*r,.08*r,side)
    for k in range(count):
        t=k/(count-1);theta=pi*(.18+.64*t)
        l=r*(.95+.12*sin(pi*t))
        leaf(b,x+.024*r*cos(theta),y,z+.024*r*sin(theta),l,r*.147,theta,key,roll=.11)
        u=x+l*cos(theta);v=z+l*sin(theta)
        b.bead(u,y-.028*r,v,.112*r,fillet,ry=.086*r,rz=.084*r,n=15,m=9,tilt=theta-pi/2)
        if C.QUALITY>.49:
            cord(b,[(x+.10*r*cos(theta),y-.089*r,z+.10*r*sin(theta)),(x+.32*r*cos(theta),y-.17*r,z+.29*r*sin(theta)),
                    (x+.63*r*cos(theta),y-.18*r,z+.74*r*sin(theta)),(u,y-.067*r,v)],.016*r,fillet,10,.027*r,7)
    b.pipe(arc(x,y+.007*r,z,1.026*r,1.143*r,.184*pi,.816*pi,res(48,16)),.041*r,fillet,12)
    for d in [-1,1]:
        scroll(b,x+.22*r*d,y-.177*r,z+.103*r,.217*r,d,fillet,.52,1.86,.17)
    b.bead(x,y-.17*r,z+.063*r,.167*r,gold,ry=.122*r,rz=.201*r,n=20,m=12)
def sprig(b,x,y,z,h,w,key='light',detail='aqua',d=1,level=3):
    """Suspended leaf chain for a pier or a reveal."""
    tube=min(.023,w*.057)
    for j in range(level):
        s=z+j*h/level;span=h/level
        cord(b,[(x,y,s),(x-.164*w*d,y-.013,s+span*.28),(x+.09*w*d,y-.017,s+span*.62),(x,y,s+span)],tube,key,12)
        for a in (-1,1):
            leaf(b,x,y-.016,s+.15*span,.79*min(w*.67,span*.57),w*.147,pi/2+a*.94,key,a*.4,lobes=3)
            cord(b,[(x,y,s+span*.82),(x+w*a*.28,y-.032,s+.61*span),
                    (x+w*a*.54,y-.043,s+.9*span),(x,y-.031,s+.984*span)],tube*1.05,detail,10)
        b.bead(x,y-.022,s+.35*span,w*.077,detail,n=12,m=7)
def wreath(b,x,y,z,r,wire='gold',foliage='jade',tips='honey',n=18):
    b.pipe(ellipse(x,y,z,r,r*1.05,res(68,24)),r*.059,wire,10,True)
    for i in range(n):
        a=tau*i/n
        sgn=1 if cos(a)>0 else -1
        for sign in (-1,1):
            leaf(b,x+r*cos(a),y-.012*r,z+r*1.05*sin(a),.32*r,.066*r,a+sgn*(pi*.5+sign*.43),
                 foliage if sign>0 else tips,bend=.26*sign,roll=.11)
        if i%3==0:b.bead(x+r*cos(a),y-.07*r,z+r*1.05*sin(a),.048*r,wire,n=12,m=6)
    flower(b,x,y-.08*r,z-r*1.02,r*.206,'ivory',wire,6)
def bouquet(b,x,y,z,h,col='blue',edge='honey',bloom='ivory',flared=False,ornate=True):
    """A raised, lobed glazed vase with a small flame or a foliate spray."""
    u=h
    profile=[(0,.159),(.031,.16),(.045,.134),(.065,.115),(.093,.134),(.118,.107),(.159,.077),(.204,.076),(.244,.113),(.282,.143),(.371,.179),(.441,.185),(.514,.176),(.576,.142),(.614,.105),(.651,.093),(.689,.127),(.705,.137),(.729,.128)]
    b.turn(x,y,[(z+u*a,u*r)for a,r in profile],col,38)
    for p,r,w in [(.032,.157,.014),(.107,.125,.011),(.225,.102,.016),(.625,.106,.010),(.707,.136,.014)]:b.ring(x,y,z+u*p,r*u,w*u,edge,34,8)
    if ornate and C.QUALITY>.4:
        for j in range(12):
            theta=tau*(j+.5)/12;s=.5 if j%2 else 1.
            path=[]
            for k,r in profile[7:16]:
                a=theta+.13*sin(12*k);path.append((x+r*u*cos(a),y+r*u*sin(a),z+u*k))
            b.pipe(path,.0095*u,edge,7)
    for d in (-1,1):
        cord(b,[(x+d*.082*u,y,z+.182*u),(x+d*.29*u,y,z+.255*u),(x+d*.342*u,y,z+.629*u),(x+d*.143*u,y,z+.569*u)],
            .029*u,edge,18,.018*u,11)
    if flared:
        for j in range(9):
            a=tau*j/9
            start=len(b.v);leaf(b,0,-.023*u,z+.693*u,.288*u,.063*u,pi*.5,bloom,roll=1.85,bend=.09)
            b.xy_transform(start,a,x=x,y=y)
        b.bead(x,y,z+.895*u,.07*u,edge,rz=.105*u,n=20,m=10)
    else:
        b.turn(x,y,[(z+u*q,u*r)for q,r in [(.713,.096),(.748,.118),(.77,.122),(.818,.102),(.85,.043),(.88,.031),(.897,.042)]],bloom,32)
        b.bead(x,y,z+.939*u,.061*u,edge,n=29,m=15)
def pearl_rect(b,x,y,z,w,h,gap,r=.022,key='ivory'):
    for s in [-1,1]:
        for xx,zz in [(w,0),(0,h)]:
            n=max(2,round(max(xx,zz)/gap))
            for j in range(n):
                t=(j+.5)/n-.5
                b.bead(x+(xx*t if xx else s*w/2),y,z+(zz*t if zz else s*h/2),r,key,n=12,m=7)
def stair_frame(b,x,y,z,w,h,width=.10,key='stone',depth=.082,lower=True,r=0.):
    """Front-moulding outer dimensions, wall face y. z at centre height."""
    for d in (-1,1):
        b.box(x+d*(w-width)/2,y-depth/2,z,width,depth,h,key,r)
    b.box(x,y-depth/2,z+(h-width)/2,w-2*width,depth,width,key,r)
    if lower:b.box(x,y-depth/2,z-(h-width)/2,w-2*width,depth,width,key,r)
def panel(b,x,y,z,w,h,face='shadow',key='light',trim='gold',elaborate=True):
    b.box(x,y-.026,z,w,.063,h,face)
    q=min(w,h)*.061
    stair_frame(b,x,y-.05,z,w+.56*q,h+.56*q,q,key,.078)
    clip=min(h*.09,w*.18)
    a=w*.5-1.39*q;c=h*.5-1.39*q;d=clip*.6
    points=[(-a,-c+d),(-a+d,-c),(a-d,-c),(a,-c+d),(a,c-d),(a-d,c),(-a+d,c),(-a,c-d)]
    b.pipe([(x+u,y-.092,z+v)for u,v in points],q*.223,trim,11,True)
    if elaborate and h>.45:sprig(b,x,y-.112,z-h*.377,h*.754,w*.63,key,trim,level=max(2,min(5,int(h/w))))
def base_pilaster(b,x,y,z,w,h,d,key='stone',line='light',inset='shadow',finely=True):
    """A rectangular shaft and an applied volute capital. Origin at bottom on wall plane."""
    levels=[(0,1.30,1.29),(.056,1.30,1.29),(.066,1.17,1.24),(.082,1.13,1.20),(.09,1.21,1.18),(.101,1.0,1.),(.824,.96,.97),(.837,1.14,1.14),(.851,1.08,1.09),(.88,1.15,1.18),(.918,1.24,1.22),(.953,1.27,1.29),(.967,1.46,1.46),(1.,1.46,1.46)]
    b.square_profile(x,y-d*.35,[(z+h*a,w*r,d*g)for a,r,g in levels],key,.03*w,3)
    for v,wid,dd,th in [(.049,1.325,1.32,.012),(.084,1.254,1.249,.011),(.828,1.143,1.2,.014),(.869,1.192,1.26,.014),(.952,1.42,1.432,.017),(.984,1.54,1.54,.016)]:
        b.box(x,y-.35*d,z+h*v,w*wid,d*dd,th*h,line,.037*w,3)
    panel(b,x,y-.842*d,z+.465*h,.745*w,.68*h,inset,line,'ivory',finely)
    for dx in [-.406,.406]:
        scroll(b,x+dx*w,y-1.08*d,z+.905*h,w*.19,copysign(1.,dx),line,.135,1.55,.185)
    for j in range(5):
        leaf(b,x+(j-2)*w*.19,y-.967*d,z+.848*h,.072*h,w*.098,pi/2-.12*(j-2),line,bend=.1,lobes=3)
    flower(b,x,y-1.113*d,z+.924*h,.143*w,line,'honey',7)
def turned_column(b,x,y,z,r,h,base='foot',stone='stone',cap='light',accent='honey'):
    """Entasis follows a shallow convex curve, with a continuous stepped base."""
    rows=[(0,1.49),(.026,1.49),(.038,1.25),(.055,1.34),(.067,1.27),(.08,1.14),(.093,1.20),(.112,1.07),(.145,1.0),(.25,1.018),(.37,1.005),(.58,.967),(.79,.917),(.82,.906),(.833,1.038),(.851,.98),(.877,1.04),(.906,1.21),(.926,1.31),(.946,1.325),(.959,1.39),(.969,1.51),(.99,1.55)]
    b.turn(x,y,[(z+k*h,t*r)for k,t in rows],stone,48)
    for u,q,w in [(.036,1.32,.087),(.059,1.32,.072),(.103,1.12,.064),(.134,1.016,.046),(.826,.982,.061),(.847,1.03,.048),(.934,1.34,.071),(.968,1.51,.068)]:
        b.ring(x,y,z+u*h,q*r,w*r,base if u<.08 else cap,46,10)
    b.box(x,y,z+.99*h,r*3.18,r*3.18,.032*h,cap,.071*r,3)
    for i in range(12):
        a=i*tau/12
        index=len(b.v)
        leaf(b,0,-1.014*r,z+.846*h,.075*h,.29*r,pi/2,cap,bend=.25,roll=1.27,lobes=3,ridge=True)
        b.bead(0,-1.29*r,z+.95*h,.122*r,accent,n=12,m=6)
        b.xy_transform(index,a,x=x,y=y)
