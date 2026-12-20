"""Assemble the two registered courtyards on one site. All writes go to a new native file.
Start Blender from its factory scene. Both input masters must be on disk; they are opened read-only.
"""
import json,math,hashlib,sys,os,gc,time,argparse
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector as V,Matrix
from bpy_extras.anim_utils import action_get_channelbag_for_slot
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'src'))
from walk import make,report
assert bpy.app.background
ap=argparse.ArgumentParser()
ap.add_argument('--west',default='../Haiyantang-Qianlong/Haiyantang.blend')
ap.add_argument('--east',default='../Dashuifa-Qianlong/Dashuifa.blend')
ap.add_argument('--output',default='Xiyanglou.blend')
ap.add_argument('--dry',action='store_true')
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
w,e,out=[(root/p).resolve()for p in (args.west,args.east,args.output)]
assert w!=out and e!=out and out.parent in (root,root/'work') and out.suffix=='.blend'
assert w.is_file()and e.is_file()
def digest(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
sources=[dict(name=p.name,sha256=digest(p))for p in [w,e]]
audit=dict(sources=sources,translation=[0,144.15,0],discard={},trim=[],cedars=[],images_reused=0)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath=str(w),load_ui=True,use_scripts=False)
s=bpy.context.scene;s.name='西洋楼 · 两院联览'
if s.sequence_editor:s.sequence_editor_clear()
for txt in list(bpy.data.texts):bpy.data.texts.remove(txt)
for snd in list(bpy.data.sounds):
    if not snd.users:bpy.data.sounds.remove(snd)
for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
bpy.context.view_layer.update()
def remove(o,reason):
    audit['discard'][reason]=audit['discard'].get(reason,0)+1
    bpy.data.objects.remove(o,do_unlink=True)
def clip(o,y,west=True):
    before=len(o.data.polygons);M=o.matrix_world.copy()
    if o.data.users>1:o.data=o.data.copy()
    me=o.data
    bm=bmesh.new();bm.from_mesh(me)
    normal=M.to_3x3().transposed()@V((0,1,0))
    normal.normalize()
    geom=list(bm.verts)+list(bm.edges)+list(bm.faces)
    result=bmesh.ops.bisect_plane(bm,geom=geom,dist=1.e-5,plane_co=M.inverted_safe()@V((0,y,0)),plane_no=normal,clear_outer=west,clear_inner=not west)
    edges=[t for t in result['geom_cut'] if isinstance(t,bmesh.types.BMEdge) and t.is_valid and t.is_boundary]
    if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    bm.to_mesh(me);bm.free();me.update()
    audit['trim'].append(dict(name=o.name,before=before,after=len(me.polygons),local_y=y))
    assert len(me.polygons)>0,o.name
def collection(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
def prefix(c,p):
    for o in c.objects:
        if o.type=='CAMERA':o.name=p+' · '+o.name
    c.name=p+' · '+c.name
C1,C2,C3=[collection(n)for n in ['一　海晏堂 · 西楼与锡海','二　大水法 · 远瀛观与观水法','三　接合 · 过渡铺地与摄影机']]
for c in list(s.collection.children):
    if c in [C1,C2,C3]:continue
    tag=c.name[:3]
    for o in list(c.objects):
        x,y,z=o.matrix_world.translation
        if tag=='G03' and o.name.startswith('东 · 夹墙'):remove(o,'west east garden partition')
        elif tag=='G03' and '锡海外垣'in o.name:clip(o,88.146)
        elif tag=='G02':
            if '低山' in o.name:remove(o,'west duplicate distant hills')
            else:clip(o,88.162)
        elif tag=='E01':clip(o,88.141)
        elif tag=='E02'and '东阶前坪'in o.name:clip(o,85.336)
        elif tag=='E05'and abs(y-85.554)<.136:
            o.location.y=85.35
            if abs(x)<8:o.location.x=math.copysign(7.451,x)
            w0=max(o.dimensions[:2])
            if w0>1.36:
                o.scale.x*=1.36/w0;o.scale.y*=1.36/w0
            audit['cedars'].append([o.name,*o.location])
        elif tag=='E06'and '南庭西 · 龙爪槐'in o.name:
            # Maintain the original tree well and root elevation; groom the overhanging specimen in this copy only.
            o.scale.x*=.864;o.scale.y*=.864
            audit['pruned']={'plant':o.name,'canopy_xy_factor':.864}
        elif tag=='E05'and y>86.033:remove(o,'west planting in east court')
        elif tag=='E08'and y>84.83:remove(o,'west grass at crossover')
        elif tag in ('G06','G07','G08'):
            if y>87.76 or (-50.9<x<-35.73 and y>-8)or(-104<x<-98 and y>70.16):remove(o,'west edge groves')
    prefix(c,'海');C1.children.link(c);s.collection.children.unlink(c)
assert len(audit['cedars'])==6
s.frame_set(1);bpy.context.view_layer.update();gc.collect()
print('WEST',len(s.objects),audit['discard'],flush=True)
imgs={hashlib.sha256(t.packed_file.data).hexdigest():t for t in bpy.data.images if t.packed_file}
with bpy.data.libraries.load(str(e),link=False)as (src,dest):
    dest.collections=[c for c in src.collections if len(c)>2 and c[0]in 'ADGPTWSYC' and c[1:3].isdigit()]
for c in dest.collections:
    if c:C2.children.link(c)
bpy.context.view_layer.update()
base=bpy.data.objects.new('东景原点 · 双塔轴心中点',None);C2.objects.link(base)
base.empty_display_type='CIRCLE';base.empty_display_size=.726;base.location=(0,144.15,0)
for c in list(C2.children):
    tag=c.name[:3]
    for ob in list(c.objects):
        u=ob.matrix_world.translation.y
        if tag=='G01' and '远地接山野'in ob.name:clip(ob,-56.,False)
        elif tag in ('G14','G15'):
            if '远山' in ob.name:
                ob.location.y-=96.64;ob.scale=(1.607,1.607,1.227)
            elif u< -56.15:
                remove(ob,'east outlying grove over west');continue
        if ob.parent is None:
            ob.parent=base;ob.matrix_parent_inverse=Matrix.Identity(4)
        if ob.type=='CAMERA' and '取景中心'in ob:
            q=list(ob['取景中心']);q[1]+=144.15;ob['取景中心']=q
    prefix(c,'水')
for im in list(bpy.data.images):
    if not im.packed_file:continue
    h=hashlib.sha256(im.packed_file.data).hexdigest()
    if h in imgs and im!=imgs[h] and im.colorspace_settings.name==imgs[h].colorspace_settings.name:
        im.user_remap(imgs[h]);bpy.data.images.remove(im);audit['images_reused']+=1
    else:
        imgs[h]=im
        im.filepath_raw='//assets/'+im.filepath.replace('\\','/').rsplit('/',1)[-1]
bpy.context.view_layer.update();gc.collect()
print('EAST',len(s.objects),audit['discard'],flush=True)
# Stepped ashlar transition. Use matching stones from the original west construction.
vtx=[];faces=[];mids=[];pal=[]
def block(x,y,z,dx,dy,dz,tag):
    m=next(m for m in bpy.data.materials if m.name.startswith(tag))
    if m not in pal:pal.append(m)
    k=len(vtx);vtx.extend([(x+a*dx*.5,y+b*dy*.5,z+t*dz*.5)for t in(-1,1)for a,b in[(-1,-1),(1,-1),(1,1),(-1,1)]])
    faces.extend([tuple(k+i for i in row)for row in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]);mids.extend([pal.index(m)]*6)
def flush(name,bev=.003):
    me=bpy.data.meshes.new(name);me.from_pydata(vtx,[],faces)
    for m in pal:me.materials.append(m)
    me.polygons.foreach_set('material_index',mids);me.update()
    o=bpy.data.objects.new(name,me);C3.objects.link(o)
    mod=o.modifiers.new('石作收棱','BEVEL');mod.width=bev;mod.segments=2
    vtx.clear();faces.clear();mids.clear();pal.clear()
    return o
def tiles(x0,x1,y0,y1,n,m,h=.015):
    dx=(x1-x0)/n;dy=(y1-y0)/m
    block((x0+x1)/2,(y0+y1)/2,-.043,x1-x0,y1-y0,.089,'01f')
    for i in range(n):
        for j in range(m):
            block(x0+(i+.5)*dx,y0+(j+.5)*dy,h-.024,dx-.006,dy-.006,.048,'08-%02d'%((i+4*j)%7))
for sg in (-1,1):
    tile=lambda a,b,*args:tiles(min(sg*a,sg*b),max(sg*a,sg*b),*args)
    tile(19.238,21.362,85.332,86.135,4,1,.013)
    tile(6.212,21.362,86.135,87.485,17,3,.014)
    for v in (86.135,87.485):block(13.788*sg,v,.004,15.152,.081,.043,'01d')
    flush(('北'if sg<0 else'南')+'路 · 跨院窄段与沿边')
tiles(-2.426,2.426,85.335,87.133,8,3,.013)
flush('东梯落脚 · 两支路汇入前坪')
for z,d,t,m in ((.131,.837,.388,'01d'),(.425,.704,.222,'01g'),(1.739,.513,2.46,'02a'),(2.976,.691,.163,'01a'),(3.111,.856,.097,'01g'),(3.232,1.062,.192,'01f'),(3.403,.531,.16,'01f')):
    block(27.868,88.146,z,1.884,d,t,m)
flush('西南角 · 1.47 米折垣补配',.011)

def camera(name,lens=29.,p=None,q=None):
    data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);C3.objects.link(o)
    data.clip_start=.043;data.clip_end=60500.;data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.lens=lens;data.display_size=.436
    if p is not None:
        o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o
def walkcam(key,data):
    cam=camera('行 · '+key+'路 · 海晏堂至观水法',24.381)
    values=np.c_[data[:,1:4],np.pi*.5+data[:,5],np.zeros(len(data)),-data[:,4]]
    # Author an exact action from the precomputed path. The file retains no runtime Python callback.
    cam.keyframe_insert('location',frame=1);cam.keyframe_insert('rotation_euler',frame=1)
    ad=cam.animation_data;bag=action_get_channelbag_for_slot(ad.action,ad.action_slot)
    for f in bag.fcurves:
        i=f.array_index+(3 if f.data_path=='rotation_euler'else 0)
        f.keyframe_points.add(len(data)-1)
        f.keyframe_points.foreach_set('co',np.c_[np.arange(1,len(data)+1),values[:,i]].astype('f').ravel())
        for kp in f.keyframe_points:kp.interpolation='LINEAR'
        f.update()
    curve=bpy.data.curves.new(key+'路 · 地面路径','CURVE');curve.dimensions='3D'
    spine=curve.splines.new('POLY');spine.points.add(len(data)-1)
    spine.points.foreach_set('co',np.c_[data[:,1:3],np.full(len(data),.067),np.ones(len(data))].astype('f').ravel())
    ob=bpy.data.objects.new(key+'路 · 路径（初始隐藏）',curve);C3.objects.link(ob);ob.hide_viewport=True;ob.hide_render=True
    cam['用途']='从海晏堂西面出发，沿'+key+'路经过五座花园节点，绕西塔，抵达观水法前阶并回望。'
    return cam
P=make();audit['routes']=report(P)
north=walkcam('北',P['北']);south=walkcam('南',P['南'])
ob=camera('总 · 两院鸟瞰',31.44,(182.6,-57.8,142.34),(-8.31,76.05,3.347))
camera('总 · 西阶东望',24.173,(0,84.161,8.728),(-5.04,138,4.2))
camera('总 · 分路望西',24.146,(-5.927,92.783,2.128),(-4.99,80.459,4.18))
camera('总 · 西塔回望海晏堂',28.1,(-9.103,109.16,7.422),(1.862,70.984,5.081))
camera('总 · 东西交界俯看',26.181,(-12,92,42.3),(0,86,.09))
s.camera=ob
from outlook import refine
refine(C3,audit)
for render_cam in s.objects:
    if render_cam.type=='CAMERA':render_cam.data.clip_end=60500.
s.frame_start=1;s.frame_end=len(P['北'])
s.render.engine='CYCLES';s.render.filepath='//renders/Two-courts_';s.render.use_sequencer=False
s.cycles.device='CPU';s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.denoising_use_gpu=False
s.render.compositor_device='CPU';s.render.use_motion_blur=True
s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
for key in ['说明','版本','时间','比例']:
    if key in s:del s[key]
s['用途']='两院联览。默认总览。选中“行 · 北路”或“行 · 南路”摄影机后 Ctrl+小键盘 0，再从第 1 帧播放。'
s['坐标']='采用海晏堂原点。远瀛观总成按 Y 轴东移 144.15 米。'
s['时间']='两条步行镜头同时布置，主视图固定。头 1,440 帧内的两套电影摄影机也予保留。此版本不含音频。'
s['复原边界']='两处总图的局部空距有约十一米差异。两侧道路和栽植连接是可通行的推演。'
for name,f in [('起步 · 西面观水',1),('午正 · 水力钟',1201),('到达 · 回望北面',s.frame_end-216),('两路终点',s.frame_end)]:
    s.timeline_markers.new(name,frame=f)
for key,v in P.items():
    for y0,n0 in ((13.,'堂后'),(68.,'库前'),(88.15,'过院'),(127.96,'绕塔')):
        i=int(np.abs(v[:,2]-y0).argmin());s.timeline_markers.new(key+'路 · '+n0,frame=i+1)
for screen in bpy.data.screens:
    for area in screen.areas:
        for sp in area.spaces:
            if sp.type!='VIEW_3D':continue
            sp.clip_start=.051;sp.clip_end=60500
            sp.region_3d.view_location=(-7.15,73.42,3.547)
            sp.region_3d.view_distance=156.4
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=4
            sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
            sp.shading.show_cavity=False
for o in s.objects:
    if o.select_get():o.select_set(False)
bpy.context.view_layer.objects.active=ob
s.frame_set(1);bpy.context.view_layer.update()
audit.update(objects=len(s.objects),west=len(C1.all_objects),east=len(C2.all_objects),crossing=len(C3.all_objects),
         cams=len([o for o in s.objects if o.type=='CAMERA']),suns=len([o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN']),
         meshes=len({o.data for o in s.objects if o.type=='MESH'}))
assert audit['suns']==1 and audit['west']>3170 and audit['east']>2550
for name in ('connection.md','README.md'):
    src=(root/'docs'/name if name=='connection.md'else root/name)
    if src.exists():
        txt=bpy.data.texts.new(src.name);txt.write(src.read_text(encoding='utf-8-sig'));txt.use_fake_user=True
if not args.dry:
    from append_records import normalize
    audit['append_metadata']=normalize(out,e)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    audit.update(output=dict(filename=out.name,bytes=out.stat().st_size,sha256=digest(out)))
assert all(p['sha256']==digest(f)for p,f in zip(sources,(w,e)))
(root/('work/assembly.json'if out.parent!=root else'docs/assembly.json')).write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
print('ASSEMBLED',audit['objects'],audit['cams'],audit.get('output'),flush=True)
