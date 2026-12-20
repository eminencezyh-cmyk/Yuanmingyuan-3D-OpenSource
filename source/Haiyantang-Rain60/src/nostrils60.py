"""Sculpt nostril bowls into the original casting rather than separate bright rim pieces."""
import bpy,numpy as np,bmesh,hashlib
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from pathlib import Path
from brokenwater import unit
from domains import field
from castfinish import furmap
from rainlib import Graph
# Half axes, lift of the outward tip, excavation in mm.
SHAPE={'鼠':(5.43,3.36,.31,2.83),'牛':(20.15,13.5,.34,14.95),'兔':(5.72,3.86,.4,3.57),
       '龙':(20.44,14.13,-.29,16.14),'蛇':(11.5,6.53,.31,7.41),'羊':(14.32,7.56,-.53,8.83),
       '猴':(5.85,3.87,.198,3.64),'鸡':(11.83,5.84,.39,5.61)}
def ease(u):
    t=np.clip(u,0.,1.);return t*t*(3.-2.*t)
def resculpt(s):
    from spring60 import contacts
    p=Path(__file__).with_name('nares.npz');atlas=np.load(p)
    casts=[];seen=set()
    for z,shape in SHAPE.items():
        wide,tall,angle,depth=shape
        rim=wide*1.91+4.
        o=next(o for o in s.objects if o.name.startswith(z+' · 紫红铜兽首'))
        jet=next(j for j in s.objects if j.get('生肖')==z and '飞行时间 s' in j)
        Z=np.array([0.,0.,1.]);D=np.array(jet['起点'])-np.array(o.matrix_world.translation)
        D=unit(D-Z*D[2]);X=np.cross(Z,D);m=o.data
        centers=atlas[z+'a']*1000.
        raw=field(m.vertices,'co',3,'f').astype('d')*1000
        base=np.unpackbits(atlas[z+'m'],count=len(raw))>0;idx=atlas[z+'e']
        assert np.max(abs(raw[idx]-atlas[z+'p']*1000))<.003 and not base[idx].any()
        # Subdivide only the facial patch supporting the two openings.
        dist=np.minimum(*[np.linalg.norm(raw-c,axis=1) for c in centers])
        pick=(dist<rim)&base
        tri=field(m.loop_triangles,'vertices',3)
        cap=tri[pick[tri].any(axis=1)]
        ui,rev=np.unique(cap.ravel(),return_inverse=True)
        skin=BVHTree.FromPolygons(raw[ui].tolist(),rev.reshape(-1,3).tolist(),all_triangles=True)
        poses=[]
        for c in centers:
            side=np.sign(c@X);close=base&(np.linalg.norm(raw-c,axis=1)<max(6.61,.51*wide))
            assert close.sum()>4
            a=raw[close];_,_,vec=np.linalg.svd(a-a.mean(0),full_matrices=False)
            n=vec[-1];n=n if n@(D+.8*side*X+.6*Z)>0 else -n
            pt=skin.ray_cast(c+12.*n,-n,26.)[0]
            if pt is None:pt=skin.find_nearest(c)[0]
            pt=np.array(pt)
            assert np.linalg.norm(pt-c)<10.,(z,pt,c)
            L=unit(np.cross(n,Z))*side;B=unit(np.cross(L,n))*side
            u=L*np.cos(angle)+B*np.sin(angle);v=B*np.cos(angle)-L*np.sin(angle)
            poses.append((pt,n,u,v))
        bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
        edges=list({e for i in np.flatnonzero(pick)for e in bm.verts[int(i)].link_edges})
        bmesh.ops.delete(bm,geom=[bm.verts[int(i)]for i in idx],context='VERTS')
        steps=6 if wide<8 else 4 if wide<16 else 3
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=steps,use_grid_fill=True,smooth=.04,use_smooth_even=True)
        bm.normal_update();bm.to_mesh(m);bm.free();m.update()
        coords=field(m.vertices,'co',3,'f').astype('d')*1000.
        delta=np.zeros_like(coords);mask=np.zeros(len(coords),dtype='f')
        patch=np.zeros(len(coords),bool)
        for pt,n,u,v in poses:
            d=coords-pt;des=np.linalg.norm(d,axis=1);keep=des<rim
            w=d[keep];x=w@u/wide;y=w@v/tall;h=w@n
            patch[keep]=True
            # The inner corner tapers to a slit and the upper wing rises into a shallow crest.
            y=y+.155*x*x-.074*x
            r=np.hypot(x,y)*(1.-.126*np.clip(x,-1.,1.)+.045*np.clip(y,-1.,1.))
            g=ease((h+.92*wide)/(.54*wide))*ease((.65*wide-h)/(.32*wide))*ease((rim-des[keep])/(.53*wide))
            bowl=-depth*np.exp(-((r/.721)**3.67))
            crest=depth*(.215+.086*np.clip(y,-1.,1.)+.054*np.clip(x,-1.,1.))*np.exp(-((r-1.037)/.233)**2)
            back=depth*.119*np.exp(-((r-1.25)/.59)**2)
            lift=(bowl+crest+back)*g
            delta[keep]+=lift[:,None]*n
            mask[keep]=np.maximum(mask[keep],ease((.926-r)/.37)*g)
        tri=field(m.loop_triangles,'vertices',3)
        active=tri[patch[tri].any(axis=1)]
        ids,fi=np.unique(active.ravel(),return_inverse=True)
        local=fi.reshape(-1,3)
        original=contacts(coords[ids],local)
        for strength in [1.,.92,.81,.687,.54,.44,.33]:
            points=coords+strength*delta
            hits=contacts(points[ids],local)
            if hits<=original:break
        print('NOSE',z,len(ids),round(float(mask.sum()),1),'RELIEF',strength,'SELF',original,hits,flush=True)
        assert hits<=original and mask.sum()>4
        m.vertices.foreach_set('co',np.ascontiguousarray(points*.001,dtype='f').ravel())
        shade=m.attributes.new('鼻翼凹色','FLOAT','POINT');shade.data.foreach_set('value',mask)
        m.update()
        for key in ('随形毛向','錾刻深浅'):
            if key in m.attributes:m.attributes.remove(m.attributes[key])
        furmap(o,s)
        seen.add(next(mm for mm in m.materials if mm.name.startswith('紫红铜')))
        casts.append(dict(sign=z,replaced=6,profile=shape,scale=strength,vertices=len(ids),contacts_before=original,contacts_after=hits))
    # Wet bronze continues unbroken around the rim. Only the recessed portion darkens.
    for m in seen:
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        graph=Graph(m.node_tree,-2490,-180)
        attr=graph.node('Attribute','鼻翼内凹');attr.attribute_name='鼻翼凹色'
        wt=attr.outputs['Fac']
        base=graph.get(b.inputs['Base Color'])
        graph.set(b.inputs['Base Color'],graph.mix(base,(.163,.144,.132,1.),wt,'MULTIPLY','内口沉色'))
        graph.set(b.inputs['Roughness'],graph.plus(graph.get(b.inputs['Roughness']),graph.times(wt,.19)))
    return dict(heads=casts,cut_bowls=2*len(casts),source_sha=hashlib.sha256(p.read_bytes()).hexdigest(),
                program_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
