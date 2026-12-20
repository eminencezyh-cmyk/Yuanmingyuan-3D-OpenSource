"""A seven-camera native reader. Link the assembled site exactly once. Pack only the archival backplates here.
Run with factory settings in background mode. No code executes when the resulting file is opened.
"""
from pathlib import Path
import bpy,math,sys,json,hashlib
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
assert bpy.app.background and not bpy.context.preferences.filepaths.use_scripts_auto_execute
root=Path(__file__).resolve().parents[1]
site=root/'Xiyanglou.blend';target=root/'Seven-Views.blend'
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
fit=json.loads((root/'docs/plate-fit.json').read_text(encoding='utf-8-sig'))
master=json.loads((root/'docs/assembly.json').read_text(encoding='utf-8-sig'))
# The historical camera fit records the initial master hash. A local rebuild has a new hash.
assert sha(site)==master['output']['sha256']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.name='乾隆七图 · 对读'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
s['阅读']='方向键切换第十至十六图。属性编辑器内的相机数据可调整背景图像的不透明度。F12 只渲染几何。'
s['联览']='与 Xiyanglou.blend 放在同一目录。材质、日照、建筑和水景由两院联览直接提供。'
s['来源']='曼彻斯特大学图书馆藏，书格整理，Zeroiszen 上传到 Wikimedia Commons 的 CC0 文件第 13 至 19 页。'
s['视向']='按图版中可定位的构件反求移轴取景。画中被放大的细节与同一台摄影机可见的范围并不处处吻合。'
with bpy.data.libraries.load(str(site),link=True,relative=True) as (src,dst):
    dst.collections=[c for c in src.collections if c[:2]in ('一　','二　','三　')]
    dst.worlds=[w for w in src.worlds if '晴昼'in w]
assert len(dst.collections)==3 and all(dst.collections) and len(dst.worlds)==1
s.world=dst.worlds[0]
c=bpy.data.collections.new('〇　图版取景 · 左右方向键换图');s.collection.children.link(c)
for coll in sorted(dst.collections,key=lambda x:x.name):
    s.collection.children.link(coll)
sys.path.insert(0,str(root/'src'))
from plate_sections import apply
groups=apply(s,list(dst.collections))
assert len(s.objects)==master['objects'] and len(bpy.data.libraries)==1
lib=list(bpy.data.libraries)[0];lib.filepath='//Xiyanglou.blend'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.36
s.frame_start=1321;s.frame_end=1327
r=s.render;r.resolution_x=4000;r.resolution_y=2460;r.resolution_percentage=100
r.pixel_aspect_x=1;r.pixel_aspect_y=1;r.fps=24;r.fps_base=1
r.engine='CYCLES';r.use_motion_blur=False;r.use_compositing=False;r.use_sequencer=False
r.compositor_device='CPU';r.filepath='//renders/Sheet_'
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=18
cy=s.cycles;cy.device='CPU';cy.samples=36;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.026
cy.denoiser='OPENIMAGEDENOISE';cy.denoising_use_gpu=False;cy.use_denoising=True;cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
cy.max_bounces=6;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transmission_bounces=6;cy.transparent_max_bounces=12
cy.sample_clamp_indirect=4.5;cy.blur_glossy=.5
cams=[]
for j in range(10,17):
    p=fit['plates'][str(j)]
    name='版 %02d　'%j+p['title']
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);c.objects.link(o)
    o.location=p['eye'];o.rotation_euler=V((*p['orientation'],0)).to_track_quat('-Z','Y').to_euler()
    d.sensor_width=p['sensor_mm'];d.sensor_fit='HORIZONTAL';d.lens=p['lens_mm']
    d.clip_start=p['clip_start'];d.clip_end=60500.;d.display_size=.78
    d.shift_x=p['shift_x'];d.shift_y=p['shift_y'];d.passepartout_alpha=1
    o['图版']=p['title'];o['参照宽度']=1200;o['图号']=j
    o['图上中位偏差 px']=p['median_px'];o['拟合点数']=p['used']
    if j in (11,12,13,15):o['取景说明']={11:'仅在本帧暂隐北侧近墙与墙外树列。',12:'相机越过西塔，暂隐西墙、折墙和岛上树石，以便观察折梯。',13:'仅在本帧暂隐南侧近墙与墙外树列。',15:'近裁面越过御座和石屏，暂隐南端阶台与门楼，保留三池及北面的远瀛观。'}[j]
    ref=p['reference'];path=root/ref['file']
    assert sha(path)==ref['sha256']
    img=bpy.data.images.load(str(path),check_existing=False);img.name='乾隆铜版 · '+name
    assert list(img.size)==[ref['width'],ref['height']]
    img.pack();img.filepath_raw='//'+ref['file']
    assert hashlib.sha256(img.packed_file.data).hexdigest()==ref['sha256']
    d.show_background_images=True;b=d.background_images.new();b.image=img;b.display_depth='FRONT'
    b.frame_method='FIT';b.alpha=.32
    marker=s.timeline_markers.new('%02d　%s'%(j,p['title']),frame=1311+j);marker.camera=o
    cams.append(o)
    s.view_settings.exposure={11:.43,12:.095,16:-.04}.get(j,-.36)
    o['曝光级']=s.view_settings.exposure
    s.keyframe_insert(data_path='view_settings.exposure',frame=j+1311,group='七图独立测光')
s.camera=cams[0]
bpy.context.view_layer.update()
for j,o in enumerate(cams,10):
    s.frame_set(1311+j)
    if s.camera!=o:raise AssertionError((j,o.name,s.camera.name))
    p=fit['plates'][str(j)]
    for k in p['marks']:
        u,v,z=world_to_camera_view(s,o,V(k['world']))
        uv=[1200*u,738*(1-v)-(738-p['pixel_height'])/2]
        assert abs(uv[0]-k['predicted'][0])<.006 and abs(uv[1]-k['predicted'][1])<.006 and z>o.data.clip_start,(j,k['label'],uv,k['predicted'],z)
    print('CAMERA',j,o.name,'shift',o.data.shift_x,o.data.shift_y,flush=True)
s.frame_set(1321)
for win in bpy.context.window_manager.windows:
    win.scene=s
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.overlay.show_overlays=True;sp.overlay.show_floor=False
            sp.overlay.show_extras=False;sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False
            sp.overlay.show_outline_selected=False;sp.overlay.show_text=False
            sp.show_gizmo=False;sp.clip_end=60000.
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8
        if area.type=='PROPERTIES':area.spaces.active.context='SCENE'
for o in bpy.context.selected_objects:o.select_set(False)
for o in cams:o.select_set(False)
info=bpy.data.texts.new('七图对读 · 使用说明')
info.write('\n'.join(str(s[k])for k in ['阅读','联览','来源','视向'])+'\n\n'+'\n'.join('%d    第 %d 图   %s'%(1311+j,j,fit['plates'][str(j)]['title'])for j in range(10,17)))
info.use_fake_user=True
assert s.camera==cams[0] and lib.filepath=='//Xiyanglou.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
(root/'docs/plate-sections.json').write_text(json.dumps(dict(reader=sha(target),source=fit['source'],by_plate=groups),ensure_ascii=False,indent=2),encoding='utf-8')
print('SAVED',target.name,target.stat().st_size,sha(target),flush=True)
