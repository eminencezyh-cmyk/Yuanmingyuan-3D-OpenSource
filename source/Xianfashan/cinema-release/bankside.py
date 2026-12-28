"""Low meadow at the base of the lake-side elms. The central stage and the quay remain clear."""
import numpy as np, bpy, random
from math import *
from cultivate import Grove
from planting import mesh
import groundcover as G
import craft as C
from craft import Batch
from carver import cord
from understorey import sticker,fern
from meadow import shadow
from surfaces import Nodes

def rootwork():
    state=np.random.default_rng(17740602)
    bark=bpy.data.materials['木03　老榆']
    oak=bpy.data.materials['木02　松柏皮']
    dark=bpy.data.materials['植　林下地被']
    grass=bpy.data.materials['植　庭坪和草穗 · 根尖渐变']
    C.PACK['elm']=bark
    zone='园八　画景门侧 · 榆根与荫草';C.layer(zone,G.GROUP)
    base=Batch()
    gr=Grove(state);cluster=Grove(state)
    for sign,xid in ((-1,406),(1,141)):
        o=bpy.data.objects['远林杂木 · '+str(xid)]
        x,y,z=o.location
        # Above-ground roots fade into the same turf that supports the higher trees.
        for i in range(8):
            a=2*pi*i/8+state.uniform(-.193,.193)
            r=state.uniform(.536,.988)
            def p(r,t,h):return (x+r*cos(t),y+r*sin(t),h)
            cord(base,[p(.078,a,state.uniform(.403,.677)),p(.186,a-.16,.139),p(.214+r*.432,a+.061,.018),p(r,a+.227,-.075)],state.uniform(.058,.098),'elm',14,.013,11)
        # Irregular patches. Keep the open earth at the edge of the paving.
        n=532
        xx=state.uniform(19.303,27.71,n);yy=state.uniform(245.461,281.0,n)
        k=np.sin(2.25*xx+.241*yy)+np.cos(.991*yy-xx*.794)+.651*np.sin(3.14*xx-.848*yy)
        m=(k>-.91)
        xx=xx[m]*sign;yy=yy[m]
        extra=state.normal(size=(56,2))*.738+np.array([x,y])
        u=np.concatenate((np.column_stack((xx,yy)),extra),axis=0)
        u=u[np.abs(u[:,0])>19.257]
        p=np.column_stack([u,np.full(len(u),-.033)])
        sticker(cluster,p,state.uniform(.685,1.14,len(u)))
        ix=state.uniform(0.,1.,len(u))<.057
        fern(cluster,p[ix],state.uniform(.767,1.22,len(p[ix])))
        cl=np.repeat(u,5,axis=0)+state.normal(0,.208,(5*len(u),2))
        cl=cl[(np.abs(cl[:,0])>19.202)&(cl[:,1]>245.453)]
        G.lawn_grass(gr,cl,np.full(len(cl),-.026),state.uniform(.104,.295,len(cl)),'slope')
    for o,title,b in ((gr,'湖东 · 夹道新草',dark),(cluster,'湖东 · 树下小蕨',oak)):
        me=mesh(shadow(o.finish()),title,b,grass)
        G.place_patch(me,(0,0,0),0,1,zone,title)
    base.flush('榆树两株 · 露根',zone)
    # High-frequency fibrous shadows on projected real bark, shared across the garden.
    for ma in (bark,oak):
        g=Nodes(ma)
        coord=g.make('NewGeometry','树皮纹理',-10,182)
        uv=g.make('VectorMath','树干纵纹',187,291);uv.operation='MULTIPLY'
        g.apply(coord.outputs['Position'],uv.inputs[0]);uv.inputs[1].default_value=(1.,1.,.163)
        line=g.grain(uv.outputs[0],32.,3.57,433,297,'栓皮裂口')
        hue=g.ramp(line,[(.224,(.109,.097,.081)),(.362,(.32,.276,.227)),(.591,(.786,.741,.693)),(.764,(1.238,1.21,1.174))],649,225,'树皮受光')
        g.apply(g.mul(g.get(g.old),hue,.754,910,189,'老树皮'),g.old)
        bump=g.make('Bump','细裂的纹路',827,-188)
        g.apply(g.get(g.bs.inputs['Normal']),bump.inputs['Normal']);g.apply(hue,bump.inputs['Height'])
        bump.inputs['Distance'].default_value=.00912;bump.inputs['Strength'].default_value=.48
        g.apply(bump.outputs[0],g.bs.inputs['Normal'])
    return len(base.f)
