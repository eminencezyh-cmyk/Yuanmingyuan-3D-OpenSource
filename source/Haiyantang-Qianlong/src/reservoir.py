"""Haiyantang · East service building, lifting machinery and four subsidiary fountains.
Ground = 0 m.  Local X right, Y into each elevation.  Only the 2015 survey
dimensions cited in docs/01-history.md are measurements.  Construction details,
finish, underground connections and section are architectural hypotheses.
"""
from common import *
import common as C

HALF, WAIST, Y0, Y1, YC = 12., 7.5, 22., 69.2, 45.6
LEGS = ((22.,31.5,HALF),(31.5,59.7,WAIST),(59.7,69.2,HALF))
DECK = 7.84
PITS = (24.30, 66.90)
BASINS = [(sx*20.30,y) for sx in (-1,1) for y in (27.4,64.)]
WING_WIDTH = 9.50
Q = random.Random(17840922)
HALFPI=pi/2
_PALETTE={}
_stats={}

def _group(n):
    if C.pts: raise ValueError('Unflushed previous geometry '+n)
    frame()
    group(n)

def _save(name,bevel=0):
    frame()
    ob=flush(name,bevel)
    if ob:_stats[name]=(len(ob.data.polygons),1)
    return ob

def _inst(name,sites,func,*args):
    """Identical carved moulds share their mesh, set out around local ground pivots."""
    if not sites:return
    if C.pts:raise ValueError('Unflushed geometry before '+name)
    frame()
    func(*args)
    ob=_save(name)
    if not ob:return
    for i,(x,y,z,a) in enumerate(sites):
        t=ob if i==0 else bpy.data.objects.new(name,ob.data)
        if i:C.col.objects.link(t)
        t.location=(x,y,z)
        t.rotation_euler.z=a
    _stats[name]=(len(ob.data.polygons),len(sites))

def _rect(x,y,w,d,z):
    return [(x-w*.5,y-d*.5,z),(x+w*.5,y-d*.5,z),(x+w*.5,y+d*.5,z),(x-w*.5,y+d*.5,z)]

def _annular(rows,m,smooth=False,flip=False):
    """Stitched closed profile, with no coincident caps at the join."""
    n=len(rows[0])
    nr=len(rows)
    p=[v for row in rows for v in row]
    fs=[]
    for i in range(nr):
        k=i*n
        j=((i+1)%nr)*n
        for a in range(n):
            b=(a+1)%n
            f=(k+a,k+b,j+b,j+a)
            fs.append(f[::-1] if flip else f)
    add(p,fs,m,smooth)

def _table(x,y,z,w,d,h,t,m):
    _annular([_rect(x,y,w,d,z),_rect(x,y,w,d,z+h),_rect(x,y,w-t*2,d-t*2,z+h),_rect(x,y,w-t*2,d-t*2,z)],m)

def _cham(x,z,w,h,t):
    a,b=w*.5,h*.5
    t=min(a*.98,b*.98,t)
    return [(x-a+t,z-b),(x+a-t,z-b),(x+a,z-b+t),(x+a,z+b-t),
            (x+a-t,z+b),(x-a+t,z+b),(x-a,z+b-t),(x-a,z-b+t)]

def _panel(x,y,z,w,h,m=stone,t=.06,d=.08,c=.10,base=None):
    """Chamfered stone architrave: raised outer fillet, bevelled centre, inner reveal."""
    if base is not None:
        frieze(_cham(x,z,w-.2*t,h-.2*t,c),y-d*.12,d*.30,base)
    rows=[]
    for e,f in [(0,0),(0,.68),(.20,.95),(.84,.95),(1,.55),(1,0)]:
        rows.append([(u,y-f*d,v) for u,v in _cham(x,z,w-e*2*t,h-e*2*t,max(.005,c-e*t*.55))])
    _annular(rows,m)

def _ring(x,y,z,rx,rz,t,d,m,n=16):
    rows=[]
    for e,f in [(0,0),(0,.70),(.25,1),(.8,1),(1,.6),(1,0)]:
        rows.append([(x+(rx-t*e)*cos(i*tau/n),y-d*f,z+(rz-t*e)*sin(i*tau/n)) for i in range(n)])
    _annular(rows,m,True)

def _petal(x,y,z,h,w,rot,m=lite):
    """Domed carved leaf in the local X/Z plane, tapered root and curled tip."""
    rows=[]
    sa,ca=sin(rot),cos(rot)
    for u,rx,ry in [(0,.15,.16),(.40,.9,.48),(.75,1,.55),(1,.10,.12)]:
        rows.append([(x+u*h*sa+ca*rx*w*cos(k*tau/5),y-.33*u*w+ry*w*sin(k*tau/5),
                      z+u*h*ca-sa*rx*w*cos(k*tau/5)) for k in range(5)])
    skin(rows,m,True,True)

def _bloom(x,y,z,k,m=cream,n=6):
    for i in range(n):
        _petal(x,y,z,k,k*.255,tau*i/n,m)
    orb(x,y-.27*k,z,.27*k,.18*k,.27*k,eavegold if k>.14 else deep,8,4)

def _scroll(x,y,z,w,h,k,side,m=lite):
    path=[];rs=[]
    for i in range(15):
        u=i/14;q=(1-u)*.91+.09;a=u*pi*2.15
        path.append((x+side*w*q*cos(a),y-.035*u,z+h*q*sin(a)))
        rs.append(k*(1.22-.78*u))
    line(path,rs,m,5)

def _swag(x,y,z,w,h,ma=lite):
    """Pair of climbing S-scrolls with leaves, in low relief."""
    for a in (-1,1):
        line([(x,y,z-h*.4),(x+w*a*.19,y-.02,z-h*.32),(x+w*a*.31,y-.01,z+h*.12),
              (x+w*a*.35,y,z+h*.30),(x+w*a*.46,y,z+h*.23)],
             [h*.064,h*.091,h*.072,h*.05,h*.022],ma,6)
        for u,v,k,q in [(.12,-.34,.37,.32),(.27,-.08,.29,1.10),(.35,.25,.21,-.8)]:
            _petal(x+a*w*u,y-.012,z+h*v,k*h,.072*h,a*q,ma)
        _scroll(x+a*w*.39,y-.016,z+h*.10,w*.087,h*.166,.037*h,a,ma)
    _bloom(x,y-.021,z-h*.07,h*.26,ma)

def _finial():
    """Glazed garden vase with a ribbed shoulder and gilded bud."""
    lathe(0,0,0,[(0,.136),(.045,.146),(.075,.103),(.11,.072),(.16,.099),(.24,.146),
                  (.345,.155),(.386,.114),(.422,.074),(.48,.087),(.512,.092)],stone,12,1,.08)
    lathe(0,0,.49,[(0,.101),(.035,.104),(.055,.060),(.106,.035),(.14,.008)],eavegold,10)
    cyl(0,0,.079,.105,.015,deep,10)

def _urn_panel(x,y,z,w,h):
    """Moulded console supporting a floral vase of the east stair wall."""
    _panel(x,y,z,w,h,stone,.082,.093,.17,rose)
    _panel(x,y-.036,z,w-.25,h-.25,cream,.033,.074,.114)
    k=min(w*.42,h*.43)
    for a in (-1,1):
        _scroll(x+a*k*.54,y-.13,z-.17*k,k*.31,k*.42,.061*k,a,stone)
        _petal(x+a*k*.50,y-.148,z+.02*k,.51*k,.097*k,a*.71)
        _petal(x+a*k*.47,y-.148,z+.08*k,.39*k,.068*k,-a*.48)
        _bloom(x+a*k*.61,y-.14,z+.48*k,k*.177)
    lathe(x,y-.105,z-k*.65,[(v*k,q*k) for v,q in [(0,.31),(.09,.34),(.15,.18),(.23,.14),
              (.31,.24),(.52,.36),(.73,.28),(.87,.16),(.94,.31),(1,.30)]],lite,14,.38,.056)
    _bloom(x,y-.16,z+.46*k,.29*k,lite,7)
    for a in (-1,1):_petal(x,y-.15,z+.32*k,k*.59,.107*k,a*.57,stone)

def _fine_rail(length,rise,depth=.175,step=.375,style=True):
    """Balustrade, starting at (0,0,0), running along local +X."""
    for z,d,h,ma in [(.04,.26,.08,deep),(.112,.225,.076,stone),(.835,.218,.085,stone),(.918,.267,.086,lite)]:
        frieze([(0,z-h/2),(length,z+rise-h/2),(length,z+rise+h/2),(0,z+h/2)],0,d,ma)
    n=max(1,round(length/step))
    for i in range(n):
        f=(i+.5)/n
        x=length*f;z=rise*f
        lathe(x,0,z+.103,[(0,.087),(.077,.087),(.14,.054),(.28,.099),(.35,.095),(.53,.046),(.61,.056),(.644,.082),(.708,.082)],stone,8)

def _rail_trace(a,b,posts=True,step=.375):
    x,y,z=a;u,v,w=b
    l=math.hypot(u-x,v-y)
    if l<.03: return
    frame(x,y,z,atan2(v-y,u-x))
    _fine_rail(l,w-z,step=step)
    if posts:
        for xx,zz in ((0,0),(l,w-z)):
            cube(xx,0,zz+.467,.326,.326,.95,stone)
            for alt,wid,hgt,m in ((.072,.365,.142,deep),(.846,.37,.069,deep),(.935,.407,.117,lite)):
                cube(xx,0,zz+alt,wid,wid,hgt,m)
    frame()

def _pavers(x,y,w,d,z,unit=.78,rows=None,mats_=None,depth=.045):
    """Flush coping flags and pavers, underside supported by mortar."""
    if mats_ is None:mats_=paves
    nx=max(1,round(w/unit));ny=rows or max(1,round(d/unit))
    if abs(x)<.0001 and nx%2==0:nx+=1
    for j in range(ny):
        for i in range(nx):
            cube(x+w*((i+.5)/nx-.5),y+d*((j+.5)/ny-.5),z-depth/2,w/nx-.005,d/ny-.005,depth,Q.choice(mats_))


# ——— Substructure and hydraulics ——————————————————————————————————————————————
def _drain(x,y,tx,ty,gate=False,cover=True,openings=()):
    """Dressed sidewalls, an open conduit, water level, and spanning stone covers."""
    L=math.hypot(tx-x,ty-y)
    frame(x,y,0,atan2(ty-y,tx-x))
    h=1.30 if cover else .87
    cube(L/2,0,-1.192,L,1.05,.156,slate)
    for d in (-1,1):
        last=0.
        for c in sorted([u for side,u in openings if side==d]+[L+.31]):
            stop=c-.31
            if stop>last: cube((last+stop)/2,d*.40,-1.114+h/2,stop-last,.20,h,rock)
            last=c+.31
    cube(L/2,0,-.75,L,.60,.718,water)
    n=max(1,round(L/.87))
    for j in range(n):cube((j+.5)*L/n,0,h-1.015,L/n-.009,1.045,.20,grey)
    if gate:
        for d in (-1,1):cube(L*.56,d*.302,-.49,.113,.084,1.27,bronze)
        for j in range(4):
            cube(L*.56,(j-1.5)*.136,-.201,.057,.134,.726,timber)
        for z in (-.496,.049):cube(L*.56,0,z,.089,.61,.054,bronze)
    frame()

def _copper(path,r,n=12):
    """Hollow pressure pipe with socket sleeves. Ends kept open at branch points."""
    path=[V(p) for p in path]
    rings=[];ins=[]
    u=None
    for j,p in enumerate(path):
        a=(path[min(len(path)-1,j+1)]-path[max(0,j-1)]).normalized()
        if u is None or abs(a.dot(u))>.947:u=a.orthogonal().normalized()
        u=(u-u.dot(a)*a).normalized();v=a.cross(u)
        ring=[(u*cos(tau*k/n)+v*sin(tau*k/n)) for k in range(n)]
        rings.append([p+r*q for q in ring]);ins.append([p+(r-.012)*q for q in ring])
    _annular(rings+ins[::-1],copper,True)
    for p,q in zip(path,path[1:]):
        delta=q-p
        if delta.length<1.15:continue
        count=max(1,round(delta.length/2.45))
        for i in range(count):
            h=p+delta*((i+.5)/count)
            a=delta.normalized()*.07
            # Collars have their own open bore.
            t=delta.normalized();u=t.orthogonal().normalized();v=t.cross(u)
            dirs=[(u*cos(tau*k/n)+v*sin(tau*k/n)) for k in range(n)]
            _annular([[h+a*offset+rr*b for b in dirs] for offset,rr in
                      ((-1,r+.018),(1,r+.018),(1,r-.001),(-1,r-.001))],bronze,True)

def _substructure():
    _group('B01　蓄水楼 · 夯土台 / 砖包砌')
    cube(0,YC,-.424,12.6,27.3,.85,umber)
    z=.001
    levels=[.60,.60,.70,.65,.55,.60,.75,.60,.50,.35,.40]
    for i,dz in enumerate(levels):
        a=8.2+4.65*i/10;b=23.1+4.75*i/10
        cube(0,YC,z+dz/2,a,b,dz,umber if i%2==0 else brick)
        _table(0,YC,z,a+.20,b+.20,dz,.10,brick)
        z+=dz
    cube(0,YC,(z+7.41)*.5,13.36,28.02,7.41-z,brick)
    for h in (.068,.204,.340):
        cube(0,YC,h,14.98,28.2,.13,slate)
    _save('夯土芯 · 十一级倒阶与砖框')
    _group('B02　水路 · 南北沟 / 汲水池 / 闸口')
    for pit in PITS:
        sign=1 if pit<YC else -1
        cy=pit-sign*1.27
        # 23.40 m across, longitudinal spurs to the paired basins.
        openings=[(sign,11.7+q*3.475) for q in (-1,1)]
        if sign>0:openings.append((-1,11.7))
        _drain(-11.7,cy,11.7,cy,openings=openings)
        for sx in (-1,1):
            x=sx*3.01
            _drain(11.70*sx,cy,17.95*sx,cy,cover=False,openings=[(sign*sx,6.25)])
            yy=27.4 if pit<YC else 64.
            _drain(17.95*sx,cy+.30*sign,17.95*sx,yy,cover=False)
            _drain(x+sx*.465,cy+.30*sign,x+sx*.465,pit-.63*sign,gate=True)
            # Excavation fig. 13–15.  Inner ledges at 0.78 m, lower floor 1.74 m.
            cube(x,pit,-1.343,2.87,1.82,.165,rock)
            for i,(a,b,l,w) in enumerate(((-1.26,-.30,1.77,1.32),(-.30,.138,2.11,1.54),
                                          (.138,.48,2.58,1.54))):
                if i:
                    _annular([_rect(x,pit,2.88,1.82,a),_rect(x,pit,2.88,1.82,b),
                              _rect(x,pit,l,w,b),_rect(x,pit,l,w,a)],limestone if i==2 else wetstone)
                else:
                    # 0.62 m lateral sluice into the north/south channel. No solid
                    # retaining wall runs across the bell mouth below the ledge.
                    hz=(a+b)/2;th=.91-w*.5;xx=x+sx*.465
                    for d in (-1,1):
                        cube(x+d*(1.44+l*.5)/2,pit,hz,1.44-l*.5,1.82,b-a,wetstone)
                    cube(x,pit+sign*(.91+w*.5)/2,hz,l,th,b-a,wetstone)
                    for lo,hi in ((x-l*.5,xx-.31),(xx+.31,x+l*.5)):
                        cube((lo+hi)/2,pit-sign*(.91+w*.5)/2,hz,hi-lo,th,b-a,wetstone)
            cube(x,pit,-.825,1.764,1.316,.87,water)
            _table(x,pit,.48,2.963,1.923,.115,.187,grey)
            for dz in (.657,1.013):
                for a in (-1,1):
                    rod((x-1.43,pit+.882*a,dz),(x+1.43,pit+.882*a,dz),.037,bronze)
            for a in (-1,1):
                for b in (-1,1):
                    cyl(x+1.414*a,pit+.88*b,.535,.048,.54,bronze,8)
    # The main western pond returns to channel 1 along the centre line.
    _drain(0,-17.60,0,PITS[0]-1.57,cover=False)
    _save('石条水道 · 水门及四座汲水池')
    _group('B03　供水 · 铜管干线与八角池支管')
    # Pipe is set off the return channel, and dips below the transverse drain.
    _copper([(-1.81,32.06,7.916),(-1.81,31.19,7.916),(-1.81,30.92,7.884),
             (-1.81,30.744,7.72),(-1.81,30.68,7.47),(-1.81,30.68,-1.55),(-1.81,30.60,-1.796),
             (-1.81,30.39,-1.936),(-1.81,30.10,-1.96),(-1.13,28.7,-1.96),(-1.13,22.18,-1.96),
             (-1.13,21.60,-1.82),(-1.13,20.50,-.86),(-1.13,19.92,-.84),(-1.13,-16.48,-.84),
             (-1.012,-16.82,-.84),(-.86,-17.04,-.84),(-.29,-17.31,-.84),(0,-17.60,-.84)],.136,16)
    for end in (0,1):
        ym=29.62 if not end else 61.58
        if end:
            _copper([(1.81,59.12,7.932),(1.81,60.09,7.932),(1.81,60.42,7.841),(1.81,60.52,7.56),
                     (1.81,60.52,-1.48),(1.81,60.62,-1.79),(1.81,60.91,-1.96),(1.81,61.58,-1.96)],.087)
        x0=1.81 if end else -1.577
        for sx in (-1,1):
            yy=27.4 if not end else 64.
            _copper([(x0,ym,-1.96),(sx*13.35,ym,-1.96),(sx*16.03,ym,-1.59),
                     (sx*19.95,yy,-1.52),(sx*20.21,yy,-1.385),(sx*20.3,yy,-1.14),
                     (sx*20.3,yy,.474 if (sx>0)==(yy<40) else .986)],.065,10)
    _save('锡海引下管 · 西池交接 Y−17.60，四角池进水')

# ——— Main walls, false doors, glazed reveals, pilasters and balustrade —————————
def _arch_stones(x,y,z,r,h,d,t,segments=13,keystone=True):
    """Radial springers with readable bed joints and separate crown stone."""
    for j in range(segments):
        a=pi*j/segments+.004;b=pi*(j+1)/segments-.004
        f=.066 if keystone and j==segments//2 else 0
        poly=[(x+(r+q)*cos(th),z+(h+q)*sin(th)) for th,q in
              ((a,-f*.48),(b,-f*.48),(b,t+f),(a,t+f))]
        frieze(poly,y-.5*d-f*.5,d+f,cream if f else stone if j%2 else limestone)
    arc(x,y-d-.005,z,r,h,.024,cream,0,pi,24)

def _sash(x,y,z,w,h,nx=5,nz=9,mid=False):
    """Independent framing channels, panes offset in the rebate on both faces."""
    for i in range(nx):
        for j in range(nz):
            a=x+w*((i+.5)/nx-.5);v=z+h*(j+.5)/nz
            cube(a,y,v,w/nx-.017,.025,h/nz-.017,pane if (i*7+j*9)%13<4 else glass)
    for i in range(nx+1):
        wid=.056 if i in (0,nx) else (.066 if mid and i==nx//2 else .026)
        cube(x+w*(i/nx-.5),y,z+h*.5,wid,.096 if wid>.05 else .059,h+.041,
             timber if i in (0,nx) else bronze)
    for i in range(nz+1):
        wid=.05 if i in (0,nz) else (.041 if i%3==0 else .024)
        cube(x,y,z+h*i/nz,w+.027,.088 if wid>.04 else .063,wid,timber if i in (0,nz) else bronze)
    _panel(x,y-.052,z+h*.5,w+.139,h+.143,umber,.058,.043,.055)
    _panel(x,y+.151,z+h*.5,w+.145,h+.143,wood,.057,.05,.055)

def _casement(w,h,solid=False):
    """Full-depth window bay. A backing wall only in front of the packed central core."""
    z=1.072
    for a in (-1,1):
        cube(a*(w+1.135)/4,.225,(7.18+.465)/2,(w-1.135)*.5,.45,7.18-.465,wall)
    cube(0,.225,(z+.46)/2,1.135,.45,z-.46,wall)
    cube(0,.225,(z+h+7.18)/2,1.135,.45,7.18-z-h,wall)
    if solid:
        cube(0,.644,3.84,w,.379,6.76,brick)
    _sash(0,.142,z,1.118,h,4,9,True)
    for j in (-1,1):
        stripe(j*.668,.011,z+h/2,.166,.122,h+.175,stone)
        stripe(j*.606,-.112,z+h/2,.031,.043,h+.148,lite)
        stripe(j*.707,-.096,z+h*.5,.026,.046,h+.12,deep)
    for a,b,c,d,m in ((-.188,1.44,.141,.114,deep),(-.109,1.733,.224,.082,lite),
                       (-.046,1.61,.245,.081,stone),(h+.063,1.515,.22,.141,stone),
                       (h+.167,1.717,.275,.073,lite)):
        stripe(0,.021,z+a,b,c,d,m)
    _panel(0,-.004,3.977,w-.815,5.968,limestone,.066,.079,.305)
    # Scroll bracket and oculus contained inside each panel, as in plates 11 and 13.
    _swag(0,-.130,4.731,1.575,.50)
    _ring(0,-.051,5.512,.625,.431,.115,.155,stone,20)
    _ring(0,-.155,5.512,.518,.322,.034,.065,cream,20)
    frieze([(.513*cos(tau*j/20),5.512+.307*sin(tau*j/20)) for j in range(20)],-.089,.06,deep)
    _ring(0,-.109,5.512,.371,.228,.022,.042,cream)
    for a in (-1,1):
        _scroll(a*.683,-.13,5.568,.188,.236,.038,a)
        _petal(a*.56,-.085,5.76,.285,.075,a*.77,stone)
    _swag(0,-.066,5.994,1.57,.357)
    stripe(0,-.021,4.913,1.94,.112,.055,limestone)

def _door_leaf(w,h,blind=False,rich=False,ajar=0.):
    """Two framed leaves with bolection mouldings, hinges and swinging pulls."""
    for a in (-1,1):
        begin=len(C.pts)
        x=a*w*.25
        cube(x,.169,h*.5+.48,w*.5-.008,.129,h,redwood if not blind else timber)
        for y in (.103,.270):
            _panel(x,y,h*.5+.48,w*.50-.056,h-.064,wood,.066,.041,.045)
        for dz,ht in ((.192,.29),(.50,.25),(.82,.27)):
            zz=.48+dz*h
            _panel(x,.096,zz,w*.50-.225,ht*h,bronze,.049,.052,.059,wood if not blind else redwood)
            if rich:
                _ring(x,.018,zz,w*.116,ht*h*.349,.024,.028,bronze,10)
                _bloom(x,-.008,zz,min(w*.083,ht*h*.215),bronze,7)
                for v in (-1,1):
                    _petal(x,-.014,zz+v*.061,ht*h*.235,.035,0 if v==1 else pi,eavegold)
            else:
                _ring(x,.032,zz,w*.115,ht*h*.32,.024,.036,bronze,12)
                _petal(x,.022,zz-.114,.26,.102,0,eavegold)
            for j in (-1,1):
                cyl(x+j*(w*.25-.101),.065,zz-.022,.016,.042,bronze,6)
        for f in (.115,.493,.886):
            xx=a*(w*.5-.085)
            cube(xx,.078,.48+h*f,.19,.044,.073,bronze)
            cyl(a*(w*.5-.023),.053,.48+h*f-.077,.039,.154,bronze,8)
        xx=a*.119
        orb(xx,.019,.48+h*.50,.087,.038,.096,gold,8,4)
        arc(xx,-.038,.48+h*.50-.072,.058,.076,.016,bronze,0,tau,12)
        if ajar:
            px,py,_=world((a*w*.5,.16,.48));sa,ca=sin(a*ajar),cos(a*ajar)
            for j in range(begin,len(C.pts)):
                u,v,z=C.pts[j];u-=px;v-=py
                C.pts[j]=(px+u*ca-v*sa,py+u*sa+v*ca,z)

def _door_bay(w,blind=False,end=False):
    r=.91 if blind else .95
    h=2.28 if not end else 2.64
    rise=.652 if not end else .822
    start=.48+h
    for a in (-1,1):
        cube(a*(w+2*r)/4,.2475,(7.18+.47)/2,(w-2*r)*.5,.495,7.18-.47,wall)
    poly=[(r*cos(i*pi/22),start+rise*sin(i*pi/22)) for i in range(23)]+[(-r,7.18),(r,7.18)]
    frieze(poly,.2475,.495,wall)
    if blind:
        cube(0,.644,3.84,w,.379,6.76,brick)
    _door_leaf(2*r-.024,h,blind,not blind,-.316 if end else 0.)
    for a in (-1,1):
        x=a*(r+.12)
        stripe(x,.03,.48+h/2,.24,.20,h,limestone)
        stripe(a*(r+.058),-.157,.48+h/2,.053,.06,h-.08,cream)
        for zz,b,hh in ((.563,.31,.218),(.724,.34,.094),(start-.093,.337,.18),(start+.015,.36,.057)):
            stripe(x,.012,zz,b,.289,hh,stone)
    poly=[(.994*r*cos(i*pi/26),start+.996*rise*sin(i*pi/26)) for i in range(27)]
    frieze(poly,.192,.052,pane)
    stripe(0,.206,start,2*r,.129,.076,timber)
    for j in range(1,8):
        a=j*pi/8
        rod((0,.111,start),(r*cos(a),.111,start+rise*sin(a)),.022,bronze,6)
    arc(0,.071,start,r*.56,rise*.56,.022,bronze,0,pi,18)
    _arch_stones(0,.021,start,r,rise,.221,.238)
    _panel(0,-.004,4.876,w-.785,4.131,limestone,.061,.071,.31)
    _swag(0,-.099,start+rise+.631,1.83,.89,cream)
    for a in (-1,1):
        _scroll(a*.581,-.114,start+rise+.296,.226,.218,.041,a)
        _petal(a*.36,-.137,start+rise+.557,.482,.081,a*.52,limestone)
    _bloom(0,-.109,start+rise+.898,.213,stone,7)
    stripe(0,.05,.457,2*r+.409,.296,.113,stone)

def _pilaster():
    for z,w,d,h,m in [(.158,.95,.442,.32,grey),(.4,.914,.446,.166,stone),(.56,.83,.361,.16,stone),
                    (.725,.7,.29,.17,limestone),(.851,.768,.33,.078,lite),(.947,.653,.273,.129,stone),
                    (3.849,.523,.216,5.689,stone),(6.722,.593,.26,.117,limestone),
                    (6.838,.667,.294,.121,lite),(7.026,.78,.361,.255,stone),(7.163,.871,.389,.092,lite)]:
        stripe(0,.066,z,w,d,h,m)
    for a in (-1,1):
        stripe(a*.154,-.156,3.739,.043,.049,5.244,cream)
        _scroll(a*.182,-.219,6.566,.138,.189,.045,a,stone)
    stripe(0,-.155,3.75,.202,.045,5.271,limestone)
    stripe(0,-.208,3.73,.121,.014,5.168,lite)
    _bloom(0,-.247,6.399,.194,lite,6)
    for a in (-1,1):_petal(a*.077,-.193,6.203,.289,.066,a*.61,cream)

def _attic_panel(w):
    """Raised carved panel with a Chinese pierced floral centre and a plain inner back."""
    cube(0,.048,.559,w,.228,1.11,wall)
    _panel(0,-.061,.556,w-.331,.884,stone,.084,.112,.164,limestone)
    _panel(0,-.143,.556,w-.529,.701,cream,.025,.048,.105)
    _swag(0,-.176,.58,min(w-.611,2.112),.479,lite)
    for a in (-1,1):
        _petal(a*.221,-.196,.566,.536,.067,a*1.322,stone)
    for z,d,h,m in [(.059,.41,.13,stone),(.149,.33,.052,lite),(1.077,.355,.099,stone),(1.174,.409,.107,lite)]:
        cube(0,.041,z,w,d,h,m)

def _attic_post():
    for z,d,h,m in [(0.55,.506,1.12,stone),(.107,.59,.204,limestone),(.212,.618,.068,lite),
                   (1.043,.603,.073,limestone),(1.155,.654,.155,lite)]:
        cube(0,.026,z,d,d,h,m)
    _panel(0,-.221,.648,.36,.681,cream,.056,.061,.065,inset)
    _bloom(0,-.284,.642,.129,cream,5)

def _cornice(w):
    for z,d,h,m in [(7.035,.15,.179,limestone),(7.147,.249,.088,stone),(7.235,.321,.087,lite),
                    (7.344,.249,.138,deep),(7.451,.375,.086,stone),(7.552,.459,.131,stone),
                    (7.666,.515,.117,lite),(7.746,.441,.054,limestone)]:
        stripe(0,.09,z,w+2*(d-.09),d,h,m)
    n=round(w/.409)
    for i in range(n):stripe((i+.5)*w/n-w*.5,-.107,7.358,.142,.128,.155,lite)

def _wing_bases(w,door):
    """Jointed granite skirt, with stepped access where there is a working door."""
    for z,d,h,ma in [(.146,.316,.293,rock),(.378,.485,.173,stone),(.462,.317,.043,limestone)]:
        width=w if not door else (w-2.292)*.5
        if not door:stripe(0,.167,z,width,d,h,ma)
        else:
            for a in (-1,1):stripe(a*(w-width)/2,.167,z,width,d,h,ma)
    if door:
        for i in range(3):
            stripe(0,.027,.08*(i+1),2.382-i*.092,1.111-.366*i,.16*(i+1),stone if i!=1 else limestone)
        for a in (-1,1):
            stripe(a*1.166,.024,.223,.132,1.177,.448,limestone)
            stripe(a*1.166,.024,.465,.157,1.196,.064,lite)

def _perimeter():
    _group('B04　蓄水楼 · 南北十三间与石门柱')
    casements={};doors={};posts=[];pieces={};atticposts=[];vases=[];returns=[]
    for sign in (-1,1):
        a=sign*HALFPI
        for i,(begin,end,hx) in enumerate(LEGS):
            n=7 if i==1 else 3
            w=(end-begin)/n
            for j in range(n):
                y=begin+(j+.5)*w
                pos=(sign*hx,y,0,a)
                frame(*pos)
                if j==n//2:doors.setdefault((w,i==1),[]).append(pos)
                else:casements.setdefault((w,i==1),[]).append(pos)
                pieces.setdefault(round(w,6),[]).append((sign*hx,y,DECK,a))
                _wing_bases(w,j==n//2 and i!=1)
                # Grey brick apron laid in two interlocked courses, relieved at doors.
                if j!=n//2 or i==1:
                    for k in range(2):
                        num=round(w/.414)
                        for t in range(num):
                            cube((t+.5)*w/num-w*.5,-.411-.245*k,.014,w/num-.009,.236,.038,
                                 slate if (t+j+k)%4 else brick)
            for j in range(n+1):
                y=begin+j*w
                posts.append((sign*hx,y,0,a))
                atticposts.append((sign*hx,y,DECK,a))
                vases.append((sign*(hx-.026),y,DECK+1.232,a))
            frame(sign*hx,(begin+end)*.5,0,a)
            _cornice(end-begin)
        for y,turn in ((31.5,pi),(59.7,0.)):
            x=sign*(HALF+WAIST)*.5;w=HALF-WAIST
            frame(x,y,0,turn)
            _wing_bases(w,False);_cornice(w)
            returns.append((x,y,0,turn))
            pieces.setdefault(w,[]).append((x,y,DECK,turn))
    _save('灰砖散水 · 阶条与层叠挑檐')
    for (w,blind),sites in casements.items():
        _inst('素玻璃直棂窗 · '+('内凹台芯' if blind else '两翼水车房'),sites,_casement,w,3.32,blind)
    for (w,blind),sites in doors.items():
        _inst('中间假门' if blind else '水车房南北贯通门',sites,_door_bay,w,blind)
    _inst('两翼回折墙窗',returns,_casement,HALF-WAIST,3.32,False)
    _inst('叠础线脚与茛苕纹壁柱',posts,_pilaster)
    _group('B05　蓄水楼 · 屋面女墙与瓶饰')
    for w,sites in pieces.items():
        _inst('卷草透雕栏板 %.2fm'%w,sites,_attic_panel,w)
    _inst('琉璃镶板望柱',atticposts,_attic_post)
    _inst('柱头宝瓶',vases,_finial)
    _group('B06　蓄水楼 · 两端侧墙与通廊')
    # West end accommodates the ascending terrace. East end is reached by both stairs.
    # The ground doors align with the axis of the passage between the flights.
    for y,turn in ((Y0,0.),(Y1,pi)):
        frame(0,y,0,turn)
        _door_bay(3.6,False,True)
        _wing_bases(3.6,False)
        _cornice(24.)
        for sx in (-1,1):
            frame(sx*6.90,y,0,turn)
            cube(0,.25,3.817,10.20,.5,6.715,wall)
            _wing_bases(10.20,False)
            if y==Y0:
                for zz in (1.086,4.781):
                    _panel(0,-.011,zz+1.034,8.966,2.076,stone,.119,.115,.165,rose)
                    _swag(0,-.157,zz+1.096,4.396,1.496)
            # Flanking roof panels leave a six-metre opening on axis.
            for idx in range(3):
                px=sx*(4.5+idx*3)
                frame(px,y,DECK,turn)
                _attic_panel(3.)
            for px in (3.,6.,9.):
                frame(sx*px,y,DECK,turn)
                _attic_post();_finial_at=DECK+1.232
                frame(sx*px,y,_finial_at,turn)
                _finial()
    _save('东西端墙 · 轴线过门与女墙')

def _slab(xa,xb,ya,yb,z,h,ma,pave=False):
    if xb-xa<.012 or yb-ya<.012:return
    x=(xa+xb)*.5;y=(ya+yb)*.5;w=xb-xa;d=yb-ya
    cube(x,y,z-(h+.0035)/2 if pave else z-h/2,w,d,h-.0035 if pave else h,ma)
    if pave:
        _pavers(x,y,w,d,z,.922,depth=.05)
def _well_floor(pit,xh,ya,yb,z,h,ma,paved=True):
    """Floor bands go round the two hoist holes. No solid cross-capping."""
    _slab(-xh,xh,ya,pit-.785,z,h,ma,paved)
    _slab(-xh,xh,pit+.785,yb,z,h,ma,paved)
    for a,b in ((-xh,-4.30),(-1.72,1.72),(4.30,xh)):
        _slab(a,b,pit-.785,pit+.785,z,h,ma,paved)

def _floor_deck():
    _group('B07　蓄水楼 · 台面 / 暗廊 / 机井楼板')
    for pit,(ya,yb,w) in zip(PITS,(LEGS[0],LEGS[2])):
        _well_floor(pit,w,ya,yb,.48,.115,slate)
        # Foundation stones follow the masonry, leaving the conduit route open.
        for sx in (-1,1):
            cy=pit+(-1.27 if pit<YC else 1.27)
            for aa,bb in ((ya,cy-.525),(cy+.525,yb)):
                cube(sx*11.666,(aa+bb)/2,-.093,.67,bb-aa,.929,brick)
                cube(sx*7.008,(aa+bb)/2,-.184,.57,bb-aa,1.108,brick)
        for y in (ya+.22,yb-.22):
            for sx in (-1,1):cube(sx*6.22,y,-.15,11.20,.43,1.04,slate)
        # Flanking through-passages are open below the hoist rooms. Transverse beams
        # frame the central throughway and clear the apertures around the two shafts.
        for x in (-9.128,-5.95,-1.458,1.458,5.95,9.128):
            for y in (ya+1.3,yb-1.3):
                cube(x,y,.669,.784,.756,.38,limestone)
                cube(x,y,3.898,.495,.495,6.087,wall)
                cube(x,y,6.957,.694,.684,.271,stone)
                cube(x,y,7.118,.854,.854,.112,lite)
            cube(x,(ya+yb)*.5,7.256,.317,yb-ya,.32,timber)
        for y in (pit-.973,pit+.973):
            cube(0,y,7.258,22.932,.328,.314,timber)
        _well_floor(pit,w,ya,yb,DECK,.425,brick)
    # Roof support over the massive core. The inner face of the tin pan is at +7.70.
    cube(0,YC,7.521,15.,28.20,.224,brick)
    _table(0,YC,7.633,15.,28.20,.156,.178,limestone)
    for sx in (-1,1):
        _slab(-7.5 if sx<0 else 3.249,-3.249 if sx<0 else 7.5,31.5,59.7,DECK,.211,slate,True)
    _save('铺墁与梁架 · 四座井口贯通上下')
    _group('B08　屋顶锡海 · 锡皮内胆 / 池壁 / 活水')
    t=_PALETTE['tin']
    # Clear dimensions 5.72 x 27.36 x 1.44 m. Water volume 179.98 cubic metres.
    cube(0,YC,7.6635,5.76,27.4,.073,t)
    _table(0,YC,7.628,6.493,28.138,1.386,.365,brick)
    _table(0,YC,7.696,5.764,27.404,1.444,.022,t)
    _table(0,YC,8.995,6.591,28.186,.145,.429,stone)
    for i in range(23):
        y=YC+(i-11)*(27.36/22)
        cube(0,y,7.707,5.718,.022,.018,t)
        for sx in (-1,1):cube(sx*2.858,y,8.411,.021,.022,1.427,t)
    for sx in (-1,1):
        cube(sx*3.271,YC,7.925,.20,28.19,.198,limestone)
        cube(sx*3.262,YC,8.937,.104,28.129,.072,stone)
        for i in range(14):
            y=YC+(i-6.5)*(27.24/13)
            cube(sx*3.228,y,8.452,.134,.235,.936,stone)
            cube(sx*3.253,y,8.389,.104,.125,.472,lite)
    _save('锡海衬板 · 咬边灰缝及石垣')
    cube(0,YC,8.2745,5.714,27.352,1.149,water)
    _save('锡海 · 常水位 8.85 m')
    # Paired screened outlets.
    for y,sgn in ((31.938,1),(59.262,-1)):
        frame(-1.81*sgn,y,7.917,pi if sgn==1 else 0)
        _ring(0,-.043,0,.209,.209,.077,.081,bronze)
        for k in range(-2,3):
            zz=sqrt(.159**2-(.061*k)**2)
            rod((.061*k,-.138,-zz),(.061*k,-.138,zz),.014,bronze,6)
    _save('滤箅与出水套')

def _arcade_bay(w):
    h=2.761;r=1.019;base=.48;z=base+h
    for a in (-1,1):
        cube(a*(w+2*r)/4,.173,(4.815+base)/2,(w-2*r)*.5,.346,4.815-base,wall)
    poly=[(r*cos(i*pi/22),z+.825*sin(i*pi/22)) for i in range(23)]+[(-r,4.815),(r,4.815)]
    frieze(poly,.173,.346,wall)
    _door_leaf(r*2-.023,h,False,True)
    frieze([(r*cos(i*pi/22),z+.825*sin(i*pi/22)) for i in range(23)],.153,.034,glass)
    _arch_stones(0,.01,z,r,.825,.095,.188)
    for i in range(1,9):
        a=i*pi/9
        rod((0,.033,z),(r*cos(a),.033,z+.821*sin(a)),.023,bronze,6)
    _bloom(0,-.123,z+.282,.252,cream,8)
    _swag(0,-.104,4.376,1.414,.503)
    for a in (-1,1):
        stripe(a*(r+.105),.012,z*.5+base*.5,.201,.113,h,stone)
        stripe(a*(r+.049),-.104,z*.5+base*.5,.037,.059,h,lite)
        for zz in (.697,3.181):stripe(a*(r+.112),.022,zz,.352,.157,.229,limestone)
    _wing_bases(w,True)

def _west_gallery():
    _group('B09　临西券廊 · 三开间 / 梯道与顶层')
    a=11.61;b=22.;m=17.18;w=(b-a)/3
    _slab(-3.60,3.60,a,b,.48,.703,brick,True)
    _slab(-3.60,3.60,a,m,5.2,.399,slate,True)
    _slab(-3.6,3.60,m,b,5.177,.379,slate,False)
    for i in range(4):
        y=a+i*w
        cube(0,y,4.662,6.539,.25,.282,timber)
        for sign in (-1,1):
            cube(sign*3.47,y,2.561,.421,.395,4.264,stone)
            cube(sign*3.47,y,.694,.456,.49,.443,limestone)
            cube(sign*3.47,y,4.548,.476,.507,.461,limestone)
            cube(sign*3.47,y,4.778,.495,.59,.135,lite)
    _save('连廊青砖矮台 · 上层西端标高 5.20')
    bays=[]
    for sign in (-1,1):
        for i in range(3):
            bays.append((sign*3.6,a+(i+.5)*w,0,sign*HALFPI))
    _inst('下层三券铜饰槅扇',bays,_arcade_bay,w)
    for sign in (-1,1):
        frame(sign*3.60,(a+b)/2,0,sign*HALFPI)
        for h,t,d,ma in ((4.741,.139,.168,limestone),(4.858,.109,.268,lite),
                         (4.992,.157,.108,stone),(5.118,.09,.189,cream)):
            stripe(0,.033,h,b-a,d,t,ma)
    frame()
    n=16;step=(b-m)/n;rise=(DECK-5.20)/n
    for i in range(n):
        z=5.20+(i+1)*rise
        cube(0,m+(i+.5)*step,(5.16+z)/2,7.197,step,z-5.16,limestone)
        cube(0,m+i*step+.008,z-.035,7.207,.079,.065,stone)
    for sign in (-1,1):
        for x in (sign*3.37,):
            _rail_trace((x,a+.208,5.2),(x,m,5.2))
            _rail_trace((x,m+.135,5.323),(x,b-.105,DECK))
            frame(x,m,6.192)
            _finial()
    _save('屋顶引梯 · 十六级及两侧栏杆')

# ——— East flight arrangement in plate 12 ——————————————————————————————————————
YFRONT=84.4
RUN=3.8
def _stair_frame(i=0):
    frame(0,YFRONT-i*RUN,0,pi)

def _east_flight(side,i,x0,x1,z0,z1,n):
    """A continuous masonry cheek just below individually modelled risers and nosings."""
    _stair_frame(i)
    a=x0*side;b=x1*side
    dx=(b-a)/n;dz=(z1-z0)/n
    soffit=.10
    if i==3:
        # Only the last flight crosses the vaulted ground-floor throughway.
        low=4.496
        u=2.31*side
        v=z0+(z1-z0)*(u-a)/(b-a)
        frieze([(a,.142),(u,.142),(u,v-soffit),(a,z0-soffit)],RUN/2,RUN,wall)
        frieze([(u,low),(b,low),(b,z1-soffit),(u,v-soffit)],RUN/2,RUN,wall)
    else:
        frieze([(a,.14),(b,.14),(b,z1-soffit),(a,z0-soffit)],RUN/2,RUN,wall)
    for k in range(n):
        x=a+dx*(k+.5);z=z0+dz*(k+1)
        cube(x,RUN*.5,z-(dz+.127)*.5,abs(dx),RUN-.016,dz+.127,limestone)
        cube(x-dx*.47,RUN*.5,z-.039,.085,RUN-.012,.078,stone)
    frieze([(a,z0-.206),(b,z1-.206),(b,z1+.036),(a,z0+.036)],.094,.276,stone)
    frieze([(a,z0-.237),(b,z1-.237),(b,z1-.169),(a,z0-.169)],-.029,.108,lite)
    # Front and back edge of each return have guarding. Inner faces are set in
    # by 150 mm so a turn across the adjoining landing remains open.
    y=YFRONT-RUN*i
    _rail_trace((-a,y-.103,z0),(-b,y-.103,z1),True,.387)
    if i!=3:
        # On the inner side only the upper of two interlocking flights needs a rail.
        # A half-run avoids fencing the next entrance.
        m=.53
        q=a+(b-a)*m;v=z0+(z1-z0)*m
        _rail_trace((-q,y-RUN+.134,v),(-b,y-RUN+.134,z1),False,.387)
    _stair_frame(i)
    # Recessed triangular and trapezoidal soffit panels, following the engraving.
    if i in (0,1,3):
        t1=.36 if i!=1 else .54;t2=.92
        p=a+(b-a)*t1;q=a+(b-a)*t2
        j=z0+(z1-z0)*t1-.458
        k=z0+(z1-z0)*t2-.458
        if i==3:
            j=max(j,5.923)
        if k>j+.154:
            poly=[(p,j),(q,j),(q,k)]
            frieze(poly,-.045,.096,rose)
            for u,v in zip(poly,poly[1:]+poly[:1]):
                rod((u[0],-.094,u[1]),(v[0],-.094,v[1]),.048,limestone,6)
            sc=(k-j)*.229
            dr=1 if q<p else -1
            cx=q+(p-q)*.193;cz=j+(k-j)*.331
            _scroll(cx,-.116,cz,sc*1.16,sc,sc*.159,side,cream)
            _scroll(cx+dr*sc*1.719,-.116,cz-.319*sc,sc*.504,sc*.506,sc*.109,-side,lite)
            _petal(cx,-.102,cz+.823*sc,sc*.681,sc*.251,-dr*.62,stone)
            _petal(cx+dr*sc*.62,-.107,cz-.418*sc,sc*1.486,sc*.248,dr*1.086,stone)
            _petal(cx+dr*sc*1.98,-.104,cz-.279*sc,sc*1.388,sc*.211,dr*1.674,cream)
            _bloom(cx-dr*sc*.385,-.107,cz+.182*sc,sc*.444,cream,6)
    frame()

def _east_flat(side,i,lo,hi,z):
    _stair_frame(i)
    a=lo*side;b=hi*side
    base=.141
    cube((a+b)*.5,RUN*.5,(z+base-.104)/2,hi-lo,RUN,z-base-.104,wall)
    _pavers((a+b)*.5,RUN*.5,hi-lo,RUN,z,.818,depth=.108)
    stripe((a+b)/2,.064,z-.097,hi-lo,.218,.186,stone)
    stripe((a+b)/2,.048,z-.215,hi-lo,.137,.058,lite)
    frame()

def _vault():
    # Open arched passage at the foot of the upper terrace; entry is visible under it.
    _stair_frame(3)
    r=1.452;h=1.13;z=3.423
    for a in (-1,1):
        cube(a*(r+2.31)/2,RUN*.5,(.472+4.518)/2,2.31-r,RUN,4.518-.472,wall)
        for c in (1.528,1.801):
            stripe(a*c,.027,(z+.48)/2,.162,.19,z-.48,stone)
        for v in (.607,3.322):
            stripe(a*1.677,.019,v,.539,.24,.23,limestone)
    poly=[(r*cos(i*pi/23),z+h*sin(i*pi/23)) for i in range(24)]+[(-r,4.71),(r,4.71)]
    frieze(poly,RUN*.5,RUN,wall)
    cube(0,RUN*.5,6.181,3.067,RUN,3.151,wall)
    _arch_stones(0,0,z,r,h,.148,.172,17)
    for i in range(3):arc(0,-.153,z,r+.176+i*.043,h+.176+i*.043,.027,cream,0,pi,24)
    _panel(0,-.005,6.26,2.293,2.403,limestone,.089,.096,.173,rose)
    _ring(0,-.122,6.24,.751,.557,.135,.144,stone,24)
    _ring(0,-.247,6.24,.604,.414,.043,.059,cream,20)
    for a in (-1,1):
        _scroll(a*.726,-.104,6.32,.347,.518,.063,a,cream)
        _petal(a*.39,-.164,6.576,.592,.123,a*.432)
        _petal(a*.42,-.171,5.948,.74,.125,a*1.965,limestone)
        line([(a*.669,-.183,5.96),(a*.86,-.19,5.64),(a*1.18,-.173,4.97),
              (a*1.58,-.133,4.717),(a*1.854,-.107,4.621)], [.068,.062,.079,.065,.022],stone,7)
    _bloom(0,-.229,6.872,.368,cream,8)
    _swag(0,-.119,5.306,1.62,.728)
    _pavers(0,RUN*.5,3.06,RUN,DECK,.784,depth=.097)
    stripe(0,.021,DECK-.075,3.153,.208,.175,lite)
    frame()
    _rail_trace((-1.529,YFRONT-3*RUN-.073,DECK),(1.529,YFRONT-3*RUN-.073,DECK),False)
    frame()

def _east_stair():
    _group('B10　东折梯 · 四折各两列 / 甬道与拱门')
    _slab(-12.,12.,Y1,YFRONT,.145,.348,brick)
    _slab(-2.31,2.31,Y1,YFRONT,.48,.343,slate,True)
    for i in range(3):
        cube(0,YFRONT+.285*(2.5-i),.0795*(i+1),4.697-.118*i,.292,.16*(i+1),limestone)
    _vault()
    _save('东西贯通轴 · 券洞与石券压口')
    for side in (-1,1):
        for i,(a,b,lo,hi,n) in enumerate(((2.31,8.824,.48,2.72,14),(8.824,5.036,2.72,4.472,10),
                                          (5.036,8.824,4.472,5.6,7),(8.824,1.53,5.6,7.84,14))):
            _east_flight(side,i,a,b,lo,hi,n)
        for i in (0,1):
            _east_flat(side,i,8.824,12.,2.72)
        for i in (1,2):
            _east_flat(side,i,2.31,5.036,4.472)
        for i in (2,3):
            _east_flat(side,i,8.824,12.,5.6)
        _save(('南' if side<0 else '北')+'四道梯段 · 石踏跺与三处缓步台')
    _group('B11　东折梯 · 护栏望柱 / 立壁雕饰')
    for side in (-1,1):
        for i,u,v,z in ((0,8.824,11.806,2.72),(1,2.392,5.036,4.472),(2,8.824,11.806,5.6)):
            y=YFRONT-i*RUN-.103
            _rail_trace((-side*u,y,z),(-side*v,y,z),False)
            x=u if i==1 else v
            frame(-side*x,y,z)
            cube(0,0,.467,.33,.33,.988,stone)
            cube(0,0,.934,.435,.435,.117,lite)
            frame(-side*x,y,z+.99)
            _finial()
            _stair_frame(i)
            if i!=1:
                _urn_panel(side*10.412,0,1.462 if i==0 else 4.24,2.318,1.782 if i==0 else 1.919)
            else:
                _urn_panel(side*3.673,0,2.515,2.066,2.832)
                stripe(side*2.458,.012,2.375,.333,.246,3.756,limestone)
                for zz in (1.075,3.799):_bloom(side*2.46,-.271,zz,.149,lite,7)
            frame()
        for ya,yb,z in ((YFRONT-.108,YFRONT-7.6,2.72),(YFRONT-7.72,Y1+.15,5.60)):
            _rail_trace((side*11.802,ya,z),(side*11.802,yb,z),False,.39)
            frame(12.*side,(ya+yb)*.5,0,side*HALFPI)
            for i in range(2):
                _urn_panel((i-.5)*(ya-yb)*.494,0,1.461,2.586,1.78)
                if z>3.:_urn_panel((i-.5)*(ya-yb)*.494,0,4.11,2.586,1.96)
            for h in ([.263,2.612] if z<3. else [.263,2.612,5.485]):
                stripe(0,.018,h,abs(ya-yb),.172,.172,stone)
        for i in (1,2):
            frame(side*2.31,YFRONT-(i+.5)*RUN,0,-side*HALFPI)
            _panel(0,.009,2.311,3.328,3.189,stone,.079,.078,.21,rose)
            _swag(0,-.09,2.341,2.125,1.145,cream)
        _rail_trace((side*2.468,YFRONT-3*RUN+.069,4.475),(side*2.468,YFRONT-RUN-.128,4.475),False,.407)
        frame()
    _save('东梯的华瓶壁饰 · 望柱与回折扶手')

# ——— The two post-1763 windlass pavilions —————————————————————————————————───
HY=(26.45,64.75)
HOUSE_X=5.485
HOUSE_D=3.470
EAVE=11.017

def _house_wall():
    x=HOUSE_X;d=HOUSE_D
    # Local front y=-d is the uphill landing. The second pavilion is turned 180°.
    frame(0,-d,0,0)
    for xx0,xx1 in ((-x,-3.946),(-2.694,-.83),(.83,2.694),(3.946,x)):
        cube((xx0+xx1)/2,.131,1.515,xx1-xx0,.262,3.03,wall)
    cube(0,.131,2.658,1.66,.262,.746,wall)
    frame(0,-d,-.48,0)
    _door_leaf(1.658,2.295,False,True)
    frame(0,-d,0,0)
    for a in (-1,1):
        cx=a*3.32
        cube(cx,.131,.191,1.252,.262,.382,wall)
        cube(cx,.131,2.642,1.252,.262,.776,wall)
        _sash(cx,.119,.384,1.238,1.87,4,6,True)
        _panel(cx,.005,1.313,1.535,2.117,stone,.137,.127,.046)
        _panel(cx,-.057,1.313,1.611,2.197,lite,.047,.119,.046)
        stripe(cx,0,.187,1.819,.207,.139,limestone)
        stripe(cx,0,2.484,1.685,.204,.132,stone)
        _swag(cx,-.135,2.677,1.737,.438)
        stripe(a*.946,.012,1.181,.224,.174,2.36,limestone)
        stripe(a*.883,-.157,1.177,.053,.039,2.35,cream)
        stripe(a*.946,.006,.138,.347,.222,.276,lite)
        _scroll(a*.578,-.176,2.588,.284,.161,.042,a,cream)
        _petal(a*.246,-.145,2.481,.537,.092,a*.52,stone)
        for j in (1.824,4.741):
            u=a*j
            _panel(u,-.005,1.523,.692,2.655,stone,.053,.094,.159,inset)
            _panel(u,-.075,1.501,.529,2.443,cream,.035,.066,.128)
            for v in (.856,1.483,2.11):
                _petal(u,-.165,v-.204,.42,.112,0,stone)
                _ring(u,-.123,v,.147,.244,.035,.047,cream,8)
        for j in (1.299,2.358,4.237,5.25):
            u=j*a
            stripe(u,-.005,1.538,.225,.181,2.965,stone)
            for zz,ww,hh in ((.095,.335,.19),(.227,.296,.073),(2.673,.274,.111),(2.856,.339,.256)):
                stripe(u,0,zz,ww,.214,hh,limestone if zz<.2 else cream)
            _bloom(u,-.201,2.499,.142,stone,6)
            _petal(u,-.187,2.413,.505,.077,pi,deep)
    stripe(0,.015,2.357,2.099,.203,.158,limestone)
    _panel(0,-.016,1.221,2.214,2.42,stone,.052,.118,.035)
    _bloom(0,-.174,2.648,.245,cream,8)
    for a in (-1,1):
        frame(x*a,0,0,a*HALFPI)
        cube(0,.124,1.519,2*d-.506,.248,3.038,wall)
        for j in (-1,0,1):
            u=j*1.976
            _panel(u,.01,1.482,1.621,2.507,limestone,.079,.111,.202,rose)
            _panel(u,-.051,1.485,1.371,2.246,stone,.034,.076,.175)
            _ring(u,-.142,1.478,.469,.596,.102,.113,stone,4)
            _ring(u,-.164,1.478,.364,.465,.047,.131,lite,4)
            _bloom(u,-.213,1.48,.239,lite,8)
            for ii in (-1,1):
                _swag(u,-.101,1.481+ii*.737,1.087,.359)
        for u in (-3.13,-1.,1.,3.13):
            stripe(u,.01,1.43,.249,.186,2.847,stone)
            for z in (.14,2.76):stripe(u,.009,z,.348,.236,.292,lite)
    frame(0,d,0,pi)
    # Rear facade has a central maintenance door and two outlets through the wall.
    for xa,xb in ((-x,-4.603),(-3.607,-2.65),(-2.14,-.797),(.797,2.14),(2.65,3.607),(4.603,x)):
        cube((xa+xb)*.5,.13,1.5175,xb-xa,.26,3.035,wall)
    cube(0,.13,2.648,1.594,.26,.774,wall)
    frame(0,d,-.48,pi)
    _door_leaf(1.573,2.265,False,False,.742)
    frame(0,d,0,pi)
    _panel(0,.014,1.21,1.991,2.432,stone,.155,.114,.069)
    for a in (-1,1):
        x0=a*2.395
        for z,h in ((.599,1.198),(2.312,1.438)):cube(x0,.13,z,.51,.26,h,wall)
        _panel(x0,-.021,1.396,.672,.544,stone,.082,.122,.065)
        for u in (1.522,3.271,4.949):
            stripe(u*a,.013,1.501,.281,.198,2.997,limestone)
            stripe(u*a,-.124,.166,.387,.141,.324,stone)
        cx=a*4.105
        cube(cx,.13,.351,.996,.26,.702,wall)
        cube(cx,.13,2.623,.996,.26,.824,wall)
        _panel(cx,-.004,1.486,1.256,2.527,stone,.074,.091,.176)
        _panel(cx,-.034,1.45,1.132,1.645,cream,.069,.123,.044)
        _swag(cx,-.101,2.451,1.09,.342,stone)
        # Timber louvres provide daylight and cross-ventilation to the wet room.
        for k in range(7):
            zz=.779+k*.227
            stripe(cx,.119,zz,.996,.137,.045,wood)
        for k in (-1,0,1):
            cube(cx+k*.249,.09,1.451,.028,.054,1.527,bronze)
    frame()
    # Ceiling and projecting eaves. A closed cap prevents gaps through the tile bed.
    cube(0,0,2.994,11.072,7.026,.095,timber)
    for xx in (-4.94,-2.61,0,2.61,4.94):
        cube(xx,0,2.834,.143,7.475,.25,timber)
    for wid,dep,h,zz,ma in ((11.153,7.132,.118,2.799,stone),(11.378,7.362,.118,2.913,lite),
                             (11.649,7.616,.078,2.985,limestone),(12.053,7.649,.085,3.037,stone)):
        _table(0,0,zz-h*.5,wid,dep,h,.663,ma)
    for a in (-1,1):
        for k in range(-18,19):
            cube(.306*k,a*3.613,2.832,.101,.272,.181,cream)
        for k in range(-10,11):
            cube(a*5.644,.307*k,2.832,.269,.10,.18,cream)
    frame()

def _back_open_courses(thickness=.014):
    """Give the visible faces and the barrel tile skins an inner surface and
    fired-clay edge returns. Existing closed parts, such as ridge finials, remain unchanged."""
    links=defaultdict(list);edge={}
    for idx,poly in enumerate(C.faces):
        for j,u in enumerate(poly):
            v=poly[(j+1)%len(poly)]
            links[u].append(idx)
            e=(u,v) if u<v else (v,u)
            if e in edge:edge[e]=None
            else:edge[e]=(u,v,idx)
    boundary=[e for e in edge.values() if e]
    todo=[v[2] for v in boundary]
    active=set()
    while todo:
        idx=todo.pop()
        if idx in active:continue
        active.add(idx)
        for j in C.faces[idx]:
            todo.extend(k for k in links[j] if k not in active)
    norms=defaultdict(lambda:V((0,0,0)))
    for idx in sorted(active):
        f=C.faces[idx]
        p,q,r=[V(C.pts[t]) for t in f[:3]]
        normal=(q-p).cross(r-p).normalized()
        for t in f:norms[t]+=normal
    offsets={}
    for idx,norm in norms.items():
        offsets[idx]=len(C.pts)
        C.pts.append(tuple(V(C.pts[idx])-thickness*norm.normalized()))
    for idx in sorted(active):
        C.faces.append(tuple(offsets[t] for t in reversed(C.faces[idx])))
        C.mi.append(C.mi[idx]);C.sm.append(C.sm[idx])
    for u,v,idx in boundary:
        C.faces.append((v,u,offsets[u],offsets[v]))
        C.mi.append(C.mi[idx]);C.sm.append(False)

def _roof_kit():
    # Same tile mould and ridge joinery on the throne hall and water houses.
    from architecture import rooftop
    rooftop(12.375,7.88,1.533,True)
    _back_open_courses()
    frame()

def _jar(x,y,z,handle=True):
    """Tin-hooped lifting jar with an actual mouth, inner walls and hinged bail."""
    prof=[(0,.162),(.068,.192),(.193,.221),(.321,.217),(.431,.156),(.473,.152),(.502,.178),
          (.532,.174),(.536,.143),(.489,.125),(.421,.132),(.304,.193),(.183,.197),(.071,.151),(.054,.134)]
    lathe(x,y,z,prof,umber,16)
    for zz,r in ((.072,.197),(.321,.222),(.482,.172)):
        lathe(x,y,z+zz,[(0,r+.002),(.023,r+.002),(.026,r-.01)],bronze,12)
    if handle:
        arc(x,y,z+.376,.22,.323,.016,bronze,0,pi,15)
        for j in (-1,1):
            orb(x+j*.209,y,z+.377,.035,.037,.038,bronze,6,4)

def _lift():
    """One hand spindle over its opening, two ropes and a pair of spare jars."""
    # Coordinates local to the shaft centre; deck is local z=0.
    for a in (-1,1):
        x=a*1.248
        cube(x,0,.089,.31,2.066,.178,timber)
        cube(x,0,.981,.182,.215,1.864,wood)
        cube(x,0,1.858,.271,.258,.266,bronze)
        cube(x,0,1.996,.266,.288,.08,wood)
        for j in (-1,1):
            rod((x,j*.92,.114),(x,j*.018,1.462),.061,timber,7)
            rod((x,j*.871,.146),(x,j*.871,1.11),.046,wood)
            cube(x,j*.883,.943,.091,.106,.116,bronze)
        for t in (.209,.868,1.491):cube(x,0,t,.203,.241,.068,bronze)
    for y in (-.889,.889):
        cube(0,y,.084,2.63,.156,.168,timber)
        cube(0,y,.938,2.58,.07,.095,wood)
        cube(0,y,.518,2.58,.059,.073,wood)
    z=1.873
    rod((-1.474,0,z),(1.474,0,z),.086,bronze,12)
    rod((-1.072,0,z),(1.072,0,z),.194,wood,18)
    for j in (-1,1):
        for x0 in (.135,1.03):
            x=j*x0
            rod((x-.032,0,z),(x+.032,0,z),.268,bronze,16)
        hx=j*1.397
        # Hand wheel and offset crank, kept under the eaves.
        path=[(hx,.422*cos(k*tau/24),z+.422*sin(k*tau/24)) for k in range(25)]
        line(path,.045,wood,7)
        for k in range(4):
            ang=tau*k/8
            t=.407*cos(ang);w=.407*sin(ang)
            rod((hx,-t,z-w),(hx,t,z+w),.027,timber,6)
        rod((hx,j*.382,z+.162),(j*1.724,j*.382,z+.162),.042,bronze,8)
        rod((j*1.459,j*.382,z+.162),(j*1.677,j*.382,z+.162),.051,wood,8)
        # Opposite payout directions on the spindle.
        turns=4 if j<0 else 10
        x=j*.376;path=[]
        for k in range(turns*12+1):
            u=k/(turns*12)
            angle=(u-1)*tau*turns
            path.append((x+j*(1-u)*turns*.032,j*.212*cos(angle),z-j*.212*sin(angle)))
        bottom=-7.927 if j<0 else -.025
        path.append((x,j*.212,bottom+.696))
        line(path,.017,deep,6)
        _jar(x,j*.212,bottom)
        _jar(j*.408,1.318,.006)
    # A shallow tin-lined, bracketed chute to the tank. Lowered towards the receiving lip.
    x=0.
    for a in (-1,1):
        cube(a*.725,1.74,.671,.12,.162,1.342,timber)
    cube(0,1.74,1.333,1.621,.173,.131,wood)

def _chute(x,y,sx,sgn):
    # The outlet opening is near x=+/-2.395 on the inner side of each pump house.
    u=sx*2.395
    end=32.31 if sgn>0 else 58.89
    ya=y+sgn*1.298
    mid=(ya+end)*.5
    def path(dx,z):
        return [(x+dx,ya,9.357+z),(u+dx,y+sgn*3.07,9.304+z),
                (u+dx,end-sgn*1.14,9.216+z),(u+dx,end,9.171+z)]
    for dx in (-.159,.159):
        r=path(dx,.078)
        for a,b in zip(r,r[1:]):
            a=V(a);b=V(b);v=(b-a).normalized()
            q=V((-v.y,v.x,0))*.016
            e=V((0,0,.092))
            skin([[p-q-e,p+q-e,p+q+e,p-q+e] for p in (a,b)],bronze,True,True,False)
    r=path(0,0)
    for a,b in zip(r,r[1:]):
        a=V(a);b=V(b);v=(b-a).normalized()
        q=V((-v.y,v.x,0))*.17;e=V((0,0,.021))
        skin([[p-q-e,p+q-e,p+q+e,p-q+e] for p in (a,b)],_PALETTE['tin'],True,True,False)
    for yy in (y+sgn*3.65,end-sgn*1.052):
        cube(u,yy,8.465,.125,.149,1.247,wood)
        cube(u,yy,9.116,.439,.203,.184,timber)

def _pavilions():
    _group('B12　东西水车房 · 机房 / 琉璃瓦庑殿顶')
    _inst('水车房 · 三间立面与后出水口',[(0,HY[0],DECK,0),(0,HY[1],DECK,pi)],_house_wall)
    _inst('水车房 · 琉璃四坡屋面与鸱尾',[(0,HY[0],EAVE,0),(0,HY[1],EAVE,0)],_roof_kit)
    _group('B13　汲水 · 辘轳 / 麻绳 / 汲罐与导流槽')
    lifts=[]
    for y in PITS:
        sgn=1 if y<YC else -1
        for sx in (-1,1):
            lifts.append((3.01*sx,y,DECK,0 if sgn>0 else pi))
            _chute(3.01*sx,y,sx,sgn)
    _save('汲罐翻水槽 · 过墙引至锡海')
    _inst('木辘轳 · 两绳四罐及扶手架',lifts,_lift)

# ——— Octagonal fountains immediately north and south of the wings ————————————
def _oct_ring(r,z,start=pi/8):
    return [(r*cos(start+i*pi/4),r*sin(start+i*pi/4),z) for i in range(8)]

def _pool_bowl():
    """Jointed battered parapet, a shallow stone bed above the garden's paving plane."""
    drain_rect=_cham(0,2.35,.20,.20,.016)
    _annular([_oct_ring(3.37,-.143,-5*pi/8),_oct_ring(3.37,.022,-5*pi/8),
              [(u,v,.022) for u,v in drain_rect],[(u,v,-.143) for u,v in drain_rect]],rock)
    _table(0,2.35,-1.092,.266,.266,1.117,.033,bronze)
    cube(0,2.35,-.383,.196,.196,.838,water)
    _table(0,2.35,.025,.241,.241,.018,.028,bronze)
    for k in range(-2,3):
        cube(k*.036,2.35,.038,.012,.205,.013,bronze)
    # Hand-set flags stop at the actual opening in the pool bed.
    A=2.945*cos(pi/8);B=2.945*sin(pi/8)
    runs=(-A,-2.209,-1.671,-B,-.568,0.,.568,B,1.675,2.25,2.45,A)
    for idx,(ya,yb) in enumerate(zip(runs,runs[1:])):
        ya+=.002;yb-=.002
        wa=min(A,A+B-abs(ya));wb=min(A,A+B-abs(yb))
        for side in (-1,1):
            n=round((wa+wb)/1.31);w0=.1 if idx==9 else .002
            for j in range(n):
                f=j/n;g=(j+1)/n
                poly=[(side*(w0+(width-w0)*frac+off),yy) for width,frac,off,yy in
                      ((wa,f,.002,ya),(wa,g,-.002,ya),(wb,g,-.002,yb),(wb,f,.002,yb))]
                prism(poly,.022,.032,paves[(idx+3*j+side)%7])
    _annular([_oct_ring(r,z) for r,z in [(3.355,.006),(3.4,.029),(3.4,.081),(3.323,.096),
              (3.26,.162),(3.26,.242),(3.021,.242),(2.942,.064),(2.942,.021)]],limestone)
    for i in range(8):
        a=pi/8+i*pi/4;b=a+pi/4
        def p(r,f,z):
            return (r*((1-f)*cos(a)+f*cos(b)),r*((1-f)*sin(a)+f*sin(b)),z)
        for j in range(3):
            # Three coping blocks a facet. Tiny open joints reveal the bedding course.
            ra=(j+.005)/3;rb=(j+.995)/3
            section=[(3.293,.208),(3.344,.237),(3.353,.283),(3.326,.311),(3.293,.332),
                     (3.018,.332),(2.984,.302),(2.984,.238),(3.017,.208)]
            strip=[[p(r,f,z) for r,z in section] for f in (ra,rb)]
            skin(strip,stone if (i+2*j)%4 else lite,True,True,False,True)
    for j in range(2):
        _annular([_oct_ring(r,z) for r,z in [(3.267,.149+.036*j),(3.272,.161+.036*j),
                  (3.269,.170+.036*j),(3.189,.168+.036*j),(3.19,.15+.036*j)]],cream)
    lathe(0,0,.027,[(0,.391),(.073,.394),(.108,.324),(.168,.317),(.198,.222)],wetstone,16)

def _knoll(x,y,z,w,d,h,m=rock,seed=5,n=11):
    """A small irregular, water-worn rock, retaining a low silhouette."""
    rnd=random.Random(seed)
    rows=[]
    for zz,b in [(-.89,.49),(-.62,.89),(.02,1),(.556,.829),(.854,.463),(1,.17)]:
        rr=[]
        for i in range(n):
            a=tau*i/n;r=b*rnd.uniform(.86,1.08)
            rr.append((x+w*(r*cos(a)+.133*zz),y+d*(r*sin(a)-.08*zz),z+h*(zz+rnd.uniform(-.107,.107))))
        rows.append(rr)
    skin(rows,m,True,True)

def _goat():
    """Recumbent ram looking along −Y: shoulders, muzzle, ears and closed spiral horns."""
    orb(0,-.367,.501,.244,.414,.226,marble,14,8)
    orb(0,-.561,.539,.204,.224,.246,stone,12,7)
    line([(0,-.537,.503),(0,-.617,.677),(0,-.689,.804)],[.168,.152,.124],marble,10)
    for a in (-1,1):
        line([(a*.129,-.493,.47),(a*.163,-.612,.338),(a*.135,-.779,.313)],
             [.096,.067,.052],stone,7)
        orb(a*.134,-.794,.315,.052,.083,.041,limestone,8,4)
        orb(a*.117,-.208,.444,.146,.175,.139,marble,9,6)
    orb(0,-.71,.829,.155,.161,.147,stone,12,8)
    # Tapering forehead rolling into the nose.
    line([(0,-.741,.85),(0,-.852,.798),(0,-.924,.723)],[.116,.092,.069],marble,9)
    orb(0,-.929,.721,.072,.061,.053,deep,9,5)
    for a in (-1,1):
        orb(a*.093,-.826,.845,.034,.026,.019,deep,9,5,a*.363)
        orb(a*.098,-.839,.845,.015,.016,.015,slate,7,4)
        orb(a*.211,-.699,.841,.102,.059,.034,cream,8,5,-a*.253)
        q=[]
        for j in range(21):
            f=j/20;b=pi*.694+f*tau*.932;r=.15*(1-.69*f)
            q.append((a*(.132+.089*sin(pi*f*.71)),-.649+r*cos(b),.865+r*sin(b)))
        line(q,[.059*(1-.70*j/20) for j in range(21)],limestone,8)
        for j in (5,9,13):
            p=V(q[j]);d=(V(q[j+1])-V(q[j-1])).normalized()*.013
            rod(p-d,p+d,.063*(1-.7*j/20),stone,7)
        for j in range(4):
            u=-.2-.123*j
            line([(a*.139,u,.648),(a*.2,u-.035,.603),(a*.217,u-.048,.552),
                  (a*.215,u-.083,.577)],[.027,.023,.021,.008],lite,5)
        orb(a*.027,-.974,.729,.012,.012,.008,slate,6,4)
    line([(0,-.904,.703),(0,-.902,.615),(0,-.86,.561)],[.045,.036,.005],stone,7)

def _monkey(pose):
    """Small seated bronze monkeys. Pose 0 shelters, pose 1 reaches, pose 2 recoils."""
    ma=bronze if pose==0 else copper
    hi=bronzelight;shadow_m=oxide
    # The hips, bent thighs and tail keep the weight on the plinth.
    orb(0,.024,.205,.211,.177,.181,ma,14,9)
    rows=[]
    for z,w,d,c in [(.145,.145,.146,.042),(.241,.169,.131,.016),(.371,.144,.119,.018),
                     (.487,.171,.152,.031),(.586,.208,.145,.034),(.634,.147,.108,.019),(.666,.094,.092,.01)]:
        rows.append([(w*cos(k*tau/16),c+d*sin(k*tau/16),z) for k in range(16)])
    skin(rows,ma,True,True)
    orb(0,-.078,.484,.121,.059,.181,hi,12,7)
    for a in (-1,1):
        line([(a*.091,.039,.214),(a*.192,.027,.184),(a*.227,-.097,.251),
              (a*.203,-.196,.094),(a*.166,-.249,.065)],
             [.116,.108,.088,.053,.038],ma,10)
        orb(a*.153,-.271,.066,.067,.094,.04,hi,10,6)
        for k in range(4):
            x=a*(.119+.024*k)
            line([(x,-.302,.069),(x+a*.007,-.365+.011*k,.048),(x+a*.009,-.373+.011*k,.026)],
                 [.015,.013,.009],hi,6)
    tail=[(0,.147,.216),(.136,.231,.179),(.267,.21,.096),(.338,.124,.043),(.344,-.044,.015),
          (.368,-.223,-.02),(.463,-.316,-.071),(.552,-.322,-.121),(.603,-.263,-.115),(.581,-.179,-.071),(.529,-.183,-.059)]
    line(tail,[.054,.047,.043,.038,.034,.033,.031,.027,.024,.021,.014],ma,8)
    # Malar plane, two eye bowls, flared ears, overhanging brows and a protruding muzzle.
    orb(0,-.016,.778,.181,.158,.187,ma,16,11)
    orb(0,-.126,.755,.142,.083,.145,hi,15,9)
    orb(0,-.198,.692,.104,.076,.071,ma,14,8)
    orb(0,-.188,.649,.085,.044,.035,hi,12,6)
    line([(-.067,-.248,.676),(-.033,-.263,.665),(0,-.265,.661),
          (.033,-.263,.665),(.067,-.248,.676)],.0058,shadow_m,5)
    for a in (-1,1):
        orb(a*.183,-.022,.783,.064,.034,.083,ma,12,7,a*.334)
        orb(a*.194,-.049,.785,.041,.021,.057,shadow_m,10,6,a*.39)
        arc(a*.187,-.071,.784,.039,.048,.008,hi,-.77,pi+.879,10)
        orb(a*.062,-.184,.802,.048,.027,.031,ma,11,6,a*.201)
        orb(a*.062,-.203,.802,.024,.017,.017,eye,11,7)
        line([(a*.028,-.207,.794),(a*.048,-.212,.816),(a*.069,-.213,.821),(a*.094,-.19,.811)],[.009,.008,.009,.004],hi,6)
        line([(a*.008,-.197,.836),(a*.048,-.207,.858),(a*.091,-.188,.854),
              (a*.133,-.166,.829)],[.013,.023,.021,.011],ma,7)
        line([(a*.045,-.196,.778),(a*.074,-.196,.771),(a*.102,-.174,.793)],
             [.011,.013,.005],hi,5)
        orb(a*.018,-.261,.728,.014,.011,.01,eye,7,4)
        for j in range(5):
            xx=.115+.012*j
            line([(a*xx,-.073,.901-.018*j),(a*(xx+.032),-.069,.869-.023*j),
                  (a*(xx+.027),-.066,.825-.024*j)],[.012,.018,.004],hi if j%3==1 else ma,6)
        for j in range(4):
            b=.292+j*.48
            line([(a*.01,-.01,.963),(a*.025*j,.024+.018*j,.956-.011*j),
                  (a*.037*j,.057+.021*j,.922-.02*j)],[.009,.013,.003],hi if j==2 else ma,5)
    # Three distinct poses and hand placements. The hand anchors also locate the pole.
    arms=(
       (((-.241,-.112,.421),(.039,-.274,.349)),((.268,-.138,.506),(.058,-.269,.592))),
       (((-.207,-.164,.394),(-.004,-.335,.417)),((.255,-.193,.716),(.192,-.179,.897))),
       (((-.289,-.095,.727),(-.151,-.184,.897)),((.317,-.085,.707),(.223,-.213,.863))))[pose]
    for j,(elbow,wrist) in enumerate(arms):
        a=(-1,1)[j]
        u=V((a*.157,-.001,.572));v=V(elbow);e=V(wrist)
        line([u,u.lerp(v,.43),v,v.lerp(e,.6),e],[.078,.068,.059,.046,.034],ma,10)
        orb(*v,.062,.059,.063,ma,9,6)
        orb(*e,.049,.04,.056,hi,10,6)
        for k in range(4):
            f=(k-1.5)*.017
            if pose==2:
                v1=e+V((f,-.025,.024));v2=e+V((f*1.31,-.033,.064));v3=e+V((f*1.49,-.016,.087))
            else:
                v1=e+V((.015*a,-.022,f));v2=e+V((-.014*a,-.05,f*1.024));v3=e+V((-.043*a,-.036,f))
            line([v1,v2,v3],[.012,.011,.007],hi,5)
        line([e+V((a*.036,.004,.005)),e+V((a*.046,-.034,-.023)),e+V((a*.034,-.041,-.03))],
             [.021,.017,.01],ma,6)

def _parasol():
    """Lotus-ribbed metal parasol. The finial is the upright nozzle."""
    x=.049;y=-.271;z=2.278
    rod((x,y,.793),(x,y,z+.02),.024,bronze,10)
    for hh in (.912,1.67,1.844,2.191):
        cyl(x,y,hh,.042,.064,eavegold,10)
    r=.944
    def canopy(a,t):
        q=(.982+.018*cos(a*12))*t*r
        return (x+q*cos(a),y+q*sin(a),z-.327*t**1.18+.038*t**4*cos(a*12))
    rows=[[canopy(tau*i/72,t) for i in range(72)] for t in (1,.91,.71,.48,.27,.10,.012)]
    start=len(C.mi)
    _annular(rows+[[(u,v,w-.024) for u,v,w in row] for row in rows[::-1]],patina,True)
    for idx in range(6*72,13*72):C.mi[start+idx]=bronze
    for idx in range(13*72,14*72):C.mi[start+idx]=gold
    for j in range(12):
        a=tau*j/12
        rib=[canopy(a,t) for t in (.025,.234,.49,.784,1)]
        line(rib,.015,gold,6)
        p=V(canopy(a,.766));p.z-=.042
        rod((x,y,1.785),p,.017,bronze,6)
        p=V(canopy(a,1))
        lathe(*p-V((0,0,.145)),[(0,.008),(.073,.036),(.085,.023),(.119,.012),(.155,.022)],eavegold,8)
    lathe(x,y,z-.045,[(0,.045),(.052,.082),(.087,.053),(.114,.067),(.151,.038),
                      (.181,.041),(.184,.024),(.12,.022)],bronze,14)
    cyl(x,y,z+.101,.022,.011,shadow,12)

def _goat_basin():
    for j in range(6):
        a=tau*j/6
        _knoll(.571*cos(a),.571*sin(a),.151,.344,.284,.153,wetstone,811+j)
    lathe(0,0,.162,[(0,.82),(.068,.9),(.096,.853),(.122,.623),(.151,.572),(.244,.499),
                     (.539,.294),(.579,.36),(.617,.391),(.646,.4),(.677,.369)],limestone,24,1,.049)
    for i in range(4):
        frame(0,0,0,pi*.25+i*HALFPI)
        _goat()
    frame(0,0,.826)
    _monkey(0)
    frame()
    _parasol()

def _leaf(o,p,w,s,ma):
    """Folded lanceolate iron leaves, shaded separately on the two planes."""
    d=p-o;axis=d.normalized();r=axis.cross(V((0,0,1))).normalized()
    b=axis.cross(r).normalized()
    u=r*cos(s)+b*sin(s);v=axis.cross(u)
    rows=[]
    for f,h in ((0,.074),(.454,1.),(.79,.738),(1,.044)):
        c=o+f*d+v*sin(f*pi)*.024
        rows.append([c+u*h*w,c+v*h*w*.416,c-u*h*w,c-v*.094*h*w])
    skin(rows,ma,True,True,False)

def _iron_tree():
    """Cast osmanthus. Grounded ramifying branches, flower sprays, hive and bees."""
    rand=random.Random(17630601)
    base=V((0,.216,.152))
    trunk=[base,V((-.032,.306,.507)),V((-.097,.299,.751)),V((.024,.264,1.121)),
           V((.163,.233,1.427)),V((.122,.208,1.796)),V((-.036,.185,2.08)),V((.099,.193,2.476))]
    line(trunk,[.136,.114,.108,.081,.072,.063,.038,.014],dark,12)
    for j in range(6):
        a=tau*j/6+.051
        d=V((cos(a),sin(a),0))
        q=base+.239*d+V((0,0,.096))
        line([base+.093*d+V((0,0,.391)),q,base+.461*d],[.048,.058,.017],bronze,6)
        _knoll(.491*cos(a),.226+.489*sin(a),.167,.319,.251,.16,rock,184+j)
    for j in range(11):
        a=j*2.4+.373
        d=V((cos(a),sin(a),0));b=V((-sin(a),cos(a),0))
        v=2+int(j*.411);p=trunk[v].lerp(trunk[min(v+1,7)],rand.uniform(.17,.92))
        h=rand.uniform(2.01,2.421)+.032*j
        q=d*rand.uniform(.63,1.051)+V((.016,.233,h))
        if j==10:q=V((.1,.22,2.875))
        mid=p.lerp(q,.485)+b*rand.uniform(-.319,.221)-V((0,0,.195))
        line([p,mid,p.lerp(q,.797)+V((.016,.039,-.147)),q],[.049,.038,.021,.011],bronze if j%4 else dark,7)
        for k in range(3):
            u=q.lerp(mid,.285*k)
            e=u+b*rand.uniform(-.297,.325)+d*rand.uniform(-.158,.165)+V((0,0,rand.uniform(.121,.357)))
            line([u,u.lerp(e,.56)+d*.041,e],[.018,.012,.005],bronze,6)
            for l in range(7):
                q0=u.lerp(e,.197+.127*l)
                aa=a+rand.uniform(-1.312,1.125)+pi*(l%2)
                v=V((cos(aa),sin(aa),rand.uniform(-.384,.963))).normalized()
                _leaf(q0,q0+v*rand.uniform(.13,.259),rand.uniform(.028,.047),rand.uniform(.42,1.154),
                      patina if (k+j+l)%4 else bronze)
            if (j+k)%2==0:
                for m in range(4):
                    u=e+V((.026*cos(m*HALFPI),.026*sin(m*HALFPI),.015*(m%2)))
                    orb(*u,.026,.023,.026,eavegold if m%3 else gold,6,4)
    # One hanging nest below a clear branch; wire carriers disappear at normal distance.
    line([(.143,.214,1.691),(-.039,.012,1.88),(-.224,-.168,2.017),(-.326,-.192,1.971)],
         [.042,.032,.021,.012],bronze,7)
    lathe(-.324,-.199,1.637,[(0,.058),(.037,.091),(.076,.119),(.128,.134),(.194,.129),
           (.226,.112),(.281,.078),(.316,.036),(.344,.015)],bronze,14)
    for j in range(5):
        z=1.701+j*.046
        r=.147-.019*abs(j-1.468)
        lathe(-.324,-.199,z,[(0,r),(.019,r+.003),(.027,r-.015)],gold,12)
    orb(-.338,-.32,1.738,.023,.017,.022,shadow,7,4)
    for j in range(7):
        a=j*2.245
        x=-.288+.243*cos(a);y=-.217+.147*sin(a);z=1.63+.357*(.5+.5*sin(a+.676))
        rod((-.313,-.208,1.821),(x,y,z),.0024,bronze,4)
        orb(x,y,z,.026,.014,.015,gold,7,4)
        for sgn in (-1,1):orb(x-.008,y+sgn*.013,z+.011,.018,.009,.013,bronze,6,4)

def _tree_basin():
    _iron_tree()
    _knoll(-.565,-.29,.233,.40,.366,.245,wetstone,199)
    _knoll(.456,-.217,.201,.321,.282,.201,rock,63)
    frame(-.539,-.287,.428,.147)
    _monkey(1)
    frame(.513,-.239,.367,-.469)
    _monkey(2)
    frame()
    # Seal and knob, supported by the first monkey. A raised wand points to the nest.
    cube(-.487,-.618,.91,.23,.171,.109,gold)
    cube(-.487,-.618,.859,.241,.181,.033,bronze)
    lathe(-.487,-.618,.963,[(0,.043),(.018,.061),(.066,.055),(.084,.027)],bronze,9)
    line([(-.403,-.511,1.161),(-.326,-.429,1.333),(-.303,-.254,1.68)],[.021,.017,.014],gold,6)
    for a in (-1,1):
        x=a*1.201;y=-.663;z=.172
        _knoll(x,y,z,.196,.174,.137,wetstone,411+a)
        lathe(x,y,z+.054,[(0,.068),(.063,.082),(.087,.041),(.119,.046),(.144,.031)],bronze,10)
        rod((x,y,.101),(x,y,.254),.038,copper)
        rod((0,0,.085),(x,y,.079),.033,bronze,7)
    frame()

# ——— Looping hydraulic detail. The keys are embedded, with no Python handlers. ———
def _cycle(name,sites,fn,period,steps=8):
    """Each sample shares topology. An absolute key sequence wraps smoothly in NLA."""
    frame()
    fn(0.)
    ob=_save(name)
    base=ob.shape_key_add(name='零相位',from_mix=False)
    keys=ob.data.shape_keys;keys.name=name+' · 循环'
    keys.use_relative=False
    base.interpolation='KEY_LINEAR'
    n=len(ob.data.vertices)
    for i in range(1,steps+1):
        k=ob.shape_key_add(name='相位 %02d'%i,from_mix=False)
        k.interpolation='KEY_LINEAR'
        if i==steps:continue
        fn(tau*i/steps)
        if n!=len(C.pts):raise ValueError('Inconsistent animated topology in '+name)
        k.data.foreach_set('co',[v for p in C.pts for v in p])
        C.pts.clear();C.faces.clear();C.mi.clear();C.sm.clear()
    keys.eval_time=base.frame;keys.keyframe_insert(data_path='eval_time',frame=1)
    keys.eval_time=k.frame;keys.keyframe_insert(data_path='eval_time',frame=period+1)
    ac=keys.animation_data.action;ac.name=name+' · 水流周期'
    for layer in ac.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for point in fc.keyframe_points:point.interpolation='LINEAR'
                    fc.modifiers.new('CYCLES')
    keys.eval_time=base.frame
    for i,(x,y,z,a) in enumerate(sites):
        obj=ob if i==0 else bpy.data.objects.new(name,ob.data)
        if i:C.col.objects.link(obj)
        obj.location=(x,y,z);obj.rotation_euler.z=a
        obj['周期_帧']=period
    _stats[name]=(len(ob.data.polygons),len(sites))

def _spray(p,q,apex,r,phase,seed,steps=18,drop_count=5,jitter=.014):
    """Constant horizontal velocity, vertical acceleration 9.81 m/s²; smaller
    cross-section on the falling, accelerating part. Perturbations vanish at outlet."""
    p=V(p);q=V(q)
    vv=sqrt(max(.0,2*9.81*(apex-p.z)))
    duration=(vv+sqrt(max(.0,2*9.81*(apex-q.z))))/9.81
    dv=V((q.x-p.x,q.y-p.y,0))
    lateral=math.hypot(dv.x,dv.y)/duration
    start_speed=math.hypot(lateral,vv)
    def sample(t):
        h=t*duration;u=p+dv*t;u.z+=vv*h-4.905*h*h
        v=math.hypot(lateral,vv-9.81*h)
        f=phase+seed*1.891-t*19.443
        u.x+=jitter*t*(.411*sin(f*2+seed)+.738*sin(f))
        u.y+=jitter*t*(.384*cos(f*2-1.311)+.711*cos(f+seed))
        rad=r*min(1.64,max(.51,sqrt(start_speed/max(v,.159))))*(1+t*(.169*sin(f*2)+.092*cos(f)))
        return u,rad
    path=[];rs=[]
    for i in range(steps+1):
        pt,rad=sample(i/steps)
        path.append(pt);rs.append(rad)
    line(path,rs,jet,6)
    for i in range(drop_count):
        a=seed*2.871+i*3.397
        t=.25+.67*((i+.48)/drop_count)+.024*sin(phase+a)
        q,rr=sample(t)
        q.x+=cos(a)*(.037+.028*cos(phase+a))
        q.y+=sin(a)*(.042+.016*sin(phase*2+a))
        q.z+=.034*sin(a+phase)
        rr=max(.0045,rr*(.462+.236*sin(a+phase)))
        orb(*q,rr,rr,rr*1.786,jet,5,3)

def _ripple_mesh(phase,kind):
    n=48
    center=(.049,-.271) if kind else (0,.124)
    reach=1.249 if kind else 1.036
    rows=[]
    for i in range(23):
        coords=[]
        for j in range(n):
            a=tau*j/n
            # Radius to the true octagonal boundary along a radial bearing.
            r=2.945*cos(pi/8)/cos((a+pi/8)%(pi/4)-pi/8)
            t=1 if i<2 else 1-(i-1)*.0473
            x=t*r*cos(a);y=t*r*sin(a)
            d=math.hypot(x-center[0],y-center[1])-reach
            z=.185+.012*exp(-1.333*abs(d))*sin(17*d-phase*2.0)+.004*sin(10*x-4*y-phase)
            coords.append((x,y,.037 if i==0 else z))
        rows.append(coords)
    skin(rows,water,True,True,True)

def _splash(pt,phase,seed,n=4):
    for j in range(n):
        a=2.449*j+seed;u=.5+.392*sin(phase+a)
        rr=.034+.101*u
        x=pt[0]+rr*cos(a);y=pt[1]+rr*sin(a)
        r=.007+.007*cos((phase+a)*2)**2
        orb(x,y,.187+.259*u*(1-u),r,r,r*1.538,foam if j%3==0 else jet,6,3)
    for j in range(2):
        r=.029+.020*cos(phase+seed+j)
        orb(pt[0]+.044*j,pt[1]+.025*sin(phase+seed),.19,r,r*.897,r*.476,foam,7,4)

def _parasol_spray(phase):
    x=.049;y=-.271
    # Six slender jets share an upright central outlet. They descend onto
    # the lobed canopy, then fall from the outer edge as an annular curtain.
    for j in range(6):
        a=tau*j/6+.179
        r=.457+.035*sin(phase+j)
        q=(x+r*cos(a),y+r*sin(a),2.103)
        _spray((x,y,2.399),q,3.107+.042*cos(j+phase),.0093,phase,j,19,5,.023)
    for j in range(12):
        a=tau*j/12
        x0=x+.916*cos(a);y0=y+.916*sin(a)
        v=1.344+.104*sin(j*7.411+phase)
        q=(x+v*cos(a),y+v*sin(a),.165)
        _spray((x0,y0,1.996),q,1.999,.012,phase,j+7,12,4,.027)
        _splash(q,phase,j,4)

def _tree_spray(phase):
    # Two bronze rose-heads throw water up to the iron canopy, where it breaks apart.
    for a in (-1,1):
        _spray((a*1.201,-.663,.314),(a*.512,.129,1.998),2.311+.056*cos(phase+a),
               .017,phase,3+a,20,9,.024)
    for j in range(9):
        a=tau*j/9+.2
        p=(.637*cos(a),.206+.554*sin(a),2.137+.095*sin(phase+j))
        r=1.243+.158*cos(phase+j)
        q=(r*cos(a),.189+r*sin(a),.169)
        _spray(p,q,p[2]+.035,.008,phase,j,12,6,.049)
        _splash(q,phase,j,5)

def _side_pools():
    # Copperplates 11 and 13 show the osmanthus on the NE / SW diagonal.
    tree=[];goat=[]
    for x,y in BASINS:
        site=(x,y,0,HALFPI if x>0 else -HALFPI)
        (tree if (x>0)==(y<40) else goat).append(site)
    _group('B14　南北四池 · 八角池壁及石铺底')
    _inst('八角水池 · 石压沿与水床',tree+goat,_pool_bowl)
    _group('B15　八角池 · 铜猴 / 铁桂 / 石羊与伞')
    _inst('东北与西南池 · 蜂猴挂印',tree,_tree_basin)
    _inst('西北与东南池 · 四羊猴打伞',goat,_goat_basin)
    _group('B16　八角水法 · 落水 / 水珠 / 池面循环')
    _cycle('蜂猴池 · 池面',tree,lambda p:_ripple_mesh(p,0),39,6)
    _cycle('石羊池 · 池面',goat,lambda p:_ripple_mesh(p,1),41,6)
    _cycle('铁桂水法 · 双泉喷冠',tree,_tree_spray,19,8)
    _cycle('铜伞水法 · 向上喷射与伞缘落水',goat,_parasol_spray,23,8)

def build(g):
    """Public stage entry. All generated geometry stays inside B collections."""
    assert g is C
    _stats.clear()
    Q.seed(17840922)
    _PALETTE['tin']=g.material('B07e　锡海 · 錾接锡皮','9A9D9A',.383,.86,4)
    _substructure()
    _perimeter()
    _floor_deck()
    _west_gallery()
    _east_stair()
    _pavilions()
    _side_pools()
    frame()
    if C.pts:raise RuntimeError('Reservoir geometry has not been committed')
    out=C.W/'reservoir'
    out.mkdir(exist_ok=True)
    count=sum((p*n for p,n in _stats.values()))
    (out/'stage-counts.json').write_text(json.dumps({'estimated_quads':count,'components':_stats},ensure_ascii=False,indent=2),encoding='utf8')
    return {'name':'蓄水楼及四面水景','quads':count,'sites':BASINS,'y_west':Y0,'y_east':Y1,'deck':DECK,'stair':84.4,'tin':(5.72,27.36,1.44)}
