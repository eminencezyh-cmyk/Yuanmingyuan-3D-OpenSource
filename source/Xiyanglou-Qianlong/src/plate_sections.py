"""Plate-specific obstruction study. The survey never changes the assembled site.
Only the visibility of a local object referencing the original mesh is keyed. All other geometry stays linked.
"""
from mathutils import Vector as V
import bpy,math
from collections import defaultdict
def mask(group,ob):
    if ob.type!='MESH' or ob.hide_render or ob.hide_viewport:return None
    side=group[0];n=group[4:7];title=ob.name
    if side=='海':
        if n=='G03':
            if title.startswith('北 · '):return 11
            if title.startswith('南 · '):return 13
        if n in ('G06','G07','G08'):
            x,y,z=ob.matrix_world.translation
            # Only the outside edge of the near grove. Keep the rows and plantings inside the courtyard.
            if -83<x<-28.55 and -27<y<102:return 11
            if 28.55<x<83 and -27<y<102:return 13
    if side=='水':
        if n in ('S01','S05','S06'):return 15
        if n=='G03' and title.startswith('西墙'):return 12
        if n=='G04' and title.startswith('西侧分路'):return 12
        if n=='G12' and title.startswith('分路'):return 12
        if n=='G09' and '湖石'in title:return 12
    return None

def apply(s,roots):
    bpy.context.view_layer.update()
    groups=defaultdict(list)
    changes={}
    for top in roots:
        for group in top.children:
            for o in group.objects:
                n=mask(group.name,o)
                if n:changes[o]=n
    assert {11,12,13,15}==set(changes.values())
    # Make the minimum set of local collection wrappers. There is only one instance of each object.
    for top in roots:
        if not any(o in changes for o in top.all_objects):continue
        local=bpy.data.collections.new(top.name)
        for o in top.objects:local.objects.link(o)
        for group in top.children:
            if not any(o in changes for o in group.objects):
                local.children.link(group);continue
            layer=bpy.data.collections.new(group.name)
            local.children.link(layer)
            for child in group.children:layer.children.link(child)
            for o in group.objects:
                if o not in changes:
                    layer.objects.link(o);continue
                n=changes[o];f=1311+n
                view=o.copy();layer.objects.link(view)
                assert view.data==o.data and view.library is None and view.data.library
                assert not view.hide_render and not view.hide_viewport
                if view.animation_data and view.animation_data.action:
                    view.animation_data.action=view.animation_data.action.copy()
                view['对读隐藏图号']=n
                for prop in ['hide_render','hide_viewport']:
                    for frame,on in ((1321,False),(f,True),(f+1,False)):
                        setattr(view,prop,on)
                        view.keyframe_insert(data_path=prop,frame=frame,group='图版前景显隐')
                groups[str(n)].append((group.name,view.name,view.data.name))
        s.collection.children.unlink(top);s.collection.children.link(local)
    bpy.context.view_layer.update()
    print('FOREGROUND',[(n,len(a))for n,a in groups.items()],flush=True)
    return dict(groups)
