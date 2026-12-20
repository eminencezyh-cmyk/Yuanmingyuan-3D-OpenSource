"""Contact of liquid with fired ceramic, wet leaves, panes and cast ornament.
Optics changes remain editable on the original physical cameras and on linked materials.
"""
import bpy,csv,json,math,collections
from math import sin,cos,pi,tau
import numpy as np
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from rainlib import Graph,Shape,ma
from capillary import clear_liquid
from finish60 import lamp

def curves(o):
    ad=o.animation_data
    return action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves

def surround(c,receivers,name,pos,target,energy,dims,color=(.852,.934,1.)):
    l=lamp(c,name,pos,target,color,energy,*dims,True,81)
    l.light_linking.receiver_collection=receivers
    l.visible_diffuse=False;l.visible_transmission=True;l.visible_volume_scatter=False
    return l

def contact(s):
    store=bpy.data.objects
    ref=store['雨水沿瓦口聚拢的湿边'];col=next(c for c in ref.users_collection if c.name.startswith('雨 20'))
    wet=bpy.data.collections['檐滴 · 云隙反光接收面'];ref.hide_render=ref.hide_viewport=True
    kit=Shape();dg=bpy.context.evaluated_depsgraph_get();report={}
    moments=[]
    for j in range(37,43):
        tag=f'莲瓦 {j} · '
        foot=store[tag+'聚水与断颈'];R=.001*foot['湿润线直径毫米']/1.076
        tile=store['南翼楼 · 西坡 · 滴水 '+str(j+1)];W=tile.matrix_world.copy()
        t=BVHTree.FromObject(tile,dg)
        y=-.077-.001*sin(2.91*j)
        p,n,_,_=t.ray_cast((0.,y,-.194),(0,0,1),.092)
        assert p and n.z<-.93 and abs((W@p-foot.location).x)<.0001
        origin=W@p+V((0,0,.000081));off=origin-foot.location
        report[str(j)]=[round(x,7)for x in origin]
        foot.location=origin
        for k,delay in [('离瓦',0.),('尾滴',.16)]:
            ball=store[tag+k];T=foot['脱离帧']+delay;P=foot['间隔帧']
            for fc in list(curves(ball)):
                if fc.data_path=='location':
                    shift=off[fc.array_index]
                    for pt in fc.keyframe_points:
                        pt.co.y+=shift;pt.handle_left.y+=shift;pt.handle_right.y+=shift
                    fc.update()
            # Exclude the submicron cue completely while the bead has not detached.
            for prop in ('hide_render','hide_viewport'):
                for dt,hide in [(-.32,True),(-.066,False),(23.813,True),(P-.32,True)]:
                    setattr(ball,prop,hide);ball.keyframe_insert(data_path=prop,frame=T+dt)
                fc=next(f for f in curves(ball) if f.data_path==prop)
                for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
                md=fc.modifiers.new('CYCLES');md.mode_before=md.mode_after='REPEAT'
        # Trace the lower edge in object space. The section lies partly inside the glaze.
        for sign in [-1,1]:
            S=np.array([[.00001,y,-.15135],[.00052,-.0801,-.15103],[.00137,-.0847,-.15014],[.00265,-.0876,-.14849],
                        [.00439,-.08913,-.14534],[.0076,-.09,-.14048],[.01119,-.09,-.13475],[.0161,-.09,-.1283],
                        [.02117,-.090,-.1186],[.0293,-.09,-.10694]],float)
            S[:,0]*=sign
            A=np.r_[0,np.linalg.norm(np.diff(S,axis=0),axis=1).cumsum()];A/=A[-1]
            u=np.linspace(0,1,74)
            P=np.column_stack([np.interp(u,A,v)for v in S.T])
            P[:,0]+=.000514*np.sin(u*14.4+j)*u
            hits=[t.find_nearest(V(v)) for v in P]
            pos=np.array([h[0]for h in hits]);nor=np.array([h[1]for h in hits])
            for _ in range(3):
                pos[1:-1]=(pos[:-2]+pos[1:-1]*2+pos[2:])*.25
                nor[1:-1]=(nor[:-2]+nor[1:-1]*2+nor[2:])*.25
            T=np.gradient(pos,axis=0)
            def unit(a):return a/np.maximum(1e-10,np.linalg.norm(a,axis=1,keepdims=True))
            T=unit(T);U=unit(np.cross(nor,T));N=unit(np.cross(T,U))
            # Surface tension gives a fluid collar at the lowest point. The edges taper into the body.
            r=R*(.086+.294*np.exp(-5*u)+.043*np.sin(18.5*u+j*sign)**2)*(1-u**3.7)+.000041
            v=np.arange(20)[None,:,None]*tau/20
            shape=(U[:,None,:]*np.cos(v)+N[:,None,:]*(.471*np.sin(v)-.068))*r[:,None,None]
            rows=pos[:,None,:]+shape+np.array(W.translation)[None,None,:]
            kit.add(rows,foot.data.materials[0],True,True)
        moments.append(int(foot['脱离帧']))
    # Local coordinates reduce roundoff for the smallest surface patches.
    pix=V(report['41']);kit.v=[tuple(np.asarray(v)-np.asarray(pix))for v in kit.v]
    obj=kit.flush(col,'莲尖 · 紧贴釉层的汇水线',pix);obj.visible_shadow=False;wet.objects.link(obj)
    store['檐下反光 · 近景瓦当'].data.energy=1.56
    surround(col,wet,'檐尖 · 水颈细光',(23.36,1.06,11.09),(23.5395,1.165,11.125),.526,(.127,.025))
    surround(col,wet,'檐尖 · 反射檐外云带',(23.688,1.263,10.988),(23.5395,1.165,11.125),.751,(.143,.058))
    return dict(contact_points=report,detach=moments)

def glass(s):
    w=bpy.data.objects['叶脉上的雨点'];m=w.data.materials[0]
    n=next(n for n in m.node_tree.nodes if n.label=='浸润接触面');n.inputs[0].default_value=.069
    glint=bpy.data.objects['一叶 · 雨云映在露珠上']
    wet=bpy.data.collections.new('叶上雨水 · 亮面');wet.objects.link(w)
    glint.visible_transmission=True;glint.light_linking.receiver_collection=wet;glint.data.energy=24.009
    c=next(c for c in w.users_collection if c.name.startswith('雨 21'))
    surround(c,wet,'一叶 · 露珠小反光',(4.739,-23.278,.432),(4.48,-23.629,.189),4.97,(.317,.082))
    color=ma('一叶 · 晚秋');g=Graph(color.node_tree,-1199,-1289)
    p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED')
    uv=g.node('TexCoord').outputs['Object']
    q=g.noise(uv,68.3,4,.67);low=g.invlerp(q,.343,.648)
    g.set(p.inputs['Coat Weight'],g.plus(.142,g.times(.354,low)))
    g.set(p.inputs['Coat Roughness'],g.plus(.082,g.times(.175,low)))
    g.set(p.inputs['Roughness'],g.times(.862,g.get(p.inputs['Roughness'])))
    drops=[o for o in s.objects if o.name.startswith(('玻璃挂流 · ','玻璃 · 附水与细流'))]
    assert len(drops)==10
    c=drops[0].users_collection[0];wets=bpy.data.collections.new('西窗 · 檐下的斜光接收面')
    fluid=clear_liquid('窗上水珠 · 玻璃外的水膜',.0192)
    for ob in drops:
        assert len(ob.data.materials)==1,ob.name
        ob.data.materials[0]=fluid;wets.objects.link(ob)
    surround(c,wets,'西窗 · 滑水侧光',(-4.793,-1.751,7.64),(-4.28,-.951,7.011),3.6,(.141,.93))
    # Rain haze comes from the outside of the hand-blown pane. Keep individual oblique facets.
    for name in ('正间窗 · 05a','正间窗 · 05b'):
        m=ma(name);g=Graph(m.node_tree,-1313,-4537)
        p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED')
        g.set(p.inputs['Roughness'],g.times(.786,g.get(p.inputs['Roughness'])))
        g.set(p.inputs['Transmission Weight'],.88)
        g.set(p.inputs['Coat Weight'],.244)
    return len(drops)

def glaze():
    for prefix in ('03f','03g'):
        m=ma(prefix);g=Graph(m.node_tree,-2236,-2873)
        p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED');x=p.inputs
        at=g.pos()
        layer=g.noise(g.vec('MULTIPLY',at,(1.3,1.1,.749)),7.4,4.6,.297)
        wet=g.noise(g.vec('MULTIPLY',at,(2.9,1.36,.156)),16.7,4.2,.354)
        streaks=g.invlerp(g.plus(g.times(layer,.519),g.times(wet,.541)),.438,.677)
        # Partial crazing at very short viewing distances, nested inside the fired glaze.
        w=g.node('TexNoise','窑变');g.set(w.inputs['Vector'],at);g.set(w.inputs['Scale'],31.3);g.set(w.inputs['Detail'],2.2)
        position=g.vec('ADD',at,g.vec('MULTIPLY',w.outputs['Color'],(.00632,)*3))
        vor=g.node('TexVoronoi','釉下细开片');vor.feature='DISTANCE_TO_EDGE';vor.voronoi_dimensions='3D'
        g.set(vor.inputs['Vector'],position);g.set(vor.inputs['Scale'],86.731)
        cracks=g.times(g.invlerp(vor.outputs[0],.036,.0041),g.invlerp(layer,.445,.714))
        mineral=(.065,.174,.151,1) if prefix=='03g'else(.38,.167,.026,1)
        base=g.mix(g.get(x['Base Color']),mineral,g.times(.238,streaks))
        g.set(x['Base Color'],g.mix(base,(.21,.291,.239,1.),g.times(.244,cracks),'MULTIPLY','裂隙积色'))
        g.set(x['Coat Weight'],g.plus(.198,g.times(.494,streaks)))
        g.set(x['Coat Roughness'],g.plus(.075,g.times(.19,g.math('SUBTRACT',1.,streaks))))
        pits=g.noise(at,617,3.32,.123)
        g.bump(x['Normal'],pits,.000193,.32,'釉面细小针孔')
        g.bump(x['Normal'],cracks,-.000029,.212,'釉面细纹')
        g.set(x['Coat Normal'],g.get(x['Normal']))

def joints():
    # This cornice consists of rectangular stones originally crossing at a common corner.
    # Give their two returns a mitre across the square and leave a fine joint.
    import bmesh
    o=bpy.data.objects['灰砖散水 · 阶条与层叠挑檐'];me=o.data
    bm=bmesh.new();bm.from_mesh(me);seen=set();bins=collections.defaultdict(list);found=0
    for v in bm.verts:
        if v in seen:continue
        q=[v];vs={v}
        while q:
            for e in q.pop().link_edges:
                for w in e.verts:
                    if w not in vs:vs.add(w);q.append(w)
        seen.update(vs)
        if len(vs)!=8:continue
        a=np.array([w.co for w in vs]);lo=a.min(0);hi=a.max(0);length=hi-lo
        if not np.all((a==lo)|(a==hi)) or max(length[:2])<.6:continue
        mats={f.material_index for w in vs for f in w.link_faces}
        if len(mats)!=1:continue
        bins[lo[2],hi[2],next(iter(mats))].append((vs,lo,hi,length))
    adjusted=set()
    for group in bins.values():
        for va,la,ha,da in group:
            if da[0]<2*da[1]:continue
            for vb,lb,hb,db in group:
                if db[1]<2*db[0] or abs(da[1]-db[0])>.00009:continue
                for sx in [1,-1]:
                    for sy in [1,-1]:
                        x=(la if sx==1 else ha)[0];y=(la if sy==1 else ha)[1]
                        if abs(x-(lb if sx==1 else hb)[0])>.00006 or abs(y-(lb if sy==1 else hb)[1])>.00006:continue
                        A=[w for w in va if abs(w.co.x-x)<.000003];B=[w for w in vb if abs(w.co.y-y)<.000003]
                        if len(A)!=4 or len(B)!=4 or any(w in adjusted for w in A+B):continue
                        for w in A:w.co.x+=sx*(abs(w.co.y-y)+.00065)
                        for w in B:w.co.y+=sy*(abs(w.co.x-x)+.00065)
                        adjusted.update(A+B);found+=1
    assert found>=4,found
    bm.normal_update();bm.to_mesh(me);bm.free();me.update()
    return found

def apply(s,new,root):
    loc=contact(s)
    panes=glass(s)
    glaze()
    n=joints()
    bpy.data.objects['石蚌 · 庭前反光'].data.energy=18.47
    return dict(**loc,window_objects=panes,mitres=n,glaze=['03f','03g'])

def publish(s,src,dest):
    shots=json.loads((src/'shots.json').read_text('utf8'))
    with (src/'lens.csv').open('r',encoding='utf8',newline='') as fp:
        reader=csv.reader(fp);header=next(reader);rows=list(reader)
    def smooth(x):
        t=min(1,max(0,x));return t*t*(3-2*t)
    for index,fstop in ((1,5.26),(2,8.8),(5,3.676)):
        sh=shots[index-1];sh['fstop']=fstop
        camera=bpy.data.objects[sh['camera']].data;camera.dof.aperture_fstop=fstop
        fc=next(x for x in curves(camera)if x.data_path=='dof.focus_distance')
        for point in fc.keyframe_points:
            f=round(point.co.x);k=min(max(f,sh['first']),sh['last'])
            row=rows[k-1];a=list(map(float,row));eye=np.array(a[2:5]);front=np.array(a[5:8])-eye;front/=np.linalg.norm(front)
            if index==1:
                q=np.array(bpy.data.objects['莲瓦 41 · 聚水与断颈'].location)-np.array((0,0,.0115))
                d=float((q-eye)@front)-.029*(1-smooth((k-1)/38))+.0034*math.sin((k-19)*.071)
            elif index==2:
                v=(k-193)/167
                q=np.array((4.602-.241*v+.0071*sin(4.7*v),-23.708+.132*v+.00917*cos(6.61*v)+.025,.1914))
                d=float((q-eye)@front)
            else:
                u=smooth((k-757)/92.)
                d=(1-u)*a[10]+u*((-.9547-eye[1])/front[1]-.0026)
            point.co.y=d
            if k==f:row[9]=str(round(float(camera.dof.aperture_fstop),7));row[10]=str(round(d,7))
        fc.update()
    (dest/'shots.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),'utf8')
    with (dest/'lens.csv').open('w',encoding='utf8',newline='') as fp:
        w=csv.writer(fp);w.writerow(header);w.writerows(rows)
