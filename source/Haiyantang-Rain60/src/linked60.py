"""Share finished masonry and make high-valence casts independent of the subdivision cache.
The source is always kept intact. Geometry, slots, object transforms and all material animation stay local.
"""
import bpy,collections,math,numpy as np,time
from domains import field
def apply(s,new,root):
    heads=[];groups=collections.defaultdict(list)
    for ob in s.objects:
        if ob.type!='MESH' or ob.hide_render or ob.data.shape_keys or ob.vertex_groups:continue
        if len(ob.modifiers)!=1:continue
        m=ob.modifiers[0]
        if not m.show_render or not m.show_viewport:continue
        if m.type=='SUBSURF' and '护口缘'in m.name:
            m.show_viewport=False;heads.append(ob)
        if ob.data.users<2 or m.type!='BEVEL':continue
        key=(ob.data,m.name,m.width,m.segments,m.profile,m.limit_method,m.angle_limit,m.affect,m.harden_normals,m.loop_slide,m.use_clamp_overlap)
        if m.vertex_group or ob.animation_data:continue
        groups[key].append(ob)
    assert len(heads)==12
    shared=[obs for obs in groups.values()if len(obs)>1]
    for obs in shared:
        for q in obs[1:]:q.modifiers[0].show_viewport=False
    bpy.context.view_layer.update()
    totals=collections.Counter()
    def freeze(items,dg,reason):
        first=items[0];original=first.data
        result=first.evaluated_get(dg);me=result.data
        expected=field(me.vertices,'co',3,'f')
        high=bpy.data.meshes.new_from_object(result,preserve_all_data_layers=True,depsgraph=dg)
        # Normals, material indices and geometry must survive baking, including the engraved water bores.
        assert len(high.polygons)==len(me.polygons) and len(high.vertices)==len(me.vertices) and len(high.materials)==len(original.materials)
        assert np.allclose(expected,field(high.vertices,'co',3,'f'),atol=1.e-7,rtol=0.)
        assert np.array_equal(field(high.polygons,'material_index'),field(me.polygons,'material_index'))
        assert not me.has_custom_normals or high.has_custom_normals
        high.name=original.name[:40]+' · '+reason
        high['工艺']=reason;high['原始面数']=len(original.polygons)
        totals['source']+=len(original.polygons);totals['result']+=len(high.polygons)
        totals['saved_instances']+=(len(items)-1)*len(high.polygons)
        for ob in items:
            assert ob.data==original and ob.modifiers[0].type in ('SUBSURF','BEVEL')
            ob.modifiers.remove(ob.modifiers[0]);ob.data=high
        if original.users==0:bpy.data.meshes.remove(original)
        return len(high.polygons)
    for obs in shared:freeze(obs,bpy.context.evaluated_depsgraph_get(),'同式构件共用磨边')
    print('LINKED',len(shared),sum(map(len,shared)),totals,flush=True)
    # Limit evaluation to a single sculpture. Dense bevelled incisions create many extraordinary vertices.
    # Freeze at precisely the surface of the approved subdivision, not a decimated substitute.
    for ob in heads:
        ob.modifiers[0].show_viewport=True
        bpy.context.view_layer.update()
        count=freeze([ob],bpy.context.evaluated_depsgraph_get(),'口沿保护细分')
        print('CAST',ob.name,count,flush=True)
    bpy.context.view_layer.update()
    return dict(casts=len(heads),sets=len(shared),linked_objects=sum(map(len,shared)),**totals)
