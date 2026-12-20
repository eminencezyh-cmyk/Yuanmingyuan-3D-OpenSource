"""Paired grape columns and the frontispiece, reconstructed from plate XIV and Ohlmer J."""
from yy_detail import *

def maple(x,d,z,wide,tall,twist=0,m=lite,small=False):
    """A five lobed vine leaf, stem, serrated perimeter and split veins."""
    ca,sa=cos(twist),sin(twist)
    n=36 if small else 52
    def pt(t,a):
        # Sinus and rounded outside edge of each lobe.
        ay=abs(a)
        lobe=(.78+.219*abs(cos(2.52*a))**.63)*(.81+.19*cos(1.31*a))
        lobe*=1.+.069*cos(13*a)
        xq=wide*t*sin(a)*lobe
        zq=tall*t*(.34+.66*cos(a))*lobe
        dq=d+(.007+.048*t**.44+.031*sin(pi*t)+.016*cos(2.63*a)*t)*(.7 if small else 1)
        return (x+ca*xq-sa*zq,-dq,z+sa*xq+ca*zq)
    rings=[[pt(t,2.372*(2*i/n-1)) for i in range(n+1)] for t in (.021,.28,.62,.85,1)]
    skin(rings,m,False,False,True)
    rim=rings[0][:1]+[row[0] for row in rings[1:]]+rings[-1][1:]+[row[-1] for row in reversed(rings[:-1])]
    skin([[(a,-d+.011,b) for a,y,b in rim],rim],m,True,False,False)
    for k in range(-2,3):
        a=k*.923
        path=[]
        for t in (0,.32,.61,.87):
            u,v,h=pt(.025+.957*t,a*(.803+.197*t))
            path.append((u,v-.002,h))
        line(path,[.011,.0093,.006,.0035],cream if m==lite else lite,5)
def bunch(x,d,z,w,amount=1.,seed=0,m=stone):
    rng=random.Random(1783+seed)
    # The negative spaces are kept small so the carved grapes remain attached to the shaft.
    for row,num in enumerate((3,4,3,2,1)):
        for i in range(num):
            q=(i-(num-1)*.5)
            r=w*(.92+rng.uniform(.0,.134))
            u=x+(q*1.765+rng.uniform(-.142,.142))*w
            v=z-(row*1.48+rng.uniform(-.17,.17))*w*amount
            dp=d+w*(.42-.12*q*q)
            orb(u,-dp,v,r,r*.967,r*1.034,m,12,7)
    for row,num in ((0,2),(1,2),(2,1)):
        for i in range(num):
            q=i-(num-1)*.5
            orb(x+q*w*1.734,-d-w*1.47,z-(row+.42)*w*1.594*amount,w*.927,w*.869,w*.954,lite,12,7)
def radius(z):
    t=min(1.,max(0.,(z-1.544)/3.624))
    return .387-.047*t+.021*sin(pi*t)
def wrap(start,a):
    # Carve on the unrolled arc, then bend onto the actual entasis of the shaft.
    for i in range(start,len(g.pts)):
        x,y,z=g.pts[i];r=radius(z);theta=a+x/r
        g.pts[i]=((r-y)*sin(theta),-(r-y)*cos(theta),z)
def colshaft():
    splay_foot(0,0,0,[(.469,1.319,1.35),(.577,1.321,1.359),(.624,1.205,1.224),(.705,1.197,1.22),
          (.78,1.114,1.129),(.837,1.06,1.092),(.883,1.061,1.091),(.951,1.149,1.159),
          (1.009,1.149,1.159),(1.06,1.104,1.12),(1.115,1.089,1.105)],marble)
    splay_foot(0,0,1.097,[(0,1.089,1.124),(.051,1.152,1.146),(.144,1.164,1.177),(.167,1.087,1.098)],lite)
    lathe(0,0,1.237,[(0,.519),(.046,.533),(.079,.536),(.103,.478),(.124,.46),(.144,.501),(.181,.502),
      (.209,.489),(.228,.453),(.243,.439),(.26,.451),(.283,.444),(.302,.413),(.318,.385)],stone,64)
    lathe(0,0,0,[(z,radius(z)) for z in [1.529+3.714*i/18 for i in range(19)]],marble,72)
    lathe(0,0,5.154,[(0,.338),(.041,.371),(.071,.381),(.098,.367),(.129,.401),(.165,.397),
         (.192,.366),(.266,.388),(.415,.423),(.514,.469),(.567,.507),(.607,.515),(.646,.506),(.681,.573)],lite,56)
    # Multi-directional carved tracery on the capital.
    for j in range(12):
        frame(0,0,0,j*tau/12)
        leaf(0,.39,5.251,.009,.428,.115,.142,stone,.018,True,True)
        for k in (-1,1):
            leaf(0,.396,5.348,k*.109,.221,.064,.103,lite,-.019*k,True)
        if j%2==0:
            scroll(0,.495,5.64,.149,.151,.086,lite,1,pi*.28,1.14,18)
    frame()
    for i in range(4):
        frame(0,0,0,i*pi/2)
        if i==0:splay_foot(0,0,5.763,[(0,.993,.993),(.092,1.12,1.12),(.15,1.156,1.156),(.182,1.111,1.111)],marble)
        for j in (-1,1):
            scroll(j*.41,.503,5.566,.16,.196,.081,stone,j,1.334,1.31,16)
            leaf(j*.16,.457,5.346,j*.267,.322,.132,.166,stone,j*.024,True,True)
        blossom(0,.504,5.648,.161,cream,7,stone)
    frame()
def carved_shaft():
    # Three interlaced stems, with a full relief facing the garden and smaller leaves on the back.
    for j in range(3):
        ang=j*tau/3
        start=len(g.pts)
        path=[]
        for i in range(86):
            t=i/85
            path.append((.141*sin(tau*t*2.37+j*.41),-.012,1.535+t*3.685))
        line(path,[.047-.014*(i/85) for i in range(86)],stone,7)
        for k in range(5):
            z=1.794+.708*k+.064*sin(j*1.51+k*.66)
            sign=1 if (k+j)%2 else -1
            x=.141*sin(tau*(z-1.535)/3.685*2.37+j*.41)
            roll(bez((x,z),(.09*sign,z+.144),(.256*sign,z+.117),(.217*sign,z+.233),10),.009,.046,stone,.054,'r')
            roll(bez((x,z+.026),(-.032*sign,z+.13),(-.212*sign,z+.279),(-.218*sign,z+.319),10),.011,.041,lite,.036,'b')
            maple(-.178*sign,.008,z+.243,.181,.276,.544*sign,lite,j!=0)
            maple(.183*sign,.013,z+.217,.145,.185,-.901*sign,stone,True)
            bunch(.204*sign,.019,z+.092,.0445,.984,10*j+k)
            leaf(x,.013,z+.016,-.199*sign,-.137,.078,.086,cream,.034*sign,True,True)
            scroll(-.144*sign,.02,z-.041,.118,.159,.032,lite,sign,.514,1.24,13)
            if (j+k)%2==0:blossom(.019,.05,z+.196,.084,cream,6,stone)
            # Attach two short sprays to the main stem between adjacent bunches.
            # A second winding leaf vein breaks up the regular spacing of the clusters.
            c=(k+j)%3
            if k<4:
                z0=z+.318
                xt=.141*sin(tau*(z0-1.535)/3.685*2.37+j*.41)
                v=.056*sin(tau*(k/7+j/3))
                p=bez((xt,z0),(xt-.139*sign,z0+.087),(.098*sign,z0+.251),(.169*sign,z0+.356),11)
                roll(p,.012,.034,marble,.048,'r')
                leaf(xt,.011,z0,.101*sign,.243+v,.079,.081,lite,-.05*sign,True,True)
                leaf(xt,.013,z0+.046,-.138*sign,.237-v,.068,.079,stone,.054*sign,True,True)
                maple(.076*sign,.011,z0+.298,.143,.185+v,-sign*(.593+v),stone,True)
                if c==1:scroll(-.021*sign,.025,z0+.309,.099,.081,.027,cream,sign,.676,1.316,12)
            if j==0 and k in (1,3):
                bunch(.032,.021,z+.153,.031,1.03,39+k,lite)
        wrap(start,ang)
def abacus():
    # The projecting entablature bears into the south wall behind each column.
    # It steps out in successive planes at the cornice.
    block(0,-.223,3.369,.737,.571,4.881,marble)
    for i in (-1,1):
        block(i*.322,.055,3.38,.059,.073,4.59,stone)
    cornice(0,-.07,.522,1.11,[(0,.097,1.371),(.123,.098,1.374),(.169,.028,1.215),(.253,.007,1.202),
           (.338,-.07,1.08),(.386,-.073,1.073),(.463,.012,1.221),(.502,.029,1.229),(.575,.051,1.322),(.63,.081,1.381),(.686,.081,1.381)],stone)
    cornice(0,-.07,5.716,1.028,[(0,-.011,.838),(.134,-.006,.875),(.222,.083,1.473),(.303,.081,1.476),
           (.343,.062,1.452),(.391,.098,1.491),(.448,.083,1.487),(.476,.094,1.509)],marble)
    cornice(0,-.07,6.174,1.242,[(0,-.043,1.462),(.066,-.018,1.522),(.094,.041,1.567),(.153,.046,1.572),(.209,.084,1.594),
           (.256,.133,1.634),(.31,.131,1.635),(.364,.174,1.68),(.421,.192,1.696)],stone)
    cornice(0,-.07,6.533,1.502,[(0,-.008,1.58),(.039,.038,1.682),(.059,.041,1.698),(.097,.125,1.778),(.117,.143,1.792),
           (.216,.143,1.792),(.245,.17,1.827),(.334,.174,1.839),(.38,.192,1.849),(.422,.224,1.889),(.502,.226,1.897),(.534,.196,1.864)],lite)
    for i in range(10):
        x=(i-4.5)*.14
        block(x,1.52,6.39,.061,.121,.137,lite)
def oculus(r,accent=False):
    """Concentric stone reveals and a radial pierced floral lattice, facing -Y."""
    def R(t):return r*t
    # Recessed dark glass and radial fillets, gradually brightening toward the stone rim.
    plate(oval(0,0,R(1.02),R(1.02),72),-.113,.074,glass)
    for k,dp,w,m,style in ((1.128,.025,.156,stone,'s'),(1.034,.006,.071,cream,'b'),(.979,-.034,.051,deep,'b'),
         (.942,-.052,.038,bronze,'r'),(.686,-.038,.058,bronzelight,'b'),(.646,-.053,.019,bronze,'b'),(.211,-.031,.052,gold,'r')):
        contour(oval(0,0,R(k),R(k),56 if r<.7 else 80),R(dp),R(w),m,R(w*.88),style)
    # Tapered bars and lobed quatrefoils. No added hands or numerals.
    for i in range(16):
        a=i*tau/16
        def tr(u,v):return (R(cos(a)*u-sin(a)*v),R(sin(a)*u+cos(a)*v))
        c,s=cos(a),sin(a)
        p1=tr(.69,0);p2=tr(.932,0)
        roll([p1,p2],R(-.044),R(.017),bronze,R(.028),'b')
        t=a+tau/32
        x,z=R(.814*cos(t)),R(.814*sin(t))
        if i%2==0 or accent:
            for j in (-1,1):
                leaf(x,R(-.026),z,R(.104*cos(t)-j*.046*sin(t)),R(.104*sin(t)+j*.046*cos(t)),R(.027),R(.036),gold,0,False,False,4)
        orb(x,R(.016),z,R(.043),R(.042),R(.043),bronzelight,7,4)
    for i in range(8):
        a=tau*i/8
        def loc(u,v):return (R(cos(a)*u-sin(a)*v),R(sin(a)*u+cos(a)*v))
        for j in (-1,1):
            c=[(.159,0),(.222,j*.114),(.318,j*.108),(.417,j*.046),(.421,j*.123),(.489,j*.169),(.538,j*.102),(.578,j*.067),(.589,j*.025),(.658,0)]
            roll([loc(u,v) for u,v in route(c,4)],R(-.032),R(.028),bronzelight,R(.039),'r')
        x,z=loc(.381,0)
        leaf(x,R(-.021),z,R(.168*cos(a)),R(.168*sin(a)),R(.056),R(.051),gold,0,False,True,5)
        x,z=loc(.255,0)
        orb(x,R(.016),z,R(.051),R(.037),R(.051),bronze,8,5)
    # Nested floral devices over a continuous bronze backing bridge the two annular courses.
    for i in range(8):
        a=(i+.5)*tau/8
        c,s=cos(a),sin(a)
        path=[(R(c*u),R(s*u))for u in (.218,.635)]
        roll(path,R(-.045),R(.025),bronze,R(.028),'b')
        for j in (-1,1):
            leaf(R(c*.488),R(-.028),R(s*.488),R(c*.102-j*s*.049),R(s*.102+j*c*.049),
                 R(.025),R(.031),bronzelight,0,False,False,3)
        if accent:
            blossom(R(c*.794),R(-.048),R(s*.794),R(.093),bronzelight,5,gold)
    orb(0,0,0,R(.163),R(.113),R(.163),bronzelight,19,9)
    blossom(0,.073*r,0,.103*r,gold,7,bronzelight)
CROWN_Z=10.406
CROWN_R=.923
def stone_ring(inner,outer,back,front,m):
    n=len(inner)
    verts=[]
    for p,d in ((outer,back),(outer,front),(inner,front),(inner,back)):
        verts.extend((x,-d,z) for x,z in p)
    add(verts,[(k*n+i,k*n+(i+1)%n,((k+1)%4)*n+(i+1)%n,((k+1)%4)*n+i)
       for k in range(4) for i in range(n)],m)
def ringblank(half,base,radius,d0,d1,m,arched=False):
    # A true opening cut through the stone tympanum or the clock pavilion wall.
    a0=atan2(base,half)
    aa=sorted({round(a%tau,9) for a in [tau*i/80 for i in range(80)]+[a0,pi-a0,-a0,pi+a0]})
    def at(a,v):return (cos(a)*v,sin(a)*v)
    def dist(a):
        if arched and sin(a)>=0:return half
        return min(half/max(1e-7,abs(cos(a))),base/max(1e-7,abs(sin(a))))
    stone_ring([at(a,radius) for a in aa],[at(a,dist(a)) for a in aa],d0,d1,m)
def coronet():
    # Relative to the centre of the pierced flower. Its heel enters the stone parapet.
    ringblank(1.614,3.474,.911,-.311,.173,marble,True)
    for width,dep,th,m in ((1.601,.161,.141,cream),(1.505,.187,.119,stone),
                           (1.409,.215,.059,lite),(1.284,.168,.072,limestone),(1.231,.171,.044,cream)):
        p=oval(0,0,width,width,60,0,pi)
        roll(p,dep,th,m,.112 if th>.1 else .067,'s')
    for j in (-1,1):
        half=[(1.43,-.45),(1.66,-.477),(1.794,-.651),(1.843,-.863)]
        half+=route([(1.843,-.863),(1.756,-1.612),(1.914,-1.928),(2.627,-2.039),
                     (2.907,-2.095),(3.142,-2.317),(3.452,-2.443),
                     (3.876,-2.616),(4.053,-2.785),(3.988,-3.459)],8)[1:]
        half+=[(1.413,-3.46)]
        plate(move(half,sx=j,sz=1),-.021,.486,stone)
        ctrl=[(1.773,-.635),(1.626,-1.534),(1.874,-2.08),(2.513,-2.164),
              (3.127,-2.271),(3.012,-2.458),(3.443,-2.538),
              (3.968,-2.638),(4.073,-3.009),(3.731,-3.191)]
        for dx,d,th,m in [(0,.227,.15,lite),(-.117,.216,.081,marble),(-.234,.208,.055,cream)]:
            roll([(j*(x+dx),z) for x,z in route(ctrl,8)],d,th,m,.107,'s')
        scroll(j*3.489,.252,-2.967,.404,.384,.145,lite,j,.56,1.24,27)
        scroll(j*1.904,.241,-.711,.281,.298,.117,stone,j,pi*1.18,1.21,23)
        block(j*1.321,.241,-1.907,.404,.328,2.764,marble)
        block(j*1.321,.405,-1.907,.282,.051,2.273,limestone)
        border(j*1.321,.443,-1.907,.234,2.215,.048,lite,.024)
        for off in (-1,1):
            x=j*1.321+off*.151
            block(x,.435,-1.895,.052,.073,2.349,lite)
        cornice(j*1.321,.177,-3.415,.423,[(0,.114,.307),(.078,.108,.307),(.129,.031,.291),
               (.193,.021,.261),(.224,.084,.293),(.295,.092,.301),(.346,0,.265)],lite)
        cornice(j*1.321,.178,-.776,.434,[(0,0,.227),(.059,.071,.268),(.118,.092,.309),
               (.162,.036,.294),(.216,.039,.266),(.258,.09,.324),(.357,.117,.348),(.39,.091,.339)],stone)
        roll([(j*1.319,-.422),(j*1.319,.05)],.246,.312,stone,.151,'b')
        # Antithetic foliate consoles springing along the outer arch.
        for i in range(7):
            a=.037+.197*i
            x=j*1.686*cos(a);z=1.686*sin(a)
            scroll(x,.128,z,.145,.143,.065,lite,j,1.677+a,1.18,14)
            leaf(x,.093,z,-j*.227*sin(a),.253*cos(a),.088,.078,stone,-j*.044,True)
        scroll(j*.243,.178,1.819,.215,.184,.086,stone,j,2.231,1.256)
        leaf(0,.218,1.612,j*.301,.31,.122,.131,lite,.076*j,True,True)
    orb(0,-.083,2.072,.116,.129,.122,stone,14,8)
    lathe(0,-.084,1.865,[(0,.099),(.086,.148),(.111,.128),(.139,.097)],lite,18)
    # The crest under the luminous circle is cut around a palmette and pendant fruit.
    stem=[(0,-3.382),(.866,-3.382),(.938,-3.272),(.936,-1.059),(.818,-.897),
          (.597,-1.054),(.312,-1.159),(0,-1.201)]
    p=mirrorhalf(stem)
    plate(p,.168,.163,limestone)
    contour(p,.232,.087,lite,.066,'s')
    for j in (-1,1):
        for i,sg in enumerate((-1,1)):
            z=(-2.789 if i==0 else -1.559)
            scroll(j*.64,.269,z,.245,.345*sg,.084,lite,j,.126,1.182,22)
            leaf(j*.694,.293,z,-j*.232,.339*sg,.116,.115,stone,-j*.126,True,True)
        points=[(.041,-1.568),(.142,-1.237),(.461,-1.244),(.56,-1.578),
         (.681,-1.996),(.362,-1.917),(.387,-2.301),(.408,-2.691),(.529,-2.996),(.811,-3.083)]
        roll(move(route(points),sx=j,sz=1),.279,.083,lite,.112,'s')
        for i in range(3):
            leaf(j*.049,.316,-2.336+.204*i,j*(.259-.014*i),.241,.101,.124,stone,.08*j,True,True)
            leaf(j*.014,.307,-2.546-.068*i,j*(.233+.048*i),-.288,.09,.123,cream,-j*.071,True)
    blossom(0,.347,-2.21,.228,lite,8,stone,True)
    bunch(0,.309,-2.521,.046,1.124,6,lite)
    # Intertwining S-stems around the central relief, terminating in a recumbent palmette.
    for j in (-1,1):
        p=[(.338,-1.348),(.158,-1.76),(.36,-2.109),(.27,-2.341),
           (.132,-2.691),(.32,-2.876),(.567,-3.091)]
        roll(move(route(p,9),sx=j,sz=1),.282,.044,cream,.082,'r')
        for i in range(6):
            zi=-1.364-i*.299
            sx=j*(.658+.087*sin(2.531*i))
            leaf(sx,.276,zi,j*.101,-.168,.073,.089,lite,j*.025,True,True)
            leaf(sx,.276,zi-.071,-j*.108,-.131,.058,.063,stone,-j*.027,True)
        for i in range(3):
            leaf(.022*j,.277,-3.126+i*.055,j*(.383-.043*i),.196+.04*i,.069,.106,lite,.069*j,True,True)
        scroll(j*.341,.307,-1.821,.153,.102,.052,lite,j,pi*1.528,1.237,17)
        roll(move(bez((.559,-1.519),(.887,-1.222),(.763,-2.146),(.643,-2.356),14),sx=j,sz=1),.256,.056,stone,.069,'b')
    palmette(0,.283,-3.297,.294,.381,stone,7)
    blossom(0,.279,-3.137,.092,cream,6,stone)
    blossom(0,.282,-1.521,.122,lite,6,stone)
def column_vase():
    lathe(0,0,0,[(0,.181),(.075,.18),(.109,.114),(.213,.101),(.257,.151),(.277,.158),(.314,.143),(.432,.174),(.488,.162),
           (.541,.117),(.587,.09),(.609,.129),(.666,.136)],stone,28,1,.072)
    orb(0,0,.731,.093,.092,.121,cream,14,8)
    for j in (-1,1):
        scroll(j*.161,.012,.46,.132,.119,.062,marble,j,1.759,1.341)
        leaf(j*.091,.025,.289,j*.121,.224,.052,.078,lite,.028*j,True)
def cub():
    # Small court guardian as seen at the feet of the two grape columns on plate XIV.
    # Dimensions relative to a dressed stone pedestal. Front towards local -Y.
    def ball(x,d,z,rx,rd,rz,m=stone,n=14,b=9,tilt=0,turn=0):orb(x,-d,z,rx,rd,rz,m,n,b,tilt,turn)
    def pipe(path,r,m=stone,n=8):line([(x,-d,z) for x,d,z in path],r,m,n)
    splay_foot(0,0,0,[(.001,1.023,.879),(.087,1.012,.871),(.142,.932,.816),(.159,.854,.736),(.207,.792,.693),
      (.27,.752,.625),(.349,.744,.632),(.419,.912,.765),(.443,.954,.806),(.526,.956,.81),(.559,.916,.797)],stone)
    for k in range(4):
        frame(0,0,0,k*pi*.5)
        wid=.725 if k%2==0 else .588
        d=.323 if k%2==0 else .381
        border(0,d,.316,wid,.123,.024,lite,.031)
        for j in range(8):
            x=((j+.5)/8-.5)*wid*.95
            leaf(x,d+.053,.416,0,.084,.035,.038,cream,.009)
    frame()
    ball(0,-.017,.862,.243,.296,.325,stone,18,12)
    ball(0,.122,1.043,.238,.199,.247,stone,18,12)
    for j in (-1,1):
        ball(j*.173,-.143,.768,.152,.227,.216,marble,16,9,-.182*j)
        ball(j*.203,.002,.617,.118,.186,.071,stone)
        pipe([(j*.142,.124,1.067),(j*.137,.176,.932),(j*.157,.194,.814),(j*.169,.226,.646)],
               [.119,.106,.071,.079],stone,12)
        ball(j*.17,.253,.629,.104,.127,.076,lite)
        for i in range(-1,2):ball(j*.165+i*.052,.342,.611,.041,.051,.047,stone,9,6)
    pipe([(.103,-.268,.714),(.301,-.281,.766),(.365,-.224,.969),(.355,-.145,1.063),(.279,-.138,1.107)],
         [.052,.057,.059,.073,.102],marble,11)
    for k in range(10):
        t=tau*k/10
        x=.202*sin(t);d=.096+.205*cos(t)
        ball(x,d,1.081+.069*cos(t),.056,.046,.073,cream,9,5)
    ball(0,.141,1.308,.297,.247,.273,stone,20,14)
    for i in range(14):
        a=tau*i/14
        x=.276*sin(a);z=1.344+.273*cos(a)
        ball(x,.133,z,.104,.171,.097,marble,12,8,a)
        scroll(x,.288,z,.082,.076,.031,lite,1,a,1.176,12)
        ball(x,.013,z-.06,.095,.079,.097,marble,10,7)
    for j in (-1,1):
        ball(j*.211,.115,1.525,.088,.092,.104,stone,14,9,j*.46)
        ball(j*.194,.193,1.503,.052,.039,.064,deep)
        ball(j*.113,.352,1.413,.084,.061,.057,limestone,16,8,-.152*j)
        ball(j*.114,.399,1.409,.051,.039,.047,cream)
        ball(j*.111,.432,1.404,.02,.015,.023,deep,10,6)
        pipe([(j*.036,.403,1.408),(j*.086,.416,1.46),(j*.169,.369,1.473),(j*.219,.327,1.457)],
             [.013,.031,.033,.016],lite)
        ball(j*.087,.391,1.321,.103,.078,.068,stone,15,9)
        for k in range(3):
            pipe([(j*.126,.397,1.336-.025*k),(j*.183,.368,1.354-.037*k),(j*.232,.315,1.398-.048*k)],.011,lite,6)
        scroll(j*.18,.325,1.289,.061,.058,.019,cream,j,1.118)
    ball(0,.405,1.365,.073,.068,.047,limestone,16,9)
    ball(0,.331,1.231,.154,.081,.067,deep,16,8)
    ball(0,.319,1.184,.149,.101,.056,lite,14,9)
    for j in (-1,1):ball(j*.099,.408,1.264,.022,.019,.043,lite,8,5)
    for j in range(-2,3):leaf(j*.031,.342,1.209,j*.032,-.116,.041,.071,lite,0,True)
    for j in (-1,1):
        for k in range(3):leaf(j*.062,.364,1.459,j*.11*(1-.2*k),.119+.027*k,.038,.027,stone,j*.009,True)
def facade():
    F=(0,CENTRE,0)
    for i,j in enumerate((-1,1)):
        prefix=('西','东')[i]
        group('Y07　远瀛观 · 中券巨柱与花式承托')
        at('abacus',prefix+' · 托柱层檐',abacus,F,SHAFT_AXIS*j)
        at('column',prefix+' · 汉白玉圆柱',colshaft,F,SHAFT_AXIS*j,.811)
        group('Y08　远瀛观 · 通柱葡萄与叶脉')
        at('grapes',prefix+' · 螺旋葡萄番花',carved_shaft,F,SHAFT_AXIS*j,.811)
        group('Y09　远瀛观 · 圆罩百锦窗与石花冠')
        at('urn',prefix+' · 柱上宝瓶',column_vase,F,SHAFT_AXIS*j,1.205,7.029)
        group('Y10　远瀛观 · 门前石狮')
        place('guardian',prefix+' · 迎阶蹲狮',cub,SHAFT_AXIS*j,CENTRE-2.722,.012,j*.187)
    group('Y09　远瀛观 · 圆罩百锦窗与石花冠')
    at('frontispiece','正中 · 弧顶卷叶花墙',coronet,F,0,.023,CROWN_Z)
    at('clock','正中 · 钟刻百锦窗',partial(oculus,CROWN_R,True),F,0,.201,CROWN_Z)
