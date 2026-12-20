"""Twelve pressurised outlets. Preserve the survey position, head pressure estimate, clock mask,
measured flight time and impact point in the receiving bowl. Rebuild the optics and the flow surface.
"""
from math import sqrt,pi,tau,sin,cos
import bpy,random,math,numpy as np
from brokenwater import Water,Mist,assign,unit,G,Z,liquid
from rainlib import Graph,ma
R=random.Random(5417240);U=R.uniform
def dotmat(foam):
    from rainlib import basic
    m=basic('H60 · '+('丝状卷气'if foam else '出水折光'),(.939,.985,.994),.029,0.,.0,.983,1.333)
    out=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    g=Graph(m.node_tree,-2980,1700);v=g.node('Attribute','顺流坐标');v.attribute_name='水束流坐标'
    drift=g.node('CombineXYZ','沿水束方向搬运')
    d=drift.inputs[2].driver_add('default_value').driver;d.expression='-(frame-1)*.010519'
    a=g.vec('ADD',v.outputs['Vector'],drift.outputs[0])
    n=g.noise(a,85.2,3.79,.287);n2=g.noise(g.vec('MULTIPLY',a,(.742,.742,1.366)),317.,3.93,.39)
    core=g.plus(g.times(.683,n),g.times(.317,n2))
    gas=g.invlerp(core,.518 if foam else .551,.69)
    g.set(p.inputs['Transmission Weight'],g.plus(.998,g.times(-.451 if foam else -.286,gas)))
    g.set(p.inputs['Roughness'],g.plus(.027 if foam else .015,g.times(.094,gas)))
    g.bump(p.inputs['Normal'],core,.00179 if foam else .00143,.583 if foam else .426,'细流与涡光')
    g.set(p.inputs['Emission Color'],(.784,.906,1.,1.));g.set(p.inputs['Emission Strength'],g.times(.092 if foam else .038,gas))
    path=g.node('LightPath');sh=g.node('BsdfTransparent');mx=g.node('MixShader')
    g.set(mx.inputs[0],path.outputs['Is Shadow Ray']);g.set(mx.inputs[1],p.outputs[0]);g.set(mx.inputs[2],sh.outputs[0]);g.set(out.inputs[0],mx.outputs[0])
    return m
def spritz(target,points):
    me=target.data;existing=len(me.vertices);n=len(points)
    assert target.scale[:]==(1.,1.,1.)and target.rotation_euler[:]==(0.,0.,0.)
    def join(seq,attr,q):
        dest=np.empty(len(seq)*q.shape[1],dtype='f')
        seq.foreach_get(attr,dest)
        dest[existing*q.shape[1]:]=q.ravel()
        seq.foreach_set(attr,dest)
    me.vertices.add(n)
    x,life,velocity,radius,base,seed,gravity=zip(*points)
    join(me.vertices,'co',np.array(x)-np.array(target.location))
    for k,b in [('寿命',life),('线速项',velocity),('粒径',radius),('离口时差',base),('重力项',gravity),('偏移',seed)]:
        vals=np.array(b).reshape(n,-1)
        join(me.attributes[k].data,'value'if vals.shape[1]==1 else 'vector',vals)
    me.update();target['粒子数']=n+existing
    return n
def apply(s,new,root):
    core=dotmat(False);edge=dotmat(True)
    surfaces={};n=0;nf=0;total_spray=0
    for src in sorted([o for o in s.objects if '飞行时间 s'in o],key=lambda o:o.name):
        c=src.users_collection[0];z=src['生肖']
        target=next(q for q in c.objects if '断丝与落水珠'in q.name)
        T=src['飞行时间 s'];origin=np.array(src['起点']);end=np.array(src['落点'])
        V=(end-origin)/T+.5*G*T*Z
        assert abs(np.linalg.norm(V)-src['出口速度 m/s'])<.02
        E=unit(np.cross(Z,V));P=unit(np.cross(V,E));f=Water();f.rates=[tau*U(7.43,9.28),tau*U(15.68,18.778)]
        phases=U(-pi,pi),U(-pi,pi)
        age=[];uv=[];rbase=U(.0149,.0161);hero=z in ('马','兔','牛')
        mist=Mist()
        def axis(t):return V*t-.5*G*(t**2)*Z
        def column(u,N,angle,span,radius,strand):
            l=len(u);t=u*T;far=np.clip(u,0.,1.)
            mix=1.-np.exp(-60*far)
            anchor=axis(t)
            direct=unit(V-G*t*Z)
            W=np.cross(direct,E)
            A=np.arange(N)[None,:]*tau/N
            aa=A+.073*np.sin(63.*u+phases[0])
            ca=np.cos(aa);sa=np.sin(aa)
            e=ca[...,None]*E+sa[...,None]*W[:,None,:]
            a,b=phases
            if not strand:
                # In the first few millimetres liquid fills the mouth. A vena contracta, then ripples
                # whose size grows with range. Origin is recessed so no floating flat cap is visible.
                shrink=1.-.136*np.exp(-((u-.015)/.013)**2)
                rad=radius*shrink*(1.-.268*far**2)
                rad=rad*(1.+mix*(.037+.117*far)*np.cos(4*aa+31.*far+a)+mix*(.062+.089*far)*np.sin(3*aa-74.*far+b))
                rad*=1.+mix*(.053+.122*far)*np.sin(205.*u+a)*np.cos(2*aa+b)
                radii=rad*(1.+mix*(.024+.064*far)*np.sin(7.3+5.*aa+369.*u))
                anchor=anchor+mix*(.0061*far+.00088)*np.cos(u*77.+a)*E
                anchor+=mix*(.0083*far+.00094)*np.sin(u*97.+b)*W
                strength=mix*(.00147+.0113*far)
                A1=strength[...,None]*(.86*E+.73*e+.22*W[:,None,:])
                A2=strength[...,None]*(.65*W[:,None,:]+.474*e-.142*E)
                pa=a+2.*aa+1.69*np.cos(u*63.+b)
                pb=b-3.*aa+1.098*np.sin(u*97.+a)
            else:
                lin=np.linspace(0.,1.,l)[:,None]
                bell=.092+.909*np.power(np.maximum(0.,np.sin(lin*pi)),.749)
                turn=angle+U(-.73,.73)*lin+.213*np.sin(lin*6.+a)
                radial=E*np.cos(turn)+W*np.sin(turn)
                # Fine licking filaments detach tangentially. The largest gaps occur near impact.
                gap=U(.0089,.0137)+span*np.sin(lin*pi)*(.821+.179*np.cos(9.11*lin+b))
                anchor=anchor+radial*gap
                rad=radius*bell*(1.+.339*np.sin(27.4*lin+angle)+.122*np.cos(14*lin-b))
                radii=rad*(1.+.167*np.cos(3*aa+lin*11))
                vibrate=bell[...,None]*(.00237+.37*span)
                A1=vibrate*(.851*radial[:,None,:]+.069*e)
                A2=vibrate*(.499*W[:,None,:]+.058*e)
                pa=angle+a+np.sin(9.*lin+b)+ca*.12
                pb=angle+b+np.cos(6.*lin+a)+sa*.19
            points=anchor[:,None,:]+radii[...,None]*e
            f.wave(points,edge if strand else core,[(A1,pa),(A2,pb)],t)
            age.append(np.repeat(np.maximum(0,t),N))
            # Cross-section, cross-section, scaled distance along the streamline.
            uv.append(np.stack([ca*radii,sa*radii,t*.631+0*ca],axis=2).reshape(-1,3))
        us=np.unique(np.r_[np.linspace(-.00123,0.,5),np.linspace(0.,.157,157 if hero else 78),np.linspace(.157,1.004,303 if hero else 211)])
        column(us[:,None],26 if hero else 18,0.,0.,rbase,False)
        for j in range(17 if hero else 11):
            if j<5:
                a=U(.003,.068);b=a+U(.037,.146);rr=U(.00089,.00229);width=U(.0038,.0091)
            else:
                a=U(.104,.885);b=min(1.002,a+U(.086,.223));rr=U(.0015,.00419);width=U(.0068,.039)
            column(np.linspace(a,b,53 if hero else 36)[:,None],10 if hero else 7,U(0,tau),width,rr,True)
        for j in range(185 if hero else 92):
            u=U(.0055,.127);angle=U(-pi,pi);t=u*T
            radial=cos(angle)*E+sin(angle)*P
            start=axis(t)+origin+radial*rbase*U(.81,1.063)
            velocity=V-G*Z*t+radial*U(.042,.451)-Z*U(-.12,.319)
            mist.drop(start,velocity,U(.018,.124),.000391+.00168*R.random()**2.263,U(1.3,2.88))
            mist.path[-1][4]=t
        # A fine secondary fall drains down across the lower lip while the jet is open.
        for j in range(16):
            loc=origin+.011*unit(V)-.0165*P+E*U(-.0083,.0083)
            mist.drop(loc,V*U(.0032,.024)+E*U(-.154,.14)-.238*Z,U(.068,.253),U(.00045,.00182),U(1.342,2.543))
        total_spray+=spritz(target,mist.path)
        tmp=f.finish(c,'压力水体临时网格')
        old=src.data
        src.data=tmp.data;src.data.name=z+' · 压力出流与断丝'
        bpy.data.objects.remove(tmp,do_unlink=True)
        if old.users==0:bpy.data.meshes.remove(old)
        assign(src.data,'飞行秒',np.concatenate(age))
        assign(src.data,'水束流坐标',np.vstack(uv),True)
        for md in list(src.modifiers):
            if md.type=='SUBSURF':src.modifiers.remove(md)
            elif md.type=='DISPLACE':md.strength=.00187
        src.visible_shadow=False
        surfaces[z]=len(src.data.polygons);n+=1;nf+=len(src.data.polygons)
    assert n==12
    return dict(pressure_jets=n,jet_faces=nf,near_spray=total_spray,faces_by_sign=surfaces)
