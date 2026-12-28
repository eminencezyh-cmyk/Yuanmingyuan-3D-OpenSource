"""Read an existing .blend with autoexec disabled. Sample actual surfaces, animated channels and passages.
The report is written alongside the documentation. Nothing is added to or saved into the .blend.
"""
from __future__ import annotations
import os,sys,argparse,math,bpy,time,json,gc
from pathlib import Path
from math import *
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import layout as L
from camera_book import FPS,plan,shot_pose
from evidence import sha,write,read,ROOT,DOC
import mound,terrain,west,east,pavilion,river,planting,groundcover,viewport
S=bpy.context.scene
def parse():
    p=argparse.ArgumentParser()
    p.add_argument('report',type=Path)
    p.add_argument('--camera-only',action='store_true')
    p.add_argument('--physical',action='store_true')
    p.add_argument('--strict',action='store_true')
    p.add_argument('--paths-only',action='store_true')
    p.add_argument('--open',action='store_true')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])
def gate(good,name,info=None):
    if not good:
        flags.append({'test':name,'detail':str(info)[:420]})
        print('FLAG',name,info,flush=True)
def coords(mesh):
    v=np.empty((len(mesh.vertices),3),dtype='f')
    mesh.vertices.foreach_get('co',v.reshape(-1))
    return v
def edges(mesh):
    size=len(mesh.loops);i=np.empty(size,dtype='i');mesh.loops.foreach_get('edge_index',i)
    counts=np.bincount(i,minlength=len(mesh.edges))
    return dict(total=len(counts),single=int((counts==1).sum()),multiple=int((counts>2).sum()),loose=int((counts==0).sum()))
def curves(obj):
    anim=obj.animation_data
    assert anim and anim.action and anim.action_slot
    bag=anim.action.layers[0].strips[0].channelbag(anim.action_slot)
    return {(v.data_path,v.array_index):v for v in bag.fcurves}
def calibration():
    actual={m.frame:m.camera for m in S.timeline_markers}
    assert len(actual)==22 and S.render.fps==60 and S.frame_start==1 and S.frame_end==3600
    frames={};summary=[];markers=0
    for row in plan():
        index=row['id'];cam=actual[row['first']]
        assert cam['镜号']==index and abs(cam.data.lens-row['lens'])<.0005
        positions=[];angles=[];focus=[];speed=[]
        body=curves(cam);lens=curves(cam.data)
        for f in (row['first'],row['mid'],row['last']):
            S.frame_set(f);markers+=1
            gate(S.camera==cam,'timeline_marker',(f,cam.name,S.camera.name))
        for f in range(row['first'],row['last']+1):
            value=shot_pose(row,f)
            p=Vector([body['location',k].evaluate(f)for k in range(3)])
            euler=Euler([body['rotation_euler',k].evaluate(f)for k in range(3)],'XYZ')
            direction=euler.to_matrix()@Vector((0.,0.,-1.))
            expected=(Vector(value['target'])-p).normalized()
            dz=lens['dof.focus_distance',0].evaluate(f)
            angles.append(degrees(2.*asin(min(1.,(direction-expected).length*.5))))
            positions.append((Vector(value['eye'])-p).length)
            focus.append(abs(dz-value['focus']))
            if f>row['first']:speed.append(FPS*(p-frames[f-1][0]).length)
            frames[f]=(p,direction,cam)
        def peak(a):return round(float(max(a)),7)
        data=dict(id=index,marker=row['first'],end=row['last'],name=cam.name,location_error_mm=round(max(positions)*1000.,4),
           angle_error_degrees=peak(angles),focus_delta_m=peak(focus),speed_mps=peak(speed),clip_m=round(cam.data.clip_start,4))
        summary.append(data)
        gate(data['location_error_mm']<4.0 and data['angle_error_degrees']<.13 and data['focus_delta_m']<.06,'interpolation',data)
        gate(data['speed_mps']<6.01,'speed',data)
    return dict(frames=len(frames),cuts_tested=len(actual)-1,marker_evaluations=markers,shots=summary),frames
def geometry(collections):
    deps=bpy.context.evaluated_depsgraph_get()
    points=[];tri=[];count=0
    for name in collections:
        group=bpy.data.collections[name]
        for obj in group.all_objects:
            if obj.type!='MESH' or obj.hide_render:continue
            o=obj.evaluated_get(deps);m=o.data
            w=np.array(o.matrix_world,dtype='f')
            xyz=coords(m)@w[:3,:3].T+w[:3,3]
            m.calc_loop_triangles()
            t=np.empty((len(m.loop_triangles),3),dtype='i')
            m.loop_triangles.foreach_get('vertices',t.ravel())
            points.append(xyz);tri.append(t+count);count+=len(xyz)
    p=np.vstack(points);q=np.vstack(tri)
    return BVHTree.FromPolygons(p,q,all_triangles=True,epsilon=.000007)
def routes():
    deck=geometry([mound.WALK])
    earth=geometry([mound.SOIL])
    n=0;empty=[];height=[];scrape=[];tilt=[];above=[];center=[];step_count=0
    precision=[];fails=[]
    def finite_probe(mesh,pos):
        # Single-precision BVH tests can miss both triangles exactly at their common edge.
        # Only certify such a sample if a 0.16 mm square around it finds solid support on every side.
        origin=Vector(pos)
        direct=mesh.ray_cast(origin,(0.,0.,-1.),.615)
        if direct[0] is not None and direct[1].z>.12:return direct
        a,b=.000102,.000051
        q=[mesh.ray_cast(origin+Vector((x,y,0.)),(0.,0.,-1.),.615)for x,y in [(-a,b),(-b,-a),(a,-b),(b,a)]]
        good=all(h[0]is not None and h[1].z>.12 for h in q)
        if good:
            heights=[h[0].z for h in q]
            if max(heights)-min(heights)<.025:
                precision.append((tuple(round(i,4)for i in pos),direct[0]is None))
                return min(q,key=lambda h:h[0].z)
        fails.append((tuple(round(i,5)for i in pos),[None if h[0]is None else (round(h[0].z,6),round(h[1].z,5))for h in q]))
        return direct
    def test(x,y,z,tag):
        nonlocal n
        n+=1
        pos=(x,y,z+.366)
        hit,norm,idx,distance=finite_probe(deck,pos)
        if hit is None:
            empty.append([tag,round(x,4),round(y,4),round(z,4)])
            return
        grade,_,_,_=finite_probe(earth,pos)
        height.append(hit.z-z)
        if grade is not None:
            above.append(hit.z-grade.z)
            if hit.z<grade.z-.0009:scrape.append((tag,hit.z-grade.z))
        else:empty.append(('soil',tag))
        tilt.append(norm.z)
    for i,r in enumerate(L.TRACK_R):
        for j in range(721):
            a=tau*j/720.
            for dr in [-.707,0.,.707]:
                q=L.path(i,a,dr)
                test(*L.xyz(*q),f'quarter {i}')
    ring_count=n
    for i in range(len(L.RINGS)):
        r1=L.TRACK_R[i-1]if i else 30.89
        r2=L.TRACK_R[i]if i!=5 else 4.286
        for a in [L.gap_axis(i),L.gap_axis(i)+pi]:
            for j in range(69):
                r=r1+(r2-r1)*j/68.
                for shift in [-.707,0.,.707]:
                    u=r*cos(a)-shift*sin(a);v=r*sin(a)+shift*cos(a)
                    test(*L.xyz(u,v,L.RAD[i]),f'join {i}')
    gate(not fails,'seam_support',len(fails))
    gate(not empty,'paving_misses',(len(empty),empty[:5]))
    gate(not scrape,'earth_intrusion',(len(scrape),scrape[:5]))
    gate(min(height)>.009 and max(height)<.091,'pavement_height',(min(height),max(height)))
    gate(min(tilt)>.12,'paving_normals',min(tilt))
    return dict(total=n,rings=ring_count,landings=n-ring_count,misses=len(empty),soil_intrusions=len(scrape),
       height_min_mm=round(min(height)*1000.,3),height_max_mm=round(max(height)*1000.,3),
       clearance_min_mm=round(min(above)*1000.,3),min_vertical_normal=round(min(tilt),5),
       edge_probes=len(precision),unresolved_edges=len(fails),edge_failures=fails[:10],failures=empty[:8]+scrape[:8])
def doorways():
    rows=[]
    for label,group,spec in [('west',west.MAIN,L.W_GATE),('east',east.MAIN,L.E_GATE)]:
        collision=geometry([group])
        for sign in (-1,0,1):
            center=sign*spec['offset']
            half=.5*spec['width'if not sign else 'side']
            n=0;hits=[];source=spec['axis']-3.439
            for dx in np.linspace(-half+.243,half-.243,13):
                for z in np.linspace(.153,2.215,17):
                    hit,_,_,dis=collision.ray_cast((center+dx,source,z),(0.,1.,0.),6.878)
                    n+=1
                    if hit is not None:hits.append((round(center+dx,3),round(z,3),round(hit.y,4)))
            data=dict(door=label,portal=sign,tests=n,clear_width_m=round(2*half-.486,3),obstructions=len(hits),first=hits[:4])
            rows.append(data);gate(not hits,'gate_passage',data)
        del collision;gc.collect()
    pavilion_geo=geometry([pavilion.MAIN]);n=0;hits=[]
    for angle in [0.,pi*.5]:
        for off in np.linspace(-.651,.651,15):
            for step in range(18):
                point=(off*cos(angle)+4.*sin(angle),off*sin(angle)-4.*cos(angle),8.628+step*.117)
                direction=(-sin(angle),cos(angle),0.)
                p,_,_,_=pavilion_geo.ray_cast(point,direction,8.)
                n+=1
                if p is not None:hits.append(tuple(round(v,4)for v in p))
    rows.append(dict(door='pavilion',opposing_pairs=2,tests=n,clear_width_m=1.302,obstructions=len(hits),first=hits[:3]))
    gate(not hits,'pavilion_passage',rows[-1])
    return rows

def review_flight(frames):
    # Test full camera channel samples in mesh space. Treat each moving tree conservatively.
    # The four wave trains and the tree sway are evaluated separately at their maximum excursions.
    camera_points=np.array([tuple(q[0])for q in frames.values()],dtype='f')
    closest=np.full(len(frames),2.29,dtype='f')
    hits=['']*len(frames);dups=0;tot=0
    tree_cache={};geometry_checks=0
    omit=set(obj.name for col in (viewport.STAND,groundcover.GROUP,terrain.DIST)if col in bpy.data.collections for obj in bpy.data.collections[col].all_objects)
    matrices={};idn=0;interacting=[]
    for o in S.objects:
        if o.type!='MESH'or o.name in omit or o.hide_render:continue
        m=o.data
        if m.name not in matrices:
            v=coords(m);matrices[m.name]=(v.min(0),v.max(0))
        pad=.072 if '树位'in o else .049 if m.shape_keys else .006
        matrix=o.matrix_world.copy()
        if '树位'in o:
            # Use the undeformed parent transform as a reference even in a viewport with proxies enabled.
            matrix=Matrix.LocRotScale(o.location,Euler((0.,0.,o.rotation_euler[2])),o.scale)
        bb0,bb1=matrices[m.name];A=np.array(matrix,dtype='f')
        center=(bb1+bb0)*.5@A[:3,:3].T+A[:3,3]
        size=(bb1-bb0)*.5@np.abs(A[:3,:3].T)+pad
        gap=np.maximum(np.abs(camera_points-center)-size,0.)
        r2=np.sum(gap*gap,axis=1)
        todo=np.where(r2<(.92+pad)**2)[0]
        tot+=1
        if not len(todo):continue
        if m.name not in tree_cache:
            m.calc_loop_triangles()
            v=coords(m);tri=np.empty((len(m.loop_triangles),3),dtype='i')
            m.loop_triangles.foreach_get('vertices',tri.ravel())
            tree_cache[m.name]=BVHTree.FromPolygons(v,tri,all_triangles=True)
        bv=tree_cache[m.name];mat=matrix.inverted()
        interacting.append(o.name)
        for i in todo:
            if r2[i]>=closest[i]**2:continue
            pos=frames[int(i)+1][0];local=mat@pos
            near,_,_,dist=bv.find_nearest(local,1.26/max(.01,min(o.scale)))
            geometry_checks+=1
            if near is not None:
                gap=(matrix@near-pos).length-pad
                if gap<closest[i]:
                    closest[i]=gap;hits[i]=o.name
    result=[]
    for row in plan():
        a=row['first']-1;q=row['last']
        k=int(np.argmin(closest[a:q]))+a
        clip=frames[k+1][2].data.clip_start
        if closest[k]>.915:gap=.91;label='>0.91 m'
        else:gap=float(closest[k]);label=hits[k]
        result.append(dict(shot=row['id'],min_clearance_lower_bound_m=round(gap,5),name=label,frame=k+1))
        gate(gap>clip+.036,'camera_clip',result[-1])
    return dict(samples=len(frames),bounds=tot,nearby=len(interacting),queries=geometry_checks,shots=result,
        scope='Base meshes after stored transforms. Moving tree and water envelopes padded by 72 mm and 49 mm. Excludes ground-cover foliage, view-only proxies and the distant terrain.')
def contents():
    ops=[]
    for obj in S.objects:
        if obj.animation_data:
            for d in obj.animation_data.drivers:
                ops.append((obj.name,d.data_path,d.driver.is_valid,d.is_valid,d.driver.is_simple_expression))
    bad=[v[:4]for v in ops if not all(v[2:])]
    gate(not bad,'drivers',(len(bad),bad[:3]))
    pictures=[]
    for img in bpy.data.images:
        if img.source=='FILE'and img.users:
            pictures.append(dict(file=Path(img.filepath).name,packed=bool(img.packed_file),
               bytes=img.packed_file.size if img.packed_file else 0,dimensions=list(img.size)))
    gate(all(x['packed']for x in pictures),'unpacked_image',[x['file']for x in pictures if not x['packed']])
    gate(not bpy.data.libraries,'linked_library',list(bpy.data.libraries))
    overlays=[]
    from hashlib import sha256
    approved=read(DOC/'plates.json')['pages']
    for mark in S.timeline_markers:
        cam=mark.camera
        if not cam or not cam.data.background_images:continue
        cfg=cam.data.background_images[0];im=cfg.image
        sig=sha256(im.packed_file.data).hexdigest()
        no=cam['镜号']
        assert no in (1,5,13,18)
        ref=approved[[1,5,13,18].index(no)]
        gate(cfg.frame_method=='FIT'and not cam.data.show_background_images and sig==ref['sha256'],'reference_image',no)
        overlays.append(dict(camera=no,image=im.name,hash=sig,alpha=round(cfg.alpha,3)))
    gate(len(overlays)==4,'reference_count',len(overlays))
    check=[]
    for name in (mound.SOIL,river.POOL):
        for o in bpy.data.collections[name].all_objects:
            info=edges(o.data);gate(info['loose']+info['single']+info['multiple']==0,'closed_mesh',(o.name,info));check.append(dict(name=o.name,**info))
    rocks=set()
    for o in S.objects:
        if '山石样型'in o and o.data.name not in rocks:
            info=edges(o.data);gate(info['loose']+info['single']+info['multiple']==0,'stone_manifold',(o.name,info))
            rocks.add(o.data.name);check.append(dict(name=o.data.name,**info))
    original=bpy.data.collections[planting.MAIN];preview=bpy.data.collections[viewport.STAND]
    props=list(original.all_objects)
    items=list(preview.all_objects)
    gate(original.hide_viewport and not original.hide_render,'real_tree_visibility')
    gate(preview.hide_render and not preview.hide_viewport,'proxy_visibility')
    gate(all(i.hide_render and i.parent and i['对应树位']==i.parent['树位']for i in items),'parent_match')
    expected=read(DOC/'planting.json')['count']
    gate(len(props)==expected and len(items)==expected,'nursery_count',(len(props),len(items)))
    water=next(iter(bpy.data.collections[river.POOL].all_objects))
    keys=water.data.shape_keys
    gate(keys and len(keys.key_blocks)>=5,'wave_forms')
    gate(len(S.objects)>2800,'scene_incomplete')
    layer=bpy.data.collections['园西　双塔与远瀛观远景']
    g=read(DOC/'Dawn-West.json')
    gate(g['sha256']==sha(ROOT/'assets'/g['file']),'neighbor_asset')
    roofs=[o for o in layer.objects if '相距（米）'in o]
    axial=abs(L.OFFSET_DSF[1])
    gate(len(roofs)==3 and all(abs(o.location.y+axial)<.0001 and abs(o.location.x)<1e-5 and
         abs(o.location.z)<1e-5 and not o.hide_render for o in roofs),'neighbor_alignment')
    gate(sum(len(o.data.polygons)for o in roofs)==sum(v['triangles']for v in g['parts'].values()),'neighbor_integrity')
    bg=list(bpy.data.collections['园西　过渡林带'].objects)
    gate(all(o.location.y<-189. and not o.hide_render and '树位'not in o for o in bg)and len(bg)>200,'woodland_band')
    gate(all(not (-182<o.location.y<-99 and -63<o.location.x<20)for o in props),'neighbor_clear_ground')
    context=dict(offset_m=[0,-axial,0],distant_shells=len(roofs),distant_woodland=len(bg),
          grove_meshes=len(bpy.data.collections['园西　林海与缓坡'].objects)-1,source_sha256=g['sha256_source'])
    out=dict(neighbour=context,objects=len(S.objects),meshes=len(bpy.data.meshes),unique_faces=sum(len(m.polygons)for m in bpy.data.meshes),
       unique_vertices=sum(len(m.vertices)for m in bpy.data.meshes),all_materials=len(bpy.data.materials),
       instanced_base_faces=sum(len(o.data.polygons)for o in S.objects if o.type=='MESH'and not o.hide_render),
       trees=len(props),tree_variants=len(set(o.data.name for o in props)),display_trees=len(items),
       stones=sum('山石样型'in o for o in S.objects),wave_components=len(keys.key_blocks)-1,
       leaf_drivers=len(ops),invalid_drivers=len(bad),packed_images=pictures,plates=overlays,packed_total=sum(x['bytes']for x in pictures),
       external_libraries=len(bpy.data.libraries),closed_surfaces=check,renderer=S.render.engine,
       resolution=[S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage],fps=S.render.fps)
    return out
def panorama(frames):
    # Project the corners of actual mesh bounds with the evaluated camera location
    # and view direction, including all 180 exposure centres in the opening shot.
    # A conservative framing check, not an occlusion test. Angles are roll-free.
    take=plan()[5];groups={}
    for k,prefix in [('west','西一 西二 西三 西四'),('mound','山二 山三 山四'),
                     ('pavilion','亭一 亭二 亭三 亭四 亭五'),('east','东一 东二 东三 东四 东五')]:
        obs=[o for c in bpy.data.collections if c.name[:2] in prefix.split()
              for o in c.objects if o.type=='MESH'and not o.hide_render]
        assert obs
        pts=np.array([tuple(o.matrix_world@Vector(p))for o in obs for p in o.bound_box])
        bounds=[];distances=[]
        for f in range(take['first'],take['last']+1):
            eye,d,cam=frames[f]
            direction=np.array(d)
            right=np.cross(direction,[0.,0.,1.]);right/=np.linalg.norm(right)
            up=np.cross(right,direction)
            off=pts-np.asarray(eye)
            depth=off@direction
            assert depth.min()>cam.data.clip_start
            a=cam.data.lens/cam.data.sensor_width
            uv=.5+np.column_stack((off@right,-off@up*16/9))/depth[:,None]*a
            bounds.append([uv[:,0].min(),uv[:,1].min(),1.-uv[:,0].max(),1.-uv[:,1].max()])
        b=np.array(bounds)
        nearest,worst=np.unravel_index(b.argmin(),b.shape)
        edge=float(b.min())
        groups[k]=dict(objects=len(obs),minimum_margin_percent=round(100*edge,3),
                at_frame=take['first']+int(nearest),edge=['left','top','right','bottom'][worst],
                worst_bounds_percent=[round(100*float(x),3)for x in b.min(axis=0)])
        gate(edge>.038,'panorama_framing',(k,groups[k]))
    return dict(frames=len(bounds),first=take['first'],last=take['last'],groups=groups,
                test='Projected base mesh bounds at the exposure centres. Excludes inner and side walls, distant stage, vegetation and occlusion.')
def main(args):
    assert bpy.app.background and bpy.data.filepath
    s0=S.frame_current;src=Path(bpy.data.filepath)
    data=dict(master=src.name,size=src.stat().st_size,sha256=sha(src),blender=bpy.app.version_string,fps=S.render.fps)
    print('Survey',src,'opening',s0,flush=True)
    if not args.paths_only:
        data['cameras'],frames=calibration()
        print('CAMERA',len(frames),'max_angle',max(s['angle_error_degrees']for s in data['cameras']['shots']),flush=True)
    S.frame_set(s0)
    if not args.camera_only:
        data['contents']=contents()
        print('CONTENTS',data['contents']['objects'],data['contents']['unique_faces'],flush=True)
        data['analytic']=L.audit();data['paving']=routes()
        print('ROUTES',data['paving'],flush=True)
        data['passages']=doorways()
        print('PORTALS',sum(q['tests']for q in data['passages']),flush=True)
        if args.physical and not args.paths_only:
            import garden_qa
            data['panorama']=panorama(frames)
            print('PANORAMA',data['panorama'],flush=True)
            data['garden']=garden_qa.test(gate)
            import water_qa
            data['surface']=water_qa.tests(gate)
            print('SURFACE',str(data['surface'])[:498],flush=True)
            gc.collect()
            data['clearance']=review_flight(frames)
            print('FLIGHT',data['clearance']['queries'],min(q['min_clearance_lower_bound_m']for q in data['clearance']['shots']),flush=True)
    data.update(flags=flags,passed=not flags)
    write(args.report,data)
    print('SURVEY_END',len(flags),args.report.name,flush=True)
    if args.strict:assert not flags,flags[:3]
if __name__=='__main__':
    flags=[]
    main(parse())
