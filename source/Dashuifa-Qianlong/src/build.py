"""Rebuild from source in a separate, factory-default Blender 5.3 process."""
import bpy,sys,math,gc,json,os,time,traceback
from mathutils import Vector as V
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
if not bpy.app.background:raise RuntimeError('Use Blender in background mode, outside any open editing session')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
import common as g
s=g.s
for d in ('docs','work/water','work/review','models','stills','film','work/frames'):(root/d).mkdir(parents=True,exist_ok=True)
def timecheck(label):
    assert not g.pts, ('Uncommitted geometry',label)
    g.frame();gc.collect()
    print('READY',label,len(s.objects),len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes),round(time.perf_counter()-start,2),flush=True)
def pack():
    info=[]
    for im in bpy.data.images:
        if im.type in ('RENDER_RESULT','COMPOSITING') or im.source=='VIEWER':continue
        p=Path(bpy.path.abspath(im.filepath))
        if not im.packed_file and im.source=='FILE':
            if not p.exists():raise FileNotFoundError(im.name)
            im.pack()
        if im.packed_file:
            name=p.name if p.name else im.name
            if (root/'assets'/name).exists():im.filepath='//assets/'+name
            info.append((im.name,im.filepath,im.colorspace_settings.name,im.packed_file.size))
        elif im.source not in ('GENERATED',):raise RuntimeError((im.name,im.source))
    (root/'work'/'used-images.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf-8')
    print('PACKED',len(info),'images',sum(item[3] for item in info),'bytes',flush=True)
def render_options():
    s.name='大水法　|　逐鹿';s.frame_start=1;s.frame_end=1440;r=s.render
    r.engine='CYCLES';r.resolution_x=3840;r.resolution_y=2160;r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1.;r.fps=24;r.fps_base=1.;r.use_persistent_data=True
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=15
    r.filepath='//film/frames/DSF_';r.use_file_extension=True;r.film_transparent=False
    c=s.cycles;c.device='GPU';c.samples=36;c.preview_samples=20;c.use_adaptive_sampling=True;c.adaptive_threshold=.029
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True;c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.364
    c.use_animated_seed=False;c.seed=1786
    r.use_motion_blur=True;r.motion_blur_shutter=.397
    for o in s.objects:
        if o.type=='MESH' and any(co.name.startswith(('W','B')) for co in o.users_collection):
            # Sub-frame droplet recycling must not draw a streak between two successive ballistic events.
            if hasattr(o.cycles,'use_deform_motion'):o.cycles.use_deform_motion=False
            if any(m.type=='NODES' for m in o.modifiers) and hasattr(o.cycles,'use_motion_blur'):o.cycles.use_motion_blur=False
def screens():
    for screen in bpy.data.screens:
        for area in screen.areas:
            for sp in area.spaces:
                if sp.type=='VIEW_3D':
                    sp.clip_start=.049;sp.clip_end=60500
                    sp.region_3d.view_distance=39.12;sp.region_3d.view_location=(-15,0,4)
                    sp.region_3d.view_rotation=(V((0,-15,4))-V((0,-59,9))).to_track_quat('-Z','Y')
                    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=5
                    sp.overlay.show_overlays=False
                    sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
                    sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'

def main():
    import niche,ponds,yuanying,yy_store,throne,hunt,towers,court,garden,flow,lookdev,cinematography
    lookdev.new_water()
    for fn in (niche,ponds,yuanying,yy_store,throne,hunt,towers,court,garden,flow):
        fn.build(g);timecheck(fn.__name__)
    lookdev.materials(g);lookdev.lighting(g);timecheck('surfaces')
    render_options();cinematography.build(s)
    s.frame_set(227)
    bpy.context.view_layer.update()
    pack();screens();timecheck('packed')
    for ob in s.objects:
        if ob.select_get():ob.select_set(False)
    bpy.context.view_layer.objects.active=s.camera
    target=root/(args[args.index('to')+1] if 'to' in args else 'Dashuifa.blend')
    for fn in sorted((root/'docs').glob('*.md')):
        txt=bpy.data.texts.new(fn.name);txt.write(fn.read_text(encoding='utf-8-sig'));txt.use_fake_user=True
    s['比例']='1 Blender 单位 = 1 米。+X 南，+Y 东，+Z 上。由南侧观水法朝北。'
    s['定位']='双塔轴心中点，对应首景 (0,144.15,0) m。两图局部接缝见接景说明。'
    s['版本']='乾隆后期复原研究 · 远瀛观、大水法与观水法。照片未能实证的立面和装饰均为推拟。'
    s['时间']='每秒 24 帧 · 1–1440 共 60 秒。演示持续供水，非时辰水钟。'
    s['说明']='切换 C02 固定机位检查。W01–W12 单列各处射流、跌水、水体和局部雾。'
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    print('COMPLETE',target,target.stat().st_size,round(time.perf_counter()-start,2),flush=True)
start=time.perf_counter()
if __name__=='__main__':main()
