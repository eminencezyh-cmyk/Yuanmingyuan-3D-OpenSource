"""Real-scale hanging water on the six glazed tile tips.
Native shape keys for growth, elongation, neck thinning and rebound. After separation,
each free drop is keyed at real gravity. No time-dependent Python in the saved scene.
"""
import bpy,numpy as np,math,random
from mathutils import Vector as V
from math import pi,sin,cos,tau,exp,sqrt
from rainlib import Graph,Shape,ma,basic
from lenses import linear
from bpy_extras.anim_utils import action_get_channelbag_for_slot
S=60.
def clear_liquid(name,rough=.009):
    m=basic(name,(.991,.998,1.),rough,0,0,1.,1.333)
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');g=Graph(m.node_tree,180,-247)
    out=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
    rp=g.node('LightPath');tr=g.node('BsdfTransparent')
    mx=g.node('MixShader');g.set(mx.inputs[0],rp.outputs['Is Shadow Ray']);g.set(mx.inputs[1],p.outputs[0]);g.set(mx.inputs[2],tr.outputs[0]);g.set(out.inputs[0],mx.outputs[0])
    return m
def periodic(o):
    linear(o)
    ad=o.animation_data
    bag=action_get_channelbag_for_slot(ad.action,ad.action_slot)
    for fc in bag.fcurves:
        mod=fc.modifiers.new('CYCLES');mod.mode_before='REPEAT';mod.mode_after='REPEAT'
def outline(cp):
    # Smoothly interpolate a meridian. Preserve monotonicity of the tiny waist and spherical cap.
    a=np.array(cp,float);d=np.diff(a,axis=0)
    tangent=np.zeros(a.shape,float);tangent[0]=d[0];tangent[-1]=d[-1]
    tangent[1:-1]=np.where(d[:-1]*d[1:]>0.,2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-8),0.)
    t=np.linspace(0,len(cp)-1,65,endpoint=True)
    j=np.clip(t.astype(int),0,len(cp)-2);f=(t-j)[:,None];g=1.-f
    return (g*g*(1+2*f)*a[j]+f*f*(1+2*g)*a[j+1]+g*g*f*tangent[j]-f*f*g*tangent[j+1])
def rings(cp,R,tilt,steps=48):
    arc=outline(cp)
    points=np.zeros((len(arc),steps,3),'f')
    a=np.arange(steps)[None,:]*tau/steps;z,r=arc[:,0:1],arc[:,1:2]
    rad=r*(1.+.012*np.sin(3*a+z)*np.exp(-((z-.46)/.82)**2)+.048*np.cos(2*a-.548)*np.exp(-(z/.57)**2))
    points[:,:,0]=rad*np.cos(a)+tilt*z*(1-np.exp(-np.maximum(0,z)*1.3))
    points[:,:,1]=rad*np.sin(a)+.0493*(1-np.exp(-np.maximum(0,z)*1.9))
    points[:,:,2]=-z+.094*rad*np.sin(a-.672)*np.exp(-(z/.667)**2)
    return R*points
def form(col,name,rows,mat,origin):
    kit=Shape();kit.add(rows,mat,True,True,True)
    ob=kit.flush(col,name);ob.location=origin;ob.visible_shadow=False
    ob.cycles.use_deform_motion=False
    return ob
# Coordinates in scale radii, measured downward from the underside of the tile.
stages=[
 [(-.218,.074),(-.091,.331),(.00,.403),(.106,.346),(.169,.249),(.209,.122),(.227,.014)],
 [(-.218,.075),(-.086,.387),(.01,.449),(.119,.286),(.22,.159),(.341,.089),(.536,.013)],
 [(-.218,.074),(-.091,.402),(.00,.497),(.132,.467),(.252,.386),(.349,.184),(.389,.013)],
 [(-.231,.091),(-.10,.534),(.01,.638),(.217,.618),(.415,.521),(.581,.318),(.672,.013)],
 [(-.247,.117),(-.113,.572),(.02,.686),(.22,.719),(.431,.758),(.638,.733),(.862,.631),(1.034,.444),(1.137,.235),(1.171,.013)],
 [(-.254,.139),(-.103,.589),(.013,.681),(.216,.659),(.46,.745),(.739,.83),(.942,.856),(1.227,.803),(1.489,.621),(1.695,.36),(1.765,.011)],
 [(-.259,.121),(-.072,.595),(.013,.65),(.199,.571),(.35,.554),(.639,.66),(.978,.802),(1.358,.865),(1.625,.82),(1.92,.67),(2.11,.446),(2.201,.272),(2.245,.012)],
 [(-.261,.113),(-.067,.548),(.007,.595),(.144,.479),(.371,.377),(.518,.378),(.685,.434),(.964,.605),(1.324,.763),(1.648,.82),(1.999,.74),(2.281,.548),(2.439,.306),(2.501,.01)],
 [(-.26,.112),(-.063,.524),(.016,.563),(.19,.369),(.447,.209),(.582,.163),(.769,.173),(.935,.248),(1.139,.42),(1.362,.627),(1.664,.781),(1.941,.825),(2.194,.773),(2.47,.624),(2.684,.349),(2.767,.01)],
 [(-.26,.117),(-.072,.503),(.018,.536),(.122,.391),(.266,.257),(.443,.174),(.726,.066),(.87,.018),(1.029,.047),(1.235,.155),(1.404,.371),(1.642,.607),(1.93,.792),(2.221,.806),(2.527,.723),(2.802,.525),(2.932,.314),(2.99,.013)]
]
def hang(col,idx,R,T,period,m):
    x=-10.537/2+(idx+1)*(10.537/44)
    p=V((18.75+x,1.181,11.147+.253*(abs(x)/(10.537/2))**6-.149))
    label=f'莲瓦 {idx} · ';angle=.0227+.0035*sin(idx*3.51)
    ob=form(col,label+'聚水与断颈',rings(stages[0],R,angle),m,p)
    ob['脱离帧']=T;ob['间隔帧']=period;ob['湿润线直径毫米']=round(1.076*R*1000,3)
    ob.cycles.use_motion_blur=False
    ob.shape_key_add(name='水迹')
    keys=[]
    for i,prof in enumerate(stages[1:]):
        k=ob.shape_key_add(name=['断后回弹','湿润铺展','聚珠','积蓄','下垂','拉长','缩颈','液丝','末端断开'][i])
        k.data.foreach_set('co',rings(prof,R,angle).reshape(-1));keys.append(k)
    timings=[(0,1),(.77,0),(1.64,2),(3.351,0),(5.26,2),(.247*period,3),(.558*period,4),(.833*period,5),(period-4.45,6),(period-2.16,7),(period-.919,8),(period-.08,9),(period,1)]
    for dt,n in timings:
        for j,k in enumerate(keys,1):
            k.value=1 if n==j else 0;k.keyframe_insert(data_path='value',frame=T+dt)
    periodic(ob.data.shape_keys)
    for name,rat,delay,t0,v0,vy,light in [('离瓦',.805,0.,2.144,.135,-.013,1.),('尾滴',.173,.16,.796,.079,.033,.423)]:
        q=Shape();q.sphere((0,0,0),(1,1,1),m,48 if rat>.2 else 24,24 if rat>.2 else 13)
        drop=q.flush(col,label+name);drop.visible_shadow=False
        drop['重力加速度']=9.80665
        drop.cycles.use_motion_blur=False
        frames=[-.09,0,.333,.775,1.14,1.55,1.931,2.44,2.951,3.58,4.1,5,6,7,8,9,10,11,12,14,16,19,23,24,25,period-2,period-.09]
        for dt in frames:
            sec=max(0,min(25,dt))/S
            xshift=angle*R*2.12+.045*sec*sec+sec*.0089
            offset=V((xshift,.05*R+vy*sec,-t0*R-v0*sec-4.903325*sec*sec))
            d=R*rat if 0<=dt<24 else .0000008
            # The elongation includes the distance travelled during the effective shutter.
            axial=1.+.277*cos(sec*109.)*exp(-sec*22.)
            swept=min(4.7,((v0+9.80665*sec)*.00341)/(R*rat))
            drop.location=p+offset;drop.scale=(d/sqrt(axial),d/sqrt(axial),d*(axial+swept*.563))
            for att in ['location','scale']:drop.keyframe_insert(data_path=att,frame=T+delay+dt)
        periodic(drop)
    return tuple(round(x,7)for x in p)

def apply(s,new):
    from finish60 import lamp
    col=new('雨 20　檐尖 · 毛细聚水与离瓦')
    m=clear_liquid('檐水 · 透射与全反射')
    for old in list(s.objects):
        if old.name.startswith('瓦 ')and ('结露'in old.name or '离檐'in old.name):old.hide_render=True;old.hide_viewport=True
    anchors={}
    for j,R,t,period in [(37,.0046,26,77),(38,.0042,31,70),(39,.00533,16,107),(40,.00564,36,92),(41,.00715,54,80),(42,.00518,84,100)]:
        anchors[j]=hang(col,j,R,t,period,m)
    # The contact at the tile is wider than the free droplet. A wet trail falls down the two bead mouldings.
    kit=Shape()
    for idx,p in anchors.items():
        origin=V(p)
        for sign in (-1,1):
            kit.cord([origin+V((sign*u,y,z))for u,y,z in [(0,0,-.0002),(.0015,-.009,.0023),(.0038,-.021,.008),(.009,-.029,.016),(.018,-.033,.0222),(.031,-.033,.0432)]],
                 [.00395,.00314,.00286,.00195,.001243,.00021],m,10)
    kit.flush(col,'雨水沿瓦口聚拢的湿边').visible_shadow=False
    lamp(col,'檐尖 · 云隙长高光',(23.924,.839,11.514),(23.527,1.174,11.131),(.693,.948,1.),1.94,.062,.429)
    lamp(col,'檐尖 · 天际细白边',(23.322,.936,11.006),(23.541,1.175,11.156),(.736,.868,.946),.317,.23,.026)
    # A strip of bright sky wraps only the specular surface of the pendant.
    for k,P,energy,wd,ht in [('高窗',(23.334,1.102,11.314),1.934,.147,.492),('天隙',(23.711,.96,11.277),3.5,.143,.061)]:
        a=lamp(col,'檐尖 · '+k,P,(23.539,1.181,11.13),(.835,.952,1.),energy,wd,ht)
        a.visible_diffuse=False;a.visible_volume_scatter=False
    return anchors
