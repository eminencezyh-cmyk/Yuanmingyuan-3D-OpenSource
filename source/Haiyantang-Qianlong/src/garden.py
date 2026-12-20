"""West court, masonry enclosures, carved garden furniture, live planting and distant relief.
The common origin and coordinates of the hydraulic system are never moved to suit the camera.
"""
import bpy, math, random, json
from math import sin,cos,pi,tau,exp,sqrt,atan2,radians
from mathutils import Vector as V
import common as g
from common import (frame,group,world,flush,add,skin,cube,cyl,orb,lathe,line,rod,arc,loop,prism,frieze,
    grey,brick,stone,cream,deep,limestone,lite,rose,wall,teal,tile,tile2,jade,inset,slate,umber,wood,redwood,
    paves,bark,leaves,rock,material,lerp)
r=random.Random(175907)
u=r.uniform;pick=r.choice
earth=material('G01　土壤 · 苔地','5C592B',.915,0,6)
soil=material('G02　花坛 · 腐殖壤','382C20',.861,0,6)
mortar=material('G03　石灰勾缝','81786B',.773,0,2)
celery=material('G04　烧青灰 · 压檐','455454',.75,0,1)
clay=material('G05　抹灰 · 银红','C78970',.714,0,2)
ding=material('G06　院墙 · 淡檀','D4AC8A',.729,0,2)
gardenleaf=[material('G07-%d　槐叶'%i,h,.71,0,9) for i,h in enumerate(['183421','28451E','395C29','537630','6F883E','8C9D40'])]
pines=[material('G08-%d　针叶'%i,h,.742,0,9) for i,h in enumerate(['152B20','243D29','355130','496930','607B3F'])]
petals=[material('G09-%d　月季与芍药'%i,h,.79,0,9) for i,h in enumerate(['983637','CC565B','EC8B83','EAC496','F9F0D6','BB734B'])]
groundcover=[material('G10-%d　草甸'%i,h,.839,0,9) for i,h in enumerate(['354220','444B21','525C25','657633','857637','677237','85933E','A68D58'])]
S=((10.274,-7.216,1.325),(19.873,-6.886,1.602),(25.346,-11.639,1.248),(14.913,-44.306,3.115),(25.064,-36.332,1.862),(24.702,-48.076,1.73))
def ground():
    group('G01　西院 · 斜铺海墁与甬道')
    p=json.loads((g.ROOT/'assets'/'forecourt.json').read_text('utf-8'))
    for k,name,opts in [(0,'灰浆垫层',[mortar]),(1,'两肩 · 斜向石板',[0,1,1,1,3,4,4,5,6,6]),(2,'正中 · 步道',[5,5,6,6,2,2]),(3,'阶下 · 横向铺地',[1,1,1,4,4,5,5,5,6,6,0])]:
        for j,xy in p:
            if k!=j:continue
            for a in ([1] if k==2 else [-1,1]):
                pts=[(x*a,y) for x,y in xy]
                if k==0:prism(pts,-.491,-.019,mortar)
                else:prism(pts,-.086,u(-.0021,.0027),paves[pick(opts)])
        o=flush(name,.0054 if k else 0,(0,-24,0))
        if k:
            o.modifiers[-1].segments=1
            o.modifiers[-1].use_clamp_overlap=False
            o.modifiers[-1].width=.0032
    group('G02　东苑基础 · 夯土与地形')
    # Give the wells in the archaeological plan actual openings in the foundation.
    def slab(x0,x1,y0,y1,top,ma=earth,bottom=-.971):
        cube((x0+x1)*.5,(y0+y1)*.5,(bottom+top)/2,x1-x0,y1-y0,top-bottom,ma)
    slab(-28.49,28.49,-59.77,115.09,-.496)
    for y0,y1 in [(12.,23.36),(25.32,65.89),(67.84,115.1)]:slab(-28.49,28.49,y0,y1,-.024,earth,-.504)
    for y0,y1 in [(23.36,25.32),(65.89,67.84)]:
        for k in [-1,1]:
            x=k*16.745
            slab(x-11.745,x+11.745,y0,y1,-.024,earth,-.502)
    for k in [-1,1]:slab(k*80.24-51.76,k*80.24+51.76,-60.,115.1,-.039)
    slab(-132.01,132.01,115.099,191.,-.046)
    slab(-132.01,132.01,-148.,-59.769,-.053)
    # Four outer banks meet the low hills. Aerial views should not look through a gap into the sky.
    slab(-468.,-132.,-148.,191.,-.076)
    slab(132.,468.,-148.,191.,-.076)
    slab(-468.,468.,-368.,-148.,-.083)
    slab(-468.,468.,191.,474.,-.083)
    # The distant terrain rises out of the background. It is not a panorama plane.
    flush('台地 · 锡海内井留空',0,(0,20,-.1))
    # Low ridges of the northern and western horizon. The eastward view is flat.
    from mathutils.noise import fractal
    for row in range(3):
        m=material('G11-%02d　远坡'%row,['646E55','6B7771','87949A'][row],.88,0,0,.34+row*.081)
        strips=[]
        for i in range(22):
            strip=[]
            for t in range(340):
                a=tau*t/340
                base=159+row*171
                distance=base+i*8.64
                x=distance*cos(a);y=distance*sin(a)
                noise=fractal(V((x*.011,y*.011,1.01+row)),.92,2.195,5)
                alt=(.052+(.073+.229*row)*max(0,-cos(a)*.95-sin(a)*.67)**1.7)
                z=sin(i/21*pi)**1.43*alt*(55.1+30.3*row)*(1+.436*noise)-1.13
                strip.append((x,y+23.9,z))
            strips.append(strip)
        skin(strips,m,True,False,True,True)
    flush('远景 · 林冠以外的低山',0,(0,24,0))
def perimeter(length,ornate=True):
    # Local x goes along the wall. The garden looks at its -y face.
    N=max(1,round(length/3.41));w=length/N
    for z,b,h,ma in [(.065,.714,.224,grey),(.243,.615,.167,brick),(.379,.655,.107,deep),(.498,.632,.146,stone),
                         (1.763,.484,2.431,clay if ornate else ding),(2.878,.571,.143,cream),(2.984,.663,.096,deep),(3.07,.762,.104,stone),(3.154,.853,.109,celery)]:
        cube(0,0,z,length,b,h,ma)
    for i in range(N):
        x=-length/2+w*(i+.5)
        # Crescent pendant, top cartouche, and slab recessed between engaged pilasters.
        cube(x,-.248,1.671,w-.514,.045,2.171,ding)
        for sg in [-1,1]:
            xx=x+sg*(w-.556)/2
            cube(xx,-.278,1.661,.055,.085,2.181,deep)
            cube(xx+sg*.047,-.298,1.686,.046,.053,2.218,stone)
        for z in [.598,2.748]:
            cube(x,-.288,z,w-.49,.089,.057,stone)
        if ornate:
            for sg in [-1,1]:
                q=x+sg*.21
                rod((x,-.298,2.727),(q,-.303,2.516),.036,cream,6)
                rod((q,-.305,2.52),(x,-.304,2.179),.04,limestone,6)
                orb(x+sg*.243,-.308,2.522,.077,.061,.086,cream,9,4)
            orb(x,-.302,2.448,.11,.065,.132,jade,9,6)
            orb(x,-.301,2.069,.059,.044,.143,stone,8,4)
    for j in range(N+1):
        x=-length/2+w*j
        for z,b,h,d,ma in [(.225,.486,.508,.761,grey),(.477,.443,.154,.708,stone),(.571,.388,.123,.729,lite),(1.692,.337,2.168,.625,cream),
                         (2.729,.417,.126,.683,limestone),(2.842,.519,.132,.753,stone)]:
            cube(x,0,z,b,d,h,ma)
        cube(x,-.322,1.645,.181,.045,1.781,deep)
        orb(x,-.319,2.661,.071,.079,.154,stone,9,5)
    fr=[(-.519,3.179),(-.519,3.201),(-.176,3.353),(0,3.451),(.176,3.353),(.519,3.201),(.519,3.179)]
    skin([[ (x,y,z) for y,z in fr] for x in [length*.5,-length*.5]],celery,True,True,False)
    cube(0,0,3.45,length,.185,.124,slate)
    n=max(3,round(length/.1931))
    for i in range(n):
        x=length*((i+.5)/n-.5)
        for k in [-1,1]:
            line([(x,0,3.455),(x,k*.173,3.369),(x,k*.539,3.222)],.053,celery if (i%7) else slate,6)
            if ornate:orb(x,k*.518,3.183,.062,.044,.071,grey,7,4)
def walls():
    group('G03　两侧园墙与琉璃垂饰')
    for k in [-1,1]:
        for y1,y2 in [(-59.77,9.87),(9.87,93.95)]:
            y=(y1+y2)/2;frame(k*28.519,y,0,-k*pi/2);perimeter(y2-y1,y1<0)
            frame()
            flush(('北' if k<0 else '南')+(' · 西院花墙' if y1<0 else ' · 锡海外垣'),0,(k*28.519,y,0))
        for y0,width in [(93.928,7.792),(-59.677,12.145)]:
            x=k*(28.52+width)/2
            frame(x,y0,0,0 if y0>0 else pi)
            perimeter(28.52-width,False);frame()
            flush(('东' if y0>0 else '西')+' · 夹墙 '+('壹' if k<0 else '贰'),0,(x,y0,0))
    # Paved walk through the west opening to the edge of the study area.
    for j in range(26):
        for i in range(-3,4):
            y=-59.786-.434*(j+.5);cube(i*.781,y,-.013,.776,.429,.038,pick(paves))
    flush('西口 · 引道',.003,(0,-61,0))

def unit(a,z=0):
    return V((cos(a),sin(a),z))
up=V((0,0,1))
def curve(p0,p1,p2,p3,n):
    return [p0*(1-t)**3+p1*(3*t*(1-t)**2)+p2*(3*(1-t)*t*t)+p3*t**3 for t in [i/n for i in range(n+1)]]
def spray(p,dx,size,dens=1.,kind=0,far=False):
    # Clusters are built of individual petioles, leaflets and a small midrib fold.
    dx=dx.normalized();axis=dx.cross(up)
    if axis.length<.001:axis=V((1,0,0))
    else:axis.normalize()
    axis2=dx.cross(axis)
    pal=(gardenleaf if kind==0 else leaves if kind==1 else pines)
    l=len(pal)-1
    n=int((7 if far else 8)*dens)
    vtx=[];f=[];ma=[]
    for m in range(n):
        a=m*2.41+u(-.6,.6)
        rad=(axis*cos(a)+axis2*sin(a))
        d=(dx*u(.41,1.11)+rad*u(.32,1.25)+up*u(-.35,.36)).normalized()
        q=p+d*u(.17,1.32)*size
        if kind==2:q.z=p.z+(q.z-p.z)*.482
        span=size*u(.68,1.15);a=atan2(d.y,d.x)+u(-.51,.61)
        if far:
            span*=1.37
        nleaf=(5 if far else 8)
        for k in range(nleaf):
            rot=a+k*2.412+u(-.65,.64)
            w=span*u(.049,.091)
            ht=u(-.58,1.04)
            lo=q-d*(k/nleaf)*span*.526
            b=unit(rot,ht)*span*u(.267,.45)
            z=lo+b
            h=lo+.457*b+up*u(.011,.054)
            t=unit(rot+pi*.5,u(-.64,.64))*w
            rid=up*u(.009,.022)
            color=pal[min(l,max(0,round(u(.18,l-.18)+.61*d.z)))]
            if far:
                add([lo,h-t,z,h+t],[(0,1,2,3)],color)
            else:
                mid=lo+b*.717+up*.013
                add([lo,h-t,mid-t*.79,z,mid+t*.79,h+t,h+rid],[(0,1,6),(1,2,3,6),(3,4,5,6),(5,0,6)],color,True)
        if not far and m%2==0:
            rod(p,q,.0057,bark,3)
def deciduous(k,far=False):
    # Each fork starts on its actual parent branch. Curved stem has basal flare and spreading roots.
    lean=unit(u(0,tau))*u(.19,.54)
    T=curve(V((0,0,-.17)),lean+up*.86,lean*.67+up*2.32,lean*1.203+up*4.132,11)
    for j in range(1,11):
        T[j]+=unit(j*1.675+k)*.062
    rings=[]
    for j,c in enumerate(T):
        z=j/11
        rim=[]
        for a in [i*tau/15 for i in range(15)]:
            w=(.218+.117*exp(-11*z)-.128*z)*(1+.091*sin(5*a+z*2.4)+.048*sin(a*3-.8)+.043*cos(7*a-z))
            rim.append(tuple(c+unit(a)*w))
        rings.append(rim)
    skin(rings,bark,True,True)
    if not far:
        for i in range(9):
            d=unit(i*tau/9+u(-.172,.172))
            P=curve(T[2]-up*.056,T[1]+d*.29,T[0]+d*.63+up*.175,d*u(.752,1.128)+up*.019,6)
            line(P,[.144,.123,.122,.089,.062,.034,.016],bark,8)
    # Sky-seeking scaffold branches, then secondary stems and fresh fine twigs.
    n=10 if not far else 8
    for j in range(n):
        t=.09+.904*j/n
        h=4+round(t*7);p=T[h]
        a=j*2.399+u(-.523,.523)
        length=u(2.383,3.845)*(.987-.466*t**2)
        delta=unit(a)*length+up*u(1.171+t*2.031,2.096+t*2.929)
        if j==n-1:delta=delta*.61+up*1.838
        q=p+delta
        P=curve(p,p+unit(a-.4)*.516+up*u(.841,1.673),q-unit(a+.752)*.833-up*u(.46,1.723),q,8)
        for i in range(1,8):P[i]+=unit(a+i*1.831)*u(.012,.137)
        line(P,[.114,.097,.087,.078,.074,.06,.043,.038,.026],bark,7 if far else 10)
        for i in range(4 if far else 6):
            x=P[max(2,8-i)]
            sg=(-1)**i
            a2=a+sg*u(.443,1.349)
            h=u(.421,1.521)+(.284 if i==0 else -.051)
            y=x+unit(a2)*u(.941,1.517)+up*h
            K=curve(x,x+unit(a2+.416)*.317+up*.471,y-unit(a2)*.517-up*u(-.153,.741),y,5)
            if not far or i<3:line(K,[.045,.042,.031,.026,.018,.009],bark,5)
            for l in range(4 if far else 6):
                b=a2+(l%2*2-1)*u(.172,1.832)
                fr=K[max(1,5-round(l*.697))]
                tip=fr+unit(b)*u(.381,.962)+up*u(-.319,.773)
                if not far:line([fr,fr.lerp(tip,.413)+up*.091,tip],[.014,.008,.0041],bark,4)
                spray(tip,tip-fr,u(.471,.782)*(1.29 if far else 1),1.13,k%2,far)
                if not far:spray(fr.lerp(tip,.632),unit(b+sg*.75,u(.137,.561)),u(.352,.568),.825,k%2,False)
    return flush(('近槐' if not far else '疏林')+' · 母树 %02d'%k)
def pine(k,far=False):
    T=[V((.153*sin(.491*j),.144*sin(j*.736),j*.483-.179)) for j in range(22)]
    line(T,[.015+.245*(1-i/22)**1.377 for i in range(22)],bark,9 if far else 11)
    for i in range(5 if far else 7):
        a=tau*i/7
        line([T[1],unit(a)*.281+up*.216,unit(a)*.641+up*.073,unit(a)*1.073-up*.116],[.153,.118,.072,.017],bark,6)
    for l in range(7,22):
        n=2 if not far else 1
        for j in range(n):
            a=l*2.399+j*2.682+u(-.28,.28)
            h=(l-7)/14
            length=u(1.942,3.114)*(1-h**2*.883)
            p=T[l]
            q=p+length*unit(a,u(-.087,.164))+up*(.42+h*.64)
            P=curve(p,p+unit(a)*length*.47-up*.211,q-unit(a)*.461-up*.39,q,5)
            line(P,[.052,.048,.033,.028,.021,.013],bark,6)
            for i in range(5 if far else 7):
                st=P[max(1,5-i//2)]
                b=a+(-1)**i*u(.431,1.491)
                f=st+unit(b)*length*u(.191,.486)+up*u(.019,.535)
                line([st,st.lerp(f,.611)-up*.06,f],[.022,.013,.004],bark,4)
                for n in range(3):
                    d=unit((1-2*n)*.657+b,.322)
                    spray(f+d*.266,d,.648 if far else .544,1.5 if far else 1.11,2,far)
    return flush(('山松' if far else '油松')+' · 母树 %02d'%k)
def place(template,loc,ang,scale,name,wind=0):
    ob=bpy.data.objects.new(name,template.data);g.col.objects.link(ob)
    ob.location=loc;ob.scale=scale;ob.rotation_euler.z=ang
    if wind:
        phi=u(0,tau);freq=u(.032,.053)
        for co in range(2):
            d=ob.driver_add('rotation_euler',co).driver
            d.type='SCRIPTED'
            d.expression='%.6f*(sin(frame*%.5f+%.4f)+.38*sin(frame*.0823+%.4f)+.19*sin(frame*.1552+%.4f))'%(wind*(1 if co==0 else .761),freq,phi+co*2,phi*.433+co*.218,phi*.682)
    return ob
def treegrove():
    group('G05　阶旁乔木 · 槐与松')
    masters=[deciduous(0),deciduous(1),pine(1),deciduous(2,True),deciduous(3,True),pine(2,True)]
    for k in [-1,1]:
        # Two layers of planting at the western face, as seen in plate 10.
        for j,(x,y,radius) in enumerate(S):
            t=([0,1,0,2,1,0] if k<0 else [1,0,1,2,0,1])[j];sz=[.731,.868,1.141,1.016,1.047,1.133][j]
            w=sz*u(.803,.943);h=sz*u(.969,1.102)
            place(masters[t],(x*k,y,.121 if j!=3 else .237),u(0,tau),(w,w,h),('北' if k<0 else '南')+' · '+('油松' if t==2 else '槐')+' %02d'%j,.00204)
    group('G06　园外 · 复层树带与远林')
    i=0
    def forest(x,y,factor,near=False,crown=False):
        nonlocal i
        if -83.5<y<-63.8 and abs(x)<11.45:y-=12.5
        i+=1;k=pick([0,1,2,0,1]) if near else pick([3,4,5,3,4,3,4,5])
        if y>95:factor*=.645
        width=factor*u(.83,1.177);h=factor*u(.793,1.19)
        place(masters[k],(x,y,-.063),u(0,tau),(width,width,h),'林 %03d'%i,.00166 if near else 0)
    for k in [-1,1]:
        for j in range(22):
            y=-65.1+7.73*j
            forest(k*u(32.8,37.8),y+u(-2.3,2.4),u(.82,1.693),-55<y<12 or j%5==0)
        for j in range(33):
            y=-84.4+6.712*j
            for off in (0,23):
                forest(k*(off+u(42.53,55.14)),y+u(-5.2,4.6),u(1.291,2.527))
        for j in range(19):
            x=k*(j*4.53+u(1,5.84))
            for y in (117.56,-76.18):
                forest(x,y+u(-.76,6.86)*(1 if y>0 else -1),u(1,1.943))
        for j in range(18):
            a=u(-pi*.51,pi*.51);d=u(82.41,127.49)
            forest(d*k*cos(a),26.31+1.17*d*sin(a),u(1.353,2.434))
        for i0 in range(10):
            x=k*(i0*5+u(1,5.713))
            forest(x,-91.77+u(-3.,3.),u(1.233,1.834))
            forest(x,137+u(-5.,5.),u(1.23,2.23))
    state=r.getstate()
    group('G08　远景 · 外林与缓坡')
    # Broad clumps at the edge of the rebuilt area; use linked geometry and irregular clearings.
    for band in range(2):
        for j in range(61+band*18):
            a=tau*(j+u(-.46,.46))/(61+band*18)
            rho=89.+band*38+u(-9.86,14.1)
            x=cos(a)*rho;y=23.6+sin(a)*(rho+39)
            for q0 in range(7+(j%3)):
                xx=x+u(-11.6,11.6);yy=y+u(-12.2,12.2)
                sz=u(.952,2.481)*(1.16 if yy>93 else 1.)
                if abs(xx)>52 or yy<-90 or yy>130: forest(xx,yy,sz)
    r.setstate(state)
    for ob in masters:bpy.data.objects.remove(ob,do_unlink=True)

def shrub(j,flower=False):
    for i in range(52 if not flower else 36):
        a=2.4*i
        radius=u(.043,.515)
        d=unit(a)
        q=d*radius+up*(.135+.647*sqrt(max(.001,1-(radius/.54)**1.92))*u(.647,1.127))
        p=unit(a-.273)*radius*.318-up*.019
        e=q.lerp(p,.549)-up*.021
        line([p,e,q],[.0153,.0097,.0046],bark,4)
        for v in range(4):
            angle=a+v*2.4+u(-.417,.179)
            f=q.lerp(e,.285*v)
            end=f+unit(angle,u(-.17,.344))*u(.095,.215)
            if i%2==1:rod(f,end,.0036,bark,3)
            for n in range(5):
                leaf=end.lerp(f,n*.1963)
                k=angle+u(.319,1.327)*(-1)**n
                length=u(.079,.147);width=u(.018,.042)
                M=leaf+unit(k,u(.06,.434))*length*.622
                N=leaf+unit(k,u(-.341,.483))*length
                t=unit(k+pi*.5,u(-.519,.565))*width
                add([leaf,M-t,N,M+t,M+.013*up],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],pick(leaves[1:4] if flower else gardenleaf[2:]),True)
        if flower and i%4==0:
            # Nested, cupped elliptical petals and separate stamens.
            b=q+up*.044
            orb(*q,.044,.044,.035,pick(leaves[1:3]),7,5)
            orb(*b,.029,.029,.033,petals[3],8,5)
            for m in range(3):
                count=8-m*2
                for k in range(count):
                    a=k*tau/count+1.752*m;dr=unit(a);axis=unit(a+.5*pi)
                    l=.072-.013*m;w=.036-.006*m;z=.029+m*.02
                    R=[]
                    for v in range(5):
                        t=v/4
                        mid=q+dr*(.012+l*t)+up*(.017+z*(.526*t+.344*sin(t*pi)+.416*t*t))
                        R.append([mid+axis*(i*w*(.213+.88*sin(t*2.24)))+up*(.009*i*i-.004*t*cos(i*5.6)) for i in [-1,0,1]])
                    skin(R,petals[min(4,j+(1 if m==0 or r.random()<.265 else 0))],False,False,True)
    return flush('花木 · 样株 %02d'%j)
def tuft():
    for j in range(76):
        a=u(0,tau)
        p=unit(a)*u(.01,.198)-up*.023
        b=a+u(-1.241,1.129)
        d=unit(b)*u(.041,.31);t=unit(b+pi/2,u(-.5,.5))*u(.0037,.0121)
        h=up*u(.061,.223)
        R=[[p+d*f*f+h*(1.46*f-.55*f*f)+t*k*(1-f*.989) for k in [-1,1]] for f in [0,.35,.71,1.]]
        skin(R,pick(groundcover),False,False,True)
    return flush('林缘 · 菖蒲与细草')
def flower_beds():
    group('G04　花池 · 时花与矮篱')
    masters=[shrub(0),shrub(1),shrub(0,True),shrub(1,True),shrub(3,True),tuft()]
    for side in [-1,1]:
        for j,(xx,y,R) in enumerate(S):
            x=xx*side
            h=.246 if j==3 else .131
            w=.127 if j!=3 else .202
            n=max(15,round(tau*R/.765))
            for i in range(n):
                a0=(i+.004)*tau/n;a1=(i+.996)*tau/n
                def arcseg(x1,x2,z1,z2,m):
                    poly=[]
                    for lo,hi,rr in [(a0,a1,x1),(a1,a0,x2)]:
                        poly.extend([(x+rr*cos(lerp(lo,hi,k/3)),y+rr*sin(lerp(lo,hi,k/3))) for k in range(4)])
                    prism(poly,z1,z2,m)
                arcseg(R-w,R,-.045,h*.747,grey)
                arcseg(R-w-.016,R+.014,h*.723,h+.017,pick([stone,limestone,cream]))
            cyl(x,y,-.066,R-w+.019,h+.05,soil,n*4)
            flush(('南' if side>0 else '北')+' · 圆形花池 %d'%(j+1),.004,(x,y,0))
            if j in (0,1,2):
                # Mossy root stones correspond to the stone groups visible on either side of the double stair.
                from fountain import lakerock
                for i in range(7):
                    a=tau*i/7;rr=u(.307,.535)
                    lakerock(x+rr*cos(a),y+rr*sin(a),h+.123,u(.159,.367),u(.223,.402),u(.164,.385),rock,9,u(-.5,.5))
                flush(('南' if side>0 else '北')+' · 根石 %d'%j,0,(x,y,0))
            ring=R-w-.294
            N=max(6,round(ring*tau/.536));off=u(-.33,.33)
            for i in range(N):
                a=tau*(i+off)/N
                size=u(.429,.753);rr=ring+u(-.129,.084)
                t=pick([0,1,2,3,4] if j>=3 else [0,0,1,2,3])
                place(masters[t],(x+rr*cos(a),y+rr*sin(a),h-.027),u(0,tau),(size,size,size*u(.743,1.128)),'芍药月季' if t>=2 else '矮灌',.0061)
            if j==3:
                for i in range(14):
                    a=tau*i/14;rr=u(.984,1.625);size=u(.711,1.13)
                    place(masters[pick([0,0,1,3,4])],(x+rr*cos(a),y+rr*sin(a),h-.027),u(0,tau),(size,size,size*.91),'丛植',.0032)
            for m in range(round(R*R*15)):
                a=u(0,tau);d=sqrt(r.random())*(R-w-.047);size=u(.434,1.29)
                place(masters[5],(x+d*cos(a),y+d*sin(a),h-.019),u(0,tau),(size,size,size*u(.698,1.319)),'草叶')
            # A small number of windblown leaflets prevents the paving becoming a seamless repeat.
            for m in range(63):
                a=u(0,tau);d=R+u(.094,2.7)*r.random()
                p=V((x+d*cos(a),y+d*sin(a),.0037))
                v=u(0,tau);x1=unit(v)*u(.026,.051);y1=unit(v+pi*.5)*u(.008,.019)
                add([p-x1,p-y1,p+x1,p+y1,p+up*.0066],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],pick(groundcover))
            flush('零叶 · %02d'%j,0,(x,y,h))
    group('G07　林下与院口 · 近岸灌丛')
    # Understory passes behind the garden wall openings. The masonry and steps carry the hero detail.
    for side in [-1,1]:
        for i in range(44):
            x=(i*.731+u(-.5,.5))*side
            for y in [-73.,116.48]:
                s=u(1.13,3.466)
                place(pick(masters[:2]),(x,y+u(-1.62,1.64),-.071),u(0,tau),(s*1.27,s*1.17,s),'林下 · 低灌')
        for i in range(48):
            x=u(30.38,35.1)*side
            y=-63+i*3.84+u(-2.2,2.2)
            s=u(1.27,3.438)
            place(pick(masters[:2]),(x,y,-.057),u(0,tau),(s*1.27,s*1.17,s),'墙外 · 低灌')
    for ob in masters:bpy.data.objects.remove(ob,do_unlink=True)

def build(c):
    frame();ground();walls();treegrove();flower_beds()
    frame()
