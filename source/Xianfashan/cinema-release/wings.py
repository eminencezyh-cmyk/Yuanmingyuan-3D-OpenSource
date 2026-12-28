"""Add the reverse face of the ten scenic wings. Carpentry is an interpretive detail.
The front faces, wall widths, perspective taper and the packed painting are left in place.
"""
from math import *
import random
from bisect import bisect
import bpy
import layout as L
import craft as C
from craft import Batch
from mathutils import Vector

F=.068
PARENT='06　湖东 · 线法画'
GROUP='画六　景墙背架 · 推拟'

def angled(b,x,y0,z0,y1,z1,thick,deep,key):
    y=(y0+y1)/2;z=(z0+z1)/2
    t=atan2(z1-z0,y1-y0);ix=len(b.v)
    b.box(x,0,0,thick,hypot(y1-y0,z1-z0),deep,key)
    for k in range(ix,len(b.v)):
        a,u,v=b.v[k]
        b.v[k]=(a,y+u*cos(t)-v*sin(t),z+u*sin(t)+v*cos(t))

def bar_xz(b,x0,z0,x1,z1,y,p,t,key):
    cx=(x0+x1)*.5;cz=(z0+z1)*.5
    a=atan2(z1-z0,x1-x0);j=len(b.v)
    b.box(0,y,0,hypot(z1-z0,x1-x0),p,t,key)
    for k in range(j,len(b.v)):
        x,u,z=b.v[k];b.v[k]=(cx+x*cos(a)-z*sin(a),u,cz+x*sin(a)+z*cos(a))

def brace(s):
    u=s['u'];c=-s['v'];row=s['row'];w=s['size'];h=s['height'];k=h/7.
    depth=s['depth'];wall=h*.758;low=.35*k;top=wall-.25*k;r=s['row']
    name=('北' if c<0 else '南')+' · '+str(r)
    n=max(3,round(w/(2.18*k)))
    b=Batch();metal=Batch()
    a=w/2-.389*k;step=2*a/n
    # Longitudinal ties, a field of planks and alternating diagonal wind braces.
    for z,t in [(low,.17),(.489*wall,.147),(top,.181)]:
        b.box(0,.10*k,z,w-.553*k,.146*k,t*k,'wood',.008*k,2)
    for i in range(n):
        x0=-a+i*step;x1=x0+step
        # Two mortise-and-tenon braces instead of a solid back wall.
        if i%2:x0,x1=x1,x0
        bar_xz(b,x0,low,x1,wall*.489,.12*k,.091*k,.104*k,'wood')
        bar_xz(b,x1,wall*.489,x0,top,.12*k,.091*k,.104*k,'wood')
    for i in range(n+1):
        x=-a+i*step
        inland=(i==0 and c>0)or (i==n and c<0)
        b.box(x,.176*k,wall*.504,.183*k,.173*k,wall-.161*k,'wood',.009*k,2)
        b.box(x,.211*k,.136*k,.306*k,.362*k,.245*k,'foot',.021*k,2)
        end=min(1.43 if row==6 else 2.23,1.92*k)
        if (i in [0,n] or i%2==0 or (inland==False and i==1 and n>=3)) and not inland:
            zhi=wall-.599*k
            # Footstones stand on the 3D base, with a bearing shoe cut into the foot.
            b.box(x,end,.082*k,.484*k,.607*k,.258*k,'foot',.022*k,2)
            b.box(x,end,.243*k,.373*k,.456*k,.078*k,'shadow',.012*k,2)
            b.box(x,(end+.198*k)/2,.309*k,.151*k,end+.086*k,.108*k,'wood')
            angled(b,x,.25*k,zhi,end,.241*k,.164*k,.173*k,'wood')
            for part in (.051,.939):
                y0=.25*k+(end-.25*k)*part;z0=zhi+(.241*k-zhi)*part
                y1=.25*k+(end-.25*k)*(part+.029);z1=zhi+(.241*k-zhi)*(part+.029)
                angled(metal,x,y0,z0,y1,z1,.183*k,.191*k,'iron')
                metal.pipe([(x-.106*k,y0,z0),(x+.106*k,y0,z0)],.024*k,'bronze',8)
            b.box(x,.223*k,zhi+.051*k,.222*k,.221*k,.195*k,'wood',.011*k,2)
        for z in [low,.489*wall,top]:
            metal.box(x,.286*k,z,.196*k,.02*k,.162*k,'iron')
            for dx in (-.052,.052):
                metal.pipe([(x+dx*k,.282*k,z),(x+dx*k,.321*k,z)],.018*k,'bronze',9)
    o=b.flush('背架 '+name+' · 穿枋与斜撑',GROUP,(c,u+.5*depth,F),bevel=.006*k,segments=2,weighted=False)
    o['构造说明']='按正面现有景墙尺寸整理的承托示意。具体木作无实测依据。'
    metal.flush('背架 '+name+' · 抱箍与穿销',GROUP,(c,u+.5*depth,F),bevel=.002*k,segments=2,weighted=False)
    return n+1

def reverse():
    # Use the actual piecewise linear ridge in the historical-study master, not a new approximation of the view.
    o=bpy.data.objects['线法画 · 远山街口的透视画']
    points=sorted((p.co.x,p.co.z) for p in o.data.vertices if p.co.z>F+.12)
    def at(x):
        i=min(len(points)-1,max(1,bisect(points,(x,1e7))))
        a,z=points[i-1];b,h=points[i]
        return z+(x-a)*(h-z)/(b-a)
    b=Batch();peg=Batch()
    l=points[0][0]+.018;r=points[-1][0]-.018
    random.seed(180037)
    x=l
    while x<r-.001:
        xx=min(x+random.uniform(.201,.337),r)
        if r-xx<.094:xx=r
        y=L.BACK-.619
        a=x+.0012;c=xx-.0012
        shell=[(a,F+.77),(c,F+.77),(c,at(c)-.027)]
        shell.extend((p,q-.027)for p,q in reversed(points)if a+.0001<p<c-.0001)
        shell.append((a,at(a)-.027))
        # Continuous dark timbers mask the second side of the UV-painted silhouette.
        b.front(shell,y+.061,.044,'plank')
        x=xx
    for i in range(-12,13,2):
        for h in (1.196,2.044,2.877):
            peg.box(i,y+.268,h,.196,.034,.141,'iron')
            peg.pipe([(i,y+.264,h),(i,y+.317,h)],.029,'bronze',9)
        # Cap over the raking shore. A timber collar on the top fastening.
        if at(i)>1.58:
            b.box(i,y+.183,at(i)-.396,.194,.199,.194,'wood',.018,3)
    o=b.flush('山景画屏 · 榫合背板',GROUP,bevel=.0019,segments=2,weighted=False)
    peg.flush('山景画屏 · 横枋穿销',GROUP,bevel=.002,segments=2,weighted=False)
    o['构造说明']='随画面山脊截出的背板。材质与接缝为构造推拟。'

def build():
    C.layer(GROUP,PARENT)
    for key,old,name,color,metal,rough in [('iron','bronze','金03　手锻包铁',(.103,.074,.051,1),.65,.57),
                                         ('plank','wood','木04　画屏背板',(.24,.126,.064,1),0.,.68)]:
        ma=C.PACK[old].copy();ma.name=name
        bs=next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        ma.diffuse_color=color;bs.inputs['Metallic'].default_value=metal
        x=bs.inputs['Base Color'];n=ma.node_tree.nodes.new('ShaderNodeMixRGB');n.blend_type='MIX';n.label='旧木与包铁'
        n.location=(bs.location.x-316,bs.location.y+456)
        n.inputs[2].default_value=color;n.inputs[0].default_value=.76 if metal else .518
        ma.node_tree.links.new(x.links[0].from_socket,n.inputs[1]);ma.node_tree.links.new(n.outputs[0],x)
        r=bs.inputs['Roughness']
        if r.is_linked:ma.node_tree.links.remove(r.links[0])
        r.default_value=rough
        C.PACK[key]=ma
    studs=[brace(s)for s in L.town_placements()if s['row']>1]
    assert len(studs)==10
    reverse()
    return sum(studs)
