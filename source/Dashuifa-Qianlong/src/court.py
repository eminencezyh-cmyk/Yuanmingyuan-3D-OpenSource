"""Walls, bowed connecting paths, axial cut and low ancillary portals.
U east, V north. X south Y east. Heights beyond the scored plan remain inferred.
"""
from craft import *
from arbor import perimeter,celery,ding
import random
def wall(a,b,nm,detail=True,z=-.038):
    c,d=a;u,v=b
    bay((c+u)/2,(d+v)/2,z,atan2(v-d,u-c))
    perimeter(dist(a,b),detail)
    flush(nm,.0043,center=local((c+u)/2,(v+d)/2,z))
    release()
def portal(u,v,z,w,title):
    # Modest secondary timber gate punctuating the southern wall.
    bay(u,v,z,pi)
    for side in (-1,1):
        x=side*(w/2+.351)
        for d,t,h in ((.916,0,.218),(.791,.217,.136),(.671,.351,2.257),(.786,2.608,.107),(.872,2.71,.177)):
            pad(x,0,t,d,1.095,h,g.brick if t==.351 else limestone,.036)
        d=side*w/4
        for j in range(7):
            cube(d+(j-3)*w/14,.023,1.194,w/14-.004,.202,2.405,g.redwood)
        for j in (-1,1):
            cube(d+j*w/4,-.081,1.183,.083,.117,2.375,g.redwood)
            cube(d+j*w/4,.109,1.183,.092,.164,2.387,g.timber)
        for h in (.149,1.23,2.211):
            cube(d,.173,h,w*.495,.139,.144,g.timber)
            for j in range(5):orb(d+(j-2)*w*.099,-.087,h,.027,.025,.027,g.bronzelight,8,4)
        x1=side*.153
        orb(x1,-.113,1.153,.107,.067,.094,g.bronze,14,7)
        torus3((x1,-.207,1.067),(0,1,0),.076,.015,g.bronzelight,20,7)
    for z0,h,w0,d,m in ((2.321,.244,w+.329,.297,g.timber),(2.511,.146,w+.637,.426,g.redwood),(2.743,.237,w+1.796,1.389,g.grey),(2.908,.163,w+2.121,1.753,g.tile)):
        cube(0,0,z0,w0,d,h,m)
    L=w*.5+1.17
    for sg in (-1,1):
        profile=[(0,3.434),(.277,3.174),(.563,3.053),(.883,2.997),(1.041,3.039)]
        skin([[(i*L,y*sg,z0)for y,z0 in profile]for i in (-1,1)],g.roof,False,False)
        for j in range(-int((L-.057)/.138),int((L-.057)/.138)+1):
            line([(j*.138,y*sg,z0+.027)for y,z0 in profile],.054,g.tile2,8)
            orb(j*.138,1.057*sg,3.052,.067,.045,.064,g.teal,9,6)
    line([(-L-.054,0,3.429),(L+.054,0,3.429)],.121,celery,10)
    flush(title+' · 次门板扇和合瓦',center=local(u,v,z));release()
def southern():
    g.group('S07　南垣 · 退折横道与两侧角门')
    wall((-24.26,-27.05),(24.26,-27.05),'观水法背垣 · 中段',False)
    for s in (-1,1):
        title='东' if s>0 else '西'
        wall((s*27.36,-27.05),(s*56.,-27.05),title+'南夹垣',False)
        gate=25.85*s
        bay()
        # The two side gates open onto short elevated walks, turning to the inner gates in sheet 8.
        P=[(x*s,y) for x,y in [(15.69,-24.547),(26.953,-24.547),(26.953,-22.115),(17.619,-22.115),(16.416,-21.946),(15.057,-22.92)]]
        prism(P,-.103,1.185,limestone)
        prism(P,1.179,1.236,stone)
        for j in range(10):
            u=s*(16.977+j*1.031)
            for h in (-1,1):
                cube(u,-23.357+h*.581,1.235,1.024,1.147,.036,g.paves[(j+h+2)%6])
        for i in range(3):
            z=1.254+.132*(i+1)
            cube(gate,-24.669-i*.427,z/2,2.258,.461,z,stone)
            cube(gate,-24.629-i*.427,z-.029,2.309,.474,.061,lite)
        cube(gate,-26.367,.82,3.362,1.631,1.641,limestone)
        cube(gate,-26.493,1.612,3.543,1.738,.072,stone)
        cube(gate,-27.977,.819,3.536,1.311,1.641,limestone)
        for i in range(10):
            h=1.65-.15*(i+1)
            cube(gate,-28.821-i*.382,h*.5,3.021,.388,h,limestone)
            cube(gate,-28.851-i*.382,h-.015,3.096,.411,.047,stone)
        for d in (-1,1):
            cube(gate+d*1.315,-25.156,.779,.295,1.509,1.591,stone)
            cube(gate+d*1.315,-25.151,1.592,.373,1.537,.114,lite)
        # Low copings and irregular offset joints on the shaded passage.
        for a,b in (((s*17.132,-22.214),(s*26.749,-22.214)),((s*17.761,-24.425),(s*24.155,-24.425))):
            railing(a,b,1.246,3,False)
        flush(title+'廊 · 随转石铺及前三级',.007,center=local(s*23,-24,0))
        portal(gate,-27.076,1.643,2.197,title+'南')
def east_cut():
    g.group('G04　跨院 · 东阶与西侧分路')
    bay()
    for j in range(7):
        u=52.636+.588*j
        h=(j+1)*.1484
        cube(u,0,h*.5,.597,3.939,h,stone)
        cube(u-.036,0,h-.023,.627,4.008,.064,lite)
    cube(58.674,0,.492,4.499,4.056,1.009,stone)
    cube(58.714,0,1.016,4.494,4.146,.058,g.paves[4])
    for i in range(6):
        h=(6-i)*.15
        cube(61.147+i*.47,0,h*.5,.49,3.91,h,limestone)
        cube(61.126+i*.47,0,h-.016,.497,4.026,.052,stone)
    for s in (-1,1):
        for j in range(8):
            u=52.484+.616*j
            h=.287+.1449*j
            cube(u,s*2.164,h*.5,.622,.409,h,limestone)
        rod((52.113,s*2.167,.337),(57.173,s*2.167,1.568),.134,stone,8)
        for u,h in ((52.056,.671),(57.216,1.721)):
            cube(u,s*2.165,h*.5,.582,.583,h,limestone)
            pad(u,s*2.165,h-.072,.661,.663,.119,lite,.058)
            vase(u,s*2.165,h+.024,.477)
    flush('东院进深 · 七级与两侧望柱',.007,center=local(55,0,0))
    for s in (-1,1):
        for j in range(2):
            cube(-56.03,s*(8.576+j*.411),1.485,.848,.482,2.993,g.brick)
            cube(-56.03,s*(8.576+j*.417),3.046,.925,.534,.173,limestone)
    flush('西侧分路 · 折墙抱柱',.008,center=local(-56,0,0))
    release()
def enclosure():
    g.group('G03　院心 · 东西夹垣、北院折角')
    for s in (-1,1):
        title='北'if s>0 else'南'
        wall((-56.,s*8.54),(-56.,31.7 if s>0 else -27.05),'西墙 · '+title+'段')
        wall((56.,31.7 if s>0 else -27.05),(56.,s*2.545),'东墙 · '+title+'段')
        wall((s*56.,31.70),(s*31.8,31.70),('东'if s>0 else'西')+'转角 · 库院外')

def northern():
    """Narrow watercourse and the passage marked above the stores on the Beijing plan.
    We model the two returning banks continuously and carry a low crossing over them."""
    g.group('G05　北库之外 · 折河、夹道与外垣')
    bay()
    P=[(149,43.43),(52.6,43.43)]
    for k in range(1,29):
        a=-pi/2-k*pi/56
        P.append((52.6+8.21*cos(a),51.64+8.21*sin(a)))
    P+=[(44.39,77.59)]
    for k in range(1,29):
        a=k*pi/56
        P.append((34.98+9.41*cos(a),77.59+9.41*sin(a)))
    P=P+[(-u,v)for u,v in P[::-1]]
    M=offset(P,-3.992);N=offset(P,3.992)
    bank=[]
    for sg,Q in [(-1,M),(1,N)]:
        T=[[(u,v,h)for u,v in offset(P,sg*d)]for d,h in [(3.915,-.016),(3.917,.188),(4.141,.203),(4.32,.348),(4.811,.352),(4.925,.18),(5.371,.046),(6.728,-.087),(6.728,-.186),(3.915,-.093)]]
        skin(T,g.rock,False,False,True,sg>0)
        line([(u,v,.196)for u,v in Q],.111,g.grey,7)
        for j in range(len(Q)-1):
            a=Q[j];b=Q[j+1];n=max(1,round(dist(a,b)/1.25));th=atan2(b[1]-a[1],b[0]-a[0])
            for i in range(n):
                t=(i+.5)/n;u=a[0]+(b[0]-a[0])*t;v=a[1]+(b[1]-a[1])*t
                cube(u,v,.241,dist(a,b)/n-.006,.471,.237,limestone,th)
    flush('北河 · 双曲砌岸与草坡',.009,center=local(0,76,0))
    under=[(x,y)for x,y in M]+N[::-1]
    prism(under,-.25,.012,g.slate)
    prism(under,.015,.145,g.pond if hasattr(g,'pond')else g.water)
    flush('映波 · 折河支段',center=local(0,87,0))
    # The narrow lane has two masonry cheeks. The step at each end is short and broad.
    rng=random.Random(1763)
    for i in range(26):
        v=72.697+(i+.5)*1.073
        h=.056+min(1.,max(0.,(v-77.14)/5.),max(0.,(96.68-v)/4.97))*.564
        for j in range(-4,4):
            cube((j+.5)*1.22,v,h-.104,1.214,1.078,.204,rng.choice(g.paves))
        if 80.36<v<93.612 and abs(v-87)<4.04:continue
        cube(0,v,h-.491,9.836,1.074,.727,g.brick)
    for i in (-1,1):
        for j in (-1,0,1):
            pad(j*3.311,87+i*2.718,-.104,.633,.658,.566,limestone)
        cube(0,87+i*2.766,.441,10.123,.738,.249,limestone)
        railing((i*4.765,82.865),(i*4.765,91.117),.611,3,False)
    flush('夹道跨水 · 石梁与望柱',.006,center=local(0,87,0))
    for side in (-1,1):
        for v0,v1 in [(72.543,82.847),(91.26,100.829)]:
            wall((side*5.121,v0),(side*5.121,v1),'夹道 · 低垣',False)
        wall((side*1.816,101.11),(side*69.433,101.11),'北外垣 · 远段',False)
    portal(0,101.116,0,2.931,'北外门')
    release()
def build(g):
    southern();east_cut();enclosure();northern();release()
