"""Meter-based, scale-aware Cycles surface library and daylight rig.
Photographic maps are original CC0 files checked in assets, then packed into the deliverable.
"""
from pathlib import Path
import bpy,math
from mathutils import Vector
import common as g
from common import rgb
BASE=Path(__file__).resolve().parents[1]
def fetch(name,space=None):
    target=next((BASE/'assets').glob(name))
    im=bpy.data.images.load(str(target),check_existing=True)
    if space:im.colorspace_settings.name=space
    return im
def drv(socket,expr):
    f=socket.driver_add('default_value')
    f.driver.type='SCRIPTED';f.driver.expression=expr
class Nodes:
    def __init__(self,tree):
        self.tree=tree;self.node=tree.nodes.new;self.link=tree.links.new
    def nd(self,t,x=0,y=0,label=None):
        o=self.node('ShaderNode'+t);o.location=(x,y)
        if label:o.label=label
        return o
    def plug(self,a,sk):
        if hasattr(a,'node'):self.link(a,sk)
        else:sk.default_value=a
    def fn(self,op,a,b,x,y,c=None,clamp=False):
        m=self.nd('Math',x,y);m.operation=op
        self.plug(a,m.inputs[0]);self.plug(b,m.inputs[1])
        if c is not None:self.plug(c,m.inputs[2])
        m.use_clamp=clamp
        return m.outputs[0]
    def mix(self,a,b,t,x,y,op='MIX',label=''):
        m=self.nd('MixRGB',x,y,label);m.blend_type=op
        self.plug(t,m.inputs[0]);self.plug(a,m.inputs[1]);self.plug(b,m.inputs[2])
        return m.outputs[0]
    def vv(self,a,b,x,y,op='MULTIPLY'):
        m=self.nd('VectorMath',x,y);m.operation=op
        self.plug(a,m.inputs[0]);self.plug(b,m.inputs[1])
        return m.outputs[0]
    def ramp(self,color,stops,x,y,label=''):
        n=self.nd('ValToRGB',x,y,label);r=n.color_ramp
        r.interpolation='EASE'
        for i,(u,c) in enumerate(stops):
            e=r.elements[i] if i<2 else r.elements.new(u)
            e.position=u
            if isinstance(c,(int,float)):c=(c,c,c)
            e.color=(*c,1)
        self.link(color,n.inputs[0])
        return n.outputs[0]
    def tex(self,name,uv,x,y,fmt='diff',planar=False):
        t=self.nd('TexImage',x,y)
        t.image=fetch(name+'_'+fmt+'_*k.jpg',None if fmt=='diff' else 'Non-Color')
        t.projection='FLAT' if planar else 'BOX'
        if not planar:t.projection_blend=.263
        self.plug(uv,t.inputs['Vector'])
        return t.outputs['Color']
    def noise(self,vec,scale,detail,x,y,rough=.55,dist=0,flow=None):
        o=self.nd('TexNoise',x,y)
        if flow is not None:o.noise_dimensions='4D';drv(o.inputs['W'],flow)
        self.plug(vec,o.inputs['Vector']);o.inputs['Scale'].default_value=scale;o.inputs['Detail'].default_value=detail;o.inputs['Roughness'].default_value=rough;o.inputs['Distortion'].default_value=dist
        return o.outputs[0]
    def bump(self,h,x,y,d=.006,k=.28,norm=None):
        o=self.nd('Bump',x,y)
        self.plug(h,o.inputs['Height']);self.plug(k,o.inputs['Strength']);self.plug(d,o.inputs['Distance'])
        if norm is not None:self.plug(norm,o.inputs['Normal'])
        return o.outputs[0]
    def gray(self,a,x,y):
        n=self.nd('RGBToBW',x,y);self.link(a,n.inputs[0]);return n.outputs[0]
    def mapped(self,value,lo,hi,x,y,limits=(0.,1.)):
        m=self.nd('MapRange',x,y);self.plug(value,m.inputs[0])
        for k,v in zip((1,2,3,4),(*limits,lo,hi)):m.inputs[k].default_value=v
        return m.outputs[0]
    def shader(self,s1,s2,f,x,y):
        m=self.nd('MixShader',x,y);self.plug(f,m.inputs[0]);self.link(s1,m.inputs[1]);self.link(s2,m.inputs[2]);return m.outputs[0]
def new_water():
    # Keep glass, air-loaded spray and basin water distinct, including their shadow models.
    g.pond=g.material('06d　池体 · 实体水与吸收','51938A',.048,0,7)
    g.film=g.material('06e　跌水 · 连续水膜','9CB6B0',.055,0,7)
    g.drop=g.material('06f　微滴 · 水雾高光','ABC9D0',.075,0,7)
    g.lace=g.material('06g　射流 · 破碎边界','D5E8E0',.19,0,7)
    g.aerated=g.material('06h　落水 · 卷气飞珠','C9DFD5',.247,0,7)
def capillary(N,world,x,y):
    # One Voronoi-free physical short-wave solution, sampled in world metres on both surfaces.
    # A slowly varying offset in the horizontal plane accounts for phase differences across the pool.
    # Apply the same warp at equal x,y on the bed and the fluid to break periodicity.
    flat=N.vv(world,(1.,1.,0.),x-874,y)
    warp=N.nd('TexNoise',x-692,y,'池岸折返与波相差')
    warp.inputs['Scale'].default_value=.282
    warp.inputs['Detail'].default_value=1.641;warp.inputs['Roughness'].default_value=.402
    N.plug(flat,warp.inputs['Vector'])
    dv=N.vv(warp.outputs[1],(.897,.833,0.),x-417,y)
    phase=N.vv(flat,dv,x-211,y,'ADD')
    w=N.vv(phase,(1/4.21875,1/4.21875,0.),x,y)
    Q=N.nd('VectorMath',x+183,y);Q.operation='FRACTION';N.plug(w,Q.inputs[0])
    loc=N.vv(Q.outputs[0],(300./4864.,300./2432.,0.),x+387,y)
    ij=N.nd('CombineXYZ',x+339,y-237,'128 格实算折射 · 秒表')
    drv(ij.inputs['X'],'(fmod(floor(frame+127.5),16)*304+2.5)/4864')
    drv(ij.inputs['Y'],'(floor(fmod(floor(frame+127.5),128)/16)*304+2.5)/2432')
    uv=N.vv(loc,ij.outputs[0],x+604,y,'ADD')
    im=N.nd('TexImage',x+838,y,'短波 · 波高与向下辐照度')
    im.image=fetch('pool_flux_128.png','Non-Color');im.interpolation='Linear';N.link(uv,im.inputs[0])
    sp=N.nd('SeparateColor',x+1148,y)
    N.link(im.outputs[0],sp.inputs[0])
    return sp.outputs[0],sp.outputs[1]

def materials(g):
    for idx,m in enumerate(g.mats):
        if m.name not in g.specs:continue
        h,r,metal,cat,emit=g.specs[m.name]
        T=m.node_tree;N=Nodes(T)
        out=next((n for n in T.nodes if n.type=='OUTPUT_MATERIAL'),None)
        p=next((n for n in T.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not p or not out:continue
        out.location=(1020,288);p.location=(444,360);p.width=263
        if not cat:continue
        geom=N.nd('NewGeometry',-2030,246,'几何与石刻的棱角');co=N.nd('TexCoord',-2020,662)
        local=co.outputs['Object'];world=geom.outputs['Position'];point=geom.outputs['Pointiness']
        c=rgb(h)
        def tint(v):return tuple(min(1,q*v) for q in c)
        def colorScale(f):return (*tint(f),1)
        def chan(t,sock):N.plug(t,p.inputs[sock])
        def ageuv(sc):return N.vv(local,(sc,)*3,-1770,993)
        if cat==1:
            # age and large natural grain in metre coordinates
            paving=idx in g.paves
            grn='worn_rock_natural_01' if not paving else 'rock_surface'
            uv=ageuv(.589 if not paving else .324)
            image=N.tex(grn,uv,-1522,1005)
            val=N.gray(image,-1188,1007)
            shade=N.ramp(val,[(.057,tint(.465 if not paving else .335)),(.416 if not paving else .212,tint(1.14))],-884,1008,'石材细晶')
            coarse=N.noise(local,1.82 if not paving else .789,4.6,-1532,488,.619)
            mass=N.ramp(coarse,[(.23,.56),(.536,1.),(.748,1.09)],-1209,516)
            albedo=N.mix(shade,mass,.72,-471,956,'MULTIPLY','自然色差')
            # Dark, unpolished stone in shaded grooves, worn pale relief.
            relief=N.ramp(point,[(.36,.475),(.507,1.),(.71,1.115)],-1074,112)
            albedo=N.mix(albedo,relief,.49,-189,777,'MULTIPLY')
            detail=N.tex(grn,uv,-1447,-248,'disp')
            fine=N.noise(local,119.,2.5,-1465,-683,.594)
            # layer micro-breakup onto broader wear with small, bounded normal changes
            delta=N.mix(detail,fine,.24,-1004,-351)
            normal=N.bump(delta,-386,-261,.0049 if not paving else .019,.261 if not paving else .425)
            rough=N.mapped(coarse,r-.146,r+.195,-579,177,(.204,.806))
            if idx in (g.wetstone,g.marble,g.stone,g.grey,g.limestone,g.deep,g.lite,g.cream):
                # subtle wetting band on masonry at the water line
                sep=N.nd('SeparateXYZ',-1637,-1049);N.link(world,sep.inputs[0])
                noise=N.fn('MULTIPLY_ADD',coarse,.415,-948,-810,-.196)
                level=N.fn('ADD',sep.outputs['Z'],noise,-684,-673)
                humid=N.mapped(level,1.,0.,-425,-689,(.069,.487))
                albedo=N.mix(albedo,(.535,.618,.599,1.),humid,101,719,'MULTIPLY')
                rough=N.fn('MULTIPLY',rough,N.mapped(humid,1,.41,-207,-468),51,-332)
            if idx in getattr(g,'bed',[]):
                # Sub-grid sunlight concentration. Only shaded pavers receive the factor. No light emission.
                _,irr=capillary(N,world,-2121,-1574)
                focus=N.fn('MULTIPLY_ADD',irr,2.617,-548,-1261,.431)
                albedo=N.mix(albedo,focus,.687,46,819,'MULTIPLY','水底焦散 · 太阳折射光束')
            chan(albedo,'Base Color');chan(normal,'Normal');chan(rough,'Roughness')
            chan(1.543,'IOR')
            if idx==g.wetstone:chan(.266,'Coat Weight');chan(.195,'Coat Roughness')
        elif cat==2:
            uv=ageuv(.368)
            tex=N.tex('white_plaster_rough_01',uv,-1437,905)
            gray=N.gray(tex,-1131,939)
            agg=N.noise(local,.822,5.25,-1448,432,.62,.16)
            tone=N.ramp(gray,[(.009,tint(.351)),(.189,tint(1.212))],-929,960,'灰浆底层')
            grain=N.ramp(agg,[(.22,.533),(.531,1.019),(.87,1.143)],-881,498)
            c0=N.mix(tone,grain,.79,-364,864,'MULTIPLY')
            chan(c0,'Base Color')
            micro=N.tex('white_plaster_rough_01',uv,-1437,16,'disp')
            chan(N.bump(micro,-236,62,.011,.424),'Normal')
            chan(N.mapped(gray,.599,.875,-211,374,(.05,.236)),'Roughness')
        elif cat==3:
            q=N.noise(local,3.28,4,-1398,612,.568,.15)
            f=N.noise(local,33.65,2.4,-1101,-113)
            chan(N.ramp(q,[(.29,tint(.574)),(.582,tint(1.053)),(.786,tint(1.402))],-632,601,'釉层浓淡'),'Base Color')
            chan(N.mapped(q,.186,.353,-631,203,(.32,.74)),'Roughness')
            chan(.217,'Coat Weight');chan(.152,'Coat Roughness')
            chan(N.bump(f,-182,-193,.0034,.238),'Normal')
        elif cat==4:
            # Dark incisions and anisotropic abrasions on raised copper. Cool oxidation in the shadows.
            is_head=idx in [g.copper,g.bronzelight,g.oxide,g.bronze,g.patina]
            q=N.noise(local,6.93 if is_head else 3.74,5,-1554,816,.686,.231)
            f=N.noise(local,53.49,2.8,-1544,376,.684,.298)
            med=N.mix(q,f,.295,-1154,750)
            tone=N.ramp(med,[(.224,tint(.208)),(.552,tint(1.03)),(.807,tint(1.532))],-848,990,'锤打与养色')
            pat=N.fn('MULTIPLY_ADD',point,-.52,-1153,311,.271)
            dim=N.fn('ADD',med,pat,-943,365)
            fx=N.mapped(dim,0.,1.,-686,367,(.562,.694) if is_head else (.686,.84))
            oc=N.ramp(f,[(.27,rgb('28332B')),(.698,rgb('598B76'))],-886,-94,'斑驳铜锈')
            if is_head:albedo=N.mix(tone,oc,fx,-332,815)
            else:albedo=tone
            chan(albedo,'Base Color')
            if is_head:chan(N.mapped(fx,metal,.189,-412,347),'Metallic')
            rr=N.mapped(f,r-.084,r+.112,-442,106,(.25,.751))
            chan(N.fn('MULTIPLY_ADD',fx,.283,21,108,rr),'Roughness')
            detail=N.vv(local,(47,53,531),-1574,-605)
            scratch=N.noise(detail,1.73,2.04,-1251,-601,.583,.11)
            trace=N.mapped(scratch,.0,1.,-938,-593,(.682,.794))
            micro=N.mix(f,trace,.271,-667,-501)
            chan(N.bump(micro,-191,-409,.00135,.23),'Normal')
        elif cat==5:
            chan((.707,.779,.755,1) if idx==g.glass else (.763,.817,.787,1),'Base Color')
            chan(.871,'Transmission Weight');chan(1.51,'IOR');chan(.069 if idx==g.glass else .112,'Roughness')
            f=N.noise(local,5.321,2.623,-1101,-113,.54,.321)
            chan(N.bump(f,-417,-176,.021,.392),'Normal')
            p.location=(36,369)
            # Translucent shadow approximation avoids black interiors with thick glazing.
            lp=N.nd('LightPath',-83,861);tr=N.nd('BsdfTransparent',186,-364)
            tr.inputs[0].default_value=(.691,.704,.658,1)
            N.link(N.shader(p.outputs[0],tr.outputs[0],lp.outputs['Is Shadow Ray'],713,339),out.inputs[0])
        elif cat==6:
            grn='rock_pitted_mossy' if idx==g.rock else 'bark_willow_02' if idx==g.bark else 'forest_ground_04'
            uv=N.vv(local,(.963,.963,.796) if idx==g.bark else (.819,.819,.819),-1771,740)
            tex=N.tex(grn,uv,-1346,907)
            f=N.noise(local,3.318,4.92,-1404,356,.671)
            d=N.tex(grn,uv,-1387,-114,'disp')
            if idx==g.rock:
                q=N.gray(tex,-988,934)
                color=N.ramp(q,[(.089,rgb('423F36')),(.39,rgb('898D75')),(.621,rgb('ABA89A'))],-587,896)
                r0=N.ramp(f,[(.334,rgb('454F2C')),(.59,(1,1,1))],-866,376)
                chan(N.mix(color,r0,.741,-69,617,'MULTIPLY'),'Base Color')
                chan(.528,'Roughness')
            elif idx==g.lawn:
                # A summer verge, unlike the swept earth in the court. Hold the colour over
                # several metre scales while retaining the same close-range forest-floor maps.
                broad=N.noise(local,.0452,5.71,-1684,1284,.683,.35)
                edge=N.noise(local,.287,4.321,-1497,1599,.64,.214)
                field=N.mix(broad,edge,.354,-1072,1345)
                dye=N.ramp(N.gray(field,-849,1339),[(.255,rgb('273625')),(.431,rgb('445531')),(.571,rgb('627042')),(.728,rgb('96895E'))],-601,1356,'林缘草色')
                grain=N.ramp(N.gray(tex,-994,853),[(.015,(.371,.392,.351)),(.117,(.841,.863,.772)),(.324,(1.368,1.347,1.307))],-625,913,'疏密')
                chan(N.mix(dye,grain,.67,-125,953,'MULTIPLY'),'Base Color')
                chan(.879,'Roughness')
            elif idx in (g.walk_clay,g.soil_dark):
                # Aggregate and local compaction are distinct from the long colour drift.
                walk=idx==g.walk_clay
                shift=N.noise(local,.181 if walk else .372,4.85,-1499,1294,.621,.426)
                dry=N.ramp(shift,[(.286,tint(.706 if walk else .428)),(.514,tint(.989 if walk else .783)),(.727,tint(1.222))],-847,1451,'干湿与踩踏')
                soil=N.mix(tex,dry,.454 if walk else .686,-542,975)
                grit=N.ramp(f,[(.221,.62),(.47,.91),(.715,1.165)],-816,391,'细砾')
                chan(N.mix(soil,grit,.478,-117,867,'MULTIPLY'),'Base Color')
                chan(N.mapped(f,.642,.928,-281,221,(.2,.79)),'Roughness')
            else:chan(N.mix(tex,(*c,1),.28,-561,759),'Base Color')
            chan(N.bump(d,-239,-224,.116 if idx==g.rock else .072,.72),'Normal')
        elif cat==7:
            water_material(N,out,p,idx,local,world)
        elif cat==8:
            vec=N.vv(local,(.672,.552,1.425),-1631,881)
            tex=N.tex('wood_table',vec,-1249,815)
            gr=N.gray(tex,-914,873)
            chan(N.ramp(gr,[(.018,tint(.368)),(.18,tint(1.386))],-621,829),'Base Color')
            chan(.156,'Coat Weight');chan(.232,'Coat Roughness')
            f=N.tex('wood_table',vec,-1249,119,'rough')
            chan(N.mapped(f,.302,.672,-601,162,(.19,.814)),'Roughness')
            chan(N.bump(gr,-211,-95,.0048,.244),'Normal')
        elif cat==9:
            p.location=(73,380)
            inf=N.nd('ObjectInfo',-1448,747)
            variety=N.ramp(inf.outputs['Random'],[(0.,(.524,.694,.611)),(.51,(1.,1.,1.)),(1.,(1.36,1.172,.842))],-936,771)
            col=N.mix((*c,1),variety,.854,-417,628,'MULTIPLY')
            chan(col,'Base Color');chan(.648,'Roughness');chan(.25,'Specular IOR Level')
            tr=N.nd('BsdfTranslucent',191,-343)
            N.link(col,tr.inputs[0]);N.link(N.shader(p.outputs[0],tr.outputs[0],.242,678,371),out.inputs[0])

def water_material(N,out,p,idx,local,world):
    pond=idx==getattr(g,'pond',-1);pool=idx==g.water
    spray=idx in (g.jet,getattr(g,'drop',-1),getattr(g,'film',-1))
    cloud=idx in (g.foam,getattr(g,'lace',-1))
    def setv(name,v):N.plug(v,p.inputs[name])
    p.location=(49,331)
    setv('IOR',1.333)
    setv('Transmission Weight',.987 if pond or pool else .962 if spray else .712)
    setv('Base Color',(.968,.992,.986,1) if not cloud else (.886,.951,.962,1))
    setv('Roughness',.031 if pond or pool else .055 if spray else .202)
    setv('Metallic',0.)
    if pond or pool:
        uv=N.vv(world,(1.932,.943,1),-1612,774)
        flow='frame*0.0117' if pond else 'frame*0.014'
        n=N.noise(uv,1.867 if pond else 4.15,2.46,-1211,832,.563,.287,flow)
        m=N.noise(world,8.853,2.6,-1204,358,.537,.244,'frame*0.0319')
        b=N.mix(n,m,.275,-843,617)
        norm=N.bump(b,-461,42,.043 if pond else .029,.626 if pond else .368)
        if pond:
            height,_=capillary(N,world,-2089,-664)
            norm=N.bump(height,-315,-287,.0292,.557,norm=norm)
        setv('Normal',norm)
        setv('Coat Weight',.019)
    elif spray:
        q=N.noise(local,68.86,1.64,-1214,339,.556,.125,'frame*.293')
        if idx==g.jet:
            norm=N.bump(q,-589,213,.0136,.563)
            f=N.noise(local,166.61,1.379,-1239,-119,.519,.163,'frame*.1851')
            norm=N.bump(f,-348,-23,.0034,.361,norm=norm)
            setv('Transmission Weight',.939);setv('Roughness',.064)
        else:norm=N.bump(q,-475,173,.0104,.426)
        setv('Normal',norm)
    if idx==getattr(g,'drop',-1):
        # Small air inclusions become visible when viewed along the sun.
        setv('Transmission Weight',.808);setv('Roughness',.093)
    if cloud:
        setv('Emission Color',(.611,.814,.821,1));setv('Emission Strength',.034)
    if idx==getattr(g,'aerated',-1):
        q=N.noise(local,82.73,2.361,-1154,276,.624,.327,'frame*.18823')
        setv('Normal',N.bump(q,-426,83,.01043,.754))
        setv('Transmission Weight',N.mapped(q,.191,.878,-491,334,(.217,.694)))
        setv('Base Color',(.778,.865,.839,1.))
        setv('Roughness',.264)
    if pond:
        vol=N.nd('VolumeAbsorption',551,-419,'水深吸收')
        vol.inputs['Color'].default_value=(.132,.485,.524,1)
        vol.inputs['Density'].default_value=.571
        N.link(vol.outputs[0],out.inputs['Volume'])
    path=N.nd('LightPath',-273,1029)
    tr=N.nd('BsdfTransparent',66,-419)
    tr.inputs[0].default_value=(.751,.907,.931,1) if pond else (.871,.952,.954,1)
    # Keep caustics possible on the main water surface, approximate non-camera shadow for small droplets.
    if pond:
        N.link(p.outputs[0],out.inputs[0])
    else:
        N.link(N.shader(p.outputs[0],tr.outputs[0],path.outputs['Is Shadow Ray'],696,435),out.inputs[0])
def lighting(g,light=4.98,sky=1.092,rotation=0.):
    s=g.s
    w=bpy.data.worlds.new('乾隆西苑　|　晴昼');s.world=w
    if not w.node_tree:w.use_nodes=True
    w.node_tree.nodes.clear()
    N=Nodes(w.node_tree)
    tex=N.nd('TexCoord',-1320,247);map=N.nd('Mapping',-1086,333)
    map.inputs['Rotation'].default_value[2]=rotation
    N.link(tex.outputs['Generated'],map.inputs['Vector'])
    hdr=N.nd('TexEnvironment',-821,407,'实拍天空 · 仅云层')
    hdr.image=fetch('kloofendal_48d_partly_cloudy_puresky*hdr')
    N.link(map.outputs['Vector'],hdr.inputs['Vector'])
    # Separate solar disc and soft sky. Prevent a second, over-sampled shadow.
    soft=N.vv(hdr.outputs[0],(6.,6.,6.),-459,119,'MINIMUM')
    hard=N.vv(hdr.outputs[0],(39.,39.,39.),-460,469,'MINIMUM')
    path=N.nd('LightPath',-408,952)
    choose=N.fn('MAXIMUM',path.outputs['Is Camera Ray'],path.outputs['Is Glossy Ray'],-117,688)
    col=N.mix(soft,hard,choose,71,399)
    skybg=N.nd('Background',342,325);N.plug(col,skybg.inputs[0]);skybg.inputs[1].default_value=sky
    out=N.nd('OutputWorld',616,334);N.link(skybg.outputs[0],out.inputs[0])
    w.cycles.sampling_method='AUTOMATIC';w.cycles.sample_map_resolution=768
    g.group('L01　天光与空气')
    sun=bpy.data.lights.new('西南 · 日轮','SUN');sun.energy=light;sun.angle=.0281
    sun.color=(1,.881,.726)
    ob=bpy.data.objects.new(sun.name,sun);g.col.objects.link(ob)
    az=math.radians(-34.19)-rotation;alt=math.radians(47.9)
    pos=Vector((math.cos(alt)*math.cos(az),math.cos(alt)*math.sin(az),math.sin(alt)))
    ob.rotation_euler=(-pos).to_track_quat('-Z','Y').to_euler();ob.location=pos*48
    sun.cycles.is_caustics_light=True
    for o in s.objects:
        if o.type!='MESH':continue
        if o.name.startswith('池体') or o.name.startswith('映波'):o.cycles.is_caustics_caster=True
        if o.name.startswith('砌池') or o.name.startswith('三折弧岸'):o.cycles.is_caustics_receiver=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.36
    s.cycles.sample_clamp_direct=18;s.cycles.sample_clamp_indirect=6.4
    s.cycles.max_bounces=6;s.cycles.transmission_bounces=5;s.cycles.transparent_max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
    s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=True
    s.cycles.blur_glossy=.659
