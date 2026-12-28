"""Blender background entry. Only run with factory startup, no open project. A stage may be built alone."""
import bpy,sys,os,json,math,importlib,time,gc,argparse
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import craft as C,layout as L,palette
from craft import Batch,SC,step
from evidence import write,sha
def parser():
    p=argparse.ArgumentParser()
    p.add_argument('--part',default='all')
    p.add_argument('--lod',default='final',choices=['sketch','study','final','detail'])
    p.add_argument('--to',type=Path);p.add_argument('--still',type=Path)
    p.add_argument('--record',type=Path)
    p.add_argument('--width',type=int,default=680)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--eye',type=float,nargs=3,default=(8,-25,12))
    p.add_argument('--look',type=float,nargs=3,default=(0,0,9))
    p.add_argument('--lens',type=float,default=52.)
    p.add_argument('--device',default='CPU')
    p.add_argument('--sky',type=float,nargs=4,default=(-69.,29.,5.5,.68))
    p.add_argument('--ev',type=float,default=-.31)
    p.add_argument('--camera',type=int,default=0)
    p.add_argument('--frame',type=int,default=0)
    p.add_argument('--zones',default='')
    p.add_argument('--replace',action='store_true')
    p.add_argument('--dry',action='store_true')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])
def cycles(device='CPU'):
    r=SC.render;r.engine='CYCLES';c=SC.cycles
    r.resolution_x=2560;r.resolution_y=1440;r.resolution_percentage=100
    r.fps=60;r.fps_base=1.
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8'
    r.image_settings.compression=18;r.film_transparent=False
    r.use_persistent_data=False
    c.samples=64;c.preview_samples=12;c.use_denoising=True;c.use_preview_denoising=True
    c.use_adaptive_sampling=True;c.adaptive_threshold=.022;c.adaptive_min_samples=5
    c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=5
    c.transparent_max_bounces=5;c.volume_bounces=0;c.sample_clamp_indirect=6.
    c.use_animated_seed=False;c.seed=1786
    c.denoiser='OPENIMAGEDENOISE'
    if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=False
    c.device='CPU'
    if device!='CPU':
        prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type=device
        prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type==device
        assert any(d.use for d in prefs.devices)
        c.device='GPU'
def test_view(eye,look,lens):
    cam=bpy.data.cameras.new('单项形体检视');o=bpy.data.objects.new('单项形体检视',cam)
    C.layer('测　临时机位').objects.link(o)
    cam.lens=lens;cam.clip_start=.025;cam.clip_end=66000;cam.sensor_width=36.;cam.display_size=.3
    o.location=eye;o.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    SC.camera=o;return o
def plate():
    z=0.
    keys=['foot','stone','light','ivory','aqua','blue','ink','jade','honey','gold','bronze']
    a=Batch();a.box(0,0,-.18,16,7,.36,'walk',.096,4)
    for i,key in enumerate(keys):
        x=(i-(len(keys)-1)*.5)*1.
        a.square_profile(x,0,[(0,.88,.88),(.09,.88,.88),(.135,.78,.78),(.16,.78,.78)],'foot')
        a.turn(x,0,[(.13,.3),(.21,.39),(.32,.36),(.41,.18),(.54,.18),(.62,.28),(.66,.27)],key,48)
        a.bead(x,0,1.07,.415,key,n=58,m=28)
        a.post(x,0,1.46,.06,.12,'bronze')
        a.ring(x,0,1.55,.08,.014,'gold')
    a.flush('石材与五色釉对照','测　材质',bevel=.005)
def headless_build(a):
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Use blender -b --factory-startup --disable-autoexec and an empty factory scene.')
    if a.to and a.to.exists() and not a.replace:raise FileExistsError('Choose a new destination: '+str(a.to))
    os.environ['XFS_LAYERS']=a.zones
    C.setup(a.lod);SC.frame_start=1;SC.frame_end=3600
    cycles(a.device);palette.build();palette.light(*a.sky,exposure=a.ev)
    parts=a.part.split(',')if a.part!='all'else ['terrain','mound','pavilion','west','east','river','theatre','outcrop','planting','groundcover','film']
    if a.to and 'film' in parts and parts[-1]!='film':raise ValueError('The camera sequence must be built last.')
    for code in parts:
        if a.to and code=='film':
            import viewport
            viewport.build()
        step('begin',part=code)
        if code=='plate':plate()
        else:
            item=importlib.import_module(code);item.build()
            if code=='planting' and 'terrain' in parts:
                import west_beyond
                west_beyond.stand()
        gc.collect();step('made',part=code,unique=len(bpy.data.meshes),objects=len(SC.objects),faces=sum(len(m.polygons)for m in bpy.data.meshes))
    if 'film'not in parts:test_view(a.eye,a.look,a.lens)
    elif a.camera:
        marker=sorted(SC.timeline_markers,key=lambda x:x.frame)[a.camera-1]
        from camera_book import plan
        SC.frame_set(plan()[a.camera-1]['mid'])
    if a.frame:SC.frame_set(a.frame)
    bpy.context.view_layer.update()
    if a.to:
        for key,m in list(C.PACK.items()):
            if m.users==0:del C.PACK[key]
        for block in list(bpy.data.materials):
            if block.users==0:bpy.data.materials.remove(block)
        for w in list(bpy.data.worlds):
            if w.users==0:bpy.data.worlds.remove(w)
        for img in list(bpy.data.images):
            if img.source=='FILE'and img.users==0:bpy.data.images.remove(img)
    counts=dict(blender=bpy.app.version_string,parts=parts,lod=a.lod,objects=len(SC.objects),meshes=len(bpy.data.meshes),materials=len(bpy.data.materials),
             faces=sum(len(m.polygons)for m in bpy.data.meshes),verts=sum(len(m.vertices)for m in bpy.data.meshes),
             lights=len([o for o in SC.objects if o.type=='LIGHT']),cameras=len([o for o in SC.objects if o.type=='CAMERA']),
             layers={n:len(c.objects)for n,c in C.LAYER.items()},materials_in_use=sorted(k for k,m in C.PACK.items()if m.users))
    if a.to:
        a.to.parent.mkdir(exist_ok=True,parents=True)
        if 'film'in parts:import film;film.ready(a,counts)
        for im in bpy.data.images:
            if im.source=='FILE' and im.users and not im.packed_file:
                im.pack()
                im.filepath='//assets/'+Path(im.filepath).name
        bpy.context.preferences.filepaths.save_version=0
        step('save',file=a.to.name)
        assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(a.to.resolve()),compress=True,relative_remap=False)
        counts['sha256']=sha(a.to)
    if a.still:
        a.still.parent.mkdir(exist_ok=True,parents=True)
        r=SC.render;r.resolution_x=a.width;r.resolution_y=round(a.width*9/16)
        r.resolution_percentage=100;r.filepath=str(a.still.resolve());r.use_file_extension=True
        SC.cycles.samples=a.samples;SC.cycles.adaptive_min_samples=min(4,a.samples)
        step('test',camera=SC.camera.name,frame=SC.frame_current)
        bpy.ops.render.render(write_still=True)
        assert a.still.is_file()
    step('done',faces=counts['faces'],objects=counts['objects'])
    if a.record:write(a.record,dict(counts=counts,calls=C.LOG))
if __name__=='__main__':headless_build(parser())