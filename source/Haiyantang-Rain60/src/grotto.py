"""Re-seat the water-smoothed rockery at the surveyed block centres in the earlier .blend.
GlTF accessors are parsed as data. The material is lit and shaded in the same world as the adjacent stone.
Scans: Kless Gyzen / Poly Haven, Rock Moss Set 01 & 02, CC0. See docs/rock-source.json.
"""
import numpy as np,bpy,hashlib,json,random,math
from mathutils import Matrix,Vector as V,Euler
from math import pi,tau,sin,cos
from rainlib import Graph,basic,mesh,ma
from finish60 import lamp
from pathlib import Path
rng=random.Random(188767);U=rng.uniform
def read(root,n,registry):
    nm=f'rock_moss_set_0{n}';base=root/'media/Grotto'/nm
    glt=base/(nm+'_2k.gltf');binary=base/(nm+'.bin')
    def verify(file):
        assert hashlib.sha256(file.read_bytes()).hexdigest()==registry[file.relative_to(root).as_posix()]
    verify(glt);verify(binary)
    info=json.loads(glt.read_text('utf8'));buf=binary.read_bytes()
    def part(ix,dim=3):
        entry=info['accessors'][ix];view=info['bufferViews'][entry['bufferView']]
        dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'<u1'}[entry['componentType']]
        assert 'byteStride'not in view
        count=entry['count'];start=view.get('byteOffset',0)+entry.get('byteOffset',0)
        return np.frombuffer(buf,dtype=dt,count=count*dim,offset=start).reshape(-1,dim).copy()
    m=basic('R60 · 叠石实测 / '+str(n),(.095,.12,.105),.359,.013,0.,0.,1.526)
    g=Graph(m.node_tree,-2375,620)
    p=next(node for node in g.t.nodes if node.type=='BSDF_PRINCIPLED')
    coord=g.node('TexCoord').outputs['UV'];pos=g.pos()
    def texture(c):
        file=base/'textures'/(nm+'_'+c+'_2k.jpg');verify(file)
        im=bpy.data.images.load(str(file));im.colorspace_settings.name='sRGB'if c=='diff'else'Non-Color'
        im.pack();assert im.packed_file
        im.filepath='//'+file.relative_to(root).as_posix()
        a=g.node('TexImage',im.name);a.image=im;g.set(a.inputs['Vector'],coord)
        return a.outputs[0]
    dif=texture('diff');gl=texture('nor_gl');rough=texture('rough')
    # The wet band is anchored in metres, not in texture coordinates.
    separate=g.node('SeparateXYZ');g.set(separate.inputs[0],pos)
    zz=separate.outputs['Z'];stria=g.noise(g.vec('MULTIPLY',pos,(1.12,1.01,3.12)),5.873,5,.56)
    moisture=g.invlerp(g.plus(zz,g.times(stria,.174)),.586,.194)
    tint=g.mix(dif,(.533,.608,.637,1),.914,'MULTIPLY','冷灰润石')
    grey=g.node('HueSaturation','苔与风化');g.set(grey.inputs['Color'],tint)
    g.set(grey.inputs['Saturation'],.578);g.set(grey.inputs['Value'],g.plus(1.017,g.times(moisture,-.353)))
    g.set(p.inputs['Base Color'],grey.outputs[0])
    norm=g.node('NormalMap','凹穴 / 扫描法线');g.set(norm.inputs[0],.86);g.set(norm.inputs[1],gl)
    g.set(p.inputs['Normal'],norm.outputs[0])
    g.bump(p.inputs['Normal'],g.noise(pos,418.,4,.243),.00094,.28,'砂粒')
    g.set(p.inputs['Roughness'],g.plus(g.times(rough,.517),g.plus(.168,g.times(-.107,moisture))))
    wet=g.invlerp(g.plus(g.times(.699,stria),g.times(.456,moisture)),.196,.842)
    g.set(p.inputs['Coat Weight'],g.plus(g.times(wet,.633),.127))
    g.set(p.inputs['Coat IOR'],1.333);g.set(p.inputs['Coat Roughness'],g.plus(.155,g.times(wet,-.096)))
    g.set(p.inputs['Coat Normal'],g.get(p.inputs['Normal']))
    models=[]
    for j,it in enumerate(info['meshes']):
        primitive,=it['primitives'];attrs=primitive['attributes']
        def coords(k):
            raw=part(attrs[k]);return raw[:,[0,2,1]]*np.array([1.,-1.,1.],dtype='f')
        v=coords('POSITION');normal=coords('NORMAL')
        uv=part(attrs['TEXCOORD_0'],2);uv[:,1]=1.-uv[:,1]
        tris=part(primitive['indices'],1).ravel().astype('i4')
        assert tris.min()>=0 and tris.max()<len(v) and len(tris)%3==0
        v-=.5*(v.max(axis=0)+v.min(axis=0));size=np.ptp(v,axis=0)
        me=bpy.data.meshes.new('实测石纹 '+str(n)+' / '+str(j+1))
        me.from_pydata(v.tolist(),[],tris.reshape(-1,3).tolist());me.materials.append(m)
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),np.bool_))
        me.uv_layers.new(name='石皮').data.foreach_set('uv',np.ascontiguousarray(uv[tris]).ravel())
        me.normals_split_custom_set_from_vertices(normal.tolist());me.update()
        me['来源']='https://polyhaven.com/a/'+nm
        models.append((me,v,size))
    return models
def apply(s,new,root):
    col=new('R60 · 石蚌之下 / 滴水叠石')
    registry={row['file']:row['sha256'] for row in json.loads((root/'docs/rock-source.json').read_text('utf8'))}
    library=read(root,1,registry)+read(root,2,registry)
    assert len(library)==13
    old=next(o for o in s.objects if '蚌下叠石 · 泄水山子'in o.name)
    old.hide_render=True;old.hide_viewport=True
    p=np.empty(len(old.data.vertices)*3,'f');old.data.vertices.foreach_get('co',p)
    p=p.reshape(-1,3)+np.asarray(old.location)
    assert len(p)==180*60+108*70
    ranges=[p[:60*180].reshape(60,180,3),p[60*180:].reshape(70,108,3)]
    transforms=[]
    def rock(j,ctr,size,kind):
        avoid=[k for x,y,k in transforms if abs(ctr[0]-x)+abs(ctr[1]-y)<.89]
        pref=[i for i in range(len(library))if i not in avoid]or list(range(len(library)))
        i=rng.choice(pref)
        me,v,raw=library[i]
        oz=bpy.data.objects.new(('山根','叠石','溅岸')[kind]+' · '+str(j+1).zfill(3),me);col.objects.link(oz)
        # Plan area and elevation are kept close to the existing mount. Small angular variation
        # follows the fall line around the shell and keeps the surface from looking tiled.
        asp=(size[0]/size[1])**.48
        turn=math.atan2(ctr[1]+18.17,ctr[0])+.424
        yaw=turn+U(-1.09,1.54)
        tilt=U(-.492,.464) if kind<2 else U(-.172,.236)
        pitch=U(-.403,.379)
        if kind==1 and size[2]>1.139*min(size[:2]):pitch+=U(.38,.79)
        E=Euler((tilt,pitch,yaw));R=np.array(E.to_matrix())
        # Fit after rotation by local up, without flattening the scan.
        radius=math.sqrt(size[0]*size[1])
        dims=np.array([radius*U(.978,1.247)*asp,radius*U(.953,1.257)/asp,np.clip(size[2],.594*radius,1.177*radius)])
        scale=dims/raw
        silhouette=(v*scale)@R.T;span=np.ptp(silhouette,axis=0)
        stretch=np.clip(size[2]/span[2],.712,1.365)
        scale[2]*=stretch
        ext=(v*scale)@R.T;span=np.ptp(ext,0)
        mod=np.clip((size[:2]/span[:2]).mean(),.824,1.29)
        scale*=mod*1.066
        if kind==0 and j>=45:scale*=1.057
        ext=(v*scale)@R.T
        centre=ctr-(ext.max(axis=0)+ext.min(axis=0))*.5
        if kind==2:centre[2]=.184-U(.12,.26)*size[2]
        if abs(centre[0])>1.45:
            side=math.copysign(1.,centre[0])
            # Keep the top stones out of the seat and cornice. Retain a small bed under the plinth.
            pt=ext+centre
            along=.85149*(pt[:,0]*side-2.53)-.52437*(pt[:,1]+18.93)
            across=.52437*(pt[:,0]*side-2.53)+.85149*(pt[:,1]+18.93)
            near=(across>-.841)&(pt[:,2]>1.162)
            if np.any(near):
                shift=np.clip(along[near].max()+.143,0.,.72)
                centre+=shift*np.array([-.85149*side,.52437,0.])
            elif np.max(pt[:,2])>.86:
                cover=(across>-.791)&(pt[:,2]>.475)
                if np.any(cover):
                    centre+=np.clip(along[cover].max()-.13,0.,.245)*np.array([-.85149*side,.52437,0.])
        oz.location=centre;oz.rotation_euler=E;oz.scale=scale
        transforms.append((*ctr[:2],i))
        return oz
    n=0
    for kind,points in enumerate(ranges):
        for pts in points:
            mid=(pts.max(axis=0)+pts.min(axis=0))*.5;size=np.ptp(pts,axis=0)
            rock(n,mid,size,kind);n+=1
    for j in range(28):
        angle=U(.243,pi-.203);q=U(.915,1.068)
        x,y=2.83*q*cos(angle),-18.123-2.832*q*sin(angle)
        size=U(.105,.395)
        rock(n,np.array([x,y,.067]),np.array([size,size*U(.67,1.26),size*U(.55,1.08)]),2);n+=1
    lamp(col,'烟雨 · 山石隙间的擦光',(-3.75,-21.881,2.24),(-2.07,-19.92,.614),(.572,.821,.951),17.13,1.2,.547,False,94)
    return dict(unique_rocks=len(library),instances=n,cached_triangles=sum(len(m.polygons)for m,_,_ in library),
                source_face_count=len(old.data.polygons),source='Poly Haven / Rock Moss Set 01, Rock Moss Set 02')
