"""Northern stores of Yuanyingguan, c.1786. Metres, U east, V north.

The late occupation is based on the 2016 excavation and the drawing printed
on digital leaf 11 of NLC404-01J000024-8708. See docs/store-log.md. The exposed
foundations constrain the plan more closely than the roof or wall heights.
This module runs after the main site and does not change the principal hall.
"""
import math, random
from math import sin,cos,pi,tau,sqrt
from functools import partial
import common as c
from common import (frame,cube,prism,frieze,skin,lathe,cyl,line,rod,orb,stone,
    limestone,grey,slate,deep,brick,marble,lite,wood,timber,redwood,bronze,
    bronzelight,dark,shadow,cream,paves,inset,rock)

OUT=31.80
BEGIN=31.70
END=72.50
AXIS=24.60
FRONT=61.68
SIDE_W=11.68
STRIP=2.94
SIDE_D=8.50
BAY=2.70
BANK=65.37
LONG=4.62
SHORT=3.97
APRON=.034
HIGH=4.50
LAND=2.081
DEPTH=60.10
RUN=7.74
N=26
RISE=(HIGH-APRON)/N
ROAD=1.46
BEHIND=62.60
FLANK=59.34
DOOR=1.59
BASE=.282

class Yard:
    def __init__(self,g):
        self.g=g
        self.meshes={}
        self.parts=[]
        # Match the common wall and roof colours where the garden kit is loaded.
        # The independent structural check and the stand-alone build need no kit.
        def match(prefix,fallback):
            for i,m in enumerate(g.mats):
                if getattr(m,'name','').startswith(prefix):return i
            return fallback
        self.earth=match('G01　',rock)
        self.mortar=match('G03　',grey)
        self.pan=match('G04　',slate)
        self.lime=match('G06　',deep)
    def piece(self,key,name,fn,u=0,v=0,h=0,a=0,b=0):
        g=self.g
        if key in self.meshes:
            ob=self.meshes[key].copy()
            g.col.objects.link(ob)
            ob.name=name
        else:
            if g.pts:raise ValueError('geometry left by previous part')
            frame()
            fn()
            frame()
            ob=g.flush(name,b)
            if ob is None:raise ValueError('empty group '+str(key))
            if b:
                m=ob.modifiers[-1];m.segments=1;m.angle_limit=.87;m.use_clamp_overlap=True
            self.meshes[key]=ob
        ob.location=(-v,u,h)
        ob.rotation_euler[2]=a+pi/2
        self.parts.append(ob)
        return ob

def rect(x0,x1,y0,y1,z0,z1,m):
    assert min(x1-x0,y1-y0,z1-z0)>1.e-6
    cube((x1+x0)*.5,(y1+y0)*.5,(z1+z0)*.5,x1-x0,y1-y0,z1-z0,m)

def railpost(x,y,z):
    for h,w,dz,m in ((.128,.39,.258,limestone),(.26,.354,.062,stone),
                      (.584,.288,.624,marble),(.908,.346,.084,deep),
                      (.977,.388,.082,stone),(1.039,.39,.049,lite)):
        cube(x,y,z+h,w,w,dz,m)
    lathe(x,y,z+1.046,[(0,.118),(.032,.14),(.062,.123),(.088,.088),(.111,.092),
                       (.157,.13),(.216,.099),(.248,.057),(.266,.019)],stone,16)
    lathe(x,y,z+.284,[(0,.15),(.019,.172),(.038,.151)],limestone,16)
def bannister(x0,x1,y,z0,z1,n):
    for low,high,width,m in ((-.136,.069,.377,limestone),(.042,.159,.318,stone),
                           (.147,.235,.267,limestone),(.865,.941,.246,stone),
                           (.92,1.008,.296,marble),(.987,1.065,.332,lite)):
        frieze([(x0,z0+low),(x1,z1+low),(x1,z1+high),(x0,z0+high)],y,width,m)
    for i in range(n):
        f=(i+.5)/n
        x=x0+f*(x1-x0);z=z0+f*(z1-z0)
        lathe(x,y,z+.20,[(0,.102),(.078,.102),(.108,.081),(.165,.044),
                         (.307,.094),(.376,.099),(.45,.084),(.529,.043),(.567,.044),
                         (.614,.068),(.655,.084),(.711,.086)],stone,14)
def rise():
    # Local +x runs downhill to the east. The second flight is rotated 180°.
    a=LAND;l=RUN;b=a+l;w=1.505
    step=l/(N-1)
    prof=[(a,-.076),(b,-.076),(b,APRON-.029),(a,HIGH-.221)]
    frieze(prof,0,2*w-.088,brick)
    for k in range(N-1):
        x=a+step*k; h=HIGH-(k+1)*RISE
        # Interlocking steps with square beds and dressed front noses.
        frieze([(x-.005,h-.246),(x+step,h-.246),(x+step,h-.058),
                (x+step+.013,h-.048),(x+step+.013,h-.017),
                (x+step-.002,h),(x-.005,h)],0,2*w-.292,marble if k%4==1 else limestone)
    for j in (-1,1):
        y=j*1.355
        face=j*1.476
        frieze([(a,-.048),(b,-.048),(b,APRON+.008),(a,HIGH+.003)],y,.31,stone)
        # Scribe the outermost stone of each course against the diagonal coping.
        for row in range(12):
            z=.047+.369*row
            z1=min(z+.361,HIGH-.083)
            hi=b-l*(z-APRON+.057)/(HIGH-APRON)
            lo=b-l*(z1-APRON+.057)/(HIGH-APRON)
            if hi<a+.014:continue
            x=a
            while x<lo-.1:
                to=min(x+(.536 if row%2 and x==a else 1.067),lo)
                if lo-to<.237:break
                rect(x+.003,to-.003,face-.051,face+.051,z,z1,limestone)
                x=to
            path=[(x+.003,z),(hi-.002,z),(lo-.002,z1),(x+.003,z1)]
            if lo-x>.01:frieze(path,face,.102,limestone)
            else:frieze(path[:2]+[(x+.003,z1)],face,.102,limestone)
        rect(a,b,y-.18,y+.18,-.031,.073,grey)
        for k in range(4):
            f=k/3
            railpost(a+f*l,y,HIGH-(HIGH-APRON)*f)
            if k<3:
                bannister(a+f*l+.105,a+(f+1/3)*l-.105,y,
                          HIGH-(HIGH-APRON)*(f+.105/l),HIGH-(HIGH-APRON)*(f+1/3-.105/l),7)
def landing():
    rect(-LAND,LAND,-1.742,1.546,-.185,HIGH-.119,brick)
    for z,h,w,m in ((.089,.259,.053,slate),(.304,.173,.039,grey),
                    (3.751,.173,.032,grey),(3.9,.156,.069,stone),(4.12,.289,.092,limestone)):
        rect(-LAND,LAND,1.433,1.546+w,z-h*.5,z+h*.5,m)
    for j in range(9):
        n=3+j%2
        for i in range(n):
            cube(2*LAND*((i+.5)/n-.5),1.537,.58+j*.373,2*LAND/n-.006,.088,.366,
                 limestone if i+j!=4 else stone)
    rect(-LAND,LAND,-1.746,1.559,4.342,4.457,limestone)
    for j in range(4):
        for i in range(5):
            cube(2*LAND*((i+.5)/5-.5),-1.729+(j+.5)*.815,HIGH-.109,
                 2*LAND/5-.005,.811,.218,paves[1+(j+3*i)%5])
    bannister(-LAND+.135,LAND-.135,1.355,HIGH,HIGH,12)
    for j in (-1,1):
        x=LAND*j
        cube(x,-1.687,HIGH+.094,.327,.685,.188,stone)
        cube(x,-1.687,HIGH+.962,.31,.689,.165,lite)
        lathe(x,-1.665,HIGH+.178,[(0,.115),(.08,.114),(.212,.058),(.353,.103),
                                 (.473,.102),(.581,.055),(.677,.105),(.745,.103)],stone,10)
def stairs(s):
    c.group('Y19　远瀛观北台 · 中台与双向直梯')
    s.piece('landing','殿后高台 · 中央回身处',landing,0,DEPTH,b=.004)
    for j,nm in ((-1,'西'),(1,'东')):
        o=s.piece('return',nm+'降阶 · 斜栏与踏步',rise,0,DEPTH,a=(pi if j<0 else 0))
        o['级数']=N;o['高差']=HIGH-APRON

def ribbon(track,rows,cols,seed):
    # track(t,f) returns a point in U,V along the road and across its width.
    r=random.Random(seed)
    for i in range(rows):
        for k in range(cols):
            t0=(i+.0042)/rows;t1=(i+.9958)/rows
            a=(k+.006)/cols;b=(k+.994)/cols
            prism([track(t0,a),track(t1,a),track(t1,b),track(t0,b)],-.039,APRON,paves[r.randrange(1,6)])
        prism([track(i/rows,0),track((i+1)/rows,0),
               track((i+1)/rows,1),track(i/rows,1)],-.064,.021,grey)
def straight(u,v,uu,vv,w,seed):
    L=math.hypot(uu-u,vv-v)
    nx=-(vv-v)*w/L;ny=(uu-u)*w/L
    ribbon(lambda t,f:(u+(uu-u)*t+nx*(f-.5),v+(vv-v)*t+ny*(f-.5)),
           max(1,round(L/.732)),3,seed)
def lane():
    # One cross-way, deflected at the rear edge of the double stair.
    straight(-10.65,BEHIND,10.65,BEHIND,ROAD,119)
    for j in (-1,1):
        def bypass(t,f):
            a=10.65+4.102*t
            z=BEHIND+(FLANK-BEHIND)*(3*t*t-2*t*t*t)
            q=math.atan2((FLANK-BEHIND)*6*t*(1-t),4.102)
            return j*(a-(f-.5)*ROAD*sin(q)),z+(f-.5)*ROAD*cos(q)
        ribbon(bypass,9,3,18+j)
        straight(14.752*j,FLANK,(AXIS-.5*ROAD)*j,FLANK,ROAD,88+j)
def longside(east):
    if east:
        straight(AXIS,48.97,AXIS,FRONT-.267,ROAD,84)
        def turn(t,f):
            a=-pi*.5*t;r=2.94+(f-.5)*ROAD
            return AXIS-2.94+r*cos(a),48.97+r*sin(a)
        ribbon(turn,8,3,306)
    else:
        straight(-AXIS,FLANK-.5*ROAD,-AXIS,FRONT-.267,ROAD,73)
def carpet(s):
    # A thin cover over the terrain, with the deck footprint left out.
    rect(-OUT,OUT,58.366,END,-.139,.006,s.earth)
    for j in (-1,1):
        cube(j*(OUT+19)*.5,(BEGIN+58.368)*.5,-.068,OUT-19+.04,58.368-BEGIN,.149,s.earth)
        for i in range(23):
            cube(j*19.531,32.268+i*1.145,.003,.651,1.139,.041,grey)
        for i in range(13):
            cube(j*(10.33+i*.679),58.772,0,.673,.535,.047,grey)
    # Dry stone splash apron on the north face and two landings below the inclined rails.
    for i in range(31):
        cube((i-15)*.657,61.705,.005,.652,.321,.037,limestone)
    for j in (-1,1):
        for x in range(3):
            for i in range(6):
                add=.054 if i==5 else 0.
                cube(j*(LAND+RUN+.194+x*.388),58.825+i*.544+.5*add,.002,
                     .383,.539+add,.064,paves[1+(i+x)%4])
def roads(s):
    c.group('Y20　远瀛观北院 · 散水与后院地坪')
    s.piece('ground','北院 · 灰土边界和阶下平台',partial(carpet,s))
    c.group('Y21　远瀛观北院 · 发掘所见七路')
    s.piece('through','路一 · 殿后东西甬道',lane)
    s.piece('eastway','路二 · 东库门道及内弯',partial(longside,True))
    s.piece('westway','路三 · 西库门外短段',partial(longside,False))
    for i in range(3):
        u=(i-1)*BAY*3
        s.piece('middle-way','路'+('四','五','六')[i]+' · '+('西','中','东')[i]+'库门道',
                partial(straight,0,BEHIND+.5*ROAD,0,BANK-.21,ROAD,1706),u)
    s.piece('elbow','路七 · 殿东横路',partial(straight,AXIS-2.94,46.03,19.232,46.03,ROAD,205))

# All pitched surfaces below are built in local coordinates, with -Y downhill.
# A trapezoidal strip changing width with the slope also covers the two mitres
# of the U-shaped roofs. Adjacent strips share the same lifted eave profile.
def height(h,r,t):
    return h-r*t*(1.295-.295*t)
def slope(s,x0,x1,d0,d1,L,h,r,small=False):
    def space(t):
        return (x0+d0*t,x1+d1*t)
    def pos(x,t,b=0):
        return (x,-t*L,height(h,r,t)+b)
    low=.078 if small else .124
    rings=[]
    for j in range(6,-1,-1):
        t=j/6;lo,hi=space(t)
        rings.append([pos(lo,t),pos(hi,t),pos(hi,t,-low),pos(lo,t,-low)])
    skin(rings,s.pan,True,True,False)
    n=max(1,round(L/.281))
    for j in range(1,n):
        t=j/n;lo,hi=space(t)
        rod(pos(lo,t),pos(hi,t),.012 if not small else .009,slate,5)
    step=.179 if small else .207
    start=math.ceil((min(x0,x0+d0)+.048)/step)
    stop=math.floor((max(x1,x1+d1)-.048)/step)
    for i in range(start,stop+1):
        x=i*step
        t0=0.;t1=1.
        if d0>0:t1=min(t1,(x-x0)/d0)
        elif d0<0:t0=max(t0,(x-x0)/d0)
        if d1>0:t0=max(t0,(x-x1)/d1)
        elif d1<0:t1=min(t1,(x-x1)/d1)
        if t1<t0+.039:continue
        v=.047 if small else .054
        m=s.pan if i%7 else slate
        line([pos(x,t0+(t1-t0)*j/5,.009) for j in range(6)],v,m,7)
        if not small:
            for k in range(1,n):
                t=k/n
                if t<t0+.012 or t>t1-.012:continue
                rod(pos(x,t-.008,.009),pos(x,t+.002,.009),v*1.052,m,7)
        if t1<.999:continue
        # End covers, ceramic drip edge and the occasionally visible square rafter tails.
        rod(pos(x,.981,.006),pos(x,1.018,.006),v*1.147,m,9)
        if i%2==0 and not small:
            cube(x,-L+.196,h-r-.118,.083,.309,.091,timber)
            cube(x,-L+.043,h-r-.118,.091,.041,.099,wood)
    lo,hi=space(1)
    cube(.5*(lo+hi),-L+.019,h-r-.068,hi-lo,.093,.101,s.pan)
    if not small:
        cube(.5*(lo+hi),-L+.087,h-r-.163,hi-lo+.014,.093,.102,timber)
        cube(.5*(lo+hi),-L+.022,h-r-.116,hi-lo+.035,.057,.047,wood)
def ridge(s,a,b):
    x,y,z=a;p,q,r=b
    rod((x,y,z+.014),(p,q,r+.014),.131,slate,8)
    rod((x,y,z+.133),(p,q,r+.133),.072,s.pan,9)
    for u,v,h in (a,b):
        cube(u,v,h+.039,.15,.266,.209,slate)
        cube(u,v,h+.154,.188,.292,.069,s.pan)
def barge(s,half,h,r,full=True):
    # Infill above the purlin and a narrow fired-clay end course following each verge.
    curve=[(j*half/8,height(h,r,abs(j)/8)-.07)for j in range(-8,9)]
    if full:
        a=half-.26
        zedge=height(h,r,a/half)-.07
        poly=[(-a,h-r-.261),(a,h-r-.261),(a,zedge)]
        poly+=[(x,z) for x,z in curve[::-1] if abs(x)<a-.001]+[(-a,zedge)]
        frieze(poly,0,.245,s.lime)
        cube(0,0,h-r-.17,2*a+.015,.319,.154,timber)
        cube(0,0,h-r-.086,2*a,.329,.036,wood)
    yy=-.327 if full else -.061
    for k in (-1,1):
        line([(k*j*half/8,yy,height(h,r,j/8)-.061)for j in range(9)],.094,slate,7)
        line([(k*j*half/8,yy-.031,height(h,r,j/8)+.009)for j in range(9)],.073,s.pan,8)
def roof(s,w,d,h,r,porch=False):
    # Overall closed gable, local origin at the centre of its front wall.
    over=.301 if porch else .337
    L=d*.5+over; w2=w*.5+over
    for k in (0,1):
        frame(0,d*.5,0,k*pi)
        slope(s,-w2,w2,0.,0.,L,h,r,porch)
    frame()
    ridge(s,(-w2,d*.5,h),(w2,d*.5,h))
    for j in (-1,1):
        frame(j*(w*.5+(.255 if porch else 0)),d*.5,0,j*pi*.5)
        barge(s,L,h,r,not porch)
    frame()
def eaves_u(s):
    L=STRIP*.5+.337
    a=(SIDE_W-STRIP)*.5;b=SIDE_D-STRIP*.5;h=4.117;r=.944
    for j in (-1,1):
        frame(0,b,0,pi if j>0 else 0)
        slope(s,-a,a,-j*L,j*L,L,h,r)
    for j in (-1,1):
        for k in (-1,1):
            frame(j*a,0,0,k*pi*.5)
            if k>0:slope(s,-.337,b,0,j*L,L,h,r)
            else:slope(s,-b,.337,j*L,0,L,h,r)
        frame(j*a,0)
        barge(s,L,h,r)
        frame()
        for k in (-1,1):
            # Raised hip or concave valley, corresponding to the diagonal marks on the plan.
            line([(j*(a+k*L*t),b+k*L*t,height(h,r,t)+(.024 if k>0 else .006))
                  for t in (i/9 for i in range(10))],.121 if k>0 else .067,s.pan,10)
        ridge(s,(j*a,-.337,h),(j*a,b,h))
    ridge(s,(-a,b,h),(a,b,h))

# Tops of the two door types agree with the timber lintels all along the front.
def opening(kind):
    return {'store':(DOOR,BASE,2.521),'walk':(1.678,BASE,2.537),'yard':(2.34,.082,2.713),
            'vent':(.987,1.403,2.359),'slot':(.854,1.94,2.391)}[kind]
def strip(s,w,slots=(),high=3.158,low=BASE,full=True):
    """Solid masonry, interrupted at real door and vent rebates. Outward is -Y."""
    def block(a,b,z0,z1):
        if b-a<.00003 or z1-z0<.00003:return
        rect(a,b,-.158,.158,z0,z1,s.lime)
    def skirt(a,b):
        if b-a<.005:return
        for z,z1,th,m in ((low-.104,low+.051,.207,slate),
                          (low+.028,low+.516,.183,s.mortar),(low+.513,low+.595,.198,limestone)):
            rect(a,b,-th,th,z,z1,m)
        if not full:return
        for k in range(4):
            xx=a
            while xx<b-.01:
                xn=min(b,xx+(.196 if k%2 and xx==a else .392))
                if xn-xx>.013:
                    rect(xx+.0025,xn-.0025,-.199,-.163,low+.059+k*.112,low+.165+k*.112,
                         slate if int(round(19*xn))+k in (0,2,16,5,9,14,22) else brick)
                xx=xn
    a=-.5*w
    for u,kind in sorted(slots):
        d,bot,top=opening(kind)
        x=u-.5*d;y=x+d
        assert x>a-.001 and top<=high
        block(a,x,low-.048,high)
        skirt(a,x)
        if bot>low+.03:
            block(x,y,low-.045,bot);skirt(x,y)
        block(x,y,top,high)
        rect(x-.143,y+.143,-.19,.188,top-.008,top+.136,timber)
        a=y
    block(a,.5*w,low-.048,high)
    skirt(a,.5*w)
    cube(0,0,high-.237,w+.009,.374,.132,wood)
    cube(0,0,high-.111,w+.007,.414,.161,timber)
    cube(0,0,high-.029,w+.025,.437,.066,wood)
def window(kind):
    # Vent shutters in the storage rooms are recessed behind the wooden grille.
    w,b,t=opening(kind);z=(b+t)*.5
    nslat=7 if kind=='vent' else 4
    interval=(t-b-.101)/nslat
    for i in range(nslat):
        z0=b+.05+interval*(i+.5)
        section=[(-.022,z0-.45*interval),(.135,z0+.218*interval),
                 (.135,z0+.435*interval),(-.022,z0-.231*interval)]
        skin([[(x,y,zz)for y,zz in section] for x in (-(w-.065)*.5,(w-.065)*.5)],
             timber if i%3 else wood,True,True,False)
    for j in (-1,1):
        cube(j*(w-.052)*.5,-.019,z,.097,.247,t-b+.012,wood)
        cube(0,-.027,z+j*(t-b-.068)*.5,w+.073,.253,.105,timber)
        cube(j*(w+.104)*.5,-.153,z,.074,.069,t-b+.119,limestone)
    cube(0,-.049,b-.037,w+.259,.456,.097,limestone)
    for k in range(-3,4):
        cube(k*(w-.094)/8,-.057,z,.027,.092,t-b-.103,wood)
    n=2 if kind=='vent' else 1
    for k in range(n):
        cube(0,-.079,b+(k+1)*(t-b)/(n+1),w-.084,.054,.039,wood)
    cube(0,.117,t-.048,w+.019,.137,.082,timber)
def frame_door(kind):
    w,b,t=opening(kind)
    for j in (-1,1):
        x=j*(.5*w-.043)
        cube(x,0,(b+t)*.5,.115,.222,t-b+.009,timber)
        cube(x,-.124,(b+t)*.5,.064,.039,t-b+.01,wood)
        cube(x,-.056,b+.093,.161,.322,.191,slate)
    cube(0,-.053,t-.054,w-.045,.235,.112,timber)
    cube(0,-.115,t-.047,w+.109,.167,.047,wood)
    cube(0,0,b+.022,w+.015,.316,.064,grey)
def door(kind,j):
    # Each leaf is drawn relative to its outside hinge. Visible hinges and ring handles.
    w,b,t=opening(kind)
    d=w*.5-.106
    u=-j*d*.5;h=t-b-.152;z=b+.054+h*.5
    cube(u,.008,z,d-.009,.073,h-.009,timber)
    n=7 if kind=='yard' else 5
    for i in range(n):
        x=-(i+.5)*j*d/n
        cube(x,-.032,z,d/n-.004,.043,h-.028,redwood if i%3 else timber)
    for sign in (-1,1):
        cube(u+sign*(d*.5-.04),-.031,z,.076,.079,h-.012,wood)
    for f in (.081,.499,.917):
        zz=b+.05+h*f
        cube(u,.063,zz,d-.026,.08,.12,timber)
        cube(u,-.052,zz,d-.033,.032,.039,dark)
        for k in range(4):
            orb(-j*d*(.13+.247*k),-.068,zz,.018,.019,.018,bronze,7,4)
        cyl(0,-.063,zz-.081,.036,.162,bronze,9)
    x=-j*(d-.169)
    cube(x,-.067,b+1.071,.113,.036,.182,bronze)
    orb(x,-.091,b+1.103,.048,.035,.042,bronzelight,11,6)
    c.arc(x,-.113,b+1.044,.057,.072,.01,bronzelight,0,tau,17)
    # The rear pull and diagonal brace belong to the same hinged leaf.
    cube(x,.067,b+1.107,.103,.061,.157,dark)
    orb(x,.109,b+1.142,.036,.029,.03,bronze,9,5)
    c.arc(x,.132,b+1.103,.041,.056,.009,bronze,0,tau,13)
    for k in (-1,1):
        rod((u+j*d*.358,.061,z+k*h*.381),(u-j*d*.35,.061,z+k*h*.025),.038,wood,5)
def sill(width):
    for k in (0,1):
        y=-.547+k*.333
        for j in (-1,1):
            w=(width+.539-.067*k)/2
            rect(j*.5*w-w*.5+.002,j*.5*w+w*.5-.002,y-.179,y+.179,
                 -.022,APRON+(BASE-APRON)*.5*(k+1),limestone)
    cube(0,-.146,BASE-.022,width+.431,.302,.044,stone)
def finish(s,nm,u,v,kind,ang=0):
    if kind in ('vent','slot'):
        s.piece(('grille',kind),nm+' · 木棂气窗',partial(window,kind),u,v,a=ang)
        return
    w,_,_=opening(kind)
    s.piece(('jamb',kind),nm+' · 木门抱框',partial(frame_door,kind),u,v,a=ang)
    for j in (-1,1):
        a=(w*.5-.103)*j
        ob=s.piece(('door',kind,j),nm+(' · 左板扇' if j<0 else ' · 右板扇'),partial(door,kind,j),
                   u+a*cos(ang),v+a*sin(ang),a=ang)
        ob['转轴']='门轴，初始合扇'
    if kind=='store':
        s.piece(('stoop',kind),nm+' · 门前两级',partial(sill,w),u,v,b=.004)

def foot(w,d):
    # Stone sill and projecting ledges. Gauge the plinth from the outside wall.
    for low,high,r,m in ((-.122,.064,.289,slate),(.058,.192,.194,brick),
                        (.176,.254,.253,limestone),(.234,BASE,.228,grey)):
        rect(-.5*w-r,.5*w+r,-r,d+r,low,high,m)
def apron(w,d):
    rng=random.Random(1782)
    for j in (-1,1):
        n=round(w/.624)
        for i in range(n):
            cube(((i+.5)/n-.5)*(w+1.292),d*.5+j*(d*.5+.427),
                 .008,(w+1.292)/n-.006,.431,.041,rng.choice((grey,inset,grey,grey)))
        n=round(d/.653)
        for i in range(n):
            cube(j*(w*.5+.429),d*(i+.5)/n,
                 .009,.432,d/n-.006,.037,rng.choice((grey,inset,grey,grey)))
def plank_floor(w,d):
    nx=round(w/.437);ny=round(d/.557)
    for i in range(nx):
        for k in range(ny):
            cube(w*((i+.5)/nx-.5),d*(k+.5)/ny,BASE-.003,
                 w/nx-.004,d/ny-.004,.019,brick if (7*i+k)%13 else slate)
def timberpost(u,v,h):
    cube(u,v,BASE+.064,.343,.337,.133,slate)
    lathe(u,v,BASE+.114,[(0,.156),(.046,.164),(.081,.153),(.121,.127),(.149,.138)],grey,12)
    cyl(u,v,BASE+.248,.109,h-BASE-.228,redwood,12)
    lathe(u,v,h-.139,[(0,.113),(.073,.151),(.124,.16),(.172,.142)],timber,12)
    cube(u,v,h-.008,.331,.29,.132,timber)
def beam(x,d,h,r=0):
    cube(x,d*.5,h,.154,d+.517,.163,timber)
    cube(x,d*.5,h+.079,.194,d+.543,.063,wood)
    if r:
        cube(x,.5*d,h+.5*r,.137,.153,r,wood)
        for j in (-1,1):
            rod((x,d*.5+j*d*.36,h+.029),(x,d*.5,h+r),.061,timber,6)
def rafters(w,d,n,h,r):
    for i in range(n+1):
        x=w*(i/n-.5)
        beam(x,d,h,r)
    for k in (-1,0,1):
        cube(0,d*.5*(1+.61*k),h+r*(1-.516*abs(k)),w+.289,.136,.176,timber)
    for i in range(2*n):
        x=w*((i+.5)/(2*n)-.5)
        for j in (-1,1):
            rod((x,d*.5,h+r+.066),(x,d*.5+j*(d*.5+.239),h+.113),.064,wood,6)
def corner(s,u,v):
    # Two perpendicular runs meet at their axes. Close the outer quarter of the quoin.
    cube(u,v,BASE+.292,.409,.407,.612,slate)
    for k in range(4):
        cube(u,v,BASE+.112+.112*k,.418,.418,.106,brick)
    cube(u,v,BASE+.555,.432,.433,.093,limestone)
    cube(u,v,1.912,.328,.331,2.132,s.lime)
    cube(u,v,2.984,.399,.406,.134,timber)
    cube(u,v,3.062,.417,.413,.055,wood)
def wing_walls(s):
    w=SIDE_W;d=SIDE_D;a=(w-STRIP)*.5;q=w-2*STRIP
    foot(w,d)
    apron(w,d)
    # Three middle chambers share a room with the two end bays at the rear.
    frame(0,d,0,pi)
    strip(s,w,(),full=False)
    for j in (-1,1):
        frame(j*.5*w,d*.5,0,j*pi*.5)
        strip(s,d)
        frame(j*a,0)
        strip(s,STRIP,[(0,'vent')])
        frame(j*q*.5,(d-STRIP)*.5,0,-j*pi*.5)
        strip(s,d-STRIP,[(0,'vent')])
    frame(0,d-STRIP)
    strip(s,q,[(-q/3,'vent'),(0,'walk'),(q/3,'vent')])
    frame()
    for j in (-1,1):
        for v in (0,d):corner(s,j*w*.5,v)
    strip(s,q,[(0,'store')],2.867)
    # A short cap over the south gate closes the gap between the two returns.
    for k in (0,1):
        frame(0,0,0,pi*k)
        slope(s,-q*.5-.069,q*.5+.069,0,0,.319,3.003,.124,True)
    frame()
    ridge(s,(-.5*q-.082,0,3.01),(.5*q+.082,0,3.01))
    for i in range(10):
        for k in range(9):
            cube(q*((i+.5)/10-.5),(d-STRIP)*(k+.5)/9,BASE-.004,q/10-.005,
                 (d-STRIP)/9-.005,.027,paves[1+(3*i+2*k)%4])
def wing_joists():
    w=SIDE_W;d=SIDE_D;a=(w-STRIP)*.5;q=w-2*STRIP
    frame(0,d-STRIP)
    plank_floor(w,STRIP)
    # The two corners fall away under the hip. Keep the king posts inside the ridge.
    rafters(2*a,STRIP,4,2.894,.801)
    for j in (-1,1):
        frame(j*a,0)
        plank_floor(STRIP,d-STRIP)
        frame(j*(a+STRIP*.5),(d-STRIP)*.5,0,j*pi*.5)
        rafters(d-STRIP,STRIP,2,2.888,.804)
        frame()
        for k in (-1,1):
            timberpost(j*a+k*(STRIP*.5-.174),(d-STRIP)*.5,3.052)
        timberpost(j*(q*.5+.104),d-STRIP+.147,3.04)
    for j in range(2):
        cube(0,d-.18-j*(STRIP-.304),3.014,w,.188,.195,wood)
def wing_lights(s,nm,axis):
    a=(SIDE_W-STRIP)*.5;q=SIDE_W-2*STRIP
    for j in (-1,1):
        tag=nm+(' · 西' if j<0 else ' · 东')
        finish(s,tag+'端',axis+j*a,FRONT,'vent')
        finish(s,tag+'内',axis+j*q*.5,FRONT+(SIDE_D-STRIP)*.5,'vent',-j*pi*.5)
        finish(s,tag+'次间',axis+j*q/3,FRONT+SIDE_D-STRIP,'vent')
    finish(s,nm+' · 库院门',axis,FRONT,'store')
    finish(s,nm+' · 北五间',axis,FRONT+SIDE_D-STRIP,'walk')
def centre_walls(s):
    # The two flanking suites share party walls with F3. Their north faces step south.
    w=9*BAY
    for z0,z1,b,m in ((-.122,.064,.289,slate),(.058,.192,.194,brick),
                     (.176,.254,.253,limestone),(.234,BASE,.228,grey)):
        a=w*.5+b;q=2.5*BAY+b
        prism([(-a,-b),(a,-b),(a,SHORT+b),(q,SHORT+b),(q,LONG+b),
               (-q,LONG+b),(-q,SHORT+b),(-a,SHORT+b)],z0,z1,m)
    frame()
    strip(s,w,[(i*BAY,'store' if i%3==0 else 'vent')for i in range(-4,5)],3.087)
    for j in (-1,1):
        frame(j*4.5*BAY,SHORT*.5,0,j*pi*.5)
        strip(s,SHORT,(),3.084)
        frame(j*2.5*BAY,LONG*.5,0,j*pi*.5)
        strip(s,LONG,(),3.315,full=False)
        frame(j*3.5*BAY,SHORT,0,pi)
        strip(s,2*BAY,(),3.085,full=False)
        frame()
        for i in range(6):
            cube(j*(.5*w+.43),SHORT*(i+.5)/6,.007,.442,SHORT/6-.005,.039,grey)
        for i in range(9):
            cube(j*(2.5*BAY+(i+.5)*BAY*2/9),SHORT+.43,.007,BAY*2/9-.006,.442,.041,grey)
    frame(0,LONG,0,pi)
    strip(s,5*BAY,(),3.313,full=False)
    frame()
    for j in (-1,1):
        for v in (0,SHORT):corner(s,j*w*.5,v)
        corner(s,j*2.5*BAY,LONG)
    for n,span,y in ((21,5*BAY,LONG+.431),(39,w+.879,-.428)):
        for i in range(n):
            cube(span*((i+.5)/n-.5),y,.006,span/n-.004,.443,.041,grey if i%4 else inset)
    rect(-BAY*2.5,BAY*2.5,-.155,.155,3.037,3.312,s.lime)
    rect(-BAY*2.5-.015,BAY*2.5+.015,-.199,.196,3.18,3.312,timber)
def centre_joists():
    plank_floor(5*BAY,LONG)
    rafters(5*BAY,LONG,5,3.052,1.051)
    for j in (-1,1):
        frame(j*3.5*BAY,0)
        plank_floor(2*BAY,SHORT)
        rafters(2*BAY,SHORT,2,2.812,.936)
    frame()
def porch(s):
    # The excavators identify corridor-like remains, without a section or finish.
    w=AXIS-SIDE_W*.5-4.5*BAY
    d=2.077
    for i in range(11):
        for k in range(4):
            cube(w*((i+.5)/11-.5),d*(k+.5)/4,.009,w/11-.006,d/4-.006,.077,paves[1+i%4])
    for x in (-w*.5+.271,0,w*.5-.271):
        for j in (0,d):
            cube(x,j,.112,.353,.347,.218,grey)
            cube(x,j,.233,.317,.32,.097,limestone)
            timberpost(x,j,2.547)
        beam(x,d,2.584,.526)
    for j in (0,d):
        cube(0,j,2.492,w+.024,.194,.147,wood)
        cube(0,j,2.593,w+.046,.212,.069,timber)
    cube(0,d*.5,3.084,w,.164,.146,timber)
    roof(s,w-.405,d,3.28,.567,True)
def storehouses(s):
    c.group('Y22　远瀛观北库 · 东西凹形院')
    for j,tag in ((1,'F1 东九间'),(-1,'F5 西九间')):
        ob=s.piece('wings',tag+' · 院墙与散水',partial(wing_walls,s),j*AXIS,FRONT)
        ob['格局']='北侧五间相通，两端各向南出两间'
    c.group('Y23　远瀛观北库 · 折屋面')
    for j,tag in ((1,'F1 东九间'),(-1,'F5 西九间')):
        s.piece('u-roof',tag+' · 灰瓦折面及斜脊',partial(eaves_u,s),j*AXIS,FRONT)
    c.group('Y24　远瀛观北库 · 中段三座与共用隔墙')
    s.piece('centre','F2、F3、F4 · 前墙齐平，后墙错退',partial(centre_walls,s),0,BANK)
    c.group('Y25　远瀛观北库 · 中库灰瓦')
    s.piece('main-roof','F3 中五间 · 正脊',partial(roof,s,5*BAY,LONG,4.488,1.167),0,BANK)
    for j,tag in ((1,'F2 东二间'),(-1,'F4 西二间')):
        s.piece('wing-roof',tag+' · 退进深',partial(roof,s,2*BAY,SHORT,4.128,1.027),j*3.5*BAY,BANK)
    c.group('Y26　远瀛观北库 · 梁架和地面')
    s.piece('joists','F2–F4 · 过梁与铺地',centre_joists,0,BANK)
    for j,tag in ((1,'F1 东九间'),(-1,'F5 西九间')):
        s.piece('wing-joists',tag+' · 侧室木构',wing_joists,j*AXIS,FRONT)
    c.group('Y27　远瀛观北库 · 库门和棂窗')
    for j,tag in ((1,'F1 东九间'),(-1,'F5 西九间')):
        wing_lights(s,tag,j*AXIS)
    for i in range(-4,5):
        name=('F2' if i>2 else 'F4' if i<-2 else 'F3')+' · 南面第'+str(i+5)+'间'
        finish(s,name,i*BAY,BANK,'store' if i%3==0 else 'vent')
    c.group('Y28　远瀛观北库 · 廊屋遗迹推拟')
    a=(AXIS-.5*SIDE_W+4.5*BAY)*.5
    for j,tag in ((1,'东'),(-1,'西')):
        ob=s.piece('passage',tag+'侧联络廊',partial(porch,s),j*a,BANK+.994)
        ob['依据']='发掘所见廊屋类遗迹，上部构造为推拟'

def wall_section(s,d):
    # Restrained plaster and coping continuous with the shared outer garden wall.
    for z,b,h,ma in ((.063,.714,.231,grey),(.251,.619,.183,brick),(.378,.654,.107,deep),
            (.498,.622,.146,stone),(1.755,.484,2.439,s.lime),(2.876,.571,.143,cream),
            (2.984,.663,.096,deep),(3.069,.766,.104,stone),(3.154,.853,.109,s.pan)):
        cube(0,0,z,d,b,h,ma)
    for k in range(2):
        frame(0,0,0,pi*k)
        slope(s,-d*.5,d*.5,0,0,.532,3.443,.221,True)
    frame()
    cube(0,0,3.459,d,.177,.11,slate)
    for j in range(3):
        x=-d*.5
        while x<d*.5-.016:
            q=min(x+(.201 if j%2 and x==-d*.5 else .403),d*.5)
            cube((q+x)*.5,-.309,.21+j*.065,q-x-.004,.033,.061,brick if j!=1 else slate)
            x=q
def buttress():
    for z,w,dz,d,m in ((.225,.467,.508,.741,grey),(.477,.442,.154,.708,stone),(.571,.388,.123,.729,lite),
                       (1.692,.337,2.168,.611,limestone),(2.729,.415,.126,.674,limestone),(2.842,.507,.139,.733,stone)):
        cube(0,0,z,w,d,dz,m)
def gatehouse(s):
    w=2.34
    for i in (-1,1):
        for z,b,depth,h,m in ((.061,.541,.79,.18,grey),(.241,.5,.766,.214,stone),
                    (1.568,.419,.625,2.482,s.lime),(2.672,.486,.708,.232,limestone)):
            cube(i*(w*.5+.205),0,z,b,depth,h,m)
        cube(i*(w*.5+.053),-.263,1.462,.122,.178,2.592,timber)
        cube(i*(w*.5+.093),-.38,1.469,.129,.081,2.658,wood)
    cube(0,0,2.975,3.174,.551,.53,s.lime)
    cube(0,-.025,2.741,3.216,.796,.131,timber)
    cube(0,.002,2.84,3.209,.869,.073,wood)
    cube(0,.002,3.152,3.319,.954,.206,stone)
    # Two shallow roof planes without an invented plaque, insignia or inscription.
    for k in (0,1):
        frame(0,0,0,k*pi)
        slope(s,-1.82,1.82,0,0,.73,3.596,.341,True)
    frame()
    ridge(s,(-1.824,0,3.596),(1.824,0,3.596))
    for j in (-1,1):
        cube(0,.031+j*.375,.036,2.476,.791,.089,limestone)
def walls(s):
    c.group('Y29　远瀛观北院 · 晚期折墙及北门')
    D=(END-BEGIN)/11
    for j,tag in ((1,'东'),(-1,'西')):
        for i in range(11):
            s.piece('side-panel',tag+'折墙 · 第'+str(i+1)+'段',partial(wall_section,s,D),
                    j*OUT,BEGIN+(i+.5)*D,a=-j*pi*.5)
            if i:
                s.piece('strut',tag+'墙墩 · '+str(i),buttress,j*OUT,BEGIN+i*D,a=-j*pi*.5)
        # The shallow inset across the axis is taken as a closed timber service gate.
        step=(OUT-1.527)/8
        for i in range(8):
            s.piece('rear-panel','北墙 · '+tag+str(i+1),partial(wall_section,s,step),
                    j*(1.527+(i+.5)*step),END)
            s.piece('strut','北墙墩 · '+tag+str(i+1),buttress,j*(1.527+(i+1)*step),END)
    s.piece('north-gate','北墙 · 夹道门',partial(gatehouse,s),0,END)
    finish(s,'北门',0,END,'yard')
def build(g):
    if g is not c:raise ValueError('module common expected')
    if g.pts:raise ValueError('unfinished geometry')
    s=Yard(g)
    stairs(s)
    roads(s)
    storehouses(s)
    walls(s)
    g.frame()
    if g.pts:raise ValueError('unfinished north court geometry')
    return s.parts
