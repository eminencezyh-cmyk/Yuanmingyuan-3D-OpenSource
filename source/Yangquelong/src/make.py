"""Independent scene builder. Start from Blender background, factory startup."""
from pathlib import Path
import sys,importlib,bpy,json
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import craft as C,palette
from craft import SC,step
from layout import *
def camera(k,name,pos,aim,lens,ap=11):
    label=f'{k:02d}　'+name
    d=bpy.data.cameras.new(label)
    o=bpy.data.objects.new(label,d)
    C.layer('09　取景 · 东西两面').objects.link(o)
    o.location=pos;o.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    d.lens=lens;d.sensor_fit='AUTO';d.clip_start=.012;d.clip_end=512
    d.dof.use_dof=ap>0;d.dof.aperture_fstop=max(1.,ap);d.dof.aperture_blades=9
    d.dof.focus_distance=(Vector(aim)-Vector(pos)).length
    d.passepartout_alpha=1.
    o['焦点']=list(aim)
    return o
def lenses():
    qs=[
    ('西园全景',(0,-39.3,7.12),(0,-4.97,4.59),23.6,11),
    ('东桥回望',(-.12,37.5,3.94),(0,5.63,5.77),24.1,14),
    ('五楼与门廊',(8.41,-15.98,2.38),(1.24,-6.33,4.93),24,8),
    ('雕龛与翼柱',(-8.97,12.3,1.98),(-4.93,5.16,4.16),28,8),
    ('檐下观泉',(3.51,-9.44,1.32),(4.91,-5.9,1.69),37,5.6),
    ('金翎',(-4.18,-3.315,1.268),(-5.081,-1.918,.402),43,7.1),
    ('穿堂朝东',(.17,-4.23,1.37),(0,3.41,2.62),29,9),
    ('花门回光',(1.01,10.168,1.78),(-.34,4.943,3.12),28,7.1),
    ('月台与西园',(-22.14,-30.3,20.81),(0,-4.,3.92),23,0),
    ('东水院',(9.61,26.17,1.12),(1.24,9.71,5.93),24,10),
    ('图六 · 西立面',(0,-36.8,4.93),(0,-4.69,5.90),18.05,0),
    ('图七 · 东立面',(0,34.6,4.63),(0,5.61,5.89),19.6,0)]
    views=[camera(j,*q)for j,q in enumerate(qs,1)]
    SC.camera=views[0]
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            s=area.spaces.active;s.overlay.show_overlays=False
            s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=7
            s.clip_end=520;s.shading.color_type='MATERIAL';s.shading.show_cavity=True;s.shading.cavity_type='WORLD'
def main():
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Use background mode and a factory startup scene')
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)!=1:raise ValueError('Expected one new .blend output path')
    file=Path(args[0]).resolve()
    if file.suffix.lower()!='.blend' or file.exists() or file.with_suffix('.json').exists():
        raise FileExistsError('Choose a new .blend path with no adjacent JSON file')
    file.parent.mkdir(parents=True,exist_ok=True)
    C.setup('final')
    r=SC.render;r.engine='CYCLES';r.fps=60;r.fps_base=1.
    r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=100
    r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB'
    r.filepath='//frames/YQL_'
    SC.frame_start=1;SC.frame_end=END
    SC.cycles.samples=96;SC.cycles.use_adaptive_sampling=True;SC.cycles.adaptive_threshold=.013
    SC.cycles.adaptive_min_samples=8;SC.cycles.max_bounces=6;SC.cycles.diffuse_bounces=3;SC.cycles.glossy_bounces=3
    SC.cycles.transmission_bounces=4;SC.cycles.caustics_reflective=False;SC.cycles.caustics_refractive=False
    SC.cycles.use_denoising=True;SC.cycles.sample_clamp_indirect=4.
    SC.view_settings.view_transform='AgX';SC.view_settings.look='AgX - Medium High Contrast';SC.view_settings.exposure=.3
    palette.build()
    for name in 'passage courts west east peafowl dawn'.split():
        importlib.import_module(name).build()
        step(name,meshes=len(bpy.data.meshes),n=len(SC.objects))
    lenses()
    bpy.context.view_layer.update()
    note=bpy.data.texts.new('读我 · 养雀笼')
    note.write('养雀笼 · 晨光过廊\n\n圆明园西洋楼乾隆铜版图第六、七图参照。建筑艺术推拟，非测绘档案。\n坐标单位米，+Y 朝东，+X 朝南。西苑五楼，东院石龛，中心为贯通的穿堂。\n选中取景集合中的相机，按 Ctrl + 数字键盘 0 切换。前十个机位竖构图，图六、图七两机位按横构图比较。\n模板保留竖版 1080 × 1920，60 fps。相机为取景点，尚未剪辑动画。\n')
    bpy.context.preferences.filepaths.save_version=0
    for m in bpy.data.materials:
        if m.users and m.node_tree:m.use_fake_user=True
    bpy.ops.file.pack_all()
    for im in bpy.data.images:
        if im.source=='FILE' and im.packed_file:
            path='//Textures/'+Path(im.filepath_raw).name
            im.filepath_raw=path
            for f in im.packed_files:f.filepath=path
    SC['License']='CC BY 4.0 · eminencezyh-cmyk · https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource'
    step('Complete',meshes=len(bpy.data.meshes),objects=len(SC.objects),v=sum(len(m.vertices)for m in bpy.data.meshes),p=sum(len(m.polygons) for m in bpy.data.meshes))
    result=bpy.ops.wm.save_as_mainfile(filepath=str(file),relative_remap=False,compress=True)
    if 'FINISHED' not in result:raise RuntimeError('Could not save the base model')
    file.with_suffix('.json').write_text(json.dumps(C.LOG,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
