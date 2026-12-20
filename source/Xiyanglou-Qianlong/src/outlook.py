"""Finish the exterior of the stitched site with linked instances of its existing tree assets."""
import bpy, math, random
from mathutils import Vector as V
def refine(C3,audit):
    stage=bpy.data.objects['台地 · 锡海内井留空']
    lawn=next(m for m in bpy.data.objects['庭院 · 远地接山野'].data.materials if m and m.name.startswith('11d'))
    me=stage.data;assert me.users==1 and lawn.name not in me.materials
    me.materials.append(lawn)
    # Keep the courtyard gravel and the soil inside the wells. Turn only outboard banks into grass.
    tops=0
    for poly in me.polygons:
        points=[stage.matrix_world@me.vertices[i].co for i in poly.vertices]
        if min(x.x for x in points)>28.399 or max(x.x for x in points)<-28.399 or max(x.y for x in points)<-59.71:
            poly.material_index=len(me.materials)-1
            if poly.normal.z>.5:tops+=1
    assert tops>=6
    me.update()
    c=bpy.data.collections.new('合 · 园外草坡与远林');C3.children.link(c)
    palette=sorted([o for o in next(c for c in bpy.data.collections if c.name.startswith('海 · G08')).objects if o.type=='MESH'and o.name.startswith('林 ') and o.parent is None and len(o.modifiers)==0 and 8.3<o.dimensions.z<25.],key=lambda x:x.name)
    assert len(palette)>125
    r=random.Random(1737216);placed=[]
    def tree(x,y,h):
        if min((math.hypot(x-a,y-b)for a,b,_ in placed),default=99.)<max(3.6,h*.224):return
        if -92.<x<46. and y>-56.:return
        el=r.choice(palette)
        o=bpy.data.objects.new('合 · 远林 %03d'%(len(placed)+1),el.data);c.objects.link(o)
        o.location=(x,y,-.103)
        o.rotation_euler=(0,0,r.uniform(-math.pi,math.pi))
        k=h/float(el.dimensions.z)
        o.scale=(k*el.scale.x*r.uniform(.89,1.1),k*el.scale.y*r.uniform(.91,1.12),k*el.scale.z)
        placed.append((x,y,h))
    # The far meadow is seen beyond the canal, from above the road on the opposite side of the court.
    for xc,yc,rad,count in [
            (-161,-25,24,15),(-171,18,34,30),(-163,69,27,20),(-191,84,16,10),(-215,13,29,18),
            (-241,32,33,19),(-230,97,29,24),(-273,12,17,10),(-288,82,39,21),(-207,134,20,15),
            (-306,3,22,12),(-329,54,24,16),(-138,40,15,12),(-154,116,29,12)]:
        for j in range(count):
            a=r.uniform(0,math.tau);b=rad*r.random()**.61
            tree(xc+math.cos(a)*b,yc+math.sin(a)*b,r.uniform(11.,27.8))
    # Keep the existing western approach open.
    for sg in (-1,1):
        for j in range(15):
            tree(sg*r.uniform(12.8,44.3),r.uniform(-84.,-64.2),r.uniform(8.7,15.3))
    def change(name,lens,p,q):
        o=bpy.data.objects[name];o.data.lens=lens
        o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
        return {'name':name,'lens':lens,'eye':p,'target':q}
    audit['outlook']={'grass_faces':tops,'instances':len(placed),'cameras':[
        change('总 · 两院鸟瞰',37.8,(189,-49,161),(-1.85,71.73,4.32)),
        change('总 · 西阶东望',24.9,(-10.1,79.12,9.14),(-5.13,129.45,5.86)),
        change('总 · 西塔回望海晏堂',30.11,(-12.6,110.28,13.91),(1.1,73.35,4.96))]}
    bpy.context.view_layer.update()
    print('OUTLOOK',len(placed),'linked trees',tops,'outer surfaces',flush=True)
