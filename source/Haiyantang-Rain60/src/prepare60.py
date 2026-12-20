"""Create self-contained 2K/60 cameras and retime a verified copy opened with --disable-autoexec."""
import bpy,sys,argparse,json,math,hashlib,re,os,time
from mathutils import Vector as V
from pathlib import Path
from bpy_extras.anim_utils import action_get_channelbag_for_slot
sys.path.insert(0,str(Path(__file__).parent))
import lenses
p=argparse.ArgumentParser()
p.add_argument('--root',type=Path,required=True);p.add_argument('--draft',action='store_true')
p.add_argument('--details',action='store_true')
p.add_argument('--film',default='Rain60.blend')
p.add_argument('--media',type=Path)
p.add_argument('--jets',action='store_true');p.add_argument('--before',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
folder=a.root.resolve();docs=folder/'docs';docs.mkdir(parents=True,exist_ok=True)
assert bpy.app.background and not bpy.context.preferences.filepaths.use_scripts_auto_execute
source=Path(bpy.data.filepath)
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert digest(source)=='c8bffc3a1d68f28c2568633c0259c055cb7f9f12839b58caaef61361af99af04', 'Use Rain.blend from the unmodified 07-early-studies release'
s=bpy.context.scene;r=s.render
assert s.frame_end==525 and r.fps==24 and not bpy.data.libraries
s.name='雨落海晏堂 · 午正';r.filepath='//frames/H_';s.frame_set(1)
r.use_sequencer=False
if s.sequence_editor:s.sequence_editor_clear()
for snd in list(bpy.data.sounds):bpy.data.sounds.remove(snd)
ctrl=next(o for o in s.objects if 'manual_seconds'in o)
ctrl['start_seconds']=43159.;ctrl['clock_rate']=1.;ctrl['manual_seconds']=-1.
ctrl['单位']='m, s, 60 fps'
ctrl.id_properties_ui('start_seconds').update(default=43159.,description='影片开头为 11:59:19，正午为第 2461 帧。');ctrl.update_tag()
owners=[*bpy.data.objects,*bpy.data.shape_keys,*bpy.data.node_groups,*bpy.data.materials,*[m.node_tree for m in bpy.data.materials if m.node_tree],s.world.node_tree]
seen=set();retimed=0;actions=0
for o in owners:
    ad=o.animation_data
    if not ad:continue
    for fc in ad.drivers:
        expr=fc.driver.expression
        if 'frame' not in expr:continue
        if '*r/24' in expr:
            adjusted=expr.replace('*r/24','*r/60')
        else:
            adjusted=re.sub(r'\bframe\b','(frame*0.4+0.6)',expr)
        fc.driver.expression=adjusted
        assert fc.driver.is_simple_expression and fc.driver.expression==adjusted,(o.name,expr,adjusted)
        retimed+=1
    if not ad.action or ad.action in seen or isinstance(o,bpy.types.Object) and o.type=='CAMERA':continue
    seen.add(ad.action);actions+=1
    for c in action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves:
        for k in c.keyframe_points:
            for q in (k.co,k.handle_left,k.handle_right):
                q.x=(q.x-125)*(167/64)+193 if '一叶' in o.name else (q.x-1)*2.5+1
        c.update()
assert retimed==839,retimed
print('TIMING',retimed,'drivers',actions,'actions',flush=True)
owners=[o for o in owners if o.animation_data and o.animation_data.drivers]
shots=lenses.build(s,docs)
for o in bpy.data.objects:
    if o.type=='CAMERA'and o not in [m.camera for m in s.timeline_markers]:o.hide_set(True)
def new(n):
    c=bpy.data.collections.new(n);s.collection.children.link(c);return c
more={}
if a.details:
    import finish60
    more=finish60.apply(s,new)
if a.details and not a.before:
    import capillary,leaf60
    more['drips']=capillary.apply(s,new)
    print('DROPLETS',more['drips'],flush=True)
    more['leaf']=leaf60.apply(s,new,a.media.resolve() if a.media else folder)
    print('MAPLE',more['leaf'],flush=True)
    if a.jets:
        import brokenwater
        more['jets']=brokenwater.apply(s,new)
        print('FLOW',more['jets'],flush=True)
        import grotto
        more['rockery']=grotto.apply(s,new,a.media.resolve() if a.media else folder)
        print('ROCKS',more['rockery'],flush=True)
for sh in shots:
    s.frame_set(sh['first'])
    assert s.camera.name==sh['camera'],(sh,s.camera)
for frame in [1,2460,2461,2570,3000]:
    s.frame_set(frame)
    assert not [f for o in owners if o.animation_data for f in o.animation_data.drivers if not f.is_valid]
    active=[q['生肖']for q in s.objects if '飞行时间 s'in q and len(q.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)]
    print('TIME',frame,''.join(active),flush=True)
    if frame!=2461:assert len(active)==(1 if frame<2461 else 12),active
r.use_sequencer=False
s.frame_set(1);s['影片']='雨落海晏堂 · 午正';s['正午帧']=2461;s['片长秒']=50;s['帧率']=60
s['说明']='17 个摄影机切换标记，60 帧每秒。世界单位为米。西楼、时辰喷泉、雨景与三维运镜。'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active;v.shading.type='SOLID';v.region_3d.view_perspective='CAMERA'
        v.region_3d.view_camera_zoom=9.;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
s.cycles.samples=32;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.025;s.cycles.max_bounces=6
r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8'
r.image_settings.compression=12
bpy.context.preferences.filepaths.save_version=0
target=folder/a.film
assert target.resolve()!=source.resolve() and target.parent.resolve()==folder
bpy.ops.wm.save_as_mainfile(filepath=str(target),check_existing=False,compress=True,relative_remap=False)
(docs/'build.json').write_text(json.dumps(dict(blender=bpy.app.version_string,source_sha256=digest(source),name=a.film,sha256=digest(target),time_scale=60/24,retimed_drivers=retimed,actions=actions,frames=3000,wh=[1440,2560],fps=60,shots=len(shots),changes=more),ensure_ascii=False,indent=2),'utf8')
print('DONE',target,flush=True)
