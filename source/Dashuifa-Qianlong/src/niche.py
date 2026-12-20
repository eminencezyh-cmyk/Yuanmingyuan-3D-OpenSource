"""Seven bowls of the Great Fountain, the lion mascaron, the marble screen and flights.
The section is constructed in elevation: u=east, v=north. See the local registration table.
"""
from craft import *
import random
RIDGE=4.50
# The axial check is recomputed from the throne and the research plan in docs/02-layout.md.
# Rebuild the arch above its springing plane while retaining the landing and stair heights.
ARCH=.745
def reduced(z):return 3.45+(z-3.45)*ARCH
MOUTH=(0,23.012,reduced(7.263))
BOWLS=[(23.024-i*.213,(reduced(7.263)-.377)*(1-i/6)+2.249*i/6,.537+.072*i) for i in range(7)]
def arch_blocks():
    # The masonry between the two bent flights bears both the panels and the landing above.
    bay()
    g.group('A01　高台前缘 · 砖石心墙')
    P=lr([(0,23.70),(3.9,23.44),(5.9,23.07),(7.38,22.72),(7.38,29.96)])
    prism(P,-.35,3.02,g.brick)
    prism([(x,y+.079)for x,y in P],3.02,3.105,stone)
    cube(0,27.32,3.72,14.7,4.72,1.54,limestone)
    cube(0,27.31,4.445,14.7,4.68,.102,stone)
    # On the rear the deck face is ashlar and a narrow aisle leads to each stair.
    for end in (-1,1):
        for j in range(3):
            cube(end*7.319,29.05,3.321+j*.435,.16,1.1,.414,stone)
    flush('水龛背后 · 转角平台承重石',.022)
    g.group('A02　水龛 · 中券及抱鼓边框')
    # Recessed niche with round top and narrow return faces.
    h=lr([(0,9.75),(.88,9.612),(1.806,9.18),(2.43,8.48),(2.46,4.22),(2.26,3.03)])
    frieze(h,24.995,.96,limestone)
    frieze(lr([(0,8.86),(.65,8.76),(.80,8.53),(.835,7.82),(1.05,7.39),(1.322,7.12),(1.322,3.40)]),24.385,.31,g.wetstone)
    for side in (-1,1):
        pp=spline([(1.141,3.44),(1.141,6.97),(.832,7.35),(.643,7.81),(.615,8.5),(.265,8.658),(0.,8.66)],6,tight=.217)
        for dx,th,depth,ma in ((.06,.151,24.227,deep),(.145,.108,24.113,lite),(.238,.095,24.054,limestone),(.311,.082,24.02,lite)):
            rail([(side*(x+dx*(1 if x>.63 else x/.63)),z+dx*.797*(1 if z>8.45 else 0)) for x,z in pp],depth,th/2,ma)
        # Chamfered bearing pier and reveal.
        c=side*1.928
        pad(c,24.165,3.43,1.396,1.63,4.541,stone,.18)
        cube(c,23.292,5.78,1.114,.139,4.498,deep)
        cube(c,23.20,5.941,.966,.087,4.008,cream)
        for dx in (-.467,.467):
            cube(c+dx,23.118,5.812,.067,.102,4.247,lite)
        for z,w,d,t,m in ((3.371,1.69,1.948,.18,limestone),(3.536,1.591,1.97,.112,lite),(3.684,1.48,1.86,.07,stone),(7.757,1.42,1.76,.168,stone),(7.916,1.528,1.81,.18,lite)):
            pad(c,24.035,z,w,d,t,m,.149)
        neck=spline([(1.325,3.621),(1.325,5.709),(1.302,6.423),(1.221,6.797),(.974,7.177),(.826,7.667),(.811,8.162),(.766,8.392),(.625,8.529),(.378,8.598),(0,8.605)],6,tight=.372)
        ps=[(side*x,z)for x,z in neck]+[(0,9.012),(side*2.474,8.892),(side*2.474,3.612)]
        frieze(ps,23.836,1.039,stone)
        drops(c,23.145,6.874,.783)
        for dz in [0,.46]:
            rosette(c,23.155,7.13+dz,.267 if not dz else .193,lite,7)
        for k in [-1,1]:
            feather([(c,6.75),(c+.183*k,7.084),(c+.374*k,7.309),(c+.321*k,7.57)],23.11,.096)
        cube(c,23.092,4.677,.025,.031,1.73,deep)
        cube(side*2.718,24.37,5.777,.392,1.21,4.298,stone)
        for h in (3.523,6.76,7.835):
            cube(side*2.729,24.195,h,.604,1.631,.112,limestone)
    # Continuous underside of the ogee. Curved shoulders face the visitor, straight inner
    # legs turn back into the jambs. Traces of this return are visible in view K.
    inner_return=lr(neck[::-1])
    flush('拱券 · 收肩石龛与双重线脚',.011)
    for da,h,y,dep,m in ((.079,.152,23.281,.288,limestone),(.195,.102,23.211,.261,deep),(.297,.077,23.216,.269,stone)):
        pp=offset(inner_return,-da)
        edge(pp,y,dep,h,m)
        rail(pp,y-dep*.51,.026 if da<.24 else .019,lite,10)
    # Bed a complete rounded reveal in the return rather than letting the sculpted
    # border hang clear of the back of the jamb.
    for side in (-1,1):
        pad(side*1.487,23.235,3.626,.505,.421,.137,limestone,.051)
        pad(side*1.487,23.204,3.747,.456,.373,.081,lite,.048)
        p=spline([(.49,8.997),(.804,8.966),(1.034,8.795),(1.32,8.512),(1.428,8.246)],7)
        for j,(x,z)in enumerate(p[1::5]):
            orb(side*x,23.094,z,.053,.124,.069,cream,16,8)
        q=spline([(.371,8.974),(.695,8.99),(.922,8.843),(1.078,8.576),(1.267,8.433),(1.439,8.454),(1.474,8.556),(1.353,8.578)],6)
        rail([(side*x,z)for x,z in q],23.112,.059,stone,12)
    flush('龛口 · 收肩回边和三道券线')
    # Continuous arch and the two curled terminals.
    half=spline([(0,9.97),(.784,9.827),(1.454,9.55),(1.981,9.119),(2.269,8.654),(2.265,8.254),(2.088,8.017),(1.795,8.1),(1.823,8.295)],7,tight=.389)
    rim=lr(half)
    inner=lr(spline([(0,9.49),(.932,9.256),(1.553,8.788),(1.90,8.004)],7))
    frieze(lr(spline([(0,10.48),(1.232,10.198),(2.279,9.566),(2.783,8.783),(2.734,8.114),(2.401,7.682),(1.848,7.757)],7))+inner[::-1],23.877,1.57,stone)
    for phi,d,y,m in ((1,.287,22.987,lite),(.91,.108,22.867,deep),(1.084,.099,22.814,stone)):
        rail([(x*phi,y0+(phi-1)*1.04) for x,y0 in rim],y,d,m,12)
    for pitch,z,y0,m in ((.135,.13,23.195,limestone),(.061,-.02,23.155,lite),(.041,-.132,23.098,deep)):
        rail([(u,k+z) for u,k in inner],y0,pitch,m,10)
    for side in (-1,1):
        rosette(side*2.006,22.757,8.187,.274,cream,8)
        bead=spline([(.262,9.40),(.962,9.139),(1.518,8.784),(1.645,8.32)],5)
        for u,z in bead[::2]:orb(side*u,23.132,z,.066,.094,.091,cream,8,5)
    flush('如意拱眉 · 双涡卷和小珠带')
def crest():
    bay();g.group('A03　水龛 · 蚌冠与卷草')
    # The cap stone falls down the keystone like the bow in the plate.
    outline=spline([(0,9.35),(.319,9.475),(.404,9.98),(1.122,10.19),(1.37,10.853),(1.019,11.534),(.881,11.779),(.08,12.012)],5)
    frieze(outline+flip(outline)[0:-1],23.765,1.483,stone)
    for side in (-1,1):
        rail([(side*x,z)for x,z in outline],22.94,.079,lite,8)
        rail([(side*x*.882,z+.012)for x,z in outline],22.903,.044,deep)
        # Climbing leaves over the arch rib.
        q=spline([(.765,11.57),(1.482,11.096),(1.526,10.49),(2.292,9.752),(2.86,8.842),(3.076,8.297)],5)
        rail([(side*x,z)for x,z in q],23.588,.148,stone)
        for j in range(11):
            u,z=q[2*j+2];u*=side
            k=.368+.098*sin(1.9*j)
            line([(u,23.595,z-.044),(u+side*.025,23.524,z-.093),(u+side*.104,23.416,z-.083)],[.042,.052,.054],stone,9)
            feather([(u,z-.192),(u+side*.22,z+.043),(u+side*.381,z+k*.94)],23.43,.142,lite)
            if j%2==1:rosette(u,23.315,z+.053,.224,cream,7)
    import conch
    conch.acanthus()
    flush('拱心石 · 卷涡与倒垂花叶')
    conch.upper()
    flush('上层花冠 · 双瓣蚌叶与垂珠')
def arabesques():
    bay();g.group('A04　弧墙 · 牵牛花与悬带')
    # Tapered foundations. Front surface is a shallow arc like the surviving wall.
    for side in (-1,1):
        u=side*5.93
        ab=side*7.417
        for j in range(12):
            y=lambda t:23.868-.0143*t*t
            a=7.43*j/12;b=7.43*(j+1)/12
            prism([(side*a,y(a)),(side*b,y(b)),(side*b,24.98),(side*a,24.98)],-.02,3.492,stone if j%3 else cream)
        for x,t,yy,w,h,z in ((0,0,23.69,7.46,.204,.353),(0,0,23.65,7.49,.088,.51),(0,0,23.69,7.46,.135,3.428)):
            pp=[(side*i*w/20,yy-.0143*(i*w/20)**2)for i in range(21)]
            prism(pp+[(x,y+.35) for x,y in pp[::-1]],z,z+h,limestone)
        # Behind this wash of stone sit deep U-shaped stepped folds.
        for c,span,ht,yy in ((3.924,1.841,1.14,23.183),(7.097,1.244,1.053,22.698)):
            u=side*c
            pp=spline([(-1,3.47),(-.977,2.87),(-.779,2.013),(-.475,1.738),(0,1.498),(.515,1.721),(.802,2.163),(.953,2.92),(1,3.508)],5)
            P=[(u+x*span*side,z) for x,z in pp]
            Q=offset(P,-side*.252)+offset(P,side*.252)[::-1]
            frieze(Q,yy+.34,1.13,limestone)
            relief(P,yy,.497,.722,stone,cream)
            for k in (-1,1):
                scroll(u+k*.763,yy-.368,1.929,.483,.398,.128,k,pi*.605*k)
            rosette(u,yy-.552,1.905,.476,cream,8,deep)
            shell(u,yy-.299,1.66,2.33,1.033,stone,9,up=-1)
            if c<5:
                plate=[(-1,2.572),(-.66,2.827),(-.527,3.52),(.527,3.52),(.66,2.827),(1,2.572)]
                frieze([(u+x,z)for x,z in plate],yy+.14,.756,stone)
                for k in (-1,1):scroll(u+.74*k,yy-.293,3.05,.379,.345,.086,k,pi*.42*k)
                drops(u,yy-.267,3.293,.351)
                for z,w,h,m in ((3.39,1.55,.15,deep),(3.53,1.88,.117,lite)):
                    cube(u,yy+.21,z,w,1.139,h,m)
                vase(u,yy+.079,3.576,1.241)
                for j in range(4):
                    cone(u,yy+.079,5.595+.41*j,.92-.091*j,lite)
        # The relief dies away into the outer curved stair.
        rosette(side*5.957,22.824,2.191,.352,lite,5)
        drops(side*5.957,22.922,1.918,.46)
        for k in (-1,1):
            scroll(side*5.958+k*.218,22.832,2.487,.367,.428,.083,k,.818*k)
        flush(('西' if side<0 else '东')+'弧墙 · 浮雕扇瓣与对卷')
def finials():
    for side in (-1,1):
        g.group('A05　两翼方柱 · 垂花与瓶形尖顶')
        u=side*5.958
        bay(u,23.399,0,-side*.172)
        for dz,ww,dep,h,m in [(3.333,2.409,2.431,.17,limestone),(3.503,2.592,2.521,.175,stone),(3.674,2.282,2.211,.109,lite),
                   (3.783,1.975,1.989,3.221,stone),(7.004,2.073,2.075,.18,limestone),(7.185,2.135,2.106,.245,lite),(7.431,2.285,2.251,.24,limestone),
                   (7.669,2.695,2.437,.213,stone),(7.879,2.749,2.524,.127,lite),(8.005,2.32,2.188,.183,deep),(8.189,2.158,2.081,.39,stone),
                   (8.578,1.932,1.962,.22,lite),(8.8,1.809,1.778,.092,cream)]:
            pad(0,0,dz-.006,ww,dep,h+.012,m,t=ww*.111)
        for a in range(4):
            bay(u,23.399,0,a*pi/2-side*.172)
            cube(0,-.999,5.384,1.062,.059,2.992,deep)
            cube(0,-1.043,5.409,.964,.049,2.943,cream)
            cube(0,-1.076,5.412,.704,.021,2.663,limestone)
            for k in (-1,1):
                cube(k*.699,-1.012,5.424,.092,.099,3.257,lite)
                scroll(k*.688,-1.097,7.359,.236,.316,.082,k,-.432*k)
                line([(k*.162,-1.061,7.062),(k*.209,-1.126,7.217),(k*.108,-1.144,7.398)],[.046,.047,.044],stone,10)
                feather([(k*.156,6.997),(k*.227,7.227),(k*.096,7.465),(k*.154,7.658)],-1.151,.103)
            drops(0,-1.14,6.893,.935)
            rosette(0,-1.051,8.391,.21,stone,7,deep)
        bay(u,23.399,0,-side*.172)
        lathe(0,0,8.888,[(0,.691),(.111,.678),(.287,.58),(.534,.504),(.793,.421),(1.01,.286),(1.386,.204),(1.714,.227),(1.795,.322),(1.896,.387)],stone,24,1,.033)
        for a in range(4):
            bay(u,23.399,0,a*pi/2-side*.172)
            for s in (-1,1):
                p=spline([(s*.095,9.042),(s*.466,9.01),(s*.617,9.345),(s*.506,9.819),(s*.29,10.223),(s*.212,10.568)],5)
                rail(p,-.203,.091,cream)
                scroll(s*.175,-.535,9.317,.23,.253,.052,s,-1.012*s)
        cone(0,0,10.69,1.121,stone)
        flush(('东'if side>0 else '西')+'翼 · 立方壁柱及松果尖顶',.006)
    bay()
def lion():
    g.group('A06　中券狮面与出水铜喉')
    x,y,z=MOUTH
    bay(x,y,z)
    import mascaron
    start=len(g.pts)
    mascaron.sculpt()
    mascaron.clear_pan(start,z)
    flush('石狮 · 螺鬃与环喉')
    bay()
def cascade():
    g.group('A07　七级承水盘 · 水帘下石作')
    bay()
    for i,(v,z,r) in enumerate(BOWLS):
        cube(0,(v+24.771)/2,z-.203,r*1.32,24.771-v,.33,wetstone)
        lathe(0,v,z,[(t*r,W*r) for t,W in ((-.64,.146),(-.558,.174),(-.505,.152),(-.45,.326),(-.398,.419),(-.331,.626),(-.204,.866),(-.119,.955),(-.07,.998),(0,1.),(.025,.956),(.017,.931),(-.073,.887),(-.127,.677),(-.235,.377),(-.24,.059))],wetstone,68,.803,.024)
        for j in range(14):
            a=pi*(j+.5)/14
            orb(r*.86*cos(a),v-.805*r*.86*sin(a),z-.188*r,.091*r,.169*r,.232*r,stone,9,5,-.297,-a)
        loop(0,v,z-.069*r,r,r*.8,.022,stone)
        flush('第%d盘 · 翻瓣石唇与后托'%(i+1))
    # One intermediate trough and a broad lower fan, open to the main pool.
    for j,(v,z,r,k) in enumerate([(20.98,1.619,1.99,.775),(19.779,.924,2.257,.815)]):
        q=[(-r,v+1.283),(r,v+1.283)]+[(r*cos(pi*i/48),v-r*k*sin(pi*i/48))for i in range(49)]
        prism(q,-.536,z-.127,limestone)
        for R,d,zz,ma in [(r,.097,z-.183,deep),(r+.049,.092,z-.043,lite)]:
            line([(R*cos(t),v-R*k*sin(t),zz) for t in [i*pi/68 for i in range(69)]],d,ma,8)
        for i in range(21):
            a=(i+.5)*pi/21
            orb(.986*r*cos(a),v-.988*k*r*sin(a),z-.295,.144,.114,.209,stone,9,6,-.2,-a)
        flush('第%d接水槽 · 弧壁与下泄堰'%(j+1))
def stair(t,side=1):
    # The tracing from sheet eight gives a tighter inner radius and a widened lower landing.
    p=(1-t)**3;q=3*(1-t)**2*t;r=3*(1-t)*t*t;s=t**3
    return ((side*(7.3*p+11.44*q+15.996*r+18.471*s),25.829*p+24.69*q+22.676*r+19.757*s),
            (side*(7.3*p+12.29*q+17.372*r+20.32*s),28.06*p+26.992*q+24.373*r+21.27*s))
def stairrails():
    bay();g.group('A08　抱厦外 · 盘旋双阶')
    for side in (-1,1):
        for j in range(26):
            a,b=stair(j/26,side);aa,bb=stair((j+1)/26,side)
            h=RIDGE*(26-j)/26
            prism([a,b,bb,aa],-.325,h-.144,limestone)
            prism([a,b,bb,aa],h-.144,h-.047,stone)
            u1=(j+1.074)/26
            ae,be=stair(u1,side)
            prism([a,b,be,ae],h-.047,h,lite)
        flush(('东'if side>0 else'西')+'转梯 · 二十六级软踏跺',.007)
        # Ramped balustrades on both sides. Forward one carries the familiar rising S profile.
        for hnd in (0,1):
            def at(j,h=0,du=0):
                u,v=stair(j,side)[hnd]
                return(u,v+du,(1-j)*RIDGE+h)
            for i in range(49):
                t0=i/49;t1=(i+1)/49
                if not hnd:
                    a=at(t0,.998);b=at(t1,.998)
                    l=at(t0,-.39);r=at(t1,-.39)
                    pp=[(a[0],a[2]),(b[0],b[2]),(r[0],r[2]),(l[0],l[2])]
                    skin([[(u,v+d,z)for d in (-.438,.089)for u,v,z in [p]][:2]+[(p[0],p[1]+.089,k[2]),(p[0],p[1]-.438,k[2])] for p,k in [(a,l),(b,r)]],stone,True,True,False,side>0)
                    prism([(a[0],a[1]-.438),(b[0],b[1]-.438),(b[0],b[1]+.089),(a[0],a[1]+.089)],-.515,min(l[2],r[2])+.183,limestone)
                else:
                    u,v,z=at((i+.5)/49,.148,.055);baluster(u,v,z,1.12)
            if hnd:
                # Continuous stone bed closes the gap from risers to the outer rail.
                def course(i,z1,z2,d1,d2):
                    u,v,h=at(i/98)
                    return [(u,v+d1,z1 if z1 is not None else -.46),(u,v+d2,z1 if z1 is not None else -.46),
                            (u,v+d2,h+z2),(u,v+d1,h+z2)]
                skin([course(i,None,.071,-.037,.215)for i in range(99)],limestone,True,True,False,side<0)
                # A continuous arris follows the balustrade base. Small offsets avoid coplanar faces.
                skin([[(u,v+d,h+z) for d,z in ((-.063,-.073),(.226,-.073),(.247,.037),(.219,.089),(-.041,.089),(-.057,.071))]
                      for u,v,h in [at(i/98) for i in range(99)]],stone,True,True,False,side<0)
                for t in (0,.333,.666,1.):
                    u,v,z=at(t,0,.048)
                    pad(u,v,z-.087,.433,.437,1.162,stone)
                    pad(u,v,z+1.047,.53,.53,.103,cream)
                    vase(u,v,z+1.15,.43)
                for height,d,ma in ((.155,.151,stone),(.954,.104,stone),(1.092,.097,lite)):
                    line([at(i/48,height,.028)for i in range(49)],d,ma,8)
            else:
                for h,w,m in [(-.09,.145,limestone),(.072,.093,lite),(.904,.173,stone),(1.061,.122,lite)]:
                    line([at(i/48,h,-.466)for i in range(49)],w,m,10)
                for k in range(37):
                    t=(k+.518)/37
                    line([at(t-.008,.149,-.462),at(t,.483,-.492),at(t+.011,.756,-.459)],[.078,.096,.062],cream,7)
                # The scrolled terminal brackets do not float off the guard.
                for t,r in ((.029,.545),(.961,.43)):
                    u,v,z=at(t,.555,-.649)
                    scroll(u,v,z,r,r*.807,r*.16,side,0,stone)
                    rosette(u,v-.093,z,r*.338,lite)
            flush(('东'if side>0 else'西')+('梯 · 后栏杆与望柱' if hnd else '梯 · 前扶壁与圆卷'))
    bay()
def top_terrace():
    bay();g.group('A09　远瀛观高台 · 步道及望柱')
    boundaries=[(-19.0,29.5),(19,29.5),(19,58.37),(-19,58.37)]
    prism(boundaries,-.39,4.338,g.brick)
    for z,w,h,ma in [(.212,38.45,.42,slate),(.487,38.19,.131,limestone),(3.81,38.16,.18,grey),(4.014,38.256,.228,stone),(4.225,38.42,.18,limestone)]:
        cube(0,43.935,z,w,28.914+w-38,h,ma)
    # Faced ashlar on all sides except the continuous opening for the central projection.
    for j in range(8):
        for k in range(-12,13):
            u=(k+(.24 if j%2 else -.24))*1.495
            z=.755+j*.396
            cube(u,58.39,z,1.489,.128,.389,limestone if (j+2*k)%5 else stone)
            if abs(k)>=6:cube(u,29.469,z,1.489,.123,.389,limestone)
        for s in (-1,1):
            for k in range(19):
                cube(s*19.,30.26+k*1.517,.755+j*.396,.112,1.51,.389,stone if (j+3*k)%5==1 else limestone)
    for side in (-1,1):
        # The cheek returns follow the actual descent behind the rear balustrade.
        lo=0.;hi=1.
        for _ in range(32):
            t=(lo+hi)*.5
            if abs(stair(t,side)[1][0])<19.:lo=t
            else:hi=t
        def section(t,dz0,dz1,side=side):
            u,v=stair(t,side)[1];v+=.189
            front=min(1.96,(1-t)*RIDGE-.041)
            # Interpolate the back of the return into the main plinth below its face.
            a,b=(-.413,-.413) if dz0 is None else (front+dz0,1.96+dz0)
            return [(u,v,a),(u,29.522,b),(u,29.522,1.96+dz1),(u,v,front+dz1)]
        skin([section(lo*i/98,None,-.066)for i in range(99)],g.brick,True,True,False,side<0)
        skin([section(lo*i/98,-.069,-.025)for i in range(99)],grey,True,True,False,side<0)
        for k in range(14):
            rows=[section(lo*(k+.006+.988*i/7)/14,-.033,0.)for i in range(8)]
            skin(rows,limestone if k%5 else stone,True,True,False,side<0)
        # Raised court remains above the two sunken returns. Bring flooring to the first riser.
        cube(side*7.34,28.799,2.20,.477,1.611,4.411,limestone)
    flush('大台基 · 收分条石及底脚',.009)
    rng=random.Random(1953)
    # Relief joints are negative seams. Flush paving does not occupy door openings.
    cube(0,43.935,4.363,38.03,28.94,.189,grey)
    for i in range(38):
        for j in range(24):
            x=i-18.5;v=29.5+(j+.5)*28.87/24
            if abs(x)<13 and v>34.5 and v<53 and not (abs(x)<7.1 and v<39.9):continue
            cube(x,v,4.462,.994,28.87/24-.006,.076,rng.choice(g.paves[1:6]))
    for i in range(14):
        for j in range(5):
            cube((i-6.5)*1.05,25.+.9*(j+.5),4.464,1.044,.893,.072,rng.choice(g.paves[1:5]))
    flush('纵横石铺 · 露台与正门前方',.004)
    for side in (-1,1):
        railing((side*7.88,29.679),(side*18.79,29.679),4.5,4)
        railing((side*18.79,30.207),(side*18.79,58.073),4.5,10)
        flush(('东'if side>0 else'西')+'露台 · 瓶栏与立柱')
    for s in (-1,1):railing((s*2.081,58.05),(s*18.293,58.05),4.50,6)
    flush('北面凭栏 · 依地样留中梯口')
    # Rear fruit urns above the low curved front. The lateral arcs leave two clear walkways.
    for s in (-1,1):
        railing((s*7.167,25.037),(s*3.067,25.037),4.50,2)
    flush('台前 · 侧段护栏')
    release()
def adjust(g):
    # Apply this once to the carved pieces in world space, never to the foundation or rear stair.
    import numpy as np
    for name,c in g.cols.items():
        if name[:3] not in ['A02','A03','A05','A10']:continue
        for o in c.objects:
            if name[:3]=='A10' and '券顶' not in o.name:continue
            me=o.data;v=np.empty(len(me.vertices)*3,'f')
            me.vertices.foreach_get('co',v);X=v.reshape(-1,3)
            X[:,2]=3.45+(X[:,2]-3.45)*ARCH
            if name[:3]!='A05':X[:,1]*=.893
            me.vertices.foreach_set('co',v);me.update()
def build(g):
    import backing
    top_terrace();arch_blocks();crest();arabesques();finials();lion();cascade();stairrails();backing.build(g);adjust(g);release()
