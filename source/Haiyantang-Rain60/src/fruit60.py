"""Machine the west and east keystones. Keep the stone backing inside the visible carving.
No changes to hand-cut loop normals elsewhere on the original meshes.
"""
from pathlib import Path
import bpy,numpy as np,hashlib
from domains import Blocks,field

def curved_return(q):
    # Extract the section of the original carved fillet at the end of the rail.
    sec=q.reshape(6,-1,3)[0].astype(float)
    base=np.array([-.541,10.608])
    N=np.array([.462,.244]);N=N/np.linalg.norm(N)
    cross=(sec[:,(0,2)]-base)@N
    assert np.isclose(np.ptp(cross),.118,atol=.0001)
    a=np.linspace(-1.776,1.776,181)[:,None]
    x=.469*np.sin(a)
    z=9.985+.699*(1.-np.cos(a))
    # Turn both ends under the backplate and out of view, with the visible fillet unbroken.
    t=np.clip((np.abs(a)-.401)/.697,0.,1.);t=t**2*(3.-2.*t)
    radius=1.-.636*t
    dx=.469*np.cos(a);dz=.699*np.sin(a)
    offset=cross*radius/np.hypot(dx,dz)
    y=-.68+radius*(sec[:,1]+.68)+.18*t
    pos=np.stack([x-dz*offset,y,z+dx*offset],axis=2).reshape(-1,3)
    n=len(sec);idx=np.arange(len(pos),dtype='i4').reshape(-1,n)
    u=idx[:-1];v=np.roll(u,-1,axis=1)
    faces=np.stack([u,v,v+n,u+n],axis=2).ravel()
    lp=np.r_[faces,idx[0,::-1],idx[-1]]
    size=np.r_[np.full(faces.size//4,4,dtype='i4'),n,n].astype('i4')
    return pos,lp,size

def apply(s,new,root):
    f=Path(__file__).with_name('relief.npz')
    data=np.load(f,allow_pickle=False)
    P=data['pos'];F=data['tri'];G=data['normals']
    assert F.shape[1]==3 and len(P)==len(G)and len(F)>50000
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    pairs=tree.overlap(tree)
    bad=[(i,j)for i,j in pairs if i<j and not set(F[i]).intersection(F[j])]
    print('RELIEF SELF',len(pairs),len(bad),bad[:3],flush=True)
    assert not bad
    del tree,bad,pairs
    report=[]
    for loc,seat in [('西面正中',311),('东面正中',275)]:
        ob=next(o for o in s.objects if o.name.startswith(loc+' · 冠饰'))
        prior=ob.data;D=Blocks(prior)
        remove=[seat,seat+23,seat+32,*range(seat+41,seat+59)]
        assert prior.users==1 and prior.has_custom_normals and len(prior.uv_layers)==0
        assert np.allclose(D.centers[seat+41],[-.239,-.879,10.751],atol=.003)
        assert np.allclose(D.centers[seat+58],[.0,-.856,10.193],atol=.003)
        assert abs(D.centers[seat+32,0]-.092)<.003
        keep=np.ones(len(D.length),bool);keep[remove]=False
        verts=keep[D.id];faces=keep[D.faces];loops=verts[D.lp]
        assert np.sum(loops)==np.sum(D.sides[faces])
        # Under-leaves stay beneath both large acanthus leaves.
        for i in [seat+3,seat+4,seat+18,seat+19]:
            D.points(i)[:,1]+=.061
        remap=np.cumsum(verts,dtype='i4')-1
        Q,L,K=curved_return(D.points(seat))
        n0=int(verts.sum());n1=n0+len(Q)
        pos=np.concatenate([D.v[verts],Q.astype('f'),P])
        loop=np.r_[remap[D.lp[loops]],L+n0,F.ravel()+n1].astype('i4')
        size=np.r_[D.sides[faces],K,np.full(len(F),3,dtype='i4')]
        start=size.cumsum(dtype='i4')-size
        mat=np.r_[D.mat[faces],np.full(len(K),D.slot[seat],dtype='i4'),np.full(len(F),D.slot[seat+42],dtype='i4')].astype('i4')
        smooth=np.r_[D.smooth[faces],np.ones(len(K)+len(F),dtype=bool)]
        smooth[len(smooth)-len(F)-2:len(smooth)-len(F)]=False
        norm=np.concatenate([field(prior.corner_normals,'vector',3,'f')[loops],np.zeros((len(L),3),'f'),G[F.ravel()]])
        assert len(norm)==len(loop) and size.sum()==len(loop)
        m=bpy.data.meshes.new(loc+' · 回纹与悬果石雕')
        for material in prior.materials:m.materials.append(material)
        m.vertices.add(len(pos));m.vertices.foreach_set('co',pos.ravel())
        m.loops.add(len(loop));m.loops.foreach_set('vertex_index',loop)
        m.polygons.add(len(size));m.polygons.foreach_set('loop_start',start)
        m.polygons.foreach_set('material_index',mat);m.polygons.foreach_set('use_smooth',smooth)
        m.update(calc_edges=True)
        m.normals_split_custom_set(norm)
        assert np.isfinite(pos).all() and np.min(field(m.polygons,'area',1,'f'))>1.e-14
        ob.data=m
        report.append([ob.name,len(prior.polygons),len(m.polygons)])
        bpy.data.meshes.remove(prior)
        del m,D,norm,mat,loop,size,start,pos
    return dict(carvings=report,berries=26,returns=4,undercut_leaves=8,pendant_triangles=len(F),
        solid_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),self_intersections=0)
