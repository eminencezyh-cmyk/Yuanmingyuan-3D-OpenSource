"""Close-up finish work. Offline mesh edits, no script or external resource needed at playback."""
from math import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sys,random
import bpy,numpy as np
import craft as C
from craft import Batch
import palette as P
import layout as L
from surfaces import Nodes

def value(x,y,z,seed):
    i,j,k=[np.floor(f).astype(np.int32)for f in (x,y,z)]
    u,v,w=(a-b for a,b in zip((x,y,z),(i,j,k)))
    u,v,w=(a*a*(3.-2.*a) for a in (u,v,w))
    n=np.zeros(len(x))
    for a in [0,1]:
        for b in [0,1]:
            for c in [0,1]:
                t=np.sin((i+a)*17.23971+(j+b)*72.3141+(k+c)*392.387+seed)*31914.2916
                n+=(2*(t-np.floor(t))-1.)*(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
    return n

def limestone():
    # Replace only the foreground taihu rock's mesh so dozens of instances retain their cost.
    o=bpy.data.objects['南岸园石 · 105'];o.data=o.data.copy()
    o.data.name='玲珑主峰 · 溶沟、层理与微剥落'
    me=o.data
    # A single non-smoothing split: preserve the real perforations and their overhangs.
    mod=o.modifiers.new('孔缘细分','SUBSURF');mod.subdivision_type='SIMPLE'
    mod.levels=1;mod.render_levels=1
    with bpy.context.temp_override(object=o,active_object=o,selected_editable_objects=[o]):
        assert 'FINISHED' in bpy.ops.object.modifier_apply(modifier=mod.name)
    me=o.data;v=np.empty((len(me.vertices),3),np.float32);n=np.empty_like(v)
    me.vertices.foreach_get('co',v.ravel());me.vertices.foreach_get('normal',n.ravel())
    size=np.array(o.scale)
    x,y,z=(v*size).T
    bed=value(4.783*x+z*.7,4.21*y,9.64*z-.35*x,2.83)
    wash=value(x*9.87-.61*z,8.62*y-x*.23,z*3.84,41.34)
    etch=value(22.72*x,21.97*y,32.34*z+.816*x,9.465)
    t=value(3.28*x,3.14*y,4.92*z,2.132)
    seam=np.exp(-((np.sin(z*25.+x*3.21-y*2.54+.44*t+wash*.19))/.207)**2)
    erode=.01765*bed+.00727*wash+.00758*etch-.0067*seam*(.961-.503*t)-.0149*np.maximum(0.,.441-np.abs(t+wash*.075))*2.
    erode*=np.clip((z-.062)*2.,0.,1.)
    # Prevent inversion near thin bridge vertices by testing displaced triangle orientation.
    me.calc_loop_triangles()
    ids=np.empty((len(me.loop_triangles),3),np.int32);me.loop_triangles.foreach_get('vertices',ids.ravel())
    def normals(vv):
        a,b,c=vv[ids[:,0]],vv[ids[:,1]],vv[ids[:,2]]
        return np.cross(b-a,c-a)
    before=normals(v)
    denom=np.maximum(np.einsum('ij,ij->i',before,before),1.e-28)
    for itr in range(10):
        vv=(v+(n*erode[:,None]/size)).astype('f')
        aft=normals(vv)
        ratio=np.einsum('ij,ij->i',aft,before)/denom
        bad=(ratio<.136)&(denom>1.e-23)
        if not np.any(bad):break
        erode[np.unique(ids[bad])]*=.364
    assert np.isfinite(vv).all() and not np.any(bad)
    me.vertices.foreach_set('co',vv.ravel());me.update()
    o['表面']='真实网格起伏，保留天然孔洞，检查位移后所有三角面的朝向。'
    o['最大起伏_mm']=float(np.max(np.abs(erode))*1000.)
    ma=me.materials[0].copy();ma.name='园06b　游廊石峰 · 石灰岩与沉积纹'
    me.materials[0]=ma
    g=Nodes(ma);b=g.make('NewGeometry','峰石表面',-11,361)
    c=g.grain(b.outputs['Position'],7.17,4.,255,285,'水蚀团块')
    m=g.ramp(c,[(.234,(.227,.267,.227)),(.407,(.593,.627,.567)),(.566,(.864,.901,.873)),(.739,(1.133,1.144,1.141))],530,294,'石灰岩冷灰与苔痕')
    g.apply(g.mul(g.get(g.old),m,.631,821,282,'沟壑中的矿斑'),g.old)
    # More fine-scale texture, less of the over-broad emboss that flattened entire planes.
    ma.node_tree.nodes['Bump'].inputs['Distance'].default_value=.0254
    ma.node_tree.nodes['Bump.001'].inputs['Strength'].default_value=.543
    ma.node_tree.nodes['Bump.002'].inputs['Distance'].default_value=.00235
    return dict(faces=len(me.polygons),vertices=len(me.vertices),reversed=0,peak_mm=o['最大起伏_mm'],passes=itr+1)

def seam():
    # Relative to the longer curved tiles the seam is a much rougher, dust-trapping surface.
    old=C.PACK['tile2'];ma=old.copy();ma.name='釉10b　瓦垄搭缝 · 哑光釉边'
    bs=next(t for t in ma.node_tree.nodes if t.type=='BSDF_PRINCIPLED')
    bs.inputs['Specular IOR Level'].default_value=.162
    bs.inputs['Coat Weight'].default_value=.027
    q=bs.inputs['Roughness'];g=Nodes(ma)
    g.alter(q,'ADD',.185,671,-13,'积尘在搭缝')
    for name in ('上檐 · 瓦缝','下檐 · 瓦缝'):
        d=bpy.data.meshes[name]
        d.materials[0]=ma
        # Leave the interlocking edge visible but settle its heel into the mortar.
        v=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',v.ravel())
        v[:,2]-=.00182 if name.startswith('上') else .00261
        d.vertices.foreach_set('co',v.ravel());d.update()
    # Slightly uneven tile junctions on the real mesh. Constant for the entire shot.
    for name in ('上檐 · 瓦垄','下檐 · 瓦垄'):
        d=bpy.data.meshes[name]
        v=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',v.ravel())
        x,y,z=v.T
        v[:,1]+=.00221*np.sin(x*19.72+y*10.449+.443*z)
        v[:,2]+=.00132*np.sin(x*23.91+z*4.969+.717*y)+.00062*np.sin(y*73.86+13.991*x)
        d.vertices.foreach_set('co',v.ravel());d.update()

def carving():
    from pavilion import smooth_roof,CO,F,ROOF,radial
    import acroteria as A
    r,z=smooth_roof(0.,False);r/=CO;z+=F+.215
    b=Batch()
    # Use exact controls from the source casting. Add only the round starts to the chased lines.
    cloud=A.cloud;casting=A.casting;old=Batch.flush
    def caps(dummy,points,tube,key,tip=None,n=19):
        x,y,h=points[0]
        b.bead(x,y,h,tube,key,n=16,m=11)
    try:
        A.cloud=caps;A.casting=lambda *a:None
        Batch.flush=lambda *a,**kw:None
        A.sculpture(r,z,ROOF,lambda *a:None)
    finally:
        A.cloud=cloud;A.casting=casting;Batch.flush=old
    obj=bpy.data.objects['下檐 · 角脊翼兽 01']
    tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get(),deform=False,cage=False)
    # Cast onto the clay itself. Slight offset allows half the gold fillet to bed into the form.
    for side in (1,-1):
        def surface(l,h):
            p,nn,i,d=tree.ray_cast((l+r,side*.418,h+z),(0,-side,0),.762)
            if p is None or p.y*side<.003:return None
            return (l,p.y+side*.00054,h)
        def trace(ctrl,w,key):
            ps=[surface(x,h) for x,h in C.curve(ctrl,27)]
            qs=[];previous=None
            for p in ps:
                if p is None or (previous and abs(p[1]-previous[1])>.038):break
                qs.append(p);previous=p
            if len(qs)>7:
                b.pipe(qs,[w*(.24+.76*sin(pi*(i+.45)/len(qs))**.49)for i in range(len(qs))],key,8)
        # Winding fine incisions, following the forehead, cheek, throat and breast.
        for j in range(3):
            trace([(.246-j*.026,.63),(.247-j*.036,.693),(.157-j*.032,.761),(.037-j*.019,.759-j*.012)],.0044 if j==0 else .0031,'gold' if j==0 else 'honey')
        trace([(.242,.479),(.167,.422),(.117,.432),(.09,.496)],.0056,'honey')
        trace([(.233,.464),(.172,.405),(.129,.411),(.081,.455)],.0031,'gold')
        trace([(.12,.29),(.109,.253),(.079,.218),(-.017,.198)],.0071,'honey')
        trace([(.133,.345),(.105,.281),(.033,.277),(-.062,.254)],.0042,'gold')
        for k in range(3):
            # Nose ring does not cross the nostril.
            trace([(.388-.006*k,.564-.007*k),(.34,.56-.007*k),(.315,.547-.006*k),(.297,.51-.006*k)],.0029,'honey')
        # Collar knops set into the body.
        for i in range(8):
            q=surface(.139-i*.022,.121+.055*i/8)
            if q:b.bead(*q,.0081,'gold',n=11,m=7)
    b.xy_transform(0,0.,x=r,z=z)
    radial(b.flush('翼兽 · 锦纹与掐丝圆头',ROOF),ROOF,8,pi/8,'翼兽 · 锦纹与收口')
    return len(b.f)

def chains():
    # Reuse the original random branch layout, including its stream state.
    import east
    out=Batch()
    def veins(b,x,y,z,length,width,angle,key='ivory',bend=0.,roll=0.,lobes=0,ridge=False):
        d=cos(angle);h=sin(angle)
        if not ridge:return
        pts=[];sizes=[]
        for i in range(17):
            t=.018+.949*i/16;u=width*bend*sin(pi*t)
            fy=width*(.28+.49*sin(pi*t)+roll*t**3)+width*.29*sin(pi*t)**.58
            pts.append((x+d*length*t-h*u,y-fy+.00023,z+h*length*t+d*u))
            sizes.append(width*(.082-.054*t))
        out.pipe(pts,sizes,'ivory' if key=='ivory' else 'honey',8)
    orig=(east.leaf,east.put)
    try:
        east.leaf=veins;east.put=lambda *a:None
        east.flowering()
    finally:
        east.leaf,east.put=orig
    name='贴胎描金 · 叶脉'
    o=out.flush(name+' · 西',east.BLOOM,(0,L.EAST-L.E_GATE['depth']*.5,0))
    C.copy(o,east.BLOOM,name+' · 东',(0,L.EAST+L.E_GATE['depth']*.5,0),pi)
    return len(out.f)

def build():
    data={'rock':limestone()}
    seam()
    data.update(ornament=carving(),leaf=chains())
    import florals,bankside
    data.update(vases=florals.rebuild(),bank=bankside.rootwork())
    print('FINISH',data,flush=True)
    return data
