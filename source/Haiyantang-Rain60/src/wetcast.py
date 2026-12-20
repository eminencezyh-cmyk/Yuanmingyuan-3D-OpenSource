"""Contacts after subdivision of the twelve bronzes. Beads sit on the actual surface.
The larger drops form a short meniscus. Very fine ones are modelled as wet caps.
"""
import bpy,numpy as np,math,random
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from math import pi,tau,sin,cos
from domains import field
from rainlib import Graph,Shape
from capillary import clear_liquid
from optics60 import surround
from lenses import linear

def droplet(kit,P,N,size,mat,tweak,swell=1.):
    top=V((0,0,1));a=N.cross(top)
    if a.length<.01:a=N.orthogonal()
    a.normalize();b=N.cross(a).normalized()
    n,k=(24,14) if size>.00189 else (16,9) if size>.00112 else (11,6)
    phi=np.arange(n)*tau/n
    theta=np.linspace(-.391,pi/2-.085,k+1)[:,None]
    u=np.cos(theta)*np.cos(phi);v=np.cos(theta)*np.sin(phi);w=np.sin(theta)
    width=.936+.124*tweak
    tall=1.016+.257*(1.-max(0.,N.z))*(.681+.447*tweak)
    dimple=1.-.17*np.exp(-((w-.022)/.294)**2)
    x=u*(width*dimple);y=v*(tall*dimple)+w**2*.129;z=w*(.52+.49*tweak)*swell
    q=np.array(P)[None,None,:]+(x[...,None]*np.array(a)+y[...,None]*np.array(b)+z[...,None]*np.array(N))*size
    kit.add(q,mat,True,True)
USE_REFERENCE_BEADS = True


def reference_beads(animal, wet):
    """Reuse the released surface beads. Ray hits can change at triangle edges."""
    import hashlib
    from pathlib import Path
    file = Path(__file__).resolve().parents[1] / "beads.npz"
    if hashlib.sha256(file.read_bytes()).hexdigest() != "d7260324bc88646c360f277144883312c5e355dbe2974b839aa6a4e4fd70eb69":
        raise ValueError("Unexpected reference bead data. Restore source/Haiyantang-Rain60/beads.npz.")
    index = "鼠牛虎兔龙蛇马羊猴鸡狗猪".index(animal)
    with np.load(file, allow_pickle=False) as values:
        coords, widths = values[f"p{index:02d}"], values[f"r{index:02d}"]
    result = Shape()
    start = 0
    for width in widths:
        n = int(width)
        rows = {11: 7, 16: 10, 24: 15}[n]
        end = start + n * rows
        result.add(coords[start:end].reshape(rows, n, 3), wet, True, True)
        start = end
    if start != len(coords):
        raise ValueError("Incomplete bead geometry")
    return result, len(widths)


def adhere(s):
    wet=clear_liquid('瓦雨余沾 · 铜面水珠',.0197)
    sel=bpy.data.collections.new('十二铜首 · 水珠映天')
    env=random.Random(981234902);idx=np.random.default_rng(981234902)
    book={};drifts=[]
    for ob in [o for o in s.objects if '紫红铜兽首' in o.name]:
        animal=ob.name[0];head=ob.data
        old=bpy.data.objects[animal+' · 贴铜雨露'];col=old.users_collection[0]
        loc=ob.matrix_world.translation.copy()
        assert np.allclose(np.asarray(ob.matrix_world)[:3,:3],np.eye(3))
        v=field(old.data.vertices,'co',3,'f').reshape(-1,5,8,3).astype(float)
        local=ob.matrix_world.inverted()@old.matrix_world
        pts=v.mean((1,2))@np.array(local)[:3,:3].T+np.array(local)[:3,3]
        sizes=np.linalg.norm(v[:,2,0]-v[:,2,4],axis=1)*.5
        source=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
        kit=Shape();off=[];places=[]
        def add(q,n,D):
            if n.z<-.372 or q.z<.792:return
            if any((m-q).length<1.17*(D+r) for m,r in places[-43:]):return
            places.append((q,D))
            droplet(kit,q,n,D,wet,env.random())
        for q,r in zip(pts,sizes):
            p,n,i,x=source.find_nearest(V(q))
            if p is None or x>.009:continue
            off.append(float(x))
            if env.random()<.178:continue
            add(p,n,float(r)*env.uniform(.675,.984))
        # Trace spare drops in the direction of the rain, inside the current sculpt silhouette.
        if animal in '牛马兔龙':
            co=field(head.vertices,'co',3,'f')
            a=co.min(0);b=co.max(0);amount={'牛':724,'马':811,'兔':311,'龙':414}[animal]
            for x,y in idx.uniform(a[:2],b[:2],(amount,2)):
                p,n,i,d=source.ray_cast((x,y,float(b[2]+.011)),(.051,-.031,-1.),.716)
                if not p or n.z<.066:continue
                R=.000238+.001743*env.random()**2.19
                if env.random()<.027:R*=1.61
                add(p,n,R)
        # Continue sampling for moving beads. Only static surface beads are locked.
        bead_count = len(places)
        if USE_REFERENCE_BEADS:
            kit, bead_count = reference_beads(animal, wet)
        obj=kit.flush(col,animal+' · 铜面弯月水珠',loc);obj.visible_shadow=False;sel.objects.link(obj)
        old.hide_render=True;old.hide_viewport=True
        book[animal]=dict(initial=len(sizes),final=bead_count,mean_old_offset_mm=round(1000.*float(np.mean(off)),3),max_old_offset_mm=round(1000.*max(off),3))
        if animal not in '牛兔马龙':continue
        # Select a clean steep region. A larger bead slips under gravity, with the rim catching intermittently.
        timing={'牛':(1660,1763),'兔':(1806,1917),'马':(2111,2236),'龙':(2274,2384)}[animal]
        outlets=next(o for o in s.objects if '飞行时间 s' in o and o['生肖']==animal)
        fwd=(V(outlets['起点'])-loc);fwd.z=0.;fwd.normalize()
        goal=V((0,0,-1))
        options=[]
        for q,r in places[::3]:
            if q.z<.963:continue
            p,n,i,d=source.find_nearest(q)
            if n.z>.67 or fwd.dot(n)<-.112:continue
            start=p.copy();path=[(p,n)]
            for j in range(51):
                t=goal-n.dot(goal)*n
                if t.length<.34:break
                t.normalize()
                nextpoint=p+t*.001421
                h,g,i,d=source.find_nearest(nextpoint)
                if h is None or d>.00068 or n.dot(g)<.819 or (h-p).length<.0008 or h.z>=p.z:break
                n=(n*.44+g*.56).normalized();p=h;path.append((p,n))
            if len(path)>=28:
                score=(start.z-p.z)*(.818+.272*fwd.dot(n))*(1.+.26*env.random())
                options.append((score,path))
        if not options:continue
        trace=max(options,key=lambda x:x[0])[1];v0=trace[0][0]
        bead=Shape();droplet(bead,V((0.,0.,0.)),V((0.,0.,1.)),.002842,wet,.593,1.04)
        child=bead.flush(col,animal+' · 掠过额面的水珠');child.visible_shadow=False
        child.rotation_mode='QUATERNION'
        sel.objects.link(child)
        previous=None
        for k,f in enumerate(range(timing[0],timing[1]+1)):
            t=k/(timing[1]-timing[0]);u=.5-.5*cos(pi*t)
            p=(len(trace)-1)*(u+.015*sin(tau*u*3.1)*sin(u*pi)**2)
            lo=min(len(trace)-2,int(p));r=p-lo
            q=trace[lo][0].lerp(trace[lo+1][0],r);n=trace[lo][1].lerp(trace[lo+1][1],r).normalized()
            rot=n.to_track_quat('Z','Y')
            if previous is not None and rot.dot(previous)<0:rot.negate()
            child.rotation_quaternion=rot;previous=rot.copy()
            child.location=q+loc
            child.scale=(.927,1.+.146*sin(t*pi)+.05*sin(15*t),.94)
            for v in ('location','rotation_quaternion','scale'):child.keyframe_insert(v,frame=f)
        linear(child);drifts.append((animal,len(trace),round((trace[0][0]-trace[-1][0]).length*1000,3)))
    for animal,x,y in [('马',6.794,-21.555),('牛',-3.139,-19.305),('龙',5.576,-20.805),('兔',-4.358,-20.055)]:
        surround(col,sel,animal+' · 额上水光',(x+.279,y-.06,2.976),(x,y-.142,2.383),2.02,(.341,.106))
    return dict(casts=book,sliding=drifts)

def small_poles():
    from domains import Blocks
    ob=bpy.data.objects['覆瓦 · 附着水珠与弧形高光'];m=ob.data
    cloud=Blocks(m)
    origin=cloud.v.astype(float).mean(0)
    verts=[];faces=[];bases={}
    changes=[]
    for i,l in enumerate(cloud.length):
        n,k={96:(12,7),336:(24,13)}[int(l)]
        if n not in bases:
            phi=np.arange(n)[None,:]*tau/n
            theta=np.linspace(-.5,.5,k+1)[:,None]*(pi-.051)
            def columns(q):
                return np.stack([np.ones((len(q),n)),np.cos(q)*np.cos(phi),np.cos(q)*np.sin(phi),np.sin(q)*np.ones((1,n))],axis=-1).reshape(-1,4)
            # Fit each original ellipsoid before moving its coordinates close to the local origin.
            # Both poles become shared exact vertices. Avoid triangulation of extremely small caps.
            fit=np.linalg.pinv(columns(theta))
            new=np.vstack([[1,0,0,-1],columns(np.linspace(-.5,.5,k+1)[1:-1,None]*pi),[1,0,0,1]])
            bases[n]=(fit,new,columns(theta))
        fit,new,old=bases[n]
        points=cloud.points(i).astype(float)-origin
        ellipsoid=fit@points
        changes.append(float(np.max(np.linalg.norm(old@ellipsoid-points,axis=1))))
        start=len(verts);verts.extend((new@ellipsoid).tolist());last=len(verts)-1
        for a in range(n):
            q=(a+1)%n
            faces.append((start,start+1+q,start+1+a))
            faces.append((last,last-n+a,last-n+q))
            for j in range(k-2):
                e=start+1+n*j;faces.append((e+a,e+q,e+q+n,e+a+n))
    assert max(changes)<.000004 and len(cloud.length)==867
    fresh=bpy.data.meshes.new('釉上凝水 · 单顶点封口');fresh.from_pydata(verts,[],faces);fresh.update()
    fresh.materials.append(m.materials[0]);fresh.polygons.foreach_set('use_smooth',np.ones(len(fresh.polygons),np.bool_))
    ob.data=fresh;ob.location=V(origin)
    if not m.users:bpy.data.meshes.remove(m)
    return dict(beads=len(cloud.length),fit_um=round(max(changes)*1.e6,4))

def apply(s,new,root):
    result=adhere(s);result['eaves']=small_poles()
    # Soft light returned by the pale stair tread, limited to the small course of curved gutters.
    from channel60 import Run
    from finish60 import lamp
    for sign,direction in [(-1,'北'),(1,'南')]:
        for j,key in [(1,'外'),(-1,'内')]:
            obj=bpy.data.objects[direction+'抱梯 · '+key+'弧槽 · 莲瓣与回纹']
            c=obj.users_collection[0];r=Run(sign,j)
            target=r.p(.5,0.,.72);T,N=r.axis(.5);N=N*j*sign
            receive=bpy.data.collections.new(direction+key+' · 阶光落石带');receive.objects.link(obj)
            for a in [-1,1]:
                eye=target+1.291*N*a+.801*T*np.sign(j)+np.array([0.,0.,.406])
                src=lamp(c,'引槽 · 雨湿的石阶回光',eye,target,(.682,.817,.913),4.897,1.041,.384,True,98)
                src.light_linking.receiver_collection=receive
                src.visible_volume_scatter=False
    return result
