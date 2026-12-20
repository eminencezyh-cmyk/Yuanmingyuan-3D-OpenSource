"""Save a new revision of the feature stage. Run locally, in background mode, one or more ordered repair passes."""
from pathlib import Path
import bpy,sys,hashlib,json,importlib,shutil,os,argparse,time
assert bpy.app.background and not bpy.context.preferences.filepaths.use_scripts_auto_execute
sys.path.insert(0,str(Path(__file__).parent.resolve()))
p=argparse.ArgumentParser();p.add_argument('--dest',type=Path,required=True);p.add_argument('--media',type=Path,required=True)
p.add_argument('--resample-drops', action='store_true')
p.add_argument('--stages',required=True,nargs='+');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def digest(f):
    with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
src=Path(bpy.data.filepath);parent=src.parent;target=a.dest.resolve()/'Rain60.blend'
assert src!=target and src.name==target.name
meta=json.loads((parent/'docs/build.json').read_text('utf8'))
assert digest(src)==meta['sha256']
s=bpy.context.scene;r=s.render;assert r.fps==60 and s.frame_end==3000 and not bpy.data.libraries
print('INPUT',s.name,r.engine,s.frame_current,s.camera.name,len(s.objects),s.unit_settings.system,r.resolution_x,r.resolution_y,flush=True)
doc=target.parent/'docs';doc.mkdir(exist_ok=True,parents=True)
def new(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
history=meta.setdefault('passes',[]);s.frame_set(1)
ORDER = ['roof60', 'edgecraft', 'linked60', 'shellflow', 'pressure', 'garland60', 'optics60', 'castfinish', 'channel60', 'leonin', 'mineral60', 'eddies60', 'mane60', 'wetcast', 'whitewater60', 'grasp60', 'fruit60', 'spring60']
assert [rec['module'] for rec in history]+a.stages == ORDER[:len(history)+len(a.stages)], 'Use the documented stage order.'
for mod in a.stages:
    assert mod.isidentifier() and mod not in meta['changes']
    st=time.perf_counter();m=importlib.import_module(mod)
    if mod == 'wetcast':
        m.USE_REFERENCE_BEADS = not a.resample_drops
        meta['bead_mode'] = 'resampled' if a.resample_drops else 'reference'
    report=m.apply(s,new,a.media.resolve())
    print('PASS',mod,report,round(time.perf_counter()-st,3),flush=True)
    meta['changes'][mod]=report
    history.append({'module':mod,'input':meta['sha256'],'script_sha256':digest(Path(m.__file__))})
    json.dumps(report,ensure_ascii=False)
    s.frame_set(1);bpy.context.view_layer.update()
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
assert not bpy.data.sounds
assert not bpy.data.libraries and len(s.timeline_markers)==17
objects=[o for o in s.objects if '飞行时间 s'in o]
for f in (1,193,2460,2461,2572,3000,1):
    s.frame_set(f)
    assert s.camera==max((m for m in s.timeline_markers if m.frame<=f),key=lambda x:x.frame).camera
    active=[o['生肖'] for o in objects if len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)]
    if f!=2461:assert len(active)==(12 if f>2461 else 1)
    print('CLOCK',f,''.join(active),flush=True)
for file in ['shots.json','lens.csv']:shutil.copyfile(parent/'docs'/file,doc/file)
for mod in a.stages:
    publish=getattr(importlib.import_module(mod),'publish',None)
    if publish:publish(s,parent/'docs',doc)
s.frame_set(1)
r.filepath='//frames/H_';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),check_existing=False,compress=True,relative_remap=False)
meta.update(sha256=digest(target),objects=len(s.objects))
(doc/'build.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
print('NEW',str(target),target.stat().st_size,meta['sha256'],flush=True)
