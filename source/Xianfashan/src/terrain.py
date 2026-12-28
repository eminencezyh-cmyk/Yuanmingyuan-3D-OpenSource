"""Planar cuts for the hill and basin, perimeter walls, paved axes and three distant horizons."""
from math import *
import random
import craft as C
import layout as L
from craft import Batch,res,circle
from layout import NORTH,WEST_BOUND,EAST_BOUND,FIRST,SECOND,EAST,WEST,RIVER_W,RIVER_E,BASIN,HILLSIDE
from gatecraft import cornice
from palette import surface
MAIN='00　长春园 · 地势和院界'
GRADE='地一　庭坪与池岸开孔'
PATH='地二　花路与石阶'
WALL='地三　院墙及夹道'
DIST='景外　西山远岫'
STAFF='景外　东端值房'
def circle_to_square(b,r,h,a,key):
    n=res(640,184);n+=8-(n%8)
    # Closed annular strip, with an actual opening under the mound.
    def q(t):return a/max(abs(cos(t)),abs(sin(t)))
    def row(outer,z):
        return [L.polar(q(t) if outer else r,t,z)for t in (j*tau/n for j in range(n))]
    b.skin([row(True,h-.333),row(True,h),row(False,h),row(False,h-.333)],key,False,loop=True,ends=False)
def floor():
    b=Batch()
    Z=-.022
    def slab(x0,x1,y0,y1,z,key='lawn'):b.box((x0+x1)*.5,(y0+y1)*.5,z-.32,x1-x0,y1-y0,.64,key)
    # The central square is a ring with a 61.86 metre hole, set just into the shoulder.
    circle_to_square(b,30.93,Z,NORTH,'lawn')
    for a,c in [(WEST_BOUND,-NORTH),(NORTH,RIVER_W),(RIVER_E,EAST_BOUND)]:
        slab(-NORTH,NORTH,a,c,Z)
    for d in (-1,1):
        x0,x1=sorted([d*BASIN,d*NORTH])
        slab(x0,x1,RIVER_W,RIVER_E,Z)
        x0,x1=sorted([d*NORTH,d*176])
        slab(x0,x1,WEST_BOUND-158,EAST_BOUND+169,-.064,'duff')
        x0,x1=sorted([d*175,d*462])
        slab(x0,x1,WEST_BOUND-286,EAST_BOUND+209,-.516,'lawn')
    slab(-137,137,WEST_BOUND-158,WEST_BOUND,-.067,'soil')
    slab(-137,137,EAST_BOUND,EAST_BOUND+169,-.069,'soil')
    slab(-890,890,-860,1079,-5.041,'lawn')
    b.flush('长春园 · 地表和真实池槽',GRADE)
    b=Batch()
    # Terraces under the forecourt, the east approach and the rear stage.
    for y0,y1,w,key in [(WEST-3.,WEST+2.9,24.93,'walk'),(FIRST-1.8,FIRST+1.94,10.68,'walk2'),
          (SECOND-1.6,SECOND+1.6,9.8,'walk'),(EAST-3.8,EAST+3.8,22.,'walk3'),(RIVER_W-4.51,RIVER_W,16.8,'walk'),
          (RIVER_E,L.BACK+1.28,38.26,'soil')]:
        b.box(0,(y0+y1)*.5,-.083,w,y1-y0,.203,key)
    b.flush('门庭垫层 · 落地石坪',GRADE,bevel=.006)
def avenue(b,m,start,stop,w,count,seed,base=.043,pitch=.725,dark=True,x=0):
    stream=random.Random(seed)
    m.box(x,(start+stop)*.5,base-.115,w+.073,stop-start,.204,'joint')
    col=w/count
    for j in range(count):
        cx=x-w/2+col*(j+.5)
        span=stop-start;N=max(2,round(span/pitch))
        cuts=[start]+[start+span*(k+(.5 if j%2==0 else 0.)+stream.uniform(-.042,.042))/N for k in range(1 if j%2 else 0,N)]+[stop]
        for a,c in zip(cuts[:-1],cuts[1:]):
            h=base+stream.uniform(-.0014,.0014)
            material='walk2'if dark and j==count//2 and count%2 else stream.choices(['walk','walk2','walk3'],[72,5,23])[0]
            b.box(cx,(a+c)/2,h-.072,col-.008,c-a-.009,.144,material)
    N=ceil((stop-start)/1.25)
    for d in (-1,1):
        for i in range(N):
            y=start+(stop-start)*(i+.5)/N
            b.box(x+(w*.5+.048)*d,y,base-.061,.091,(stop-start)/N-.009,.12,'shadow')
def paving():
    plan=[(WEST_BOUND-8.,-31.42,3.76,9),(31.42,EAST-5.1,4.8,11),(EAST-5.1,RIVER_W-4.52,4.008,9),
          (RIVER_W-4.52,RIVER_W-.54,14.921,29),(RIVER_E+.47,L.TOWN-1.800,34.65,53)]
    for i,(u,v,w,n)in enumerate(plan):
        b=Batch();m=Batch()
        avenue(b,m,u,v,w,n,1743+i,base=.047 if i!=4 else .053,pitch=.824 if i!=4 else 1.02,dark=i<3)
        m.flush(f'甬路 {i+1} · 接缝',PATH)
        b.flush(f'甬路 {i+1} · 细墁砖路',PATH,bevel=.0037,segments=2)
    for i,(axis,w,off,depth)in enumerate([(WEST,2.121,6.92,4.663),(EAST,2.053,7.16,4.764)]):
        b=Batch();m=Batch()
        for sign in (-1,1):
            avenue(b,m,axis-depth,axis+depth,w,5,771+sign,base=.046,pitch=.745,dark=False,x=sign*off)
            for other in (-1,1):
                j=len(b.v);h=len(m.v)
                lane=1.986 if i==0 else 2.118
                avenue(b,m,lane,off-w*.5-.103,1.638,4,387+i,base=.042,pitch=.714,dark=False)
                a=-sign*pi*.5
                y=axis+other*(depth-.923)
                b.xy_transform(j,a,y=y);m.xy_transform(h,a,y=y)
        b.flush(f'分路 {i+1} · 方门落脚石',PATH,bevel=.0046,segments=2)
        m.flush(f'分路 {i+1} · 接缝',PATH)
def courtwall(b,x1,x2,z,pillar=5.82):
    w=x2-x1
    for h,d,z0,m in [(z+.12,.617,-.12,'plaster'),(.48,.764,-.083,'foot'),(.132,.798,.382,'stone'),(.124,.756,z-.132,'light'),(.11,.866,z-.009,'shadow')]:
        b.box((x1+x2)*.5,0,z0+.5*h,w,d,h,m)
    cornice(b,x1,x2,[(-.515,0),(-.515,.115),(-.064,.382),(.064,.382),(.515,.115),(.515,0)],z+.079,key='tile',segments=1)
    b.pipe([(x1,0,z+.459),(x2,0,z+.459)],.068,'tile2',13)
    k=max(1,round(w/pillar))
    for i in range(k+1):
        x=x1+i*w/k
        b.box(x,0,z*.47,.502,.792,z*.989,'stone')
        b.box(x,0,.216,.674,.896,.562,'shadow')
        b.box(x,0,z-.128,.612,.936,.204,'light')
    if C.QUALITY>.46:
        # Tiled ends cast small repeated shadows on the wall plaster.
        n=round(w/.244)
        for k in range(n):
            x=x1+(k+.5)*w/n
            b.pipe([(x,-.525,z+.199),(x,0,z+.481),(x,.525,z+.199)],.046,'tile2'if k%3 else'aqua',8)
def walls():
    for d in (-1,1):
        for i,(p,q,h)in enumerate([(WEST_BOUND,WEST,3.981),(WEST,FIRST,3.421),(FIRST,SECOND,3.838),(SECOND,RIVER_W,3.215),(RIVER_W,RIVER_E,2.813),(RIVER_E,EAST_BOUND,3.686)]):
            b=Batch()
            courtwall(b,p,q,h)
            b.flush(f'{"南"if d==1 else"北"}墙 {i+1} · 屋脊与壁柱',WALL,(d*NORTH,0,0),pi*.5,bevel=.007,weighted=False)
        b=Batch();courtwall(b,3.695,NORTH,3.401)
        b.flush('西界 · 甬道留口',WALL,(0,WEST_BOUND,0),pi if d<0 else 0.,bevel=.006,weighted=False)
    b=Batch()
    courtwall(b,-NORTH,-13.5,3.465);courtwall(b,13.5,NORTH,3.465);courtwall(b,-13.5,13.5,1.31)
    b.flush('东端 · 退墙',WALL,(0,EAST_BOUND,0),bevel=.006,weighted=False)
def lodge():
    b=Batch()
    b.box(0,0,.15,16.47,4.814,.375,'foot')
    b.box(0,0,1.825,15.735,4.07,3.099,'plaster')
    for d in (-1,1):
        b.front([(-7.88,3.288),(7.88,3.288),(7.88,3.486),(-7.88,3.486)],d*2.063,.11,'wood')
    for x in (-6.085,-3.011,0,3.011,6.085):
        b.box(x,-2.024,1.871,2.189,.14,2.656,'wood')
        for s in (-1,1):
            b.box(x+.49*s,-2.11,2.382,.864,.114,1.231,'ink')
            for j in range(4):b.box(x+s*(.117+.223*j),-2.172,2.371,.042,.058,1.262,'bronze')
        b.post(x+1.476,-2.312,.37,.112,3.332,'wood',n=20)
    # Gable and recessed eave painted in blue-grey glaze.
    cornice(b,-7.86,7.86,[(-2.05,3.17),(-2.05,3.48),(0,4.668),(2.05,3.48),(2.05,3.17)],0.,key='plaster',segments=1)
    cornice(b,-8.393,8.393,[(-2.661,3.421),(-2.661,3.601),(-1.17,4.05),(0,4.862),(1.17,4.05),(2.661,3.601),(2.661,3.421)],0.,key='tile2',segments=1)
    for j in range(65):
        x=-8.29+16.58*j/64
        b.pipe([(x,-2.68,3.601),(x,-1.17,4.084),(x,0,4.9),(x,1.17,4.084),(x,2.68,3.601)],.058,'tile',10)
    b.pipe([(-8.494,0,4.864),(8.494,0,4.864)],.123,'blue',16)
    o=b.flush('湖东南值房 · 退景',STAFF,(26.918,286.24,0),-pi*.5,bevel=.009,weighted=False)
    C.copy(o,STAFF,'湖东北值房 · 退景',(-26.918,286.24,0),pi*.5)
def mountains():
    """The real western hills and eastern plain, shared with the previous project.
    Source elevations are already sampled in a polar grid relative to the twin fountains.
    Omit the 183 m row to leave the basin entirely free.
    """
    import numpy as np,bpy
    import palette as P
    stride={'sketch':8,'study':4,'final':1,'detail':1}[C.MODE]
    A=np.load(C.ROOT/'assets/Beijing-Relief.npz')['xyz'][1::max(1,stride//2),::stride].copy()
    A[:,:,1]-=L.OFFSET_DSF[1]
    nr,nc,_=A.shape
    ids=np.arange(nc*(nr-1),dtype='i').reshape(nr-1,nc);i=ids.ravel();j=np.roll(ids,-1,axis=1).ravel()
    x=A.reshape(-1,3)
    diag1=((x[i]-x[j+nc])**2).sum(1)<((x[j]-x[i+nc])**2).sum(1)
    triangles=np.concatenate((np.c_[i,j,np.where(diag1,j+nc,i+nc)],np.c_[np.where(diag1,i,j),j+nc,i+nc])).astype('i')
    ma,g,bs,out=P.start('景远　山脊和大气散射','ridge','576755',.928)
    loc=g.node('TexCoord',-1309,320).outputs['Object']
    f=g.noise(loc,.0085,6.128,-1007,460,.58).outputs['Fac']
    cl=g.ramp(f,[(.16,'354433'),(.72,'7b894e')],-655,441)
    g.hook(cl,bs.inputs['Base Color'])
    bs.inputs['Specular IOR Level'].default_value=.109
    bs.location=(288,641)
    distance=g.node('CameraData',-923,111).outputs['View Distance']
    # The flat eastern skyline lies several kilometres beyond the garden. Increase extinction
    # just above the plain, leaving the high western ridges visible against the evening sky.
    sep=g.node('SeparateXYZ',-1087,-414,'地形方位');g.hook(loc,sep.inputs[0])
    dens=g.node('MapRange',-806,-357,'低处水汽');dens.interpolation_type='SMOOTHERSTEP';dens.clamp=True
    g.hook(sep.outputs['Y'],dens.inputs[0])
    for j,val in [(1,0.),(2,694.),(3,-1./14300.),(4,-1./829.)]:dens.inputs[j].default_value=val
    q=g.node('Math',-542,114);q.operation='MULTIPLY'
    g.hook(distance,q.inputs[0]);g.hook(dens.outputs[0],q.inputs[1])
    fog=g.node('Math',-425,98);fog.operation='EXPONENT';g.hook(q.outputs[0],fog.inputs[0])
    sky=g.node('Emission',343,-248,'远处薄雾')
    sky.inputs['Color'].default_value=(.666,.761,.898,1.);sky.inputs['Strength'].default_value=.772
    mix=g.node('MixShader',949,118)
    g.hook(fog.outputs[0],mix.inputs[0]);g.hook(sky.outputs[0],mix.inputs[1]);g.hook(bs.outputs[0],mix.inputs[2])
    g.hook(mix.outputs[0],out.inputs[0])
    me=bpy.data.meshes.new('园外山地 · 按地理方位采样')
    me.vertices.add(len(x));me.vertices.foreach_set('co',x.ravel())
    me.loops.add(triangles.size);me.loops.foreach_set('vertex_index',triangles.ravel())
    me.polygons.add(len(triangles));me.polygons.foreach_set('loop_start',np.arange(0,triangles.size,3,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(triangles),dtype=bool));me.materials.append(ma);me.update(calc_edges=True)
    ob=bpy.data.objects.new('京西远山与东部平原 · 约 56 千米',me);c=C.layer(DIST);c.objects.link(ob);c.hide_viewport=True
    ob['数据']='USGS GMTED2010 / SRTM, NOAA ETOPO1, Mapzen via AWS. 园外视线参考，排除地形首圈，向西平移 142.1 m。'
    ob.visible_shadow=False;ob.visible_diffuse=False
    if hasattr(ob,'visible_volume_scatter'):ob.visible_volume_scatter=False
def build():
    for g in (GRADE,PATH,WALL,DIST,STAFF):C.layer(g,MAIN)
    floor();paving();walls();lodge();mountains()
    import west_beyond
    west_beyond.land()