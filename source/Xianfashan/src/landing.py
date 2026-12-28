"""Varying-width radial joints, sun-darkened toes, and damp limestone along both ends of Fanghe."""
from math import *
import numpy as np
import random
import craft as C
from craft import Batch,res
import palette as P
from layout import WATER_Z as LEVEL
def damp(index):
    key='shore'+str(index)
    m,g,b,o=P.start('河岸　房山石色 · 潮痕 '+str(index+1),key,['bcae91','b9b4a4','c6bca5'][index],.56,.0)
    if C.MODE=='sketch':return key
    p=g.node('NewGeometry',-1930,61,'场地高度').outputs['Position']
    v=g.times(p,(.581,.632,.96),-1680,539)
    grains=g.photo(v,'worn_rock_natural_01_diff_2k.jpg',-1485,737)
    pores=g.photo(v,'worn_rock_natural_01_disp_1k.jpg',-1471,367,'Non-Color')
    wetbase=g.photo(v,'rock_pitted_mossy_diff_2k.jpg',-1472,21)
    geo=g.times(p,(1.91,1.73,4.77),-1680,-525)
    stain=g.noise(geo,2.66,4.91,-1423,-521,.69,.81).outputs[0]
    dust=g.noise(p,33.,4.7,-1483,-992,.685).outputs[0]
    tooth=g.noise(p,233.,2.,-1246,-1317,.576).outputs[0]
    tone=g.ramp(stain,[(.238,'7d7868'),(.491,['c5b699','cebfad','cabda6'][index]),(.782,'efe8cd')],-1045,720)
    dry=g.mix(tone,grains,.384,-719,708,'MULTIPLY','密实的石面')
    grain=g.ramp(dust,[(.24,(.276,.304,.21,1)),(.46,(.896,.885,.79,1)),(.74,(1.739,1.707,1.682,1))],-814,1093)
    dry=g.mix(dry,grain,.484,-481,798,'MULTIPLY')
    sep=g.node('SeparateXYZ',-1445,-329);g.hook(p,sep.inputs[0])
    band=g.node('Math',-1150,-390,'洇湿的石缝');band.operation='MULTIPLY_ADD'
    for t,s in enumerate([stain,.183,sep.outputs['Z']]):g.hook(s,band.inputs[t])
    rim=g.node('Math',-922,-411,'与水面的距离');rim.operation='ADD'
    g.hook(band.outputs[0],rim.inputs[0]);rim.inputs[1].default_value=-LEVEL-.093
    wash=g.ramp(rim.outputs[0],[(0.,(.426,.426,.426,1)),(.039,(.296,)*3+(1,)),(.104,(.861,)*3+(1,)),(.209,(.676,)*3+(1,)),(.411,(.102,)*3+(1,)),(.789,(.026,)*3+(1,))],-689,26)
    moss=g.mix(wetbase,(.429,.507,.298,1),.886,-752,405,'MULTIPLY')
    wash0=g.mix(dry,moss,wash,-312,534,'MIX','石笋上的生苔和水线')
    wet=g.ramp(rim.outputs[0],[(0.,(.23,.293,.246,1)),(.081,(.393,.431,.39,1)),(.164,(.617,.587,.568,1)),(.383,(.862,.866,.837,1)),(.687,(1.,1.,1.,1))],-396,77)
    out=g.mix(wash0,wet,.812,39,605,'MULTIPLY')
    # Damp stone catches a thin secondary highlight. Leave the dry upper flights granular.
    rough=g.ramp(rim.outputs[0],[(0.,(.167,)*3+(1,)),(.144,(.244,)*3+(1,)),(.303,(.474,)*3+(1,)),(.636,(.653,)*3+(1,))],-304,-274)
    coat=g.ramp(rim.outputs[0],[(0.,(.61,)*3+(1,)),(.027,(.766,)*3+(1,)),(.2,(.177,)*3+(1,)),(.437,(.019,)*3+(1,))],-311,-733)
    micro=g.ramp(tooth,[(.351,(.351,)*3+(1,)),(.602,(.927,)*3+(1,))],-703,-988)
    spec=g.mix(rough,micro,.418,67,-252,'MULTIPLY')
    g.hook(out,b.inputs['Base Color']);g.hook(spec,b.inputs['Roughness'])
    g.hook(coat,b.inputs['Coat Weight']);b.inputs['Coat Roughness'].default_value=.203
    b.inputs['Specular IOR Level'].default_value=.328
    n=g.bump(pores,.617,.0052,101,-604)
    n=g.bump(dust,.507,.0049,346,-499,n)
    n=g.bump(tooth,.619,.00093,562,-378,n);g.hook(n,b.inputs['Normal'])
    return key
def plan(length,reach,a):
    return (length*.5*cos(a),reach*max(0.,sin(a))**.637)
def steps(west,east,bank):
    keys=[damp(t)for t in range(3)]
    r=random.Random(11207)
    core=Batch();ledge=Batch();crown=Batch();n=0
    for j in range(10):
        w=8.69+1.054*j;reach=1.288+.389*j
        T=.056-j*.144
        # A solid, slightly receding continuous backing, under individually bevelled blocks.
        def radius(d,t):return plan(w+d*1.62,reach+d,t)
        points=[radius(-.051,t*pi/res(268,92))for t in range(res(268,92)+1)]
        core.plan([(-.5*w,-.33),(.5*w,-.33)]+points,T-.347,.292,'joint')
        count=round(w*1.191/.964)
        u=np.linspace(0.,pi,1025,dtype='d')
        path=np.asarray([radius(.016,t)for t in u])
        dist=np.r_[0.,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
        length=dist[-1]
        def arc(d):return float(np.interp(d,dist,u))
        cuts=[0.]+[length*(i+(-.385 if j%2 else .043)+r.uniform(-.089,.087))/count for i in range(1,count)]+[length]
        for start,end in zip(cuts[:-1],cuts[1:]):
            n+=1
            shade=r.choices(keys,[41,19,40])[0]
            level=T+r.uniform(-.0019,.0007)
            top=r.uniform(.024,.042)
            for b,joint,d,z,h in [(crown,.0043,top,level-.075,.071),(ledge,.005,-.006,T-.222,.149)]:
                a=arc(start+joint);e=arc(end-joint)
                N=max(3,res(round((e-a)*105),3))
                angles=[a+(e-a)*k/N for k in range(N+1)]
                row=[radius(d,t)for t in angles]
                row+=[radius(-(.527 if j else .821),t)for t in reversed(angles)]
                b.plan(row,z,h,shade)
    for part,name,radius in [(core,'曲阶 · 卧底与灰缝',.003),(ledge,'曲阶 · 立面分石',.0049),(crown,'曲阶 · 错缝压沿石',.0087)]:
        o=part.flush(name+' 西岸',bank,(0.,west,0),bevel=radius,segments=3)
        if part!=core:o['分块']=n
        o['踏步数']=10
        C.copy(o,bank,name+' 东岸',(0.,east,0),pi)
    b=Batch()
    for y in [west,east]:
        b.box(0,y,-.128,9.17,1.3,.369,'stone')
        b.box(0,y,-.341,9.83,1.35,.157,'foot')
    b.flush('登岸平台 · 压边',bank,bevel=.013)
    C.step('Cut-stone landings',individual_blocks_per_side=n*2,rises=10)
