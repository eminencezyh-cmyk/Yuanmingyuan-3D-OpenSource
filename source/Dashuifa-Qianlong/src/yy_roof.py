"""Hipped roofs, overlapping scales, lanterns and glazed ridge ornaments."""
from yy_detail import *
from yy_relief import oculus, ringblank
# The chromatic pair is allocated once in the project's main material list.
BLUE=tile
AZURE=tile2
def glaze(deepblue,glint):
    global BLUE,AZURE
    BLUE=deepblue;AZURE=glint

def hip(width,depth,height,cut,kind='main',lift=.228):
    a=width/2;b=depth/2
    assert 0.<cut<=a and b>.5
    fish=kind=='fish'
    small=kind=='lantern'
    skirt=kind in ('base','fish')
    scale=.64 if small else (.73 if kind=='base' else 1.)
    def point(x,y):
        u=min(1.,max(0.,min((b-abs(y))/(cut if skirt else b),(a-abs(x))/cut)))
        z=height*(u*.608+.392*u**1.74)+lift*(abs(x)/a)**5*(abs(y)/b)**3
        return x,y,z
    def face(sg,side):
        h=b if side else a
        run=cut if side or skirt else b
        reduce=b if side and not skirt else cut
        rev=(sg>0 and not side) or (sg<0 and side)
        def at(s,t):
            if not side:return point(s,sg*(b-run*t))
            return point(sg*(a-cut*t),s)
        def off(q,s=0,d=0,z=0):
            x,y,v=q
            if not side:return x+s,y+sg*d,v+z
            return x+sg*d,y+s,v+z
        def row(t,n):
            k=h-t*reduce
            return [at(k*(2*i/n-1),t) for i in range(n+1)]
        def bound(s):return max(.001,min(.99995,(h-abs(s))/reduce))
        # Structural roof, copper lining and counter-eave. The two adjacent hips share a height function.
        n=max(18,round(h*7))
        nrow=11
        mat=umber if fish else roof
        rows=[row(min(j/nrow,.999946 if side else 1.),n) for j in range(nrow+1)]
        skin(rows,mat,False,False,True,rev)
        bottom=rows[0]
        for d0,z0,d1,z1,m in ((-.273,-.193,-.01,-.116,timber),(-.01,-.116,.011,-.063,BLUE),(.011,-.063,0,0,AZURE)):
            def extend(q,d,z):
                return off(q,0,d,z+(-q[2] if d==-.273 else 0))
            skin([[extend(q,d0,z0) for q in bottom],[extend(q,d1,z1) for q in bottom]],m,False,False,True,rev)
        line([off(q,0,.014,-.089) for q in bottom],.017,celadon if fish else AZURE,6)
        if fish:
            # Overlapping semicircular golden scales. The pointed skirts are individually laid.
            base_pitch=.348
            nsteps=8
            for i in range(nsteps):
                t=i/nsteps
                wide=h-t*reduce
                units=math.ceil(2*wide/base_pitch)
                pitch=2*wide/units
                for j in range(units+(i%2)):
                    s=-wide+(j+.5-.5*(i%2))*pitch
                    # Dovetail the first and last scales into the raised hip cover.
                    if abs(s)>wide-.027:continue
                    stages=[]
                    for q in (0,.246,.8,1.):
                        verts=[]
                        for k in range(9):
                            r=k/4-1
                            v=.71*sqrt(max(0.,1-r*r))
                            t0=(i+.054-.586*v)/nsteps
                            t1=min(.99991,(i+1.064)/nsteps)
                            T=t0+(t1-t0)*q
                            u=s+pitch*.507*r
                            tpc=max(0.,min(T,bound(u)))
                            pt=at(u,tpc)
                            if T<0:pt=off(pt,0,-T*run,T*height*.55)
                            dz=.078*(1-q)+.013+.017*(1-r*r)-(.012 if q==0 else 0)
                            verts.append(off(pt,0,0,dz))
                        stages.append(verts)
                    skin(stages,eavegold,False,False,True,rev)
                    skin([[off(p,0,0,-.048)for p in stages[0]],stages[0]],umber,False,False,True,rev)
            return
        # The overlap between successive barrel-tile lengths is modelled in the section.
        n=max(10,round(2*h/(.202 if small else .237)))
        pitch=2*h/n
        for i in range(n):
            s=-h+(i+.5)*pitch
            tmax=bound(s)
            count=max(2,round(tmax*run/.414))
            ring=[]
            material=BLUE if (i*13+i//7+int(sg)+int(side))%5 in (0,1,2) else AZURE
            for j in range(count):
                for t,dz in ((max(0,(j-.044)/count)*tmax,.012),((j+1)/count*tmax,-.009)):
                    base=at(s,t)
                    ring.append([off(base,pitch*.337*sin(k*pi/6-pi/2),.021 if t==0 else 0,
                         -.009+(.086+dz)*sin(pi*k/6)*(.778 if small else 1.)) for k in range(7)])
            skin(ring,material,False,False,True,rev)
            p=at(s,0)
            r=.08*(.765 if small else 1.)
            rings=[[off(p,r*fw*cos(tau*k/12),d,.015+r*fw*sin(tau*k/12)) for k in range(12)] for d,fw in ((.006,1),(.061,1),(.078,.83))]
            skin(rings,AZURE,True,True,True,rev)
            orb(*off(p,0,.081,.016),r*.378,r*.378,r*.358,BLUE,8,4)
            if i+1<n:
                q=at(s+pitch*.5,0)
                vv=[(-.418,-.048),(-.348,-.36),(0,-.558),(.348,-.36),(.418,-.048),(.166,.094),(-.166,.094)]
                skin([[off(q,pitch*v*c,d,pitch*z*c) for v,z in vv] for d,c in ((-.021,1.),(.052,.95))],BLUE,True,True,False,rev)
                if i%3==0:orb(*off(q,0,.051,-.059),.019,.021,.022,AZURE,6,4)
        if kind=='main' and not side:
            # Wave-and-cloud crests along the eaves, alternating with the half-round pan tiles.
            m=8
            for l in range(m):
                x=(l+.5)*2*h/m-h
                w=2*h/m
                def elevate(s,z):return off(at(s,0),0,.059,z)
                path=[elevate(x+w*(i/16-.5),.069+.219*sin(pi*i/16)**3) for i in range(17)]
                line(path,.043,AZURE,7)
                for j in (-1,1):
                    p=elevate(x+j*w*.168,.112)
                    orb(*p,.122,.077,.105,BLUE,10,6,j*.535)
                orb(*elevate(x,.141),.087,.094,.15,eavegold,11,6)
    for j in (-1,1):
        face(j,False);face(j,True)
    # A glazed crest and continuous coloured bands on each diagonal rib.
    w=2*(a-cut)+.153*scale
    if w>.216 and not skirt:
        block(0,0,height+.075*scale,w,.241*scale,.16*scale,BLUE)
        block(0,0,height+.157*scale,w+.04,.281*scale,.049*scale,eavegold)
        rod((-w*.5,0,height+.208*scale),(w*.5,0,height+.208*scale),.067*scale,AZURE,10)
    def tip(s,j,t):
        x=s*(a-cut*t)
        y=j*(b-(cut if skirt else b)*t)
        z=point(x,y)[2]
        if t<0:z=lift+height*t*.41
        return x,y,z
    for s in (-1,1):
        for j in (-1,1):
            path=[tip(s,j,i/36) for i in range(37)]
            for dz,r,ma in [(.057,.122,BLUE),(.14,.081,eavegold),(.204,.052,AZURE)]:
                line([(x,y,z+dz*scale) for x,y,z in path],r*scale,ma,9)
            length=math.hypot(cut,cut if skirt else b)
            # A flattened S-scroll follows the rise of the ridge. Its long edges are fired-glaze rolls.
            if kind in ('main','lantern'):
                n=max(2,round(length/.548))
                for i in range(n):
                    tt=(i+.5)/n
                    p=[];v=[]
                    for k in range(18):
                        u=k/17;arg=(u*1.171-.065)*tau
                        r=(1.-u*.893)*.478
                        x,y,z=tip(s,j,tt-r*cos(arg)/n)
                        z=z+.237*scale+.113*scale*(1.02+sin(arg)*r*2)
                        p.append((x,y,z))
                        v.append(scale*(.053-.03*u))
                    line(p,v,AZURE,7)
                    t=tt-.147/n
                    x,y,z=tip(s,j,t)
                    orb(x,y,z+.265*scale,.052*scale,.064*scale,.127*scale,BLUE,8,5)
            # Upturned terminal with a scroll, leaf and pointed spur.
            if kind!='base':
                x,y,z=path[0]
                frame(x,y,z,atan2(j*(cut if skirt else b),s*cut))
                scroll(.129*scale,0,.209*scale,.177*scale,.194*scale,.093*scale,AZURE,1,pi*1.325,1.147,19)
                leaf(-.221*scale,.02,.119*scale,.466*scale,.227*scale,.083*scale,.104*scale,BLUE,-.065*scale,True,True)
                orb(.189*scale,-.006,.336*scale,.077*scale,.085*scale,.084*scale,eavegold,12,6)
                frame()

def drum(w,d,h,sw=1.):
    # Stone plates receive the eave loads. A real solid core keeps the sky out of the attic.
    def course(z0,z1,extra,m):
        cube(0,0,.5*(z0+z1),w+extra*sw,d+extra*sw,z1-z0,m)
    course(0,h,0,marble)
    for z0,z1,k,m in [(.009,.066,.12,stone),(.068,.114,.174,limestone),(.118,.205,.254,cream)]:
        course(h-z1*sw,h-z0*sw,k,m)
    course(h-.248*sw,h-.203*sw,.096,deep)
    course(h-.318*sw,h-.256*sw,.075,stone)
    for x,y,a,width in ((0,-d/2,0,w),(0,d/2,pi,w),(w/2,0,pi/2,d),(-w/2,0,-pi/2,d)):
        frame(x,y,0,a)
        n=max(1,round(width/1.581))
        for j in range(n+1):
            p=(j/n-.5)*(width-.194*sw)
            block(p,.05,h-.204*sw,.138*sw,.19*sw,.384*sw,stone)
        frame()
def crowning():
    # Tall, turned flower finial on a steeply profiled pedestal set along the short centre ridge.
    splay_foot(0,0,0,[(0,2.471,1.172),(.081,2.524,1.242),(.113,2.459,1.159),(.19,2.393,1.154),
       (.247,2.431,1.205),(.291,2.252,1.073),(.349,2.135,1.039),(.45,1.868,.956),(.56,1.827,.86),
       (.617,1.905,.934),(.707,1.976,.988),(.751,1.801,.922),(.884,1.728,.857),(.929,1.882,.935),
       (.986,2.107,1.065),(1.032,2.083,1.031),(1.076,1.822,.92)],BLUE)
    for z,w,d,h,m in ((.12,2.512,1.182,.042,eavegold),(.701,2.024,1.01,.046,AZURE),(.964,2.103,1.058,.042,eavegold)):
        cube(0,0,z,w,d,h,m)
    for j in (0,1):
        frame(0,0,0,j*pi)
        for i in range(11):
            x=(i-5)*.176
            leaf(x,.499,.542,x*.142,-.203,.076,.088,AZURE,.018,False)
        for i in range(7):
            blossom((i-3)*.216,.434,.838,.084,AZURE,6,eavegold)
        for sign in (-1,1):
            scroll(sign*.902,.38,.742,.168,.144,.082,AZURE,sign,1.337,1.109)
            scroll(sign*.954,.374,1.135,.19,.146,.093,AZURE,sign,.709,1.114)
        frame()
    lathe(0,0,1.024,[(0,.917),(.056,.941),(.132,.857),(.183,.726),(.221,.67),(.316,.69),(.349,.657),
                      (.422,.598),(.479,.479),(.559,.422),(.617,.427),(.661,.494),(.709,.573),(.797,.66),
                      (.968,.688),(1.132,.66),(1.263,.574),(1.347,.628),(1.442,.642)],AZURE,48,.652,.019)
    lathe(0,0,2.428,[(0,.646),(.062,.666),(.132,.634),(.15,.533)],BLUE,48,.684)
    lathe(0,0,2.522,[(0,.677),(.036,.673),(.066,.601)],eavegold,48,.684)
    for j in (-1,1):
        path=route([(.508,1.781),(.893,1.676),(1.062,2.132),(.854,2.345),
                  (.752,2.442),(.568,2.398),(.58,2.274)],9)
        line([(j*x,0,z)for x,z in path],.087,AZURE,8)
        scroll(j*.736,.035,2.193,.128,.166,.063,BLUE,j,2.75,1.211,16)
        leaf(j*.597,.073,1.73,j*.289,.293,.136,.099,AZURE,-.043*j,True)
    for a in (0,pi):
        frame(0,0,0,a)
        blossom(0,.431,2.015,.172,eavegold,8,BLUE,True)
        for j in (-1,1):
            leaf(j*.028,.334,2.081,j*.222,.287,.079,.105,AZURE,-.057*j,True)
            scroll(j*.337,.274,2.124,.139,.18,.053,AZURE,j,.612,1.21)
            leaf(j*.114,.262,1.683,j*.323,.171,.101,.146,BLUE,.044*j,True)
        frame()
def pineapple():
    splay_foot(0,0,0,[(0,.558,.558),(.131,.543,.543),(.216,.386,.386),(.272,.391,.391),(.304,.428,.428)],AZURE)
    lathe(0,0,.279,[(0,.196),(.056,.199),(.071,.167),(.171,.139),(.224,.184),(.322,.228),(.354,.258),
        (.394,.278),(.438,.251),(.457,.221),(.533,.181),(.569,.101),(.59,.119)],BLUE,32,1.,.068)
    lathe(0,0,.644,[(0,.28),(.043,.28),(.063,.24)],eavegold,28)
    for k in range(12):
        frame(0,0,0,k*tau/12)
        leaf(0,.169,.49,0,.225,.055,.101,AZURE,.018,False)
    frame()
    orb(0,0,.953,.12,.12,.174,eavegold,16,9)
    lathe(0,0,1.018,[(0,.082),(.116,.009)],gold,16)
def tower_podium():
    drum(2.899,2.899,1.037,.82)
    cube(0,0,1.061,3.221,3.221,.116,stone)
    cube(0,0,1.132,3.09,3.09,.041,limestone)
    cube(0,0,1.183,2.572,2.572,.063,lite)
    cube(0,0,1.243,2.489,2.489,.083,marble)
    cube(0,0,1.287,2.402,2.402,.035,stone)
def lantern_rail():
    block(0,0,.033,3.092,.167,.066,stone)
    block(0,0,.37,3.115,.137,.082,stone)
    block(0,0,.425,3.143,.177,.037,lite)
    n=10
    for i in range(n):
        x=(i-4.5)*.273
        lathe(x,0,.055,[(0,.052),(.034,.061),(.055,.049),(.079,.037),(.142,.067),(.18,.065),(.219,.033),(.25,.035),(.269,.053),(.292,.055)],stone,11)
    block(1.448,0,.234,.184,.186,.456,stone)
    block(1.448,0,.451,.229,.229,.073,lite)
    lathe(1.448,0,.486,[(0,.065),(.043,.076),(.071,.061),(.128,.044)],stone,13)
    orb(1.448,0,.683,.078,.078,.109,eavegold,13,7)
def lantern_face():
    ringblank(1.179,1.179,.521,-.215,.0,marble)
    border(0,.007,0,2.211,2.208,.084,lite,.031)
    for j in (-1,1):
        block(j*1.111,.041,0,.136,.153,2.321,stone)
        block(j*1.097,.113,0,.078,.031,1.998,lite)
    oculus(.528)
def tower_top():
    for z,h,w,m in [(0,.136,2.462,stone),(.091,.099,2.618,lite),(.174,.073,2.637,limestone),
                 (.227,.081,2.785,stone),(.309,.114,2.846,lite),(.383,.065,2.741,BLUE)]:
        cube(0,0,z,w,w,h,m)
def brace():
    # Flared rear support behind the clock wall, clipped below the window opening.
    cube(0,-.001,.673,2.24,.683,1.437,stone)
    for j in (-1,1):
        p=[(0,0),(1.155,0),(1.155,2.751),(.433,3.563),(.01,3.548)]
        skin([[(j*1.256+k,y,z) for y,z in p] for k in (-.149,.149)],stone,True,True,False)
def roofwork():
    group('Y14　远瀛观 · 正殿重檐庑顶')
    v=.5*(CENTRE+BACK)
    for i,(w,d,z,h) in enumerate(((13.41,14.59,7.021,.362),(12.12,13.277,7.231,1.242),(10.136,11.31,8.438,1.933))):
        place(('drum',i),f'正殿 · 第{i+1}重檩墙',partial(drum,w,d,h),0,v,z)
    for q,w,d,h,k,z,tip,label in (('base',13.817,15.046,.724,1.079,7.399,.129,'下檐筒瓦'),
                    ('fish',12.805,13.96,1.394,1.528,8.478,.148,'蜜釉鱼鳞瓦'),
                    ('main',10.703,11.871,3.115,4.273,10.409,.282,'上檐庑顶')):
        place(('roof',q),'正殿 · '+label,partial(hip,w,d,h,k,q,tip),0,v,z)
    place('ridge-vessel','正殿 · 卷云宝瓶正脊',crowning,0,v,13.642)
    place('brace','正殿 · 钟窗后承',brace,0,5.503,6.999)
    group('Y15　远瀛观 · 东西侧廊屋面')
    for j,nm in ((-1,'西'),(1,'东')):
        place('wingdrum',nm+'廊 · 承檩',partial(drum,6.51,19.042,.361,.791),j*BAY,SIDE*.5,7.023)
        place('wingroof',nm+'廊 · 蓝釉长坡',partial(hip,19.337,6.835,1.001,3.139,'flank',.161),BAY*j,SIDE*.5,7.397,pi*.5)
    group('Y16　远瀛观 · 钟刻亭楼')
    for j,nm in ((-1,'西'),(1,'东')):
        u=BAY*j;v=TOWER_V
        place('turret-base',nm+'亭 · 石楼台',tower_podium,u,v,7.336)
        for i,title in enumerate(('南','东','北','西')):
            face=(u,v,i*pi*.5)
            at('turret-rails',nm+'亭'+title+' · 栏柱',lantern_rail,face,0,1.449,8.461)
            at('turret-panel',nm+'亭'+title+' · 白石圆窗',lantern_face,face,0,1.169,9.793)
        place('turret-cap',nm+'亭 · 重檐石框',tower_top,u,v,10.965)
        place('turret-tiles',nm+'亭 · 攒尖宝顶',partial(hip,3.005,3.005,1.147,1.469,'lantern',.143),u,v,11.334)
        place('turret-finial',nm+'亭 · 花顶宝珠',pineapple,u,v,12.462)
