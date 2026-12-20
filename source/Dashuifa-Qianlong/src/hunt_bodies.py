"""One continuous cast skin for torso, shoulders, limbs, neck and skull."""
import numpy as np
from math import sin,cos,pi
from hunt_mesh import Field,grade,angles,vec,unit,X,Y,Z
from hunt_layout import mouths

def rig(at):
    st=at.s
    if st['kind']=='stag':
        org=vec((.787,0.,2.105))
        A=angles(-.509)
    else:org=vec(st['headpivot']);A=angles(st['pitch'])
    at.org=org;at.axes=A
    at.face=lambda u,v,w: org+vec((u,v,w))@A
    at.feet=[]
    at.big=st['kind']=='sea'
    at.deer=st['kind']=='stag'
    at.hand=(1 if st['index']%2 else -1)
    at.phase=(st['index']*2.399963+.55)%(2*pi)
    return at
def dog(at):
    rig(at)
    big=at.big
    phi=at.phase
    stride=sin(phi)*.062
    wind=cos(phi)*.038
    rise=at.s['headpivot'][2]-1.155
    def scale(x):return x*(1.14 if big else 1.)
    def twist(x):return .039*sin(phi)*max(0,min(1,(.45-x)/1.1))
    grade_x=grade([(-1.25,.0185),(-.76,.0166),(.474,.0106),(.648,.0061),(1.14,0)])
    grade_y=grade([(-.54,.0167),(-.127,.0083),(.127,.0167),(.54,0)])
    grade_z=grade([(-.18,.0124),(.147,.0167),(.996,.0112),(1.126,.0066),(1.68,0)])
    f=Field((grade_x,grade_y,grade_z));at.field=f
    def ribs(t,a,b,u,v,ra,rb):
        # Six successive ribs roll forward at the bottom of the chest.
        x=(t-.31*(b-v)-.55*(b-v)**2)
        env=np.exp(-((x-.049)/.207)**4-((b-v-.025)/.145)**2)
        return ra+.0042*env*np.cos(88*x+.27),rb
    profile=[
        (-.733,.01,.74,.01),(-.68,.077,.747,.115),(-.578,.14,.768,.161),
        (-.477,.164,.789,.18),(-.359,.139,.797,.159),(-.273,.121,.807,.15),
        (-.194,.127,.791,.166),(-.043,.16,.80,.207),(.113,.182,.809,.244),
        (.226,.18,.83,.265),(.354,.163,.861,.25),(.414,.138,.881,.209),
        (.493,.073,.905,.127),(.53,.009,.92,.016)]
    p=[(x,twist(x),z+rise*(x+.73)*.46,w*(1.21 if big else 1+.042*sin(phi)),h*(1.12 if big else 1)) for x,w,z,h in profile]
    f.loft(p,k=.026,deform=ribs)
    # Narrow between shoulder blades, widening again into the throat.
    p=[(.717,.35,0,.049,.047),(.827,.365,0,.152,.128),(.966,.413,0,.167,.143),
       (1.07,.466,0,.14,.123),(1.16,.529,0,.117,.105),(1.215,.562,0,.075,.082),(1.263,.597,0,.018,.022)]
    f.loft([(z+rise,x,y,scale(rx),scale(ry)) for z,x,y,rx,ry in p],axis=2,k=.057)
    # Pectoral muscles and paired deltoids. One humerus trails the other.
    for sign in (-1,1):
        phase=phi+(pi if sign<0 else 0)
        lead=sin(phase)
        lat=sign*scale(.127)
        flex=cos(phase)
        sh=vec((.311+.035*lead,lat,.91+.58*rise+.021*lead))
        elbow=vec((.216+.083*lead,.146*sign,.706+.54*rise+.084*lead+.028*flex))
        carpal=vec((.562+.095*lead,.151*sign+.026*wind,.705+rise+.18*lead+.08*flex))
        paw=vec((.774+.101*lead,(.133+.012*lead)*sign,.65+rise+.187*lead+.10*flex))
        if big:
            elbow+=vec((.063,.026*sign,-.046))
            carpal+=vec((.069,.053*sign,-.072))
            paw+=vec((.026,.062*sign,-.123))
        f.ball(sh,(scale(.122),scale(.095),.181),.043,angles(.401+.163*flex))
        f.ball(sh+vec((-.111,-.027*sign,.065)),(.16,scale(.074),.067),.041,angles(-.34+.064*lead))
        f.limb([sh,sh*.43+elbow*.57+.022*X,elbow],[scale(.096),scale(.085),scale(.054)],.031)
        f.limb([elbow,elbow*.69+carpal*.31,carpal,paw],
               [scale(.057),scale(.061),scale(.038),scale(.038)],.015)
        f.ball(carpal,(.054,.046,.047),.012)
        pad=unit(paw-carpal-.028*Z)
        f.ball(paw+.044*pad,(.075,scale(.056),.046),.014,angles(np.arcsin(pad[2])))
        f.ball((.323,.062*sign,.757+rise),(.125,scale(.077),.137),.033,angles(.21))
        at.feet.append((paw,unit(paw-carpal),sign,False))
        # The hock is lower and further back than the raised, forward knee.
        belly=twist(-.48)
        hip=vec((-.509,belly+sign*scale(.108),.761+.025*flex))
        knee=vec((-.402+.106*flex,sign*scale(.147)+belly,.493+.046*flex))
        hock=vec((-.718+.129*flex-.038*lead,sign*.145+belly,.282+.025*lead))
        hpad=vec((-.773+.187*flex+stride,sign*.146+belly,.047))
        if big:
            hpad[1]*=1.24;hock[1]*=1.23
        f.ball(hip+vec((-.008,.01*sign,-.086)),(.163,scale(.097),.228),.047,angles(.173+.255*flex))
        f.ball(hip+vec((-.057,-.019*sign,.05)),(.113,.076,.118),.046)
        f.limb([hip,hip*.4+knee*.6,knee],[.13,.108,.069],.03)
        f.limb([knee,knee*.68+hock*.32,hock],[.073,.082,.043],.016)
        f.capsule(hip-vec((.09,0,.13)),hock+vec((-.021,0,.026)),.061,.024,.018)
        # Thin back plane of the calf between the gastrocnemius and hock.
        for t in (.28,.52,.72):
            v=hip-vec((.09,0,.13))
            q=v*(1.-t)+(knee*.68+hock*.32)*t
            f.capsule(q,hock,.053,.028,.017)
        f.ball(hock,(.05,.039,.053),.012)
        f.capsule(hock,hpad,.036,.033,.016)
        f.ball(hpad+.024*X,(.085,.055,.049),.014)
        at.feet.append((hpad,X,sign,True))
    head(at)
    if big:
        # In the old plate the larger terminal creature has a massive folded tail.
        f.limb([(-.541,.0,.82),(-.744,.025,.754),(-.922,.05,.787),(-1.02,.04,.905)],
               [.177,.145,.125,.09],.055)
    return at

def buck(at):
    rig(at)
    ax=grade([(-1.21,.021),(-.85,.0182),(.445,.0137),(.719,.0082),(1.39,0)])
    ay=grade([(-.58,.019),(-.148,.0108),(.148,.019),(.58,0)])
    az=grade([(-.18,.014),(.18,.0208),(1.785,.0145),(1.91,.0083),(2.48,0)])
    f=Field((ax,ay,az));at.field=f
    def ribs(t,a,b,u,v,ra,rb):
        arc=t-.26*(b-v)-.24*(b-v)**2
        env=np.exp(-((arc-.036)/.353)**4-((b-v)/.241)**2)
        return ra+.0038*env*np.cos(69*arc+.27),rb
    f.loft([(-.922,0,1.335,.008,.012),(-.872,0,1.361,.123,.157),(-.775,.003,1.37,.207,.229),
            (-.647,.013,1.39,.25,.264),(-.502,.014,1.368,.232,.26),(-.34,.009,1.335,.212,.256),
            (-.257,.009,1.318,.222,.268),(-.074,.004,1.297,.257,.308),(.122,0,1.30,.276,.33),
            (.258,0,1.321,.281,.342),(.406,0,1.327,.278,.336),(.522,0,1.334,.25,.308),
            (.644,0,1.36,.182,.236),(.694,0,1.412,.069,.119),(.703,0,1.419,.012,.015)],.033,deform=ribs)
    f.loft([(1.133,.5,0,.071,.073),(1.247,.499,0,.184,.192),(1.414,.505,0,.261,.24),
            (1.546,.54,0,.265,.24),(1.669,.596,.0,.226,.195),(1.793,.618,.0,.182,.17),
            (1.928,.677,.0,.143,.149),(2.037,.724,0,.147,.143),(2.136,.748,0,.102,.115),
            (2.178,.757,0,.045,.062)],.082,axis=2)
    for s in (-1,1):
        # Four weight-bearing cloven feet. A contrapposto separates every leg.
        advance=.061*s
        front=(.506+advance*.42,s*.173,1.302)
        elbow=(.316+.045*s,s*.183,1.022)
        knee=(.485+advance,s*.146,.637-advance*.3)
        ankle=(.451+.154*s,s*.104,.197)
        hoof=(.508+.17*s,s*.106,.077)
        f.ball((.421,.179*s,1.34),(.173,.122,.295),.048,angles(.134))
        f.ball((.314,.177*s,1.474),(.19,.094,.108),.044,angles(-.52))
        f.limb([front,elbow],[.128,.088],.045)
        f.limb([elbow,(.417+advance,.168*s,.852),knee],[.082,.072,.048],.017)
        f.ball(knee,(.063,.052,.084),.021,angles(.15))
        f.limb([knee,(.458+.12*s,s*.131,.381),ankle,hoof],[.047,.039,.043,.039],.014)
        f.ball(ankle,(.061,.049,.058),.013)
        at.feet.append((vec(hoof),s,False))
        hip=(-.657,.139*s,1.383)
        knee=(-.417+.046*s,.189*s,.961)
        hock=(-.742-.113*s,s*.166,.58)
        ankle=(-.713-.175*s,s*.127,.188)
        hoof=(-.643-.177*s,s*.128,.072)
        f.ball((-.658,.139*s,1.267),(.215,.137,.301),.063,angles(.117+.048*s))
        f.ball((-.526,.145*s,1.149),(.174,.113,.25),.048,angles(.512))
        f.limb([hip,knee],[.166,.096],.04)
        f.limb([knee,(-.578-.021*s,.17*s,.824),hock],[.096,.101,.059],.023)
        f.capsule((-.704,.139*s,1.099),(-.761-.113*s,s*.163,.6),.074,.031,.019)
        f.ball(hock,(.063,.047,.081),.018)
        f.limb([hock,ankle,hoof],[.046,.04,.039],.012)
        f.ball(ankle,(.059,.049,.064),.014)
        at.feet.append((vec(hoof),s,True))
    head(at)
    for s in (-1,1):
        f.ball((.767,.101*s,2.221),(.070,.069,.093),.04)
    return at

def head(at):
    f,A,pt=at.field,at.axes,at.face
    u,v,w=A
    def ell(c,r,k=.014,cut=False,basis=None):
        f.ball(pt(*c),r,k,A if basis is None else basis,cut)
    def loft(rows,k=.015,wide=1.):
        f.loft([(x,y,z,b*wide,h) for x,y,z,b,h in rows],k,basis=A,org=at.org)
    if at.deer:
        loft([(-.159,0,.004,.016,.014),(-.127,0,.011,.093,.111),(-.078,0,.008,.132,.134),
              (.014,0,.0,.145,.156),(.086,0,-.005,.128,.151),(.164,0,-.014,.112,.138),
              (.21,0,-.018,.086,.112),(.281,0,-.028,.078,.09),(.373,0,-.041,.083,.081),
              (.406,0,-.045,.069,.063),(.423,0,-.044,.011,.014)],.038)
        ell((.383,0.,-.022),(.057,.085,.06),.021)
        ell((.304,0.,-.092),(.111,.075,.049),.019)
        for s in (-1,1):
            ell((.042,.072*s,-.05),(.109,.074,.109),.017)
            ell((.123,.11*s,.057),(.088,.044,.041),.019)
            f.capsule(pt(.103,.128*s,.021),pt(.257,.069*s,.009),.029,.014,.015)
    else:
        wide=(1.275 if at.big else 1+.043*cos(at.phase))
        loft([(-.158,0,.004,.013,.016),(-.133,0,.011,.076,.078),(-.082,0,.018,.109,.112),
              (-.004,0,.012,.119,.128),(.071,0,.019,.108,.12),(.127,0,.027,.095,.094),
              (.176,0,.037,.074,.063),(.244,0,.041,.065,.05),(.306,0,.046,.069,.051),
              (.345,0,.046,.058,.044),(.363,0,.045,.011,.01)],.033,wide)
        loft([(.029,0,-.059,.018,.031),(.081,0,-.079,.085,.054),(.118,0,-.091,.081,.047),
              (.198,0,-.104,.063,.032),(.27,0,-.109,.055,.029),(.313,0,-.108,.047,.027),
              (.334,0,-.105,.012,.011)],.013,wide*.93)
        for s in (-1,1):
            ell((.042,.067*s*wide,-.026),(.103,.061*wide,.092),.021)
            ell((.106,.083*s*wide,.068),(.076,.033*wide,.033),.017)
            ell((.26,.042*s*wide,.025),(.069,.027*wide,.039),.017)
        loft([(.111,0,-.042,.039,.05),(.16,0,-.047,.059,.053),(.197,0,-.046,.051,.047),
              (.238,0,-.043,.042,.041),(.271,0,-.039,.03,.037),(.302,0,-.031,.017,.024)],.011,wide)
        f.capsule(pt(.113,0,-.036),pt(.455,0,-.041),.0235,.031,.0035,cut=True)
        if at.big:
            ell((.315,0,.047),(.081,.095,.069),.018)
            ell((.097,0,.091),(.093,.122,.077),.023)
            for s in (-1,1):ell((.197,.087*s,.039),(.078,.048,.064),.018)
    # Recessed tear glands and orbital cavities cut directly into the skull.
    at.orbits=[]
    for s in (-1,1):
        if at.deer:a,b,h,r,beta=.149,.137,.025,.0338,.334
        elif at.big:a,b,h,r,beta=.122,.126,.041,.031,.517
        else:a,b,h,r,beta=.115,.103,.04,.0226,.534
        n=unit(v*s*cos(beta)+u*sin(beta)+w*.081)
        l=unit(u-(u@n)*n);d=unit(np.cross(l,n)*s)
        p=pt(a,b*s,h)
        c,ok=f.hit([p],n,.10)
        assert ok[0],('missing eye',at.s['id'],s)
        c=c[0]
        f.ball(c+n*.257*r,(1.394*r,.922*r,.912*r),r*.411,np.array((l,d,n)),cut=True)
        at.orbits.append((s,c,n,l,d,r))
