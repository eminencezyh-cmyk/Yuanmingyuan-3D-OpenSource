"""Dashuifa: the stag at bay, ten hounds and two larger curled-tail creatures.

The public build(g) works with the scene's common mesh collector.  It returns
world-space spout centres in the same order as hunt_layout.card().
"""
from math import pi,tau,sin,cos
import numpy as np
from hunt_mesh import Cast,X,Y,Z,vec,arc
from hunt_layout import card,stations
import hunt_bodies
import hunt_face
import hunt_stag
import hunt_canine

def footing(at):
    """Submerged masonry capped with a naturally dressed stone outcrop.

    Keep the bearing patch level under every hoof / hind pad. The sides of
    the bedrock step and fold into the pool rather than floating on it.
    """
    g=at.g;st=at.s
    scale=at.scale
    deer=st['kind']=='stag'
    floor=(-.52-st['origin'][2])/scale
    water=(.185-st['origin'][2])/scale
    base=-.05 if deer else -.418
    bx=1.022 if deer else .833;by=.509 if deer else (.465 if at.big else .407)
    def block(x,y,rx,ry,low,top,mat,r):
        edge=[[-rx+r,-ry],[rx-r,-ry],[rx,-ry+r],[rx,ry-r],[rx-r,ry],[-rx+r,ry],[-rx,ry-r],[-rx,-ry+r]]
        rows=[[(x+a*k,y+b*k,z) for a,b in edge] for k,z in ((.984,low),(1.,low+.021),(1.,top-.024),(.974,top))]
        at.skin(rows,mat,smooth=False)
    block(base,0,bx,by,floor,water-.085,g.grey,.058)
    block(base,0,bx+.017,by+.017,water-.117,water-.044,g.slate,.065)
    phase=at.phase
    n=57;a=np.arange(n)*tau/n
    u=np.cos(a);v=np.sin(a)
    noise=.069*np.sin(5*a+phase)+.048*np.sin(7*a-phase*.91)+.035*np.sin(9*a+.71)+.026*np.cos(17*a+phase)
    if deer:cx=.009;ax=.99;cy=0.;ay=.399
    else:
        feet=vec([p for p,t,s,ground in at.feet if ground])
        cx=feet[:,0].mean()+.057
        cy=feet[:,1].mean()
        ax=np.ptp(feet[:,0])*.5+.244
        ay=np.ptp(feet[:,1])*.5+.143
    rings=[]
    for i,(k,z) in enumerate(((.88,water-.15),(1.018,water-.074),(1.021,water-.007),(1.002,water+.039),
                              (.976,water+.113),(.89,water+.149),(.845,-.058),(.793,-.022),(.671,.003),(.436,.005),(.20,.005))):
        t=min(1,max(0,(i-2)/6));shift=1.-t
        x=base*shift+cx*t;y=cy*t
        rx=bx*k*1.09*shift+ax*t;ry=by*k*1.15*shift+ay*t
        if i>8:rx*=.58 if i==9 else .22;ry*=.61 if i==9 else .24
        ragged=noise*(1.-.78*t)+.021*shift*np.sin(13*a+1.3*i)
        if i>7:ragged*=.11
        x=x+np.sign(u)*abs(u)**(.68-.29*t)*rx*(1.+ragged)
        y=y+np.sign(v)*abs(v)**(.68-.29*t)*ry*(1.+ragged)
        z=z+shift*(.041*np.sin(3*a+phase)-.019*np.cos(8*a)+.013*np.sin(15*a+1.2*i))
        rings.append(np.column_stack((x,y,z)))
    at.skin(rings,g.rock)
    for j in range(8 if deer else 6):
        a=tau*j/(8 if deer else 6)+phase
        p=vec((base+bx*.81*cos(a),by*.871*sin(a),water-.009))
        length=at.r(.113,.269);width=at.r(.094,.175)
        main=vec((-sin(a),cos(a),0));out=vec((cos(a),sin(a),0))
        height=at.r(.056,.151)
        b,h=arc(14)
        shape=1.+.127*np.sin(np.arange(14)*3.6+phase)
        pts=[]
        for level,k in ((-1.,.68),(-.55,1),(.14,1.088),(.68,.839),(.894,.53),(.93,.145)):
            t=(b*length*shape)[:,None]*main+(h*width*shape)[:,None]*out
            vv=p+Z*level*height+k*t
            vv[:,2]+=b*.027*level+k*h*.021
            pts.append(vv)
        at.skin(pts,g.rock if j%3 else g.grey,flip=True)

def make(g,st):
    g.group(st['id']+'　'+st['name']+' · 猎狗逐鹿')
    g.frame(*st['origin'],st['yaw'])
    at=Cast(g,st)
    if st['kind']=='stag':hunt_bodies.buck(at)
    else:hunt_bodies.dog(at)
    def emit(label,parent=None):
        o=g.flush(st['id']+'　'+st['name']+' · '+label,center=st['origin'])
        if parent is not None and hasattr(o,'matrix_parent_inverse'):
            o.parent=parent
            # Each origin is the same load-bearing point. All sculpture
            # components are independently editable at zero local offset.
            o.location=(0.,0.,0.)
        return o
    footing(at)
    rock=emit('池底承砖与出水卧石')
    at.field.emit(at,g.copper)
    trunk=emit('铜铸身躯及头颈',rock)
    hunt_face.portrait(at);emit('眼睑、耳舟、鼻口及面刻',trunk)
    if at.deer:
        hunt_stag.crown(at);emit('八叉鹿角及角端铜眼',trunk)
        hunt_stag.cloven(at);hunt_stag.coat(at)
        emit('分蹄、短尾与斑纹',trunk)
    else:
        hunt_canine.decorate(at)
        emit('项圈、足爪与卷尾',trunk)
    g.frame()
    return card(st)
def build(g):
    return [make(g,st) for st in stations()]
