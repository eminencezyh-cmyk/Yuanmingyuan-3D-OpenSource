"""Two Indian peafowl for the western aviaries. Body measurements in metres.

Each mantle, train and individual covert has a local vane coordinate system.
The structural gloss turns from cobalt to turquoise or from verdigris to gold
as the tangent changes. No cutout cards or image dependencies.
Visual references (consulted only, no imported textures or meshes):
https://commons.wikimedia.org/wiki/File:Peacock_on_tree_(52077240794).jpg
https://commons.wikimedia.org/wiki/File:Indian_Peafowl_or_Peahen.jpg
https://animaldiversity.org/accounts/Pavo_cristatus/
"""
from math import pi, tau, sin, cos, atan2, sqrt, radians, exp
from random import Random
from functools import lru_cache
import numpy as np
from mathutils import Vector
import craft as C
import palette as P


COCK = ((-4.92,-2.05,.02), radians(54), 1.)
HEN = ((4.95,-1.78,.02), radians(-41), .875)
GROUP = '羽族　·　孔雀'


def materials():
    if 'pf_soft' in C.PACK:
        return
    for key, title, col, rough, metal, coat in [
        ('jet','黑色素眼纹','282c36',.55,.025,0.),
        ('white','眼周裸皮','edead8',.57,0.,0.),
        ('amber','褐金虹膜','6e4129',.22,0.,.64),
        ('pupil','角膜与瞳孔','27272b',.125,.035,.78),
        ('lid','眼睑','373133',.42,.035,.07),
        ('horn','喙甲','ae9e86',.4,.014,.08),
        ('edge','喙缘','d1b996',.39,.035,.06),
        ('nasal','蜡膜','736658',.49,0.,.025),
        ('talon','爪尖','625647',.51,.025,.035),
        ('shank','跗跖','736761',.62,0.,0.),
        ('scale','足鳞','948477',.58,0.,0.),
        ('base','腹羽底绒','2a2e36',.69,.02,0.),
        ('stem','金棕羽轴','786243',.48,.13,0.),
        ('nib','米色羽轴','b6996a',.41,.145,0.),
        ('fawn','雌鸟底绒','6c5747',.68,0.,0.),
        ('sea','孔雀蓝底绒','062c6a',.48,.21,0.),
        ('moss','颈羽底绒','193c36',.54,.115,0.),
        ('scalp','雌鸟冠顶','654638',.51,.05,0.),
        ('cap','雄鸟冠顶','073a72',.38,.325,.04)]:
        ma,g,s,_=P.start('孔雀　'+title,'pf_'+key,col,rough,metal,coat)
        if key in ('shank','scale','horn','nasal','white','cap','scalp','sea','moss'):
            p=g.node('TexCoord',-880,240).outputs['Object']
            n=g.noise(p,913.,2.5,-531,275).outputs[0]
            c=g.ramp(n,[(.2,P.mul(P.srgb(col),.52)),(.84,P.mul(P.srgb(col),1.43))],-240,506)
            g.hook(c,s.inputs['Base Color'])
            g.hook(g.bump(n,.26,.000137,240,125),s.inputs['Normal'])
    for key,title,rough,metal,tint in [
        ('soft','绒羽与覆羽',.565,.023,0.),
        ('blue','钴蓝颈羽与冠羽',.391,.33,-.093),
        ('green','金绿色背羽',.432,.372,.097),
        ('bronze','古铜羽支',.478,.209,.051),
        ('train','尾上覆羽与眼斑',.415,.33,-.049),
        ('bar','双翼黑白横斑',.549,.058,0.)]:
        swatch={'soft':'806959','blue':'10539b','green':'3d8047','bronze':'666238',
                'train':'37776a','bar':'ae967a'}[key]
        ma,g,s,_=P.start('孔雀　'+title,'pf_'+key,swatch,rough,metal,0.)
        co=g.node('Attribute',-1400,133,'每根羽毛的局部羽支走向')
        co.attribute_name='Vane'
        plum=g.node('Attribute',-1168,715,'色素与末端深浅变化')
        plum.attribute_name='Plumage'
        v=co.outputs['Vector']; pig=plum.outputs['Color']
        grain=g.noise(g.times(v,(.194,1.,.3),-1146,130),1642.,2.1,-925,141,.631,.087).outputs[0]
        accent=g.ramp(grain,[(.235,(.374,.372,.369,1)),(.476,(.814,.831,.836,1)),(.74,(1.45,1.461,1.473,1))],-662,191)
        if key=='bar':
            sep=g.node('SeparateXYZ',-934,-391);g.hook(v,sep.inputs[0])
            n=g.noise(v,140.3,2.33,-1113,-720,.583,.09).outputs[0]
            wave=g.node('Math',-655,-214);wave.operation='MULTIPLY_ADD'
            g.hook(sep.outputs[1],wave.inputs[0]);wave.inputs[1].default_value=414.
            phase=g.node('Math',-853,-637);phase.operation='MULTIPLY'
            g.hook(n,phase.inputs[0]);phase.inputs[1].default_value=10.2
            g.hook(phase.outputs[0],wave.inputs[2])
            f=g.node('Math',-387,-254);f.operation='SINE';g.hook(wave.outputs[0],f.inputs[0])
            band=g.ramp(f.outputs[0],[(.013,'362d27'),(.163,'665445'),(.347,'f6e8cc'),(.79,'ffedd5')],-131,-336)
            pig=g.mix(pig,band,.981,75,695,'MULTIPLY','横斑随羽毛弯曲')
        pig=g.mix(pig,accent,.741,315,632,'MULTIPLY','羽枝')
        if tint:
            l=g.node('LayerWeight',-707,1123,'观察角与羽片夹角')
            l.inputs[0].default_value=.371
            h=g.node('HueSaturation',-156,1037,'结构色')
            h.inputs['Hue'].default_value=.5+tint
            h.inputs['Value'].default_value=1.31
            h.inputs['Saturation'].default_value=1.08
            g.hook(l.outputs['Facing'],h.inputs['Fac'])
            g.hook(pig,h.inputs['Color']);pig=h.outputs[0]
            s.inputs['Specular IOR Level'].default_value=.348
        else:
            s.inputs['Specular IOR Level'].default_value=.25
        s.inputs['Sheen Weight'].default_value=.077 if not tint else .039
        g.hook(pig,s.inputs['Base Color'])
        g.hook(g.bump(grain,.42,.000131,580,103),s.inputs['Normal'])


@lru_cache(maxsize=300)
def rgb(s):
    return tuple(int(s[i:i+2],16)/255. for i in (0,2,4))


def toned(c,k):
    return (k*c[0],k*c[1],k*c[2],1.)


class Plume(C.Batch):
    """Keep feather coordinates on POINT, with no seams between adjacent vanes."""
    def __init__(self):
        super().__init__('pf_soft');self.col=[];self.uv=[]

    def end(self,label,group,pose):
        assert len(self.v)==len(self.col)==len(self.uv)
        ob=self.flush(label,group,*pose)
        me=ob.data
        attr=me.color_attributes.new(name='Plumage',type='BYTE_COLOR',domain='POINT')
        attr.data.foreach_set('color_srgb',np.array(self.col,dtype=np.float32).ravel())
        uv=me.attributes.new(name='Vane',type='FLOAT_VECTOR',domain='POINT')
        uv.data.foreach_set('vector',np.array(self.uv,dtype=np.float32).ravel())
        me.update()
        return ob


def spline(prof,s):
    k=min(len(prof)-2,max(int(s),0));u=max(0.,min(s-k,1.))
    a,b,c,d=prof[max(0,k-1)],prof[k],prof[k+1],prof[min(k+2,len(prof)-1)]
    w1=-.5*u*(1-u)**2;w2=1-u*u*(2.5-1.5*u)
    w3=u*(.5+u*(2-1.5*u));w4=-.5*u*u*(1-u)
    return tuple(w1*p+w2*q+w3*r+w4*t for p,q,r,t in zip(a,b,c,d))


# Sagittal rails run from throat to keel and from nape to rump.
# Transverse sections rotate naturally as the upright neck joins the shoulders.
SPINE=(
    (-.269,.79,-.213,.79,.023),(-.266,.768,-.211,.768,.0265),
    (-.267,.744,-.207,.744,.0295),(-.276,.712,-.202,.712,.0355),
    (-.283,.674,-.201,.676,.039),(-.283,.631,-.192,.637,.0435),
    (-.278,.593,-.172,.603,.049),(-.270,.549,-.146,.576,.059),
    (-.260,.510,-.117,.557,.075),(-.249,.453,-.091,.55,.094),
    (-.228,.392,-.051,.545,.113),(-.192,.342,.001,.541,.126),
    (-.134,.289,.05,.534,.133),(-.075,.259,.102,.525,.133),
    (.001,.245,.149,.509,.125),(.071,.242,.202,.49,.11),
    (.155,.257,.247,.469,.092),(.225,.28,.289,.447,.076),
    (.297,.315,.333,.425,.061),(.349,.346,.38,.405,.041),
    (.392,.37,.402,.384,.011))


def trunk(s,a,h,hen):
    f,z,b,d,w=spline(SPINE,s);q=cos(a);r=sin(a)
    x=w*r
    y=.5*(f+b+q*(b-f))
    v=.5*(z+d+q*(d-z))
    # Fraction of a head's length of forward inclination in the hen.
    lean=pow(max(0.,1.-s/8.5),1.75)
    if hen:y-=.078*lean;v-=.048*lean
    x+=(.009 if hen else -.016)*lean
    y+=h*q*cos(atan2(d-z,b-f))
    v+=h*q*sin(atan2(d-z,b-f))
    return x+h*r,y,v


def close_skin(b,fn,start,end,n,m,col):
    rows=[[fn(start+(end-start)*j/m,tau*i/n,0.)for i in range(n)]for j in range(m+1)]
    b.skin(rows,col,True,True)


STRIP=((-0.025,.32),(.23,.71),(.464,.934),(.675,1.),(.836,.925),(.927,.763),(.983,.446),(1.,.084))
LONG=((-.01,.18),(.13,.51),(.24,.79),(.36,.944),(.48,1.),(.6,.992),(.72,.955),(.84,.892),(.92,.76),(.97,.57),(.993,.29),(1.,.028))


def vane(B,fn,a0,s0,da,ds,reach,width,length,lift,kind,col,rng,sweep=0.,rim=0.,long=False,flip=True):
    base=rgb(col);power=rng.uniform(.895,1.097)
    bulge=rng.uniform(.11,.22)
    lean=rng.uniform(-.085,.085)
    rows=[]
    for t,wide in LONG if long else STRIP:
        row=[]
        k=t*t;ac=a0+sweep*t+lean*da*k
        z=lift*(1.005-1.214*(1.-t)**2)
        lum=.75+.218*sin(t*2.06)+.103*t
        if t>.906:lum*=1.-rim*(t-.906)/.094
        for u in (-1.,-.683,-.207,0.,.207,.683,1.):
            lat=u*wide
            j=(.883+.117*(1.-abs(u))) if abs(u)>.99 else 1.
            r=z-(u*u*bulge+.125*abs(u))*lift*wide
            row.append(fn(s0+ds*t,ac+da*lat,r+reach))
            B.col.append(toned(base,power*lum*j*(1.065 if u==0 else 1.)))
            B.uv.append((lat*width,length*t*(.4+.60*power)-abs(lat)*width*.561+power*.071,0.))
        rows.append(row)
    B.skin(rows,'pf_'+kind,True,False,wrap=False,flip=flip)


def contour(B,hen,r):
    fn=lambda s,a,h:trunk(s,a,h,hen)
    s=.77;row=0
    while s<19.15:
        f,z,b,d,w=spline(SPINE,s)
        collar=s<7.82
        width=(.00361+.00024*s) if collar else .0092+.00063*(s-8.)
        n=max(8,int(tau*w/(1.304*width)))
        if C.QUALITY<.65:n=max(8,int(n*.82))
        ang=tau/n
        gap=(.169 if s<2.9 else .174) if collar else .355
        for i in range(n):
            a=ang*(i+.5*(row%2)+r.uniform(-.153,.153));back=cos(a)
            pos=s+r.uniform(-.081,.081)
            fwd=pos+r.uniform(-.23,.23)
            alk=.00082 if collar else .00273
            if hen:
                if fwd<2.7:
                    if back<-.18:kind='soft';col=r.choice(('e2d1aa','cfbc9d','f2ddb7'))
                    else:kind='soft';col=r.choice(('645444','5b4736','725540'))
                elif fwd<8.78+back*1.8:
                    kind='green';col=r.choice(('247260','225f4f','417b5b','306651','1a6152'))
                elif (back<-.07 and fwd<14.8) or back<-.59:
                    kind='soft';col=r.choice(('d8c5a5','dfd2b8','ecdebe','c8b898'))
                else:kind='soft';col=r.choice(('786452','826e5d','806955','6e594e'))
            elif fwd<1.84+.262*back:
                kind='blue';col=r.choice(('101c2b','0c2233','071323','0a1726'))
            elif fwd<9.65-2.03*back:
                kind='blue';col=r.choice(('074ab3','0956af','0b57b4','1048a1','0956b1','0a45a0'))
            elif back>.115:
                kind='green'
                if fwd<11.15:col=r.choice(('087c78','0a7368','056265','167d77'))
                elif fwd<14.1:col=r.choice(('438b55','457c40','426e30','517c36','4d9151'))
                else:col=r.choice(('788b36','657832','93a445','7c933f','77893d'))
            else:
                kind='soft';col=r.choice(('212128','151722','1e1d25','1e2427','202124'))
            vane(B,fn,a,pos,ang*r.uniform(.74,.978),gap*r.uniform(2.02,2.73),
                 .00028,width,gap*(.061 if collar else .11),alk*r.uniform(.81,1.29),
                 kind,col,r,.068*sin(a),.34 if kind=='green' else .1 if not collar else .054,flip=False)
        row+=1;s+=gap

# Leading and trailing wing edges, then the convex outer vane.
WING=(
    (-.160,.423,.395,.065,.019),(-.143,.469,.356,.070,.041),
    (-.112,.498,.327,.075,.056),(-.061,.51,.3,.078,.069),
    (.012,.504,.278,.078,.077),(.096,.488,.268,.081,.068),
    (.176,.464,.275,.079,.054),(.248,.428,.288,.068,.041),
    (.304,.384,.301,.06,.025),(.347,.346,.317,.05,.014),
    (.364,.332,.325,.044,.006))


def wings(base,b,hen,rng):
    for side in (-1,1):
        def shell(s,a,h):
            y,top,bottom,x,w=spline(WING,s)
            z=(top+bottom)*.5+((top-bottom)*.5+h)*cos(a)
            return side*(x+(w+h)*sin(a)),y,z
        rows=[[shell(i/6,tau*j/40,0.) for j in range(40)]for i in range(61)]
        base.skin(rows,'pf_fawn' if hen else 'pf_base',flip=side<0)
        # Broad remiges emerge at the folded lower edge. The slender chestnut
        # primaries are tucked under indigo secondaries in the cock.
        for k in range(17):
            a=3.181-k*.111
            red=k<6 or k>14
            tip=rng.uniform(8.62,9.42) if k<=6 else rng.uniform(7.67,9.11)
            s=.75+.16*k+.12*cos(k*1.1)
            col=rng.choice(('4f423a','634d3c','685443','584538')) if hen else (
                rng.choice(('be6a31','a64e24','c67235','9f4826')) if red else
                rng.choice(('102d41','161f30','142335','102034','104750')))
            vane(b,shell,a,s,.239,tip-s,.00094,.019,.312,.00397,
                 'soft' if hen or red else 'blue',col,rng,-.11,.212,True,side<0)
        # Shoulder shield, mottled lesser coverts, then paler median coverts.
        for k in range(14):
            a=2.289-k*.166
            off=.15+.42*sin(.243*k)
            while off<8.29:
                s=off+rng.uniform(-.12,.083)
                da=.171+.014*cos(k)
                ds=rng.uniform(1.567,2.198) if s<5.3 else rng.uniform(1.995,2.373)
                if s+ds>9.74:ds=9.74-s
                if hen:
                    col=rng.choice(('796451','84705b','756253','8e7562','776353'))
                    kind='soft'
                elif a>1.873 and s<3.92:
                    kind='blue';col=rng.choice(('084079','146e8a','074b6e','0c4168','112b41'))
                else:
                    kind='bar';col=rng.choice(('e5dbce','eee6d4','ffedd7','fddfb3','f5e5c9'))
                if k>=12 and not hen and s<2.68:
                    kind='green';col=rng.choice(('1d6d55','036453','087161'))
                vane(b,shell,a+rng.uniform(-.058,.058),s,da,ds,
                     .00367+.0002*k,.015,.098,.0056,kind,col,rng,
                     (.274 if s<4.32 else .195),.21 if hen or kind!='bar' else .086,True,side<0)
                off+=rng.uniform(.591,.791)


def under_tail(b,hen,rng):
    # Nested rectrices support the much longer upper tail coverts.
    for k in range(-10,11):
        u=k/10.;x=.079*u;length=(.414 if hen else .348)-.058*u*u
        z=.377-.009*u*u
        def fn(s,a,h):
            return (x*(.48+.52*s)+a,.264+s*length,
                    z-(.091 if hen else .115)*s-.014*s*s+h-.0028*abs(a/.023)**2)
        col=rng.choice(('534034','604a3a','786251','493929')) if hen else rng.choice(('343523','352920','27252a','323829'))
        vane(b,fn,0.,0.,.024,1.,.0,.023,length,.007,'soft',col,rng,0.,.16,True,False)
    # The underside has its own vane layer between the central rectrices and
    # the wing. It closes the triangular opening beneath the feathers' roots.
    for k in range(-13,14):
        u=k/13.
        def covert(s,a,h):
            x=(.073-.014*s)*u+a
            return (x,.22+s*(.417-.025*u*u),
                    .404-(.111 if hen else .135)*s-.027*(u+a/.078)**2+h)
        vane(b,covert,0.,0.,.018,1.,.0,.018,.322,.006,
             'soft',rng.choice(('645144','544539','544035')) if hen else '35352a',rng,0.,.31,True,False)
    if hen:
        for j in range(6):
            for k in range(-5,6):
                v=k/5
                def cover(s,a,h):
                    return (v*(.085-.022*s)+a,.163+.441*s,
                            .496-.169*s-.031*s*s-.039*(v+a/.085)**2+h)
                vane(b,cover,0.,.099*j,.021,.515,.0,.019,.22,.007,
                     'soft',rng.choice(('66513e','745d48','695443','886e55')),rng,0.,.23,True,False)


def legs(B,hen,r):
    for side in (-1,1):
        x=side*.051
        y=(.037 if side<0 else -.047) * (-1 if hen else 1)
        heel=y*.71+.041
        hip=(x,.002,.303);knee=(x*1.063,heel,.185)
        B.pipe([hip,(x,.007,.262),(x,.015+.26*heel,.236),
                (x*1.03,.012+.59*heel,.207),knee],
               [.042,.034,.026,.018,.014],'pf_fawn' if hen else 'pf_base',20)
        B.pipe([knee,(x*1.105,heel,.166),(x*1.123,y+.032,.114),
                (x*1.164,y+.012,.059),(x*1.186,y,.023),(x*1.19,y-.002,.013)],
               [.0142,.0124,.0094,.0087,.0095,.0115],'pf_shank',20)
        B.bead(*knee,.0148,'pf_scale',.0158,.018,22,15)
        # Overlapping anterior scutes. Their radius varies along the tarsus.
        station=((.023,1.186,y,.0095),(.059,1.164,y+.012,.0087),
                 (.114,1.123,y+.032,.0094),(.166,1.105,heel,.0124),(.185,1.063,heel,.0142))
        for j in range(26):
            t=j/26.;z=.023+t*.154
            k=next(i for i in range(4) if z<station[i+1][0])
            p,q=station[k:k+2];dt=(z-p[0])/(q[0]-p[0])
            sx,sy,rr=(p[j]*(1-dt)+q[j]*dt for j in range(1,4));sx*=x
            B.bead(sx,sy-.522*rr,z,rr*.945,'pf_scale',rr*.587,.00383,11,6)
        B.bead(x*1.19,y-.003,.012,.013,'pf_shank',.018,.0118,20,10)
        if not hen:
            B.pipe([(x*1.15,y+.022,.075),(x*1.19,y+.033,.074),
                    (x*1.237,y+.048,.08),(x*1.26,y+.054,.086)],
                   [.006,.005,.00277,.00041],'pf_talon',12)
        # Three forward phalanges and one opposable hallux.
        for digit,(a,extent) in enumerate(((-.64,.066),(.027,.085),(.59,.071),(2.93,.042))):
            angle=side*(a+.146)
            def toe(t,h):
                return (x*1.19+sin(angle+side*.075*t)*t*extent,
                        y-.004-cos(angle+side*.075*t)*t*extent,h)
            d=.0007 if digit==1 else 0.
            B.pipe([toe(0.,.011),toe(.185,.0091),toe(.394,.0078),toe(.575,.0067),toe(.752,.0064),toe(.879,.0066)],
                   [.00773+d,.0072+d,.00621+d,.00558+d,.00538,.00427],'pf_scale',12)
            for j in range(2,10):
                t=j*.086;rr=(.00693-.00354*t)+d
                B.bead(*toe(t,rr+.0023),rr,'pf_scale' if j%3!=0 else 'pf_shank',rr,rr*.818,10,6)
            B.pipe([toe(.831,.0066),toe(.914,.00694),toe(1.,.00499),toe(1.072,.0015)],
                   [.0048,.00406,.0022,.0003],'pf_talon',10)


def bird(hen):
    r=Random(40489 if hen else 4412)
    name='雌孔雀' if hen else '雄孔雀'
    group=C.layer(name,GROUP)
    pose=HEN if hen else COCK
    base=C.Batch();p=Plume()
    close_skin(base,lambda s,a,h:trunk(s,a,h,hen),0.,3.,36,14,'pf_moss' if hen else 'pf_sea')
    close_skin(base,lambda s,a,h:trunk(s,a,h,hen),3.,8.,48,22,'pf_moss' if hen else 'pf_sea')
    close_skin(base,lambda s,a,h:trunk(s,a,h,hen),8.,20.,48,48,'pf_fawn' if hen else 'pf_base')
    legs(base,hen,r);wings(base,p,hen,r);under_tail(p,hen,r)
    base.flush(name+' · 躯干与足趾',group,*pose)
    p.end(name+' · 雨覆、飞羽及尾羽',group,pose)
    q=Plume();contour(q,hen,r)
    q.end(name+' · 胸、颈与背羽',group,pose)
    face(hen,name,group,pose,r)
    if not hen:train(name,group,pose,r)


def build():
    materials()
    bird(False)
    bird(True)
    C.step('Peafowl pair')


# Head coordinates are local to the atlas joint. A slight yaw towards the
# courtyard presents the white orbital patches clearly through the lattice.
HEAD=(
    (.005, .001,-.006),(.013,.009,-.0116),(.019,.015,-.014),
    (.023,.022,-.019),(.027,.027,-.024),(.0294,.031,-.028),
    (.0303,.033,-.0315),(.0307,.034,-.034),(.0302,.0335,-.035),
    (.0281,.031,-.034),(.0258,.027,-.031),(.022,.024,-.027),
    (.0168,.018,-.021),(.003,.003,-.003))


def skull(y):
    return spline(HEAD,(y+.052)/.00725)


def cheek(side,y,z,h):
    w,top,bot=skull(y);m=(top+bot)*.5
    return (side*(w*sqrt(max(.001,1.-((z-m)*2./(top-bot))**2))+h),y,z)


def ribbon(B,side,rail,h,col):
    rows=[]
    for j in range((len(rail)-1)*6+1):
        y,m,r=spline(rail,j/6.)
        rows.append([cheek(side,y,m+r*(2.*k/9-1.),h) for k in range(10)])
    B.skin(rows,col,True,False,wrap=False,flip=side>0)


def eye_mask(B,side,hen):
    dark=((- .049,-.001,.001),(-.041,.0002,.006),(-.026,.003,.012),
          (-.014,.005,.0135),(-.002,.0063,.0127),(.011,.006,.010),
          (.024,.005,.006),(.032,.005,.0005))
    upper=((- .045,.005,.0004),(-.036,.009,.0016),(-.025,.014,.0028),
           (-.014,.016,.00295),(-.004,.0178,.0033),(.008,.0188,.00259),
           (.020,.0178,.00102),(.025,.0145,.00019))
    lower=((- .042,-.0058,.00035),(-.034,-.0047,.00135),(-.026,-.0065,.0028),
           (-.014,-.0084,.00415),(-.002,-.0083,.0062),(.008,-.0056,.0088),
           (.016,-.0017,.0072),(.021,.005,.0041),(.023,.009,.00015))
    if hen:
        ribbon(B,side,[(-.039,-.009,.001),(-.028,-.012,.005),(-.016,-.016,.010),
                       (-.005,-.017,.013),(.006,-.015,.013),(.018,-.009,.009),
                       (.029,-.0001,.0007)],.00061,'pf_white')
    ribbon(B,side,dark,.0009,'pf_jet')
    ribbon(B,side,upper,.00142,'pf_white')
    ribbon(B,side,lower,.00146,'pf_white')
    # Separate, slightly elliptical eye rim, warm iris and convex pupil.
    y=-.0136;z=.0057
    X=cheek(side,y,z,.00063)[0]
    B.bead(X,y,z,.0038,'pf_lid',.00932,.00855,28,18)
    B.bead(X+side*.0014,y,z,.00358,'pf_jet',.00815,.00748,30,20)
    B.bead(X+side*.00302,y-.00018,z,.00234,'pf_amber',.00676,.00633,30,20)
    B.bead(X+side*.00413,y-.00053,z+.00034,.0016,'pf_pupil',.00478,.00474,30,20)
    for vert in (-1,1):
        arc=[(X+side*(.00198+.00095*cos(t)),y+.0089*sin(t),
              z+vert*.00765*cos(t)+.00107*sin(t)) for t in [-1.6+j*3.2/18 for j in range(19)]]
        B.pipe(arc,[.00036+.00043*sin(pi*j/18) for j in range(19)],
               'pf_lid' if vert==1 else 'pf_nasal',8)
    # Lacrimal highlight on the lower lid and line of short upper lashes.
    for j in range(12):
        t=(j-5.5)*.181;x=X+side*.0025
        q=(x,y+.00885*sin(t),z+.00758*cos(t)+.00102*sin(t))
        B.pipe([q,(x+side*.00165,q[1]+.00066*sin(t),q[2]+.00065),
                (x+side*.00263,q[1]+.0012*sin(t),q[2]+.00185)],
               [.000156,.000116,.000022],'pf_jet',5)


def bill(B):
    # Sheet-like cutting edges project beyond the mandibular line.
    profile=[(-.031,.014,.011,-.006,-.014),(-.043,.0132,.0126,-.0056,-.014),
             (-.051,.0108,.0102,-.0047,-.0129),(-.063,.008,.0062,-.004,-.0116),
             (-.078,.00418,-.0019,-.0067,-.0119),(-.085,.00242,-.0077,-.0096,-.0129),
             (-.088,.0004,-.0133,-.0137,-.0139)]
    top=[];bot=[];line=[]
    for k in range(43):
        y,w,c,a,b=spline(profile,k/7.)
        top.append([(w*cos(t),y,a+max(sin(t),0.)**1.62*(c-a)+min(sin(t),0.)*.00049)
                    for t in (tau*j/28 for j in range(28))])
        if k<39:
            bot.append([(.92*w*cos(t),y,a-.0012+min(sin(t),0.)*(a-b-.0012)+max(sin(t),0.)*.00035)
                        for t in (tau*j/24 for j in range(24))])
        line.append([(.961*w*cos(t),y,a-.0007+.0007*sin(t))
                     for t in (tau*j/20 for j in range(20))])
    B.skin(top,'pf_horn');B.skin(bot,'pf_edge');B.skin(line,'pf_jet')
    for side in (-1,1):
        pts=[]
        for k in range(32):
            y,w,c,a,b=spline(profile,.62+5.25*k/31.)
            pts.append((side*w,y,a))
        B.pipe(pts,[.00052-.00031*k/31 for k in range(32)],'pf_edge',7)
        # Cere and nares sit on the dorsal slopes of the bill.
        B.bead(side*.00783,-.0527,.00363,.00231,'pf_nasal',.006,.00199,18,10,-side*.59)
        B.bead(side*.00868,-.0528,.00486,.00121,'pf_jet',.00387,.00091,18,10,-side*.59)


def crest(B,p,hen,r):
    start=.669 if hen else .323
    for j in range(28):
        a=start+.91*j/27+r.uniform(-.052,.052)
        length=r.uniform(.066,.081) if not hen else r.uniform(.059,.076)
        v=Vector((r.uniform(-.194,.194),sin(a),cos(a))).normalized()
        u=Vector((r.uniform(-.42,.42),cos(a),-sin(a))).normalized()
        normal=u.cross(v).normalized()
        o=Vector((r.uniform(-.0062,.0062),.013+r.uniform(-.005,.005),.0273+r.uniform(-.002,.001)))
        def shaft(t):
            return o+v*length*t+Vector((.0015*sin(t*4+j),.012*t*t,-.006*t*t))
        B.pipe([shaft(i*.125) for i in range(8)],
               [.00068-.000046*i for i in range(8)],'pf_stem' if j%4 else 'pf_nib',6)
        wid=r.uniform(.00365,.00551)
        def tip(t,a,h):
            return tuple(shaft(.711+.337*t)+u*a+normal*h)
        col=r.choice(('563938','4a392f','6e5141','264c45')) if hen else r.choice(('064894','096488','074584','06426d'))
        vane(p,tip,0.,0.,wid,1.,0.,wid,.021,.00072,'soft' if hen else 'blue',col,r,0.,.041,False,False)
        for k in range(8):
            t=.761+.172*k/7
            for side in (-1,1):
                point=shaft(t)
                B.pipe([point,shaft(t+.055)+u*(wid*.63*side),
                        shaft(t+.122)+u*(wid*side*r.uniform(.83,1.38))],
                       [.00021,.000131,.00003],'pf_scalp' if hen else 'pf_cap',5)


def face(hen,name,group,pose,r):
    B=C.Batch();p=Plume()
    rows=[]
    for i in range(79):
        y=-.052+i*.00725/6
        w,top,bot=skull(y)
        # The curved occiput turns its final few millimetres into the nape.
        if i>72:
            t=(i-72)/6.
            y=.035+(.0067*(1.-(1.-t)**1.92))
        rows.append([(w*sin(t),y,.5*(top+bot)+.5*(top-bot)*cos(t)) for t in (tau*j/64 for j in range(64))])
    B.skin(rows,'pf_scalp' if hen else 'pf_cap',True)
    for side in (-1,1):eye_mask(B,side,hen)
    bill(B);crest(B,p,hen,r)
    # Small filamentous crown feathers follow the curve of the skull, stopping
    # just short of the unfeathered orbital region.
    def crown(s,a,h):
        w,top,bot=skull(s)
        return ((w+h)*sin(a),s,.5*(top+bot)+(.5*(top-bot)+h)*cos(a))
    for i in range(24):
        for j in range(-9,10):
            a=.092*(j+.5*(i%2))+r.uniform(-.017,.017)
            y=-.039+i*.0028+r.uniform(-.00054,.00054)
            if abs(a)>.702 and y<-.022:continue
            col=r.choice(('553e30','704b39','634530')) if hen else r.choice(('095295','08508b','055597','0b5c9a'))
            vane(p,crown,a,y,.092,.0078,.000086,.00203,.0079,.00059,
                 'soft' if hen else 'blue',col,r,.021,.063,False,False)
    x,y,z=(.009,-.319,.748) if hen else (-.016,-.241,.796)
    yaw=radians(-14. if hen else 9.)
    for obj in (B,p):obj.xy_transform(0,yaw,x=x,y=y,z=z)
    B.flush(name+' · 眼、喙与冠轴',group,*pose)
    p.end(name+' · 冠羽与头羽',group,pose)


# The centre of the train is borne by the shorter rectrices. Near the ground
# the cross-section flattens and the barbs spread as the weight comes to rest.
# Dorsal height, lateral radius, vertical radius and lateral deflection.
DRAPE=(
    (.509,.069,.054,.000),(.475,.094,.071,.000),
    (.423,.101,.079,-.003),(.351,.107,.087,-.008),
    (.265,.107,.082,-.012),(.174,.111,.068,-.015),
    (.095,.112,.039,-.014),(.049,.117,.018,-.004),
    (.027,.122,.008,.011),(.013,.126,.003,.031),
    (.010,.129,.003,.057),(.009,.136,.002,.083),
    (.011,.141,.002,.09))


@lru_cache(maxsize=16000)
def rail(i):
    return spline(DRAPE,(i*.00025-.084)/.151)


def fall(y,a,h):
    z,w,d,dx=rail(round(y*4000.))
    q=cos(a);u=sin(a)
    return (dx+(w+h)*u,y,max(.0014,z-d*(1.-q)+h*q))


# The dark centre is indented on the shaft side. Iridescent blue opens into a
# turquoise crescent, a narrow black border, copper and two bronze-green rims.
# Radius, longitudinal offset, terminal notch, structural colour.
OCELLUS=((.006,-.134,0.,'080f29'),(.162,-.155,.096,'07112a'),
         (.316,-.149,.181,'091538'),(.368,-.144,.217,'07112f'),
         (.393,-.122,.101,'03205f'),(.433,-.093,.055,'064497'),
         (.507,-.07,.018,'006cad'),(.578,-.054,.01,'069d9f'),
         (.596,-.046,.00,'244c5d'),(.614,-.042,.00,'503926'),
         (.654,-.039,.00,'814928'),(.735,-.027,.00,'ae783c'),
         (.767,-.021,.00,'be914c'),(.787,-.019,.00,'ccb362'),
         (.817,-.013,.00,'48522a'),(.839,-.011,.00,'10754f'),
         (.882,-.010,.00,'188b56'),(.922,-.008,.00,'449342'),
         (.95,-.007,.00,'b0a751'),(.974,-.002,.00,'757833'),
         (1.,.002,.00,'456c39'))


def ocellus(B,fn,rad,span,r,fade):
    n=54 if C.QUALITY>=.75 else 30
    rowset=[];brightness=r.uniform(.898,1.137)*fade
    skew=r.uniform(-.16,.16)
    edge=[r.uniform(-.041,.04) for i in range(n)]
    for level,(rho,mid,notch,hue) in enumerate(OCELLUS):
        row=[]
        for j in range(n):
            t=tau*j/n;u=cos(t);v=sin(t)
            wobble=edge[j]*rho**3
            lap=(mid+(rho+wobble)*v+notch*exp(-u*u*26.)*max(-v,0.))
            x=rad*u*(rho+wobble)*(1.-.149*v)+skew*rad*lap
            y=span*lap
            row.append(fn(x,y,.0081+.00166*(1.-rho*rho)-.00465*rho**7))
            B.col.append(toned(rgb(hue),brightness*(1.037+.093*v+.056*sin(9*t)+.031*sin(24*t+rho))))
            B.uv.append((x,y-.74*abs(x),.0))
        rowset.append(row)
    B.skin(rowset,'pf_train',True,False,flip=True)
    # A tiny central island meets the innermost ring.
    begin=len(B.v)-len(rowset)*n
    B.face(tuple(range(begin,begin+n)),True)


def barb(B,fn,s,x1,y1,grip,spread,w,h,c,r,n=6):
    """A freestanding tapered filament that sweeps away from the rachis."""
    rows=[]
    y2=s+grip;ripple=r.uniform(-.0022,.0022)
    light=r.uniform(.861,1.106)
    for i in range(n):
        t=i/(n-1)
        x=x1+spread*(1.-(1.-t)**1.55)+ripple*sin(t*pi)
        y=y1+(y2-y1)*t
        width=w*(1.-t**2.7*.944)
        d=h+sin(pi*t)*.0023-.0056*t**3
        rows.append([fn(x-width,y,d),fn(x+width,y,d)])
        color=toned(c,(.855+.239*sin(t*pi)+.14*t)*light)
        B.col.extend((color,color))
        B.uv.extend(((x-width,y-abs(x)*.395,0.),(x+width,y-abs(x)*.395,0.)))
    B.skin(rows,'pf_train',True,False,wrap=False)


def train(name,group,pose,r):
    U=Plume();F=Plume();E=Plume();A=C.Batch()
    # Interlaced, sparsely barbed bronze swords line the lower train.
    for k in range(37):
        a=tau*(k/37.-.5)
        end=1.671-r.uniform(.0,.158)-.159*max(-cos(a),0.)
        start=.107+r.uniform(.0,.108)
        drift=r.uniform(-.135,.135)
        def base(y,u,h):
            return fall(y,u+drift*y,-.005+h)
        rows=[];col=rgb(r.choice(('384629','394a27','405b31','283322','574c2d','405534','343721')))
        for j in range(46):
            t=j/45;y=start+(end-start)*t;w=(1.-.97*t**13)*.139
            row=[]
            for f in (-1.,-.47,.0,.47,1.):
                row.append(base(y,a+f*w,.0036*(1.-f*f)))
                U.uv.append((f*.014,y-.019*abs(f),0.))
                U.col.append(toned(col,(.83+.124*sin(t*7.+a)+.193*(1-abs(f)))))
            rows.append(row)
        U.skin(rows,'pf_bronze',True,False,wrap=False)
    U.end(name+' · 承托长羽',group,pose)
    # Two almost parallel ranks interleave, never forming a flat decal sheet.
    for i in range(13):
        n=6 if i%2 else 7
        for k in range(n):
            v=(k-(n-1)*.5)/3.
            angle=1.443*v+r.uniform(-.053,.053)
            y0=.417+i*.103+r.uniform(-.019,.019)-.019*(k%2)
            y0-=abs(v)**2*(.037+.116*(i/12.)**2)
            if i==0 and abs(v)>.59:continue
            span=r.uniform(.036,.046)*(.76+.24*min(1.,i/4.))
            width=span*r.uniform(.582,.68)
            theta=r.uniform(-.226,.226)
            drift=r.uniform(-.18,.18)
            # Visible vane only. Its lower shaft nests between two rows.
            def fn(x,y,h):
                yy=y0+y
                w=rail(round(yy*4000))[1]
                a=angle+drift*y+(x+theta*y)/w
                return fall(yy,a,h-.017*max(0.,-y-.043))
            col=r.choice(('68843b','65803f','687438','45773d','418550','586f37','697632'))
            def veil(t,a,h):
                return fn(a,-.202+.257*t,h)
            vane(F,veil,0.,.0,width*1.387,1.,.0001,width,.243,.00461,
                 'green',col,r,0.,.38,True,False)
            # Paired barbs have distinct heights, sweeps and break lengths.
            for side in (-1,1):
                count=93 if C.QUALITY>=.72 else 54
                for j in range(count):
                    t=(j+r.random()*.61)/count
                    y=-.207+t*.205
                    end=r.uniform(.056,.111)*(1.-t*.347)
                    spanx=side*width*r.uniform(1.13,2.11)*(1.-.125*t)
                    color=r.choice(('749042','9e9949','618638','409154','627739','3e8345',
                                    '6a8d3e','7e9949','2f8251','367746','757039','3c6336'))
                    barb(F,fn,y,0.,y,end,spanx,r.uniform(.00019,.00053),r.uniform(.0035,.00604),
                         rgb(color),r,6 if C.QUALITY>=.65 else 4)
                for j in range(13):
                    y=r.uniform(-.013,.018)
                    x=side*width*r.uniform(.74,.96)
                    barb(F,fn,y,x,y,r.uniform(.04,.088),side*width*r.uniform(-.33,.492),r.uniform(.00011,.00032),
                         r.uniform(.0037,.00556),rgb(r.choice(('9a954a','407541','517334','427b47'))),r,6)
            pts=[fn(0.,-.202+.173*(j/10.),.00562) for j in range(11)]
            A.pipe(pts,[.00096-.00064*j/10. for j in range(11)],'pf_stem' if i%3 else 'pf_nib',6)
            ocellus(E,fn,width,span,r,.863 if i==0 else 1.)
    # Curled lateral swords and projecting terminal fibres break the silhouette.
    for side in (-1,1):
        for i in range(36):
            y0=r.uniform(.475,1.691)
            a0=side*r.uniform(1.264,1.98)
            def fn(x,y,h):
                u,v,z=fall(y0+y,a0+x*6.83,h)
                return (u+side*(abs(x)*.36+.007*sin(y*21.)),v,max(.001,z-.8*abs(x)))
            for j in range(27):
                y=r.uniform(-.311,-.033)
                barb(F,fn,y,.0,y,r.uniform(.101,.213),side*r.uniform(.013,.061),r.uniform(.00016,.00061),
                     r.uniform(.001,.011),rgb(r.choice(('837b3d','6d723d','42804f','4f8134','667337'))),r,9)
    # The last few broken tips rest in separate loose brushes on the paving.
    for i in range(31):
        xi=r.uniform(-.131,.142)
        y0=1.579+r.uniform(-.022,.156)-.116*abs(xi/.142)
        tilt=r.uniform(-.36,.39)
        def fn(x,y,h):
            xx=xi+x+tilt*y+.036
            return (xx,y0+y,max(.0013,.0043+h-.035*y+.0035*sin(y*37+xi*73)))
        for j in range(35):
            y=r.uniform(-.167,.013)
            barb(F,fn,y,0.,y,r.uniform(.054,.149),r.uniform(-.038,.038),r.uniform(.00016,.00054),
                 r.uniform(.001,.007),rgb(r.choice(('81723e','8f844a','567230','477243','668046'))),r,8)
    A.flush(name+' · 长覆羽轴',group,*pose)
    E.end(name+' · 尾屏眼斑',group,pose)
    F.end(name+' · 拖尾与游离羽支',group,pose)
