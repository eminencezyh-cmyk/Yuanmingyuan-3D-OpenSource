"""Run only against the original, pre-lit Yangquelong model. Keeps all survey cameras."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from cut import SHOTS,pose
from math import sin,cos
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene;r=s.render;c=s.cycles
assert bpy.app.background and len(s.timeline_markers)==0
assert len([ob for ob in s.objects if ob.type=='CAMERA'])==12 and len(s.objects)==1541
assert (s.frame_start,s.frame_end,r.fps)==(1,3600,60)
if not bpy.data.filepath or len(args)!=1:raise ValueError('Pass the base scene and one new .blend output path')
p=Path(args[0]).resolve()
if p.suffix.lower()!='.blend' or p.exists():
    raise FileExistsError('Choose a new .blend path')
p.parent.mkdir(parents=True,exist_ok=True)
import bird_motion as rig
import plumage_detail
plumage_detail.enhance(s)
rig.animate(s)
s.frame_set(1)
house=bpy.data.collections.new('10　晨光过廊 · 正片二十二镜')
s.collection.children.link(house)
def curves(id):
    for layer in id.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                yield from bag.fcurves
def linear(id):
    for cr in curves(id):
        for k in cr.keyframe_points:k.interpolation='LINEAR'
def capture(q):
    i=q['id'];name='%02d　'%i+q['name']
    d=bpy.data.cameras.new('正片 '+name)
    o=bpy.data.objects.new('正片 '+name,d);house.objects.link(o)
    o['镜号']=i;o['成片顺序']=i;o['起帧']=q['first'];o['止帧']=q['last']
    d.sensor_fit='AUTO';d.lens=q['lens'];d.clip_start=.012;d.clip_end=512
    d.dof.use_dof=True;d.dof.aperture_fstop=q['aperture'];d.dof.aperture_blades=9;d.passepartout_alpha=1.
    o.rotation_mode='QUATERNION'
    last=None
    for f in range(q['first']-1,q['last']+2):
        eye,aim,focus=map(Vector,pose(i,f,rig))
        v=(aim-eye).normalized()
        quat=v.to_track_quat('-Z','Y')
        if last is not None:quat.make_compatible(last)
        last=quat.copy()
        o.location=eye;o.rotation_quaternion=quat
        d.dof.focus_distance=(focus-eye).dot(v)
        assert d.dof.focus_distance>.18
        o.keyframe_insert('location',frame=f)
        o.keyframe_insert('rotation_quaternion',frame=f)
        d.dof.keyframe_insert('focus_distance',frame=f)
    linear(o);linear(d)
    s.timeline_markers.new(name,frame=q['first']).camera=o
    return o
cams=[capture(q) for q in SHOTS]
s.camera=cams[0]
# Small card softboxes, above the west grille. Catchlights only, invisible to the lens.
def card(title,pt,target,power,size):
    d=bpy.data.lights.new(title,'AREA');d.energy=power;d.shape='DISK';d.size=size
    d.color=(1.,.92,.793)
    o=bpy.data.objects.new(title,d);house.objects.link(o)
    o.location=pt;o.rotation_euler=(Vector(target)-Vector(pt)).to_track_quat('-Z','Y').to_euler()
    o.visible_diffuse=False;o.visible_transmission=False;o.visible_volume_scatter=False
for k in (-1,1):
    card('铜丝窗 · 眼神光',(k*4.3,-3.24,1.416),(k*4.77,-2.06,.785),17,.414)
    card('后窗 · 羽缘',(k*5.6,-.823,1.85),(k*4.8,-2.02,.63),29,.761)
# A weak coherent breeze across the grove. Each tree pivots at the planted origin.
for ob in s.objects:
    if not ob.name.startswith(('林木 · ','庭柏')):continue
    x,y,z=ob.location;phase=.25*x-.071*y
    base=ob.rotation_euler.copy()
    for f in range(0,3613,12):
        t=f/60.
        w=.002 if ob.name.startswith('林木') else .001
        ob.rotation_euler.x=base.x+w*(.57*sin(1.264*t+phase)+.34*sin(1.927*t-.52*phase)+.14*sin(3.9*t+.3*x))
        ob.rotation_euler.y=base.y+w*(.29*cos(2.15*t-phase)+.31*sin(1.14*t+.36*phase))
        ob.keyframe_insert('rotation_euler',index=0,frame=f)
        ob.keyframe_insert('rotation_euler',index=1,frame=f)
r.use_motion_blur=True;r.motion_blur_shutter=.442;r.fps=60;r.fps_base=1.
r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=100
r.pixel_aspect_x=r.pixel_aspect_y=1.
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
r.filepath='//frames/f';r.use_persistent_data=True;r.engine='CYCLES'
c.use_animated_seed=False;c.seed=0;c.use_adaptive_sampling=True;c.adaptive_min_samples=6
c.samples=80;c.adaptive_threshold=.016;c.use_denoising=True
c.denoiser='OPENIMAGEDENOISE';c.device='GPU';c.denoising_use_gpu=True
s.name='晨光过廊　｜　竖屏正片 60p'
s.frame_set(1)
note=bpy.data.texts.new('01 · 正片放映说明')
note.write('养雀笼 · 晨光过廊\n\n立体场景，竖画幅。1 至 3600 帧，每秒 60 帧。\n请沿时间线标记切换 22 台正片摄影机。09 集合保留图版与静帧机位。\n动物表演和摄影机跟焦已烘焙，免脚本运行。此版仅含三维场景与动画，未附配乐、成片或剪辑工程。\n鸟种、姿态、色彩、景观尺寸和园林植被含艺术推拟。\n')
for t in bpy.data.texts:
    if t.name.startswith('读我 · '):t.clear()
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.camera=s.camera
        a.spaces.active.overlay.show_overlays=False
assert len(s.timeline_markers)==22
assert len([im for im in bpy.data.images if im.source=='FILE' and im.packed_file])==18
bpy.context.preferences.filepaths.save_version=0
result=bpy.ops.wm.save_as_mainfile(filepath=str(p),relative_remap=False,compress=True)
if 'FINISHED' not in result:raise RuntimeError('Could not save the cinema model')
print('CAMERAS',len(cams),len(s.objects),s.camera.name,flush=True)
