"""Read-only checks for a saved Yangquelong base or cinema scene.
Optional single argument after -- is a new JSON report path.
"""
from pathlib import Path
import bpy, json, math, sys

def check():
    data=bpy.data
    scene=bpy.context.scene
    r=scene.render
    assert bpy.app.background and data.filepath
    assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
    assert not data.libraries and not list(bpy.utils.blend_paths(absolute=False,packed=False))
    assert len(data.sounds)==len(data.movieclips)==0 and (not scene.sequence_editor or not len(scene.sequence_editor.strips))
    assert all(not t.use_module for t in data.texts)
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base)==(1080,1920,100,60,1.)
    assert (scene.frame_start,scene.frame_end)==(1,3600)
    images=[im for im in data.images if im.source=='FILE']
    assert len(images)==18 and all(im.packed_file and min(im.size)>0 for im in images)
    shots=sorted(scene.timeline_markers,key=lambda o:o.frame)
    arms=[o for o in scene.objects if o.type=='ARMATURE']
    info=dict(blender=bpy.app.version_string,scene='Yangquelong-Cinema' if shots else 'Yangquelong',
              objects=len(scene.objects),meshes=len(data.meshes),vertices=sum(len(me.vertices)for me in data.meshes),
              faces=sum(len(me.polygons)for me in data.meshes),packed=len(images),
              materials=len({mat.name for me in data.meshes for mat in me.materials if mat}),
              cameras=sum(o.type=='CAMERA'for o in scene.objects),shots=len(shots),armatures=len(arms),
              resolution=[r.resolution_x,r.resolution_y],fps=r.fps,frames=scene.frame_end,
              unpacked_files=0,linked_libraries=0,autoexec=False)
    vals=tuple(info[k] for k in ('objects','vertices','faces','materials','cameras','shots','armatures'))
    if shots:
        assert vals==(1571,4791088,3552211,71,34,22,2),vals
        assert r.engine=='CYCLES' and r.use_motion_blur
        assert all(o.animation_data and o.animation_data.action and len(o.pose.bones)==12 for o in arms)
        info['bones_per_armature']=[len(o.pose.bones)for o in arms]
        info['skinned_objects']=sorted(sum(any(m.type=='ARMATURE' and m.object==a for m in o.modifiers) for o in scene.objects)for a in arms)
        assert info['skinned_objects']==[6,10]
        first=1
        for i,marker in enumerate(shots,1):
            camera=marker.camera
            assert camera['镜号']==i and marker.frame==first==camera['起帧']
            last=camera['止帧']
            assert first<last<=3600 and camera.data.dof.use_dof
            positions=[]
            for f in (first,(first+last)//2,last):
                scene.frame_set(f)
                assert scene.camera==camera and camera.data.dof.focus_distance>.1
                assert all(math.isfinite(x)for row in camera.matrix_world for x in row)
                positions.append(camera.matrix_world.translation.copy())
            assert (positions[-1]-positions[0]).length>.035
            first=last+1
        assert first==3601
        info['camera_samples']=3*len(shots)
        for a in arms:
            poses=[]
            for frame in (841,940,1395,1557,1720,2440):
                scene.frame_set(frame)
                poses.append(a.pose.bones['枕骨'].matrix.translation.copy())
            assert max((p-poses[0]).length for p in poses)>.05
        info['motion_samples_per_bird']=len(poses)
    else:
        assert vals==(1541,4673580,3509497,70,12,0,0),vals
        assert scene.camera and scene.camera.name.startswith('01')
        info['camera_samples']=0
    fountains=[k for k in data.shape_keys if k.key_blocks[0].name in ('流线原位','涌流原位')]
    assert len(fountains)==2
    for k in fountains:
        values=[]
        for f in (1,9,16,24,37):
            scene.frame_set(f)
            values.append(k.key_blocks[1].value)
        assert max(values)-min(values)>1.
    info['animated_water_meshes']=len(fountains)
    return info

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    assert len(args)<=1
    report=check()
    if args:
        path=Path(args[0]).resolve()
        if path.suffix.lower()!='.json':raise ValueError('Expected a new JSON report path')
        with path.open('x',encoding='utf8')as f:json.dump(report,f,ensure_ascii=False,indent=2)
    print('VERIFIED',json.dumps(report,ensure_ascii=False),flush=True)
