"""Animation for the three courts of water at the Great Fountain.
World space is south, east, up. Positive V in the working plan points north.
The water has a constant supply. The stage directions are not a time clock.
"""
import bpy, json, math, random
from math import sin,cos,sqrt,pi,tau
from mathutils import Vector as V
import numpy as np
import common as g, lookdev, niche, ponds, towers
from hydraulics import Threads, Drops, G, prng, U, mode, objmesh, spray_network
from hunt_layout import estimate, stations
from craft import local
POOL=g.POOL_Z
nfall=V((0,0,-G*.5))
records=[];hits={0:[],-1:[],1:[]}
def where(p,v,t):return V(p)+V(v)*t+nfall*t*t
def reached(p,v,z=POOL):return (v[2]+sqrt(v[2]**2+2*G*(p[2]-z)))/G
def point(t):return [round(x,7)for x in t]
def store(name,a,v,life,r,kind,**kw):
    end=where(a,v,life)
    mid=where(a,v,min(max(0.,v.z/G),life))
    rec=dict(id=name,source=point(a),velocity=point(v),duration=life,radius=r,
             apex=point(mid),impact=point(end),target=kind)
    rec.update(kw);records.append(rec)
def mark(p,s=0,k=1):
    hits[s].append((p[0],p[1],k))
def physical(jet,drops,p,v,stop,r,mult=1.0,n=100,shred=.63,sides=9,feathers=3,hero=False):
    """Advection along the free path until the first hard contact.
    Fall-off at the end of broken jets is modelled as hundreds of droplets."""
    p=V(p);v=V(v)
    guide=V((-v.y,v.x,0)).normalized()
    tangent=guide.cross(v).normalized()
    speed=v.length
    def pos(t):return where(p,v,t)
    def vel(t):return v+2*t*nfall
    def diameter(t):
        q=t/stop
        return min(1.634,sqrt(speed/max(vel(t).length,.133)))*(1.+q*mult*(.081*cos(42*q)+.096*sin(59*q)+.047*cos(91*q)))
    def pulse(t):
        return r*max(.14,diameter(t))*(.993-.099*(t/stop)**2)
    limit=stop*min(1.,shred+.369)
    nPts=int(min(114,max(24,90*limit)))
    if hero:
        nPts=max(94,min(216,round(speed*limit/.031)))
    t=np.linspace(0.,limit,nPts).tolist()
    radii=[pulse(f)*(.07+.93*min(1,(limit-f)*11/limit)if limit<stop else 1.)for f in t]
    if hero:
        radii=[value*(1-.248*(f/limit)**.91+.117*min(1,f*4/limit)*sin(41.4*f/limit+1.824))for f,value in zip(t,radii)]
    jet.add([pos(f) for f in t],radii,g.jet,sides,t,fluct=mult,guide=guide,wave=max(1.9,3.371*limit),surface=hero)
    for i in range(feathers):
        t0=U(.104,.514)*limit
        t1=U(.713,1)*limit
        a=U(0,tau)
        spread=U(.118,.604)*mult
        def line(t):
            R=cos(a)*guide+sin(a)*guide.cross(vel(t)).normalized()
            return pos(t)+R*pulse(t)*(.681+spread*(t-t0)/(t1-t0)*2.13)
        tt=np.linspace(t0,t1,24).tolist()
        jet.add([line(f) for f in tt],[max(.00043,.267*pulse(f)*max(0,sin(pi*(f-t0)/(t1-t0)))**.70)for f in tt],
                g.lace if i%3==0 else g.film,6,tt,fluct=2.15,flat=1.36,guide=guide,wave=2.723)
    for i in range(n):
        age=U(.082,1.)
        if i%3==0 or limit<stop:age=U(.43,.997)
        t=limit*age
        a=U(0,tau)
        rim=cos(a)*guide+sin(a)*guide.cross(vel(t)).normalized()
        x=pos(t)+rim*pulse(t)*U(.43,1.38)
        spraySpeed=mult*U(.017,.604)**1.468
        w=vel(t)+rim*spraySpeed+V((U(-.022,.022),U(-.022,.022),U(-.109,.087)))
        life=max(.015,(stop-t)*U(.48,1.016))
        drops.add(x,w,life,U(.084,.321)*r,U(1.52,4.72),t)
    if hero:
        # A private deterministic sequence avoids perturbing the flow of the lotus sprays.
        state=prng.getstate()
        prng.seed(round((p.x*2719+p.y*4519+p.z*8392+v.x)*101.))
        for j in range(11):
            f0=limit*(.048+U(0,.843))
            span=min(limit-f0,limit*U(.098,.292))
            theta=U(-pi,pi)
            width=U(.121,.212)
            roll=U(-1.371,1.915)
            scale=U(1.184,2.041)
            tlist=[];knots=[];rr=[]
            for k in range(18):
                q=k/17;h=f0+q*span;a=theta+roll*q+.254*sin(pi*q*1.65+theta)
                rhat=cos(a)*guide+sin(a)*guide.cross(vel(h)).normalized()
                offset=.697+q*scale*min(1.,.09+1.52*h/stop)
                tlist.append(h)
                knots.append(pos(h)+rhat*pulse(h)*offset)
                rr.append(r*width*(.039+max(0.,sin(pi*q))**.574)*(.918+.205*cos(33*q+theta)))
            jet.add(knots,rr,g.film if j%4 else g.lace,6,tlist,fluct=1.147,flat=1.29,guide=guide,wave=1.42)
        for i in range(176):
            age=.062+.9*U(0.,1.)**.867;h=limit*age
            a=U(0,tau);rim=cos(a)*guide+sin(a)*guide.cross(vel(h)).normalized()
            w=vel(h)*U(.965,1.014)+rim*U(.096,1.041)*(.252+age)
            life=min(.985*(stop-h),U(.06,.235))
            drops.add(pos(h)+rim*pulse(h)*U(.736,2.017),w,life,r*U(.066,.221),U(1.871,4.814),h)
        prng.setstate(state)
def game(network):
    contacts=json.loads((g.ROOT/'docs/contacts.json').read_text(encoding='utf-8-sig'))
    data=[estimate(station)for station in stations()]
    ledger=json.loads((g.ROOT/'docs/outlets.json').read_text(encoding='utf-8-sig'))
    for it,it0 in zip(data,ledger):
        assert it['id']==it0['id']and np.max(np.abs(np.array(it['jets'])-it0['jets']))<1.e-7
        key=it['id'];nm=it['name']
        drops=Drops();jet=Threads()
        if key=='D01':
            g.group('W01　八道角泉 · 鹿角分水')
            for j,(a,vec)in enumerate(zip(it['jets'],it['axes'])):
                v=V(vec).normalized()*[6.7,6.1,6.9,7.1][j%4]
                t=reached(a,v);b=where(a,v,t)
                store('D01-%02d'%(j+1),a,v,t,.0103,'pool')
                mark(b,0,.91)
                physical(jet,drops,a,v,t,.0103,1.16,223,.687,10,4,hero=True)
                drops.splash(b,132,1.04,.172,.0062,foot=.075)
        else:
            g.group('W02　十犬射鹿'if int(key[1:])<12 else'W03　双兽回首')
            a=V(it['jets'][0]);v=V(it['velocity'])
            c=contacts[key];t=c['time'];b=where(a,v,t)
            assert (V(c['point'])-b).length<.00003
            r=.0146 if int(key[1:])<12 else .0174
            store(key,a,v,t,r,'D01',mesh=c['mesh'])
            physical(jet,drops,a,v,t,r,.891 if t<.5 else 1.18,111,.722,12,3,hero=True)
            # The bronze coat diverts the impact. Run-off detaches below the belly.
            back=V((-v.x,-v.y,0)).normalized()
            for j in range(132):
                u=back*U(.53,2.45)+V((U(-.733,.717),U(-.736,.72),U(-.886,2.18)))
                drops.add(b+back*U(.001,.031),u,U(.071,.472),U(.0016,.0079),U(1.12,3.17))
            x=V((b.x,b.y,.185))+back*.301
            drops.splash(x,21,.47,.079,.0052,foot=.159);mark(x,0,.236)
        main=jet.finish(key+' · '+nm+' · 变截面射流')
        main['源口']=key;main['支数']=len(it['jets'])
        drops.emit(key+' · '+nm+' · 飞沫',network)
def stonefish(network):
    g.group('W04　池北石鱼 · 两道前弧')
    jet=Threads();drops=Drops()
    for s in (-1,1):
        v0=17.84
        a=V(local(s*(8.594-.629*sin(.36)),v0-.629*cos(.36),ponds.bed(v0)-.028+.211))
        v=V((4.94*cos(.36),-s*4.94*sin(.36),1.013))
        t=reached(a,v);b=where(a,v,t)
        store('P03-'+('W' if s<0 else 'E'),a,v,t,.0531,'pool')
        mark(b,0,1.54)
        physical(jet,drops,a,v,t,.0531,1.18,163,.702,12,4,hero=True)
        drops.splash(b,284,1.73,.316,.0101,foot=.133)
    jet.finish('两水相向 · 卷尾鱼口');drops.emit('池北双鱼 · 散珠与飞沫',network)

def ringworks(side,network):
    nm='西' if side<0 else '东'
    code='T03' if side<0 else 'T13'
    g.group('W07　西塔 · 池中四十四眼' if side<0 else 'W09　东塔 · 池中四十四眼')
    for large in (True,False):
        jet=Threads();drops=Drops();returning=Threads()
        for m in towers.spouts(side):
            if m['big']!=large:continue
            a=m['angle'];i=m['index']
            p=V(m['pos']);h=(5.487 if large else 2.448)+U(-.169,.128)
            w=sqrt(2*G*h)
            life=(w+sqrt(w*w+2*G*(p.z-POOL)))/G
            radius=.0561 if large else .0239
            radiusOffset=1.238 if large else .633
            aim=V((sin(a),-cos(a),0))*radiusOffset+V((cos(a),sin(a),0))*U(-.137,.22)
            v=aim/life+V((0,0,w))
            tag=code+('-L'if large else '-S')+'%02d'%(i+1)
            end=where(p,v,life)
            store(tag,p,v,life,radius,'sidepool',side=side)
            mark(end,side,1.415 if large else .613)
            physical(jet,drops,p,v,life,radius,1.702,204 if large else 55,.247 if large else .314,9 if large else 7,3 if large else 1)
            # Air separates the sheet at the crown; the return consists of narrow, progressively breaking fingers.
            for j in range(6 if large else 3):
                t0=life*U(.286,.469);t1=life*U(.703,1.006)
                origin=where(p,v,t0)
                dir0=V((cos(a),sin(a),0))
                opening=U(.101,.478)
                direction=U(0,tau)
                velocity=v+nfall*(2*t0)+V((opening*cos(direction),opening*sin(direction),U(-.122,.251)))
                stopTime=min(t1-t0,reached(origin,velocity))
                tt=np.linspace(0,stopTime,24).tolist()
                shape=[where(origin,velocity,t)+dir0*U(-.013,.014)*t/stopTime for t in tt]
                r0=radius*U(.187,.477);seed=U(0,tau)
                radii=[max(.00031,r0*(.795+.278*sin(t*48+seed)+.185*cos(83*t))*(1-.795*t/stopTime))for t in tt]
                returning.add(shape,radii,g.lace if j%3==0 else g.film,6,tt=np.array(tt)+t0,fluct=1.657,flat=1.411,guide=dir0,wave=3.776)
                for j1 in range(15 if large else 6):
                    tt1=U(.817,.994)*stopTime
                    x=where(origin,velocity,tt1)
                    u=velocity+nfall*(2*tt1)+V((U(-.12,.16),U(-.131,.177),U(-.08,.136)))
                    drops.add(x,u,reached(x,u),U(.184,.59)*r0,U(1.82,5.409))
            for l in range(142 if large else 39):
                t=life*U(.27,.548)
                x=where(p,v,t)
                d=U(.109,.537)*(1.594 if large else .987);A=U(0,tau)
                vel=v+2*nfall*t+V((d*cos(A),d*sin(A),U(-.427,.64)))
                drops.add(x,vel,reached(x,vel),U(.093,.348)*radius,U(1.31,4.649))
            drops.splash(end,162 if large else 39,.99,.157 if large else .085,.0091 if large else .0056,foot=.188)
        title=nm+('池 · 四大莲花'if large else'池 · 四十小莲花')
        jet.finish(title+'水柱',speed=.717)
        returning.finish(title+' · 分流回落',speed=.815)
        drops.emit(title+' · 回落水珠',network)
    g.group('W08　西塔 · 莲顶飞泉' if side<0 else 'W10　东塔 · 莲顶飞泉')
    drops=Drops();jet=Threads()
    for j in range(8):
        a=j*tau/8+pi/8
        w=U(4.42,5.39)
        life=(w+sqrt(w*w+2*G*(towers.HEAD-POOL)))/G
        outward=(3.661 if j%2 else 3.379)
        center=V((0,side*31.6,towers.HEAD))
        direction=V((-sin(a),cos(a),0))
        p=center+.057*direction
        v=V((0,0,w))+direction*(outward/life)
        end=where(p,v,life)
        store(code+'-C%02d'%(j+1),p,v,life,.0179,'sidepool',side=side)
        mark(end,side,.716)
        physical(jet,drops,p,v,life,.0179,1.366,125,.081,9,3)
        for l in range(63):
            t=life*U(.26,.438)
            x=where(p,v,t)
            vel=v+2*nfall*t+V((U(-.22,.27),U(-.242,.226),U(-.476,.53)))
            drops.add(x,vel,reached(x,vel),U(.0029,.0081),U(2.62,5.31))
        drops.splash(end,105,.87,.18,.0083,foot=.229)
    jet.finish(nm+'塔尖 · 莲心分瓣飞泉',speed=.741)
    drops.emit(nm+'塔尖 · 从两翼倾泻的水珠',network)
def pools():
    g.group('W11　三池水面 · 实体水深及冲击波')
    fields=np.load(g.ROOT/'assets/surface.npz')
    for s in (0,-1,1):
        k='s' if s else'c'
        A=fields[k+'pts'];L=fields[k+'tris']
        n=len(A);r=len(ponds.data['tower'if s else'main'])
        x=-A[:,1];y=A[:,0]+s*31.6
        z=POOL+.00169*np.sin(3.548*x+2.46*y)
        top=np.column_stack((x,y,z))
        bottom=top[:r].copy();bottom[:,2]=-.508
        coords=np.concatenate([top,bottom]);faces=L.tolist()
        for i in range(r):
            j=(i+1)%r;faces.append((i,n+i,n+j,j))
        faces.append(tuple(range(n+r-1,n-1,-1)))
        title=['逐鹿','东塔','西塔'][s]
        o=objmesh('池体 · '+title+' · 冲击、水深及回波',coords,faces,g.pond,True,tuple(top.mean(axis=0)))
        # Keep water normal continuity on the free surface, with a sharp return under the coping.
        for p in list(o.data.polygons)[len(L):]:p.use_smooth=False
        for i in range(3):
            a=np.zeros(n,dtype='f');b=a.copy()
            for j,(X,Y,h) in enumerate(hits[s]):
                if j%3!=i:continue
                d=np.hypot(x-X,y-Y)
                envelope=h*.01172*np.exp(-1.253*d)/(1.+.49*d)
                phase=(12.81+2.673*i)*d+U(0,tau)
                a+=envelope*np.cos(phase);b+=envelope*np.sin(phase)
            D=np.zeros_like(coords)
            for q,data in enumerate([a,b]):
                D[:n,2]=data
                mode(o,'落点波 %d · '%(i+1)+['同相','正交'][q],D,('sin'if q else 'cos')+'(frame*%.6f)'%(.437+.0598*i))
        for i,(u,v,f,h)in enumerate([(3.82,5.09,.314,.0027),(8.49,-5.82,.416,.00181)]):
            for q,fn in enumerate([np.cos,np.sin]):
                D[:n,2]=h*fn(x*u+y*v)
                mode(o,'风纹 %d · '%(i+1)+['同相','正交'][q],D,('sin'if q else 'cos')+'(frame*%.6f)'%f)
        o['静水准']=POOL;o['落点数']=len(hits[s]);o['基床']=-.516
        assert len(o.data.vertices)==n+r
        assert 2*n-r-2==len(L),(title,n,r,len(L))

def sheet(index,a,b,th,drops):
    """Nine overfalls. Each wet lip is built with two faces, seams and a variable fall velocity.
    The upper seven discharge into the next dish. The last two fan out above the pool."""
    v,z,r,k=a
    faceZ=z+.036 if index<7 else z+.057
    r0=r if index<7 else r+.089
    if b is None:
        v1,z1,r1,k1=v-.295,POOL,1.047*r0,k
    else:
        v1,z1,r1,k1=b
        z1+=.032 if index<6 else .056
        r1=r1*(.892 if index<6 else .593 if index==6 else .882)
    # End inside the next vessel. Front acceleration is gravitational.
    dz=faceZ-z1
    life=sqrt(2*dz/G)
    theta=1.08 if index<6 else 1.19 if index<7 else 1.043
    def banks(a):
        x0=V(local(r0*sin(a),v-k*r0*cos(a),faceZ))
        x1=V(local(r1*sin(a),v1-k1*r1*cos(a),z1))
        return x0,x1
    def p(t,a):
        A,B=banks(a)
        f=.056*max(0,1.-t/.193)**2
        h=V((cos(a),sin(a),0))
        return A.lerp(B,t)+V((0,0,dz*t*(1.-t)))-f*h
    for l in range(8 if index<7 else 16):
        q=(l+.5)/(8 if index<7 else 16)
        if l and l%5==0:q+=.021
        mid=-theta+2*theta*q
        width=(2*theta/(8 if index<7 else 16))*U(.474,.627)
        if l and l%5==0:width*=.889
        rows=25;cols=9
        base=[];modes=[[],[]];faces=[]
        phase=U(-pi,pi)
        I=(rows+1)*(cols+1)
        def F(u,v,k=0):return k*I+u*(cols+1)+v
        for s in range(2):
            for i in range(rows+1):
                t=i/rows
                for j in range(cols+1):
                    a=mid+width*(-1+2*j/cols)*(1.-t*.137+.13*t*sin(t*23.4+phase))+width*t*(.19*sin(t*11.33+phase)+.097*cos(34*t-1.65*phase))
                    u=p(t,a)
                    axis=V((cos(a),sin(a),.122*(1-t)))
                    scale=.0201*(1.-.768*t)*(.904+.282*cos(a*47+t*6+phase)+.078*sin(113*a-31.13*t+phase))
                    axisNoise=t*.0283*(sin(57*a+t*23)+.385*cos(67*a-t*13+phase))
                    base.append(u+axis*(scale*(1.-2*s)+axisNoise))
                    for n in range(2):
                        w=phase+n*pi/2+t*12.141+6.771*a
                        m=t*(.0217*sin(w)+.0108*sin(w+131.49*a+21.228*t))
                        modes[n].append(axis*m+V((0,0,.0044*cos(w*1.+17*a))))
                    if i<rows and j<cols:
                        face=F(i,j,s),F(i+1,j,s),F(i+1,j+1,s),F(i,j+1,s)
                        faces.append(face if not s else face[::-1])
        for i in range(rows):
            faces.append((F(i,0),F(i,0,1),F(i+1,0,1),F(i+1,0)))
            faces.append((F(i,cols),F(i+1,cols),F(i+1,cols,1),F(i,cols,1)))
        for j in range(cols):
            faces.append((F(0,j),F(0,j+1),F(0,j+1,1),F(0,j,1)))
            faces.append((F(rows,j),F(rows,j,1),F(rows,j+1,1),F(rows,j+1)))
        ob=objmesh('跌水 %02d · 分帘 %02d'%(index+1,l+1),base,faces,g.film,True,(-v,0,z))
        for k0 in range(2):
            mode(ob,['水帘甲','水帘乙'][k0],modes[k0],('sin' if k0 else 'cos')+'(-frame*%.7f)'%(12.141/24/life))
    strands=38 if index<7 else 94
    for i in range(strands):
        a=U(-theta,theta)
        A,B=banks(a)
        start=p(0,a)
        stop=p(1,a)
        speed=(B-A)/life+V((0,0,dz/life))
        bump=V((cos(a),sin(a),0))
        r=U(.0044,.0188);t1=U(.244,1)
        tt=np.linspace(0.,t1,19).tolist()
        th.add([p(t,a)+bump*(.018+.12*t*U(.16,.497))for t in tt],
            [r*max(.061,1-(t/t1)**6)*(.929-.423*t+.207*sin(16*t+a)) for t in tt],g.film if i%4 else g.lace,
            6,tt=np.asarray(tt)*life,fluct=1.453,flat=U(1.111,2.131),guide=(-sin(a),cos(a),0),wave=1.894)
        for j in range(12):
            t=U(.117,.993)
            u=p(t,a)+bump*U(.023,.121)
            vv=speed+2*t*life*nfall+V((U(-.07,.31),U(-.36,.37),U(-.078,.051)))
            drops.add(u,vv,life*(1-t)*U(.91,1.062),U(.0018,.0088),U(1.524,4.287))
        drops.splash(stop,18,1.171,.139,.0091,foot=.078)
        if index==8 and i%7==0:mark(stop,0,.812)
def cascade(network):
    g.group('W05　七级水帘 · 狮口及接水盘')
    g.frame()
    th=Threads();drops=Drops()
    p=V(local(*niche.MOUTH));v=V((.987,0,-.063))
    t=reached(p,v,niche.BOWLS[0][1]+.032)
    store('A06',p,v,t,.056,'bowl1')
    physical(th,drops,p,v,t,.056,1.,92,.817,13,3)
    drops.splash(where(p,v,t),197,1.051,.141,.0094,foot=.072)
    vessels=[(v,z,r,.803)for v,z,r in niche.BOWLS]+[(20.98,1.619,1.99,.775),(19.779,.924,2.257,.815)]
    for i,(v,z,r,k)in enumerate(vessels):
        if i==7:
            th.finish('狮口出水 · 七折帘间细束');drops.emit('七盘飞沫与掬水',network)
            g.group('W06　承水双槽 · 大帘落池')
            th=Threads();drops=Drops()
        if i<7:
            g.lathe(-v,0,z,[(-.194,.37*r*k),(-.033,.902*r*k),(.027,.984*r*k),(.041,.948*r*k),(.037,.5*r*k)],g.water,56,1/k)
        else:
            m=r+.055
            poly=[(-v-1.254,-m),(-v-1.254,m)]+[(-v+k*m*sin(pi*j/64),m*cos(pi*j/64))for j in range(65)]
            g.prism(poly,z-.101,z+.064,g.water)
        g.flush('%02d · 满钵水位'%(i+1),0,(-v,0,z))
        sheet(i,vessels[i],vessels[i+1]if i<8 else None,th,drops)
    th.finish('承槽溢水 · 波缘');drops.emit('下两折水花',network)
def mist():
    g.group('W12　池心与水帘 · 近水薄雾')
    g.frame()
    mat=bpy.data.materials.new('06h　撞击水雾 · 局部输运')
    if not mat.node_tree:mat.use_nodes=True
    mat.diffuse_color=(.65,.79,.852,.065)
    mat.node_tree.nodes.clear();N=lookdev.Nodes(mat.node_tree)
    co=N.nd('TexCoord',-1080,200)
    p=N.vv(co.outputs['Generated'],(.5,.5,.5),-893,310,'SUBTRACT')
    length=N.nd('VectorMath',-641,391);length.operation='LENGTH';N.link(p,length.inputs[0])
    n=N.noise(co.outputs['Generated'],3.2,3,-604,-23,.61,.134,'frame*.0138')
    rad=N.mapped(length.outputs['Value'],1.,0.,-407,452,(.082,.499))
    D=N.fn('MULTIPLY',rad,n,-127,267);D=N.fn('MULTIPLY',D,.194,76,271)
    v=N.nd('VolumeScatter',296,295);N.link(D,v.inputs['Density']);v.inputs[0].default_value=(.811,.889,.968,1);v.inputs['Anisotropy'].default_value=.379
    o=N.nd('OutputMaterial',544,356);N.link(v.outputs[0],o.inputs['Volume'])
    g.mats.append(mat);k=len(g.mats)-1

    for i,(x,y,z,u,v,w) in enumerate(((-11.25,0,1.66,.968,1.022,.966),(-18.412,0,.807,1.175,2.27,.872),(-20.85,0,2.574,.92,1.252,1.602))):
        g.orb(x,y,z,u,v,w,k,19,11);o=g.flush(['鹿侧','堰下','石龛'][i]+' · 局部水汽',0,(x,y,z))
        o.display_type='WIRE';o.visible_shadow=False
def build(g):
    g.frame()
    if not hasattr(g,'film'):lookdev.new_water()
    records.clear();prng.seed(1786)
    for p in hits.values():p.clear()
    network=spray_network(g.drop)
    game(network);stonefish(network);cascade(network)
    for s in (-1,1):ringworks(s,network)
    pools();mist()
    import impact
    impact.build(hits)
    import runoff
    runoff.stage(records)
    runoff.falling(records)
    assert len(records)==127 and len({r['id'] for r in records})==len(records)
    (g.W/'flow.json').write_text(json.dumps(dict(gravity=G,water_level=POOL,trajectories=records,
        impacts=hits),ensure_ascii=False,indent=2),encoding='utf-8')
    print('TRAJECTORIES',len(records),'IMPACTS',[len(p)for p in hits.values()],flush=True)
    return records
