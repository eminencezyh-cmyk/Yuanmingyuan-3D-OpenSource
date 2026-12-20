"""Chasing and assembly of cast copper. Connect the bands of each nostril and water spout,
close only the return on its back, preserve the water bore and the original decorative cast.
"""
import bpy,bmesh,math,numpy as np,collections
from mathutils import Vector as V
from domains import field
from rainlib import Graph,ma
from brokenwater import assign

def hoops(o):
    me=o.data;bm=bmesh.new();bm.from_mesh(me)
    # Adjacent rings have coincident rims by design. Only these rims may be joined.
    before=len(bm.verts);bounds=[v for v in bm.verts if v.is_boundary]
    bmesh.ops.remove_doubles(bm,verts=bounds,dist=.0000019)
    boundary={e for e in bm.edges if e.is_boundary};new=0;groups=0
    while boundary:
        e=next(iter(boundary));a=e.verts[0];seen={a};todo=[a];rings=set()
        while todo:
            v=todo.pop()
            for edge in v.link_edges:
                if edge.is_boundary:rings.add(edge)
                w=edge.other_vert(v)
                if w not in seen:todo.append(w);seen.add(w)
        assert 30<len(seen)<7800,(o.name,len(seen))
        rims=set(rings)
        loops=[]
        while rims:
            ring={rims.pop()};todo=list(ring)
            while todo:
                z=todo.pop()
                for pt in z.verts:
                    for r in pt.link_edges:
                        if r in rims:rims.remove(r);ring.add(r);todo.append(r)
            loops.append(ring)
        if len(loops)==1 and o.name[0]=='蛇' and len(rings)==104:
            # Seven individual ventral shields are open back plates, not bands.
            # Return each cut edge to the body with a true wall thickness.
            faces={f for v in seen for f in v.link_faces}
            axis=sum((v.co for v in seen),V((0,0,0)))/len(seen);axis.z=0;axis.normalize()
            if sum(f.normal.dot(axis)*f.calc_area() for f in faces)<0:
                bmesh.ops.reverse_faces(bm,faces=list(faces))
            cp={}
            for v in seen:
                normal=v.co+.028*axis;normal.z=0;normal.normalize()
                cp[v]=bm.verts.new(v.co-normal*.00266)
            for f in faces:
                g=bm.faces.new([cp[v] for v in reversed(tuple(f.verts))])
                g.material_index=f.material_index;g.smooth=True
            for z in rings:
                corner=next(iter(z.link_loops));v,w=corner.vert,corner.link_loop_next.vert
                f=bm.faces.new((w,v,cp[v],cp[w]));f.material_index=z.link_faces[0].material_index
                z.smooth=False
            before+=len(seen);new+=len(faces)+len(rings)
            boundary.difference_update(rings)
            continue
        assert len(loops)==2 and len(loops[0])==len(loops[1]),(o.name,len(loops),list(map(len,loops)))
        # Bridge between inner and outer surfaces. No filled disc over either opening.
        edge0=next(iter(loops[0]));mat=edge0.link_faces[0].material_index
        result=bmesh.ops.bridge_loops(bm,edges=list(rings),twist_offset=0)
        for f in result['faces']:f.material_index=mat;f.smooth=False
        assert len(result['faces'])==len(loops[0])
        for z in rings:z.smooth=False
        boundary.difference_update(rings);new+=len(result['faces']);groups+=1
    bm.normal_update()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
    merged=before-len(bm.verts)
    bm.to_mesh(me);bm.free();me.update()
    return groups,merged,new

def darken(original,inside):
    m=original.copy();m.name='铸铜暗部 · '+original.name
    g=Graph(m.node_tree,-1880,-4581);p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED')
    x=p.inputs
    at=g.node('TexCoord').outputs['Object']
    oxide=g.noise(at,178.,3.2,.532)
    strength=.073 if inside else .182
    g.set(x['Coat Weight'],.005 if inside else .051)
    g.set(x['Coat Roughness'],.321 if inside else .286)
    g.set(x['Base Color'],g.mix(g.get(x['Base Color']),(.0029,.00232,.00204,1.),.828 if inside else .55))
    g.set(x['Metallic'],.692 if inside else .836)
    g.set(x['Specular IOR Level'],strength)
    g.set(x['Roughness'],g.plus(.486 if inside else .224,g.times(.247,oxide)))
    return m

def chase():
    m=ma('04f').copy();m.name='紫红铜 · 顺形錾毛与散氧化'
    g=Graph(m.node_tree,-2517,-4635);p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED')
    x=p.inputs
    for bump in list(g.t.nodes):
        if bump.type=='BUMP':
            bump.inputs['Strength'].default_value*=.535 if bump.inputs['Distance'].default_value>.0005 else .762
    stroke=g.node('Attribute','沿额、颊和颈部的毛向');stroke.attribute_name='随形毛向'
    mask=g.node('Attribute','鼻吻、眼缘、鳞板留白');mask.attribute_name='錾刻深浅'
    wet=g.node('TexCoord','本体坐标').outputs['Object']
    a=stroke.outputs['Vector'];mask=mask.outputs['Fac']
    # Coarse combing then a much finer layer of offset, less regular incisions.
    warp=g.node('TexNoise','卷丝偏移');g.set(warp.inputs['Vector'],wet);g.set(warp.inputs['Scale'],33.416);g.set(warp.inputs['Detail'],2.8)
    pos=g.vec('ADD',a,g.vec('MULTIPLY',warp.outputs['Color'],(.0038,.00284,.00276)))
    lines=g.noise(g.vec('MULTIPLY',pos,(1.4,.097,.749)),773.,2.114,.0879)
    scratch=g.invlerp(lines,.46,.727)
    grooves=g.math('POWER',scratch,1.613)
    streak=g.noise(g.vec('MULTIPLY',a,(1.,.316,.841)),317.227,2.8,.211)
    change=g.invlerp(streak,.324,.785)
    dist=g.times(mask,g.plus(.394,g.times(.606,change)))
    fur=g.times(dist,grooves)
    metal=g.get(x['Base Color'])
    mottled=g.noise(wet,18.4,4.21,.387)
    alloy=g.mix(metal,(.597,.524,.493,1.),g.plus(.059,g.times(.338,mottled)),'MULTIPLY','雨中铜色')
    shade=g.mix(alloy,(.313,.246,.199,1),g.times(.559,fur),'MULTIPLY','细槽暗线')
    g.set(x['Base Color'],shade)
    g.set(x['Roughness'],g.plus(.082,g.plus(g.times(.866,g.get(x['Roughness'])),g.times(fur,.093))))
    g.set(x['Coat Weight'],g.times(g.get(x['Coat Weight']),.672))
    g.set(x['Coat Roughness'],g.plus(.028,g.get(x['Coat Roughness'])))
    g.bump(x['Normal'],fur,.000421,.903,'刻丝 · 浅槽与毛束')
    g.get(x['Normal']).node.invert=True
    g.set(x['Coat Normal'],g.get(x['Normal']))
    return m

def furmap(o,s):
    # Recover each animal's forward axis from the actual cast and nozzle in the world.
    # The mesh rotation is baked, so the global Y axis is unsuitable.
    jet=next(x for x in s.objects if '飞行时间 s' in x and x['生肖']==o.name[0])
    q=o.matrix_world.inverted()@V(jet['起点'])
    n=np.array([q.x,q.y]);r=np.linalg.norm(n);n/=r;right=np.array([-n[1],n[0]])
    xyz=field(o.data.vertices,'co',3,'f').astype(float)
    z=xyz[:,2];d=xyz[:,:2]@n;x=xyz[:,:2]@right
    def ramp(t):
        t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
    neck=ramp((.978-z)/.222)*ramp((.207-d)/.165)
    plain=ramp((d-r*.167)/.161)
    cheek=ramp((abs(x)-.032)/.098)*(.775+.225*np.cos(16*z+1.79*d))
    # A curved, slowly varying transverse chart over both cheekbones.
    eye=np.exp(-((d-.135)/.064)**2-((z-1.044)/.048)**2)
    u=x*(1.26-.339*plain)+np.tanh(x/.029)*(.0123*np.sin(d*16.-.326)+.0081*np.cos(z*21.-.762))
    u+=.00533*np.sin(22.41*z+15.71*d+2.86*x)
    w=z+d*.174+np.tanh((d-.17)*9.)*.00987-.0164*eye
    v=d+.031*np.sin(z*17.35)-.0171*np.sin(x*18.)
    f=np.column_stack((u,d+.183*neck*z,(w-1.)*(.914*cheek+.226)+.0137*np.sin(x*19.4)))
    down=np.column_stack((x+.0138*np.cos(z*21.41),z,v))
    f=f*(1.-neck[:,None])+down*neck[:,None]
    # Do not smear the chart through the change of direction at the rear of the jaw.
    f[:,1]=(d+.059*(z-.901))*(1.-neck)+neck*(z-.91)
    weight=ramp((r-d-.015)/.105)*ramp((z-.71)/.119)
    weight*=.616+.384*cheek
    weight*=1.-.853*eye
    weight*=(1.-2.87*(neck*(1-neck)))
    if o.name[0]in '蛇龙鸡':weight*=.112
    if o.name[0]in '兔马牛':weight*=1.18
    assign(o.data,'随形毛向',f,True);assign(o.data,'錾刻深浅',np.clip(weight,0.,1.))
    o['錾毛']='随每尊原有通水口的轴线调整，鼻吻收住，鳞甲与羽管只留浅痕。'

def clean_membranes(s):
    # An isolated patch remaining between two openings can turn over as it falls.
    # Keep the continuous part attached to the lip. Detached drops already have separate trajectories.
    counts=[]
    for o in s.objects:
        if not o.name.startswith('石蚌 · 水膜与裂隙 '):continue
        me=o.data;n=len(me.vertices);keys=me.shape_keys
        bm=bmesh.new();bm.from_mesh(me)
        unseen=set(bm.verts);sections=[]
        while unseen:
            v=unseen.pop();todo=[v];part=[v]
            while todo:
                j=todo.pop()
                for e in j.link_edges:
                    w=e.other_vert(j)
                    if w in unseen:part.append(w);todo.append(w);unseen.remove(w)
            sections.append(part)
        sections.sort(key=len,reverse=True)
        assert len(sections[0])>.905*n
        if len(sections)>1:
            unwanted=[v for island in sections[1:]for v in island]
            bmesh.ops.delete(bm,geom=unwanted,context='VERTS')
            bm.to_mesh(me);me.update()
        bm.free()
        assert all(len(k.data)==len(me.vertices) for k in keys.key_blocks)and len(keys.animation_data.drivers)==6
        counts.append(n-len(me.vertices))
    return counts

def apply(s,new,root):
    metals={'04i':darken(ma('04i'),True),'04e':darken(ma('04e'),False),'04f':chase()}
    results={}
    for o in [o for o in s.objects if '紫红铜兽首' in o.name]:
        groups,merged,returns=hoops(o)
        furmap(o,s)
        for i,m in enumerate(o.data.materials[:]):
            if m.name[:3]in metals:o.data.materials[i]=metals[m.name[:3]]
        results[o.name[0]]=dict(connected_rims=groups,welded=merged,joint_faces=returns)
        print('WELDED',o.name,groups,merged,returns,flush=True)
    assert len(results)==12
    return dict(animal=results,sheet_removed_vertices=clean_membranes(s))
