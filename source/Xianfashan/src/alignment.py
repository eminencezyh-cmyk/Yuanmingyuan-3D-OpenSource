"""Compare the selected film perspectives with the annotated copper plates.
Do not stretch the images or optimize a camera against the comparison points. The drawings
also guided these proportions, so the differences only describe the chosen interpretation.
"""
from math import *
from pathlib import Path
import layout as L
import camera_book as C
from evidence import DOC,read,write
def sub(x,y):return tuple(a-b for a,b in zip(x,y))
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def cross(x,y):return tuple(x[i%3]*y[(i+1)%3]-x[(i+1)%3]*y[i%3]for i in [1,2,3])
def unit(x):return tuple(a/hypot(*x)for a in x)
def uv(s,f,p):
    m=C.shot_pose(s,f);e=m['eye']
    d=unit(sub(m['target'],e))
    u=unit(cross(d,(0.,0.,1.)));w=unit(cross(u,d))
    a=sub(p,e);z=dot(a,d);assert z>0.
    k=s['lens']/36./z
    return [round(.5+dot(a,u)*k,7),round(.5-16./9*dot(a,w)*k,7)]
def points():
    W=L.W_GATE;E=L.E_GATE;P=L.PAV
    # Width and aperture axes are the nominal masonry envelopes, without a projecting wreath.
    p=lambda s:[(-s['span']*.5,s['axis']-s['depth']*.5,s['head']), (s['span']*.5,s['axis']-s['depth']*.5,s['head']),
                 (-s['width']*.5,s['axis']-s['depth']*.5,s['head']*.529), (s['width']*.5,s['axis']-s['depth']*.5,s['head']*.529)]
    w=p(W)+[(0.,L.WEST-.617,W['crown']),(0.,L.WEST-W['depth']*.5,.044)]
    # The gate and the irregular return are in different depth planes.
    e=p(E)+[(-E['offset'],L.EAST,E['crown']),(0.,L.EAST-E['depth']*.5,.044)]
    e[:2]=[(-13.42,L.EAST-2.54,7.873),(13.42,L.EAST-2.54,7.873)]
    g=[(-P['eaves']*.5,0.,P['floor']+4.48),(P['eaves']*.5,0.,P['floor']+4.48),
       (-P['door']*.5,-2.9,P['floor']+1.4),(P['door']*.5,-2.9,P['floor']+1.4),
       (0.,0.,L.DOME),(0.,-3.19,P['floor'])]
    center=L.FAC_IN[0]+11*L.CHI/2
    w0=center+2.8315
    t=[(-w0,L.TOWN-1.34,6.608),(w0,L.TOWN-1.34,6.608),(-center-.957,L.TOWN-.96,4.289),(-center+.957,L.TOWN-.96,4.289),
       (-center,L.TOWN,9.17),(-center,L.TOWN-.96,.068)]
    return [(1,w,'西门外轮廓','中券','门冠高度和中央净宽来自同一幅版画。铜版图里两侧的整形树成行，建筑外翼比图中占画面更宽。'),
            (5,g,'亭下檐','西面入口','坡地和树木会挡住台基。亭的檐宽用对边距离读，角脊另有出挑。'),
            (13,e,'东门转角','中券','翼墙向前折出。取的是外角，不含柱饰和屋檐向外伸出的部分。'),
            (18,t,'双门总阔','北侧洞门','把近处两座洞门合在一起读宽，再量一座门的洞口与高度。远处布景按透视逐层收小。')]
def make():
    out=[];shots=C.plan();source=read(DOC/'reference_manifest.json')['plates']
    for data,(cam,objects,width,opening,notes)in zip(source,points()):
        s=shots[cam-1]
        src=[[round(x/data['width'],7),round(y/data['height'],7)]for x,y in data['landmarks_in_source_px']]
        dst=[uv(s,s['mid'],p)for p in objects]
        assert all(0.<=x<=1. and 0.<=y<=1. for x,y in src+dst)
        def dimensions(a,aspect):
            full=a[1][0]-a[0][0]
            return dict(frame_width=round(full,4),height_span=round((a[5][1]-a[4][1])/aspect/full,4),
                   opening_span=round((a[3][0]-a[2][0])/full,4))
        left=dimensions(src,data['width']/data['height']);right=dimensions(dst,16/9.)
        out.append(dict(plate=data['plate'],id=cam,title=data['label'],frame=s['mid'],reference=data['file'],
          reference_size=[data['width'],data['height']],semantic_pairs=[width,opening,'高度'],
          drawing=src,film=dst,xyz=objects,reference_ratios=left,render_ratios=right,notes=notes))
    return out
if __name__=='__main__':
    a=make();write(DOC/'alignment.json',dict(setup='将六个名义几何点按工程镜头投到画面。原图保留原纵横比，单位为相对画幅。',warning='比例参照过版画，不能作为独立测量精度。',views=a))
    for r in a:print(r['plate'],r['reference_ratios'],r['render_ratios'])
