"""Create an editable derivative only from the checked, self-contained source .blend."""
from pathlib import Path
import sys,os,json,ctypes,time,hashlib,bpy
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here), str(here.parent/'src')]
import layout as L
import craft as C
import ornament,wings,surfaces,vision

def named(prefix):
    m=[s for s in bpy.data.materials if s.name.startswith(prefix+'　')]
    assert len(m)==1,(prefix,m)
    return m[0]

def setup():
    for k,v in dict(stone='石01',light='石02',shadow='石03',foot='石04',plaster='墙01',ivory='釉06',
        aqua='釉02',honey='釉03',jade='釉04',leaf='釉08',blue='釉01',ink='釉05',tile='釉09',
        tile2='釉10',gold='金01',bronze='金02',wood='木01').items():
        C.PACK[k]=named(v)
    C.LAYER.update({c.name:c for c in bpy.data.collections})
    C.QUALITY=1.
    assert len(bpy.data.scenes)==1

def build(target,variant,level):
    t=time.perf_counter()
    s=bpy.context.scene
    target=Path(target).resolve()
    assert bpy.app.background and bpy.data.filepath
    if target.suffix!='.blend' or target.exists() or target.with_suffix('.json').exists():
        raise FileExistsError("Use a new .blend name with no matching JSON file")
    target.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    assert not s.get('影院版修订')
    setup()
    d=dict(original=Path(bpy.data.filepath).name,revision=level,variant=variant)
    print('REPAIR',target,flush=True)
    d['ornaments']=[ornament.crestbridge().name,ornament.bottle().name]
    print('RELIEFS',d['ornaments'],flush=True)
    d['studs']=wings.build()
    print('WINGS',d['studs'],flush=True)
    d['adjusted']=surfaces.build()
    d['shots']=vision.apply(variant)
    if (here/'meadow.py').is_file() and level!='proof':
        import meadow
        d['hillside']=meadow.build()
    if (here/'finish.py').is_file() and level!='proof':
        import finish
        d['finishing']=finish.build()
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s.render.fps=60;s.render.fps_base=1.
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.samples=64;s.cycles.adaptive_threshold=.0155;s.cycles.adaptive_min_samples=5
    s.render.filepath='//frames/line_'
    s.frame_set(930)
    s['影院版修订']='线法山与湖东线法画 · 1920×1080 / 60 fps。建筑、植被、绘景与构造为图像资料基础上的数字推拟。'
    s['剪辑提示']='源动作以原工程 22 镜次序保留。正片以第六镜全景起，继接 1–5 和 7–22 镜。'
    s['画背构造']='十面景墙背后添木骨、支撑与抱箍，画绢背面增加随山脊收边的合缝木板。细部属推拟。'
    s['拍摄内容']='西门卷草收口、东门瓶身莲瓣与湖东画架均为可编辑的立体几何。'
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active
                v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=4.0
                v.overlay.show_overlays=False
    assert len([i for i in bpy.data.images if i.source=='FILE' and i.users and not i.packed_file])==0
    d.update(objects=len(s.objects),materials=len(bpy.data.materials),images=sum(1 for p in bpy.data.images if p.packed_file))
    print('SAVE',d['objects'],time.perf_counter()-t,flush=True)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False,relative_remap=False)
    d['seconds']=round(time.perf_counter()-t,4)
    target.with_suffix('.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
    print('SAVED',target.name,d['seconds'],flush=True)
if __name__=='__main__':
    guard=ctypes.windll.kernel32.SetThreadExecutionState if sys.platform=='win32' else lambda a:None
    guard(0x80000001)
    try:build(*sys.argv[sys.argv.index('--')+1:])
    finally:guard(0x80000000)
