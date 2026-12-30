from math import *
from mathutils import Vector
import bpy,craft as C
from palette import Net,srgb,load_picture
from craft import SC
def light(name,p,target,power,size,col,typ='AREA'):
    l=bpy.data.lights.new(name,typ)
    l.energy=power;l.color=srgb(col)[:3]
    if typ=='AREA':l.shape='DISK';l.size=size
    if typ=='SUN':l.angle=radians(size)
    o=bpy.data.objects.new(name,l);C.layer('08　天光 · 早春').objects.link(o);C.place(o,p)
    o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if typ=='AREA':o.visible_glossy=False
    return o
def build():
    w=bpy.data.worlds.new('朝日 · 天幕与天光');SC.world=w
    g=Net(w)
    vec=g.node('TexCoord',-1117,210).outputs['Generated']
    n=g.node('Mapping',-909,236);n.inputs['Rotation'].default_value=(0,.026,-1.34);g.hook(vec,n.inputs[0])
    im=g.node('TexEnvironment',-644,246)
    im.image=load_picture('kloofendal_48d_partly_cloudy_puresky_4k.hdr','Linear Rec.709')
    g.hook(n.outputs[0],im.inputs[0])
    # Separate the hard key from the sky so the courtyard has one set of shadows.
    clip=g.node('VectorMath',-357,252);clip.operation='MINIMUM';g.hook(im.outputs[0],clip.inputs[0]);clip.inputs[1].default_value=(5.1,5.01,4.88)
    tint=g.times(clip.outputs[0],(.919,.968,1.123),-157,245)
    bg=g.node('Background',81,238);g.hook(tint,bg.inputs[0]);bg.inputs[1].default_value=1.06
    g.hook(bg.outputs[0],g.node('OutputWorld',328,238).inputs[0])
    light('晨光 · 花叶剪影',(38,33,29),(0,0,0),4.26,1.69,'ffddad','SUN')
    light('庭前天光 · 漫反射',(-7,-15.5,14),(0,-5,4.6),2420,14.9,'ffefda')
    light('西庭 · 石面返照',(5.9,-13.7,2.9),(0,-5,6.3),758,7.,'ffddb2')
    for s in (-1,1):
        light('铜网 · 天井',(s*4.89,-1.05,6.21),(s*4.99,-1.58,0),344,3.94,'daeaff')
        light('石窟 · 借光',(s*3.65,-3.28,2.68),(s*4.91,-1.86,.52),78,1.55,'fff0cf')
    light('涵洞 · 漫射',(0,0,5.1),(0,0,0),98,2.4,'ffecc5')
    light('东桥 · 澄光',(-6.21,13,9),(0,6,4),1224,9,'ffe3bd')
