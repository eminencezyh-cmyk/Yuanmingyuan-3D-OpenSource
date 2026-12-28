"""Non-destructive look development in Cycles. All existing high-frequency sources stay packed."""
from math import *
import bpy
import craft as C

class Nodes:
    def __init__(self,ma):
        self.tree=ma.node_tree;self.bs=next((s for s in self.tree.nodes if s.type=='BSDF_PRINCIPLED'),None)
        self.ma=ma
        if self.bs:
            self.left=self.bs.location.x+190
            for w in self.tree.nodes:
                if w.type in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL','MIX_SHADER','ADD_SHADER'): w.location.x+=1330
            self.old=self.bs.inputs['Base Color']
            self.z=self.bs.location.y-30
    def make(self,k,desc,x,z):
        n=self.tree.nodes.new('ShaderNode'+k);n.location=(self.left+x,self.z+z);n.label=desc
        n.width=182
        return n
    def apply(self,source,inp):
        if isinstance(source,bpy.types.NodeSocket):
            self.tree.links.new(source,inp)
        else:
            inp.default_value=tuple(source)+(1.,) if type(source) in (tuple,list) and len(source)==3 and inp.type=='RGBA' else source
    def get(self,s):return s.links[0].from_socket if s.is_linked else s.default_value
    def mul(self,base,mod,fac,x,z,label):
        r=self.make('MixRGB',label,x,z);r.blend_type='MULTIPLY'
        for k,v in enumerate([fac,base,mod]):self.apply(v,r.inputs[k])
        return r.outputs[0]
    def ramp(self,value,pairs,x,z,label):
        n=self.make('ValToRGB',label,x,z);n.width=216
        self.apply(value,n.inputs[0]);r=n.color_ramp;r.interpolation='EASE'
        for i,(f,rgb) in enumerate(pairs):
            e=r.elements[i] if i<2 else r.elements.new(f)
            e.position=f;e.color=tuple(rgb)+(1.,)
        return n.outputs[0]
    def math(self,a,op,b,x,z,label):
        d=self.make('Math',label,x,z);d.operation=op
        self.apply(a,d.inputs[0]);self.apply(b,d.inputs[1])
        return d.outputs[0]
    def alter(self,sock,op,b,x,z,label):self.apply(self.math(self.get(sock),op,b,x,z,label),sock)
    def grain(self,pos,freq,detail,x,z,label):
        n=self.make('TexNoise',label,x,z);n.noise_dimensions='3D'
        self.apply(pos,n.inputs['Vector'])
        n.inputs['Scale'].default_value=freq;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.638
        return n.outputs[0]

def glaze(g,kind):
    n=g.bs;facet=kind.startswith(('釉09','釉10'));mold=kind.startswith('釉11')
    geo=g.make('NewGeometry','分开烧制的坯件',-171,418)
    tone=[(0.,(.548,.697,.761)),(.362,(.803,.916,.984)),(.656,(1.,1.,.937)),(1.,(1.103,.966,.785))] if facet else [
          (.015,(.628,.641,.59)),(.68,(.991,.924,.894)),(.994,(1.126,1.127,1.047))]
    island=g.ramp(geo.outputs['Random Per Island'],tone,64,420,'每陇筒瓦的窑温差' if facet else '每件胎釉的浓淡')
    primary=g.mul(g.get(g.old),island,.877 if facet else .486,392,394,'分件色差')
    cloud=g.grain(geo.outputs['Position'],5.72 if facet else 8.6,3.47,-160,-134,'釉汁流动')
    tone=g.ramp(cloud,[(.197,(.37,.438,.391)),(.445,(.702,.781,.759)),(.61,(.944,.98,1.)),(.754,(1.152,1.112,1.028))],109,65,'积釉深浅')
    enamel=g.mul(primary,tone,.687 if facet else (.759 if mold else .492),623,306,'釉层厚薄')
    spots=g.grain(geo.outputs['Position'],141.7,1.42,86,-434,'细小窑斑')
    ash=g.ramp(spots,[(.204,(.099,.077,.059)),(.242,(.491,.424,.302)),(.291,(.941,.911,.865)),(.524,(1.02,1.,.991)),(.79,(1.18,1.107,1.015))],347,-266,'坯体铁星')
    g.apply(g.mul(enamel,ash,.69,872,248,'釉下留痕'),g.old)
    n.inputs['Specular IOR Level'].default_value=.36 if facet else .411
    coat=n.inputs['Coat Weight']
    if not coat.is_linked:coat.default_value*=.699 if facet else .784
    if n.inputs['Coat Roughness'].is_linked:g.alter(n.inputs['Coat Roughness'],'ADD',.095 if facet else .06,875,-540,'风尘后的釉面')
    x=g.math(cloud,'MULTIPLY',-.248,391,-703,'釉面有光处')
    r=g.math(x,'ADD',.207 if facet else .193,644,-697,'复烧釉面粗糙度')
    g.alter(n.inputs['Roughness'],'ADD',r,877,-91,'交错的高光')
    b=g.make('Bump','手工胎面轻微波动',879,-809)
    g.apply(cloud,b.inputs['Height']);g.apply(g.get(n.inputs['Normal']),b.inputs['Normal'])
    b.inputs['Strength'].default_value=.539;b.inputs['Distance'].default_value=.00147 if not facet else .00214
    g.apply(b.outputs[0],n.inputs['Normal'])
    if n.inputs['Coat Weight'].default_value>0:g.apply(b.outputs[0],n.inputs['Coat Normal'])
    g.ma['电影版·表面']='分件窑差、积釉、微铁斑、随胎面起伏的高光'

def mineral(g,key):
    # The large-scale quarry variation follows a physical block, not world-space grain.
    p=g.make('NewGeometry','分块取材',-33,250)
    cut=key.startswith(('地','街','画景'))
    c=g.ramp(p.outputs['Random Per Island'],[(.002,(.692,.652,.601)),(.313,(.843,.847,.822)),(.843,(1.038,1.018,1.003)),(.996,(1.093,1.081,1.013))],183,254,'相邻板材的色温')
    a=g.mul(g.get(g.old),c,.557 if cut else .384,444,290,'石材分料')
    pos=p.outputs['Position']
    # Mica and chisel pits are sparse. The low frequency mass stays clean at a distance.
    v=g.grain(pos,98.2 if cut else 111.,1.92,167,-35,'石髓与錾痕')
    q=g.ramp(v,[(.165,(.147,.122,.118)),(.246,(.481,.446,.386)),(.385,(.89,.873,.854)),(.574,(1.,1.,1.)),(.758,(1.168,1.148,1.132))],477,-74,'云母颗粒')
    g.apply(g.mul(a,q,.556 if cut else .629,865,181,'石面颗粒'),g.old)
    b=g.make('Bump','錾刻凹点',797,-313)
    g.apply(q,b.inputs['Height']);g.apply(g.get(g.bs.inputs['Normal']),b.inputs['Normal'])
    b.inputs['Strength'].default_value=.41;b.inputs['Distance'].default_value=.00072
    g.apply(b.outputs[0],g.bs.inputs['Normal'])
    g.ma['电影版·表面']='沿用原石真实纹底，补入分料色温与细錾凹点'

def leafwork(g,key):
    # Object random is constant along each tree, preventing temporal speckle.
    info=g.make('ObjectInfo','树冠之间的色温',24,309)
    q=g.ramp(info.outputs['Random'],[(0.,(.458,.69,.858)),(.32,(.575,.725,.851)),(.635,(.787,.883,.924)),(1.,(1.073,1.,.803))],316,285,'树荫的蓝绿与向阳叶')
    g.apply(g.mul(g.get(g.old),q,.734,692,174,'松柏叶色'),g.old)
    g.bs.inputs['Specular IOR Level'].default_value=.209
    g.ma['电影版·表面']='树冠分株冷暖'

def screen(g):
    # Suppress the near building's cast shadow only along the designed perspective.
    # Behind and to the side the viewer sees actual planking and raking daylight.
    o=next(n for n in g.tree.nodes if n.type=='OUTPUT_MATERIAL')
    o.location.x+=612
    facing=g.make('NewGeometry','画面朝向',-90,-311)
    split=g.make('SeparateXYZ','和画面的夹角',170,-416)
    g.apply(facing.outputs['Incoming'],split.inputs['Vector'])
    f=g.math(split.outputs[1],'ABSOLUTE',0.,414,-424,'沿画轴观察')
    r=g.make('MapRange','正面散射补光 · 偏离后回到自然光',671,-378)
    r.clamp=True;r.interpolation_type='SMOOTHERSTEP';g.apply(f,r.inputs[0])
    for i,t in enumerate([.46,.915,.19,.994]):r.inputs[i+1].default_value=t
    n=g.make('LightPath','只用于观看的正面',437,-683)
    fac=g.math(r.outputs[0],'MULTIPLY',n.outputs['Is Camera Ray'],1186,-644,'画面补光')
    em=g.make('Emission','画绢透光',998,234)
    v=g.mul(g.get(g.old),(1.663,1.534,1.329),1.,588,230,'绘景白平衡')
    g.apply(v,em.inputs[0]);em.inputs['Strength'].default_value=1.
    s=g.make('MixShader','正面画意与侧面墙身',1524,56)
    g.apply(fac,s.inputs[0]);g.apply(g.get(o.inputs[0]),s.inputs[1]);g.apply(em.outputs[0],s.inputs[2])
    g.apply(s.outputs[0],o.inputs[0])
    g.ma['电影版·表面']='保留原有透视山景画。以视线角度控制正面补光，减弱景墙投在画面上的阴影。'

def patina(g,key):
    p=g.make('NewGeometry','金属位置',30,247)
    v=g.grain(p.outputs['Position'],15.6,3.2,269,131,'铜胎上不均的金层')
    c=g.ramp(v,[(.216,(.334,.186,.118)),(.394,(.644,.515,.351)),(.565,(.928,.858,.716)),(.742,(1.12,1.07,.971))],530,217,'深褐金与浅金')
    g.apply(g.mul(g.get(g.old),c,.65,861,253,'包金与鎏金'),g.old)
    g.alter(g.bs.inputs['Roughness'],'ADD',.055,881,-83,'光泽柔化')
    g.ma['电影版·表面']='金属表面不均匀的反光和铜色'

def daylight():
    s=bpy.context.scene
    sun=next(m for m in bpy.data.lights if m.type=='SUN')
    old=[sun.energy,*sun.color,round(degrees(sun.angle),3)]
    sun.angle=radians(1.47)
    sun.energy*=.966
    # A wider cloudy sky softens only indirect light. Preserve the visible HDR sky.
    world=s.world.node_tree
    bg=next(t for t in world.nodes if t.type=='BACKGROUND')
    bg.location.x+=614;next(t for t in world.nodes if t.type=='OUTPUT_WORLD').location.x+=621
    old.append(bg.inputs[1].default_value)
    lp=world.nodes.new('ShaderNodeLightPath');lp.location=(511,-493)
    m=world.nodes.new('ShaderNodeMath');m.operation='MULTIPLY_ADD';m.location=(865,-220)
    m.label='阴面补天光'
    world.links.new(lp.outputs['Is Camera Ray'],m.inputs[0])
    m.inputs[1].default_value=-.376*old[-1];m.inputs[2].default_value=1.386*old[-1]
    world.links.new(m.outputs[0],bg.inputs[1])
    s['日照前值']=old
    print('DAYLIGHT FROM',old)
    return old

def build():
    changed=[]
    for ma in list(bpy.data.materials):
        key=ma.name
        kind=None
        if key.startswith('釉'):kind=glaze
        elif key.startswith(('石','地0','墙','街面','画景　石板','画景　街面','画景　浅灰','画景　熟土','画景　青灰','画景　浅色檐条','画景　瓦口','画景　陶瓦')):kind=mineral
        elif key.startswith(('金01','金02','画景　金粉')):kind=patina
        elif key.startswith(('植　','远林　植')):kind=leafwork
        elif key.startswith('画布'):
            screen(Nodes(ma));changed.append(key);continue
        if kind and ma.node_tree and next((n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None):
            kind(Nodes(ma),key);changed.append(key)
    print('SURFACES',len(changed))
    daylight()
    return changed
