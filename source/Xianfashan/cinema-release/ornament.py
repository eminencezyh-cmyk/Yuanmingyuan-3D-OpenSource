"""Local repairs to the reliefs. All dimensions relative to the original portal axes in metres."""
from math import *
import bpy
import layout as L
import craft as C
from carver import cord,flower,leaf,scroll
from craft import Batch

def crestbridge():
    group='西四　七组番花顶'
    b=Batch()
    for xx,t,h in [(0.,1.28,11.363),(-L.W_GATE['offset'],1.,10.885),(L.W_GATE['offset'],1.,10.885)]:
        y=-1.277
        # The fan meets a bud, then a lobed pendent between the two convex scrolls.
        b.bead(xx,y-.168,h+.434*t,.142*t,'ivory',ry=.129*t,rz=.199*t,n=28,m=17)
        for d in (-1,1):
            def pt(a,b,c):return (xx+d*t*a,y-b*t,h+t*c)
            def wire(controls,r,key,r2=None,sub=17,around=13):
                cord(b,[pt(*p) for p in controls],r*t,key,sub,(r2*t if r2 else None),around)
            def end(x,z,offset,u,v,w,key):
                b.bead(*pt(x,offset,z),u*t,key,ry=v*t,rz=w*t,n=21,m=14)
            # Carved cusp under the shell, beads are keyed into the bud.
            wire([(.023,.252,.225),(.055,.312,.334),(.276,.238,.482),(.108,.229,.622),
                  (.077,.23,.648),(.032,.239,.671),(.019,.245,.755)],.018,'honey',.031)
            wire([(.018,.223,.246),(.123,.224,.324),(.296,.215,.558),(.164,.197,.587)],.031,'ivory',.061)
            end(.147,.572,.216,.063,.063,.068,'ivory')
            wire([(.031,.248,.65),(.024,.232,.717),(.102,.236,.761),(.164,.183,.809)],.022,'aqua',.014)
            # Widen the join of the bottom moulding and the two outer scrolls to a real return.
            rx=1.475+.345*1.009*cos(-.39*tau)
            rz=.667+.345*1.009*sin(-.39*tau)
            wire([(rx,.045/t,rz),(rx-.181,.064,.658),(1.043,.079,.756),(.954,.137,.882)],.071,'ivory',.046)
            end(.953,.881,.139,.054,.064,.056,'ivory')
            wire([(.618,.081,.819),(.965,.159,.766),(1.173,.199,.924),(1.474,.166,1.019)],.028,'jade',.014)
            end(.621,.817,.081,.031,.032,.033,'jade')
            wire([(.77,.078,.714),(.835,.115,.826),(.874,.182,.849),(1.069,.201,.944)],.029,'gold',.013)
            # Outer foot used to terminate as a sawn pipe. Give it a downward, rolled toe.
            wire([(1.974,.004,.14/t),(2.158,-.031,-.057/t),(2.286,.014,.182/t),(2.184,.048,.272/t),
                  (2.116,.079,.345/t),(2.044,.071,.232/t),(2.119,.073,.199/t)],.068,'ivory',.031)
            end(2.119,.199/t,.073,.04,.042,.041,'honey')
            end(1.986,.128/t,.002,.068,.068,.068,'ivory')
            # The little gold bar tucks into the scroll rather than protruding through its edge.
            wire([(1.765,.015/t,.693),(1.895,.019,.684),(1.927,.038,.601),(1.95,.011,.545)],.039,'gold',.019)
            end(1.79,.693,.015/t,.043,.039,.04,'gold')
            end(1.939,.559,.017,.048,.045,.064,'honey')
            wire([(1.833,.029,.676),(1.916,.048,.72),(1.954,.029,.839),(1.98,.008,.894)],.029,'jade',.007)
            leaf(b,*pt(1.804,.03,.68),.293*t,.058*t,atan2(.161,.27*d),'jade',d*.68,.27,3)
            # The scroll joins the stone core behind its return. No cantilevered porcelain.
            wire([(1.972,.013,.145/t),(1.999,-.136,.178/t),(1.789,-.311,.132/t),(1.66,-.44,.07/t)],.051,'bronze',.061)
            # Recessed raised midrib, tapering to fine incised side-veins. Follow the fluted relief exactly.
            for x0,y0,z0,l,w,theta,bd,roll,k,key,rad in [
                (.49,.134,.895,.948,.164,atan2(.507,.908*d),d*.954,.381,4,'honey',.0104),
                (.91,.163,.852,.667,.121,atan2(.172,.568*d),d*.84,0.,3,'honey',.0064)]:
                def surf(q,side=0.):
                    v=w*bd*sin(pi*q)
                    f=w*(sin(pi*q)**.64)*(.87+.21*q)*(.89+.11*cos(k*tau*q))
                    u=side*f;fwd=w*(.28+.49*sin(pi*q)+roll*q**3)+w*.29*sqrt(max(0.,1.-side*side))*sin(pi*q)**.58-.25*f*abs(side)**.8
                    return (xx+t*(d*x0+cos(theta)*l*q-sin(theta)*(u+v)),
                            y-y0-fwd*t+.0007,h+t*(z0+sin(theta)*l*q+cos(theta)*(v+u)))
                qs=[.023+.948*j/42 for j in range(43)]
                b.pipe([surf(q) for q in qs],[rad*t*(1.19-.74*q) for q in qs],key,10)
                for q in (.21,.39,.57,.734):
                    for side in (-1,1):
                        line=[surf(q+.156*(i/10)**1.15,side*.732*(i/10))for i in range(11)]
                        b.pipe(line,[t*rad*.51*(1.-.68*i/10)for i in range(11)],key,7)
            # Bearing stalk at inner edge of the previously isolated ivory leaf.
            wire([(.88,.082,.753),(.951,.11,.819),(.921,.159,.849),(.99,.21,.906)],.04,'ivory',.026)
        leaf(b,xx,y-.255*t,h+.635*t,.402*t,.112*t,-pi/2,'aqua',0,.19,3)
        cord(b,[(xx,y-.242*t,h+.67*t),(xx,y-.411*t,h+.521*t),(xx,y-.38*t,h+.376*t),(xx,y-.276*t,h+.243*t)],.009*t,'gold',20,.004*t,9)
        b.bead(xx,y-.28*t,h+.245*t,.029*t,'honey',ry=.028*t,rz=.045*t,n=18,m=13)
    o=b.flush('卷草合榫 · 托心、叶筋与回纹收口 · 西',group,(0,L.WEST,0))
    C.copy(o,group,'卷草合榫 · 托心、叶筋与回纹收口 · 东',(0,L.WEST,0),pi)
    return o

def bottle():
    """Burnished enamel petal fillets follow the already turned vases."""
    group='东三　壁泉花树'
    b=Batch()
    # This table is also used for the turned pottery in carver.bouquet().
    v=[(.204,.076),(.244,.113),(.282,.143),(.371,.179),(.441,.185),(.514,.176),(.576,.142),(.614,.105),(.651,.093),(.689,.127)]
    def radius(t):
        for (u,r),(w,h)in zip(v,v[1:]):
            if u<=t<=w:return r+(t-u)*(h-r)/(w-u)
        raise ValueError(t)
    for side in (-1,1):
        for j,cx in enumerate([2.911,4.911,9.053]):
            x=side*cx;u=1.189*(1.037 if j!=2 else .913);y=-.466;h=1.272
            for a,r,t,key in [(.283,.143,.003,'gold'),(.301,radius(.301),.0042,'jade'),(.599,radius(.599),.004,'gold'),(.59,radius(.59),.0024,'ivory')]:
                b.ring(x,y,h+a*u,r*u,t*u,key,64,9)
            for k in range(10):
                theta=tau*k/10-pi/2
                def at(z,d=0.,rise=.001):
                    r=radius(z)+rise
                    return (x+u*r*cos(theta+d),y+u*r*sin(theta+d),h+u*z)
                for d in (-1,1):
                    line=[]
                    for n in range(27):
                        q=n/26
                        line.append(at(.302+.209*q,d*(.138*sin(pi*q)**.89*(1.414-q)+.022*sin(3*pi*q))))
                    b.pipe(line,[u*(.00395-.0017*n/26)for n in range(27)],'honey',8)
                    b.pipe([at(.589-.052*n/12,d*.226*sin(.5*pi*n/12))for n in range(13)],.0029*u,'ivory',8)
                b.pipe([at(.311+.16*n/18,0.)for n in range(19)],[u*(.0042-.0028*n/18)for n in range(19)],'jade',8)
                b.bead(*at(.529),.009*u,'ivory',rz=.017*u,n=10,m=8)
                b.bead(*at(.343,pi/10),.006*u,'ivory',n=9,m=6)
    o=b.flush('锦葵瓶 · 莲瓣低浮雕与掐丝 · 西',group,(0,L.EAST-L.E_GATE['depth']*.5,0))
    C.copy(o,group,'锦葵瓶 · 莲瓣低浮雕与掐丝 · 东',(0,L.EAST+L.E_GATE['depth']*.5,0),pi)
    return o
