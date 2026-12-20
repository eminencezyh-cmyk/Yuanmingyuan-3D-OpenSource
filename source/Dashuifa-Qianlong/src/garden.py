"""Spatial planting. Two parterres, staged topiary, clipped juniper, flowering shrubs,
natural trees, rose-coloured shade walls, sculpted rocks and the distant tree line."""
from craft import *
from arbor import place,deciduous,pine,shrub,tuft,soil,groundcover,gardenleaf
import clipping as C,arbor,ponds,random,numpy as np,bpy
from hydraulics import objmesh
R=random.Random(17860);u=R.uniform
out=[]
def specimen(name,fn,*args):
    release()
    assert not g.pts
    fn(*args);o=flush('样株 · '+name);C.atlas_uv(o.data)
    return o
def plant(proto,x,y,z,w,h,tag,wind=.0,rot=None):
    a=u(-pi,pi)if rot is None else rot
    ob=place(proto,local(x,y,z),a,(w,w,h),tag,wind)
    out.append(ob);return ob
def edging(P,w,h,m,course=True):
    if sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1]for i in range(len(P)))<0:P=P[::-1]
    A=offset(P,-w,True);B=offset(P,.028,True)
    skin([[(x,y,z)for x,y in q]for q,z in ((A,-.081),(A,h-.026),(B,h-.026),(B,-.081))],m,True,False,False)
    if course:
        for j in range(0,len(A),4):
            pp=A[j:j+5];qq=B[j:j+5]
            if j+4>=len(P):pp=pp+[A[0]];qq=qq+[B[0]]
            P0=pp+qq[::-1]
            c=V(P0[2]).lerp(V(P0[-3]),.5)
            prism([tuple(.994*V(p)+.006*c)for p in P0],h-.031,h,stone if j%8 else m)
def scrolled(P,h,w,mat):
    Q=spline(P,8)
    for a in (-1,1):
        line([(x,y,h)for x,y in offset(Q,a*w)],.024,mat,7)
    return Q
def bedding(brushes):
    g.group('G06　前场 · 八层圆盖及尖卵树冠')
    for n,(s,P) in enumerate(zip((-1,1),ponds.data['garden'])):
        title='东' if s>0 else'西'
        x=11.114*s;y=-7.111
        t=specimen(title+'主木',C.juniper,n+41,False,9)
        t.name=title+'花台 · 八道冠裙和卵尖'
        t.location=local(x,y,.034);t.rotation_euler.z=n*2.47
        t['树形']='下八层平盖加一尖卵形顶梢';t['冠顶约高']=15.42
        for d in (0,1):
            cr=t.driver_add('rotation_euler',d).driver
            cr.expression='0.001365*sin(frame*.0521+%.2f)+0.00052*sin(frame*.111+%.2f)'%(1.41*n+d,n+.154*d)
        bay()
        # Individual stone kerbs carry a second layer of joints inside the foliate outline.
        edging(P,.132,.167,limestone)
        for r in (.942,1.102):
            loop(x,y,.109,r,r,.037,g.deep)
        for j in range(24):
            q=j*tau/24
            cube(x+1.022*cos(q),y+1.022*sin(q),.122,.151,.257,.058,stone,q)
        flush(title+'花台 · 雕边与圆柏树穴',.0031,center=local(x,y,0))
        release()
    g.group('G07　花坛 · 卷叶纹与花灌木')
    for n,(s,P) in enumerate(zip((-1,1),ponds.data['garden'])):
        x=11.114*s;y=-7.111;title='东' if s>0 else '西'
        bay()
        patterns=[
          [(3.07,-5.92),(3.96,-4.57),(6.082,-3.519),(7.725,-4.177),(7.17,-5.088),(6.207,-4.727),(6.461,-4.246)],
          [(8.629,-8.13),(7.94,-6.57),(6.027,-5.931),(4.539,-6.688),(5.088,-7.824),(6.229,-7.634),(6.187,-7.089)],
          [(8.147,-3.017),(10.604,-3.103),(12.497,-3.916),(12.175,-4.746),(11.33,-4.926),(10.427,-4.15),(9.465,-4.228),(9.124,-5.058)],
          [(8.509,-9.531),(10.617,-9.756),(12.455,-9.104),(13.477,-9.825),(13.369,-10.702),(12.594,-10.366)],
          [(12.189,-11.556),(13.446,-12.581),(15.147,-12.732),(15.577,-13.943),(14.932,-14.21),(14.712,-13.733)]]
        tracks=[scrolled([(s*ex,ey)for ex,ey in pattern],.111,.224,g.grey)for pattern in patterns]
        flush(title+'花台 · 双线石条回纹',center=local(x,y,.11))
        release()
        # Continuous clipped margin. Pick ever-changing offsets from exactly the curve used for the edging.
        near=offset(P,.391 if s<0 else -.391,True)
        for j,k in enumerate(near):
            if j%2:continue
            u0,v0=k;w=u(.408,.556)
            plant(brushes[0],u0+u(-.039,.039),v0+u(-.044,.044),.045,w,u(.323,.423),title+'畦 · 矮篱')
        for layer,A in enumerate(tracks):
            for i,(a,b)in enumerate(A):
                if not i%4==0:continue
                w=u(.646,.99)
                plant(brushes[1+((i//7+layer)%4)],a+u(-.096,.096),b+u(-.077,.077),.048,w,w*u(.864,1.157),title+'畦 · 芍药',.009 if i%12==0 else 0)
        for k in range(93):
            ex=R.choice(near)if k%2==0 else R.choice(R.choice(tracks))
            w=u(.478,.968)
            plant(brushes[5],ex[0]+u(-.18,.184),ex[1]+u(-.187,.192),.053,w,w*.911,title+'畦 · 沿阶草')
        for j in range(14):
            a=j*tau/14
            w=u(.543,.79)
            plant(brushes[1+j%4],x+1.538*cos(a),y+1.536*sin(a),.053,w,w*u(.84,1.3),title+'花台 · 柏下牡丹',.008)
def rockery(brushes):
    g.group('G08　双梯外 · 湖石及树穴')
    data=np.load(g.ROOT/'assets/limestone.npz')
    stones=[]
    for j in (0,1):stones.append(objmesh('湖石原石',data['v%d'%j],data['f%d'%j],g.rock))
    for side in (-1,1):
        title='东'if side>0 else'西'
        # Outside the sweep of the lower stair, distinct silhouettes on the two sides.
        P=[(15.66,16.688),(16.481,15.624),(17.63,13.776),(19.147,12.91),(21.276,14.133),(21.287,16.637),(19.727,18.14),(17.455,18.133)]
        P=spline([(side*x,y)for x,y in P],6,True)
        bay();prism(P,-.138,.101,soil);edging(P,.107,.114,g.grey,False)
        flush(title+'侧树穴 · 弧边',center=local(18.53*side,15.414,0));release()
        for j,(x,y,w,h)in enumerate([(17.451,16.441,.779,.682),(19.213,14.164,.684,.486),(20.24,15.905,.741,.813),(17.213,15.415,.51,.292),(18.136,17.413,.514,.593),(19.943,16.975,.644,.432),(18.134,13.926,.466,.356)]):
            plant(stones[(j+side//2)%2],side*x,y,.148,w,h,title+'梯 · 折皱洞石 %02d'%(j+1))
        for j in range(39):
            a=R.choice(P);k=u(.512,.91)
            plant(brushes[0 if j%5 else (1+j%4)],a[0]+u(-.197,.198),a[1]+u(-.191,.191),.049,k,k*u(.633,1.118),title+'侧 · 石间花木')
            for _ in range(2):
                plant(brushes[5],a[0]+u(-.329,.329),a[1]+u(-.402,.399),.073,k*1.097,k*1.246,title+'侧 · 小叶草')
    # The median by the west steps is shortened to keep the two wings of the path unobstructed.
    g.group('G09　西路 · 山石岛')
    P=[(-56.87,-3.82),(-56.73,-4.26),(-56.12,-4.48),(-48.70,-1.4),(-48.70,1.4),(-56.12,4.48),(-56.73,4.26),(-56.87,3.82)]
    bay();prism(P,-.17,.109,soil);edging(P,.179,.179,stone,False)
    flush('西侧分道岛 · 砌石与花土',.011,center=local(-53,0,0));release()
    for j in range(23):
        x=u(-55.8,-49.945);y=u(-1,1)*(.574+(-x-49)*.361)
        w=u(.336,.822)
        plant(stones[j%2],x,y,.106,w,w*u(.418,1.229),'西路 · 湖石')
    for j in range(93):
        x=u(-56.31,-49.34);y=u(-1,1)*(1.079+(-x-49)*.392)
        k=u(.456,.976)
        plant(brushes[R.choice([0,0,0,2,3,4,5,5])],x,y,.093,k,k*u(.654,1.119),'西路 · 低灌丛')
    for ob in stones:bpy.data.objects.remove(ob,do_unlink=True)

def upper(brushes):
    g.group('G10　露台 · 行列圆柏')
    P=[specimen('立柏',C.juniper,j+311,False,3)for j in (1,2)]
    for s in (-1,1):
        for j,(x,y,w,h)in enumerate([(8.138,31.452,1.179,1.487),(12.345,31.471,1.218,1.493),(16.235,31.479,1.205,1.501),(16.36,36.13,1.127,1.411),(16.333,41.16,1.092,1.387),(16.42,46.721,1.127,1.48),(16.381,51.923,1.114,1.414)]):
            x*=s
            bay()
            pad(x,y,4.491,1.41,1.404,.106,limestone,.156)
            pad(x,y,4.591,1.203,1.211,.084,soil,.097)
            loop(x,y,4.656,.666,.665,.056,stone)
            flush('上院柏下 · 方井及界石',.007,center=local(x,y,4.5));release()
            plant(P[(j+s//2)%2],x,y,4.633,w,h,('西'if s<0 else'东')+'厢 · 整形龙柏 %02d'%(j+1),.002113)
            for z in range(6):
                a=tau*z/6+.151
                plant(brushes[5],x+.467*cos(a),y+.459*sin(a),4.682,.583,.641,'柏荫 · 细莎')
    for item in P:bpy.data.objects.remove(item,do_unlink=True)
def hedges(brushes):
    # Companion hedges beside the two observer's gates as seen in plate 16.
    g.group('G11　观水法 · 两门侧绿篱')
    r=random.Random(1772)
    proto=specimen('短柏',C.juniper,58,True,3)
    for s in (-1,1):
        tag='西'if s<0 else'东'
        for j in range(21):
            x=(17.722+j*.441)*s
            plant(proto,x,-21.475+u(-.051,.049),-.033,.944,u(.922,.98),tag+'门 · 修篱',.002 if j%5==0 else 0)
            plant(brushes[0],x,-20.981,.007,.681,.791,tag+'门 · 白蜡')
        for j in range(9):
            plant(brushes[0],s*(7.307+j*.546),-23.854,.017,1.32,1.862,tag+'屏侧 · 绿叶篱')
        for j in range(5):
            plant(proto,s*(27.613+j*.573),-25.82,.001,1.233,1.409,tag+'夹门 · 修篱',.0026)
    bpy.data.objects.remove(proto,do_unlink=True)
def trees(brushes):
    g.group('G12　双梯 · 近槐及油松');release()
    A=[deciduous(0),deciduous(1),pine(1),deciduous(2,True),deciduous(3,True),pine(2,True)]
    for side in (-1,1):
        plant(A[side//2+1],18.838*side,15.814,.081,.928,1.034,('西'if side<0 else'东')+'梯根 · 槐',.00213)
        plant(A[2],27.965*side,45.213,.027,.938,1.056,'库院侧松',.00251)
        plant(A[side//2+1],28.347*side,35.452,.028,.841,1.038,'库院侧槐',.00246)
        plant(A[0],28.695*side,52.666,.031,.862,1.118,'库院入廊槐',.00198)
    plant(A[1],-54.436,-1.571,.141,.828,.97,'分路 · 欹槐',.00196)
    plant(A[2],-51.29,1.138,.106,.768,.899,'分路 · 油松',.00203)
    # Edge understory drawn back from the circuit paths, not placed in the circles of water.
    g.group('G13　墙脚 · 林缘地被')
    for side in (-1,1):
        for j in range(46):
            x=side*u(21.,54.1);y=u(24.3,30.316)
            k=u(.666,1.617)
            plant(brushes[0],x,y,.014,k,k*u(.619,1.178),'北垣 · 重叶')
            for k0 in range(3):
                plant(brushes[5],x+u(-1.,1.),y+u(-.942,.942),.017,k,k,'垣下 · 草叶')
        for j in range(41):
            x=side*u(28.,53.33);y=u(-26.407,-22.177)
            k=u(.641,1.237)
            plant(brushes[0 if j%5 else 3],x,y,.024,k,k*u(.647,1.628),'南垣 · 木芍药')
    g.group('G14　门外 · 围合的近林')
    def forest(x,y,k,near=False):
        if 39.<abs(x)<50. and 39<y<82:return
        if 78.65<y<94.21 and abs(x)<47:return
        if 37.28<y<49.71 and abs(x)>46 and abs(x)<153:return
        if abs(x)<6.1 and 69.<y<104:return
        if abs(x)<58.62 and -28.873<y<32.238:return
        if abs(x)<32.74 and 30.<y<73.24:return
        if 23.4<abs(x)<28.52 and -36.17<y<-27:return
        if abs(x)<8.25 and -65.5<y<-27.:return
        if abs(x)<16. and -48.5<y<-27.:k*=.69
        if -83.37<x<-55.3 and abs(y)<30.28:return
        if 57<x<81 and abs(y)<7.49:return
        i=R.choice([0,1,0,2,1,2]if near else [3,4,3,5,4,4,5])
        w=u(.76,1.271)*k;h=u(.73,1.328)*k
        # Individual younger specimens at the two southern gates, retaining the axes.
        if -36.2<y<-30. and 8<abs(x)<24.:
            size=.729 if x>14 else (.867 if x>0 else .833)
            w*=size**.67;h*=size
        plant(A[i],x,y,-.1,w,h,'园外 · '+('松'if i in (2,5)else'槐'),.00187 if near else 0)
    for s in (-1,1):
        for j in range(40):
            x=-88+4.69*j+u(-1.141,1.17)
            y=(u(32.812,36.697)if s>0 else u(-35.997,-30.139))
            forest(x,y,u(.877,1.477),j%3!=1)
        for j in range(18):
            x=s*u(58.032,61.242);y=-51.806+j*6.934+u(-1.753,1.621)
            forest(x,y,u(.873,1.861),j%4==0)
        for j in range(9):
            forest(s*u(34.712,38.128),33.313+j*5.48+u(-.38,.4),u(.879,1.57),True)
        for j in range(8):
            forest(s*(7.66+j*3.75),u(74.715,77.612),u(.93,1.352),j%3==1)
    g.group('G15　园外 · 复层乔木')
    for row,n in enumerate((83,137,181,181)):
        for i in range(n):
            a=tau*(i+u(-.612,.622))/n
            d=(68.7,94.78,125.,161.05)[row]+u(-12.231,11.29)
            x=1.156*d*cos(a);y=17+d*sin(a)
            forest(x,y,u(.952,2.217))
            if row<2 and i%2:forest(x+u(-4.661,5.448),y+u(-5.731,7.109),u(.904,1.359))
    # Scatter small groups at irregular distances beyond the near tree line.
    # Use their own seed so hand-placed specimens keep their existing colour and angle.
    outer=random.Random(19330110)
    for i in range(54):
        a=tau*(i+outer.uniform(-.473,.541))/54
        d=outer.uniform(184.,268.)
        x,y=1.13*d*cos(a),17+d*sin(a)
        for j in range(outer.randrange(4,10)):
            r=sqrt(1+j)*outer.uniform(4.,11.3);phi=2.39*j+outer.uniform(-.54,.515)
            w=outer.uniform(1.137,2.125)
            plant(A[outer.choice([3,3,4,4,4,5])],x+r*cos(phi),y+r*sin(phi),-.086,w,w*outer.uniform(.6,1.411),'园外 · 远林疏丛',rot=outer.uniform(-pi,pi))
    for q in A:bpy.data.objects.remove(q,do_unlink=True)
    release()
    import hills
    hills.build()
def build(g):
    release();out.clear();R.seed(17860);arbor.r.seed(175907)
    g.group('G06　前场 · 八层圆盖及尖卵树冠')
    C.setup();C.twig_materials()
    brushes=[shrub(0)]+[specimen('芍药',C.flowering_shrub,j)for j in range(4)]+[tuft()]
    bedding(brushes);rockery(brushes);upper(brushes);hedges(brushes);trees(brushes)
    import planters
    planters.south(specimen,plant)
    for ob in brushes:bpy.data.objects.remove(ob,do_unlink=True)
    release();print('STEMS',len(out),flush=True)
    return out
