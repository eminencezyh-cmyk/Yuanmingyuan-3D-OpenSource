"""The west view past the Xianfashan forecourt. The far court is a skyline model only.
Coordinates are shared with our previous film. Do not use the silhouette meshes for close views.
"""
import numpy as np,math,random
from math import cos,sin,tau,sqrt
import layout as L
from evidence import ROOT,DOC,read,sha
def realign(rows):
    # Keep the existing horticultural survey stable, but make room for the three visible buildings.
    rng=random.Random(70211);fixed=[];moved=[]
    for idx,row in enumerate(rows):
        x,y,z=row['position']
        if row['zone']=='beyond' and -182<y<-99 and -63<x<20:
            moved.append((idx,row))
        else:fixed.append((x,y))
    for i,(idx,row) in enumerate(moved):
        for n in range(400):
            x=rng.uniform(-112,-65) if i%2 else rng.uniform(26,106)
            y=rng.uniform(-198,-112)
            if min((x-u)**2+(y-v)**2 for u,v in fixed)>7.61**2:break
        else:raise RuntimeError('neighbour clearance')
        row['position'][:2]=[round(x,5),round(y,5)]
        fixed.append((x,y))
    return len(moved)
def haze(key,name,tint,k):
    import palette as P
    ma,g,bs,out=P.start(name,key,tint,.843)
    bs.inputs['Specular IOR Level'].default_value=.129
    bs.location=(475,496)
    depth=g.node('CameraData',-703,-216).outputs['View Distance']
    mul=g.node('Math',-309,-196);mul.operation='MULTIPLY'
    g.hook(depth,mul.inputs[0]);mul.inputs[1].default_value=-1./k
    trans=g.node('Math',-93,-179);trans.operation='EXPONENT';g.hook(mul.outputs[0],trans.inputs[0])
    mist=g.node('Emission',411,14,'远景薄雾')
    mist.inputs['Color'].default_value=(.476,.551,.646,1.);mist.inputs['Strength'].default_value=.711
    blend=g.node('MixShader',927,261)
    g.hook(trans.outputs[0],blend.inputs[0]);g.hook(mist.outputs[0],blend.inputs[1]);g.hook(bs.outputs[0],blend.inputs[2])
    g.hook(blend.outputs[0],out.inputs[0])
    return ma
def mesh(label,collection,v,f,materials,c,smooth=False):
    import bpy
    assert len(c)==len(f)and c.min()>=0 and c.max()<len(materials)
    m=bpy.data.meshes.new(label)
    m.vertices.add(len(v));m.vertices.foreach_set('co',np.asarray(v,'f').ravel())
    m.loops.add(f.size);m.loops.foreach_set('vertex_index',np.asarray(f,'i').ravel())
    m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
    for mat in materials:m.materials.append(mat)
    m.polygons.foreach_set('material_index',np.asarray(c,'i').ravel())
    if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    m.update(calc_edges=True)
    if m.validate(verbose=False,clean_customdata=False):raise ValueError(label)
    ob=bpy.data.objects.new(label,m);collection.objects.link(ob);return ob
def skyline():
    import bpy,craft as C,terrain
    col=C.layer('园西　双塔与远瀛观远景',terrain.DIST)
    p=ROOT/'assets'/'Dawn-West.npz';q=read(DOC/'Dawn-West.json')
    assert sha(p)==q['sha256']
    materials=[haze('adj'+str(i),'远院　'+tag,tint,4383.)for i,(tag,tint)in enumerate([
        ('白石','b8ae9e'),('阴线','998f7f'),('赭色釉瓦','976136'),('蓝色釉瓦','294052'),('鎏金铜','936638'),('窗木','322e29'),('西院草木','343f23'),('庭院砾地','987d67')])]
    y0=-L.OFFSET_DSF[1]
    with np.load(p,allow_pickle=False)as ar:
        for k,cn in zip(('hall','arch','pagodas'),('远瀛观与两侧钟亭','大水法主龛','两座十三级水塔')):
            o=mesh(cn+' · 远景',col,ar[k+'_xyz'],ar[k+'_tri'],materials,ar[k+'_material'])
            o.location=(0,y0,0)
            o['使用范围']='仅供园外远眺。近景请用《朝露》工程。'
            o['原模型']=q['original'];o['相距（米）']=-y0
    b=C.Batch()
    # Shallow, dark bed beneath the three distant basins.
    for side in (-1,1):
        b.post(0,y0+side*31.6,-.155,9.71,.219,'adj3',n=48)
    b.post(-12.8,y0,-.43,8.98,1.159,'adj3',n=64)
    b.flush('远景 · 三池暗水',col)
def shelter():
    import craft as C,terrain
    col=C.layer('园西　林海与缓坡',terrain.DIST)
    b=C.Batch()
    b.box(0,-572.93,-3.286,1244.78,763.64,5.734,'lawn')
    b.flush('西界林下缓坡底土',col)
def behind(m):
    # The distant collection shares one additional datablock per botanical variety.
    ma=m.copy();ma.name='远林　'+m.name
    t=ma.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    socket=out.inputs[0].links[0].from_socket
    x,y=out.location[:]
    def add(tail,a,b):
        n=t.nodes.new('ShaderNode'+tail);n.location=(x+a,y+b);return n
    out.location.x+=989
    depth=add('CameraData',-4,-345)
    mul=add('Math',174,-269);mul.operation='MULTIPLY';mul.inputs[1].default_value=-1./2358.
    trans=add('Math',411,-289);trans.operation='EXPONENT'
    mist=add('Emission',404,-86);mist.inputs[0].default_value=(.451,.54,.589,1.);mist.inputs[1].default_value=.73
    blend=add('MixShader',729,0)
    for a,b in ((depth.outputs['View Distance'],mul.inputs[0]),(mul.outputs[0],trans.inputs[0]),
             (trans.outputs[0],blend.inputs[0]),(mist.outputs[0],blend.inputs[1]),(socket,blend.inputs[2]),(blend.outputs[0],out.inputs[0])):
        t.links.new(a,b)
    return ma
def stand():
    # Real, shared botanical meshes in the front three hundred metres. A dedicated layer
    # keeps this contextual woodland outside the list of measured garden plantings.
    import craft as C,terrain,planting
    col=C.layer('园西　过渡林带',terrain.DIST)
    trees=list(C.layer(planting.MAIN).all_objects)
    templates={o.get('树模'):o for o in trees if o.get('树模','').startswith('woods') and not o.animation_data}
    if not templates:return
    keys=sorted(templates)
    avoid=[(o.location.x,o.location.y)for o in trees if o.location.y<-115]
    rng=random.Random(83261);n=0
    for k in range(11):
        for ix in range(-17,18):
            x=ix*11.2+rng.uniform(-4.3,4.3);y=-197.7-11.23*k+rng.uniform(-5.41,5.41)
            if abs(x)>(159.-y)*.46:continue
            if min((x-u)**2+(y-v)**2 for u,v in avoid)<6.9**2:continue
            z=-.198 if y>-253.73 and abs(x)<136.8 else -.65
            avoid.append((x,y))
            source=templates[rng.choice(keys)]
            h=rng.uniform(1.022,1.888)+.18*cos(x*.082-y*.11)
            sc=h*rng.uniform(.816,1.154)
            loc=(x,y,z);title=f'远林 · 西面 {n+1:03d}'
            o=C.copy(source,col,title,loc,rng.uniform(0,tau),(sc,sc*rng.uniform(.858,1.133),h))
            for key in ('树位','树模'):
                if key in o:del o[key]
            o['林带']='园西过渡林';o.display_type='BOUNDS';n+=1
    C.step('Western woodland',instances=n)
    far=C.layer('园西　林海与缓坡');fogged={};count=0;reused={}
    for k in range(17):
        yy=-320.-16.4*k-.74*k*k;span=.411*(148.-yy)
        pitch=12.93+.461*k
        for j in range(-math.ceil(span/pitch),math.ceil(span/pitch)+1):
            x=j*pitch+rng.uniform(-.442,.442)*pitch;y=yy+rng.uniform(-8.,8.)
            source=templates[rng.choice(keys)]
            h=(rng.uniform(1.127,1.967)+.274*cos(x*.0667-y*.087))*(1+.012*k)
            sc=h*rng.uniform(.942,1.298)
            o=C.copy(source,far,f'西山脚下 · 林梢 {count+1:03d}',(x,y,-.663),rng.uniform(0,tau),(sc,sc*rng.uniform(.854,1.199),h))
            for key in ('树位','树模'):
                if key in o:del o[key]
            identity=source.data.name
            if identity not in reused:
                data=source.data.copy();data.name='远景 · '+identity
                for i,m in enumerate(source.data.materials):
                    if m.name not in fogged:fogged[m.name]=behind(m)
                    data.materials[i]=fogged[m.name]
                reused[identity]=data
            o.data=reused[identity]
            o.visible_diffuse=False;o.display_type='BOUNDS';count+=1
    C.step('Far woodland',instances=count)
def land():
    skyline();shelter()
