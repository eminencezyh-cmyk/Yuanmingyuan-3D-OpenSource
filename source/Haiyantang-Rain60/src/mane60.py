"""Recut the forelock and nostril bowls of the horse using the project casting as support.
The public exhibition views inform the bust's direction and sheen. No photo geometry or textures are used.
"""
import bpy,bmesh,math,random,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from math import pi,tau,sin,cos
from domains import field
from brokenwater import unit
from rainlib import Graph,Shape
R=random.Random(7723187);U=R.uniform

def apply(s,new,root):
    ob=next(o for o in s.objects if o.name.startswith('马 · 紫红铜兽首'))
    me=ob.data;bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
    jet=next(q for q in s.objects if '飞行时间 s'in q and q['生肖']=='马')
    F=ob.matrix_world.inverted()@V(jet['起点']);F.z=0.;F.normalize()
    X=V((-F.y,F.x,0));Z=V((0.,0.,1.))
    W=np.array([X,F,Z]);raw=field(me.vertices,'co',3,'f').astype(float);loc=raw@W.T
    old_locks=[];skull=[];lenses=[];nosebits=[]
    seen=set()
    for v in bm.verts:
        if v.index in seen:continue
        part=[v];todo=[v];seen.add(v.index)
        while todo:
            for edge in todo.pop().link_edges:
                for w in edge.verts:
                    if w.index not in seen:
                        seen.add(w.index);todo.append(w);part.append(w)
        ii=[v.index for v in part];avg=loc[ii].mean(0)
        if len(ii)>80000:skull=ii
        if len(ii)in [746,312] and avg[2]>1.13 and -.043<avg[1]<.093:old_locks.append(part)
        if len(ii) in [572,574,470] and avg[1]>.323 and avg[2]>.978:nosebits.append(part)
        if len(ii)==574 and avg[1]>.325 and avg[2]>.981:lenses.append(avg)
    assert len(old_locks)==32 and len(skull)>80000 and len(lenses)==2,(len(old_locks),len(skull),len(lenses))
    # The drilled openings are part of the skin itself. Remove the earlier three-piece
    # collars and their dark backing lenses. Subdivide only the nose, preserving all other landmarks.
    assert len(nosebits)==6,len(nosebits)
    me.calc_loop_triangles();tri=field(me.loop_triangles,'vertices',3)
    isbase=np.zeros(len(raw),bool);isbase[skull]=True
    skin=BVHTree.FromPolygons(loc.tolist(),tri[isbase[tri[:,0]]].tolist(),all_triangles=True)
    pick=np.minimum(*[np.linalg.norm(loc-center,axis=1)for center in lenses])<.041
    nearby=[bm.verts[i] for i in np.flatnonzero(pick&isbase)]
    edges=list({e for v in nearby for e in v.link_edges})
    bmesh.ops.delete(bm,geom=[v for part in old_locks+nosebits for v in part],context='VERTS')
    bmesh.ops.subdivide_edges(bm,edges=edges,cuts=4,use_grid_fill=True,smooth=.064,use_smooth_even=True)
    depth=bm.verts.layers.float.new('鼻翼凹色')
    bm.verts.index_update();bm.verts.ensure_lookup_table()
    ctr=np.array([v.co for v in bm.verts])@W.T
    moved=ctr.copy();shade_mask=np.zeros(len(ctr));shift=np.zeros(len(ctr))
    for center in lenses:
        side=1. if center[0]>0 else -1.
        # The original nasal axis was too far out of the plane. Derive a local tangent on the cast.
        sample=loc[isbase&(np.linalg.norm(loc-center,axis=1)<.006)]
        _,_,vh=np.linalg.svd(sample-sample.mean(0),full_matrices=False)
        n=vh[-1];n=n if n[2]>0 else -n
        origin=np.array(skin.ray_cast(center+n*.024,-n,.053)[0])
        tilted=np.array([.401*side,-.663,-.182])
        u=unit(tilted-n*np.dot(n,tilted));v=unit(np.cross(u,n))*side
        d=ctr-origin
        x=d@u/.0128;y=d@v/.02184;z=d@n
        x=x+.143*y*y-.048*y;rr=np.hypot(x,y)
        r=rr*(1.+.092*np.clip(y,-1.,1.)+.053*np.clip(x,-1.,1.))
        ok=np.clip((z+.028)/.017,0.,1.)*np.clip((.014-z)/.007,0.,1.)*np.clip((.04-np.linalg.norm(d,axis=1))/.008,0.,1.)
        hollow=-.01372*np.exp(-((r/.749)**3.89))
        mound=(.00461+.001394*np.clip(x,-1.,1.)-.000856*np.clip(y,-1.,1.))*np.exp(-((r-1.062)/.216)**2)
        roll=.00247*np.exp(-((r-1.21)/.528)**2)
        disp=(hollow+mound+roll)*ok
        lay=np.clip((.95-r)/.402,0.,1.)
        shade_mask=np.maximum(shade_mask,ok*(lay*lay*(3.-2.*lay)))
        moved+=disp[:,None]*n
        shift+=np.abs(disp)
    for i in np.flatnonzero((shift>1.e-8)|(shade_mask>0)):
        vx=bm.verts[int(i)];vx.co=V(moved[i]@W);vx[depth]=float(shade_mask[i])
    original=next(k for k,m in enumerate(me.materials)if m.name.startswith('紫红铜'))
    shade=next(k for k,m in enumerate(me.materials)if m.name.startswith('04b'))
    bright=next(k for k,m in enumerate(me.materials)if m.name.startswith('04g'))
    # Each lock follows the skull, folds over its neighbours and splits into partially nested ribs.
    # The projected height, end time and waviness vary across the brow.
    total=0;pieces=0
    def lock(side,i,x0,fan,start,end,width,height,phase,offset):
        nonlocal total,pieces
        nt=72;na=48
        v=np.linspace(0,1,nt);u=np.arange(na)[None,:]*tau/na
        run=start+(end-start)*v
        tip=np.clip((v-.652)/.348,0.,1.)
        arc=np.sin(pi*v)
        ss=.5-.5*np.cos(np.pi*v)
        vol=.0019*np.sin(v*9.2+phase)+.00174*np.sin(v*7.4+phase*1.63)
        x=side*(x0+fan*ss+.0117*np.sin(pi*v)*(.6+i*.071)+vol)
        x+=side*tip**1.64*(.0043*np.sin(tip*5.81+phase*.41)-.0034)
        P=[]
        for a,b in zip(x,run):
            q=skin.ray_cast((a,b,1.32),(0,0,-1),.396)[0]
            if q is None:raise RuntimeError((a,b))
            P.append(q)
        pos=np.asarray(P)
        for _ in range(3):pos[1:-1]=(pos[:-2]+2.*pos[1:-1]+pos[2:])*.25
        T=unit(np.gradient(pos,axis=0))
        axis=unit(np.stack((x*3.48,np.maximum(0.,run)*3.32,np.ones(nt)),axis=1))
        tangent=unit(np.cross(axis,T));nor=unit(np.cross(T,tangent))
        blend=np.clip((v-.49)/.51,0.,1.)
        wd=width*(.46+.614*np.sin(np.pi*v)**.612)*(1.-.967*blend**2.14)
        hf=height*(.4+.633*np.sin(np.pi*v)**.863)*(1.-.929*blend**2.46)
        alt=.0016*np.sin(tau*v+phase)+.0024*arc+offset-.0083*(1.-v)**5
        alt=alt*(1.-tip**1.6)-.00196*tip**2
        theta=u+.119*np.sin(v[:,None]*7.25+phase)*arc[:,None]
        xi=wd[:,None]*np.cos(theta)
        # Broad raised ridges with deeply engraved, tapering gaps.
        q=np.cos(theta)*4.24+1.41+.162*np.sin(v[:,None]*5.9+phase)+.437*tip[:,None]
        bead=.122*np.cos(q*tau)-.147*np.maximum(0.,-np.cos(q*tau))**3.1
        h=hf[:,None]*np.sin(theta)*(1.+bead*arc[:,None]**.753)
        row=(pos[:,None,:]+nor[:,None,:]*(alt[:,None]+h)[...,None]+tangent[:,None,:]*xi[...,None])@W
        points=[[bm.verts.new(t)for t in group]for group in row]
        for j in range(nt-1):
            for k in range(na):
                a=(k+1)%na
                f=bm.faces.new([points[j][k],points[j+1][k],points[j+1][a],points[j][a]])
                f.smooth=True
                f.material_index=shade if (i%3==1 and offset<0)else original
        for ring in [points[0],points[-1][::-1]]:
            f=bm.faces.new(ring);f.material_index=original;f.smooth=False
        total+=nt*na;pieces+=1
    for side in [-1,1]:
        for i in range(6):
            offset=[.0026,.0015,.00194,.00142,.00057,-.00013][i]
            lock(side,i,.0024+i*.0085,.0029+i*.0058+U(-.0018,.0018),-.047+U(-.006,.006),
                 .108+.009*math.cos(i*.963+side*.343)+U(-.006,.008),.01288+U(-.00143,.001417),.0091+U(-.00122,.00126),U(-pi,pi),offset)
        for i in (0,2,4):
            lock(side,i,.0049+i*.0087,.0074+i*.005756,.003+U(-.01,.009),.129-i*.0023+U(-.0061,.0042),
                 U(.0064,.00841),U(.00679,.00874),U(-pi,pi),.00413)
    bm.normal_update()
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
    bm.to_mesh(me);bm.free();me.update()
    from castfinish import furmap
    for k in ('随形毛向','錾刻深浅'):
        if k in me.attributes:me.attributes.remove(me.attributes[k])
    furmap(ob,s)
    return dict(retired=len(old_locks),new_locks=pieces,ribbed_vertices=total,nose_shift_mm=round(float(shift.max()*1000),3))
