"""One red copper material family. All scales are in object-space metres."""
import math,bpy
from mathutils import Vector as V
from math import pi,tau,sin,cos
def rgb(s):
    s=s.lstrip('#')
    return tuple(((int(s[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def linkable(q):return isinstance(q,bpy.types.NodeSocket)
class Net:
    def __init__(self,name,col,r=.4,met=.9):
        self.m=m=bpy.data.materials.new(name)
        m.use_nodes=True;m.diffuse_color=rgb(col);m.metallic=met;m.roughness=r
        self.t=m.node_tree;self.t.nodes.clear()
        self.out=self.nd('OutputMaterial',1320,280,'输出')
        self.p=p=self.nd('BsdfPrincipled',452,355,'本色')
        p.inputs['Base Color'].default_value=rgb(col);p.inputs['Metallic'].default_value=met
        p.inputs['Roughness'].default_value=r
    def nd(self,kind,x,y,label=''):
        n=self.t.nodes.new('ShaderNode'+kind);n.location=(x,y)
        if label:n.label=label
        return n
    def conn(self,v,p):
        if linkable(v):self.t.links.new(v,p)
        else:p.default_value=v
    def fn(self,op,a,b,x,y,v=None,label=''):
        n=self.nd('Math',x,y,label);n.operation=op
        self.conn(a,n.inputs[0]);self.conn(b,n.inputs[1])
        if v is not None:self.conn(v,n.inputs[2])
        return n.outputs[0]
    def mapped(self,x,a,b,c,d,u,v,label=''):
        n=self.nd('MapRange',u,v,label);n.clamp=True
        for i,val in enumerate((x,a,b,c,d)):self.conn(val,n.inputs[i])
        return n.outputs['Result']
    def vm(self,a,b,u,v,op='MULTIPLY'):
        n=self.nd('VectorMath',u,v);n.operation=op;self.conn(a,n.inputs[0]);self.conn(b,n.inputs[1]);return n.outputs[0]
    def noise(self,co,scale,detail,rgh,dis,u,v,label=''):
        n=self.nd('TexNoise',u,v,label)
        for k,z in [('Vector',co),('Scale',scale),('Detail',detail),('Roughness',rgh),('Distortion',dis)]:self.conn(z,n.inputs[k])
        return n.outputs['Fac']
    def mix(self,a,b,k,u,v,label=''):
        n=self.nd('MixRGB',u,v,label)
        for i,z in enumerate([k,a,b]):self.conn(z,n.inputs[i])
        return n.outputs[0]
    def colors(self,a,points,u,v,label=''):
        n=self.nd('ValToRGB',u,v,label)
        ramp=n.color_ramp;ramp.interpolation='EASE';ramp.elements.remove(ramp.elements[1])
        for i,(pos,color) in enumerate(points):
            el=ramp.elements.new(pos)if i else ramp.elements[0];el.position=pos;el.color=rgb(color)
        self.conn(a,n.inputs[0]);return n.outputs['Color']
    def done(self):
        self.conn(self.p.outputs[0],self.out.inputs['Surface']);return self.m
palette=[
    ('朱铜 · 头面','341911','804827','C4814E',.335,.963),
    ('褐铜 · 鳞鬣','2B1511','64402A','A36437',.366,.936),
    ('抛磨 · 眼珠与刃脊','4F2618','A96732','D6995E',.225,.981),
    ('乌铜 · 眼睑','190F0D','3D2517','673C21',.318,.971),
    ('阴刻 · 发纹','180F0A','2D1E15','583421',.438,.806),
    ('内腔 · 管口','0C0D0E','0E1213','201B16',.57,.292),
    ('乌铜 · 暗槽','190F0E','3A281A','52452F',.225,.8)]
def finish(k,turn):
    name,c1,c2,c3,roughness,metal=palette[k]
    g=Net('辰龙 · '+name,c2,roughness,metal);p=g.p
    coord=g.nd('TexCoord',-2300,-12,'随转台锁定的铸件坐标');coord.object=turn;xyz=coord.outputs['Object']
    cast=g.noise(xyz,9.8,4.3,.63,.32,-1880,280,'锻打底色')
    pits=g.noise(xyz,279.,3.1,.62,.147,-1880,-32,'铸造细孔')
    cloud=g.noise(xyz,36.4,4.69,.615,.22,-1880,-348,'氧化层边缘')
    tone=g.fn('MULTIPLY_ADD',cast,.688,-1500,377,g.fn('MULTIPLY',cloud,.312,-1720,552))
    # Controlled verdigris in the valleys. Avoid applying it to every surface at once.
    shade=g.colors(tone,[(.239,c1),(.525,c2),(.744,c3)],-944,576,'高点磨亮，洼处偏红')
    cv=g.nd('NewGeometry',-1880,-725,'铸件曲率').outputs['Pointiness']
    weight=g.fn('MULTIPLY_ADD',cv,-.63,-1360,-476,.318)
    patina=g.fn('ADD',tone,weight,-1175,-309)
    patina=g.fn('MULTIPLY_ADD',pits,.18,-1015,-289,patina)
    patina=g.mapped(patina,.663,.762,0.,.666 if k in (0,1)else .078,-782,-263,'青绿氧化限幅')
    ox=g.colors(cloud,[(.29,'233931'),(.762,'4A8573')],-691,-619,'浅氧化')
    body=g.mix(shade,ox,patina,-312,327,'阴刻与绿锈')
    g.conn(body,p.inputs['Base Color'])
    g.conn(g.fn('MULTIPLY_ADD',patina,-.753,-128,17,metal),p.inputs['Metallic'])
    gloss=g.mapped(pits,.216,.71,roughness-.087,roughness+.061,-465,41)
    g.conn(g.fn('MULTIPLY_ADD',patina,.283,114,75,gloss),p.inputs['Roughness'])
    scratch=g.noise(g.vm(xyz,(54.,80.,894.),-1490,-957),1.782,2.4,.51,.149,-1190,-956,'细磨痕')
    scratches=g.mapped(scratch,.69,.759,.0,.45,-899,-997)
    grain=g.fn('MULTIPLY_ADD',scratches,.255,-380,-847,pits)
    n=g.nd('Bump',93,-460,'砂眼与细磨痕')
    g.conn(grain,n.inputs['Height'])
    g.conn(.327 if k!=2 else .149,n.inputs['Strength']);g.conn(.001121,n.inputs['Distance'])
    g.conn(n.outputs[0],p.inputs['Normal'])
    g.conn(.134 if k!=2 else .327,p.inputs['Coat Weight']);g.conn(.234 if k!=2 else .125,p.inputs['Coat Roughness'])
    # Animated material pass follows a direction down from the antlers towards the chin.
    sep=g.nd('SeparateXYZ',-1892,1136);g.conn(xyz,sep.inputs[0])
    height=g.fn('MULTIPLY_ADD',sep.outputs['X'],.317,-1541,1146,sep.outputs['Z'])
    height=g.fn('MULTIPLY_ADD',cast,.111,-1311,1150,height)
    sweep=g.nd('Value',-1286,1334,'铜色分区推进')
    for frame,q in [(260,1.65),(263,1.526),(304,.70),(309,.504)]:
        sweep.outputs[0].default_value=q;sweep.outputs[0].keyframe_insert('default_value',frame=frame)
    portion=g.mapped(g.fn('SUBTRACT',height,sweep.outputs[0],-1015,1120),-.022,.027,0.,1.,-771,1120,'由泥稿到红铜')
    clay=g.nd('BsdfPrincipled',440,1298,'灰模打光')
    c=['AAAEB0','A2A8AD','95A1A6','555E61','616569','2C3337','3B4343'][k]
    g.conn(rgb(c),clay.inputs['Base Color']);g.conn(.72,clay.inputs['Roughness'])
    mixed=g.nd('MixShader',1046,696,'试色')
    g.conn(portion,mixed.inputs[0]);g.conn(clay.outputs[0],mixed.inputs[1]);g.conn(p.outputs[0],mixed.inputs[2])
    g.conn(mixed.outputs[0],g.out.inputs[0])
    return g.m
def surface(name,c,r,t,grain=0.):
    g=Net(name,c,r,t)
    if grain:
        xyz=g.nd('TexCoord',-700,46).outputs['Object']
        speck=g.noise(xyz,167.,2.8,.546,.082,-464,17)
        n=g.nd('Bump',144,-126);g.conn(speck,n.inputs['Height']);g.conn(.274,n.inputs['Strength'])
        g.conn(grain,n.inputs['Distance']);g.conn(n.outputs[0],g.p.inputs['Normal'])
        g.conn(g.mapped(speck,.29,.743,r-.036,r+.046,-246,-426),g.p.inputs['Roughness'])
    return g.done()
def shell():
    g=Net('底面 · 灰蓝展台','1D3043',.81,.01)
    pos=g.nd('NewGeometry',-788,130).outputs['Position']
    sep=g.nd('SeparateXYZ',-529,110);g.conn(pos,sep.inputs[0])
    falloff=g.mapped(sep.outputs['Y'],.313,3.487,0.,1.,-341,231,'棚景曲面')
    falloff.node.interpolation_type='SMOOTHSTEP'
    dark=g.nd('Emission',156,731,'远处暗面');g.conn(rgb('091725'),dark.inputs[0]);g.conn(1.08,dark.inputs[1])
    m=g.nd('MixShader',985,368,'展室地面')
    g.conn(falloff,m.inputs[0]);g.conn(g.p.outputs[0],m.inputs[1]);g.conn(dark.outputs[0],m.inputs[2]);g.conn(m.outputs[0],g.out.inputs[0])
    return g.m
def setup_lights(scene,collection):
    w=bpy.data.worlds.new('展室 · 靛灰反射')
    w.use_nodes=True;sky=w.node_tree.nodes.get('Background')
    sky.inputs['Color'].default_value=(.143,.208,.243,1)
    for f,value in [(1,.772),(256,.772),(308,.129),(540,.129)]:
        sky.inputs['Strength'].default_value=value;sky.inputs['Strength'].keyframe_insert('default_value',frame=f)
    scene.world=w
    def lamp(name,p,tar,color,power,w,h,early=1.0,bake=.0):
        d=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,d);collection.objects.link(o)
        d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=color
        o.location=p;o.rotation_euler=(V(tar)-V(p)).to_track_quat('-Z','Y').to_euler()
        for f,val in [(1,power*early),(258,power*early),(309,power),(430,power),(540,power*(1+bake))]:
            d.energy=val;d.keyframe_insert('energy',frame=f)
        return o
    lamp('01 · 暖白主光',(-.913,-1.14,2.22),(0,-.069,1.03),(1.,.844,.69),31.,.876,1.17,.751)
    lamp('02 · 天青轮廓',(.769,.704,1.703),(0,-.04,1.02),(.382,.693,1.),58.,.284,1.289,.287)
    lamp('03 · 细长铜光',(-.925,.451,1.362),(0,.0,.91),(1.,.533,.29),23.,.110,.814,.138)
    lamp('04 · 漫射填光',(.679,-1.33,1.425),(0,0,1.01),(.594,.778,1.),14.,.593,.816,.917)
    lamp('05 · 顶上勾边',(-.055,.078,2.04),(0.,0.,1.),(.827,.925,1.),15.,.983,.257,.571)
    lamp('06 · 眼中光',(-.31,-1.285,1.18),(0,-.256,1.),(1.,.68,.391),4.29,.335,.068,.597,.34)
    lamp('07 · 地面光晕',(-.631,.91,1.887),(.257,.681,.632),(.235,.445,.721),14.,1.3,.724,.0)
