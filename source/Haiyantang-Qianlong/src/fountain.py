"""West parterre, sculpted fountain furniture and hydraulic castings. Dimensions in m.
Derived from the Haiyantang copperplates, survey plates and photographs of surviving pieces.
"""
import math,random
from math import sin,cos,atan2,tau,pi,sqrt,exp
import numpy as np
import bpy
from mathutils import Vector as V
import common as g
from common import (frame,world,group,flush,add,lathe,loop,arc,orb,skin,rod,line,frieze,cube,prism,cyl,stripe,
    stone,deep,lite,grey,limestone,wetstone,marble,cream,slate,celadon,bronze,copper,gold,bronzelight,
    patina,dark,oxide,eye,shadow,water,jet,foam,rock,brick,teal,wood,lerp,EDGES,BASIN,POOL_Z,SEAT_Z)
rand=random.Random(3017)
U=rand.uniform
sources=[];outlets=[];ornaments=[]
def between(a,b,t):return V(a).lerp(V(b),t)
def bez(p0,p1,p2,p3,n=12):
    a,b,c,d=map(V,(p0,p1,p2,p3))
    return [a*(1-t)**3+3*b*t*(1-t)**2+3*c*(1-t)*t*t+d*t**3 for t in (i/n for i in range(n+1))]
def curve(P,n=8):
    arr=[V(p) for p in P]
    out=[]
    for i in range(len(arr)-1):
        a,b=arr[i],arr[i+1];c=arr[max(0,i-1)];d=arr[min(len(arr)-1,i+2)]
        out.extend(bez(a,a+(b-c)/6,b-(d-a)/6,b,n)[:-1])
    return out+[arr[-1]]
def closed(P,r,m,n=7):
    line(P+[P[0]],r,m,n)
def ridged(path,b,h,m,side=(0,-1,0),steps=7,tap=.11,fl=0):
    # Relief with a keeled, folded cross-section. Width measured transverse to the vine.
    guide=V(side);N=len(path);rings=[]
    for i,p in enumerate(path):
        t=i/(N-1);s=sin(pi*t)**.69
        p=V(p);d=(V(path[min(i+1,N-1)])-V(path[max(0,i-1)])).normalized();across=d.cross(guide).normalized()
        normal=across.cross(d).normalized()
        w=b*(tap+(1-tap)*s)*(.879+.22*t)*(1+.093*cos(fl*tau*t) if fl else 1)
        v=h*(.14+.86*s)
        rings.append([p+w*across*q+normal*v*e for q,e in [(-1,0),(-.67,.61),(-.37,.33),(0,1),(.34,.37),(.7,.64),(1,0),(.22,-.39),(-.38,-.33)]])
    skin(rings,m,True,True,True,False)
def petal(x,y,z,dx,dz,w,h,m=lite,bend=0,n=8):
    path=[(x+t*dx-bend*dz*sin(t*pi),y-h*1.057*sin(t*2.302),z+t*dz+bend*dx*sin(t*pi)) for t in [i/n for i in range(n+1)]]
    ridged(path,w,h,m)
def blossom(x,y,z,r,m=stone,lob=9):
    for i in range(lob):
        a=tau*i/lob
        petal(x,y,z,r*sin(a),r*cos(a),.205*r,.176*r,m,.031,5)
    orb(x,y-r*.26,z,r*.217,r*.172,r*.217,lite,9,5)
def scroll(x,y,z,w,h,r,m=stone,sg=1,ang=0,stem=.873,bead=True):
    P=[];rs=[]
    for i in range(34):
        t=i/33;u=1-t*.945;a=ang+sg*t*tau*1.125
        P.append((x+w*u*cos(a),y-r*.69*t,z+h*u*sin(a)))
        rs.append(r*(1.19-.825*t))
    line(P,rs,m,9)
    if bead:
        q=[(p[0],p[1]-.87*s,p[2]) for p,s in zip(P,rs)]
        line(q,[s*.29 for s in rs],lite,5)
        orb(*P[-1],r*.59,r*.56,r*.59,m,9,6)
def frond(x,y,z,xx,zz,k,m=stone,flip=1):
    # Cut acanthus frond with alternating pointed lobes.
    dx,dy=xx-x,zz-z
    def point(t,off=0):
        a=.129*sin(pi*t)*flip+off
        return V((x+dx*t-dy*a,y-k*(.063+.088*sin(t*pi)),z+dy*t+dx*a))
    spine=[point(t/13) for t in range(14)]
    ridged(spine,.089*k,.048*k,m,tap=.03)
    for i in range(3):
        for j in (-1,1):
            t=.058+.194*i+.029*j
            p=point(t);q=point(t+.173,j*(.137+.014*i));s=point(t+.34,j*.151)
            ridged(bez(p,q,s,s+V((dx*.051,-.02,dy*.051)),6),k*(.081-.008*i),k*.058,m)
    line([p+V((0,-.03*k,0)) for p in spine],[.026*k*(1-i/16) for i in range(len(spine))],lite,5)
def shellfan(x,y,z,w,h,m=lite,count=11,down=False):
    sg=-1 if down else 1
    edge=[]
    for i in range(count):
        a=-1.33+2.66*i/(count-1)
        q=sin(a)
        dx=w*q;dz=sg*h*(.121+.879*cos(a))*(1-.033*(i%2))
        p=V((x+dx*.09,y,z));end=V((x+dx,y-.044*w,z+dz))
        path=bez(p,p+V((dx*.21,-.121*w,dz*.45)),end+V((-.091*dx,-.167*w,-.231*dz)),end,9)
        ridged(path,w*.137,w*.092,m,tap=.198)
        edge.append((x+dx,y-.043*w,z+dz))
    line(curve(edge,3),.034*w,stone,7)
    for j in (-1,1):scroll(x+j*w*.178,y-.107*w,z+sg*h*.059,.224*w,.133*h,.052*w,stone,j*sg,pi if j>0 else 0)
def cartouche(y,z,w,h,material=stone):
    # Baroque quatrefoil field measured close to the remaining stone plinths.
    K=w/1.22
    for l,r,col in [(1,.021,limestone),(.93,.016,lite),(.775,.015,stone)]:
        P=[]
        for i in range(60):
            a=tau*i/60;c=cos(a);q=sin(a);b=.078*cos(4*a)+.028*cos(8*a)
            P.append((l*.413*w*math.copysign(abs(c)**.581,c)*(1+b),y-.042-(1-l)*.23,z+l*.395*h*math.copysign(abs(q)**.692,q)*(1+b)))
        closed(P,r*K,col)
        if l==1:frieze([(x,zz) for x,_,zz in P],y-.018,.061,stone)
        if l==.775:frieze([(x,zz) for x,_,zz in P],y-.054,.075,limestone)
    for k in [-1,1]:
        for j in [-1,1]:
            x=k*.293*w;zz=z+j*.231*h
            orb(x,y-.083,zz,.145*K,.043*K,.081*K,stone,16,7)
            scroll(x,y-.117,zz,.121*w,.186*h,.039*K,lite,k*j,0 if k>0 else pi,bead=False)
            petal(x,y-.138,zz,k*.104*w,j*.092*h,.047*K,.037*K,lite)
            petal(x,y-.136,zz,-k*.095*w,j*.13*h,.045*K,.029*K,stone,-.21*k*j)
    arc(0,y-.059,z,.244*w,.237*h,.026*K,lite,0,tau,28)
    for j in [-1,1]:
        orb(0,y-.094,z+j*h*.18,.181*K,.042*K,.073*K,stone,17,7)
        shellfan(0,y-.109,z+j*h*.18,.175*w,.141*h,material,7,down=j<0)
def table():
    group('F01　十二辰石座 · 缠枝绶带与须弥座')
    for side in [-1,1]:
        label='南' if side==1 else '北'
        a=V((side*EDGES[0][0],EDGES[0][1],0));b=V((side*EDGES[1][0],EDGES[1][1],0))
        L=(b-a).length;cen=(a+b)/2
        ang=-side*atan2(4.5,7.31)
        frame(*cen,ang)
        # Water-side footing, sawed stone panels, two projecting astragals and top bed.
        for z0,z1,d,e,m in [(-.55,-.081,1.89,.236,slate),(-.081,.123,1.772,.22,grey),(.123,.216,1.677,.175,wetstone),
                (.216,.273,1.568,.134,limestone),(.273,.312,1.549,.115,stone),(.312,.321,1.491,.112,deep),
                (.321,.98,1.399,.09,limestone),(.98,1.026,1.421,.103,stone),(1.026,1.085,1.502,.161,cream),
                (1.085,1.124,1.579,.197,deep),(1.124,1.209,1.627,.233,stone),(1.209,1.245,1.692,.26,lite)]:
            for i in range(3):
                cube((L+e)*(i-1)/3,0,(z0+z1)*.5,(L+e)/3-.003,d,z1-z0,m)
        for i in range(6):
            u=L*((i+.5)/6-.5)
            cube(u,-.703,.65,L/6-.013,.071,.653,stone)
            cube(u,-.744,.651,L/6-.143,.056,.547,lite)
            cube(u,-.777,.652,L/6-.196,.023,.479,stone)
            for j in [-1,1]:
                cube(u+j*(L/12-.043),-.749,.648,.066,.058,.631,limestone)
                cube(u+j*(L/12-.043),-.784,.648,.026,.031,.581,lite)
            for z in [.385,.915]:cube(u,-.764,z,L/6-.132,.061,.038,cream)
            for z,h,w,d,ma in [(1.241,.036,1.201,1.108,limestone),(1.277,.049,1.138,1.063,stone),(1.326,.016,1.035,.987,lite)]:
                cube(u,0,z+h/2,w,d,h,ma)
        for z in (.287,1.068,1.216):rod((-L/2-.04,-.762,z),(L/2+.04,-.762,z),.018,lite,8)
        frame()
        flush(label+'岸 · 六联雕花石座',.0065,cen)
        for seat in [s for s in g.seats if s['side']==side]:
            x,y,_=seat['origin'];frame(x,y,0,ang)
            cartouche(-.771,.65,1.137,.513)
            frame()
            flush(seat['name']+'座 · 如意头卷叶浮雕',0,(x,y,.64))
    return

LANDING_Z=3.807
AX=5.32
CY=-15.15
A=8.114
B=11.816
LO=-26.966
R=2.114
STEPS=[(i*.402/11,(i+1)*.402/11) for i in range(11)]+[(.402,.532)]+[(.532+i*.468/15,.532+(i+1)*.468/15) for i in range(15)]
def stair(side,t,q=0):
    a=t*pi/2
    return side*(AX+(A+q)*sin(a)),LO+(B+q)*cos(a)
def high(t):
    return LANDING_Z*max(0,1-(11*t/.402 if t<.402 else 11+15*max(0,t-.532)/.468)/26)
def run(side,d,width,h1,h2,m,count=75):
    rings=[]
    for t in sorted({i/count for i in range(count+1)}|{.402,.532}):
        a=stair(side,t,d-width*.5);b=stair(side,t,d+width*.5);z=high(t)
        rings.append([(*a,z+h1),(*b,z+h1),(*b,z+h2 if h2 is not None else -.147),(*a,z+h2 if h2 is not None else -.147)])
    skin(rings,m,True,True,False,side>0)
def shallow_basin(x,y,z,r,theta=0,factor=1,register=True):
    # A shallow scalloped basin on a ribbed neck, integral lip and visible interior.
    lathe(x,y,z,[(r*u,r*v) for u,v in [
        (-.236,.578),(-.061,.665),(0,.665),(.052,.714),(.16,.674),(.21,.524),(.265,.483),(.323,.544),(.4,.682),(.477,.845),
        (.549,.945),(.607,1.02),(.677,1),(.706,.957),(.696,.885),(.615,.846),(.5,.721),(.34,.523),(.319,.355)]],stone,36,factor,.054)
    for j in (1,-1):
        orb(x+j*.985*r*cos(theta),y+j*.985*r*sin(theta),z+.529*r,.117*r,.119*r,.189*r,lite,9,5,j*.81,theta)
    cyl(x,y,z+.61*r,.855*r,r*.045,water,32)
    for j in range(10):
        a=tau*j/10
        p=[(x+u*r*cos(a),y+u*r*sin(a)*factor,z+r*v) for u,v in ((.56,.257),(.75,.416),(.938,.547))]
        line(p,[r*.02,r*.067,r*.016],lite,5)
    if register:sources.append((world((x,y,z+r*.631)),r))
def post(x,y,z,w,k,ang=0):
    frame(x,y,z,ang)
    for a,b,span,m in [(0,.081,1.14,limestone),(.081,.162,1.095,stone),(.162,.21,1.032,cream),(.21,.824,1,stone),(.824,.918,1.089,limestone),(.918,1,1.186,lite)]:
        cube(0,0,(a+b)*k/2,w*span,w*span,(b-a)*k,m)
    for j in [-1,1]:
        cube(0,j*.504*w,.512*k,.739*w,.039,.51*k,limestone)
        cube(0,j*.541*w,.512*k,.679*w,.046,.445*k,lite)
    orb(0,-w*.561,k*.501,w*.197,w*.082,w*.189,stone,17,8)
    blossom(0,-w*.597,k*.501,w*.233)
    lathe(0,0,k,[(0,w*.34),(.063,w*.363),(.11,w*.248),(.167,w*.18),(.222,w*.21),(.26,w*.154)],stone,20)
    orb(0,0,k+.333,.142,.143,.159,lite,14,7)
    frame()
def coping_t(t,side,j,z):
    # Rocaille on the outside of small elevated troughs. Parameterised with the tangential frame.
    x,y=stair(side,t,j*(R+.387))
    dy=-(B+j*R)*sin(t*pi/2);dx=side*(A+j*R)*cos(t*pi/2)
    a=atan2(dy,dx)+(pi if j*side>0 else 0)
    frame(x,y,z,a)
    frieze([(-.299,.138),(-.176,.091),(0,.114),(.198,.092),(.315,.142),(.212,.207),(.062,.219),(0,.303),(-.173,.207)],.041,.138,limestone)
    for k in [-1,1]:
        orb(k*.209,-.033,.19,.062,.054,.043,stone)
        scroll(k*.094,-.008,.218,.167,.106,.037,stone,k,pi if k<0 else 0,bead=False)
        petal(k*.19,-.05,.213,k*.137,-.07,.056,.029,lite,-.11,5)
    frame()
def lion(side,x,y,z,k=.75):
    # Stylised grotto spouts at head of the outer watercourses. Contracted brow, curly stone mane.
    frame(side*x,y,z,-side*.48)
    lathe(0,0,0,[(0,.408),(.148,.314),(.339,.293),(.545,.334)],limestone,24)
    orb(0,0,.71,.394,.358,.462,stone,24,14)
    for i in range(15):
        a=(i-7)*.266
        xx=.45*sin(a);zz=.703+.435*cos(a)
        orb(xx,-.04,zz,.117,.172,.142,stone,12,8,a)
        scroll(xx,-.197,zz,.097,.101,.037,lite,-1 if a<0 else 1,pi*.67-a,bead=False)
    for j in [-1,1]:
        orb(j*.291,-.088,1,.104,.119,.145,lite,12,8,.47*j)
        orb(j*.151,-.281,.798,.147,.122,.114,deep,18,10,.42*j)
        orb(j*.142,-.393,.821,.053,.031,.053,stone,12,7)
        line(bez((j*.017,-.297,.862),(j*.096,-.451,.862),(j*.142,-.431,.967),(j*.325,-.262,.944)),.06,lite)
        orb(j*.112,-.339,.654,.164,.139,.113,lite,19,10,.197*j)
        orb(j*.182,-.304,.547,.138,.151,.103,stone,14,8,-j*.231)
        for i in range(3):
            curlp=[(j*.12,-.455,.63-i*.031),(j*.26,-.401,.592-i*.051),(j*.351,-.239,.71-i*.074)]
            line(curve(curlp,5),.013,stone,6)
        orb(j*.046,-.488,.741,.031,.024,.02,deep)
    orb(0,-.397,.75,.119,.1,.082,limestone,17,9)
    orb(0,-.302,.485,.193,.152,.081,lite,15,8)
    orb(0,-.381,.536,.108,.048,.062,shadow)
    arc(0,-.424,.537,.091,.053,.019,bronze,0,tau,18)
    for j in (-1,1):orb(j*.083,-.439,.573,.022,.021,.046,lite)
    a=world((0,-.438,.531))
    frame();flush(('南' if side>0 else '北')+' · 吐水石狮',0,(side*x,y,z))
    return a
def stair_ground():
    # Landing, laid-stone seams, westward axial descent and side watercourses.
    group('F02　主梯 · 门廊石台与水道')
    for y0,y1,h in [(-5.898,-.992,5.2),(-17.646,-12.424,LANDING_Z)]:
        cy=(y0+y1)/2;dep=y1-y0
        cube(0,cy,(h-.216)/2,10.638,dep,h-.216,limestone)
        for d,w,r,m in [(.214,.126,.15,limestone),(.122,.067,.229,stone),(.074,.038,.274,lite)]:
            cube(0,cy,h-d,10.642+r,dep+.065,w,m)
        for j in range(6):
            for i in range(8):
                cube((i-3.5)*1.341,y0+dep*(j+.5)/6,h-.043,1.337,dep/6-.005,.086,rand.choice([stone,stone,cream]))
    for j in range(13):
        y=-5.895-j*.504;z=lerp(5.2,LANDING_Z,(j+1)/13)
        cube(0,y-.251,(z-.12)/2,10.546,.515,z-.12,limestone)
        for k in range(6):
            cube((k-2.5)*1.769,y-.276,z-.063,1.765,.564,.122,stone if (k+j)%4 else cream)
            cube((k-2.5)*1.769,y-.552,z-.037,1.759,.052,.055,lite)
    # Real courses on the side cheeks.
    for side in [-1,1]:
        for j in range(13):
            y=-6.151-.504*j;z=lerp(5.2,LANDING_Z,(j+1)/13)
            cube(side*4.804,y,z+.229,.887,.509,.485,stone)
            cube(side*4.804,y,z+.496,.944,.536,.091,lite)
            cube(side*4.22,y,z+.005,.317,.511,.047,wetstone)
            for k in range(3):
                line([(side*(4.088+l*.034),y+.204-.17*k-.028*sin(l*pi*.27),z+.052) for l in range(9)],.018,stone,6)
        for y0,y1,h in [(-5.929,-1.61,5.2),(-17.5,-12.519,LANDING_Z)]:
            if h<4:continue
            for z,d,w,m in [(h+.122,.251,.677,limestone),(h+.27,.052,.684,stone),(h+.89,.149,.721,lite),(h+.984,.061,.762,stone)]:
                cube(side*4.958,(y0+y1)/2,z,w,abs(y0-y1),d,m)
            for i in range(10):
                lathe(side*4.958,y0+.209+i*.435,h+.291,[(0,.147),(.067,.146),(.104,.104),(.199,.123),(.315,.067),(.367,.061),(.429,.094),(.533,.117)],stone,14)
        for i in range(7):
            y=-6.169-i*1.008;z=lerp(5.2,LANDING_Z,(2*i+1)/13)
            a=len(sources)
            shallow_basin(side*4.808,y,z+.523,.443,pi/2)
            if i>0:outlets.append((sources[a-1],sources[a]))
        for y in [-1.895,-5.45]:post(side*4.958,y,5.2,.614,1.12)
    flush('中轴 · 石台踏跺与波纹侧槽',.0057,(0,-6.14,0))
    for side in [-1,1]:
        n='南' if side==1 else '北'
        b=lion(side,4.958,-5.405,6.37)
        outlets.append(((b,.08),sources[0 if side<0 else 7]))
        group(('F03　北' if side<0 else 'F04　南')+'抱梯 · 水槽与叠钵')
        centre=(side*10,-20,0)
        for i,(a,b) in enumerate(STEPS):
            # stone sits on a solid stepped backing with separate bull-nose stones
            z=high(a);t0=a-.00023;t1=b+.00015
            if i==11:cnt=6
            else:cnt=2
            p=[stair(side,t0+(t1-t0)*u/cnt,-R) for u in range(cnt+1)]+[stair(side,t1-(t1-t0)*u/cnt,R) for u in range(cnt+1)]
            prism(p,-.105,z-.088,limestone)
            for j in range(3):
                d0=-R+j*(2*R/3)+.0015;d1=d0+2*R/3-.003
                s0=t0+.0003;s1=t1-.00018
                r=[stair(side,s0+(s1-s0)*u/cnt,d0) for u in range(cnt+1)]+[stair(side,s1-(s1-s0)*u/cnt,d1) for u in range(cnt+1)]
                prism(r,z-.103,z,cream if (i+2*j)%5==0 else stone)
                prism([stair(side,b-.0025,d0),stair(side,b+.0018,d0),stair(side,b+.0018,d1),stair(side,b-.0025,d1)],z-.064,z+.001,lite)
        flush(n+' · 二段弧形石级与连廊平段',.0073,centre)
        for j in [-1,1]:
            for w,h1,h2,ma in [(.614,.267,None,limestone),(.682,.351,.242,stone),(.752,.401,.345,lite),(.683,.452,.4,deep),(.735,.513,.447,stone),(.778,.588,.513,cream),(.732,.608,.583,lite)]:
                run(side,j*R,w,h1,h2,ma)
            for d,r,z in [(R+.317,.054,-.027),(R+.322,.036,.189),(R+.381,.038,.525)]:
                line([(*stair(side,u/120,j*d),high(u/120)+z) for u in range(121)],r,stone,7)
            # wavy carved runnel follows the water bowls on both edges of each flight.
            run(side,j*1.575,.335,.168,.016,wetstone)
            run(side,j*1.575,.283,.194,.153,water)
            run(side,j*1.393,.062,.207,-.014,lite)
            for ii in range(121):
                t=(ii+.5)/121
                pts=[]
                for k in range(9):
                    u=t+.00156*sin(k*pi/4)
                    pts.append((*stair(side,u,j*(1.435+.0361*k)),high(u)+.208))
                line(pts,.0158,lite,6)
            for t in (0,1):
                x,y=stair(side,t,j*R);z=high(t)
                post(x,y,z,.727,1.07)
            if j==1:
                x,y=stair(side,0,R)
                key=(x,y,LANDING_Z+1.09)
        flush(n+' · 双水槽与云纹槛墙',.0031,centre)
        for j in [-1,1]:
            prev=None
            for t in [.052,.143,.235,.326,.404,.516,.602,.684,.768,.852,.944]:
                p=stair(side,t,j*R);z=high(t)
                ang=atan2(-(B+j*R)*sin(pi*t/2),side*(A+j*R)*cos(pi*t/2))
                shallow_basin(*p,z+.6,.449 if j<0 else .488,ang)
                if prev:outlets.append((prev,sources[-1]))
                prev=sources[-1]
                coping_t(t,side,j,z)
            # elongated central troughs on the pause in the stair
            tt=.461
            p=stair(side,tt,j*R)
            a=atan2(-(B+j*R)*sin(pi*tt/2),side*(A+j*R)*cos(pi*tt/2))
            frame(*p,high(tt),a)
            for z,w,d,h,m in [(.706,1.421,.705,.224,limestone),(.828,1.559,.816,.071,lite),(.869,1.428,.662,.024,water)]:
                cube(0,0,z,w,d,h,m)
            for q in [-1,1]:
                for k in range(18):orb((k-8.5)*.078,q*.392,.777,.047,.031,.085,stone,8,4,-.41)
            frame()
        flush(n+' · 莲瓣承水钵与槛墙卷草',0,centre)

# The pearl shell. Lobes wind outward from the hinge, with distinct stone thickness inside and out.
SX=1.918;SY=-18.903;SZ=1.692
def clam(a,t,ext=0):
    f=sin(a);c=cos(a)
    r=(sin(t*1.476)*.99+.01)**.965
    scallop=.045*cos(22*a)+.008*cos(44*a)
    r*=1+scallop*(.45+.55*t)
    v=1-cos(t*pi*.5)
    x=(SX+.103*ext)*r*f
    y=SY+(1.096+.075*ext)*r*c+.085*(1-t)
    z=SZ+(.14*t+.86*v)*(1.093+.602*c)+scallop*1.321*t**3-.143*ext-.031*ext*(1-t)
    return (x,y,z)
def fish(side,cy=-17.985):
    # Horizontal fish in low relief. Separate scales, brow, gills, rays and returned split tail.
    def section(t):
        v=sin(pi*t)**.5
        return .117+1.179*t,cy-.035*sin(t*pi),5.7+.217*(1-t)+.062*sin(t*pi),.235*v*(.46+.84*t),.259*v*(.56+.71*t)
    def on(t,a,raised=0):
        x,y,z,ry,rz=section(t)
        return side*x,y-(ry+raised)*cos(a),z+(rz+raised)*sin(a)
    rings=[[on(.005+.99*i/32,tau*j/24) for j in range(24)] for i in range(33)]
    skin(rings,stone,True,True,True,side>0)
    for i in range(8):
        for j in range(8):
            a=(j-3.5)*.341+.17*(i%2)
            t=.233+i*.067
            path=[on(t+.042*sin(pi*k/8),a+.224*cos(pi*k/8),.009) for k in range(9)]
            line(path,.011,lite,6)
    for i in range(11):
        t=.294+i*.038
        p=V(on(t,1.359))
        q=p+V((side*(-.161+.125*i/10),.023,.061+.105*sin(pi*i/10)))
        line([p-V((0,0,.046)),p.lerp(q,.59)+V((-.02*side,.01,.013)),q],[.038,.033,.011],stone,7)
    for i in range(8):
        a=-.5-i*.091
        p=V(on(.68,a,.006))
        q=V(on(.48,a,.105))+V((-.152*side,0,-.058))
        line([p,between(p,q,.48)+V((.01,-.047,.021)),q],[.045,.034,.009],lite,7)
    for k in [0,.037]:
        line([on(.85-.117*sin(pi*i/20)+k,-1.23+2.4*i/20,.017) for i in range(21)],.019,lite,8)
    orb(side*1.097,cy-.202,5.821,.106,.065,.082,limestone,16,9)
    orb(side*1.097,cy-.249,5.823,.054,.037,.048,deep,14,9)
    arc(side*1.096,cy-.241,5.82,.114,.089,.021,stone,0,pi,16)
    orb(side*1.299,cy-.048,5.692,.124,.115,.061,deep,16,9)
    arc(side*1.292,cy-.148,5.697,.123,.075,.021,lite,0,tau,21)
    for j in [-1,1]:
        for i in range(7):
            q=i/6
            path=bez((side*.419,cy-.019,5.906),(side*-.074,cy+.03*j,5.891),(-side*.121,cy+.085*j,6.237),
                    (side*(.231+.287*q)*j,cy+.044*j,6.143+.173*q+.063*j),12)
            line(path,[.033+.023*sin(pi*t/12)-.024*t/12 for t in range(13)],lite if i%3==2 else stone,8)
    for j in range(2):
        p=bez((side*1.286,cy-.077,5.701),(side*(1.51-.061*j),cy-.236,5.71),(side*1.493,cy-.076,5.532),(side*1.321,cy-.095,5.504),13)
        line(p,[.031-i*.00142 for i in range(14)],stone,7)
def screen():
    group('F05　翻尾双鱼 · 迎面异形栏板')
    # Shoulder mouldings and a single carved mirror panel centered on the shell.
    y=-17.69
    outline=[(-2.711,3.598),(-2.711,4.028),(-2.387,4.192),(-2.191,4.442),(-2.101,4.911),
             (-1.932,5.089),(-1.583,5.067),(-1.361,5.465),(-.999,5.453),(-.454,5.532),(0,5.692)]
    P=outline+[(-x,z) for x,z in outline[-2::-1]]
    frieze([(-2.711,-.072)]+P+[(2.711,-.072)],y,.473,stone)
    for i in [-1,1]:
        for x in [2.415,2.743]:
            xx=i*x
            stripe(xx,y-.216,2.176,.237,.235,3.901,cream)
            stripe(xx,y-.31,3.987,.291,.226,.123,limestone)
        # corner scrolls sweep down to the pillar capitals
        sidepath=curve([(i*5.30,y-.063,3.727),(i*4.456,y-.106,3.739),(i*3.027,y-.135,4.061),(i*2.594,y-.218,4.173)],9)
        for r,dz,ma in [(.151,-.208,limestone),(.102,-.039,cream)]:
            line([(x,u,z+dz) for x,u,z in sidepath],r,ma,10)
    for dz,r,dy,m in [(0,.119,.29,lite),(-.144,.061,.31,limestone),(-.228,.038,.261,deep),(-.273,.031,.282,cream)]:
        line(curve([(x,y-dy,z+dz) for x,z in P],6),r,m,10)
    # A shallow return on the unseen gallery side follows the same profile as the front.
    # Keep the unrecorded face restrained. There is no invented emblem or inscription.
    for dz,dy,r,m in [(0.,.187,.074,lite),(-.173,.232,.047,cream),(-.247,.228,.024,limestone)]:
        line(curve([(x,y+dy,z+dz) for x,z in P],6),r,m,10)
    for sg in (-1,1):
        line([(sg*1.711,y+.228,3.772),(sg*1.711,y+.231,4.862)],.032,cream,8)
        line([(sg*.029,y+.225,3.761),(sg*2.514,y+.225,3.761)],.058,cream,8)
        line([(sg*.026,y+.236,3.849),(sg*2.613,y+.236,3.849)],.026,limestone,8)
    for i in [-1,1]:
        orb(i*1.478,y-.265,4.646,.757,.21,.298,stone,26,11,-i*.415)
        orb(i*1.917,y-.242,4.579,.406,.092,.383,stone,20,10)
        scroll(i*1.819,y-.399,4.667,.499,.472,.128,lite,i,pi if i<0 else 0)
        scroll(i*2.307,y-.335,4.28,.269,.324,.083,cream,-i,0 if i<0 else pi)
        for x0,y0,z0 in [(.556,y-.472,4.069),(.365,y-.423,4.663)]:
            rod((i*x0,y-.213,z0),(i*x0,y0,z0),.041,stone,10)
        frond(i*.556,y-.418,4.069,i*1.358,4.551,.837,lite,i)
        frond(i*.365,y-.364,4.663,i*1.516,5.207,.972,stone,-i)
        line([(i*(.843+1.468*(v/28)),y-.249,4.127-.071*sin((v/28*1.111-.055)*pi)) for v in range(29)],.054,stone,10)
        for j in range(13):
            q=j/12
            orb(i*(.916+1.32*q),y-.313,4.126-.071*sin(q*pi),.045,.032,.046,lite,8,5)
        for j in range(3):
            stem=(i*.422,y-.412,4.159+j*.082)
            line([(i*.408,y-.192,4.159+j*.082),stem],.04,limestone,8)
            line(bez((i*.422,y-.412,4.159+j*.082),(i*.879,y-.324,4.534+j*.088),
                     (i*1.57,y-.293,3.997+j*.105),(i*1.729,y-.382,4.233+j*.076)),.021,stone,7)
        fish(i)
    shellfan(0,y-.39,5.604,.966,.825,lite,13,True)
    # The spout's rosette grows out of a stepped torus with its inner path left open.
    for rad,d,dy in [(.396,.155,.259),(.316,.135,.417),(.208,.082,.531)]:
        arc(0,y-dy,4.294,rad,rad,d,limestone,0,tau,45)
    # Twisted petals and nested rim of the actual water throat.
    for r,ma,d in [(.465,limestone,.041),(.347,lite,.074),(.263,deep,.082),(.19,stone,.061)]:
        arc(0,y-.475-(.48-r)*.445,4.294,r,r,d,ma,0,tau,48)
    for i in range(15):
        a=tau*i/15
        petal(.234*sin(a),y-.561,4.294+.234*cos(a),.367*sin(a+.214),.367*cos(a+.214),.114,.149,stone,.21,10)
    orb(0,-18.326,4.294,.156,.075,.156,shadow,18,11)
    arc(0,-18.383,4.294,.107,.107,.026,bronze,0,tau,24)
    # Calyx of small bowl and catch.
    lathe(0,-18.44,3.137,[(0,.317),(.088,.276),(.179,.472),(.267,.601),(.347,.757),(.413,.812),(.467,.808),
        (.493,.761),(.461,.686),(.342,.559),(.29,.48)],stone,60,.874,.042)
    lathe(0,-18.44,3.546,[(0,.69),(.051,.74)],water,48,.869)
    for i in range(18):
        a=tau*i/18
        line([(w*sin(a),-18.446-.881*w*cos(a),z) for w,z in [(.216,3.216),(.462,3.28),(.612,3.401),(.753,3.491)]],[.043,.085,.066,.031],lite,7)
    flush('双鱼 · 洋花出水口与卷草栏板',0,(0,y,3.98))
    group('F06　石蚌与叠石')
    n=264
    inner=[[clam(tau*i/n,j/28) for i in range(n)] for j in range(29)]
    outer=[[clam(tau*i/n,j/28,1) for i in range(n)] for j in range(29)]
    skin(inner,wetstone,True,False,True,False)
    skin(outer,stone,True,False,True,True)
    # Each return has multiple edge loops so the lip catches grazing sunlight.
    lip=[]
    for k in range(9):
        t=k/8
        lip.append([V(clam(tau*i/n,1,t))+V((.033*sin(tau*i/n),.029*cos(tau*i/n),.051))*sin(t*pi) for i in range(n)])
    skin(lip,lite,True,False,True,False)
    for j in range(22):
        a=j*tau/22
        for q in [0,1]:
            rr=np.linspace(.011,.044,27).tolist()
            line([clam(a,tt/28,q) for tt in range(2,29)],rr,stone if q else cream,8)
        # Converging grooves and strings of stone pearls away from the falling sheet
        for t in range(7):
            p=V(clam(a,.542+.054*t,0))
            p-=V((sin(a)*.016,cos(a)*.011,-.022))
            r=.026+.0031*t
            orb(*p,r,r,r*1.14,lite,9,5)
        for j0 in [-1,1]:
            line([clam(a+.099*j0,k/24,1) for k in range(4,25)],.024,cream,6)
    for j in range(3):
        # Water-worn overlapping scallop pendant beneath the mouth
        cy=SY-1.251-j*.049
        for i in range(-14,15):
            a=i*.099;d=.72-.157*j
            p=(.114*sin(a),cy,2.249-.05*cos(a))
            q=(d*sin(a),cy+.057,2.289-d*.846*cos(a))
            path=bez(p,(d*.331*sin(a),cy-.083,2.235-d*.371*cos(a)),(d*.85*sin(a),cy-.046,2.284-d*.73*cos(a)),q,10)
            ridged(path,.075-.0145*j,.061-.007*j,stone if j!=1 else lite,tap=.274)
            if i%2==0 and j==0:
                b=path[-3]+V((0,-.041,0))
                orb(*b,.036,.023,.044,lite,9,5)
        arc(0,cy-.02,2.29,d,d*.851,.036,lite,pi+.201,tau-.201,51)
    lathe(0,SY,1.331,[(0,1.313),(.061,1.41),(.156,1.412),(.213,1.361),(.312,1.243),(.355,1.13),(.418,.976)],wetstone,64,.614)
    flush('迎水汉白玉蚌壳 · 内外槽瓣与三重珠裙',0,(0,SY,1.8))
    grotto()
def lakerock(x,y,z,r,ry,rz,ma=rock,detail=12,tumble=0):
    # Fractured porous blocks, deliberately uneven, no identical repeated stone profile.
    off=U(-1,1);pitch=U(-.32,.27);rows=[]
    for j in range(detail):
        q=pi*(j/(detail-1)-.5)*.966;row=[]
        for k in range(detail+3):
            a=tau*k/(detail+3)
            def jag(v):return math.copysign(abs(v)**.822,v)
            n=U(.914,1.114)+.128*sin(4*a+q*1.055+off*5.47)*cos(2*q)+.08*cos(4*q+2*a+off*3)+.054*sin(7*a+9*q)
            u=r*jag(cos(a)*cos(q))*n;v=ry*jag(sin(a)*cos(q))*n;t=rz*jag(sin(q))*n
            row.append((x+u*cos(tumble)+t*sin(tumble),y+v+t*pitch,z+t*cos(tumble)-u*sin(tumble)))
        rows.append(row)
    skin(rows,ma,True,True,True)
def grotto():
    for j in range(4):
        for i in range(15):
            a=pi*(i+U(-.31,.29))/14
            k=(1.05-.141*j)*U(.884,1.05)
            x=(2.752-j*.291)*cos(a);y=-18.051-(2.818-j*.341)*sin(a)
            z=.014+.31*j+U(-.121,.146)
            lakerock(x,y,z,U(.318,.589)*k,U(.41,.796)*k,U(.454,.816)*k,rock,12,U(-.71,.71))
    for i in range(70):
        a=U(0,pi);k=U(.807,1.19)
        x=2.61*cos(a)*k;y=-18.18-2.5*sin(a)*k
        lakerock(x,y,1.8-k*1.228,U(.147,.318),U(.155,.293),U(.187,.618),rock,9,U(-.551,.566))
    flush('蚌下叠石 · 泄水山子',0,(0,-19,.7))

# Pool plan. All lengths and the nozzle axis share the same datums as the animated water.
def poolplan():
    arcpts=[(5.852*sin(t*pi/2),-29.074-2.27*cos(t*pi/2)) for t in [i/34 for i in range(35)]]
    cheek=[(6.506,-29.074),(7.95,-29.074),(8.47,-29.074)]
    ret=[(8.47+2.24*sin(pi*t/2),-26.21-2.864*cos(pi*t/2)) for t in (i/21 for i in range(1,22))]
    return arcpts+cheek+ret+[(10.71,-24.4),(10.457,-23.709)]
def water_outline():
    right=poolplan()+[(9.812,-23.46),(2.52,-18.95),(2.514,-17.79)]
    return right+[(-x,y) for x,y in right[:0:-1]]
def segment(P,k):
    # polyline distance
    q=[V(p) for p in P]
    L=sum((c-b).length for b,c in zip(q,q[1:]))
    d=k*L
    for b,c in zip(q,q[1:]):
        w=(c-b).length
        if d<=w+1e-6:return b.lerp(c,d/w),atan2((c-b)[1],(c-b)[0])
        d-=w
    return q[-1],pi/2
def ribbon(path,d1,d2,h1,h2,m,flip=False):
    rows=[]
    for i,p in enumerate(path):
        xx,yy=path[min(len(path)-1,i+1)];x,y=path[max(i-1,0)]
        q=V((yy-y,x-xx)).normalized()
        a=V(p)+q*d1;b=V(p)+q*d2
        rows.append([(*a,h1),(*b,h1),(*b,h2),(*a,h2)])
    skin(rows,m,True,True,False,not flip)
def dolphin(k):
    # Xi-shui shou on the rim. Raised paired water beast, ridged whisker, scrolling tail.
    a=k
    tail=bez((a*-.062,.056,.191),(a*.637,.031,.76),(a*.776,.039,.206),(a*.983,.042,.313),18)
    line(tail,[.14-.006*i for i in range(19)],stone,11)
    for t in [.19,.27,.355,.452,.566,.677]:
        x,y,z=tail[int(17*t)]
        orb(x,y-.056,z,.071,.077,.061,stone,10,5)
        petal(x,y-.09,z,a*.084,.161*(1.32-t),.052,.039,cream,.114)
    for j in [1,-1]:
        scroll(.932*a,0,.31+j*.097,.219,.18,.049,lite,j*a,pi*.72 if j>0 else -.527*pi)
    orb(-.129*a,0,.192,.239,.145,.162,stone,16,10,-a*.192)
    orb(-.324*a,-.062,.123,.162,.106,.082,lite,17,9)
    orb(-.262*a,-.133,.243,.056,.032,.053,deep,10,6)
    arc(-.245*a,-.153,.232,.102,.071,.02,lite,0,pi,13)
    for j in range(4):
        line(bez((-.116*a,-.131,.163),(.081*a,-.152,.273),(.178*a,-.091,.089+.028*j),(.292*a,-.031,.118+.073*j),8),[.031-.002*t for t in range(9)],cream,6)
def connecting_surf(halfpath,side):
    """Long low breakers sampled along the curved curb. Their short leaves overlap the larger volutes."""
    stations=[.0,.049,.176,.315,.466,.592,.712,.82,.916,.968]
    for j,(x0,x1) in enumerate(zip(stations,stations[1:])):
        # Stagger the spume scallops and divide a crest into a raised billow, a pale vein, and two cut leaves.
        span=x1-x0
        for k in range(1 if j in (0,8) else 2):
            n=28
            def sea(t):
                u=(t+k)/(1 if j in (0,8) else 2)
                p,ang=segment(halfpath,x0+u*span)
                dx=sin(ang);dy=-cos(ang)
                b=.061+.045*cos(4*pi*t+.38+j)
                h=.611+.009*cos(t*tau)+(.086+.019*cos(5*j+3*k))*sin(pi*t)**2
                return V((side*(p.x+b*dx),p.y+b*dy,h))
            path=[sea(i/n) for i in range(n+1)]
            line(path,[.062+.029*sin(pi*i/n)**2 for i in range(n+1)],stone,9)
            for m in [-1,1]:
                fr=[]
                for i,p in enumerate(path):
                    t=i/n;d=(path[min(n,i+1)]-path[max(i-1,0)]).normalized()
                    fr.append(p+V((side*d.y,-side*d.x,0))*(m*.046)+V((0,0,.051+.016*sin(t*pi))))
                line(fr,[.023+.011*sin(pi*i/n) for i in range(n+1)],lite,7)
            xy,a=segment(halfpath,x0+((k+.51)/(1 if j in (0,8) else 2))*span)
            frame(xy.x*side,xy.y,.599,a*side)
            orient=side*(1 if (k+j)%2==0 else -1)
            scroll(.079*orient,-.01,.179,.203,.139,.043,lite,orient,pi if orient<0 else 0)
            for i in range(3):
                petal(.077*orient,-.021,.083,-orient*(.299+.071*i),.147-.052*i,.057,.049,cream,-orient*.156)
            frame()
def pool():
    group('F07　水池 · 花边压沿与水兽')
    # The upper surface of the paving receives the same short-wave field as the water above it.
    g.bed=[g.material('01k-%d　水底青白石'%i,h,.41,0,1) for i,h in enumerate(['ADA99B','97978D','C2BDB0','BAB7A6'])]
    # Bed, diaphragm and radial drainage joints, extending under the walls.
    contour=water_outline()
    prism(contour,-.747,-.408,slate)
    # Clip each bed tile against the outline, using a sweep in y bands.
    def half(y):
        for p,q in zip(contour,contour[1:]):
            if p[1]<=y<q[1] and p[0]>=0:return lerp(p[0],q[0],(y-p[1])/(q[1]-p[1]))
        return .03
    for j in range(36):
        y=-31.336+.378*j;yy=y+.375
        w=max(0,half(y)+.073);v=max(0,half(yy)+.073)
        for i in range(-16,16):
            x=(i+(j%2)*.5)*.788;xx=x+.783
            if x>max(w,v) or xx<-max(w,v):continue
            def clamp(x,r):return max(-r,min(x,r))
            P=[(clamp(x,w),y),(clamp(xx,w),y),(clamp(xx,v),yy),(clamp(x,v),yy)]
            pp=list(dict.fromkeys(P))
            if len(pp)>=3:prism(pp,-.415,-.355+U(-.009,.007),rand.choice(g.bed))
    # Backing courses behind the screen, joining the retaining cheek of each flight.
    for side in [-1,1]:
        p=[(side*2.46,-18.973),(side*9.852,-23.43),(side*10.522,-23.982)]
        p+=[stair(side,.797-.79*t/48,-R-.311) for t in range(49)]
        p+=[(side*2.464,-17.628)]
        prism(p,-.501,1.124,limestone);prism(p,1.123,1.192,stone)
        # low gallery above the back of the statue ledge
        a=V((side*2.642,-18.233));b=V((side*10.204,-22.907))
        P=[tuple(a),tuple(b)]+[stair(side,.744-.74*t/40,-R-.299) for t in range(41)]+[(side*2.642,-17.601)]
        prism(P,1.186,1.227,cream)
    flush('砌池 · 青石池底与两翼平台',.0036,(0,-24,-.4))
    halfpath=poolplan()
    for side in [-1,1]:
        path=[(x*side,y) for x,y in halfpath]
        for low,high,d1,d2,m in [(-.632,-.159,-.261,.38,slate),(-.159,.06,-.251,.352,grey),(.06,.22,-.226,.331,limestone),
                (.22,.287,-.219,.312,wetstone),(.287,.402,-.207,.31,stone),(.402,.448,-.241,.339,deep),
                (.448,.515,-.273,.372,stone),(.515,.557,-.262,.36,lite),(.557,.603,-.241,.339,stone)]:
            ribbon(path,side*d1,side*d2,low,high,m,side<0)
        for j in range(21):
            p,ang=segment(path,(j+.5)/21)
            frame(*p,0,ang)
            cube(0,-.055*side,.323,.006,.631,.497,deep)
            frame()
    flush('三折弧岸 · 束腰及压沿',0,(0,-28,0))
    for side in [-1,1]:
        connecting_surf(halfpath,side)
        for i,u in enumerate((.049,.176,.315,.466,.592,.712,.82,.916)):
            xy,a=segment(halfpath,u)
            frame(xy[0]*side,xy[1],.597,a*side)
            if i in (2,6):
                dolphin(side if i==2 else -side)
            else:
                k=side if i%2==0 else -side
                scroll(0,0,.202,.383,.263,.085,lite,k,pi if k<0 else 0)
                frond(-k*.081,0,.01,-k*.925,.061,.669,stone,k)
                petal(-k*.27,0,.061,-k*.623,.076,.091,.095,lite,-k*.117)
                p=bez((-.448,0,.042),(-.04,.023,.018),(.161,.024,.051),(.482,.023,.067),10)
                line(p,.064,stone,8)
                if i in (1,4):
                    orb(.012,-.083,.061,.155,.097,.067,stone,14,7)
                    shellfan(.012,-.117,.05,.261,.229,lite,9)
            frame()
        flush(('南' if side==1 else '北')+'岸 · 压浪水兽与翻卷浪纹')
    # Metal bowl receiving the clock, surrounded by a second stone dish.
    group('F08　汇流 · 壶式承露盂与溢水')
    x,y,z=BASIN
    lathe(x,y,-.404,[(0,.904),(.24,.89),(.338,.746),(.43,.86),(.536,.827),(.657,.766),(.712,.714),
                        (.798,.612),(.894,.664),(.949,.681),(1.046,.465),(1.111,.411),(1.233,.446)],wetstone,68,1,.028)
    lathe(x,y,.591,[(0,.645),(.05,.666),(.079,.661),(.109,.514),(.136,.466),(.241,.399),(.303,.434),(.345,.561),
                    (.407,.671),(.491,.738),(.514,.801),(.573,.829),(.608,.855),(.642,.841),(.643,.795),(.612,.766),
                    (.566,.698),(.525,.615),(.472,.463),(.437,.111)],bronze,112,1,.009)
    for i in range(30):
        a=tau*i/30;frame(x,y,.59,a)
        ridged(bez((0,-.445,.331),(0,-.694,.353),(0,-.693,.471),(0,-.816,.558),7),.073,.039,bronzelight,tap=.076)
        orb(0,-.798,.559,.049,.048,.052,bronze,9,5)
        if i%2==0:petal(0,-.47,.111,.01,.207,.041,.028,bronze,.2,6)
    frame()
    for h,r,t,m in [(.328,.664,.032,stone),(.59,.637,.04,bronze),(.692,.523,.024,bronzelight),(.893,.457,.025,bronzelight),
            (1.135,.811,.029,bronzelight),(1.191,.85,.019,bronze),(1.215,.833,.017,bronzelight)]:
        loop(x,y,h,r,r,t,m)
    flush('鎏铜花盆式集水盂',0,(0,y,.41))
    # Channel mouths, shells and octagonal tripod-censers at the foot of the stairs.
    channels()
    censers()
def side_path(i,side):
    t=pi*i
    return (side*(14.938+6.905*sin(t)),-19.818-7.328*cos(t))
def channels():
    group('F09　内斜泄水池与石堰')
    for j in [-1,1]:
        P=[side_path(i/56,j) for i in range(57)]
        for a in [-1,1]:
            for lo,hi,r0,r1,m in [(-.156,.134,1.32,1.712,grey),(.134,.237,1.307,1.726,stone),(.237,.281,1.289,1.773,cream)]:
                ribbon(P,r0*a*j,r1*a*j,lo,hi,m,a*j<0)
        ribbon(P,-1.397*j,1.397*j,-.419,-.102,slate,j<0)
        ribbon(P,-1.329*j,1.329*j,-.11,.179,water,j<0)
        for k in [0,1]:
            x,y=side_path(k,j)
            cube(x,y,.087,.319,3.46,.394,limestone)
            for m in range(17):
                a=U(0,tau);r=U(.13,1.51)
                lakerock(x+j*.18+r*.85*cos(a),y+r*.817*sin(a),.121+U(0,.75)*(1.71-r),U(.23,.57),U(.307,.586),U(.29,.631),rock,9,U(-.8,.79))
        flush(('南' if j>0 else '北')+' · 弧形泄水池与石组',0,(j*18,-20,0))
def censers():
    group('F10　池西 · 双鼎及八方石座')
    for side in [-1,1]:
        x=side*14.941;y=-29.756
        frame(x,y,0,pi/8)
        lathe(0,0,0,[(0,1.392),(.165,1.383),(.233,1.235),(.312,1.221),(.374,1.262),(.471,1.209),
                         (.519,1.153),(.653,1.076),(.941,.971),(1.213,.948),(1.381,1.024),(1.419,1.093),(1.515,1.186),
                         (1.631,1.171),(1.696,1.206),(1.763,1.164)],stone,8)
        for h,r,m in [(.293,1.281,limestone),(.481,1.22,lite),(1.397,1.107,deep),(1.592,1.201,lite)]:
            cyl(0,0,h,r,.049,m,8)
        for i in range(8):
            frame(x,y,0,tau*i/8)
            line([(-.373,-1.057,.533),(-.333,-.927,.941),(-.337,-.945,1.355)],.027,lite,7)
            line([(.373,-1.057,.533),(.333,-.927,.941),(.337,-.945,1.355)],.027,lite,7)
            frieze([(-.36,.52),(-.35,.91),(-.336,1.389),(.336,1.389),(.35,.91),(.36,.52)],-.861,.195,limestone)
            for j in [-1,1]:
                rod((.195*j,-.926,.688),(.195*j,-1.038,.688),.062,stone,9)
                line([(.366*j,-1.059,.532),(.346*j,-.928,.954),(.341*j,-.907,1.38)],.052,stone,8)
            orb(0,-.937,1.175,.159,.074,.126,stone)
            blossom(0,-.973,1.188,.171,stone,7)
            for j in [-1,1]:
                frond(0,-.981,1.149,j*.234,.737,.411,stone,j)
                scroll(j*.195,-1.033,.701,.114,.092,.033,lite,j,0 if j>0 else pi,bead=False)
        frame(x,y,0,pi/8)
        lathe(0,0,1.749,[(0,.733),(.111,.77),(.196,.624),(.379,.643),(.538,.772),(.635,.894),(.764,.898),
              (.905,.782),(1.039,.641),(1.313,.582),(1.356,.723),(1.49,.778),(1.552,.651),(1.753,.586),(1.893,.427),
              (1.974,.273),(2.127,.221),(2.212,.296),(2.266,.275),(2.347,.163)],bronze,8)
        for h,r,m in [(1.827,.861,patina),(2.301,.817,bronzelight),(2.522,.918,bronzelight),(3.078,.714,bronzelight),(3.217,.787,bronzelight),(3.661,.467,bronzelight)]:
            cyl(0,0,h,r,.039,m,8)
        orb(0,0,4.186,.174,.18,.225,bronze,14,7)
        for i in range(8):
            frame(x,y,0,tau*i/8)
            orb(0,-.593,3.404,.14,.065,.13,bronze)
            scroll(.0,-.791,2.447,.191,.166,.041,bronzelight,-1,0,bead=False)
            for j in [-1,1]:
                petal(j*.087,-.622,2.641,j*.103,.356,.087,.113,bronzelight,.36*j,8)
                petal(j*.073,-.592,3.288,j*.043,.319,.083,.055,bronzelight,.162*j,7)
                rod((j*.291,-.755,2.379),(j*.229,-.621,3.108),.046,bronze,8)
            if not i%2:
                p=curve([(0,-.621,2.31),(0,-1.044,2.656),(0,-1.284,3.253),(0,-1.122,3.591),(0,-.774,3.249)],8)
                line(p,.072,bronze,9)
                rod((0,-1.284,3.251),(0,-1.037,3.246),.062,bronze,9)
                rod((0,-.556,3.036),(0,-1.066,3.036),.037,bronze,10)
                scroll(0,-1.049,3.106,.173,.272,.058,bronzelight,-1,-.19)
                line(curve([(0,-.589,3.391),(0,-.751,3.933),(0,-.377,4.123),(0,-.254,3.816)]),.048,bronze)
                frond(.141,-1.223,2.847,-.033,3.502,.673,bronze,1)
        frame();flush(('南' if side>0 else '北')+' · 八方铜鼎与卷叶高足',0,(x,y,0))

def pipework(mouths):
    group('F11　暗管 · 锡海来水与配水示意')
    g.col.hide_render=True
    g.col.hide_viewport=True
    # Pipe path inferred from hydraulic function. It is not an excavated pipe survey.
    for side in [-1,1]:
        a=V((0,-17.6,-.84))
        prev=V((side*1.671,-18.723,-.84))
        pts=[a,prev]
        for s in [seat for seat in g.seats if seat['side']==side]:
            x,y,z=s['origin'];p=V((x,y,-.84))
            pts.append(p);name=s['name']
            dest=V(mouths.get(name,(x,y,z+.92)))
            dest-=V((sin(s['yaw']),-cos(s['yaw']),.456)).normalized()*.081
            pipe=V((x,y,dest.z-.067))
            line([p,(x,y,z),pipe.lerp(V((x,y,z)),.11),pipe.lerp(dest,.096),dest.lerp(pipe,.262),dest],
                 [.044,.034,.034,.022,.018,.013],bronze,12)
            for h in (-.59,.055,z-.209,z+.023):
                cyl(x,y,h-.036,.061,.072,bronze,12)
                cyl(x,y,h,.069,.022,patina,12)
            orb(x,y,-.84,.114,.117,.127,bronze,14,7)
        line(pts,.091,bronze,16)
        for i in range(6):
            x,y,z=pts[i+2];p=V((x,y,z));q=pts[i+1];p2=p.lerp(q,.11)
            rod(p2,p.lerp(q,.21),.108,bronzelight,14)
    # central rising main and separate riser to the catch bowl
    line([(0,-17.6,-.84),(0,-17.548,1.638),(0,-17.649,4.182),(0,-17.728,4.293),(0,-18.368,4.294)],.058,bronze,16)
    line([(0,-17.6,-.84),(0,-28.531,-.84),(0,-28.73,-.687),(0,-28.73,.532)],.056,bronze,16)
    flush('配水示意 · 暗管、十二分支与接头',0,(0,-17.6,-.84))
def build(g, mouths=None):
    frame();sources.clear();outlets.clear();ornaments.clear()
    table();stair_ground();screen();pool()
    pipework(mouths or {})
    frame()
    return {'basins':sources,'channels':outlets}
