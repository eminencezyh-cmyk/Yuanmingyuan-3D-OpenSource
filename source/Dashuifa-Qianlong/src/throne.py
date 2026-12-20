"""Observer's dais, five surviving stone inserts, paired cranes, park gates and flanking spires.
These parts are drawn from the north. U here increases westwards, V southwards.
"""
from craft import *
import random
S=.924
silk=g.material('12a　金黄缎 · 鹤衔帷幕','D9A73B',.676,.03,0)
cord=g.material('12b　缨穗 · 香色','B47623',.548,.083,0)
velvet=g.material('12c　宝座 · 朱色软屉','8F3C2E',.753,.015,0)
plume=g.material('12d　鹤羽 · 绿锈铜','427468',.391,.79,4)
def south(u=0,v=0,z=0,a=0):g.frame(v,-u,z,-pi/2+a)
def steps():
    south();g.group('S01　观水法 · 六重转折月台')
    # The central bustled projection is carried through the nosings as a true stepped contour.
    for i in range(6):
        f=i/5
        x=5.226-2.204*f;y=17.317+1.979*f
        half=spline([(0,y),(.409*x,y+.037),(.577*x,y+.224),(.658*x,y+.645),(.824*x,y+1.061),(.96*x,y+1.834),(x,21.875)],4,tight=.346)
        pp=lr(half);t=(i+1)*S/6
        prism(pp+[(x,23.915),(-x,23.915)],-.092,t-.056,stone)
        ledge=offset(pp,.063)
        prism(ledge+[(x,23.931),(-x,23.931)],t-.061,t,lite)
        line([(u,v,t-.105)for u,v in pp],.017,deep,6)
    core=[(-6.568,23.257),(-5.342,21.816),(5.342,21.816),(6.568,23.257),(6.102,25.29),(4.28,26.882),(-4.28,26.882),(-6.102,25.29)]
    prism(core,-.11,S-.028,limestone);prism(core,S-.04,S-.012,stone)
    for s in (-1,1):
        pad(6.594*s,25.784,-.084,2.931,2.812,S,limestone)
        pad(6.594*s,25.784,S-.169,3.021,2.912,.141,lite)
        pad(5.587*s,21.834,-.103,1.103,1.114,.283,grey)
        pad(5.587*s,21.834,.177,.921,.926,.675,stone)
        pad(5.587*s,21.834,.83,1.157,1.162,.118,lite)
        vase(5.587*s,21.834,.945,1.028,stone,'fern')
    flush('前抱转阶与后扇形铺地',.011)
    for s in (-1,1):
        # Ligature between step cheek and screen.
        pts=[(s*3.085,21.838),(s*4.241,22.50),(s*5.358,23.13),(s*5.66,23.52)]
        for k,(a,b) in enumerate(zip(pts,pts[1:])):
            angle=atan2(b[1]-a[1],b[0]-a[0])
            south((a[0]+b[0])/2,(a[1]+b[1])/2,0,angle)
            w=dist(a,b)
            for z,h,t,m in ((1.022,.185,.388,stone),(1.38,.54,.263,limestone),(1.695,.092,.348,deep),(1.777,.08,.396,lite)):cube(0,0,z,w,t,h,m)
            for side in (-1,1):
                for x in [-.243*w,.243*w]:
                    rosette(x,.151*side,1.377,.228,stone,7,cream)
            south()
            x,v=a;pad(x,v,.899,.468,.468,.996,lite)
            pad(x,v,1.829,.548,.548,.108,stone)
            cone(x,v,1.936,.528,lite)
    flush('左右栏板 · 联珠与花托')
def trophies(i,w):
    # Abstract low relief in the original rectangular compartments: ceremonial standards,
    # wrapped ribbons, drums, overlapping flowers and the textile field.
    y=-.415;z=2.117
    for s in (-1,1):
        x=.31*w*s
        line([(-x,y,z+.282),(0,y-.008,z+.986),(x,y,z+1.74)],[.034,.023,.028],stone,7)
        orb(x,y-.021,z+1.754,.055,.047,.059,lite,7,5)
        pp=[(s*.015,1.914),(s*.177,2.036),(s*.27,1.942),(s*.2,1.861),(0.,1.923)]
        rail([(u*w,z+t) for u,t in spline(pp,3)],y-.045,.028,stone,7)
        rail([(u*w,z+t) for u,t in spline([(0,1.938),(.119*s,1.775),(.074*s,1.678),(.261*s,1.519)],4)],y-.049,.021,lite,7)
        t=.177 if not i else .282
        p=[(0,z+.724),(s*w*t,z+.318),(s*w*.33,z+.391)]
        rail(spline(p,4),y-.043,.027,stone,6)
    if i==0:
        # The tall central canopy, with radiating cords and a palmette below the band.
        for k in range(-4,5):
            line([(k*.028,y-.05,z+1.673),(k*.052,y-.087,z+1.373),(k*.079,y-.071,z+1.102)],[.013,.018,.029],lite,7)
        for h,r in ((1.647,.189),(1.494,.244),(1.105,.386)):
            rail(spline([(-r,z+h),(0,z+h-.04),(r,z+h)],5),y-.101,.032,lite,7)
        shell(0,y-.032,z+.632,.726,.378,stone,9)
        rosette(0,y-.081,z+.664,.167,lite,9)
    else:
        for k in range(2):
            side=1 if (i+k)%2 else -1
            x=side*.103
            z0=z+.743+.525*k
            orb(x,y-.061,z0,.156,.082,.144,lite,12,6)
            arc(x,y-.125,z0,.159,.153,.018,stone,n=16)
            if abs(i)==1:
                for j in range(-2,3):
                    line([(x-.091,y-.104,z0+j*.04),(x+.084,y-.104,z0+.047+j*.04)],.009,deep,5)
            else:rosette(x,y-.124,z0,.098,stone,6)
        for s in (-1,1):
            feather([(0,z+.78),(s*.112,z+.542),(s*.185,z+.533)],y-.056,.046,stone)
    rosette(0,y-.102,z+.3,.085,stone,6)
def screen():
    g.group('S02　观水法 · 五芯围屏与雕西番花')
    # Four outer relief panels have an internal field of 0.83 by 2.20. The centre is wider.
    stations=[(-5.066,24.675),(-3.54,25.863),(-1.31,26.123),(1.31,26.123),(3.54,25.863),(5.066,24.675)]
    for j,(A,B) in enumerate(zip(stations,stations[1:])):
        m=(A[0]+B[0])/2;n=(A[1]+B[1])/2
        south(m,n,0,atan2(B[1]-A[1],B[0]-A[0]))
        w=dist(A,B)+.159
        for h,t,d,k,ma in ((.84,.162,1.094,.11,limestone),(1.0,.131,1.,.131,cream),(1.131,.521,.871,0,stone),(1.641,.138,.97,.04,deep),
                  (1.761,.154,1.037,.075,stone),(1.913,2.958,.623,0,limestone),(4.867,.098,.782,.078,lite),(4.957,.126,.92,.094,stone),
                  (5.079,.132,1.012,.108,deep),(5.207,.171,1.132,.148,stone),(5.364,.1,1.19,.16,cream)):
            cube(0,0,h+t/2,w+k,d,t,ma)
        field=1.14 if j==2 else .83
        cube(0,-.05,3.217,field,.63,2.2,stone)
        cube(0,-.375,3.217,field-.079,.038,2.113,limestone)
        for d,th,ma in ((.097,.046,deep),(.038,.039,lite),(-.046,.019,stone)):
            F=[(s*(field+d)*.5,3.217+t*(2.2+d)*.5)for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
            rail(F,-.408,th,ma,7,True)
        trophies(j-2,field)
        for s in (-1,1):
            scroll(s*.151,-.403,4.498,.194,.102,.036,s,.345*s)
            rail(spline([(s*.584,4.292),(s*.536,4.452),(s*.215,4.514),(0,4.712)],4),-.368,.054,lite)
            drops(s*(field*.5+.167),-.386,4.287,.233)
        rosette(0,-.405,4.605,.108,cream,7)
        for i in range(8):
            x=(i-3.5)*w/8
            orb(x,-.494,5.133,.053,.066,.099,lite,9,6)
        pad(0,0,5.454,w,.662,.123,limestone)
        P=spline([(-w/2,5.588),(-.271*w,5.632),(0,5.823),(.271*w,5.632),(w/2,5.588)],6)
        rail(P,-.215,.078,stone)
        for sign in (-1,1):
            scroll(sign*w*.278,-.218,5.66,.182,.128,.051,sign,0,cream)
            feather([(sign*.04,5.752),(sign*.231,5.688),(sign*.438,5.609)],-.196,.069)
        rosette(0,-.245,5.749,.135,cream)
        # Back also finished; returns can be inspected from above and from the eastern gate.
        cube(0,.346,3.302,w*.746,.087,2.417,stone)
        cube(0,.402,3.302,w*.668,.041,2.236,deep)
        cube(0,.435,3.302,w*.614,.041,2.131,limestone)
        flush('第%d芯 · 节带、仪仗与织纹'%(j+1),.004,center=(n,-m,0))
    for j,(u,v) in enumerate(stations):
        south(u,v,0,-.091*u)
        for h,w,d,t,m in ((.854,.928,1.106,.19,stone),(1.04,.76,.91,.601,stone),(1.64,.839,1.031,.348,cream),
              (1.968,.522,.912,2.678,stone),(4.638,.61,.931,.201,lite),(4.826,.695,1.031,.155,limestone),(4.963,.801,1.174,.131,stone),
              (5.094,.728,1.327,.26,cream),(5.337,.858,1.403,.148,lite)):
            pad(0,0,h,w,d,t,m,.094)
        for s in (-1,1):cube(.186*s,-.467,3.273,.035,.041,2.43,deep)
        drops(0,-.488,4.619,.321)
        shell(0,-.478,2.086,.409,.355)
        vase(0,0,5.47,.505)
        flush('节柱 %02d · 方座松果'%(j+1),.005,center=(v,-u,0))
    south()
    for s in (-1,1):
        x=s*6.64;v=25.66
        pad(x,v,.901,1.398,1.332,.149,stone)
        pad(x,v,1.04,1.059,1.041,.31,limestone)
        pad(x,v,1.32,1.26,1.221,.134,lite)
        def poly(r,z):return [(x+a*r,v+b*r,z)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        skin([poly(.45,1.45),poly(.126,3.752)],stone,True,True,False)
        for j in (-1,1):rod((x+j*.428,v-.453,1.489),(x+j*.092,v-.116,3.698),.03,lite)
        rosette(x,v-.255,2.874,.151,lite,9)
        orb(x,v,3.875,.179,.179,.181,lite)
    flush('屏外双塔 · 方锥与圆珠',.007)
def seat():
    south(0,22.228,S);g.group('S03　御座 · 宝相花与金黄软屉')
    for z,w,d,t,m in [(.023,2.47,1.413,.126,g.timber),(.15,2.248,1.275,.317,g.redwood),(.456,2.421,1.396,.075,gold),(.531,2.289,1.39,.129,g.wood),(.658,1.711,.99,.09,velvet)]:
        pad(0,0,z,w,d,t,m,.232)
    for s in (-1,1):
        for j in (-1,1):
            orb(.987*s,.545*j,.212,.17,.149,.19,gold)
            scroll(.954*s,.559*j,.318,.178,.246,.068,s,.815*s,gold)
        for u in (.32,.66,.84):rosette(u*s,-.671,.313,.10,gold,7,g.wood)
        cube(1.023*s,-.01,.847,.172,.871,.379,g.redwood)
        line([(s*.984,.481,1.027),(s*1.019,.126,1.141),(s*.996,-.219,1.161),(s*.953,-.507,1.114)],[.06,.07,.068,.096],gold,10)
        scroll(s*.996,-.525,.925,.145,.182,.049,s,.709*s,gold)
        orb(.957*s,-.509,1.109,.109,.131,.102,gold,13,7)
        for t in (-1,1):orb(.953*s+t*.039,-.616,1.146,.021,.016,.023,g.eye,7,4)
    frieze(lr(spline([(0,2.29),(.338,2.143),(.669,1.82),(.761,1.747),(.995,1.545),(1.083,.983),(1.11,.423)],5)),.566,.173,g.redwood)
    for s in (-1,1):
        pp=spline([(s*1.12,.633),(s*.976,1.459),(s*.654,1.726),(s*.47,2.032),(s*.229,2.149),(0,2.277)],5)
        rail(pp,.413,.072,gold,10)
        for k in range(4):
            scroll(s*(.645-k*.111),.377,.994+k*.248,.216,.176,.038,s,.7*k*s,gold)
        feather([(s*1.012,1.274),(s*1.07,1.776),(s*1.187,1.943)],.544,.131,gold,g.bronzelight)
    for j in range(10):
        a=j*tau/10
        orb(.251*sin(a),.367,1.406+.251*cos(a),.076,.069,.183,gold,9,6,a)
    orb(0,.322,1.41,.185,.13,.185,g.bronzelight,16,8)
    flush('御座 · 硬木髹漆、包金扶手与软屉',.005,center=(22.228,0,S))
def cranes():
    g.group('S04　仙鹤衔帷 · 双鹤、檐杆与流苏')
    for s in (-1,1):
        south(s*1.469,22.287,S)
        lathe(0,0,0,[(0,.296),(.084,.343),(.157,.277),(.26,.191),(.308,.223)],gold,18,1,.066)
        from carved_ornaments import crane
        crane(g,s,plume)
        flush(('东'if s<0 else'西')+'侧仙鹤 · 羽翎、长喙与束花脚',center=(22.287,-1.469*s,S))
    south(0,22.287,S)
    rod((-1.036,-.059,2.666),(1.036,-.059,2.666),.034,gold,12)
    for s in (-1,1):
        orb(s*.903,-.07,2.667,.058,.053,.058,gold)
        vase(s*.914,-.064,2.702,.131,gold)
    # A gathered valance following the scroll. It occupies the space above the head position.
    rows=[]
    for k in range(5):
        p=[]
        for j in range(129):
            f=j/128;u=(f-.5)*1.801
            p.append((u,-.061-.051*cos(tau*f*8),2.677-(.296+.073*sin(pi*f*8)**2)*k/4))
        rows.append(p)
    skin(rows,silk,False,False,True,True)
    line(rows[-1],.016,cord,7)
    for j in range(9):
        x=(j-4)*.211
        orb(x,-.125,2.316,.031,.024,.042,gold)
        line([(x,-.126,2.283),(x,-.126,2.232),(x,-.126,2.107)],[.013,.017,.045],cord,8)
    flush('双鹤衔杆 · 黄缎垂幔与结穗',center=(22.287,0,S))
def gate(s):
    side='西' if s>0 else '东'
    g.group('S05　西门 · 叠券及蹬道'if s>0 else'S06　东门 · 叠券及蹬道')
    angle=-s*atan2(.63,.78)
    south(15.092*s,22.22,0,angle)
    for j in range(8):
        v=-4.593+j*.483
        h=.1545*(j+1)
        cube(0,v+.236,(h-.077)*.5,3.403,.485,h-.077,limestone)
        cube(0,v+.217,h-.041,3.48,.527,.082,lite)
    for dx in (-1,1):
        P=[(dx*1.739,-4.591,.153),(dx*1.739,-.627,1.345)]
        line(P,.129,stone,8)
        cube(dx*1.902,-.291,.633,.497,1.121,1.272,limestone)
    cube(0,.163,.603,5.136,1.719,1.26,limestone)
    cube(0,.119,1.235,5.268,1.756,.064,lite)
    # Only the front risers are supported by the engraving. The rear connects to the lateral walk.
    cube(0,1.449,.614,3.564,.895,1.229,limestone)
    cube(0,1.449,1.222,3.624,.901,.068,stone)
    flush(side+'门前八级与暗接横路的石台',.006)
    south(15.092*s,22.22,1.266,angle)
    for sg in (-1,1):
        x=sg*1.85
        for h,w,d,t,ma in [(0,1.348,1.665,.15,limestone),(.15,1.226,1.609,.112,lite),(.261,1.117,1.496,.374,stone),
                           (.633,1.262,1.579,.111,deep),(.743,1.118,1.388,.125,lite),(.866,.986,1.283,2.394,limestone),
                           (3.259,1.108,1.346,.117,lite),(3.376,1.255,1.545,.203,stone),(3.578,1.373,1.661,.126,lite)]:
            pad(x,0,h,w,d,t,ma,.094)
        for e in (-1,1):
            y=e*.688
            cube(x,y,2.018,.606,.124,2.17,stone)
            for z in (1.413,2.708):
                pp=[(x+du,z+dz)for du,dz in [(0,-.229),(-.143,-.152),(-.143,.149),(0,.22),(.143,.149),(.143,-.152)]]
                frieze(pp,e*.766,.056,deep);rail(pp,e*.829,.031,lite,7,True)
                frieze([(x+(u-x)*.711,z+(v-z)*.769)for u,v in pp],e*.801,.062,limestone)
            for h in (1.095,1.778,2.347,3.014):rosette(x,y*1.191,h,.172,cream,7)
            for k in (-1,1):
                for j in range(8):orb(x+.355*k,y,1.092+j*.274,.069,.065,.076,lite,6,4)
            drops(x,y*1.238,2.18,.21,cream)
    ln=lr(spline([(0,5.557),(.515,5.636),(1.041,5.449),(1.697,5.024),(2.113,4.83),(2.697,4.696)],6))
    inner=lr(spline([(0,4.749),(.347,4.653),(.673,4.697),(1.074,4.526),(1.232,4.263),(1.246,3.959),(1.006,3.687)],5))
    frieze(ln+[(2.411,3.581),(1.017,3.58)]+inner[::-1]+[(-1.017,3.58),(-2.411,3.581)],0,1.052,stone)
    for e in (-1,1):
        for z,y,w,m in ((-.023,.661,.109,lite),(.116,.627,.093,stone),(.218,.669,.053,deep),(.261,.699,.065,lite)):
            rail([(u,v+z)for u,v in ln],e*y,w,m,9)
        for j,(x,z) in enumerate(ln[::2]):
            orb(x,e*.603,z-.156,.081,.066,.13,cream,8,5)
            orb(x,e*.677,z-.18,.025,.021,.029,deep,7,4)
        for v,scale,w in ((0,1,.076),(.115,1.062,.063),(.204,1.121,.042)):
            rail([(x*scale,z+v*.937)for x,z in inner],e*.546,w,lite)
        for sg in (-1,1):
            shell(sg*1.846,e*.622,3.811,.713,.547,stone,9)
            for k in (-1,1):
                scroll(sg*1.863+.116*k,e*.676,3.942,.157,.121,.059,k,0,lite)
                feather([(sg*1.814,4.364),(sg*1.838+k*.12,4.466),(sg*1.825+k*.31,4.512)],e*.555,.074,lite)
            scroll(sg*.503,e*.497,6.059,.422,.241,.076,sg,-.337*sg,stone)
        shell(0,e*.667,4.832,.773,.591)
        rosette(0,e*.634,5.789,.274,lite)
        scroll(.013,e*.473,6.146,.336,.315,.071,1,0,lite)
    for sg in (-1,1):
        line([(sg*.216,0,5.932),(sg*.642,0,5.979),(sg*.967,0,5.878),(sg*1.428,0,5.54),(sg*1.836,0,5.132)],[.121,.179,.163,.098,.038],stone,11)
    flush(side+'门 · 双面三叶券与缨络檐口',center=(22.22,-s*15.092,1.266))
def build(g):
    steps();screen();seat();cranes()
    for s in (-1,1):gate(s)
    release()
