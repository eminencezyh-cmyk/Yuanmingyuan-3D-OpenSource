"""Relief between the round window and lion. See Plate XV and Ohlmer's view K.
This is the profile of a carved return, not a reconstruction of its lost jointing.
Coordinates are in the same uncompressed U/Z drawing as niche.crest.
"""
from craft import *

def scallop(i,n):
    # A rounded lobe with a small tangent break where two adjoining sweeps meet.
    s=abs(2.*((i+.5)%1.)-1.)
    return 1.-.083*(1.-max(0.,1.-s*s)**.61)

def fan_outline(dx,dz,z0,pitch,count,samples=24,minimum=0.):
    width=pitch*count*.5
    out=[]
    for i in range(count*samples+1):
        a=(i/samples-.5*count)*pitch
        f=scallop(i/samples-.5,count)
        out.append((dx*sin(a)*f, z0+dz*(minimum+(1.-minimum)*cos(a))*f))
    return out

def billet(p,y,zpivot,depth,rad,mat):
    # Clockwise in elevation. The back is thicker at the foot of the mask.
    rings=[]
    for offset,scale in ((0,1-1.4*rad),(.005,1-.98*rad),(.022,1-.45*rad),
                          (.045,1-.12*rad),(.079,1.),(depth-.081,1.),
                          (depth-.033,1-.14*rad),(depth-.009,1-.55*rad),(depth,1-1.34*rad)):
        rings.append([(u*scale,y+offset,zpivot+(z-zpivot)*scale) for u,z in p])
    skin(rings,mat,True,True,True)

def petal(a,dx,dz,oz,r,ht,wt,profile,mat,bulge=.25,steps=36):
    # Rays of a deeply scooped, rolled shell. Rings start inside the backing stone.
    def xyz(t,level,y):
        h=cos(t)*level
        u=sin(t)*level*wt*(1.+h*bulge)
        b=r+h*ht
        return dx*sin(a)*b+u*cos(a),y,oz+dz*cos(a)*b-u*(dz/dx)*sin(a)
    rings=[[xyz(tau*i/steps,S,y) for i in range(steps)] for S,y in profile]
    skin(rings,mat,True,True,True,True)

def section_rail(path,r,m,depth=.8,bead=True):
    # An ovolo in a carved bed with a continuous small fillet along its arris.
    rings=[];edge=[];bead_r=[]
    for i,(x,y,z) in enumerate(path):
        a,_,b=path[max(0,i-1)]
        d,_,e=path[min(len(path)-1,i+1)]
        theta=atan2(e-b,d-a)
        ux,uz=sin(theta),-cos(theta)
        k=r if not callable(r) else r(i/(len(path)-1))
        pts=[]
        for j in range(16):
            t=tau*j/16
            pts.append((x+ux*k*cos(t),y-depth*k*sin(t),z+uz*k*cos(t)))
        rings.append(pts);edge.append((x-ux*.33*k,y-depth*.949*k,z-uz*.33*k))
        bead_r.append(k*.105)
    skin(rings,m,True,True,True,True)
    if bead:line(edge,bead_r,cream,8)

def upper():
    # 7 hollows on the upper register and 5 broad flutes in front.
    dx,dz,oz,pitch=1.191,1.516,12.091,.408
    rim=fan_outline(dx,dz,oz,pitch,7)
    foot=spline([rim[-1],(1.024,12.085),(.891,11.913),(.79,11.444),(.511,11.344),(0,11.256)],6,tight=.424)
    shape=rim+foot[1:]+flip(foot[1:-1])
    billet(shape,23.177,12.402,.817,.048,limestone)
    outline=flip(foot[1:4])+rim+foot[1:4]
    section_rail([(x*.967,23.164,12.38+.971*(z-12.38))for x,z in outline],.047,lite,.96,False)
    for k in range(-3,4):
        a=pitch*k
        prof=[(.71,23.257),(.929,23.211),(.998,23.137),(.992,23.082),
              (.938,23.046),(.858,23.017),(.778,23.016),(.712,23.036),
              (.634,23.089),(.482,23.112),(.34,23.132),(.21,23.142),(.06,23.148)]
        petal(a,dx,dz,oz,.699,.228,.159,prof,stone,.211)
        for R,K in ((.758,.087),(.646,.047)):
            u=dx*R*sin(a);z=oz+dz*R*cos(a)
            orb(u,23.105 if K<.05 else 23.086,z,K,1.055*K,1.24*K,cream if R>.7 else lite,20,12,a)
        # The lower tip beds into the joint between the two tiers.
        u=.513*dx*sin(a);z=oz+.513*dz*cos(a)
        orb(u,23.103,z,.066,.066,.132,limestone,16,9,a)
    dx,dz,oz,pitch=1.009,1.259,11.651,.521
    rim=fan_outline(dx,dz,oz,pitch,5,32)
    foot=spline([rim[-1],(.928,11.746),(.801,11.609),(.571,11.476),(0,11.481)],6)
    billet(rim+foot[1:]+flip(foot[1:-1]),22.895,12.142,.438,.058,stone)
    contour=flip(foot[1:])+rim+foot[1:]
    section_rail([(x*.961,22.866,12.128+.956*(z-12.128))for x,z in contour],.058,lite,1.28)
    for k in range(-2,3):
        a=k*pitch
        profile=[(.839,22.966),(.953,22.91),(1.,22.85),(.943,22.796),(.84,22.768),
                 (.77,22.77),(.702,22.797),(.61,22.837),(.502,22.853),(.354,22.849),
                 (.24,22.815),(.122,22.763),(.035,22.747)]
        petal(a,dx,dz,oz,.572,.348,.151,profile,cream,.46,44)
        # Deep terminating groove and relief vein taper into the hinge.
        path=[];radii=[]
        for j in range(21):
            t=j/20;h=.188+.574*t
            path.append((dx*h*sin(a),22.811-.049*sin(t*pi),oz+dz*h*cos(a)))
            radii.append(.005+.034*max(0.,sin(pi*t))**.72)
        line(path,radii,lite,10)
    # Shell hinge below the flutes.
    orb(0,22.761,11.861,.335,.177,.291,limestone,32,18)
    arc(0,22.642,11.862,.248,.254,.057,cream,.03,pi-.03,34)
    orb(0,22.612,11.862,.161,.115,.169,lite,28,15)
    for s in (-1,1):
        path=spline([(.943,11.925),(.854,11.648),(.673,11.499),(.405,11.365),
                     (.182,11.384),(.096,11.555),(.19,11.715),(.333,11.713),
                     (.36,11.596),(.309,11.566)],8,False,.47)
        section_rail([(x*s,22.684-.12*sin(pi*i/(len(path)*1.48)),z) for i,(x,z) in enumerate(path)],
                   lambda t:.12-.044*t+.014*sin(2*pi*t),lite,1.25)
        orb(.309*s,22.585,11.575,.064,.072,.079,stone,18,12)

def acanthus():
    # The small inverted calyx directly under the upper volutes.
    def bud(z,y,k):
        orb(0,y+.13*k,z-.25*k,.448*k,.295*k,.38*k,limestone,32,17)
        for j in range(-2,3):
            a=pi+j*.533
            prof=[(.68,y+.182*k),(.921,y+.107*k),(1.,y-.037*k),(.92,y-.131*k),
                  (.73,y-.208*k),(.44,y-.246*k),(.132,y-.263*k),(.032,y-.266*k)]
            petal(a,.746*k,.789*k,z,.492,.35,.153*k,prof,lite,.321,32)
        orb(0,y-.229*k,z-.105*k,.127*k,.102*k,.114*k,stone,22,11)
        for j in [-1,1]:
            p=spline([(0,z),(.29*j*k,z-.007*k),(.56*j*k,z-.146*k),
                      (.701*j*k,z-.38*k),(.617*j*k,z-.585*k),(.421*j*k,z-.701*k)],6)
            section_rail([(x,y-.068*k,h) for x,h in p],k*.055,cream,1.42)
    bud(11.178,22.629,.953)
    bud(10.433,22.662,.608)
    bud(9.026,22.922,.528)
    for s in (-1,1):
        p=spline([(.093,11.147),(.411,11.21),(.89,11.361),(1.12,11.242),(1.162,10.92),
                  (1.004,10.576),(.818,10.52),(.751,10.708),(.883,10.791)],8)
        section_rail([(s*x,22.826-.13*sin(pi*i/(len(p)-1)),z)for i,(x,z) in enumerate(p)],lambda t:.117+.046*sin(pi*t)-.048*t,lite,1.19)
        orb(s*.877,22.798,10.779,.086,.113,.103,cream,18,10)
        p=spline([(.756,10.735),(.526,10.411),(.478,9.96),(.241,9.661),(.008,9.614)],7)
        section_rail([(s*x,22.732,z)for x,z in p],.073,limestone,1.51)
        feather([(s*.12,9.793),(s*.46,9.978),(s*.522,10.242),(s*.54,10.53)],22.678,.121,stone)
        # Two short leaves on the soffit.
        p=spline([(.158,9.093),(.292,9.149),(.566,9.073),(.632,8.918),(.612,8.811),(.49,8.856)],6)
        section_rail([(s*x,22.92,z)for x,z in p],lambda t:.061-.026*t,cream,1.6,False)
    orb(0,22.633,9.752,.159,.14,.144,cream,21,13)
