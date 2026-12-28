"""Procedural and photographed surfaces. Every scale refers to a metre, not a bounding box."""
import math,bpy,os
from math import *
from pathlib import Path
import craft as C
from craft import PACK,SC,ROOT,step
from mathutils import Vector
def srgb(h):
    a=[int(h[j:j+2],16)/255 for j in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a)+(1.,)
def mul(a,q):return tuple(x*q for x in a[:3])+(1.,)
class Net:
    def __init__(self,holder):
        if not holder.node_tree:holder.use_nodes=True
        self.tree=holder.node_tree;self.tree.nodes.clear()
    def node(self,kind,x,y,label=''):
        a=self.tree.nodes.new('ShaderNode'+kind);a.location=(x,y)
        if label:a.label=label
        return a
    def hook(self,a,b):
        if hasattr(a,'is_output'):self.tree.links.new(a,b)
        else:b.default_value=a
    def mix(self,a,b,fac,x,y,mode='MIX',name=''):
        n=self.node('MixRGB',x,y,name);n.blend_type=mode
        for i,v in enumerate((fac,a,b)):self.hook(v,n.inputs[i])
        return n.outputs[0]
    def noise(self,vector,size,detail,x,y,rough=.61,dist=0.,kind='3D'):
        n=self.node('TexNoise',x,y,'尺度 %.3f m'%(1/size));n.noise_dimensions=kind
        self.hook(vector,n.inputs['Vector'])
        for f,v in [('Scale',size),('Detail',detail),('Roughness',rough),('Distortion',dist)]:n.inputs[f].default_value=v
        return n
    def times(self,a,k,x,y):
        n=self.node('VectorMath',x,y);n.operation='MULTIPLY'
        self.hook(a,n.inputs[0]);self.hook(k,n.inputs[1]);return n.outputs[0]
    def ramp(self,f,stops,x,y):
        n=self.node('ValToRGB',x,y)
        self.hook(f,n.inputs[0]);r=n.color_ramp;r.interpolation='EASE'
        for i,(t,c)in enumerate(stops):
            e=r.elements[i]if i<2 else r.elements.new(t)
            e.position=t;e.color=srgb(c)if isinstance(c,str)else c
        return n.outputs[0]
    def slide(self,tex,x,y,start=(0.,0.,0.),end=(0.,0.,0.)):
        n=self.node('Mapping',x,y,'流向与速度')
        self.hook(tex,n.inputs['Vector']);v=n.inputs['Location']
        for f,p in [(1,start),(SC.frame_end,end)]:
            v.default_value=p;v.keyframe_insert(data_path='default_value',frame=f)
        return n.outputs['Vector']
    def photo(self,vector,filename,x,y,color='sRGB',projection='BOX'):
        n=self.node('TexImage',x,y);n.projection=projection;n.extension='REPEAT'
        if projection=='BOX':n.projection_blend=.28
        n.image=load_picture(filename,color)
        self.hook(vector,n.inputs[0]);return n.outputs[0]
    def bump(self,a,power,d,x,y,previous=None):
        n=self.node('Bump',x,y,'表面微起伏')
        n.inputs['Distance'].default_value=d;n.inputs['Strength'].default_value=power
        self.hook(a,n.inputs['Height'])
        if previous is not None:self.hook(previous,n.inputs['Normal'])
        return n.outputs['Normal']
def load_picture(filename,color='sRGB'):
    p=ROOT/'assets'/filename
    if not p.is_file():raise FileNotFoundError(p)
    img=bpy.data.images.load(str(p),check_existing=True)
    if img.colorspace_settings.name!=color:img.colorspace_settings.name=color
    return img
def start(name,key,color,rough=.48,metal=0.,coat=0.):
    ma=bpy.data.materials.new(name);PACK[key]=ma
    ma.diffuse_color=srgb(color);ma.roughness=rough;ma.metallic=metal
    g=Net(ma);o=g.node('OutputMaterial',1260,320);s=g.node('BsdfPrincipled',910,320)
    for k,v in [('Base Color',srgb(color)),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',.16)]:
        s.inputs[k].default_value=v
    g.hook(s.outputs[0],o.inputs['Surface']);return ma,g,s,o
def surface(key,name,col,rough=.47,grade=.17,photo='',size=2.15,patina=.3,bump=.0009,metal=0.,coat=0.,bias=None):
    ma,g,s,o=start(name,key,col,rough,metal,coat)
    if C.MODE=='sketch':return ma
    pos=g.node('NewGeometry',-1280,200).outputs['Position']
    rgb=srgb(col)
    cloudy=g.noise(pos,.78,4,-865,650,.63,.21).outputs[0]
    low=mul(rgb,1.-grade);high=mul(rgb,1.+grade*.62)
    cl=g.ramp(cloudy,[(.23,low),(.76,high)],-593,680)
    n2=g.noise(pos,31.,3,-847,-200,.66).outputs[0]
    fine=g.noise(pos,438.,1.85,-588,-581,.57).outputs[0]
    small=g.ramp(n2,[(.31,mul(rgb,.58)),(.76,mul(rgb,1.23))],-584,345)
    cl=g.mix(cl,small,.17,-189,454)
    base=n2
    if photo:
        co=g.times(pos,bias or (1./size,)*3,-1071,88)
        col1=g.photo(co,photo+'_diff_2k.jpg',-817,271)
        base=g.photo(co,photo+('_rough_1k.jpg'if photo=='wood_table'else'_disp_1k.jpg'),-543,53,'Non-Color')
        cl=g.mix(cl,col1,patina,74,415,'MULTIPLY','天然纹底')
    if key=='duff':
        group=g.noise(pos,.093,5.4,-965,1160,.681,.374).outputs[0]
        fringe=g.noise(pos,1.48,3.8,-937,1483,.712,.225).outputs[0]
        m=g.mix(group,fringe,.213,-691,1012,'MIX','树下苔草与松针的交错界线')
        basecoat=g.ramp(m,[(.213,'504737'),(.396,'7c6844'),(.46,'686231'),(.527,'62713d'),(.574,'546333'),(.692,'8b8542'),(.807,'7b7145')],-441,1102)
        cover=g.mix(basecoat,col1,.529,-155,1071,'MULTIPLY','腐殖层')
        cl=g.mix(cl,cover,.76,112,850,'MIX','疏林下的斑驳地被')
    if key=='lawn':
        sep=g.node('SeparateXYZ',-1094,1090,'坡脚与草坪');g.hook(g.node('NewGeometry',-1308,1110).outputs['Normal'],sep.inputs[0])
        slope=g.node('MapRange',-873,1067,'坡上的薄土');slope.clamp=True;slope.interpolation_type='SMOOTHERSTEP'
        g.hook(sep.outputs['Z'],slope.inputs[0])
        for idx,value in [(1,.296),(2,.89),(3,.853),(4,0.)]:slope.inputs[idx].default_value=value
        co=g.times(pos,(.643,.663,.832),-1117,-1132)
        fallen=g.photo(co,'forest_ground_04_diff_2k.jpg',-879,-1037)
        cracks=g.noise(co,2.176,5,-622,-913,.721,.86).outputs[0]
        shade=g.ramp(cracks,[(.30,'374328'),(.48,'655934'),(.61,'958962'),(.713,'afa078')],-363,-783)
        earth=g.mix(shade,fallen,.486,-109,-741,'MULTIPLY','松针和裸土')
        cl=g.mix(cl,earth,slope.outputs[0],321,673,'MIX','地被从平地向陡坡过渡')
        ripple=g.noise(co,18.39,4.19,-593,-1350,.716,.26).outputs[0]
        speck=g.ramp(ripple,[(.28,(.22,.27,.245,1.)),(.52,(.83,.897,.791,1.)),(.717,(1.756,1.758,1.591,1.))],-239,-1143)
        cl=g.mix(cl,speck,.681,511,839,'MULTIPLY','草丛间的色差')
    stone=key in ('stone','light','shadow','plaster','foot','walk','walk2','walk3','paintWarm','paintCream','paintCool','paintClay','edge','paintSlate','paintOchre','roofline','paveLo','paveMd','paveHi')
    ceramic=key in ('blue','aqua','honey','jade','ink','ivory','red','leaf','tile','tile2')
    if stone or ceramic:
        # A wetting front runs up from the finishing grade. Noise is stretched vertically
        # to break any perfectly horizontal boundary along the foot of the masonry.
        aim=g.times(pos,(1.741,1.725,.266),-1134,-1042)
        channel=g.noise(aim,3.818,4.6,-876,-972,.697,.482).outputs[0]
        drain=g.ramp(channel,[(.178,(.343,.332,.295,1.)),(.443,(.858,.847,.813,1.)),(.69,(1.101,1.138,1.144,1.))],-535,-944)
        cl=g.mix(cl,drain,.337 if stone else .219,281,673,'MULTIPLY','日晒与水迹')
        grain=g.ramp(n2,[(.209,(.479,.482,.414,1.)),(.48,(.947,.977,.93,1.)),(.674,(1.22,1.237,1.261,1.))],-251,1001)
        cl=g.mix(cl,grain,.449 if stone else .172,489,631,'MULTIPLY','手作坯体的微差')
        if stone:
            z=g.node('SeparateXYZ',-1150,1115,'石脚高度');g.hook(pos,z.inputs[0])
            rim=g.node('Math',-914,1065);rim.operation='MULTIPLY_ADD'
            g.hook(channel,rim.inputs[0]);rim.inputs[1].default_value=.581;g.hook(z.outputs['Z'],rim.inputs[2])
            stain=g.ramp(rim.outputs[0],[(.18,(.32,.344,.308,1.)),(.47,(.756,.769,.732,1.)),(.74,(1.,1.,1.,1.))],-662,1134)
            cl=g.mix(cl,stain,.778 if key not in ('walk','walk2','walk3','paveLo','paveMd','paveHi')else .221,134,1053,'MULTIPLY','基脚积尘')
            if key not in ('walk','walk2','walk3','paveLo','paveMd','paveHi'):
                occ=g.node('AmbientOcclusion',-61,1357,'檐下和凹线的沉色')
                occ.samples=3;occ.only_local=False
                occ.inputs['Distance'].default_value=.168
                tint=g.ramp(occ.outputs['AO'],[(.19,(.399,.366,.316,1.)),(.715,(.857,.842,.804,1.)),(.996,(1.,1.,1.,1.))],203,1393)
                cl=g.mix(cl,tint,.533,634,930,'MULTIPLY','雨水冲不到的地方')
        else:
            coat=g.ramp(channel,[(.12,(.248,)*3+(1,)),(.81,(.096,)*3+(1,))],-167,-1165)
            g.hook(coat,s.inputs['Coat Roughness'])
    g.hook(cl,s.inputs['Base Color'])
    rc=g.ramp(n2,[(.16,(rough*.76,)*3+(1,)),(.82,(min(.95,rough*1.27),)*3+(1,))],239,104)
    g.hook(rc,s.inputs['Roughness'])
    nn=g.bump(base,.608 if stone else .485,bump*1.42 if stone else bump,120,-204)
    if stone:nn=g.bump(n2,.291,.00147,326,-498,nn)
    if key=='lawn':nn=g.bump(ripple,.661,.0192,301,-564,nn)
    nn=g.bump(fine,.35,min(.00031,bump*.33),471,-235,nn)
    g.hook(nn,s.inputs['Normal'])
    return ma
def leaves(key,name,col,tint=.34,scatter=.30):
    ma,g,s,o=start(name,key,col,.62)
    if C.MODE=='sketch':return
    under=srgb(col)
    tex=g.node('TexCoord',-902,320)
    fac=g.noise(tex.outputs['Object'],3.1,2.2,-687,334).outputs[0]
    cl=g.ramp(fac,[(.26,mul(under,.61)),(.76,mul(under,1.27))],-429,325)
    per=g.node('ObjectInfo',-552,-61)
    variation=g.ramp(per.outputs['Random'],[(.0,(.62,.70,.59,1.)),(1.,(1.23,1.11,.89,1.))],-265,-42)
    cl=g.mix(cl,variation,tint,106,320,'MULTIPLY','各株浓淡')
    s.location=(386,520)
    s.inputs['Specular IOR Level'].default_value=.23
    g.hook(cl,s.inputs['Base Color'])
    through=g.node('BsdfTranslucent',515,-273,'日光透叶')
    g.hook(g.mix(cl,(1.14,1.16,.84,1.),.7,135,-214,'MULTIPLY'),through.inputs[0])
    mix=g.node('MixShader',923,230);mix.inputs[0].default_value=scatter
    g.hook(s.outputs[0],mix.inputs[1]);g.hook(through.outputs[0],mix.inputs[2]);g.hook(mix.outputs[0],o.inputs['Surface'])
def water():
    ma,g,s,o=start('水01　方河 · 对向细波','lake','5c8e85',.077,0.,.06)
    s.inputs['IOR'].default_value=1.333;s.inputs['Transmission Weight'].default_value=.936
    if C.MODE=='sketch':return
    p=g.node('NewGeometry',-1330,120).outputs['Position']
    co=g.slide(p,-1068,360,(.2,0.,0.),(2.,8.,.0))
    co2=g.slide(p,-1068,-145,(.1,.4,1.),(-3.,4.9,.4))
    v=g.times(co,(1.35,3.7,1.),-810,304);w=g.times(co2,(18.,11.,3.),-810,-123)
    sky=g.noise(v,1.28,3.,-588,285,.54,.78).outputs[0]
    grain=g.noise(w,1.45,2.1,-574,-152,.46,.32).outputs[0]
    n=g.bump(sky,.46,.0138,-185,207)
    n=g.bump(grain,.39,.0015,154,52,n)
    g.hook(n,s.inputs['Normal'])
    a=g.node('VolumeAbsorption',820,-470,'水下吸收')
    a.inputs['Color'].default_value=srgb('669c78');a.inputs['Density'].default_value=.38;g.hook(a.outputs[0],o.inputs['Volume'])
def build():
    for args in [
        ('stone','石01　暖白石 · 细錾','e2dbce',.482,.19,'marble_rock_01',1.82,.254,.00116),
        ('light','石02　浅白石 · 起线','f0ebe0',.409,.164,'marble_rock_01',1.73,.218,.00061),
        ('shadow','石03　背阴石 · 沉槽','b6ac9a',.545,.218,'worn_rock_natural_01',2.58,.224,.00144),
        ('foot','石04　青石 · 须弥座','9c9d91',.594,.32,'worn_rock_natural_01',2.36,.32,.00218),
        ('plaster','墙01　细灰墙','cfc3ae',.72,.187,'white_plaster_rough_01',3.2,.26,.00148),
        ('walk','地01　西山细墁砖','b5ab9b',.65,.232,'worn_rock_natural_01',1.51,.276,.00186),
        ('walk2','地02　深灰条砖','8e8c82',.61,.242,'worn_rock_natural_01',1.18,.23,.00129),
        ('walk3','地03　浅暖色石板','c6baa0',.585,.215,'worn_rock_natural_01',1.93,.24,.0013),
        ('joint','地04　砂灰接缝','6f695b',.84,.23),
        ('soil','园01　松下薄土','797056',.83,.32,'forest_ground_04',2.38,.55,.01334),
        ('duff','园05b　林下地被和松针','76724d',.857,.492,'forest_ground_04',3.171,.526,.0214),
        ('lawn','园02　园中地被','67743d',.83,.646,'forest_ground_04',1.21,.59,.0185),
        ('bank','园03　湖底砂石','777654',.76,.42,'rock_pitted_mossy',2.25,.52,.014),
        ('boulder','园04　山石与苔','918e73',.659,.37,'rock_pitted_mossy',1.7,.65,.025),
        ('greyrock','园05　叠石灰骨','a69f8d',.68,.34,'worn_rock_natural_01',2.14,.63,.022),
        ('wood','木01　阴面木梁','6d3e2a',.53,.2,'wood_table',1.8,.34,.00155),
        ('bark','木02　松柏皮','76543b',.79,.45,'bark_willow_02',1.48,.69,.0098,0.,0.,(1.34,1.15,.45)),
        ('pale_bark','木03　老榆','968266',.76,.4,'bark_willow_02',2.,.59,.0085,0.,0.,(1.2,1.24,.48))]:
        surface(*args)
    for key,lab,col,rough,coat in [
        ('blue','釉01　孔雀蓝','2d727a',.253,.34),('aqua','釉02　天青','609a9c',.286,.37),
        ('honey','釉03　琉璃黄','d79b3d',.241,.36),('jade','釉04　翡翠','3d7256',.263,.39),
        ('ink','釉05　深青釉','284854',.254,.38),('ivory','釉06　牙白釉','e7dbb4',.268,.31),
        ('red','釉07　铁红釉','984e36',.30,.265),('leaf','釉08　嫩黄绿','95a449',.32,.263),
        ('tile','釉09　青绿筒瓦','266661',.248,.356),('tile2','釉10　深青筒瓦','245957',.295,.316)]:
        surface(key,lab,col,rough,.29,bump=.00059,coat=coat)
    surface('gold','金01　鎏金 · 护边','daaa55',.29,.193,bump=.000285,metal=.903)
    surface('bronze','金02　熟铜嵌线','997344',.35,.289,bump=.00056,metal=.84)
    for name,label,color in [('crown','柏梢','57703b'),('crown2','侧枝','374f2e'),('crown3','春叶','819452'),
         ('pine','松针','3c5b3d'),('needle','松针亮面','597345'),('bud','松梢','7e8b49'),('oak','榆叶','607742'),('oak2','栎叶','84934c'),
         ('oak3','浓荫','435a32'),('russet','褐芽','ad8041'),('grass','青草','758241'),('tall','草穗','ae995e'),('dark','林下地被','506035')]:
        leaves(name,'植　'+label,color,.54,.317)
    water()
    step('Main palette',materials=len(PACK))
def light(az=-48.,alt=30.,energy=5.2,power=.61,tint=(1.,.742,.485),exposure=-.24):
    # Key light from the southwest, with blue skylight from one common environment.
    w=bpy.data.worlds.new('西山斜照　·　远云与日光');SC.world=w
    g=Net(w);bg=g.node('Background',485,267);out=g.node('OutputWorld',728,268)
    if C.MODE!='sketch':
        im=g.node('TexEnvironment',-66,285,'云层与天光')
        im.image=load_picture('kloofendal_48d_partly_cloudy_puresky_4k.hdr','Linear Rec.709')
        coord=g.node('TexCoord',-709,340);mapping=g.node('Mapping',-450,308)
        mapping.inputs['Rotation'].default_value[2]=radians(-34.19-az)
        g.hook(coord.outputs['Generated'],mapping.inputs[0]);g.hook(mapping.outputs['Vector'],im.inputs[0])
        cloud=g.mix(im.outputs[0],(.83,.93,1.,1.),.84,192,279,'MULTIPLY')
        sep=g.node('SeparateXYZ',-386,-156,'视线高度');g.hook(coord.outputs['Generated'],sep.inputs[0])
        grad=g.node('MapRange',-123,-174,'低空薄霭')
        grad.clamp=True;grad.interpolation_type='SMOOTHERSTEP'
        g.hook(sep.outputs['Z'],grad.inputs[0])
        for k,val in [(1,.003),(2,.255),(3,.67),(4,0.)]:grad.inputs[k].default_value=val
        rays=g.node('LightPath',-407,-543)
        haze=g.node('Math',-72,-563);haze.operation='MAXIMUM'
        g.hook(rays.outputs['Is Camera Ray'],haze.inputs[0]);g.hook(rays.outputs['Is Glossy Ray'],haze.inputs[1])
        scale=g.node('Math',165,-241);scale.operation='MULTIPLY'
        g.hook(grad.outputs[0],scale.inputs[0]);g.hook(haze.outputs[0],scale.inputs[1])
        sky=g.mix(cloud,(.91,1.044,1.211,1.),scale.outputs[0],443,268,'MIX','视线远处的水汽')
        bg.location=(698,303);out.location=(950,303);g.hook(sky,bg.inputs['Color'])
        bg.inputs['Strength'].default_value=power
    else:
        bg.inputs['Color'].default_value=(.51,.635,.81,1)
        bg.inputs['Strength'].default_value=.710
    g.hook(bg.outputs[0],out.inputs[0])
    lamp=bpy.data.lights.new('申时日轮','SUN');lamp.energy=energy;lamp.angle=radians(1.09);lamp.color=tint
    o=bpy.data.objects.new('天光 · 西南日照',lamp);C.layer('光　云天与太阳').objects.link(o)
    a,h=radians(az),radians(alt);v=Vector((cos(a)*cos(h),sin(a)*cos(h),sin(h)))
    o.location=v*60;o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    SC.view_settings.view_transform='AgX'
    SC.view_settings.look='AgX - Medium High Contrast'
    SC.view_settings.exposure=exposure
    return o