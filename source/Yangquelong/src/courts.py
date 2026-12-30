"""Garden floor, parterres, a cut-stone bridge and the canal. Both plates share this courtyard."""
from math import *
import random,bpy,numpy as np
import craft as C, planting, rocks, carver as F
from craft import Batch,curve,circle,ellipse
from layout import *
G='04　西园 · 花坛与庭树'
E='05　东水院 · 石桥'
B='06　园墙与林地'
rng=random.Random(1560)
def flag(r):return 'slate'+str(r.randrange(5))
def paving():
    b=Batch('joint')
    for a,h in [(-72,16),(23.4,79)]:
        b.box(0,(a+h)/2,-.524,138,h-a, .895,'lawn')
    b.box(0,-1.85,-.127,28,25,.205,'joint')
    for j in range(-18,14):
        y=(j+.5)*.790
        for i in range(-14,14):
            x=(i+.5)*.963
            if abs(x)<1.92:continue
            if abs(x)<7.52 and -.45-3.4<y<3.5:continue
            if y< -9.45 and abs(x)<8.20:continue
            b.box(x,y,-.043,.957,.784,.085,flag(rng),.011)
    # alternating stone borders and pale central pavers seen through the two doors
    for a,c in [(-55,-9.48),(-9.48,10.27),(10.27,16.02),(23.38,62)]:
        n=ceil((c-a)/.6);dy=(c-a)/n
        b.box(0,(a+c)/2,-.124,3.852 if a==-9.48 else 4.72,c-a,.212,'joint')
        for j in range(n):
            y=a+dy*(j+.5)
            for s in (-1,1):
                for x,w,key in [(.594,1.188,flag(rng) if a<0 else ('edge'if (s+j)%3 else 'slateRim')),(1.233,.09,'edge'),(1.534,.512,'slateDark'),(1.858,.136,'slateRim')]:
                    b.box(s*x,y,-.038,w-.005,dy-.005,.079,key,.006)
                if a!=-9.48:
                    b.box(s*2.142,y,-.063,.428,dy-.006,.122,'grey')
                    for k in range(2):
                        u=y+dy*(k-.5)*.5
                        b.plan([(s*1.344,u),(s*1.531,u+.126),(s*1.711,u),(s*1.531,u-.126)],.001,.003,'slateRim')
    for s in (-1,1):
        for j in range(6):
            for k in range(8):
                b.box(s*(1.926+.792*(k+.5)),-9.48-.79*(j+.5),-.046,.785,.785,.09,flag(rng))
    b.flush('甬道 · 石片拼花',G,bevel=.004,segments=2)
    b=Batch('stone')
    for j in range(12):
        r=2.62+.426*j
        n=ceil(pi*(r+.228)/.34)
        for i in range(n):
            a=pi*i/n+.00051;d=pi*(i+1)/n-.00051
            pts=[(v*cos(t),-9.50-v*sin(t))for t,v in [(a,r),(d,r),(d,r+.421),(a,r+.421)]]
            if min(abs(v[0])for v in pts)<1.934:continue
            b.plan(pts,-.042,.045,'slateDark'if j in [1,9]else flag(rng))
    b.flush('庭前 · 半月墁地',G,bevel=.003)
def bridge():
    # pinched stone bridge with a low arch, flared out over water at the ends
    b=Batch('stone')
    def width(t):return 1.963+(.52*((2*t-1)**2))
    def crown(t):return -.01+.157*sin(pi*t)**2
    def edge(t):return 15.78+7.786*t
    for i in range(44):
        t=i/44;u=(i+1)/44;w=width(t);v=width(u)
        p=[(-w,edge(t)),(w,edge(t)),(v,edge(u)),(-v,edge(u))]
        b.plan(p,-.476,.393,'edge')
        for s in [-1,1]:
            b.skin([[(s*k*width(q),edge(q),crown(q)+dz)for k,dz in [(0,-.124),(.997,-.124),(.997,0.),(0,0.)]]for q in (t+.00024,u-.00024)],'edge' if i%6==0 else flag(rng),False,flip=s>0)
    b.flush('卧波 · 桥面与地栿',E,bevel=.004)
    b=Batch('light')
    for s in (-1,1):
        def locus(t,h=0):return (s*(width(t)-.16),edge(t),crown(t)+h)
        for z,r,col in [(.11,.108,'edge'),(.204,.035,'light'),(.936,.046,'edge'),(1.005,.074,'light')]:
            b.pipe([locus(i/120,z)for i in range(121)],r,col,14)
        for i in range(41):
            t=i/40;x,y,z=locus(t)
            if i%10==0:
                b.square_profile(x,y,[(z+h,w,w)for h,w in [(0,.373),(.17,.373),(.217,.296),(.27,.25),(.94,.25),(1.019,.31),(1.083,.353),(1.159,.338)]],'stone')
                b.turn(x,y,[(z+h,r)for h,r in [(1.15,.132),(1.19,.138),(1.25,.071),(1.38,.122),(1.462,.09),(1.55,.024)]],'light',32)
                b.bead(x,y,z+1.555,.052,'gilt',rz=.079)
            elif i%10 not in (1,9):
                b.turn(x,y,[(z+h,r)for h,r in [(.142,.069),(.272,.081),(.32,.063),(.34,.045),(.396,.041),(.449,.083),(.536,.081),(.723,.038),(.795,.043),(.829,.063),(.934,.052)]],'stone',16)
    b.flush('望柱 · 曲栏与瓶式栏杆',E)
    b=Batch()
    b.box(0,19.69,-.93,116,8.70,1.177,'water')
    b.box(0,19.66,-1.622,112,10.,.24,'cliff')
    b.flush('东渠 · 双向细波',E)
    mat=rocks.mineral()
    with np.load(ART/'Limestone.npz') as data:me=[rocks.mesh(data,k,mat)for k in range(6)]
    for s in (-1,1):
        for j in range(88):
            x=3+j*.649
            for y in (15.935,23.432):
                z=rng.uniform(-.82,-.61)
                ob=bpy.data.objects.new('湖岸 · 卧石',rng.choice(me))
                C.layer(E).objects.link(ob)
                C.place(ob,(s*x,y+rng.uniform(-.19,.19),z),rng.uniform(-pi,pi),(rng.uniform(.31,.50),rng.uniform(.27,.53),rng.uniform(.18,.265)))
        for j in range(14):
            x=s*rng.uniform(12.6,18.6);y=rng.uniform(9.4,13.8)
            ob=bpy.data.objects.new('东庭 · 叠石',rng.choice(me));C.layer(E).objects.link(ob)
            C.place(ob,(x,y,-.18),rng.uniform(-pi,pi),(rng.uniform(.84,1.52),rng.uniform(.67,1.12),rng.uniform(.47,1.39)))
def build():
    paving();bridge();gardens();enclosure();finish();understory()
def gardens():
    leaf=planting.twig_material(1.028,.29);cache={}
    def tree(form,x,y,h,d=0.,z=-.057,layer=G):
        if form not in cache:cache[form]=planting.load_mesh(form,leaf)
        ob=bpy.data.objects.new('庭柏' if form.startswith('garden')else'林木 · '+form,cache[form]);C.layer(layer).objects.link(ob)
        C.place(ob,(x,y,z),rng.random()*tau,(d or h,d or h,h))
    # Beds echo the narrow volutes engraved on the west print.
    for side in (-1,1):
        for j in range(3):
            y=-21.1-j*9.42
            b=Batch()
            b.box(10.4,y,-.066,14.85,9.08,.088,'moss',.597,7)
            for a in (-1,1):
                b.box(10.4,y+4.59*a,-.005,14.76,.14,.154,'edge',.04)
                b.box(10.4+7.42*a,y,-.005,.141,9.195,.15,'edge',.04)
            if j==0:
                for x in (6.441,14.367):
                    for s in (-1,1):
                        t=[i*1.758*pi/118 for i in range(119)]
                        p=[(x+s*(.398+.356*u)*cos(u),(.398+.38*u)*sin(u),.09)for u in t]
                        b.pipe(p,.109,'leaf',9)
                        b.pipe([(u,v,.166)for u,v,_ in p],.056,'moss',7)
                        for u,v,w in p[::3]:
                            b.bead(u,v,w+.118,.105,rng.choice(['moss','leaf','leaf']),ry=.134,rz=rng.uniform(.061,.102),n=8,m=5)
                    b.ring(x,0,.115,2.964,.095,'leaf',96,8)
                    for n in range(12):
                        a=n*pi/6
                        for m in range(8):
                            u=x+2.707*cos(a)+rng.uniform(-.148,.148);v=2.707*sin(a)+rng.uniform(-.148,.148)
                            z=rng.uniform(.217,.407)
                            b.pipe([(u,v,.015),(u+.02,v,z)],.009,'leaf',5)
                            for k in range(5):
                                t=tau*k/5
                                b.bead(u+.02+.038*cos(t),v+.038*sin(t),z,.031,'ivory' if n%3 else 'honey',rz=.021,n=7,m=5)
                # vines and flowers are in bed-local Y
                for k,(u,v,w)in enumerate(b.v):
                    if abs(v)<7:b.v[k]=(u,v+y,w)
            if side<0:
                b.v[:]=[(-x,y,z)for x,y,z in b.v]
                b.f[:]=[row[::-1] for row in b.f]
            b.flush('卷草花畦 · '+str(j+1),G)
            for x in [5.83,10.43,16.763]:
                for v in (-3.847,3.867):
                    tree('garden'+str(rng.randrange(4)),side*x,y+v,rng.uniform(.917,1.083),rng.uniform(.94,1.18),.023)
        for k in range(4):
            tree('garden'+str(k),side*([2.99,5.93,8.74,11.16][k]),13.396+(.53 if k%2 else -.04),.72+rng.uniform(-.08,.03),.84,-.068,E)
        for j in range(7):
            tree('elm'+str(j%3),side*rng.uniform(16.,21.07),10.4+rng.uniform(-2.2,4.22),rng.uniform(.78,1.24),layer=E)
        for j in range(25):
            y=-42+2.15*j+rng.uniform(-.5,.5)
            tree(rng.choice(['woods0','woods1','elm2','grove0','grove1','slope0']),side*rng.uniform(21,29.65),y,rng.uniform(.835,1.74),layer=B)
        for j in range(19):
            tree(rng.choice(['woods0','woods1','grove0','grove1','slope0']),side*rng.uniform(7,31),rng.uniform(25,39),rng.uniform(.815,1.49),layer=B)
        for j in range(36):
            tree(rng.choice(['woods0','woods1','grove1','grove0']),side*rng.uniform(.125,44),rng.uniform(-66,-54),rng.uniform(.81,1.862),layer=B)
            tree(rng.choice(['woods0','woods1','grove1','grove0']),side*rng.uniform(.125,44),rng.uniform(49,67),rng.uniform(.97,1.89),layer=B)

def enclosure():
    # Repeated compartments on the perimeter, decorated towards both courtyards.
    b=Batch('plaster')
    b.box(0,0,2.,3.45,.401,4.15,'plaster')
    for z,h,d,key in [(.163,.472,.512,'foot'),(.494,.15,.587,'edge'),(3.794,.174,.606,'light'),(3.951,.149,.734,'grey3'),(4.094,.162,.962,'tile')]:
        b.box(0,0,z,3.451,d,h,key)
    for j in range(-9,10):
        x=j*3.45/19
        b.pipe([(x,-.539,4.106),(x,0,4.321),(x,.54,4.106)],.081,'blue',10)
    for s in (0,pi):
        i=len(b.v)
        F.panel(b,0,-.196,2.157,2.592,2.697,'shadow','light','edge',False)
        F.base_pilaster(b,-1.615,-.204,.41,.225,3.293,.17,'stone','edge','plaster',False)
        F.flower(b,0,-.294,2.158,.329,'ivory','gilt')
        for r in (.544,.612):b.pipe(ellipse(0,-.281,2.158,r,1.18*r,56),.031,'stone',9,True)
        for k in (-1,1):
            F.scroll(b,0,-.289,2.158+k*.801,.223,k,'light',angle=k*pi*.5)
        if s:b.xy_transform(i,s)
    o=b.flush('院墙 · 嵌池浮花',B,(12.053,3.887,-.056),bevel=.005)
    for s in (-1,1):
        for i in range(10):
            if not(i==0 and s==1):C.copy(o,B,'院墙 · 花格',(s*(12.053+3.45*i),3.887,-.056))
        for i in range(12):
            if s<0 and i<4:continue
            C.copy(o,B,'院墙 · 转折',(21.15,2.16,-.056) if i==0 else (s*21.15,2.16-3.45*i,-.056),pi/2)
    # side lodge north of the axial path, after the west view
    b=Batch();x=-16.36;y=-4.36
    b.box(x,y,2.497,9.36,6.94,5.121,'plaster')
    for z,w,d,h,k in [(.264,9.87,7.653,.611,'brick'),(.687,9.72,7.56,.26,'edge'),(4.831,9.79,7.28,.24,'ink'),(5.018,10.118,7.64,.168,'red')]:
        b.box(x,y,z,w,d,h,k)
    for s in (-1,1):
        for t in (-1,1):
            F.turned_column(b,x+s*4.59,y+t*3.477,.756,.138,4.16,'foot','red','jade','honey')
    b.flush('西院 · 北配房',B,bevel=.019)
    b=Batch('ink')
    b.box(0,0,2.73,1.906,.154,2.626,'walnut')
    b.box(0,-.088,2.73,1.78,.056,2.424,'ink')
    for i in range(3):
        for j in range(4):
            u=(i-1)*.542;z=2.73+(j-1.5)*.553
            for r in [.166,.196]:
                b.pipe(ellipse(u,-.147,z,r,r,8,pi/8),.018,'oak',8,True)
            for k in range(8):
                t=tau*k/8
                b.pipe([(u+.18*cos(t),-.143,z+.18*sin(t)),(u+.275*cos(t)/max(abs(cos(t)),abs(sin(t))),-.143,z+.275*sin(t)/max(abs(cos(t)),abs(sin(t))))],.021,'walnut',7)
    F.stair_frame(b,0,-.18,2.73,1.812,2.422,.101,'stone',.123)
    b.box(0,-.14,1.388,2.163,.316,.201,'edge')
    F.shell(b,0,-.114,3.972,.30)
    o=b.flush('八角如意 · 枋窗',B,(x,y-3.483,0),bevel=.005)
    for s in (-1,1):
        for k in (-1,0,1):
            if k or s==1:C.copy(o,B,'槛窗',(x+2.688*k,y+s*3.483,0),pi if s>0 else 0)
        for k in (-1,1):C.copy(o,B,'次间窗',(x+s*4.683,y+k*1.416,0),s*pi/2)
    b=Batch('tile')
    def roof(t,u,s):
        # curved hip planes with lifted corners
        d=4.157*t;r=1.232+d
        h=7.469-3.556*t+1.248*t*t+.429*t**3*abs(u)**5
        return x+r*u,y+s*d,h
    for s in [-1,1]:
        for i in range(-32,33):
            w=i/32.
            b.pipe([roof(j/19,w,s)for j in range(20)],.059,'blue' if i%3 else 'jade',10)
        rows=[[roof(max(j/16,.0003),k/16,s)for k in range(-16,17)]for j in range(17)]
        b.skin(rows,'tile',True,False,False,False,flip=s<0)
        for side in [-1,1]:
            b.pipe([roof(i/33,side,s)for i in range(34)],.134,'jade',16)
        b.pipe([roof(1,i/33,s) for i in range(-33,34)],.104,'ink',16)
        def shoulder(t,u):
            r=1.232+4.157*t
            return x+s*r,y+4.157*t*u,7.469-3.556*t+1.248*t*t+.429*t**3*(abs(u)**5+1-abs(u)**5)
        b.skin([[shoulder(max(j/26,.0004),k/22)for k in range(-22,23)]for j in range(27)],'tile',True,False,False,False,flip=s>0)
        for k in range(-24,25):
            b.pipe([shoulder(i/20,k/24)for i in range(21)],.062,'blue',9)
        b.pipe([shoulder(1,i/33)for i in range(-33,34)],.085,'walnut',14)
    b.pipe([(x-1.381,y,7.504),(x+1.381,y,7.504)],.165,'blue',24)
    b.flush('四角翼起 · 北配房',B)
    # East bank low gallery rails
    b=Batch()
    for i in range(5):
        x=1.75*(i-2)/5
        b.turn(x,0,[(.11,.096),(.24,.092),(.271,.061),(.462,.118),(.563,.084),(.756,.048),(.864,.065),(.969,.091)],'light',24)
    for z,d,h,key in [(.076,.313,.238,'foot'),(.205,.276,.084,'edge'),(.935,.301,.104,'stone'),(1.024,.356,.089,'edge')]:
        b.box(0,0,z,1.75,d,h,key)
    b.box(.875,0,.533,.332,.334,1.135,'stone')
    b.box(.875,0,1.122,.409,.408,.132,'light')
    b.turn(.875,0,[(1.17,.115),(1.246,.116),(1.285,.079),(1.398,.18),(1.474,.169),(1.552,.093),(1.76,.032)],'ivory',24)
    o=b.flush('东院 · 瓶式矮栏',E,(10.28,8.858,0),bevel=.006)
    for s in (-1,1):
        for k in range(6):
            if s==-1 or k:C.copy(o,E,'东院 · 曲折矮栏',(s*(10.28+1.75*k),8.858,0),pi if s<0 else 0)

def finish():
    # Terminate each vista in an offset belt of old elms and the return of the garden wall.
    # The landscape stops there. The next palace has its own site model.
    leaf=next(m for m in bpy.data.materials if '山林与树篱' in m.name)
    meshes=[bpy.data.meshes['苗圃 · '+t]for t in ('woods0','elm0','woods1','elm2','grove1','elm1')]
    for s in (-1,1):
        for i in range(48):
            j=rng.randrange(len(meshes)); x=(i-23.5)*1.53+rng.uniform(-.8,.8)
            span=rng.uniform(1.04,1.562)
            o=bpy.data.objects.new('夹道 · 借景林',meshes[j]);C.layer(B).objects.link(o)
            C.place(o,(x,s*(rng.uniform(43,48)if abs(x)>8. else rng.uniform(46,49)),-.06),rng.random()*tau,span)
        proto=next(o for o in bpy.data.objects if o.name.startswith('院墙 · 嵌池浮花'))
        for n in range(-7,8):
            C.copy(proto,B,'缭垣 · 回折',(n*3.45,s*51.1,-.09),0 if s==1 else pi)
        for n in range(8):
            width=1.15+.4*rng.random();u=-7.4+2.13*n
            o=bpy.data.objects.new('丛林 · 远梢',meshes[n%6]);C.layer(B).objects.link(o)
            C.place(o,(u,s*59.68,-.091),rng.random()*tau,(width,width,1.778))
    # Dressing on the otherwise invisible garden side of the high masonry parapet
    b=Batch()
    for s in (-1,1):
        for k in range(4):
            x=s*(1.213+k*2.497)
            F.panel(b,x,3.482,8.646,2.12,.828,'plaster','stone','edge',False)
            F.flower(b,x,3.356,8.641,.202,'light','gilt')
            for d in (-1,1):F.scroll(b,x+.404*d,3.364,8.66,.152,d,'ivory')
        for x in [8.145,9.962]:
            F.base_pilaster(b,s*x,3.495,.01,.321,8.106,.236,finely=False)
        F.panel(b,s*9.066,3.487,4.827,1.261,4.883,'shadow','stone','ivory')
        for z in [.32,.51,7.633,7.808]:
            b.box(s*8.986,3.409,z,2.438,.262,.148,'edge')
    for z,h,d,k in [(8.097,.137,.222,'edge'),(8.206,.067,.314,'light'),(9.007,.086,.25,'edge'),(9.139,.166,.392,'light')]:
        b.box(0,3.506,z,20.541,d,h,k)
    b.flush('背檐 · 压顶花板与护墙',B,bevel=.006)
    # Deliberately distinct ground cover along the water and at the base of the topiary.
    b=Batch()
    for i in range(241):
        ang=rng.random()*tau
        for j in range(10):
            a=ang+j*2.404;r=.008+rng.random()*.031;h=.039+rng.random()**2*.136
            x=.047*cos(ang)+r*cos(a)+rng.random()*1.92-.96
            y=.037*sin(ang)+r*sin(a)+rng.random()*.405-.2
            col=rng.choice(['moss','leaf','leaf','lawn'])
            rows=[]
            for v in [0,.32,.61,.84,1]:
                w=.0038*(1.07-v**3)
                cx=x+h*.61*v*v*cos(a);cy=y+h*.61*v*v*sin(a)
                rows.append([(cx+t*w*cos(a+pi/2),cy+t*w*sin(a+pi/2),h*(v-.186*v**3)+.001*(1-abs(t)))for t in [-1,0,1]])
            b.skin(rows,col,True,False,False,False)
    p=b.flush('岸芷 · 细叶',E,(4.12,15.66,-.094))
    for s in [-1,1]:
        for i in range(14):
            for y in [15.35,23.81]:
                C.copy(p,E,'溪边草',(s*(3.65+i*1.91),y+rng.uniform(-.15,.15),-.086),rng.uniform(-.14,.14),(1.2,1.9,rng.uniform(1.35,2.53)))
        for i in range(13):
            C.copy(p,G,'沿阶草',(s*3.123,-17.48-1.904*i,.017),pi*.5+rng.uniform(-.049,.049),(.99,.87,.93))
    # visually close gaps between the raised entry pavement, slope and first parterre
    b=Batch('edge')
    for s in (-1,1):
        b.box(8.01*s,-14.28,-.064,11.28,.146,.119,'foot')
        b.box(13.57*s,-1.56,-.037,.178,25.5,.084,'foot')
        b.box(8.025*s,11.112,-.051,11.39,.185,.119,'edge')
    b.flush('收口 · 地牙石',G,bevel=.009)
def understory():
    # Upright leaves, low buds and dry seedheads share geometry in small clumps.
    from palette import micro
    micro('bud','芽　新绿','8eac53',.556,None,.062,.158,.000136)
    micro('reed','叶　菖蒲','436334',.594,None,.035,.3,.000162)
    micro('sedge','叶　碧浪','748749',.527,None,.071,.246,.000179)
    micro('blossom','花　海棠粉','e4a78f',.554,None,.021,.23,.000045)
    local=random.Random(23011)
    def tuft(n):
        b=Batch()
        for i in range(76):
            a=i*2.398+local.random()*.52
            rr=.102*sqrt(local.random())
            x=rr*cos(a);y=rr*sin(a)
            length=local.uniform(.18,.421)
            radius=local.uniform(.069,.279)
            w=local.uniform(.008,.019)
            rows=[]
            for j in range(8):
                t=j/7
                q=radius*t**1.462
                z=length*t-radius*.854*t**2.913
                du=w*(.03+sin((t*.84+.159)*pi)**.662)
                sign=a+.303*t
                rows.append([(x+cos(a)*q+sin(sign)*du*k,y+sin(a)*q-cos(sign)*du*k,z+du*(1.-abs(k))*.367) for k in (-1.,0.,1.)])
            b.skin(rows,local.choice(['sedge','reed','reed','bud']),True,False,False,False)
        if n==1:
            for j in range(7):
                t=tau*j/7
                x=cos(t)*.151;y=sin(t)*.151;z=.254+local.random()*.167
                b.pipe([(0,0,.013),(.5*x,.5*y,z*.79),(x,y,z)],.0047,'reed',6)
                for i in range(7):
                    a=i*tau/7;u=x+.026*cos(a);v=y+.026*sin(a)
                    b.bead(u,v,z,.024,'blossom'if j%3 else 'ivory',ry=.022,rz=.012,tilt=.47*cos(a),n=8,m=5)
                b.bead(x,y,z,.016,'honey',n=9,m=6)
        return b.flush(('菖蒲','庭前小花')[n],E,(12+n,14,-.09))
    p,q=tuft(0),tuft(1)
    def cluster(x,y,z,scale,group,count=1):
        for j in range(count):
            a=j*2.4
            C.copy(q if j%4==1 else p,group,'低植 · 丛叶',(x+.273*j*cos(a),y+.141*j*sin(a),z),local.random()*tau,scale*local.uniform(.71,1.32))
    for s in (-1,1):
        # Keep the full front aisle open for the birds. Plant the back corners and drinker.
        for x,y,h in [(2.46,1.28,.93),(2.694,.97,.71),(5.41,1.675,1.39),(6.95,2.585,1.42),(6.988,-2.388,1.085),(3.94,2.53,1.7)]:
            cluster(s*x,y,.008,h,'03　穿堂 · 雀室',3)
        for i in range(15):
            cluster(s*(3.05+i*.847),local.uniform(14.74,15.3),-.097,.947,E,2)
            cluster(s*(3.05+i*.847),local.uniform(23.89,24.447),-.094,.94,E,2)
        for j in range(3):
            for v in (-3.417,3.489):
                for x in (5.83,10.43,16.763):
                    cluster(s*(x-.34),-21.1-j*9.42+v,.014,.687,G,3)
        for j in range(12):
            cluster(s*(2.99+local.random()*.39),24.3+j*.766,-.093,.839,E,2)
    # Lightly scattered dry leaves sit on top of the pavers.
    b=Batch('sedge')
    for j in range(429):
        y=local.choice([local.uniform(-38,-11.15),local.uniform(24,33.6),local.uniform(7.92,10.17)])
        x=local.choice([-1.,1.])*local.uniform(.46,1.91)
        pos=.006+local.uniform(.0,.002)
        l=local.uniform(.028,.068);a=local.uniform(0,tau)
        rows=[]
        for k in range(6):
            t=k/5;v=l*t;w=l*(.009+.267*sin(t*pi)**.839)
            rows.append([(x+cos(a)*v+sin(a)*q*w,y+sin(a)*v-cos(a)*q*w,pos+.005*t*t+.002*q*q) for q in [-1.,0.,1.]])
        b.skin(rows,local.choice(['sedge','moss','leaf','oak']),True,False,False,False)
    b.flush('风落 · 细叶',G)
