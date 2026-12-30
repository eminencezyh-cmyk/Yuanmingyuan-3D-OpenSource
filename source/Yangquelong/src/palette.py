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

def micro(key,name,col,rough=.49,stone='worn_rock_natural_01',period=1.78,albedo=.56,amp=.0023,metal=0.,coat=0.,local=False):
    """Metre-scale PBR. Scanned albedo is multiplied, not substituted. Ignore exact edges in normals."""
    ma,g,s,o=start(name,key,col,rough,metal,coat)
    ma['纹理标尺 m']=period;ma['纹理']=stone if stone else 'procedural';ma['起伏上限 mm']=amp*1000.
    coord=g.node('TexCoord',-1720,251,'随构件方向' if local else '以米为单位')
    pos=coord.outputs['Object'] if local else g.node('NewGeometry',-1690,523,'实景坐标').outputs['Position']
    if stone=='wood_table':
        co=g.times(pos,(1/period,2.3/period,4.8/period),-1480,240)
    elif stone=='bark_willow_02':co=g.times(pos,(1.876/period,1.876/period,.739/period),-1480,240)
    else:co=g.times(pos,(1/period,)*3,-1480,240)
    r=srgb(col)
    big=g.noise(co,1.35,3.35,-1220,740,.64,.135).outputs[0]
    thick=g.ramp(big,[(.18,mul(r,.68)),(.51,mul(r,1.02)),(.78,mul(r,1.31))],-924,759)
    b=g.noise(pos,31.33 if not metal else 84.1,3.34,-1173,-246,.697).outputs[0]
    detail=g.ramp(b,[(.26,(.56,.52,.51,1.)),(.72,(1.14,1.16,1.18,1.))],-687,970)
    pig=g.mix(thick,detail,.324,-348,850,'MULTIPLY','局部矿物色差')
    base=b
    if stone:
        tex=g.photo(co,stone+'_diff_2k.jpg',-1160,380)
        base=g.photo(co,stone+('_rough_1k.jpg' if stone=='wood_table'else '_disp_1k.jpg'),-853,238,'Non-Color')
        pig=g.mix(pig,tex,albedo,-102,679,'MULTIPLY','矿层 · 尺寸校正')
    grain=g.noise(pos,527.94 if not metal else 1182.4,1.6,-534,-545,.582).outputs[0]
    # Material-dependent weathering: tide line on masonry / worn lacquer / oxidation in cast metal.
    if key.startswith(('grey','brick','stone','light','shadow','foot','plaster','edge','lattice')):
        sep=g.node('SeparateXYZ',-1231,1160,'离地距离');g.hook(pos,sep.inputs[0])
        m=g.node('Math',-862,1330,'潮线');m.operation='MULTIPLY_ADD';g.hook(big,m.inputs[0]);m.inputs[1].default_value=-.535;g.hook(sep.outputs[2],m.inputs[2])
        fog=g.ramp(m.outputs[0],[(-.0,(.38,.423,.354,1.)),(.162,(.97,1.,.98,1.))],-533,1353)
        pig=g.mix(pig,fog,.692,224,826,'MULTIPLY','下碱和缝中返潮')
    if metal:
        oxid=g.ramp(big,[(.184,'244341'),(.321,'634532'),(.396,col),(.78,mul(r,1.21))],-575,1240)
        pig=g.mix(pig,oxid,.58,279,720,'MIX','氧化入凹')
    fired=key in {'brick','grey','grey2','grey3','lattice'}
    flaws=None;dust=None
    if fired or key.startswith('slate') or key in {'stone','edge','light','foot','shadow','ivory'}:
        # Darkening is correlated to the micro height, with a separate sparse pit field.
        cfac=g.times(pos,(2.287,2.287,2.287),-1521,-1066)
        dust=g.photo(cfac,'edge_wear_grunge.png',-1172,-1061,'Non-Color')
        indent=g.times(pos,(2.867,2.867,2.867),-1591,-1465)
        flaws=g.photo(indent,'impact_chips_dents.png',-1152,-1460,'Non-Color')
        shade=g.ramp(dust,[(.04,(.328,.309,.28,1)),(.36,(.798,.769,.704,1)),(.92,(1.185,1.17,1.119,1))],-525,-997)
        pig=g.mix(pig,shade,.397 if fired else .216,356,1250,'MULTIPLY','窑斑与石肌')
        pit=g.ramp(flaws,[(0.,(1.,)*4),(.26,(.517,.473,.39,1)),(.74,(.22,.21,.18,1))],-417,-1455)
        pig=g.mix(pig,pit,.694,651,1001,'MULTIPLY','疏密不同的孔隙')
    elif metal:
        cfac=g.times(pos,(6.667,6.667,6.667),-1487,-918)
        flaws=g.photo(cfac,'micro_scratches.png',-1172,-858,'Non-Color')
    if key=='pale_bark':
        marks=g.times(pos,(16.,15.,2.3),-1348,-1345)
        grooves=g.noise(marks,1.69,4.66,-957,-1153,.591,.29).outputs[0]
        dark=g.ramp(grooves,[(.253,'44352c'),(.351,'605345'),(.48,'d5c7b7'),(.727,'fffcef')],-616,-935)
        pig=g.mix(pig,dark,.657,449,1136,'MULTIPLY','纵裂斑痕')
    g.hook(pig,s.inputs['Base Color'])
    spec=g.mix(b,base,.54,-323,-111)
    rc=g.ramp(spec,[(.24,(rough*.62,)*3+(1.,)),(.68,(min(.96,rough*1.32),)*3+(1.,))],13,113)
    g.hook(rc,s.inputs['Roughness'])
    nn=g.bump(base,.826 if key in ('pale_bark','bark')else .68,min(.0094,amp*1.36),44,-244)
    if amp>=.0012:nn=g.bump(b,.342,min(.0087,amp*.75),294,-484,nn)
    nn=g.bump(grain,.377,min(.00035,amp*.34),543,-318,nn)
    if key=='pale_bark':nn=g.bump(grooves,.709,.00704,802,-791,nn)
    if dust is not None:nn=g.bump(dust,.475 if fired else .41,.00101 if fired else .00076,389,-879,nn)
    if flaws is not None:
        nn=g.bump(flaws,.729,.000071 if metal else .00147,645,-827,nn);nn.node.invert=True
    g.hook(nn,s.inputs['Normal'])
    return ma
def glow(key,name,col,strength):
    ma,g,s,o=start(name,key,col,.74)
    light=g.node('Emission',642,636,'柔光体')
    light.inputs[0].default_value=srgb(col);light.inputs[1].default_value=strength
    g.hook(light.outputs[0],o.inputs[0]);g.tree.nodes.remove(s)
    if hasattr(ma.cycles,'emission_sampling'):ma.cycles.emission_sampling='NONE'
    return ma
def silk(key,name,c1,c2,intensity,thin=.27):
    """Two-sided hand dyed silk on a tensed wire frame. Color depth depends on light traveling across cloth."""
    ma,g,s,o=start(name,key,c1,.57)
    tc=g.node('TexCoord',-1224,439);x=tc.outputs['Object']
    sep=g.node('SeparateXYZ',-922,765,'纵向染色');g.hook(tc.outputs['Generated'],sep.inputs[0])
    fac=g.ramp(sep.outputs[2],[(0.,c2),(.31,c1),(.68,mul(srgb(c1),1.13)),(1.,c2)],-627,773)
    mask=g.noise(x,39.4,3.11,-876,323,.668).outputs[0]
    fine=g.noise(x,1276.0,2.,-876,42).outputs[0]
    weave=g.ramp(mask,[(.11,(.65,.64,.601,1)),(.82,(1.20,1.15,1.08,1.))],-544,374)
    pig=g.mix(fac,weave,.732,-227,581,'MULTIPLY','纤维疏密')
    if key=='brocade':
        # Diamond jacquard aligned to the cushion. Small modulation in the weave to keep patterns quiet at distance.
        proj=g.times(x,(1.,1.,0.),-1857,-414)
        dia=g.node('TexVoronoi',-1556,-421,'暗纹 · 斜方团窠')
        dia.voronoi_dimensions='2D';dia.distance='MANHATTAN'
        dia.inputs['Scale'].default_value=11.35;dia.inputs['Randomness'].default_value=0.
        g.hook(proj,dia.inputs['Vector'])
        repeat=g.ramp(dia.outputs[0],[(.0,'ffcf96'),(.153,'773329'),(.297,'ad603a'),(.341,'ffcf8a'),(.389,'743529'),(.48,'c3874a'),(.602,'8f582f'),(.921,'b5794b')],-1013,-496)
        pig=g.mix(pig,repeat,.384,-308,-368,'MULTIPLY','金线和酡红的经纬')
        norm=g.bump(repeat,.381,.00046,54,-443)
        norm=g.bump(fine,.486,.00022,-48,-92,norm)
    else:norm=g.bump(fine,.409,.00018,-95,-19)
    scattered=g.mix(pig,(.112,.093,.072,1.),.947,51,81,'MULTIPLY','透过绢纸后的灯芯衰减') if intensity else pig
    g.hook(norm,s.inputs['Normal']);g.hook(scattered,s.inputs['Base Color'])
    g.hook(pig,s.inputs['Emission Color'])
    s.inputs['Emission Strength'].default_value=intensity
    s.inputs['Sheen Weight'].default_value=.18;s.inputs['Specular IOR Level'].default_value=.241
    tr=g.node('BsdfTranslucent',459,740,'逆光透绢');g.hook(scattered,tr.inputs[0]);g.hook(norm,tr.inputs['Normal'])
    s.location=(375,309);mix=g.node('MixShader',850,546,'正反两层');mix.inputs[0].default_value=thin
    g.hook(tr.outputs[0],mix.inputs[2]);g.hook(s.outputs[0],mix.inputs[1]);g.hook(mix.outputs[0],o.inputs[0])
    if hasattr(ma.cycles,'emission_sampling'):ma.cycles.emission_sampling='NONE'
    return ma
def water():
    ma,g,s,o=start('水　护渠 · 双向涟漪','water','295554',.049,0.,.07)
    s.inputs['IOR'].default_value=1.333;s.inputs['Transmission Weight'].default_value=.31
    pos=g.node('NewGeometry',-1552,248).outputs['Position']
    a=g.times(pos,(.86,3.21,1),-1278,573);b=g.times(pos,(2.63,.913,.90),-1299,-53)
    n=g.slide(a,-1068,649,(0.,0.,0.),(-2.61,1.376,1.04))
    f=g.slide(b,-1060,-63,(0.,0.,0.),(2.57,1.27,1.041))
    l=g.noise(n,1.389,3.96,-794,592,.627,.397).outputs[0]
    k=g.noise(f,3.055,3.312,-748,91,.618,.523).outputs[0]
    v=g.bump(l,.763,.0096,-411,410)
    g.hook(g.bump(k,.566,.008,167,205,v),s.inputs['Normal'])
def build():
    # All swatches are stated before the photographic variation and filmic transform.
    rock='worn_rock_natural_01';marble='marble_rock_01';pl='white_plaster_rough_01';moss='rock_pitted_mossy'
    rows=[
    ('stone','石　青白细粒石','e7dbbf',.492,marble,1.67,.34,.00152),
    ('light','石　剔白石作','fff4db',.422,marble,1.10,.291,.00128),
    ('foot','石　微润柱础','aaa595',.426,rock,1.64,.479,.00239),
    ('shadow','石　刷灰阴面','a2957d',.58,pl,1.472,.426,.00201),
    ('plaster','灰　白灰面','d9c9ad',.69,pl,2.10,.424,.00208),
    ('edge','石　磨光阶沿','c9bfa6',.333,marble,1.24,.452,.00172),
    ('brick','砖　窑变青砖','686b6a',.645,rock,1.48,.50,.00286),
    ('grey','砖　磨面花砖','8a8e8b',.521,pl,1.4,.593,.0024),
    ('grey2','砖　浅冷花砖','9b9f9a',.49,rock,1.17,.507,.00218),
    ('grey3','砖　深色挑檐','6f7776',.56,rock,1.47,.541,.00268),
    ('lattice','砖　剔花斜方','939694',.602,rock,1.4,.49,.00205),
    ('joint','泥　勾缝','53514b',.72,pl,1.063,.60,.00351),
    ('slateRim','路　雨后拼花石带','8b8577',.318,marble,1.063,.49,.00215),
    ('slateDark','路　黑青色嵌带','535854',.273,rock,2.056,.45,.00283),
    ('bark','木　庭柏树皮','8a7666',.70,'bark_willow_02',1.175,.81,.0082),
    ('pale_bark','木　槐皮皴裂','827266',.724,'bark_willow_02',1.619,.891,.009,0.,0.,True),
    ('lawn','土　林下落叶','60703b',.701,'forest_ground_04',1.843,.826,.014),
    ('moss','苔　薄艾','637631',.647,'forest_ground_04',.674,.542,.0041),
    ('cliff','石　水岸苔斑','929387',.617,moss,1.786,.77,.0072),
    ('jade','釉　孔雀绿','386e60',.293,pl,1.55,.34,.00071,0.,.219),
    ('blue','釉　蓝青','1f515f',.249,pl,.816,.26,.00062,0.,.251),
    ('tile','釉　黛青筒瓦','274554',.30,pl,1.83,.318,.00091,0.,.219),
    ('aqua','釉　松石色','628c86',.329,pl,.85,.271,.00059,0.,.167),
    ('ivory','石　乳白花饰','fbefd7',.402,marble,.837,.3,.00095),
    ('honey','釉　琥珀筒瓦','d7983e',.298,pl,1.17,.246,.000821,0.,.246),
    ('gold','金　薄鎏金','edc177',.331,None,1.04,0.,.00029,.91,.038),
    ('gilt','金　暗鎏金花口','ba863f',.348,None,.843,0.,.00042,.865),
    ('bronze','铜　熟铜','976041',.396,rock,.697,.29,.00056,.843),
    ('iron','铁　青黑锻铸','404240',.366,rock,.874,.315,.00046,.776),
    ('ink','漆　墨绿','19383a',.341,'wood_table',1.212,.345,.00076,0.,.106,True),
    ('red','漆　大漆朱红','8e2e19',.29,'wood_table',1.35,.32,.00046,0.,.148,True),
    ('walnut','木　海棠色硬木','843f27',.372,'wood_table',1.64,.613,.000989,0.,.10,True),
    ('oak','木　桥板桐油','9e714c',.352,'wood_table',2.03,.708,.00142,0.,.056,True),
    ('cord','丝　朱红缨穗','ae2d12',.544,None,.178,0.,.00032,0,0,True),
    ('leaf','叶　莲萼','596533',.526,None,.374,0.,.00063,0,0,True)]
    for i,rgb in enumerate(['aaa794','9b9a8e','95968e','b5afa1','949185']):
        rows.append((f'slate{i}','路　细墁青石 '+str(i+1),rgb,[.378,.451,.324,.411,.389][i],rock,1.714+i*.134,.535,.00272))
    for a in rows:micro(*a)
    silk('brocade','织　胭脂锦缎','872c1f','522118',0.,.072)
    silk('silk','灯　熟绢莲瓣','ffad49','c9360d',1.03)
    silk('peach','灯　胭脂染瓣','ff8028','9d1307',.679)
    silk('cream','灯　月白缣绢','ffdc89','ff9028',1.894)
    silk('shade','灯　细绢纱窗','ffcb78','bb5617',.468)
    glow('ember','光　灯芯','ffd688',14.35);glow('firefly','光　萤火','ffe387',4.79)
    water()
    ma,g,s,o=start('水　涌泉 · 透光水膜','jet','ddf4f6',.069,0.,.017)
    s.inputs['IOR'].default_value=1.333
    s.inputs['Transmission Weight'].default_value=.95
    v=g.node('NewGeometry',-1090,193).outputs['Position']
    tex=g.times(v,(1.55,1.55,.47),-865,192)
    tex=g.slide(tex,-736,874,(0.,0.,0.),(0.,0.,23.6))
    n=g.noise(tex,16.73,3.32,-622,195,.545,.89)
    g.hook(g.bump(n.outputs[0],.382,.00195,-263,267),s.inputs['Normal'])
    step('Shading library',materials=len(PACK))
