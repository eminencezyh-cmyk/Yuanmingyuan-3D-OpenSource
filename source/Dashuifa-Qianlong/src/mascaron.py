"""Sculpted limestone fountain mask. V points into the masonry.
The seven-tier waterfall and the presence of the lion are described by the park.
The modelling of eyes, locks, lips, and bronze sleeve are interpretive.
"""
from craft import *

# Continuous relief bed. Socket planes, full cheeks, sloping brow and parted jaw
# share a single surface. The inner return is annular right through the masking stone.
def face(x,z):
    a=abs(x)
    def bell(c,b,u,v):
        return exp(-((a-c)/u)**2-((z-b)/v)**2)
    ab=sqrt(max(.0004,1-(x/.535)**2-((z-.194)/.558)**2))
    depth=.391-.208*ab
    depth-=.067*bell(.358,.234,.124,.128)+.054*bell(.283,.013,.151,.188)
    depth+=.046*bell(.187,.332,.116,.081)
    depth-=.098*bell(.203,.411+.16*(a-.152),.162,.077)
    depth-=.138*bell(0,.332,.103,.192)
    depth+=.018*bell(0,.469,.022,.091)
    depth-=.183*bell(.129,.113,.144,.104)
    depth-=.084*bell(.059,.211,.126,.075)
    depth+=.018*bell(.223,.143-.7*(a-.204),.068,.041)
    depth-=.109*bell(0,-.164,.192,.102)
    # Blended lip at rim. Normal falloff leaves room for the cast ferrule.
    dr=sqrt((a/.997)**2+(z*1.007)**2)
    lip=.074-.046*exp(-((dr-.132)/.042)**2)-.021*(z>.0)*min(1.,max(0.,z*13))
    t=min(1.,max(0.,(dr-.108)/.082));t=t*t*(3-2*t)
    return lip*(1.-t)+t*depth
def annulus(rings,mat,flip=False):
    w=len(rings[0]);h=len(rings)
    fs=[]
    for j in range(h):
        for i in range(w):
            a=j*w+i;b=j*w+(i+1)%w;c=(b+w)%(w*h);d=(a+w)%(w*h)
            fs.append((d,c,b,a)if flip else (a,b,c,d))
    g.add([p for r in rings for p in r],fs,mat,True)

def relief_bed():
    N=176
    angles=[tau*i/N for i in range(N)]
    ext=[]
    for a in angles:
        si,co=sin(a),cos(a)
        aa=(si/.535)**2+(co/.558)**2
        bb=-2*co*.194/.558**2
        cc=(.194/.558)**2-1.
        ext.append((si,co,(-bb+sqrt(bb*bb-4*aa*cc))/(2*aa)))
    layers=[]
    for h in range(69):
        f=h/68
        q=[]
        for si,co,ray in ext:
            rad=.095+f*(ray-.095)
            u,z=rad*si,rad*co
            q.append((u,face(u,z),z))
        layers.append(q)
    for y,l in ((.441,1.014),(.607,1.049),(.804,1.031),(.931,.949),(.974,.92),(.974,.421)):
        layers.append([(si*ray*l,y,co*ray*l)for si,co,ray in ext])
    for y,r in ((.974,.089),(.556,.087),(.316,.087),(.161,.087),(.095,.088),(.069,.091)):
        layers.append([(si*r,y,co*r)for si,co,ray in ext])
    annulus(layers,stone)
    # Turned tube with a rolled, unbroken bronze lip. Open bore radius 62 mm.
    layers=[]
    for y,r in ((.622,.062),(.062,.062),(.016,.062),(.006,.064),
                (.002,.068),(.002,.079),(.006,.086),(.013,.089),(.017,.096),(.024,.098),
                (.031,.097),(.035,.095),(.041,.105),(.048,.108),(.055,.109),(.066,.105),
                (.077,.097),(.133,.097),(.148,.092),(.607,.092),(.622,.091)):
        layers.append([(sin(a)*r,y,cos(a)*r) for a in angles[::2]])
    annulus(layers,bronze)
    # Deeper portion of the feed is hidden in the wall.
    layers=[[(sin(a)*r,y,cos(a)*r)for a in angles[::2]]for y,r in
        ((1.294,.061),(.589,.061),(.583,.067),(.583,.094),(.604,.096),(1.294,.096))]
    annulus(layers,g.oxide)
    rod((0,1.106,0),(0,1.213,0),.079,g.dark,32)
def raised(points,r,m=lite,ridges=False):
    q=spline(points,6,tight=.397)
    radii=[r*(.13+.89*max(0.,sin(pi*i/(len(q)-1)))**.58) for i in range(len(q))]
    line(q,radii,m,12)
    if ridges:
        p=[(u,v-w*.94,z)for (u,v,z),w in zip(q,radii)]
        line(p,[.12*w for w in radii],cream,7)

def facial_details():
    # Thick leonine alae and the heart-shaped end of the nose.
    layers=[]
    for zz,xx,cy,rr in ((.156,.019,.043,.027),(.174,.049,.031,.057),(.188,.096,.026,.068),
           (.214,.132,.021,.084),(.239,.145,.023,.087),(.265,.134,.027,.083),
           (.282,.108,.032,.076),(.292,.073,.041,.058),(.31,.056,.052,.047),(.343,.042,.071,.031)):
        layers.append([(xx*cos(tau*i/48),cy+rr*sin(tau*i/48),zz+.003*cos(2*tau*i/48))for i in range(48)])
    skin(layers,limestone,True,True,True)
    for s in (-1,1):
        orb(.105*s,.012,.229,.057,.058,.052,limestone,24,14,.277*s)
        orb(.09*s,-.049,.221,.036,.013,.021,g.grey,24,14,s*.9)
        raised([(s*x,y,z)for x,y,z in [(.049,-.052,.213),(.079,-.062,.24),(.109,-.048,.249),(.133,-.034,.238),(.135,-.029,.208),(.107,-.026,.193)]],.0106,stone)
        raised([(s*x,y,z)for x,y,z in [(.002,-.026,.174),(.035,-.042,.183),(.055,-.053,.212),(.058,-.052,.232)]],.0093,stone)
        # Almond-shaped eye, fitted lids and a small shadowed carved pupil.
        cx=s*.181;cy=.178;cz=.346
        orb(cx,cy,cz,.095,.095,.082,cream,32,20)
        orb(cx-.004*s,.087,cz-.002,.033,.012,.034,limestone,24,13)
        orb(cx-.004*s,.076,cz-.002,.015,.006,.017,deep,24,10)
        for side in (-1,1):
            q=[];r=[]
            for j in range(37):
                t=j/36;b=max(.000001,sin(t*pi))
                x=.077+.216*t
                z=.329+.028*t+(.048 if side>0 else -.038)*b**.804
                d=face(x,z);ey=cy-.095*sqrt(max(0,1-((x-.181)/.095)**2-((z-cz)/.082)**2))
                y=min(d,ey-.004)
                q.append((s*x,y,z));r.append(.015+(.012 if side>0 else .006)*b)
            line(q,r,stone,12)
        raised([(s*x,y,z)for x,y,z in [(.068,.144,.312),(.125,.134,.274),(.218,.152,.267),(.312,.169,.288),(.373,.19,.339)]],.025,limestone)
        # Sweeping cheek and a shallow second crease.
        for j in (0,1):
            path=[]
            for x,z in [(.286,.343),(.365,.327),(.409,.262),(.368,.195),(.317,.135),(.315,.069)]:
                x+=.028*j;z-=.01*j
                path.append((x*s,face(x,z)+.011,z))
            raised(path,.037 if not j else .024,stone)
        for i in (0,1,2):
            path=[]
            for x,z in [(.026,.342),(.084,.393),(.158,.441),(.244,.465),(.325,.449),(.385,.403)]:
                z+=i*.037;x+=.006*i
                path.append((x*s,face(x,z)-.009,z))
            raised(path,(.041,.022,.017)[i],lite if not i else stone)
        # Four furrows flow from the upper lip into the ruff.
        for j in range(4):
            path=[]
            for x,z in [(.115,.128),(.179,.143),(.238,.116),(.294,.063),(.339,.055),(.374,.083)]:
                zz=z-j*.029;x+=.011*j
                if x*x+zz*zz<.013:x=.122
                path.append((s*x,face(x,zz)-.002,zz))
            raised(path,.0125+.001*j,stone)
        raised([(s*x,face(x,z)+.003,z) for x,z in [(.162,-.028),(.177,-.09),(.158,-.142),(.096,-.171),(.021,-.179)]],.021,stone)
        # Chin flows down and back, clearing the fall into the first scallop.
        for j in range(4):
            x=.046+j*.072
            pts=[(s*(x*.96),face(x,-.103)+.009,-.103),
                 (s*(x+.017),.142+.014*j,-.153),
                 (s*(x+.031),.175+.024*j,-.242+.01*j),
                 (s*x,.152+.029*j,-.291+.012*j),
                 (s*(x-.022),.141+.018*j,-.269+.01*j)]
            raised(pts,.053-.004*j,stone,True)
    for i in range(-2,3):
        u=i*.034
        path=[]
        for h in (.453,.518,.561,.605,.652):
            t=(h-.453)/.2;x=u*(1+.954*t)+.031*sin(t*pi*1.33+i*.71)
            path.append((x,face(x,h)+.012,h))
        raised(path,.024,stone)

def mane():
    # Deeply scalloped stone backing, radiating S-locked mane and curled tips.
    N=22
    for i in range(N):
        aa=(i+.5)*tau/N
        s=1 if aa<pi else -1
        a=aa if s>0 else tau-aa
        if a>2.75:continue
        c,d=sin(a),cos(a)
        r=.527+.026*cos(4*a)
        def coord(shift,along,y):
            return s*((r+along)*c+shift*d),y,.212+(.474+along)*d-shift*c
        center=coord(0,0,.484)
        orb(*center,.132,.212,.188,limestone,20,14,a*s)
        # The relief kisses the back stone and tightens as it reaches the curled end.
        points=[(-.056,-.147,.305),(-.074,-.048,.267),(.007,.022,.253),(.081,.086,.283),
                (.074,.138,.328),(.026,.154,.337),(-.035,.119,.307),(-.033,.079,.28),(.012,.064,.263)]
        dx=.38*(i%2)-.16
        path=[coord(u+dx*q,q,y-.011*cos(5*a))for u,q,y in points]
        raised(path,.061+.009*sin(a*5.),stone,True)
    for s in (-1,1):
        # Low side locks emerge from behind the cheeks into the border.
        for j in range(4):
            zz=.407-j*.126
            p=[(.285,zz),(.416,zz+.055),(.455,zz+.036),(.514,zz-.034),
               (.473,zz-.114),(.411,zz-.135),(.405,zz-.091),(.434,zz-.078)]
            path=[]
            for i,(x,z)in enumerate(p):
                x-=.029*max(0,j-1)
                y=max(.145,min(.317,face(x,z)))+.035*sin(pi*i/4)-.027
                path.append((s*x,y,z))
            raised(path,.047+.007*j,stone,True)
        # Blended pinna with carved rim.
        orb(s*.405,.303,.507,.128,.103,.146,stone,22,13,.705*s)
        p=[(.336,.217,.458),(.324,.229,.536),(.37,.221,.6),(.453,.228,.627),(.516,.24,.582),(.499,.206,.488),(.443,.17,.441)]
        raised([(s*x,y,z)for x,y,z in p],.036,stone)
        raised([(s*x,y,z)for x,y,z in [(.364,.21,.523),(.407,.187,.563),(.448,.194,.545),(.441,.192,.516),(.412,.184,.508)]],.027,limestone)
def sculpt():
    relief_bed();facial_details();mane()
def clear_pan(start,z):
    # Soften the lower row of locks on the underside of the chin. End above the
    # first disk even at the back of the mask, where the water level is higher.
    for i in range(start,len(g.pts)):
        x,y,k=g.pts[i]
        if k<z-.17:g.pts[i]=(x,y,z-.17+.137*tanh((k-z+.17)/.137))
