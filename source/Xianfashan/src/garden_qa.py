"""Additional geometry-only audit. All measurements are made in the saved scene with auto-execution disabled."""
from math import *
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
import numpy as np
import bpy,sys,gc,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import layout as L
from evidence import DOC,read,write
from survey import coords,geometry,edges,curves
import planting,terrain,mound,river,groundcover,pavilion,outcrop
def rigid(t):
    return Matrix.LocRotScale(t.location,Euler((0.,0.,t.rotation_euler.z)),t.scale)
def translate(local,m):
    a=np.asarray(m,dtype='f')
    return local@a[:3,:3].T+a[:3,3]
def points(obj):
    return translate(coords(obj.data),obj.matrix_world)
def zfield():
    earth=geometry([mound.SOIL,terrain.GRADE])
    near=[]
    def h(x,y):
        a,b,k,d=earth.ray_cast((float(x),float(y),10.),(0.,0.,-1.),20.)
        if a is not None and not (x*x+y*y<899 and a.z<-.291):return float(a.z)
        # A ray precisely on a shared edge can fall through to the inside of the closed base.
        # The samples at four offsets must agree on one top within 2 cm and face upward.
        near.append((round(float(x),5),round(float(y),5),None if a is None else round(a.z,5)))
        s=.00019
        samples=[earth.ray_cast((float(x)+sx,float(y)+sy,10.),(0.,0.,-1.),20.)[0]for sx,sy in [(s,s),(s,-s),(-s,-s),(-s,s)]]
        assert all(a is not None for a in samples),(x,y)
        levels=[a.z for a in samples];assert max(levels)-min(levels)<.02 and min(levels)>-.29,(x,y,levels)
        return min(levels)
    h.at_edges=near
    return h
def grounding(h,gate):
    a=read(DOC/'planting.json')['plants'];n=len(a);trunk=[];base=[];buttress=[];gaps=[];tilt=[]
    trees=sorted(bpy.data.collections[planting.MAIN].all_objects,key=lambda x:x['树位'])
    assert len(trees)==n
    cache={}
    for obj in trees:
        k=obj['树位'];spec=a[k-1]
        A=rigid(obj)
        gate((obj.location-Vector(spec['position'])).length<.0001 and (obj.scale-Vector(spec['scale'])).length<.00005
              and abs(obj.rotation_euler.z-spec['rotation'])<.00002,'tree_position',k)
        typ=obj['树模']
        if typ not in cache:
            # Each nursery mesh starts with a 16-sided trunk; next five roots are eight-sided.
            m=coords(obj.data);height=np.linalg.norm(m,axis=1).max()
            tip=[];circ=16*(18 if typ.startswith('garden')else 21)
            if typ.startswith(('garden','slope')):
                ends=m[circ:circ+160].reshape(5,4,8,3)[:,-1,:,:]
                assert np.all(ends[:,:,2]<-.156)
                tip=ends.reshape(-1,3)
            cache[typ]=(m[:16],tip,height)
        q,p,height=cache[typ];p0=translate(q,A);x,y,z=tuple(obj.location)
        trunk.append(h(x,y)-float(p0[:,2].max()))
        base.append(h(x,y)-z)
        if len(p):
            pp=translate(p,A)
            for i,(px,py,pz)in enumerate(pp):
                depth=h(px,py)-float(pz)
                buttress.append(depth)
                if depth<-.001:gaps.append((k,i,round(depth,6)))
        if obj.animation_data and obj.animation_data.drivers:
            # The first term in each stored driver is its angular coefficient. Taken together
            # the two sinusoids have a maximum modulus of 1.32.
            c=sum(float(d.driver.expression.split('*')[0])**2 for d in obj.animation_data.drivers)**.5
            tilt.append(1.32*c*float(height)*max(tuple(obj.scale)))
    gate(min(trunk)>.065,'trunk_anchor',min(trunk))
    gate(not gaps,'root_gap',gaps[:12])
    gate(max(tilt)<.072,'tree_motion_margin',max(tilt))
    def mm(v):return round(v*1000.,3)
    rocks=[];st=[]
    learned=read(DOC/'rocks.json')['rocks']
    plant=bpy.data.collections[outcrop.MAIN].all_objects
    for o in plant:
        if '山石样型' not in o:continue
        k=int(o.name.rsplit(' ',1)[-1])
        rec=learned[k-1];q=points(o)
        gate((Vector(rec['xyz'])-o.location).length<.0001,'rock_position',k)
        zi=q[:,2].argmin();zt=q[:,2].argmax();bot=q[zi];top=q[zt]
        depth=h(*bot[:2])-float(bot[2]);height=float(top[2])-h(*top[:2])
        rocks.append(depth);st.append(height)
        gate(depth>.023 and height>.04,'stone_sits',(k,depth,height))
    gate(len(rocks)==len(learned),'stone_count',len(rocks))
    tufts=[];blades=0;unsafe=[];effective=0;hidden_tips=0
    for o in bpy.data.collections[groundcover.SLOPE].all_objects:
        if o.type!='MESH':continue
        v=points(o).reshape(-1,8,5,3);blades+=len(v)*8
        mid=np.concatenate([v[:,:,0,:],(v[:,:,0,:]+v[:,:,1,:])*.5,v[:,:,1,:]],axis=1)
        tips=v[:,:,3,:]
        for i,total in enumerate(mid):
            cover=min(h(x,y)-float(z)for x,y,z in total)
            tufts.append(cover)
            if cover<-.001:unsafe.append((o.name,i,mm(cover)))
        # Only test the highest leaf per clump for emergence. Slopes may legitimately hide the rest.
        for s in tips:
            x,y,z=s[s[:,2].argmax()]
            if z+.001<h(x,y):hidden_tips+=1
    gate(not unsafe,'grass_contact',unsafe[:10])
    groups=bpy.data.collections[groundcover.GROUP]
    accents=[o for o in groups.all_objects if '蕨丛'in o]
    return dict(trees=n,min_trunk_burial_mm=mm(min(trunk)),min_collar_burial_mm=mm(min(base)),
        root_samples=len(buttress),root_min_burial_mm=mm(min(buttress)),root_gaps=len(gaps),samples=gaps[:30],
        max_crown_movement_bound_mm=mm(max(tilt)),stones=len(rocks),min_rock_anchor_mm=mm(min(rocks)),
        min_exposed_rock_mm=mm(min(st)),slope_tufts=len(tufts),slope_blades=blades,
        min_grass_burial_mm=mm(min(tufts)),detached_blades_by_tuft=len(unsafe),highest_tip_occluded=hidden_tips,
        edge_checks=len(h.at_edges),edge_locations=h.at_edges[:6],
        fern_groups=sum(i['蕨丛']for i in accents),ground_rosettes=sum(i['叶丛']for i in accents),
        grouped_herbs=len(groups.all_objects)-len(bpy.data.collections[groundcover.SLOPE].all_objects)-len(accents),
        scope='Trunks use the top of the bottom cap against the ground at the centre. Buttress test covers every point on the end rings. Grass uses both corners and the mid-point of the base of each of eight blades per tuft. Stones are checked at their highest and lowest vertices.')
def exterior(gate):
    objs=[o for o in bpy.data.collections[pavilion.ROOF].all_objects if '翼兽胎骨' in o.data.name or '一体胎骨' in o.data.name]
    assert len(objs)==8
    indices={o.data.name for o in objs};assert len(indices)==1
    q=objs[0].data;s=edges(q)
    gate(s['single']+s['multiple']+s['loose']==0,'hip_closed',s)
    e=bpy.data.collections[river.POOL].all_objects[0]
    k=e.data.shape_keys;cv=curves(k)
    labels=list(k.key_blocks)[1:]
    pairs=[];max_amp=0.
    v=coords(e.data)
    for i in range(0,len(labels),2):
        a,b=labels[i:i+2]
        A=cv[a.path_from_id('value'),0];B=cv[b.path_from_id('value'),0]
        factors=np.array([hypot(A.evaluate(f),B.evaluate(f)) for f in range(1,3601)])
        w=np.empty_like(v);u=np.empty_like(v)
        a.data.foreach_get('co',u.ravel());b.data.foreach_get('co',w.ravel())
        x=u-v;y=w-v
        # Largest eigenvalue of the two-by-two Gram matrix bounds any linear combination.
        xx=np.sum(x*x,axis=1,dtype='d');yy=np.sum(y*y,axis=1,dtype='d');xy=np.sum(x*y,axis=1,dtype='d')
        amp=sqrt(np.max((xx+yy+np.hypot(xx-yy,2.*xy))*.5))*float(max(factors))
        max_amp+=amp
        pairs.append(dict(wave=1+i//2,state_min=round(float(min(factors)),5),
            state_max=round(float(max(factors)),5),peak_mm=round(amp*1000.,4)))
    gate(max_amp<.049,'wave_motion_margin',max_amp)
    return dict(hip_statues=len(objs),mesh=q.name,triangles=len(q.polygons),topology=s,
        wave_modes=pairs,max_wave_motion_bound_mm=round(max_amp*1000.,3))

def headroom(gate):
    floor=[]
    for r,rr in enumerate(L.TRACK_R):
        count=ceil(2*pi*rr/.176)
        for j in range(count):
            a=j*2*pi/count
            for shift in [-.696,0.,.696]:
                floor.append(L.xyz(*L.path(r,a,shift)))
    rings=len(floor)
    for r,rr in enumerate(L.RINGS):
        lo=L.TRACK_R[r]if r!=5 else 4.286
        hi=L.TRACK_R[r-1]if r else 30.89
        for angle in [L.gap_axis(r),L.gap_axis(r)+pi]:
            for d in [-.696,0.,.696]:
                for v in np.linspace(lo,hi,1+ceil((hi-lo)/.151)):
                    floor.append(L.xyz(v*cos(angle)-d*sin(angle),v*sin(angle)+d*cos(angle),L.RAD[r]))
    p=np.asarray(floor,dtype='f');p[:,2]+=.087
    bounds=geometry([mound.CROWN,mound.POST])
    walls=[]
    for i,(x,y,z) in enumerate(p):
        hit,_,k,d=bounds.ray_cast((x,y,z),(0.,0.,1.),2.078)
        if hit is not None:walls.append([i,round(d,4)])
    del bounds;gc.collect()
    stems=[];leaves=[];counts=0;cache={}
    for obj in bpy.data.collections[planting.GROUPS['hill']].all_objects:
        mat=rigid(obj)
        if obj.data.name not in cache:
            v=coords(obj.data);m=obj.data;m.calc_loop_triangles()
            faces=np.empty((len(m.loop_triangles),3),dtype='i')
            m.loop_triangles.foreach_get('vertices',faces.ravel())
            slots=np.empty(len(faces),dtype='i')
            m.loop_triangles.foreach_get('material_index',slots)
            cache[m.name]=float(np.hypot(v[:,0],v[:,1]).max()),BVHTree.FromPolygons(v,faces,all_triangles=True),slots
        radius,cv,slots=cache[obj.data.name]
        xo,yo,zo=tuple(obj.location)
        dist=(p[:,0]-xo)**2+(p[:,1]-yo)**2
        ids=np.where(dist<(radius*max(tuple(obj.scale))+.016)**2)[0]
        if not len(ids):continue
        C=mat.inverted();ray=Vector((0.,0.,1.))
        for i in ids:
            counts+=1
            h,_,k,d=cv.ray_cast(C@Vector(p[i]),ray,2.078/obj.scale.z)
            if h is None:continue
            rec=(obj['树位'],int(i),tuple(round(float(y),3)for y in p[i]),round(float(d*obj.scale.z),4))
            if slots[k]==0:stems.append(rec)
            else:leaves.append(rec)
    gate(not walls,'kerb_width',walls[:3]);gate(not stems,'branches',stems[:5]);gate(not leaves,'leaves',leaves[:5])
    return dict(samples=len(p),ring_count=rings,landing_count=len(p)-rings,tree_rays=counts,passage_m=1.392,
        post_wall_hits=len(walls),branch_hits=len(stems),foliage_hits=len(leaves),examples=(stems+leaves)[:24],
        scope='Three lines along the paths, from grade + 87 mm through 2.165 m. Nominal positions of the hill trees and actual walls and posts. Short grass excluded.')
def test(gate):
    a=exterior(gate)
    print('HIP_WAVE',a,flush=True)
    z=zfield()
    q=grounding(z,gate)
    print('SUPPORT',str(q)[:940],flush=True)
    del z;gc.collect()
    g=headroom(gate)
    print('SIGHT_LINE',str(g)[:740],flush=True)
    return dict(anchors=q,furniture=a,walk_clearance=g)
if __name__=='__main__':
    assert bpy.app.background and bpy.data.filepath
    flags=[]
    def judge(t,k,v=''):
        if not t:
            print('FLAG',k,v,flush=True)
            flags.append([k,str(v)[:230]])
    q=test(judge)
    q.update(passed=not flags,flags=flags)
    write(Path(sys.argv[sys.argv.index('--')+1]),q)
    print('GARDEN_END',len(flags),flush=True)
