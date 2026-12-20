"""Revise the stone palette at object scale. Preserve pore detail and dark wet joints.
Different degrees of weathering for fine carved robes, moulded marble and stones facing the water.
"""
import bpy,numpy as np
from rainlib import Graph,ma
def adjust(m,role):
    silk=role in ('robe','trim');exposed=role in ('basin','carve')
    name=m.name[:3];bank=role in ('bank','foot','wall','waterrock')
    # Retain rougher waterline material, avoid equally heavy mineral growth above and below it.
    w=1. if silk else .746 if exposed else .533 if role=='stone' else .197
    if name in ('01e','01f'):w*=.211
    g=Graph(m.node_tree,2536,-8730)
    p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED');x=p.inputs
    before=list(g.t.nodes)
    for n in before:
        if n.type=='BUMP':
            broad=n.inputs['Distance'].default_value>.0035
            if n.label in ['湿面晶粒','细晶粒','湿面微折']:k=.114
            elif n.label in ['石面剥蚀','阴角矿皮','石皮点刻','小潭与干湿过渡']:k=.566
            else:k=.461 if broad else .229
            n.inputs['Strength'].default_value*=1.-w*k
        if n.type=='MIX' and n.label in ['细小矿点','矿粒离散','散生薄苔','青苔与泛碱','凿口与矿斑','水痕顺坡','顺势淋痕','浅石筋','雨水洇开']:
            reduce={'细小矿点':.22,'矿粒离散':.42,'散生薄苔':.388,'青苔与泛碱':.58,'凿口与矿斑':.525,
                    '水痕顺坡':.442,'顺势淋痕':.113,'浅石筋':.074,'雨水洇开':.146}[n.label]
            g.set(n.inputs[0],g.times(g.get(n.inputs[0]),1.-w*reduce))
    at=g.pos();slab=g.noise(g.vec('MULTIPLY',at,(.756,.875,1.134)),3.631,4.413,.417)
    stone=g.mix((.187,.186,.178,1.),(.479,.454,.407,1.),g.invlerp(slab,.316,.671))
    tone=g.mix(g.get(x['Base Color']),stone,.125*w if name in ['01a','01h','01i','01b']else .043*w,'MIX','石髓偏暖')
    mul=(1.-.201*w,1.-.221*w,1.-.232*w,1.)
    g.set(x['Base Color'],g.mix(tone,mul,1.,'MULTIPLY','雕刻面压低矿斑反差'))
    if silk or exposed:
        # Water breaks around the shoulder. The polished sides of folds stay drier.
        geo=g.node('NewGeometry','受雨侧');z=g.node('SeparateXYZ');g.set(z.inputs[0],geo.outputs['Normal'])
        n=g.noise(g.vec('MULTIPLY',at,(1.176,1.071,.288)),48.2,3.14,.368)
        damp=g.invlerp(g.plus(g.times(n,.756),g.times(z.outputs[2],.48)),.318,.786)
        h=g.plus(g.times(g.get(x['Coat Weight']),.74),g.times(.257,damp))
        g.set(x['Coat Weight'],h)
        g.set(x['Coat Roughness'],g.plus(.024,g.times(g.get(x['Coat Roughness']),.823)))
    return round(w,3)

def apply(s,new,root):
    stats={}
    for m in list(bpy.data.materials):
        if '雨中石作'in m.name and m.get('石作分区'):
            stats[m.name]=adjust(m,m['石作分区'])
    assert len(stats)>=16,len(stats)
    return dict(regions=len(stats),strength=stats)
