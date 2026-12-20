"""Qianlong-period Haiyantang, west hall. All distances in metres.

The eleven-bay elevation is grouped 2|2|3|2|2. World +Y points east,
+X south. A local façade is drawn facing -Y. Positive 'd' in an
architectural profile means projection outward, i.e. -local Y.

The dimensions control the reconstruction, not conservation surveys.
See docs/arch-log.md for picture references, assumptions and comparisons.
"""
import math, random
from math import pi, tau, sin, cos, atan2, sqrt
from functools import partial
import bpy
from mathutils import Vector as V
import common as g

# Use the project's common palette, with the detailed shaders assigned by lookdev.
from common import (stone, lite, deep, grey, wall, inset, teal, jade, roof,
                    tile, tile2, gold, bronze, oxide, patina, dark, shadow,
                    glass, pane, wood, redwood, brick, slate, limestone,
                    marble, rose, bronzelight, cream, umber, celadon,
                    timber, copper, eavegold)
from common import (add, cube, prism, frieze, skin, lathe, cyl, line, rod, orb,
                    stripe, lerp, group, flush, frame)
# North and south limits, including end pavilions. The ground-storey aprons
# and balcony railings extend westward beyond the upper walls of the wings.
END=23.40
MID=6.75
OUT=14.10
XV=(END+OUT)/2
XN=(OUT+MID)/2
LOW=0.48
HIGH=5.20
CORN=11.03
TOP=11.13
THK=.48
TIER=((0.,MID,-1.11,-1.11,11.65),
      (MID,OUT,2.96,2.96,10.45),
      (OUT,END,.08,1.85,11.65))
# Deterministic details, independent of the garden and other modules.
_CACHE={}
_PARTS=[]
_rand=random.Random(1759)
def part(key,name,fn,x=0,y=0,z=0,angle=0,bevel=0):
    """Place linked geometry only for truly identical parts. Origins on the join."""
    if key in _CACHE:
        ob=_CACHE[key].copy()
        g.col.objects.link(ob)
        ob.name=name
    else:
        assert not g.pts, 'Unflushed geometry before '+name
        frame()
        fn()
        frame()
        ob=flush(name,bevel)
        assert ob is not None,'Empty architecture module '+name
        if bevel:
            b=ob.modifiers[-1]
            b.segments=1
            b.angle_limit=.90
            b.use_clamp_overlap=True
        _CACHE[key]=ob
    ob.location=(x,y,z)
    ob.rotation_euler[2]=angle
    _PARTS.append(ob)
    return ob

def fp(key,name,fn,base,dx=0,d=0,z=0,bevel=0):
    """Position part relative to the current wall centre."""
    x,y,theta=base
    return part(key,name,fn,x+dx*cos(theta)+d*sin(theta),y+dx*sin(theta)-d*cos(theta),z,theta,bevel)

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
    n=max(n,round(n*1.49))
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
    n=round(n*(1.82 if w>.16 else 1.29))
    for i in range(n+1):
        t=i/n;a=start+tau*t*turns;l=(1-.945*t)**1.35
        p.append((x+rev*w*cos(a)*l,z+h*sin(a)*l))
    roll(p,d,r,m,r*k,'b',False,False,lambda t:(1.071-.766*t))
def leaf(x,d,z,dx,dz,w,relief,m=lite,bend=0,saw=False,rib=False,n=6):
    """Carved lanceolate leaf with a convex central vein, recurved lip and fluting."""
    l=max(.00001,math.hypot(dx,dz));nx=-dz/l;nz=dx/l
    rings=[];ribpath=[]
    n=round(n*(1.64 if l>.158 else 1.19))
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


# ------------------ fabric: real openings, jamb depth, rooms -----------------
def footprint(upper):
    f=[0]*3;e=[0]*3
    for i,(lo,hi,fw,fu,ew) in enumerate(TIER):f[i]=fu if upper else fw;e[i]=ew
    return [(-END,f[2]),(-OUT,f[2]),(-OUT,f[1]),(-MID,f[1]),(-MID,f[0]),
            (MID,f[0]),(MID,f[1]),(OUT,f[1]),(OUT,f[2]),(END,f[2]),
            (END,e[2]),(OUT,e[2]),(OUT,e[1]),(MID,e[1]),(MID,e[0]),
            (-MID,e[0]),(-MID,e[1]),(-OUT,e[1]),(-OUT,e[2]),(-END,e[2])]
def shell_band(upper,profile,m):
    # True mitred returns on all four sides, including four internal corners.
    p=footprint(upper);edges=[]
    for i,(x,y) in enumerate(p):
        u,v=p[(i+1)%len(p)]
        a=math.hypot(u-x,v-y)
        edges.append(((v-y)/a,(x-u)/a))
    rings=[]
    for z,t in profile:
        rings.append([(x+t*(edges[i-1][0]+edges[i][0]),y+t*(edges[i-1][1]+edges[i][1]),z) for i,(x,y) in enumerate(p)])
    skin(rings,m,True,False,False)
def structure():
    # Stone plinth, continuous deck below the two projecting end balconies.
    # Butt joints occur only at actual sill levels.
    p=footprint(False);q=footprint(True)
    prism(p,-.19,LOW-.046,limestone)
    prism(p,LOW-.046,LOW,cream)
    prism(p,4.745,5.128,limestone)
    prism(p,5.128,HIGH,stone)
    prism(q,10.64,TOP,stone)
    shell_band(False,[(-.087,.018),(-.02,.142),(.094,.142),(.109,.116),(.282,.113),(.291,.093),(.32,.092)],grey)
    shell_band(False,[(.31,.083),(.327,.142),(.364,.157),(.418,.146),(.44,.188),(.478,.188),(.491,.02)],stone)
    # First continuous string and the balcony cornice.
    shell_band(False,[(4.491,-.014),(4.508,.091),(4.541,.114),(4.557,.083),(4.632,.083),(4.664,.157),
                      (4.723,.169),(4.740,.15),(4.788,.229),(4.85,.259),(4.889,.269)],limestone)
    shell_band(False,[(4.883,.255),(4.898,.302),(4.938,.302),(4.95,.343),(5.052,.343),(5.085,.397),
                      (5.163,.397),(5.186,.374),(5.205,.345),(5.205,-.04)],lite)
    # Slender upper base.
    shell_band(True,[(5.20,-.01),(5.211,.092),(5.313,.092),(5.326,.114),(5.369,.114),(5.38,.04),(5.38,-.008)],limestone)
    # Architrave, pelmet below the richly cut cornice and shadow line.
    shell_band(True,[(10.038,-.009),(10.038,.079),(10.105,.079),(10.15,.133),(10.187,.132),(10.24,.188),
                     (10.288,.209),(10.302,.233),(10.346,.233),(10.353,.123),(10.69,.123)],stone)
    shell_band(True,[(10.357,.122),(10.377,.141),(10.68,.141),(10.699,.119)],slate)
    shell_band(True,[(10.347,.133),(10.362,.181),(10.407,.177),(10.418,.139)],limestone)
    shell_band(True,[(10.559,.128),(10.574,.226),(10.612,.241),(10.622,.137)],deep)
    shell_band(True,[(10.701,.262),(10.722,.367),(10.738,.386),(10.755,.383),(10.77,.326)],inset)
    shell_band(True,[(10.652,.107),(10.685,.314),(10.717,.367),(10.753,.374),(10.79,.45),(10.856,.457),
                     (10.90,.531),(10.934,.545),(10.964,.525),(11.018,.568),(11.083,.568),(11.125,.533),
                     (11.135,.519),(11.135,-.054)],lite)
def points(level):
    fp=footprint(level)
    n=len(fp)
    for i,(x,y) in enumerate(fp):
        prev=fp[(i-1)%n];u,v=fp[(i+1)%n];nxt=fp[(i+2)%n]
        dx=u-x;dy=v-y
        l=math.hypot(dx,dy);theta=atan2(dy,dx)
        L=1 if (x-prev[0])*dy-(y-prev[1])*dx>0 else -1
        R=1 if dx*(nxt[1]-v)-dy*(nxt[0]-u)>0 else -1
        base=((x+u)/2,(y+v)/2,theta)
        if abs(dy)<.001:
            zone=0 if abs(base[0])<1 else 1 if abs(base[0])<OUT else 2
            west=dx>0
            name=('西面' if west else '东面')+('正中' if zone==0 else
                 ('北' if base[0]<0 else '南')+('翼' if zone==2 else '次间'))
        else:
            zone=3 if abs(base[0])>END-.005 else 4
            west=False
            name=('南' if base[0]>0 else '北')+('山墙' if zone==3 else '转角 %02d'%i)
        yield i,base,l,L,R,zone,west,name
def holes(zone,west,upper):
    """(axis width, opening bottom and head, transom rise, joinery family)."""
    out=[]
    if zone==0:
        if upper:
            out.extend([(a*(4.04 if west else 4.331),1.76,5.952,9.207,0,'central') for a in (-1,1)])
            out.append((0,2.42 if west else 2.36,HIGH,8.91 if west else 8.74,0,'portal'))
        elif not west:
            out.extend([(a*4.79,1.662,1.01,3.847,.225,'sill') for a in (-1,1)])
            out.append((0,2.36,LOW,3.88,.424,'gallery'))
    elif zone==1:
        out=[(a*1.539,1.61,5.892,8.89,0,'vault') if upper else (a*1.539,1.543,1.01,3.764,.22,'sill') for a in (-1,1)]
    elif zone==2:
        if upper:
            out=[(a*1.816,1.802,HIGH if west else 5.944,8.952,0,'french' if west else 'east') for a in (-1,1)]
        else:
            out=[(a*1.816,1.918 if west else 1.69,LOW if west else 1.028,3.787,.405 if west else .21,
                  'lobby' if west else 'sill') for a in (-1,1)]
    return sorted(out)
def wall_shell(length,L,R,upper,openings):
    t=THK
    a=-length/2;b=length/2;z0,z1=(HIGH,10.64) if upper else (LOW,4.745)
    def v(x,y,z):
        if x==a:x+=L*y
        if x==b:x-=R*y
        return (x,y,z)
    def web(x1,x2,h1,h2,h3,h4):
        if h3<=h1+.00001 and h4<=h2+.00001:return
        def sheet(d):return [v(x1,d,h1),v(x2,d,h2),v(x2,d,h4),v(x1,d,h3)]
        add(sheet(0),[(0,1,2,3)],wall)
        add(sheet(t),[(3,2,1,0)],cream)
    def jamb(x,h,k,rev):
        add([v(x,0,h),v(x,t,h),v(x,t,k),v(x,0,k)],[(3,2,1,0) if rev else (0,1,2,3)],limestone)
    def ledge(x1,x2,h1,h2,rev,m):
        add([v(x1,0,h1),v(x2,0,h2),v(x2,t,h2),v(x1,t,h1)],[(3,2,1,0) if rev else (0,1,2,3)],m)
    start=a
    for x,w,bot,top,rise,kind in openings:
        left=x-w*.5;right=x+w*.5
        web(start,left,z0,z0,z1,z1)
        web(left,right,z0,z0,bot,bot)
        jamb(left,bot,top,False);jamb(right,bot,top,True)
        if bot>z0+.001:ledge(left,right,bot,bot,False,stone)
        path=[(left,top),(right,top)] if not rise else oval(x,top,w/2,rise,16,pi,0)
        for p,q in zip(path,path[1:]):
            web(p[0],q[0],p[1],q[1],z1,z1)
            ledge(p[0],q[0],p[1],q[1],True,limestone)
        start=right
    web(start,b,z0,z0,z1,z1)
    # Corners are mitred, with all visible end planes bound by return walls.
def wing_steps():
    for k in range(4):
        hh=.12*(k+1)
        block(0,1.225-.342*k,hh/2,6.924,.342,hh,limestone)
        xrun(0,hh-.042,6.958,1.395-.342*k,[(-.31,0),(.018,0),(.032,.013),(.037,.027),(.016,.047),(-.307,.047)],stone)
    for i in [-1,1]:
        for k in range(4):
            hh=.151+.119*k
            block(i*3.611,1.225-.342*k,hh/2,.291,.341,hh,stone)
        line([(i*3.613,-1.419,.126),(i*3.613,-.028,.625)],.046,lite,8)
def balcony():
    # Recessed pierced boot balusters. Sections rest on stone rails.
    span=9.014
    def rail(x0,y0,angle,width,n,posts):
        frame(x0,y0,HIGH,angle)
        block(0,0,.073,width,.31,.146,stone)
        block(0,0,.167,width+.012,.371,.045,lite)
        block(0,0,.872,width,.32,.095,stone)
        block(0,0,.944,width+.014,.391,.058,lite)
        block(0,0,.91,width,.357,.048,limestone)
        for i in range(n):
            x=width*((i+.5)/n-.5)
            if any(abs(x-p)<.24 for p in posts):continue
            block(x,0,.233,.187,.204,.091,lite)
            lathe(x,0,.258,[(0,.085),(.041,.087),(.091,.057),(.16,.084),(.226,.123),(.27,.12),
                       (.32,.094),(.419,.052),(.443,.061),(.461,.071),(.483,.068),(.503,.092),(.534,.098)],stone,10,.965)
            block(x,0,.799,.197,.21,.071,lite)
        for p in posts:
            block(p,0,.49,.449,.398,.827,stone)
            block(p,0,.259,.483,.435,.123,lite)
            block(p,0,.855,.53,.433,.104,lite)
            block(p,0,.957,.583,.46,.10,stone)
            casing(p,.202,.542,.325,.368,deep)
            blossom(p,.237,.542,.142,cream,6,celadon)
        frame()
    rail(0,0,0,span,24,[-span/2,0,span/2])
    for j in (-1,1):
        rail(j*span/2,.925,pi/2,1.507,5,[])
def plinth_stones(length,zone,L,R):
    h0=LOW
    # Rusticated stone quoins built in real courses. All other panels remain pink lime plaster.
    for j,join in ((-1,L),(1,R)):
        if zone==4 and join<0:continue
        w0=.88 if zone in [2,3] else .62
        for k in range(9):
            w=w0*(1 if k%2==0 else .79)
            if w>length*.48:w=length*.43
            x=j*(length/2-w*.5+(.052 if join>0 else -.19))
            z=h0+.236+.456*k
            block(x,.062,z,w,.148,.431,stone if k%3 else limestone)
            block(x,.141,z,w-.077,.022,.367,stone)
def band_dentil(length,zone,upper):
    count=max(1,round(length/.252))
    for k in range(count):
        x=length*((k+.5)/count-.5)
        block(x,.22,10.63,.093,.166,.126,lite)
    if zone!=4:
        # Beads separated from the dark soffit, on a slightly projecting rail.
        for i in range(count//2):
            x=length*((i+.5)/(count//2)-.5)
            orb(x,-.154,10.489,.033,.036,.032,cream,6,3)
            for j in (-1,1):
                leaf(x+j*.037,.143,10.48,j*.144,.02,.022,.022,stone,j*.016,False,False,4)
    count=max(1,round(length/1.616))
    for k in range(count):
        x=length*((k+.5)/count-.5)
        if zone in (0,1,2) and k in (1,count-2):continue
        # Paired ogee brackets and soffit returning into the stone frieze.
        poly=[(.124,10.34),(.259,10.34),(.254,10.392),(.235,10.425),(.234,10.474),(.296,10.52),
              (.36,10.526),(.417,10.579),(.426,10.642),(.409,10.697),(.117,10.697)]
        if sum(poly[i-1][0]*poly[i][1]-poly[i][0]*poly[i-1][1] for i in range(len(poly)))>0:poly.reverse()
        skin([[(x+dx,-d,z) for d,z in poly] for dx in (-.121,.121)],lite,True,True,False)
        block(x,.272,10.697,.294,.354,.043,stone)
        for j in [-1,1]:
            orb(x+j*.119,-.344,10.601,.022,.067,.059,limestone,8,4)
        leaf(x,.257,10.371,0,.24,.081,.113,stone,0,False,False,4)
        if zone!=4:
            for j in [-1,1]:
                leaf(x,.278,10.413,j*.081,.115,.037,.053,cream,-.024*j,True,False,5)
            leaf(x,.416,10.58,0,.102,.056,.031,stone,0,False,False,4)


# -------------------- porcelain tile and swept roof ridges ------------------
def rooftop(width,depth,height,hip,wall_end=0):
    """Subroof with a curved rise and discrete drip tiles and headlap bands."""
    a=width*.5;b=depth*.5
    cut=min(b*.81,a-.758) if hip else 0.
    def pt(u,v):
        # Normalised height measured from perimeter to ridge. Both adjacent
        # slopes meet with the same elevation at every point of a hip.
        t=max(0,min(1,1-max(abs(v)/b,(abs(u)-a+cut)/cut if hip else 0)))
        z=height*(t*.495+.505*t**1.83)+(.253 if hip else .049)*(abs(u)/a)**6*(1-t)**2
        return (u,v,z)
    def incline(sg,end):
        full=b if end else a
        def pos(x,t):
            if end:return pt(sg*(a-cut*t),x)
            return pt(x,sg*b*(1-t))
        def cap(x):
            if end:return max(.001,1-abs(x)/b)
            return max(.001,min(1,(a-abs(x))/cut)) if hip else 1
        def off(p,du,dt,dz):
            x,y,z=p
            return (x+sg*dt,y+du,z+dz) if end else (x+du,y+sg*dt,z+dz)
        n=46 if not end else 26
        flipped=(sg>0 and not end) or (sg<0 and end)
        def row(t):
            wide=full-t*(b if end else cut)
            return [pos(wide*(2*i/n-1),t) for i in range(n+1)]
        rows=[row(j/14) for j in range(15 if not end else 14)]
        if end:rows.append(row(.99985))
        skin(rows,roof,False,False,True,flipped)
        r0=rows[0]
        skin([[(x,y,z-.095) for x,y,z in r0],r0],teal,False,False,True,flipped)
        skin([[off(q,0,-.269,-.122-q[2]) for q in r0],[(x,y,z-.095) for x,y,z in r0]],timber,False,False,True,flipped)
        # Individually lapped half-round tiles. Each roll stops at the hip seam.
        n=max(4,round(2*full/.241))
        spacing=2*full/n
        for i in range(n):
            x=-full+(i+.5)*spacing
            run=cap(x)
            if run<.016:continue
            length=b if not end else cut
            steps=max(1,round(run*length/.394))
            m=(tile,tile,tile2,tile,tile2)[(i*23+i//9+int(sg))%5]
            path=[(max(0,j-.042)/steps*run,.019) for j in range(steps)]
            path.extend([(j/steps*run,-.002) for j in range(1,steps+1)])
            path.sort()
            rib=[]
            for t,lip in path:
                p=pos(x,t)
                rib.append([off(p,spacing*.323*sin(k*pi/5-pi/2),.034 if t==0 else 0,-.012+(.091+lip)*sin(pi*k/5)) for k in range(6)])
            skin(rib,m,False,False,True,flipped)
            # Round antefix and projecting pendant below it.
            p=pos(x,0)
            ring=[off(p,.082*cos(tau*k/10),.041,.012+.082*sin(tau*k/10)) for k in range(10)]
            capring=[off(p,.068*cos(tau*k/10),.069,.012+.068*sin(tau*k/10)) for k in range(10)]
            # Plane (tangent, Z) is -Y for front, +X for right-hand hip.
            skin([ring,capring],teal,True,True,True,flipped)
            if i%2==0:
                r=off(p,0,.072,.012)
                orb(*r,.026,.024,.027,jade,6,3)
            if i+1<n:
                p=pos(x+spacing/2,0)
                dr=[(-.107,-.012),(-.071,-.087),(0,-.136),(.071,-.087),(.107,-.012),(.05,.019),(-.05,.019)]
                skin([[off(p,w*k,d,z*k) for w,z in dr] for d,k in [(-.021,1),(.045,.876)]],teal,True,True,False,flipped)
        # Nails set into the fascia, with a fine second bead.
        line([off(p,0,.011,-.089) for p in r0],.021,jade,5)
    for sg in (-1,1):
        incline(sg,False)
        if hip:incline(sg,True)
        else:
            yy=[-b+2*b*i/28 for i in range(29)]
            # Recessed gable below the return tiles covers the void completely.
            skin([[ (sg*(a-.086),t,-.047) for t in yy],
                  [(sg*(a-.086),t,pt(sg*a,t)[2]-.004) for t in yy]],wall,False,False,False,sg<0)
            line([pt(sg*(a-.05),t) for t in yy],.108,teal,7)
            line([(sg*(a-.033),t,pt(sg*a,t)[2]-.115) for t in yy],.063,stone,6)
    # Modelled structural ridge with glazed amber band, dark edge and crown.
    width=2*(a-cut+.075)
    block(0,0,height+.091,width,.341,.184,teal)
    block(0,0,height+.196,width+.041,.315,.056,eavegold)
    block(0,0,height+.255,width,.225,.089,jade)
    rod((-width/2,0,height+.305),(width/2,0,height+.305),.066,teal,10)
    for i in range(round(width/.33)):
        x=width*((i+.5)/round(width/.33)-.5)
        block(x,0,height+.137,.014,.35,.195,tile)
    if hip:
        for s in (-1,1):
            for j in (-1,1):
                path=[pt(s*(a-cut*t/24),j*b*(1-t/24)) for t in range(25)]
                for dz,r,m in [(.06,.138,teal),(.169,.084,eavegold),(.217,.046,jade)]:
                    line([(x,y,z+dz) for x,y,z in path],r,m,8)
                x,y,z=path[0]
                # Curled dragon-fish terminal with an erect tail fin.
                angle=atan2(-j*b,-s*cut)
                frame(x,y,z+.079,angle)
                fish_terminal(.884)
                frame()
        # Crown finial in the shape of a scallop between mirrored scrolls.
        for side in (-1,1):
            x=side*(a-cut)
            lathe(x,0,height+.116,[(0,.173),(.176,.176),(.197,.136),(.265,.115),(.35,.189),(.43,.136),(.541,.06)],teal,16)
            orb(x,0,height+.677,.077,.077,.102,eavegold,9,4)
        splay_foot(0,0,height+.244,[(0,1.142,.191),(.102,1.24,.298),(.174,1.281,.381),(.219,1.059,.344)],teal)
        orb(0,0,height+.519,.312,.18,.162,jade,12,6)
        for y in (-1,1):
            frame(0,0,height+.107,0 if y<0 else pi)
            for j in (-1,1):scroll(.473*j,.126,.404,.296,.306,.112,teal,j,pi*.28,1.12,18)
            palmette(0,.098,.316,.492,.574,jade,7)
            frame()
def fish_terminal(k):
    profile=[(-.39,.014),(-.52,.15),(-.491,.239),(-.313,.318),(-.088,.272),(.179,.148),(.40,.075),
             (.59,.127),(.68,.25),(.657,.393),(.761,.345),(.784,.158),(.857,.034),(.678,.04),
             (.599,-.042),(.33,-.069),(.038,-.012),(-.155,-.052)]
    plate(move(profile,0,0,k),0,.169*k,teal)
    for side in (-1,1):
        # Relief is cut on both cheeks of each finial.
        orb(-.34*k,side*.088*k,.201*k,.056*k,.035*k,.056*k,eavegold,9,4)
        orb(-.348*k,side*.111*k,.204*k,.029*k,.017*k,.025*k,teal,8,4)
        path=route([(-.429,.116),(-.213,.261),(.116,.048),(.407,.041),(.635,.034),(.760,.270),(.712,.301)],6)
        line([(x*k,side*.093*k,z*k) for x,z in path],.025*k,jade,6)
    for i in range(4):
        x=(-.172+.111*i)*k;z=(.248-.053*i)*k
        line([(x,0,z),(x+.071,0,z+.106),(x+.143,0,z+.117)],[.073,.054,.005],jade,6)


# -------------------- layered joinery and stone window heads ----------------
def casement(w,h,rise,kind):
    """Timber frame, separate lights, a glazed fanlight and interior architrave."""
    door=kind in ('french','gallery','lobby')
    back=.137
    clear=w-.181
    z1=.59 if door else .088
    z2=h-.086
    # Outer bronze weather beads return onto a hardwood throat.
    for a in (-1,1):
        x=a*(w*.5-.035)
        block(x,-back-.038,h*.5,.082,.162,h,timber)
        block(a*(w*.5-.023),-.066,h*.5,.039,.048,h,bronze)
        block(a*(w*.5-.075),-.081,h*.5,.028,.049,h,wood)
        block(a*(w*.5+.052),-.474,h*.5,.137,.072,h+.132,wood)
    for b in [.047,h-.046]:
        block(0,-.131,b,w-.111,.113,.092,timber)
        block(0,-.073,b,w-.056,.021,.038,bronze)
    block(0,-.494,h+.078,w+.266,.077,.143,wood)
    if kind=='gallery':
        for j in (-1,1):
            x=w*.245*j
            block(x,-.145,h/2,.486*w,.119,h-.09,timber)
            for z in (h*.286,h*.734):
                block(x,-.08,z,.418*w,.034,h*.384,redwood)
                border(x,-.054,z,.401*w,h*.369,.058,bronze,.083)
                contour(corner(x,z,.304*w,h*.286,.16),-.065,.042,wood)
                blossom(x,-.046,z,.212,bronze,8,gold)
                border(x,-.213,z,.41*w,h*.387,.05,bronze,.081)
    else:
        if door:
            for j in (-1,1):
                x=j*clear*.25
                block(x,-.15,z1*.5,clear*.497,.123,z1,timber)
                casing(x,-.098,z1*.5,clear*.5-.096,z1-.16,wood)
                border(x,-.062,z1*.5,clear*.5-.155,z1-.204,.032,bronze,.064)
                blossom(x,-.056,z1*.5,.148,bronze,7,gold)
                border(x,-.221,z1*.5,clear*.5-.164,z1-.19,.041,wood,.055)
            block(0,-.122,z1-.024,clear,.094,.065,bronze)
        # Real individual panes, cast muntins and two stiles meeting at centre.
        nx=6 if w>1.53 else 4
        nz=max(7,round((z2-z1)/(clear/nx)/1.14))
        dx=clear/nx;dz=(z2-z1)/nz
        for i in range(nx):
            for k in range(nz):
                x=clear*((i+.5)/nx-.5);z=z1+(k+.5)*dz
                tint=pane if _rand.random()<.126 else glass
                # Each small glass light is a shallow closed volume.
                cube(x,.158+_rand.uniform(-.0012,.0012),z,dx-.008,.006,dz-.009,tint,_rand.uniform(-.004,.004))
        for i in range(1,nx):
            x=(i/nx-.5)*clear
            thick=.061 if i==nx//2 else .023
            block(x,-.137,(z1+z2)/2,thick,.076,z2-z1+.009,timber)
            block(x,-.097,(z1+z2)/2,thick*.55,.012,z2-z1,bronze)
        for k in range(1,nz):
            z=z1+k*dz
            block(0,-.14,z,clear,.048,.035 if k==nz//2 else .024,wood)
            block(0,-.113,z,clear,.018,.012,bronze)
    if rise>.01:
        half=w*.5
        arc1=oval(0,h,half,rise,24,pi,0)
        plate(arc1,-.159,.009,glass)
        roll(arc1,-.193,.107,timber,.114,'b')
        roll(arc1,-.08,.049,wood,.021,'r')
        for i in range(1,8):
            a=pi*i/8
            if i==4:block(0,-.114,h+.008,.08,.04,.057,timber)
            rod((.133*cos(a),.124,h+.042*sin(a)),(half*cos(a),.122,h+rise*sin(a)),.0127,bronze,6)
        roll(oval(0,h,.456,rise*.618,16,pi,0),-.131,.027,bronze,.056,'r')
    if door:
        for j in (-1,1):
            x=j*.086
            block(j*.067,-.121,1.191,.123,.076,.317,timber)
            block(x,-.069,1.191,.085,.053,.269,bronze)
            orb(x,.028,1.216,.034,.039,.036,gold,9,5)
            line([(x+.048*cos(a),.016+.048*sin(a),1.164+.066*sin(a)) for a in [i*tau/16 for i in range(17)]],.011,bronzelight,6)
            for z in (.399,1.865,h-.46):
                block(j*(w/2-.084),-.069,z,.14,.034,.049,bronze)
                cyl(j*(w/2-.036),.049,z-.053,.019,.108,gold,8)
def jambs(w,h,rise,kind):
    door=kind in ('lobby','french','gallery')
    half=w/2;rh=.071 if door else -.109
    # Recessed window surround. Fine steps remain legible in side light.
    for j in (-1,1):
        x=j*(half+.119)
        block(x,.069,h*.5,.256,.169,h+.041,stone)
        block(x,.155,h*.5,.179,.038,h+.042,limestone)
        block(j*(half+.038),.192,h*.5,.044,.061,h+.034,lite)
        block(j*(half+.083),.184,h*.5,.024,.033,h+.038,deep)
        block(j*(half+.211),.197,h*.5,.067,.065,h+.045,lite)
        block(j*(half+.259),.134,h*.5,.037,.067,h+.041,stone)
        block(j*(half+.152),.178,h*.5,.022,.019,h+.073,cream)
        for z in (.13,h-.102):
            block(x,.144,z,.32,.309,.18,stone)
            block(x,.158,z+.107,.361,.323,.045,lite)
            block(x,.171,z-.109,.347,.302,.045,limestone)
        if kind in ('central','french','vault','east'):
            for z in (h-.561,h-.307):
                leaf(x,.211,z+.157,.033*j,-.31,.079,.044,lite,-j*.037,True,False,6)
            orb(x,-.217,h-.48,.053,.06,.06,cream,8,4)
            block(x,.209,h-.81,.079,.032,h*.078,limestone)
    if not door:
        width=w+.746
        xrun(0,.002,width,.006,[(-.087,-.182),(.176,-.182),(.193,-.127),(.265,-.106),(.267,-.073),(.34,-.058),(.34,.009),(-.089,.009)],lite)
        block(0,.119,-.209,w+.423,.248,.082,stone)
        for j in (-1,1):
            x=j*(half+.066)
            block(x,.068,-.253,.236,.157,.201,stone)
            leaf(x,.146,-.151,0,-.225,.081,.089,stone,.012,True,False,6)
    else:
        block(0,.096,.034,w+.338,.371,.061,limestone)
    if rise>.01:
        for rx,d,r,m in ((.152,.009,.253,stone),(.064,.157,.054,lite),(.14,.152,.041,limestone),(.227,.157,.072,lite)):
            p=oval(0,h,half+rx,rise+rx,24,pi,0)
            roll(p,d,r,m,.154 if r>.2 else r*.778,'b')
        z=h+rise
        plate([(-.092,z-.07),(-.163,z+.254),(.163,z+.254),(.092,z-.07)],.169,.223,lite)
        blossom(0,.284,z+.133,.111,cream,6,deep)
        if door:
            for j in (-1,1):
                leaf(0,.263,z+.22,j*.35,.082,.063,.054,stone,.037*j,True,False,5)
                leaf(j*.056,.243,z+.153,j*.52,-.021,.056,.047,lite,.062*j,True,False,5)
        return
    block(0,.108,h+.077,w+.543,.231,.154,stone)
    block(0,.166,h+.024,w+.589,.29,.066,lite)
    block(0,.16,h+.156,w+.662,.283,.056,limestone)
    block(0,.163,h+.182,w+.708,.359,.039,lite)
    for j in (-1,1):
        x=j*(half+.117)
        block(x,.171,h-.059,.368,.343,.219,stone)
        scroll(x,.323,h-.079,.118,.111,.041,cream,j,pi*.131,1.,11)
def hood(w,h,kind):
    # Three distinct pediment families, after the west plate.
    half=w*.5
    z=h+.167
    if kind in ('french','east'):
        # A shell and bracts in the triangular tympanum over each balcony door.
        ext=half+.478
        path=[(-ext,z+.079),(0,z+.902),(ext,z+.079)]
        plate([(-ext+.11,z),(0,z+.832),(ext-.11,z)],.106,.24,rose)
        plate([(-ext+.236,z+.045),(0,z+.753),(ext-.236,z+.045)],.224,.049,inset)
        roll(path,.196,.183,stone,.175,'s')
        roll([(x,p+.096) for x,p in path],.279,.063,lite,.123,'b')
        roll([(x*.841,p-.068) for x,p in path],.236,.042,cream,.069,'b')
        for j in (-1,1):
            scroll(j*.787,.247,z+.18,.229,.118,.068,lite,j,pi*.063,1.05,15)
            leaf(.16*j,.263,z+.161,.547*j,.02,.09,.107,lite,.064*j,True,True,6)
            leaf(.134*j,.283,z+.059,.385*j,.286,.076,.097,stone,.025*j,True,False,7)
        palmette(0,.233,z+.06,.364,.474,lite,7)
        blossom(0,.363,z+.093,.129,cream,6,eavegold)
    elif kind=='vault':
        rx=half+.479
        p=oval(0,z+.039,rx,.996,32,pi,0)
        plate(p,.074,.188,rose)
        plate(oval(0,z+.073,rx-.139,.873,27,pi,0),.147,.105,deep)
        roll(p,.132,.192,stone,.211,'s')
        roll(oval(0,z+.029,rx-.113,.897,26,pi,0),.187,.068,lite,.107,'b')
        roll(oval(0,z+.021,rx+.119,1.089,26,pi,0),.207,.058,cream,.052,'r')
        # Radial blocks of the keystoned archivolt.
        for i in range(1,12):
            if i==6:continue
            a=i*pi/12
            roll([((rx-.065)*cos(a),z+.03+.954*sin(a)),((rx+.089)*cos(a),z+.031+1.065*sin(a))],.341,.017,limestone,.011,'q')
        for j in (-1,1):
            scroll(j*(rx-.142),.296,z+.066,.253,.269,.091,lite,j,pi*.53,1.012,17,.951)
            leaf(j*.262,.219,z+.061,j*.636,.154,.114,.128,stone,.107*j,True,True,8)
            leaf(j*.185,.224,z+.163,j*.536,.31,.115,.118,cream,.052*j,True,False,7)
            scroll(j*.57,.238,z+.425,.18,.181,.054,lite,j,pi*.333,1.1,13)
        palmette(0,.206,z+.102,.532,.652,stone,9)
        blossom(0,.329,z+.102,.157,lite,7,eavegold)
        plate([(-.075,z+.91),(-.139,z+1.144),(0,z+1.232),(.139,z+1.144),(.075,z+.91)],.292,.186,lite)
        leaf(0,.384,z+1.106,0,-.218,.078,.034,stone,0,True)
    elif kind=='central':
        # Broken arch drawn about the horizontal rails, with a small raised crest.
        p=route([(-1.337,.014),(-1.318,.255),(-.861,.151),(-.734,.281),(-.439,.524),(-.271,.607),(0,.605),(.277,.607),(.399,.549),(.734,.281),(.883,.16),(1.306,.264),(1.337,.014)],7)
        plate(move(p,0,z),.127,.257,deep)
        plate(move(p,0,z+.081,1.015,1.062),.104,.219,stone)
        roll(move(p,0,z+.079),.197,.167,stone,.186,'s')
        roll(move(p,0,z+.149,1.025,1.038),.222,.078,lite,.111,'b')
        roll(move(p,0,z-.011,.91,.93),.249,.055,cream,.049,'b')
        for j in (-1,1):
            scroll(j*1.172,.31,z+.029,.204,.279,.093,lite,j,.19*pi,1.02,18)
            scroll(j*.529,.26,z+.199,.203,.172,.064,lite,-j,.14*pi,1.01,14)
            leaf(j*.163,.266,z+.043,j*.716,.016,.078,.103,lite,.044*j,True,True,7)
        palmette(0,.265,z+.052,.346,.376,cream,7)
        orb(0,-.265,z+.423,.137,.127,.194,limestone,12,6)
        blossom(0,.377,z+.467,.154,lite,7,celadon)
        leaf(0,.319,z+.606,0,.276,.092,.061,stone,0,True,True,6)
def cartouche(x,d,z,w,h,rich=True):
    # A raised rocaille frame, two pendant fruits and segmented acanthus.
    p=route([(0,-1),(.077,-.819),(.264,-.75),(.492,-.701),(.817,-.677),(.732,-.454),(.707,-.341),
             (.61,-.147),(.627,.075),(.818,.246),(.972,.407),(.921,.596),(.703,.622),
             (.377,.625),(.177,.783),(0,1)],5)
    p=move(mirrorhalf(p),x,z,w*.47,h*.47)
    if d<.2:
        plate(p,(d+.036)/2,d+.055,limestone)
    else:
        plate(p,d-.047,.189,limestone)
    contour(p,d+.03,.077*min(1,w),lite,.048,'b')
    for j in (-1,1):
        scroll(x+j*w*.247,d+.098,z+.197*h,w*.242,h*.157,.069*w,cream,j,.48*pi,1.04,15)
        leaf(x,d+.092,z-.213*h,j*.279*w,h*.348,w*.081,.052,cream,-j*w*.089,True,False,7)
        if rich:
            leaf(x+j*.069*w,d+.106,z+.145*h,j*.298*w,.122*h,w*.086,.067,stone,j*w*.068,True,True,6)
            leaf(x+j*.079*w,d+.122,z+.129*h,j*.112*w,.174*h,w*.075,.066,lite,j*w*.027,True,False,6)
            leaf(x+j*.062*w,d+.088,z-.134*h,j*.117*w,-.198*h,w*.067,.077,stone,j*w*.021,True,False,6)
    plate([(x+(.819 if d>.2 else .809)*(u-x),z+.801*(v-z)) for u,v in p],d+.057,.082,stone)
    if d<.3:
        blossom(x,d+.131,z+.031*h,.216*w,lite,7,deep,rich)
    if d<.3:orb(x,-d-.14,z-.251*h,.113*w,.064,.096*h,cream,11,7)
    leaf(x,d+.153,z-.301*h,0,-.152*h,w*.049,.031,stone)


# ----------------- recessed panels, pilasters and door case -----------------
def pilaster(rich=True,w=.567):
    height=4.987
    k=w/.567
    # Four framed stones with narrow setbacks cut into the arrises.
    block(0,.095,2.44,w,.228,4.648,stone)
    block(0,.116,.315,w*1.064,.256,.062,lite)
    for i in range(4):
        zz=.358+i*1.015
        block(0,.173,zz+.466,w*.957,.161,.978,stone)
        block(0,.258,zz+.471,w*.733,.031,.764,deep if rich else limestone)
        border(0,.271,zz+.471,w*.79,.816,.042,lite,.081*k)
        if rich:
            border(0,.276,zz+.471,w*.583,.659,.026,stone,.077*k,'r')
            for j in (-1,1):
                leaf(.019*j,.283,zz+.475,.096*k*j,-.241,.046*k,.034,lite,-j*.041,False,False,4)
                leaf(.024*j,.283,zz+.477,.094*k*j,.239,.046*k,.034,lite,j*.037,False,False,4)
            blossom(0,.301,zz+.471,.123*k,cream,5,deep)
        else:
            plate([(0,zz+.17),(.149*k,zz+.487),(0,zz+.766),(-.149*k,zz+.487)],.282,.029,stone)
            orb(0,-.304,zz+.469,.062,.028,.067,lite,7,4)
        if i<3:
            block(0,.154,zz+.954,w*1.147,.372,.079,limestone)
            block(0,.16,zz+1.007,w*1.13,.377,.046,lite)
        for j in (-1,1):
            block(j*w*.426,.263,zz+.485,.031,.049,.855,cream)
    # Upright neck and two small volutes cupping a palm on the capital.
    block(0,.139,4.383,w*1.128,.358,.095,stone)
    block(0,.159,4.448,w*1.132,.381,.041,lite)
    block(0,.136,4.629,w*.98,.286,.371,limestone)
    for j in (-1,1):
        scroll(j*.219*k,.307,4.708,.151*k,.161,.067,lite,j,.255*pi,1.104,15)
        leaf(j*.038*k,.321,4.515,j*.161*k,.209,.065,.06,stone,.032*j,True,False,6)
    if rich:
        palmette(0,.327,4.483,.185*k,.246,lite,5)
    else:blossom(0,.308,4.593,.126,lite,5,deep)
def single_shaft(w=.476):
    block(0,.089,2.439,w,.211,4.835,stone)
    block(0,.192,2.418,w*.769,.051,4.186,limestone)
    border(0,.222,2.379,w*.798,4.021,.049,lite,.09)
    for z in (.128,.352,4.479,4.783,4.921):
        block(0,.136,z,w*1.264,.303,.141 if z in (.128,4.783) else .066,lite)
    for z in (1.123,2.39,3.697):
        casing(0,.25,z,.324,.417,stone)
        blossom(0,.276,z,.127,cream,6,deep)
    for j in (-1,1):
        scroll(j*w*.353,.223,4.632,.144,.141,.057,stone,j,.31*pi,1.09,13)
def downstairs_pier():
    # Stone pier with a shield and pendant fronds, visible in the 1873 wing photograph.
    block(0,.094,2.064,.791,.244,4.159,stone)
    block(0,.221,1.911,.606,.061,3.039,limestone)
    border(0,.244,1.931,.632,3.176,.074,lite,.107)
    for z,w,d,h,m in [(.091,.98,.397,.182,stone),(.224,.89,.36,.079,lite),(.288,.807,.314,.065,stone),
                       (3.525,.919,.374,.061,lite),(3.654,.87,.285,.217,limestone),(3.90,.918,.368,.247,stone),
                       (4.061,1.024,.474,.096,lite),(4.177,1.063,.482,.078,limestone)]:
        block(0,d*.445,z,w,d,h,m)
    for i in range(4):
        for j in (-1,1):
            leaf(0,.281,3.063-i*.186,j*(.225-.026*i),-.17,.059,.081,stone,-j*.038,True,False,6)
    blossom(0,.311,3.168,.183,lite,7,deep)
    palmette(0,.311,3.676,.372,.266,cream,7)
    for j in (-1,1):
        scroll(j*.273,.352,3.762,.189,.142,.056,stone,j,.107*pi,1.06,14)
    leaf(0,.305,2.461,0,-.423,.066,.056,stone,0,True,True,6)
def end_tablet(upper):
    # Single blind cartouche per storey of each narrow end elevation.
    if upper:
        p=corner(0,2.52,2.747,3.942,.467)
        plate(p,.074,.176,limestone)
        contour(p,.137,.154,stone,.108,'s')
        contour(corner(0,2.52,2.421,3.596,.447),.163,.063,lite,.072)
        plate(corner(0,2.52,2.299,3.477,.434),.166,.047,inset)
        for j in (-1,1):
            contour(oval(0,2.52+j*.518,.71,.833,36),.193,.096,stone,.083)
            for k in (-1,1):
                leaf(.205*k,.238,2.526+j*.561,.701*k,j*.64,.119,.077,cream,.148*j*k,True,True,8)
                scroll(k*.462,.259,2.52+j*.506,.224,.299,.075,stone,k,.726*pi,1.169,16)
            blossom(0,.279,2.52+j*.785,.296,lite,8,celadon,True)
        blossom(0,.298,2.52,.366,stone,8,eavegold,True)
        for j in (-1,1):
            leaf(0,.216,2.52+j*1.12,0,j*.628,.178,.106,cream,0,True,True,8)
            for k in (-1,1):scroll(k*.567,.248,2.52+j*1.20,.398,.387,.076,lite,k,.211*pi,1.07,18)
    else:
        p=corner(0,2.02,3.191,2.578,.395)
        plate(p,.041,.082,rose)
        contour(p,.082,.127,stone,.094)
        contour(corner(0,2.02,2.89,2.281,.314),.086,.042,lite,.046)
        for j in (-1,1):
            for k in range(9):
                w=2.046+(.226 if k%2==0 else 0)
                block(j*(4.86-w/2),.066,.236+.456*k,w,.139,.44,limestone)
        cartouche(0,.129,2.042,1.19,1.518)
def capital(radius,ornate):
    # Ionic capital supported by a convex echinus and an egg-and-dart band.
    lathe(0,0,4.309,[(0,.332),(.071,.361),(.096,.392),(.129,.388),(.177,.34),(.204,.393),(.26,.44),(.32,.456),(.37,.45),(.432,.395),(.573,.416)],lite,36)
    cyl(0,0,4.391,.39,.024,celadon,36)
    cyl(0,0,4.522,.422,.027,limestone,32)
    for i in range(18):
        a=tau*i/18
        orb(.417*cos(a),.417*sin(a),4.616,.059,.072,.081,stone,7,4,0,a)
        if ornate:
            x=.416*cos(a+.173);y=.416*sin(a+.173)
            line([(x,y,4.554),(x*1.073,y*1.073,4.63),(x,y,4.69)],[.003,.022,.009],cream,5)
    splay_foot(0,0,4.774,[(0,.853,.847),(.127,1.023,1.016),(.167,1.082,1.072),(.199,1.06,1.05),(.219,1.112,1.108),(.289,1.117,1.109)],stone)
    block(0,0,5.088,1.217,1.177,.09,lite)
    block(0,0,5.216,1.336,1.202,.175,stone)
    for j in (-1,1):
        cyl(j*.377,-.022,4.707,.128,.034,lite,14)
        rod((j*.387,-.397,4.746),(j*.387,.403,4.746),.197,stone,18)
    for sg in (-1,1):
        # An independent front and rear spiral, joined by the rolled bolster.
        for j in (-1,1):
            pth=[]
            for k in range(36):
                t=k/35;rad=(.257-.226*t)
                a=pi*.546-tau*1.368*t
                pth.append((j*(.385+rad*cos(a)),sg*(.394+.049*t),4.741+rad*sin(a)))
            line(pth,[.051-.024*k/35 for k in range(36)],lite,7)
            orb(j*.384,sg*.442,4.732,.057,.024,.057,cream,8,5)
        rod((-.365,sg*.422,4.982),(.365,sg*.422,4.982),.057,lite,7)
    if ornate:
        palmette(0,.414,4.718,.243,.243,cream,7)
        for j in (-1,1):
            leaf(j*.071,.397,4.51,.231*j,.195,.094,.114,lite,.042*j,True,True,6)
def round_column(ornate=True):
    # The abacus, capital and shaft all meet at physical seats.
    splay_foot(0,0,0,[(0,1.158,1.129),(.087,1.156,1.13),(.111,1.114,1.098),(.284,1.108,1.088),(.307,1.076,1.061),(.342,1.05,1.044)],limestone)
    lathe(0,0,.336,[(0,.521),(.045,.524),(.064,.50),(.079,.453),(.097,.462),(.137,.478),(.169,.466),(.185,.42),(.203,.403),(.231,.38),(.27,.384),(.296,.417),(.341,.421),(.356,.398),(.37,.372)],lite,40)
    cyl(0,0,.563,.395,.025,deep,36)
    n=20
    rows=[]
    for z,r,dep in [(.69,.372,0),(.737,.368,.015),(.791,.367,.026),(1.796,.368,.028),
                    (2.41,.36,.027),(3.825,.333,.026),(4.259,.329,.024),(4.32,.333,.017),(4.357,.333,0)]:
        rr=[]
        for k in range(n*6):
            a=k*tau/(n*6)
            t=(k%6)/5
            R=r-dep*sqrt(max(0.,1-(2*t-1)**2))
            rr.append((R*cos(a),R*sin(a),z))
        rows.append(rr)
    skin(rows,stone,True,True,True)
    capital(.36,ornate)
def entrance_trim(w,h,west):
    # Rusticated stone jambs bordering a pair of inset cast leaves.
    for j in (-1,1):
        x=j*(w*.5+.166)
        block(x,.093,h*.5,.333,.213,h,stone)
        block(x,.217,h*.5,.237,.068,h,limestone)
        for k in [-1,1]:
            block(x+.129*k,.249,h*.5,.056,.082,h,lite)
        block(x,.248,h*.5,.078,.021,h,cream)
        for i in range(16):
            z=.191+i*(h-.293)/16
            leaf(x,.269,z,j*.047,.139,.031,.027,lite,-j*.016,False,False,4)
        block(x,.122,.166,.438,.289,.327,limestone)
        block(x,.16,.34,.472,.363,.076,lite)
        block(x,.157,h-.106,.43,.367,.219,stone)
        block(x,.166,h+.013,.489,.392,.057,lite)
        block(j*(w*.5-.04),-.091,h/2,.122,.212,h,dark)
        block(j*(w*.5+.051),-.476,h/2,.195,.082,h+.143,wood)
    block(0,-.494,h+.079,w+.332,.074,.16,wood)
    # The bronze leaves close against a rebated wooden stop. This also keeps
    # the upper aperture light-tight when viewed from the room.
    block(0,-.199,h-.038,w-.109,.119,.15,timber)
    block(0,-.081,h-.021,w-.072,.164,.044,bronze)
    block(0,-.279,h-.044,w+.082,.038,.151,wood)
    block(0,.083,.066,w+.562,.279,.104,stone)
    block(0,.142,h+.091,w+.732,.306,.172,stone)
    border(0,.184,h*.5+.037,w+.151,h+.016,.056,cream,.021)
    xrun(0,h+.115,w+.959,.081,[(-.119,-.05),(.227,-.05),(.235,0),(.334,.047),(.347,.099),(.398,.137),(.396,.192),(-.117,.192)],lite)
    # Large shell-framed overdoor, subsidiary to the crown over the parapet.
    z=h+.288
    p=route([(0,.934),(.293,.92),(.421,.681),(.607,.566),(.854,.452),(1.341,.437),(1.642,.08)],9)
    p=clean([(-x,y) for x,y in p[::-1]]+p)
    plate(move(p,0,z+.061,1.027,1.064),.131,.295,stone)
    plate(move(p,0,z-.013),.149,.326,deep)
    xrun(0,z+.014,3.106,.082,[(-.126,-.027),(.209,-.027),(.244,.002),(.247,.057),
                         (.219,.061),(.190,.139),(-.119,.139)],limestone)
    xrun(0,z+.099,2.749,.139,[(-.146,-.023),(.161,-.023),(.188,.045),(.136,.072),(-.146,.072)],stone)
    for j in (-1,1):
        block(1.409*j,.144,z+.033,.491,.307,.144,stone)
    roll(move(p,0,z+.088),.296,.169,stone,.174,'s')
    roll(move(p,0,z+.198,1.056,1.01),.251,.074,lite,.161,'b')
    for j in [-1,1]:
        scroll(j*.936,.312,z+.272,.37,.267,.121,lite,j,.036*pi,1.073,18)
        leaf(j*.31,.328,z+.246,j*.614,.115,.127,.112,cream,.118*j,True,True,7)
        leaf(j*.408,.303,z+.173,j*.776,-.027,.077,.098,lite,.02*j,True,False,7)
    # The overdoor carries a fluted half-shell. The taller shield is
    # separately cut into the lower end of the gourd-shaped crest above it.
    palmette(0,.417,z+.122,.463,.523,lite,11)
    blossom(0,.523,z+.137,.137,cream,9,eavegold,True)
    for j in (-1,1):
        leaf(j*.053,.467,z+.097,j*.539,.057,.067,.074,lite,.048*j,True,True,7)
        scroll(j*.478,.429,z+.214,.143,.109,.064,stone,j,.381*pi,1.124,17)
    for j in (-1,1):
        block(j*2.243,.263,5.186,1.321,.57,.304,stone)
        block(j*2.243,.507,5.321,1.282,1.209,.151,limestone)
        block(j*2.243,.471,5.424,1.427,1.274,.134,lite)
        block(j*2.243,.486,5.56,1.508,1.384,.148,stone)
        block(j*2.243,.492,5.707,1.638,1.479,.166,lite)
def cast_leaf(w,h,sg,west):
    """Hinge origin is on the jamb. e.g. a 90° local Z rotation opens a leaf."""
    # sg controls extent from hinge to meeting stile.
    mid=sg*(w*.5+.008)
    block(mid,0,h/2,w,.118,h,bronze)
    if sg>0:
        block(w+.005,-.064,h/2,.101,.033,h-.033,bronze)
        block(w+.005,-.089,h/2,.026,.025,h-.064,bronzelight)
    for dx in (-.5,.5):
        block(mid+dx*(w-.065),.064,h/2,.058,.032,h-.014,bronzelight)
        block(mid+dx*(w-.131),.064,h/2,.022,.028,h-.098,oxide)
    for i in (0,1):
        block(mid,.068,.064+i*(h-.128),w-.073,.03,.084,bronzelight)
    # Cast lower and upper panels with a longer central field. The scrolls
    # stay in metal, with gilding confined to worn beading and small bosses.
    for i,(a,b) in enumerate(((.035,.29),(.301,.695),(.706,.965))):
        z=(a+b)*.5*h;ht=(b-a)*h-.059;ww=w-.209
        block(mid,.064,z,ww,.021,ht,dark)
        border(mid,.074,z,ww,ht,.058,bronzelight,.055)
        border(mid,.076,z,ww-.115,ht-.112,.023,gold,.074)
        p=corner(mid,z,ww-.226,ht-.218,min(.213,(ht-.253)*.263))
        plate(p,.084,.034,bronze)
        contour(p,.101,.039,oxide,.028)
        border(mid,-.081,z,ww-.061,ht-.055,.059,bronze,.097)
        if west:
            for j in (-1,1):
                for k in (-1,1):
                    scroll(mid+j*ww*.245,.097,z+k*ht*.289,.119,.128,.036,bronzelight,j,.3*pi,1.136,12)
                    leaf(mid+j*.071,.116,z+k*ht*.128,j*.164,k*ht*.137,.041,.043,bronze,-.059*j*k,True,False,6)
            if i==1:
                for j in (-1,1):
                    leaf(mid,.101,z+j*.061,0,j*ht*.337,.134,.064,bronzelight,0,True,True,9)
                    leaf(mid,.118,z+j*.129,.148*j,ht*.17*j,.059,.039,bronze,.035,False,False,6)
            else:
                for j in (-1,1):leaf(mid,.116,z+.01,.291*j,0,.059,.031,bronzelight,.027*j,True,False,6)
        blossom(mid,.143,z,.192 if i==1 else .137,bronzelight,8,gold,west)
        contour(oval(mid,z,.216 if i==1 else .164,.31 if i==1 else .163,28),.104,.026,bronze,.035,'r')
    for i in range(15):
        for j in (-1,1):
            orb(mid+j*(w*.5-.041),-.091,.133+i*(h-.266)/14,.021,.017,.021,gold,7,4)
    for z in (.341,h*.5,h-.384):
        block(sg*.077,.096,z,.163,.061,.088,bronze)
        cyl(sg*.022,-.087,z-.109,.037,.218,bronzelight,10)
    x=sg*(w-.124)
    block(x,.129,1.291,.164,.051,.276,bronze)
    border(x,.155,1.291,.14,.254,.019,gold,.017)
    orb(x,-.181,1.315,.046,.058,.051,bronzelight,12,6)
    line([(x+.088*cos(t),-.209+.04*sin(t),1.224+.108*sin(t)) for t in [i*tau/22 for i in range(23)]],.016,gold,8)


# ------------------- the parapet, gourd and quadrilobes ---------------------
def vase(x,d,z,k=1):
    def turned(prof,m,n=18,rib=0):
        lathe(x,-d,z,[(h*k,r*k) for h,r in prof],m,n,1,rib)
    turned([(0,.234),(.054,.239),(.108,.197),(.129,.161),(.187,.121),(.232,.117),(.276,.173)],stone)
    turned([(.264,.153),(.296,.194),(.355,.203),(.414,.245),(.488,.241),(.604,.211),(.682,.135),(.705,.119)],lite,36,.054)
    turned([(.68,.116),(.716,.146),(.742,.128),(.774,.184),(.816,.193),(.842,.12)],celadon)
    turned([(.837,.139),(.889,.16),(.97,.068),(1.031,.029)],stone)
    orb(x,-d,z+1.073*k,.071*k,.071*k,.094*k,eavegold,12,6)
    for i in (-1,1):
        p=route([(.135,.677),(.36,.753),(.348,.536),(.277,.466),(.201,.396),(.252,.377),(.228,.36)],5)
        line([(x+i*q*k,-d,z+h*k) for q,h in p],k*.026,cream,6)
def crown_panel(k,west):
    # Long recessed panel shaped like the cloud-collar from the west print.
    x=k*4.232;z=12.018
    q=route([(0,.554),(-.314,.791),(-.682,.619),(-.735,.452),(-.854,.451),(-.946,.454),(-1.016,.369),
             (-1.051,.178),(-1.051,-.188),(-1.016,-.348),(-.94,-.437),(-.846,-.433),(-.732,-.444),
             (-.636,-.656),(-.263,-.714),(0,-.52)],5)
    p=mirrorhalf(q)
    plate(move(p,x,z),.235,.122,inset)
    contour(move(p,x,z,1.1),.263,.128,stone,.091,'s')
    contour(move(p,x,z,.959),.302,.041,lite,.049,'r')
    plate(move(p,x,z,.874),.304,.024,deep)
    for t in (-1,1):
        # Woven stem, bronze leaflets, and a flower cut into the raised field.
        leaf(x,.325,z,t*.472,.345,.115,.087,cream,.096*t,True,True,7)
        leaf(x,.328,z,t*.594,-.33,.085,.09,lite,-.061*t,True,True,6)
        scroll(x+t*.523,.319,z,.235,.229,.042,lite,t,.183*pi,1.138,16)
        leaf(x+.044*t,.373,z-.141,.238*t,-.266,.071,.067,stone,.037*t,True)
        a=x+t*1.354
        casing(a,.223,z,.319,.838,inset)
        block(a,.257,z,.246,.057,.725,inset)
        border(a,.268,z,.246,.764,.034,cream,.043)
        for off in (-1,1):
            leaf(a,.293,z+off*.038,.016*t,.269*off,.066,.052,stone,.011,True)
        blossom(a,.324,z,.089,cream,5,deep)
    blossom(x,.37,z,.289,stone,8,eavegold,True)
    for j in (-1,1):
        a=x+j*.04
        leaf(a,.391,z+j*.048,.008,.368*j,.072,.048,lite,0,True,True,6)
    # Opening arc over the quatrefoil. This is a low relief, not a false window.
    root=12.75
    p=route([(-1.39,0),(-.723,0),(-.531,.47),(0,.47),(.491,.47),(.808,0),(1.407,0)],7)
    plate(move(p,x,root),.118,.429,stone)
    roll(move(p,x,root+.096),.276,.087,lite,.144,'s')
    roll(move(p,x,root+.021),.261,.047,limestone,.106,'r')
    blossom(x,.333,root+.222,.158,cream,7,deep)
    for j in (-1,1):
        scroll(x+j*.823,.33,root+.033,.296,.172,.067,stone,j,.173*pi,1.08,14)
    if west:
        vase_riser(x,.121,13.175,.698)
        vase(x,.121,13.316,.603)
def parapet(west=True):
    # A walled parapet returns behind the ridge; leave no unsupported silhouette.
    block(0,.013,11.972,13.351,.396,1.687,stone)
    block(0,.211,11.988,13.303,.071,1.347,limestone)
    block(0,.141,11.237,13.692,.663,.138,lite)
    block(0,.174,11.343,13.641,.623,.075,stone)
    block(0,.089,12.744,13.52,.553,.096,stone)
    block(0,.096,12.805,13.682,.614,.073,lite)
    # Painted ornamental shafts under the two tiers of porcelain finials.
    for j in (-1,1):
        crown_panel(j,west)
        for axis in (2.211,6.285):
            x=axis*j
            block(x,.156,12.013,.813,.683,1.61,stone)
            border(x,.491,12.013,.683,1.181,.079,lite,.043)
            casing(x,.482,12.01,.551,1.056,inset)
            for u in (-1,1):
                leaf(x,.507,12.027,.171*u,.319,.068,.078,cream,.049*u,True,True,7)
                leaf(x,.52,11.995,.134*u,-.36,.086,.066,stone,-.064*u,True,True,6)
            blossom(x,.584,12.011,.183,lite,7,eavegold,True)
            for zz,ww,dd,hh,m in [(11.269,1.085,.993,.14,stone),(11.394,.912,.876,.096,lite),
              (12.744,.96,.844,.112,stone),(12.866,1.114,.96,.121,lite),(12.954,.907,.807,.074,limestone)]:
                block(x,.135,zz,ww,dd,hh,m)
            vase_riser(x,.154,12.939,.699)
            vase(x,.154,13.077,1.09)
    # Scrolled shouldering profile between the parapet and the pediment.
    p=route([(0,14.236),(.147,14.246),(.352,14.196),(.463,14.053),(.978,13.185),
             (1.23,12.964),(2.292,12.904)],10)
    outer=clean([(-x,z) for x,z in p[::-1]]+p)
    plate(outer+[(2.265,12.693),(-2.265,12.693)],.082,.457,stone)
    roll(outer,.282,.159,lite,.164,'s')
    roll([(x,z-.183) for x,z in outer],.311,.077,limestone,.118,'b')
    for j in (-1,1):
        scroll(j*1.627,.397,13.003,.423,.246,.108,stone,j,.154*pi,1.104,18)
        leaf(j*.569,.372,13.482,j*.836,-.596,.118,.141,cream,-j*.208,True,True,8)
        scroll(j*1.394,.359,12.021,.36,.414,.104,lite,j,.18*pi,1.206,19)
        leaf(j*1.214,.318,11.698,j*.423,-.234,.157,.133,stone,.091*j,True,True,7)
    # An upright vase/gourd with a narrow throat, curved shoulders and heavy lower belly.
    half=route([(0,10.521),(.227,10.547),(.576,10.717),(.539,11.043),
                (.546,11.332),(1.222,11.336),(1.209,11.996),
                (1.217,12.655),(.477,12.981),(.367,13.482),
                (.332,13.623),(.179,13.742),(0,13.745)],9)
    def scale_center(k):
        return [(x*k,12.119+(z-12.119)*k) for x,z in mirrorhalf(half)]
    plate(scale_center(1.12),.423,.548,stone)
    plate(scale_center(.948),.693,.062,celadon)
    contour(scale_center(1.111),.589,.19,stone,.156,'s')
    contour(scale_center(.993),.702,.096,lite,.084,'b')
    contour(scale_center(.912),.71,.047,eavegold,.044,'r')
    contour(scale_center(.848),.716,.032,teal,.023,'b')
    # A high relief of spreading leaves and an upright stylised lotus.
    for j in (-1,1):
        scroll(j*.522,.746,12.078,.364,.374,.108,lite,j,.746*pi,1.153,20,1.12)
        leaf(j*.047,.74,11.558,j*.758,.772,.124,.157,cream,.172*j,True,True,11)
        leaf(j*.096,.751,11.786,j*.517,.817,.113,.173,lite,.11*j,True,True,10)
        leaf(j*.035,.789,12.141,j*.289,.856,.119,.162,stone,.071*j,True,True,10)
        leaf(j*.011,.778,11.601,j*.539,-.014,.097,.091,stone,-.072*j,True,True,8)
        scroll(j*.461,.789,11.592,.219,.167,.068,lite,j,.21*pi,1.17,15)
        for idx in range(3):
            leaf(j*.044,.883,11.706+idx*.148,j*(.477-idx*.104),.463,.091,.122,cream,.062*j,True,True,7)
    palmette(0,.874,11.656,.378,.564,lite,9)
    blossom(0,.941,11.59,.226,cream,8,eavegold,True)
    leaf(0,.749,12.741,0,.561,.119,.113,lite,0,True,True,8)
    # Secondary shield ties the crown into the lintel over the copper leaves.
    cartouche(0,.742,10.626,1.513,1.661,True)
    crest_seat()
    for j in (-1,1):
        scroll(j*.917,.575,10.512,.636,.441,.176,lite,j,.194*pi,1.162,22)
        leaf(j*.361,.613,11.012,j*1.254,-.557,.143,.149,lite,-j*.131,True,True,11)
    block(0,.164,14.23,.741,.688,.119,lite)
    block(0,.173,14.317,.609,.556,.081,stone)
    palmette(0,.279,14.353,.342,.329,teal,7)
def decor(i,base,w,L,R,zone,west,nm,upper,openings):
    label=nm+(' · 楼上' if upper else ' · 楼下')
    for axis,width,bot,top,rise,kind in openings:
        h=top-bot
        if kind=='portal':
            group('A07  正楼 · 铜门与爱奥尼柱')
            fp('seat',nm+' · 柱座承台',portal_seat,base,0,0,HIGH)
            for j in (-1,1):
                leaf_w=width*.5-.109
                ob=fp(('cast',leaf_w,h,j,west),nm+(' · 左扇' if j<0 else ' · 右扇'),
                      partial(cast_leaf,leaf_w,h-.161,-j,west),base,j*(width*.5-.096),-.064,HIGH+.114)
                ob['铰接']='门扇原点设在边轴，可绕本地 Z 轴转动。'
                ob['材质']='铜胎与低浮雕'
                fp(('shaft',west),nm+' · 柱身与双卷柱头',partial(round_column,west),base,j*2.243,.611,HIGH)
            fp(('case',width,h,west),nm+' · 雕花门套',partial(entrance_trim,width,h,west),base,axis,0,bot)
            group('A08  正楼 · 琉璃葫芦冠与女儿墙')
            fp(('crown',west),nm+' · 冠饰、缠枝绶带与葫芦',partial(parapet,west),base)
        else:
            group('A05  正楼 · 玻璃窗扇与铜木格栅')
            tag={'french':'阳台门','east':'翼楼窗','vault':'券窗','central':'正间窗',
                 'sill':'底层弧窗','lobby':'拱门','gallery':'后廊门'}[kind]
            fp(('joinery',width,h,rise,kind),label+' · '+tag,partial(casement,width,h,rise,kind),base,axis,0,bot)
            group('A06  正楼 · 窗套与曲折山花')
            def fn():
                jambs(width,h,rise,kind)
                if upper:hood(width,h,kind)
            fp(('frame',width,h,rise,kind),label+' · '+tag+'石框',fn,base,axis,0,bot)
    group('A09  正楼 · 角柱、墙花与山墙')
    if upper:
        if zone in (0,2,3):
            for j,join in ((-1,L),(1,R)):
                pitch=.682 if zone==3 else .654
                inset_edge=.47 if zone==3 else .364
                width=.566 if zone==0 else .535
                mx=j*(w*.5-inset_edge-.5*pitch)
                fp(('pair',width,pitch),label+' · 双柱通座',partial(pier_joint,width,pitch),base,mx,0,HIGH)
                for k in (0,1):
                    x=j*(w*.5-inset_edge-k*pitch)
                    fp(('pier',west,width),label+' · 成对壁柱',partial(pilaster,west,width),base,x,0,HIGH)
        elif zone==1:
            for j in (-1,1):
                fp('aux-pier',label+' · 框柱',partial(single_shaft,.434),base,j*(w*.5-.348),0,HIGH)
        elif w>1.07:
            for j,join in ((-1,L),(1,R)):
                if join<0 and w<2.59:continue
                fp('return',label+' · 转角框柱',partial(single_shaft,.44),base,j*(w/2-.337),0,HIGH)
        if zone==2:
            fp('hanging',label+' · 吊花',partial(cartouche,0,.054,8.34,1.322,1.972,True),base)
        elif zone==1:
            fp('small-hanging',label+' · 小垂花',partial(cartouche,0,.079,8.83,.624,.956,False),base)
    elif zone==2 and west:
        for x in (-3.373,0,3.373):
            fp('downstairs',label+' · 刻叶柱墩',downstairs_pier,base,x,0,LOW)
    if zone==3:
        fp(('end',upper),label+' · 八角盲龛',partial(end_tablet,upper),base,0,0,HIGH if upper else LOW)


# ------------------- accessible depth and interior fabric --------------------
def portal_seat():
    # This short stone apron is part of the west hall. The applied stair platform
    # and east gallery cover its underside when the whole complex is assembled.
    xrun(0,0,6.118,-.018,[(-.031,-.52),(.249,-.52),(.657,-.319),(.942,-.27),
                         (1.224,-.242),(1.289,-.183),(1.308,-.045),(1.277,-.008),(-.062,-.008)],limestone)
    for j in (-1,1):
        block(j*2.243,.611,-.034,1.205,.061+1.13,.116,stone)
def passage(depth,height):
    # Side screens within each structural threshold. Open centre allows
    # the camera to travel from the main room into the flanking chambers.
    gap=2.128
    for side in (-1,1):
        x=side*(depth+gap)*.25
        w=(depth-gap)*.5
        block(x,0,height*.5,w,.193,height,cream)
        for edge in (gap*.5,depth*.5-.086):
            block(side*edge,0,height*.5,.184,.284,height,timber)
            block(side*edge,0,.189,.239,.319,.378,wood)
            block(side*edge,0,height-.298,.276,.347,.299,wood)
        block(x,0,.686,w-.146,.264,1.139,wood)
        block(x,0,.132,w,.323,.197,timber)
        block(x,0,1.231,w,.304,.156,bronze)
        for j in (-1,1):
            border(x,.132 if j>0 else -.157,.686,w-.411,.756,.061,wood,.099)
            border(x,.096 if j>0 else -.14,2.429,w-.456,1.768,.071,wood,.121)
    block(0,0,height-.106,depth,.304,.216,redwood)
    block(0,0,3.351,gap+.286,.267,.213,timber)
    # Open fretwork over each pass, with paired tracery returning around the corners.
    h=height-3.667
    n=max(2,int(h/.356));dz=h/n
    for k in range(1,n):
        block(0,0,3.456+k*dz,gap,.056,.04,wood)
    for a in range(6):
        xc=(a-2.5)*gap/6
        block(xc-gap/12,0,3.456+h*.5,.042,.055,h,wood)
        for k in range(n):
            zc=3.456+(k+.5)*dz
            p=[(xc,0,zc+dz*.5),(xc+gap/12,0,zc),(xc,0,zc-dz*.5),(xc-gap/12,0,zc),(xc,0,zc+dz*.5)]
            line(p,.014,wood,4)
    for side in (-1,1):
        pts=[(side*1.029,3.274),(side*.688,3.263),(side*.758,3.086),(side*.925,3.025),(side*1.027,2.746)]
        plate(pts,0,.158,redwood)
        scroll(side*.884,.068,3.139,.159,.151,.051,wood,side,.686*pi,1.11,14)
def room(wid,dep,height,great=False):
    # A sparse structural reading, without unsupported claims about furnishings.
    # Dash joints in the flooring reveal the depth of the central chamber.
    sx,sy=wid/round(wid/.807),dep/round(dep/.807)
    nx,ny=round(wid/.807),round(dep/.807)
    for i in range(nx):
        for j in range(ny):
            x=sx*(i-(nx-1)/2);y=sy*(j-(ny-1)/2)
            mat=(stone,limestone,cream,limestone,marble,limestone,cream)[(i*29+j*13+i*j)%7]
            cube(x,y,.004,sx-.006,sy-.006,.012,mat)
    for j in (-1,1):
        cube(j*(wid/2-.185),0,.011,.229,dep,.009,slate)
        cube(j*(wid/2-.35),0,.011,.057,dep-.446,.009,deep)
        cube(0,j*(dep/2-.185),.011,wid-.611,.229,.009,slate)
        cube(0,j*(dep/2-.35),.011,wid-.651,.052,.009,deep)
    # Coffers and transverse beams are raised from the ceiling face.
    cube(0,0,height-.042,wid,dep,.079,cream)
    nx=max(3,int(wid/1.171));ny=max(3,int(dep/1.174))
    for i in range(nx+1):
        x=(i/nx-.5)*wid
        cube(x,0,height-.117,.094,dep,.089,wood)
        cube(x,0,height-.171,.049,dep,.017,gold)
    for i in range(ny+1):
        y=(i/ny-.5)*dep
        cube(0,y,height-.133,wid,.088,.099,wood)
        cube(0,y,height-.181,wid,.053,.016,bronze)
    for i in range(4):
        x=(i/3-.5)*(wid-.138)
        cube(x,0,height-.237,.261,dep,.324,timber)
        cube(x,0,height-.409,.306,dep,.049,wood)
        cube(x,0,height-.442,.177,dep,.018,gold)
        for j in (-1,1):
            y=j*(dep/2-.077)
            cube(x,y,height*.5,.212,.219,height,timber)
            cube(x,y,.161,.317,.344,.306,stone)
            cube(x,y,.349,.34,.354,.087,bronze)
            cube(x,y,height-.481,.438,.42,.204,wood)
            cube(x,y,height-.583,.361,.377,.067,redwood)
    for j in (-1,1):
        y=j*(dep/2-.084)
        cube(0,y,height-.271,wid,.199,.334,timber)
        cube(0,y,height-.437,wid,.229,.065,wood)
        cube(0,y,height-.496,wid,.241,.047,gold)
        if great:
            for x in (-wid*.253,0,wid*.253):
                cube(x,y,height-.217,1.179,.242,.206,redwood)
def tablet():
    # Green and gold surround, inner hall of the lower floor.
    block(0,.031,0,2.023,.079,.762,timber)
    block(0,.085,0,1.966,.041,.711,teal)
    block(0,.119,0,1.82,.038,.56,dark)
    border(0,.116,0,1.936,.674,.047,gold,.044)
    border(0,.137,0,1.796,.543,.023,gold,.024)
    for j in (-1,1):
        for k in (-1,1):blossom(j*.916,.158,.293*k,.043,eavegold,5,gold)
    # Custom brush paths for the three characters, drawn from right to left.
    # This is interpretive lettering. It does not reproduce imperial handwriting.
    def brush(cx,xys):
        path=[]
        for p,q in zip(xys,xys[1:]):
            for i in range(3):
                t=i/3;path.append((cx+(lerp(p[0],q[0],t)-50)*.00449,-.1425,(50-lerp(p[1],q[1],t))*.00449))
        path.append((cx+(xys[-1][0]-50)*.00449,-.1425,(50-xys[-1][1])*.00449))
        line(path,[.007+.0065*max(0,sin(pi*i/(len(path)-1)))**.68 for i in range(len(path))],gold,6)
    glyphs=[
      # 海
      [[(11,15),(24,21),(25,26)],[(8,39),(20,44),(22,49)],[(11,76),(17,79),(29,53),(18,87)],
       [(53,7),(48,19),(39,31),(31,38)],[(45,24),(85,19),(91,22)],[(46,36),(38,71),(84,70),(93,71)],
       [(46,36),(81,33),(78,63),(74,85),(69,91),(60,84)],[(29,55),(92,50)],[(57,39),(65,45)],
       [(54,58),(64,64)]],
      # 晏
      [[(29,9),(29,42)],[(29,11),(70,8),(69,40)],[(30,24),(68,22)],[(30,38),(69,36)],
       [(45,40),(50,47)],[(19,47),(16,56),(13,60)],[(19,50),(83,46),(78,55)],[(44,50),(32,71),(55,78),(81,90)],
       [(9,65),(91,61)],[(66,63),(59,72),(48,80),(31,87),(14,91)]],
      # 堂
      [[(49,6),(49,27)],[(22,11),(32,22)],[(77,10),(65,24)],[(15,25),(11,40)],
       [(15,29),(87,25),(82,38)],[(32,38),(33,58)],[(32,39),(68,36),(66,56)],
       [(33,56),(66,54)],[(50,57),(50,87)],[(23,70),(78,67)],[(8,88),(91,85)]],
    ]
    for cx,data in zip((.566,0,-.566),glyphs):
        for xy in data:brush(cx,xy)
def inside():
    group('A11  正楼 · 室内梁架与地坪')
    for u in (False,True):
        z=HIGH if u else LOW
        height=(10.64 if u else 4.745)-z
        tag='二层' if u else '底层'
        for i,(lo,hi,fl,fu,e) in enumerate(TIER):
            f=fu if u else fl
            width=(2*hi if i==0 else hi-lo)-(.536 if i else .132)
            mid=(e+f)*.5
            dep=e-f-THK*2
            for j in ([0] if i==0 else [-1,1]):
                x=(lo+hi)*j*.5
                part(('inside',i,u),tag+(' · 明三间' if i==0 else (' · 北' if j<0 else ' · 南')+('翼' if i==2 else '次间'))+'梁楣与铺石',
                     partial(room,width,dep,height,i==0),x,mid,z)
    group('A12  正楼 · 楼内通道与花罩')
    for u in (False,True):
        z=HIGH if u else LOW
        height=(10.64 if u else 4.745)-z
        for a in (-MID,MID,-OUT,OUT):
            part(('partition',u),('二层' if u else '底层')+' · 跨间花罩与通道',partial(passage,10.45-2.96-THK*2,height),a,6.705,z,pi/2)
    part('nameboard','楼下西内檐 · 海晏堂横匾（字形推拟）',tablet,0,-.627,3.824,pi)


# --------------------- lap joints, capitals, carved stems --------------------
def pier_joint(w,pitch):
    """Continuous plinth and architrave under two relief pilasters.
    Two separate overlapping abaci would cast a dark seam at their meeting face.
    """
    block(0,.061,2.408,pitch+w*.889,.157,4.734,limestone)
    for z,ww,d,h,m in [(.089,1.315,.323,.184,stone),(.203,1.265,.346,.047,lite),
                      (.245,1.179,.304,.054,limestone),(.286,1.122,.274,.031,stone),
                      (4.837,1.245,.397,.116,stone),
                      (4.922,1.334,.429,.067,lite),(4.969,1.296,.38,.036,limestone)]:
        block(0,d*.46,z,pitch+w*ww,d,h,m)
    # Narrow stone strip down the arris, inset behind the two patterned fields.
    block(0,.147,2.384,pitch-w+.011,.065,4.101,deep)
    block(0,.182,2.371,.031,.024,4.096,cream)

def laurel(x,d,z,dx,dz,breadth,height,m=stone,bend=0,n=4):
    """One acanthus sprig, built from a stem and lobes with curled flanks."""
    length=max(.0001,math.hypot(dx,dz));nx=-dz/length;nz=dx/length
    def point(t):
        off=sin(t*pi)*bend
        return x+dx*t+nx*off,z+dz*t+nz*off
    for j in (-1,1):
        for i in range(n):
            t=(.73*i/n)+.043;u=t+.199+.136*(i/n)
            bx,bz=point(t);tx,tz=point(u)
            w=breadth*(.639+.37*sin(pi*u))
            leaf(bx,d,bz,tx-bx+j*nx*w,tz-bz+j*nz*w,.336*w,height*(.92+.14*t),
                 m,j*-.173*w,True,False,6)
    vx,vz=point(.657)
    leaf(vx,d+.057*height,vz,x+dx-vx,z+dz-vz,breadth*.346,height*.885,m,0,False,False,5)
    spine=[]
    for i in range(9):
        t=i/8
        u,v=point(.92*t)
        spine.append((u,-d-height*(.353+.441*sin(t*pi)),v))
    line(spine,[height*(.306-.24*i/8) for i in range(9)],m,5)

def crest_seat():
    # A thick, flared keystone physically ties the relief to the tall gourd
    # and continues behind the suspended fruit to the entrance lintel.
    shape=mirrorhalf(route([(0,9.865),(.102,9.963),(.194,10.002),(.275,10.038),
                   (.413,10.142),(.299,10.366),(.517,10.686),
                   (.691,10.913),(.404,11.168),(0,11.367)],7))
    plate(shape,.347,.735,stone)
    p=[(-.541,10.608),(-.297,10.146),(-.076,9.994),(.076,9.994),(.297,10.146),(.541,10.608)]
    roll(p,.645,.118,cream,.106,'s')
    for j in (-1,1):
        # The narrow corbels are behind the projecting scrolls, above the
        # dentil row. Each touches both the wall band and the relief.
        p=route([(.284,10.171),(.471,10.511),(1.119,10.243),(1.549,10.675),
                 (1.182,10.633),(1.075,10.947),(.693,10.935)],6)
        plate(move(p,0,0,j,1),.351,.488,stone)
        laurel(.379*j,.631,10.897,.856*j,-.331,.132,.081,lite,-j*.161,4)
        leaf(.523*j,.631,10.529,.51*j,-.044,.076,.092,cream,-j*.187,True,True,8)
    # Leaf stalks spring out of the collar, with a band of overlapping sepals.
    for j in (-1,1):
        line([(j*.021,-.887,10.864),(j*.179,-.918,11.032),(j*.127,-.824,11.338),
              (j*.137,-.821,11.432),(j*.009,-.832,11.618)],[.037,.027,.038,.043,.036],cream,7)
        laurel(.049*j,.851,11.059,.365*j,.259,.088,.074,stone,j*.039,3)
    # Hand-placed grapes in overlapping tiers. The pendent progressively narrows.
    for k,(zz,rr,n) in enumerate([(10.738,.096,4),(10.602,.11,3),(10.463,.094,3),
                                  (10.329,.091,2),(10.193,.084,1)]):
        for i in range(n):
            u=2*i-(n-1)
            d=.918+.029*sin(1.746*i+.271*k)-.013*abs(u)
            orb(u*rr*.83,-d,zz+.013*cos(2*i+k),rr,rr*.943,rr*(.996+.032*k),cream if (i+k)%3 else stone,28,16)
        orb(0,-.856,zz,.123+.071*(n-1),.112,.124,stone,21,12)

def vase_riser(x,d,z,k):
    """Small stone foot below a turned baluster finial."""
    splay_foot(x,d,z,[(0,.64*k,.606*k),(.061*k,.616*k,.591*k),
                      (.119*k,.582*k,.558*k),(.151*k,.574*k,.538*k)],stone)
    lathe(x,-d,z+.128*k,[(0,.289*k),(.048*k,.301*k),(.077*k,.268*k),(.102*k,.244*k)],cream,20)


def build(g):
    """Generate the full eleven-bay west hall. No scene or render settings changed."""
    _CACHE.clear();_PARTS.clear();_rand.seed(1759);frame()
    group('A01  正楼 · 石台基与承重层')
    part('core','西楼 · 连续台基、双层楼板、檐口与层间线脚',structure)
    for upper in (False,True):
        level='上层' if upper else '下层'
        for i,base,w,L,R,zone,west,nm in points(upper):
            openings=holes(zone,west,upper)
            group('A02  正楼 · 实体墙与门窗洞口')
            fp(('shell',w,L,R,upper,tuple(openings)),nm+' · '+level+'墙身',partial(wall_shell,w,L,R,upper,openings),base)
            if not upper:
                group('A03  正楼 · 下层转角与翼端踏步')
                fp(('quoin',w,zone,L,R),nm+' · 分段角石',partial(plinth_stones,w,zone,L,R),base)
                if west and zone==2:fp('steps',nm+' · 下层踏道',wing_steps,base,bevel=.006)
            if upper:
                group('A04  正楼 · 涡卷托座与阳台')
                fp(('dentil',w,zone),nm+' · 檐下牛腿',partial(band_dentil,w,zone,upper),base)
                if west and zone==2:
                    fp('balcony',nm+' · 石栏阳台',balcony,base,0,1.907)
            decor(i,base,w,L,R,zone,west,nm,upper,openings)
    group('A10  正楼 · 四坡与两坡琉璃顶')
    for i,(lo,hi,fw,fu,ew) in enumerate(TIER):
        hip=i==2
        w=2*hi+.112 if not i else (hi-lo+(.117 if i==1 else 1.237))
        d=ew-fu+(-.422 if i==0 else 1.216)
        h=(2.373,1.968,2.621)[i]
        for j in ([0] if i==0 else [-1,1]):
            x=j*(lo+hi)*.5
            part(('tiles',i),('中堂' if not i else ('南' if j>0 else '北')+('翼楼' if hip else '次间'))+(' · 四坡庑殿顶' if hip else ' · 两坡顶'),
                 partial(rooftop,w,d,h,hip),x,(ew+fu)*.5,TOP+.017)
    inside()
    frame()
    return dict(width=END*2,front=TIER[0][3],back=TIER[0][4],upper=HIGH,ground=LOW,
                parts=len(_PARTS),unique=len(_CACHE),entrances=2,apertures=sum(len(holes(p[5],p[6],up)) for up in (False,True) for p in points(up)))
