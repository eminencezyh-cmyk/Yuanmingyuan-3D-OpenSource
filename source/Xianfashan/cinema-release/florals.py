"""A ceramic vessel with a turned hollow lip, anchored handles and a centred bronze stem."""
from math import *
import numpy as np, bpy
import craft as C
from craft import Batch
from carver import cord,flower
import east
import layout as L

def open_neck(b,x,y,z,u,*extra):
    # Match the registered ornament radii but form a return and an internal bore.
    profile=[(.0,.139),(.0,.154),(.005,.159),(.025,.16),(.031,.16),(.045,.134),(.065,.115),(.093,.134),
             (.118,.107),(.159,.077),(.204,.076),(.244,.113),(.282,.143),(.371,.179),(.441,.185),(.514,.176),
             (.576,.142),(.614,.105),(.635,.101),(.651,.103),(.674,.116),(.689,.127),(.705,.137),(.719,.136),
             (.728,.13),(.732,.121),(.731,.112),(.724,.106),(.699,.103),(.675,.091),(.652,.081),(.617,.082),
             (.584,.106),(.551,.122),(.54,.119),(.537,.112),(.536,.057)]
    # Rings traverse the body and turn down inside the neck, ending with a recessed flat bottom.
    b.turn(x,y,[(z+u*h,u*r)for h,r in profile],'aqua',84)
    b.turn(x,y,[(z+.535*u,.077*u),(z+.565*u,.096*u),(z+.583*u,.099*u)],'ink',48)
    for p,r,w,k in [(.032,.157,.011,'honey'),(.104,.126,.007,'honey'),(.225,.101,.012,'honey'),
                    (.625,.105,.008,'gold'),(.664,.11,.004,'ivory'),(.707,.135,.009,'honey'),(.73,.122,.003,'gold')]:
        b.ring(x,y,z+u*p,r*u,w*u,k,78,14)
    for d in (-1,1):
        def q(i,j,m=0.):return x+d*i*u,y+m*u,z+j*u
        pts=[q(.068,.175),q(.282,.215,-.023),q(.359,.638,-.014),q(.131,.566)]
        cord(b,pts,.0297*u,'honey',35,.0192*u,24)
        # A narrow second strip adorns the front of the handle.
        pp=C.curve(pts,42)
        b.pipe([(a,bb-u*(.0294-.0106*j/42),h) for j,(a,bb,h)in enumerate(pp)],.00353*u,'gold',9)
        for x1,h1,r1 in [(.143,.568,.028),(.079,.189,.033)]:
            b.bead(*q(x1,h1),r1*u,'honey',ry=.042*u,rz=.028*u,n=23,m=14)
            b.bead(*q(x1,h1,-.036),r1*.541*u,'gold',ry=.013*u,n=17,m=10)
        # Slender paired fronds coming out of the neck instead of a solid wedge.
        cord(b,[q(.034,.62,.056),q(.068,.774,.079),q(.101,.838,.066),q(.148,.872,.047)],.019*u,'jade',17,.004*u,11)
        for k in range(3):
            px,py,pz=q(.052+k*.025,.753+k*.038,.066)
            C0=len(b.v)
            from carver import leaf
            leaf(b,px,py,pz,(.134-.017*k)*u,(.027-.002*k)*u,atan2(.126,(.035+.032*k)*d),'jade',bend=.34*d,roll=.11,lobes=2)

def rebuild():
    # The east and west surfaces share the same mesh, with a half-turn in the original plan.
    start=east.bouquet;put=east.put;changed=[]
    def receive(b,s,group,name,bevel=0,both=True,shift=0.):
        if not name.startswith('瓶座'):return
        ob=b.flush('在制 · '+name,group)
        old=bpy.data.objects[name+' · 西面'].data
        oldname=old.name
        for face in ('西面','东面'):
            keep=bpy.data.objects[name+' · '+face]
            keep.data=ob.data
            for m in keep.modifiers:
                if m.type=='BEVEL':m.width=.0021;m.segments=3
        data=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        if old.users==0:bpy.data.meshes.remove(old)
        data.name=oldname+' · 回口瓶'
        changed.append(data.name)
    try:
        east.bouquet=open_neck
        east.put=receive
        east.flowering()
    finally:
        east.bouquet=start;east.put=put
    a=set()
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.name.startswith(('缠绕花树','贴胎描金 · 叶脉'))or o.data.name in a:continue
        m=o.data;a.add(m.name)
        v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel())
        for sgn in (1,-1):
            for ix,xx in enumerate((2.911,4.911,9.053)):
                x=xx*sgn;u=1.189*(1.037 if ix!=2 else .913)
                t=(v[:,2]-1.272)/u
                keep=(np.abs(v[:,0]-x)<.429)&(t<1.072)
                w=np.clip((t[keep]-.731)/.341,0.,1.)
                s=.505+.495*w*w*(3.-2.*w)
                v[keep,0]=x+(v[keep,0]-x)*s
                v[keep,1]=-.466+(v[keep,1]+.466)*s
                # The stem's internal end is below the glazing, including at the two smaller side vases.
                if ix==2:v[keep,2]-=.109*(1.-w)**2
        m.vertices.foreach_set('co',v.ravel());m.update()
    print('NEW NECKS',len(changed),'centred',len(a),flush=True)
    return len(a)
