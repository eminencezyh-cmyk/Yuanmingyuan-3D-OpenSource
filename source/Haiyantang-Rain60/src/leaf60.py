"""A physical blade cut from a scanned maple outline. Geometry Nodes sample the animated surface directly.
World-space vertical rays are evaluated under the drifting, yawing leaf, including its stem and surface droplets.
"""
import bpy,math,numpy as np,random
from pathlib import Path
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
from math import sin,cos,pi,tau,sqrt,exp
from rainlib import Shape,Graph,basic,ma,mesh
from lenses import linear
from capillary import clear_liquid
def surface_graph(pond):
    g=bpy.data.node_groups.new('随波 · 逐顶点采样池面实高','GeometryNodeTree')
    g.is_modifier=True
    g.interface.new_socket(name='叶片',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='叶片',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(typ,name,x,y):
        q=g.nodes.new(typ);q.location=(x,y);q.label=name;return q
    link=g.links.new
    src=node('NodeGroupInput','未放置的叶片',-900,350)
    oi=node('GeometryNodeObjectInfo','动态水面，局部坐标系',-870,98)
    oi.transform_space='RELATIVE';oi.inputs['Object'].default_value=pond;oi.inputs['As Instance'].default_value=False
    pos=node('GeometryNodeInputPosition','原始叶脉及卷曲高度',-1160,-331)
    start=node('ShaderNodeVectorMath','从池面上方垂直探测',-903,-242);start.operation='ADD';start.inputs[1].default_value=(0,0,.139)
    link(pos.outputs['Position'],start.inputs[0])
    cast=node('GeometryNodeRaycast','在移动的每一帧找水位',-574,4)
    cast.data_type='FLOAT'
    link(oi.outputs['Geometry'],cast.inputs['Target Geometry']);link(start.outputs[0],cast.inputs['Source Position'])
    cast.inputs['Ray Direction'].default_value=(0,0,-1);cast.inputs['Ray Length'].default_value=.316
    delta=node('ShaderNodeVectorMath','保留扫描纹理与原叶微卷',-556,-452);delta.operation='MULTIPLY'
    link(pos.outputs[0],delta.inputs[0]);delta.inputs[1].default_value=(0,0,1)
    place=node('GeometryNodeSetPosition','浮于波面',-184,357)
    link(src.outputs[0],place.inputs[0]);link(cast.outputs['Is Hit'],place.inputs['Selection'])
    link(cast.outputs['Hit Position'],place.inputs['Position']);link(delta.outputs[0],place.inputs['Offset'])
    result=node('NodeGroupOutput','',103,345);link(place.outputs[0],result.inputs[0])
    return g
def leaf_surface(location):
    m=basic('一叶 · 晚秋枫红与湿脉',(.235,.047,.009),.541)
    g=Graph(m.node_tree,-2365,-650);p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    tex=g.node('TexCoord');at=tex.outputs['UV']
    def img(kind):
        path=location/f'LeafSet028_4K-JPG_{kind}.jpg'
        im=bpy.data.images.load(str(path),check_existing=False);im.name='秋叶实测 · '+kind
        im.colorspace_settings.name='sRGB' if kind=='Color'else 'Non-Color'
        im.pack();assert im.packed_file
        im.filepath='//media/Leaf/'+path.name
        node=g.node('TexImage','叶片 · '+kind);node.image=im;node.interpolation='Linear';node.extension='EXTEND'
        g.set(node.inputs['Vector'],at)
        return node.outputs[0]
    col=img('Color');normal=img('NormalGL');rough=img('Roughness')
    texn=g.node('NormalMap','叶脉与基部隆起');g.set(texn.inputs[1],normal);texn.inputs[0].default_value=.473
    # Warm transmitted light comes through the thinner blade between veins.
    shade=g.mix(col,(1.266,.886,.664,1),.66,'MULTIPLY')
    g.set(p.inputs['Base Color'],shade);g.set(p.inputs['Normal'],texn.outputs[0]);g.set(p.inputs['IOR'],1.413)
    g.set(p.inputs['Roughness'],g.plus(.071,g.times(.926,rough)))
    g.set(p.inputs['Specular IOR Level'],.237)
    scratch=g.noise(at,195.3,4,.246)
    g.set(p.inputs['Coat Weight'],g.plus(.034,g.times(.279,scratch)));g.set(p.inputs['Coat IOR'],1.333)
    g.set(p.inputs['Coat Roughness'],g.plus(.064,g.times(.141,rough)));g.set(p.inputs['Coat Normal'],texn.outputs[0])
    tr=g.node('BsdfTranslucent','薄叶透光');g.set(tr.inputs[0],shade);g.set(tr.inputs['Normal'],texn.outputs[0])
    mix=g.node('MixShader');g.set(mix.inputs[0],.166);g.set(mix.inputs[1],p.outputs[0]);g.set(mix.inputs[2],tr.outputs[0])
    g.set(next(n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0],mix.outputs[0])
    return m
def build_leaf(col,main,pond,new):
    # Root of the lobes is at column 1479, row 1247 of the photographic atlas.
    data=np.load(Path(__file__).parent/'leaf_mesh.npz',allow_pickle=False)
    P=data['samples'].copy();b=int(data['boundary'])
    # At the scanned tip two contours crossed across a single pixel. Keep the order and close
    # the two sides with the smallest sub-millimetre extension, preserving the complete stem.
    assert b==872 and abs(P[109,0]-1894.)<.1
    P[107:111,1]=[1127.514,1127.223,1127.036,1126.723]
    P[111:114,1]=[1126.321,1126.176,1125.963]
    A=P[:b,:2].astype('f8');E=np.roll(A,-1,0)-A
    cross=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
    d=cross(E[:,None,:],E[None,:,:]);D=A[None,:,:]-A[:,None,:]
    u=cross(D,E[None,:,:])/np.where(d==0.,1.,d)
    t=cross(D,E[:,None,:])/np.where(d==0.,1.,d)
    assert not np.any((d!=0.)&(t>.000001)&(t<.999999)&(u>.000001)&(u<.999999))
    orig=[V((float(y),float(x)))for x,y,z in P]
    verts,edges,faces,ids,_,_=delaunay_2d_cdt(orig,[],[list(range(b))],1,.000001,True)
    assert len(faces)>8000 and all(len(f)==3 for f in faces)
    d=np.asarray([P[ii[0]] if len(ii)>0 else [v[1],v[0],.545] for ii,v in zip(ids,verts)])
    X,Y,H=d.T;X=X.astype(float);Y=Y.astype(float);H=H.astype(float)
    U=(Y-1247.5)*.000298;W=(X-1479.)*.000298
    # Preserve a capillary band along low margins and curled lobes facing away from the light.
    fraction=np.maximum(W,0)/.142
    lat=U-W*.109
    side=lat/.071
    stem=np.clip(-W/.102,0,1)
    A=np.arctan2(lat,np.maximum(W,.0001));R=np.hypot(lat,W)
    h=.00021+.000214*np.sin(114*U+4.9)*np.sin(73*W)+.000871*(H-.4)
    h+=.0114*fraction**3+.0044*np.power(abs(side),2.1)
    h+=.00433*side*np.sin(31.75*W+1.33)+.00198*np.cos(7*A+W*23.1)*np.minimum(1.,R/.055)
    h+=.0052*np.exp(-((U+.050)/.032)**2-((W-.082)/.033)**2)
    h+=.00105*np.sin(139*lat+42*W)*np.clip((R-.052)/.082,0,1)
    h=.00023+np.logaddexp(0.,h*1800.)/1800.
    h=np.where(W<0.,.000322+.00052*stem+.000617*(1+np.cos(47.7*W+2.45))+.0023*stem**2,h)
    xyz=np.column_stack((U,W-.025,h))
    faceids=np.asarray(faces,dtype=np.int32)
    normal=np.cross(xyz[faceids[:,1]]-xyz[faceids[:,0]],xyz[faceids[:,2]]-xyz[faceids[:,0]])
    if np.mean(normal[:,2])<0:faceids=faceids[:,::-1]
    m=leaf_surface(main/'media/Leaf');o=mesh(col,'一叶 · 实形锯缘与叶柄',xyz.tolist(),faceids.tolist(),m)
    C=np.column_stack(((X+.5)/4096,1.-(Y+.5)/2048)).astype('f')
    uv=o.data.uv_layers.new(name='枫叶图版');uv.data.foreach_set('uv',np.ascontiguousarray(C[faceids].reshape(-1)))
    o['摄影纹理']='ambientCG / Leaf Set 028 (CC0)';o['叶面厚度毫米']=.192
    g=surface_graph(pond)
    pivot=bpy.data.objects.new('一叶 · 水流带动与回旋',None);col.objects.link(pivot);pivot.empty_display_type='CIRCLE';pivot.empty_display_size=.143
    # Local yaw only. All vertical motion comes from the real animated pool below the leaf.
    for f in [1,128,*range(162,402,2),464,720,3000]:
        u=(f-193)/167;v=min(1.46,max(-.375,u))
        pivot.location=(4.602-.241*v+.0071*sin(4.7*v),-23.708+.132*v+.00917*cos(6.61*v),.185)
        pivot.rotation_euler=(0,0,.599-.993*v+.103*cos(6.763*v)+.093*sin(2.67*v))
        pivot.keyframe_insert('location',frame=f);pivot.keyframe_insert('rotation_euler',frame=f)
    linear(pivot)
    def follow(obj):
        obj.parent=pivot;md=obj.modifiers.new('叶底 · 对齐池水网格','NODES');md.node_group=g
    follow(o)
    md=o.modifiers.new('湿叶 · 薄刃','SOLIDIFY');md.thickness=.000192;md.offset=-.94;md.use_rim=True
    kit=Shape();seed=random.Random(1258162);mwater=clear_liquid('叶上滚珠 · 水')
    # Weight droplets by triangle area. Positions on the moving leaf receive the same raycaster as its skin.
    ar=np.linalg.norm(normal,axis=1);rng=np.random.default_rng(20260811)
    picks=rng.choice(len(faceids),size=67,p=ar/ar.sum())
    for j,fid in enumerate(picks):
        q=rng.dirichlet([1.,1.,1.])@xyz[faceids[fid]]
        rad=.000391+.001606*seed.random()**2.43
        if j in (7,17,41,53,64):rad=.002361+.000482*sin(j*8.)
        q[2]+=rad*.206
        kit.sphere(V(q),(rad,rad*.916,rad*.851),mwater,24 if rad>.001 else 10,12 if rad>.001 else 6)
    w=kit.flush(col,'叶脉上的雨点');w.visible_shadow=False;follow(w)
    # Meniscus only where the cut edge is close to the water, never along an elevated tip.
    look={int(ind[0]):i for i,ind in enumerate(ids)if ind and ind[0]<b}
    Q=xyz[[look.get(i,0)for i in range(b)]].copy()
    assert len(look)==b and np.max(np.abs(Q[:,:2]))<.16
    tangent=np.roll(Q,-2,0)-np.roll(Q,2,0);outer=np.stack([tangent[:,1],-tangent[:,0]],axis=1)
    outer/=np.maximum(1.e-8,np.linalg.norm(outer,axis=1,keepdims=True))
    frac=np.clip((.00274-Q[:,2])/.0013,0.,1.)
    skin=[]
    for dx,dz in [(-.00023,-.00032),(-.00006,.00022),(.000117,.00019),(.00036,.00012),(.000795,.000061),(.00167,-.00026)]:
        A=Q.copy();A[:,:2]+=outer*dx
        A[:,2]=frac*(np.minimum(Q[:,2],.000926)*math.exp(-max(dx,0)*2113.)+dz)-(1.-frac)*.00049
        skin.append(A.tolist())
    wrap=Shape();wrap.add(skin,clear_liquid('水线 · 叶缘毛细弧面',.032),True,False,True)
    men=wrap.flush(col,'一叶 · 与水面相接的弯月面');men.visible_shadow=False;follow(men)
    from finish60 import lamp
    glint=lamp(col,'一叶 · 雨云映在露珠上',(4.061,-24.031,.823),(4.48,-23.625,.151),(.914,.941,1.),15.93,.227,.136,True,66)
    glint.visible_diffuse=False;glint.visible_volume_scatter=False
    # Rain beads are transparent at their contact patches. Fresnel glints remain on the curved edges.
    waternodes=Graph(mwater.node_tree,1450,-316);mout=next(n for n in waternodes.t.nodes if n.type=='OUTPUT_MATERIAL')
    pass_through=waternodes.node('BsdfTransparent');fade=waternodes.node('MixShader','浸润接触面')
    waternodes.set(fade.inputs[0],.316);waternodes.set(fade.inputs[1],waternodes.get(mout.inputs[0]));waternodes.set(fade.inputs[2],pass_through.outputs[0])
    waternodes.set(mout.inputs[0],fade.outputs[0])
    rim=lamp(col,'一叶 · 叶薄处透过的微光',(4.715,-23.491,.815),(4.48,-23.606,.156),(1.,.823,.592),.1176,.574,.521,False,62)
    return dict(island_points=len(P),vertices=len(verts),blade_triangles=len(faces),edge_points=b,droplets=len(picks),clearance_min_mm=float(np.min(h)*1e3),clearance_max_mm=float(np.max(h)*1e3))

def impacts(s,col,pond):
    events=[(3.415,4.728,-23.619),(4.031,4.381,-23.622),(4.877,4.572,-23.384),(5.222,4.268,-23.607),(5.838,4.518,-23.736)]
    # Only the close-up surface uses these local ring packets, preserving the projected reflections of the original pond.
    old=pond.data.materials[0];patch=old.copy();patch.name='池心 · 近水涟漪与五处落雨'
    g=Graph(patch.node_tree,-4380,-2620);p=next(n for n in patch.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    T=g.node('Value','镜头时间').outputs[0]
    dr=T.driver_add('default_value').driver;dr.expression='(frame-1)/60.'
    pos=g.pos();pos=g.vec('MULTIPLY',pos,(1.,1.,0))
    total=0.
    for i,(time,x,y)in enumerate(events):
        g.i=0;g.y=-2760-i*1356
        age=g.math('SUBTRACT',T,time)
        dist=g.vec('DISTANCE',pos,(x,y,0))
        d=g.math('SUBTRACT',dist,g.times(age,.284+.021*cos(6.36*i)))
        envelope=g.math('EXPONENT',g.times(g.times(d,d),-1537.-91.*i))
        fade=g.times(g.invlerp(age,-.006,.081),g.invlerp(age,.867,.061))
        delta=g.times(g.math('SINE',g.times(d,218.31+7.7*i)),g.times(fade,envelope))
        total=g.plus(total,delta)
    g.bump(p.inputs['Normal'],total,.00117,.827,'雨点 · 由落点传开的环波')
    g.set(p.inputs['Coat Normal'],g.get(p.inputs['Normal']))
    pond.data.materials.append(patch);ix=len(pond.data.materials)-1
    for f in pond.data.polygons:
        pt=pond.matrix_world@f.center
        if (3.72<pt.x<5.23)and(-24.359<pt.y<-22.845)and pt.z>.091:f.material_index=ix
    # The passing rims are analytic sheets with scalloped lips, tied to the same lake sampler as the blade.
    surf=next(g for g in bpy.data.node_groups if g.name.startswith('随波 ·'))
    spray=clear_liquid('涟漪 · 环冠飞珠',.017)
    for i,(time,x,y)in enumerate(events):
        at=round(time*60)+1
        def crown(t):
            r=.00228+.0192*t;z=.0092*(sin(pi*t)**1.94)
            pts=[]
            for q,h in ((1.06,-.0026),(.846,.431),(1.,.926),(.948,1.),(.757,.395),(.43,-.0037)):
                ring=[]
                for k in range(64):
                    a=k*tau/64;D=(r+.0123*t*t)*q*(1.+.061*sin(7*a+.512*i)+.066*cos(4*a+2*t))
                    Z=h if h<0 else h*z*(.63+.71*(.5+.5*cos(10*a+.737*i))**3)
                    ring.append((D*cos(a),D*sin(a),Z-.00051))
                pts.append(ring)
            return pts
        kit=Shape();kit.add(crown(0.),spray,True,False)
        o=kit.flush(col,'雨环 · 水冠 %d'%(i+1));o.visible_shadow=False;o.location=(x,y,.185)
        o.cycles.use_motion_blur=False;o.shape_key_add(name='击水')
        keys=[]
        for j in range(1,7):
            k=o.shape_key_add(name='铺展 %d'%j)
            k.data.foreach_set('co',np.asarray(crown(j/6),dtype='f').reshape(-1));keys.append(k)
        for j in range(7):
            for a,k in enumerate(keys,1):k.value=float(j==a);k.keyframe_insert(data_path='value',frame=at+j)
        for fr,hidden in [(1,True),(at-1,True),(at,False),(at+6,False),(at+7,True)]:
            o.hide_render=hidden;o.keyframe_insert(data_path='hide_render',frame=fr)
        linear(o.data.shape_keys)
        md=o.modifiers.new('落点水位','NODES');md.node_group=surf
    return events
def apply(s,new,root):
    old=bpy.data.objects['一叶 · 回旋'];old.hide_render=True;old.hide_viewport=True
    pond=next(o for o in s.objects if '池体 · 真实水深'in o.name)
    col=new('雨 21　湿叶 · 随波与雨环')
    report=build_leaf(col,root,pond,new)
    report['ring_impacts']=impacts(s,col,pond)
    return report
