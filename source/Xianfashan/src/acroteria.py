"""Roof ornaments interpreted from plate XVIII: a curled upper hip, paired feather volutes below."""
from math import *
import numpy as np
import bpy
import craft as C
from craft import Batch,res,curve
from carver import leaf,scroll,cord,flower
from tiles import medallion
from evidence import read,sha
import palette as P
def cloud(b,curve0,r,material,tip=None,n=19):
    pts=curve(curve0,res(n,9))
    if tip is None:tip=r*.67
    radii=[r+(tip-r)*(j/(len(pts)-1))**.819 for j in range(len(pts))]
    b.pipe(pts,radii,material,11)
    b.bead(*pts[-1],tip*1.03,material,n=14,m=9)
def casting(r,z,group,radial):
    name={'sketch':'coarse','study':'mid','final':'fine','detail':'fine'}[C.MODE]
    src=C.ROOT/'assets'/'Winged-Hip.npz'
    mark=read(C.DATA/'hip.json')
    assert sha(src)==mark['sha256']
    with np.load(src,allow_pickle=False)as ar:
        v=ar['v_'+name];f=ar['f_'+name]
    # Naturalistic detail is modelled once. Every other hip uses the same editable mesh.
    m=bpy.data.meshes.new('下檐翼兽 · 一体胎骨')
    v+=np.array([[r,.0,z]],dtype='f')
    m.vertices.add(len(v));m.vertices.foreach_set('co',v.reshape(-1))
    m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.reshape(-1))
    m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3)
    m.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool));m.update()
    ceramic=P.surface('amberHip','釉11　脊兽 · 琥珀与窑斑','b88749',.328,.461,'worn_rock_natural_01',.336,.214,.000686,coat=.296)
    m.materials.append(ceramic)
    obj=bpy.data.objects.new('角脊 · 翼兽胎骨',m);C.layer(group).objects.link(obj)
    obj['推拟']='第十八图下檐的卷角兽形。额、腭、翼和瞳纹按版画轮廓补画，术语不作物种鉴定。'
    radial(obj,group,8,pi/8,'下檐 · 角脊翼兽')
    C.step('Hip sculpture',variant=name,faces=len(f),volume_l=mark['variants'][name]['volume_litres'])
def sculpture(r,z,group,radial):
    casting(r,z,group,radial)
    b=Batch()
    # Small scarab cheek, carved eyes and drooping cheek feathers. The eyes are inset, with no floating bead.
    for d in (-1,1):
        b.bead(.214,d*.119,.533,.052,'bronze',ry=.031,rz=.036,n=32,m=15,tilt=-.192)
        b.bead(.224,d*.14,.529,.027,'ink',ry=.015,rz=.024,n=32,m=14)
        cloud(b,[(.268,d*.152,.541),(.242,d*.18,.585),(.184,d*.185,.587),(.137,d*.171,.546)],.014,'honey',.009)
        cloud(b,[(.261,d*.137,.516),(.24,d*.155,.485),(.181,d*.164,.491),(.154,d*.177,.542)],.012,'gold',.007)
        cloud(b,[(.302,d*.119,.573),(.265,d*.187,.587),(.169,d*.179,.64),(.071,d*.174,.61)],.023,'honey',.011)
        cloud(b,[(.357,d*.113,.506),(.319,d*.126,.511),(.292,d*.138,.462),(.256,d*.138,.449)],.012,'honey',.008)
        cloud(b,[(.343,d*.103,.435),(.292,d*.119,.437),(.218,d*.136,.402),(.166,d*.167,.423)],.011,'bronze',.008)
        # Horn crest and crest furrows, tapering in towards the skull.
        cloud(b,[(.282,d*.076,.598),(.201,d*.127,.704),(.178,d*.103,.814),(.056,d*.056,.787),
                 (-.04,d*.052,.801),(-.026,d*.053,.722),(.022,d*.059,.752)],.0188,'honey',.012)
        for j in range(3):
            y=d*(.056+j*.014)
            cloud(b,[(.184-j*.033,y,.666),(.114-j*.023,d*.105,.674-.017*j),(.078-j*.029,d*.137,.661-.016*j),(.017-j*.021,d*.129,.595-j*.031)],.017,'gold'if j==0 else'honey',.005)
        # Cheek ornament and a spiral return behind the brow.
        t=len(b.v)
        scroll(b,.038,-.191,.536,.075,1,'honey',-.172,1.33,.167,1.18)
        leaf(b,.108,-.166,.473,.135,.028,-1.981,'honey',.64,.271,3,True)
        if d>0:
            # Reverse the local Y and winding together when reflecting the cheek.
            for i in range(t,len(b.v)):
                x,y,h=b.v[i];b.v[i]=(x,-y,h)
            for i in range(len(b.f)-1,-1,-1):
                row=b.f[i]
                if min(row)<t:break
                b.f[i]=tuple(reversed(row))
        # Shoulder curl and feathers. Each quill terminates inside the armature.
        cloud(b,[(.039,d*.164,.333),(-.091,d*.226,.284),(-.216,d*.199,.404),(-.341,d*.168,.359),
              (-.569,d*.177,.309),(-.799,d*.122,.514),(-.942,d*.077,.488)],.031,'honey',.012,25)
        cloud(b,[(.063,d*.156,.263),(-.027,d*.197,.149),(-.229,d*.178,.176),(-.431,d*.13,.182)],.019,'bronze',.005)
        cloud(b,[(-.113,d*.182,.281),(-.133,d*.214,.392),(-.297,d*.163,.322),(-.236,d*.164,.257),
               (-.195,d*.184,.203),(-.159,d*.203,.308),(-.207,d*.173,.314)],.026,'honey',.011,20)
        for j in range(6):
            root=-.203-.071*j;tip=root-.259+.007*j;zy=.149-.006*j
            curve0=[(root,d*(zy-.018),.329+.012*j),(root-.064,d*(zy+.083),.234+.0098*j),
                    (tip+.059,d*(zy+.032),.197+.028*j),(tip,d*(zy-.019),.219+.036*j)]
            cloud(b,curve0,.036 if j<3 else .028,'honey',.005,16)
            ridge=[(x,d*(abs(y)+.031*(1.-i/3)),h+.016)for i,(x,y,h)in enumerate(curve0)]
            cloud(b,ridge,.009,'gold',.003,14)
        # Tail rolls back along the hip and rests on a continuous sill.
        cloud(b,[(-.868,d*.069,.366),(-1.022,d*.116,.403),(-1.184,d*.081,.585),(-1.036,d*.068,.639),
                   (-.897,d*.081,.678),(-.856,d*.097,.516),(-.989,d*.087,.541)],.046,'honey',.022,22)
    # Three collar fillets follow the breast so that the raised throat meets the carved seat.
    for j in range(3):
        points=[(.0+.086*cos(t),.162*sin(t),.147+.041*j-.025*cos(t))for t in np.linspace(-1.721,1.721,28)]
        b.pipe(points,.0132,'honey'if j!=1 else'gold',9)
    cloud(b,[(.191,.0,.369),(.253,.0,.328),(.191,.0,.31),(.163,.0,.374)],.012,'gold',.009)
    # A dark ceramic seat under the body and the facial medallion over the ridge end.
    profile=[(-1.186,.29,.087),(-1.019,.209,.098),(-.804,.126,.119),(-.684,.077,.148),(-.497,.052,.175),
             (-.368,.039,.206),(-.203,.034,.212),(-.087,.028,.18),(.03,.016,.147),(.065,.009,.095)]
    rows=[]
    for x,h,w in profile:
        rows.append([(x,-w*.91,h-.029),(x,w*.91,h-.029),(x,w,h+.008),(x,w*.87,h+.058),
                      (x,w*.62,h+.102),(x,-w*.62,h+.102),(x,-w*.87,h+.058),(x,-w,h+.008)])
    b.skin(rows,'honey',True)
    for d in (-1,1):
        b.pipe([(x,d*w,h+.018)for x,h,w in profile],.0129,'gold',13)
    # Both lips penetrate the eave arris. The ornament and the shell form a closed join.
    start=len(b.v)
    medallion(b,0.,-.151,.061,.1012,15)
    b.xy_transform(start,pi/2.)
    b.bead(.052,0.,.061,.072,'honey',ry=.121,rz=.097,n=32,m=17)
    b.xy_transform(0,0.,x=r,z=z)
    radial(b.flush('下檐 · 脊首彩釉和翼纹',group),group,8,pi/8,'下檐 · 眉翼羽纹')
def upper_trim(r,z,group,radial):
    q=Batch()
    # The narrow upper tier has tucked spirals in place of the larger winged figures.
    cloud(q,[(-.57,0.,.602),(-.316,0.,.109),(-.23,0.,.112),(.029,0.,.032),
             (.108,0.,.019),(.145,0.,.16),(.052,0.,.171),
             (-.024,0.,.202),(-.018,0.,.103),(.05,0.,.112)],.041,'honey',.018,17)
    for d in [-1,1]:
        cloud(q,[(-.49,.034*d,.429),(-.281,d*.072,.127),(-.079,d*.064,.025),(.015,d*.029,.011)],.0134,'gold',.009)
    q.bead(.017,0.,.029,.057,'honey',ry=.063,rz=.071,n=19,m=10)
    q.xy_transform(0,0.,x=r,z=z)
    radial(q.flush('上檐 · 如意卷草',group),group,8,pi/8,'上檐 · 如意卷脊')
