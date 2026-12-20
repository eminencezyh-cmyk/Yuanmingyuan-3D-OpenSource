"""The paired planter rows of plate XV. Each body has a hollow square mouth,
a sunken soil bed, four faces of low relief and four turned corner volutes.
The copperplate does not identify the species or precisely measure the profile.
"""
from craft import *
from pot_layout import SOUTH,NORTH,HEIGHT
import random,bpy
def ring(z,w,c):
    p=w-c
    return [(-p,-w,z),(p,-w,z),(w,-p,z),(w,p,z),(p,w,z),(-p,w,z),(-w,p,z),(-w,-p,z)]
def terrace(rows,m):
    skin([ring(h,w,r)for h,w,r in rows],m,True,True,False)
def basin():
    # A sequence of offset profiles instead of an unbroken cuboid.
    terrace([(-.024,.448,.043),(-.012,.46,.045),(.046,.46,.045),(.07,.442,.043),(.072,.419,.043)],stone)
    terrace([(.068,.416,.04),(.086,.42,.041),(.094,.419,.041),(.116,.39,.039),(.122,.355,.043)],lite)
    terrace([(.121,.355,.043),(.16,.33,.044),(.216,.298,.046),(.259,.271,.046),(.292,.277,.05)],limestone)
    terrace([(.258,.295,.041),(.275,.322,.049),(.309,.322,.049),(.326,.302,.054)],stone)
    terrace([(.308,.305,.054),(.332,.338,.052),(.377,.357,.061),(.397,.36,.061),
             (.608,.356,.061),(.669,.344,.058),(.681,.361,.051)],deep)
    terrace([(.665,.341,.063),(.689,.391,.059),(.714,.391,.059),(.725,.369,.062)],lite)
    terrace([(.721,.365,.052),(.765,.364,.051),(.793,.383,.053)],limestone)
    # Wall folds back below the rim. The upper cap is the dark bed, not a stone lid.
    rows=[(.782,.377,.049),(.814,.399,.052),(.838,.439,.046),(.879,.472,.044),
          (.881,.486,.045),(.918,.486,.046),(.93,.472,.045),(.93,.407,.044),
          (.906,.396,.039),(.849,.354,.043),(.795,.333,.043)]
    skin([ring(h,w,r)for h,w,r in rows],stone,True,False,False)
    line(ring(.899,.487,.046)+[ring(.899,.487,.046)[0]],.009,lite,7)
    from ponds import earth
    terrace([(.785,.333,.048),(.848,.355,.048),(.874,.364,.042),(.886,.359,.045)],earth)
    # Four raised cartouches. Face centre has a small opened palmette.
    for j in range(4):
        g.frame(0,0,0,j*pi/2)
        for side in (-1,1):
            path=[(.011,.408),(.106,.342),(.229,.344),(.316,.436),(.316,.544),(.259,.615),(.195,.613),(.163,.573),(.195,.533),(.216,.549)]
            p=spline([(x*side,z)for x,z in path],4)
            d=[.025+.018*sin(pi*i/(len(p)-1))for i in range(len(p))]
            q=[(x,-.369-.012*sin(z*11.),z)for x,z in p]
            line(q,d,stone,8)
            line([(x,y-r*.91,z)for (x,y,z),r in zip(q,d)],[r*.204 for r in d],lite,5)
            for k in range(2):
                l=.023*k
                path=[(.063,.407),(.123,.386),(.191,.407+l),(.208-l,.458+l),(.17-l,.479+l),(.144-l,.475+l)]
                feather([(x*side,z) for x,z in path],-.375-.01*k,.023-.005*k,lite,stone)
        shell(0,-.372,.42,.227,.223,lite,7,1.158)
        oval(0,-.406,.413,.048,stone)
        # Projecting scroll handles at 45 degrees carry the relief around the corner.
        g.frame(0,0,0,j*pi/2+pi/4)
        knots=[(.392,.283),(.451,.328),(.538,.374),(.584,.445),(.59,.529),(.563,.594),(.511,.608),(.48,.582),(.486,.55),(.513,.538),(.528,.553)]
        p=spline(knots,4)
        r=[.018+.032*(1-i/(len(p)-1))**.723 for i in range(len(p))]
        line([(0,-d,z) for d,z in p],r,lite,9)
        for k in (-1,1):
            line([(k*.871*w,-d-.143*w,z)for (d,z),w in zip(p,r)],[w*.276 for w in r],limestone,5)
        orb(0,-.53,.554,.032,.025,.026,cream,9,6)
    release()
def swordleaves(seed):
    # Three successive whorls of recurved strap-shaped leaves with raised ribs, narrowed
    # sheaths and sub-millimetre folded tips. Recess the roots below the soil.
    R=random.Random(1760+seed*5791);u=R.uniform
    for j,count in enumerate((15,12,9,5)):
        phase=u(-pi,pi)
        for k in range(count):
            a=tau*(k+u(-.153,.167))/count+phase
            x=V((cos(a),sin(a),0));y=V((-sin(a),cos(a),0));z=V((0,0,1))
            bias=u(-.24,.24)
            reach=u(.418,.615)*(1.-.237*j)
            foot=u(.029,.166)*(1-.247*j)
            rise=u(.374,.528)+.083*j
            gravity=u(.284,.448)*(1-.306*j)
            breadth=u(.021,.043)*(1-.104*j);twist=u(-.96,.81)
            rings=[];mid=[];wr=[]
            for i in range(13):
                t=i/12
                o=x*(foot+reach*t**1.633)+y*(bias*reach*t*t)+z*(.858+rise*(1.57*t-.57*t*t)-gravity*t**3.34)
                ab=twist*t+.185*sin(t*pi*1.44+phase)
                n=(y*cos(ab)+x*sin(ab)).normalized()
                h=(x*(-cos(ab))+y*sin(ab)+z*(.671+gravity*4*t)).normalized()
                w=breadth*(.008+.453*(1-t)**1.03+.664*max(0.,sin(pi*t))**.637)
                rr=[o+n*(w*b)+h*(w*r)for b,r in ((-1,.26),(-.56,.026),(-.12,-.112),(0,-.18),(.12,-.092),(.56,.032),(1,.262))]
                rings.append(rr);mid.append(rr[3]);wr.append(.047*w)
            col=R.choice((1,2,2,3,3,4)) if j<3 else R.choice((3,4,4,5))
            skin(rings,g.leaves[col],False,False,True)
            if k%3!=2:line(mid,wr,g.leaves[min(5,col+1)],4)
    from ponds import earth
    for k in range(23):
        x=u(-.319,.319);y=u(-.319,.319);r=u(.006,.027)
        orb(x,y,.883,r,r*.73,r*.613,earth if k%4 else grey,6,3)
def template(title):
    release();assert not g.pts
    basin();o=flush(title)
    o['参考']='乾隆西洋楼铜版画第十五图 · 方口、外卷耳、如意卷叶束腰和出阶底足'
    return o
def edge_polish(o):
    b=o.modifiers.new('石质棱线','BEVEL');b.width=.0048;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.67;b.harden_normals=True
    o['参考']='乾隆西洋楼铜版画第十五图 · 方口、外卷耳、如意卷叶束腰和出阶底足'
def north():
    # Keep the bowls, plants and rock pads in the fountain set when it is exported.
    g.group('P04　北岸 · 卷叶方盆与细长叶丛')
    body=template('卷耳盆 · 北岸样件')
    foliage=[]
    for j in range(5):
        swordleaves(j+1);foliage.append(flush('北岸叶丛 · 样株'))
    from arbor import place
    for side in (-1,1):
        for j,(x,v)in enumerate(NORTH):
            label=('东'if side>0 else'西')+'岸 %02d'%(j+1)
            p=local(side*x,v,1.422);a=pi/2-side*(.19+.077*j)
            o=place(body,p,a,(.89,)*3,label+' · 卷耳方盆')
            edge_polish(o)
            t=place(foliage[(j*side+1)%5],p,a+(.013*j-.02),(.887,.887,.89),label+' · 反卷细叶')
            t.parent=o;t.matrix_parent_inverse=o.matrix_basis.inverted()
    for proto in [body]+foliage:bpy.data.objects.remove(proto,do_unlink=True)
    release()
def south(specimen,plant):
    import clipping as C
    from arbor import place
    g.group('G16　南岸 · 台剪盆柏与雕花方座')
    body=template('卷耳盆 · 南岸样件')
    # These are a distinct pruning pattern, independent of the two colossal parterre trees.
    trees=[specimen('盆柏',C.juniper,k+58,True,31) for k in range(4)]
    for s in (-1,1):
        tag='东'if s>0 else'西'
        for j,(x,v,a) in enumerate(SOUTH,1):
            title=tag+'列 %02d'%j
            o=place(body,local(x*s,v,-.001),pi/2+a*s,(1.,)*3,title+' · 如意卷耳方盆')
            edge_polish(o)
            o['行列']='南岸近池 · '+title
            o['树形']='两轮分层的浅冠和尖卵形顶冠'
            ob=plant(trees[(j*s+1)%4],s*x,v,HEIGHT-.013,.97+.022*cos(j*1.3),.955+.024*sin(j*2.32),title+' · 三层台剪柏',.00363)
            ob.parent=o;ob.matrix_parent_inverse=o.matrix_basis.inverted()
    for ob in [body]+trees:bpy.data.objects.remove(ob,do_unlink=True)
    release()
