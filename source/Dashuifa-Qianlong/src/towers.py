"""Thirteen-stage square towers. Tiers 1–2 are drums, 3–13 recede.
Four tall and forty small lotus risers in each folded pool.
"""
from craft import *
import math
H0=4.216
PITCH=1.083
LIP=H0+PITCH*11
HEAD=LIP+1.001
def radius(i):return 1.648-.1007*i
def square(r,z,b=.105):
    b=min(b,r*.18)
    return [(-r+b,-r,z),(r-b,-r,z),(r,-r+b,z),(r,r-b,z),(r-b,r,z),(-r+b,r,z),(-r,r-b,z),(-r,-r+b,z)]
def start(side):
    return ('西' if side<0 else '东')
def section(u,j):
    # Full-depth vertical faces, a recessed field with a raised lattice and returned corner scrolls.
    bottom=H0+j*PITCH;w=radius(j);t=radius(j+1)
    bay(u)
    skin([square(w-.048,bottom),square(t,bottom+PITCH-.112)],stone,True,True,False)
    for h,r,m in ((-.012,.082,limestone),(.051,.162,stone),(.138,.101,cream),(.185,.087,lite)):
        pad(0,0,bottom+h,2*(w+r),2*(w+r),.0802,m,.117)
    for k in range(4):
        bay(u,0,0,pi*.5*k)
        ymin=-w+.015
        # The top of the tablet recedes with the batter of the tower.
        x=w*.60;z=bottom+.229
        frame=[(-x,z),(-x,z+.552),(-x+.130,z+.695),(x-.13,z+.695),(x,z+.552),(x,z)]
        frieze(frame,ymin,.115,limestone)
        rail(frame,ymin-.065,.035,cream,6)
        rail([(a*.873,b-.029)for a,b in frame],ymin-.077,.014,deep,5)
        # Two sets of intersecting carved ribs, clipped to the bevelled panel.
        for sg in (-1,1):
            for kk in range(-10,11):
                a=kk*.205
                p=max(-.82*x,a-.305);q=min(.82*x,a+.304)
                if q-p<.036:continue
                rod((p,ymin-.063,z+.314+sg*(p-a)*.866),(q,ymin-.063,z+.314+sg*(q-a)*.866),.012,cream,5)
        for sg in (-1,1):
            x1=sg*(w-.099)
            line([(x1,ymin-.033,z+.009),(sg*(t-.088),ymin+.026,z+.79)],.038,stone,7)
            P=spline([(sg*(w-.226),bottom+.136),(sg*(w-.009),bottom+.144),(sg*(w+.124),bottom+.039),(sg*(w+.173),bottom-.144),(sg*(w+.254),bottom-.177)],4)
            rail(P,ymin-.121,.042,stone,7)
        n=max(4,round(w*6))
        for k in range(n):
            x1=((k+.5)/n-.5)*2*(w-.136)
            arc(x1,ymin-.089,bottom+.031,.761*(w-.11)/n,.072,.023,cream,pi,tau,8)
    flush('第 %02d 层 · 交棂方身及反卷石檐'%(j+3),center=(0,u,bottom))
def carved_fish(y):
    from carved_ornaments import cartouche
    cartouche(g,y)
def core(s):
    u=s*31.6;bay(u);name=start(s)
    g.group('T02　西塔 · 十三级方柱'if s<0 else'T12　东塔 · 十三级方柱')
    for i,(h,r,d,ma) in enumerate(((-.593,2.296,.827,slate),(.214,2.159,.109,stone),(.316,2.141,.212,limestone),(.525,2.052,.109,cream),(.63,1.983,1.399,stone),(1.994,2.027,.117,deep),(2.107,2.136,.169,stone),(2.272,2.228,.109,lite))):
        pad(0,0,h,r*2,r*2,d,ma)
    for k in range(4):
        bay(u,0,0,k*pi*.5)
        for i in range(5):
            cube((i-2)*.643,-1.991,1.337,.625,.076,1.126,limestone)
        for h in (.756,1.956):cube(0,-2.044,h,3.846,.057,.056,lite)
    flush(name+'塔 · 第 01 层水底方基',.009,center=(0,u,0))
    bay(u)
    for h,r,d,ma in ((2.36,1.909,1.459,stone),(3.791,2.031,.142,limestone),(3.934,2.067,.085,deep),(4.015,2.209,.117,lite),(4.125,2.238,.089,stone)):
        pad(0,0,h,2*r,2*r,d,ma)
    for k in range(4):
        bay(u,0,0,k*pi/2)
        ring=[(-1.488,2.427),(-1.624,2.563),(-1.624,3.567),(-1.501,3.721),(1.501,3.721),(1.624,3.567),(1.624,2.563),(1.488,2.427)]
        frieze(ring,-1.927,.083,deep)
        rail(ring,-1.998,.045,lite,7,True)
        rail([(x*.951,z*.932+.211)for x,z in ring],-1.994,.031,stone,7,True)
        carved_fish(-1.967)
        for sg in (-1,1):
            scroll(sg*.537,-1.918,4.416,.448,.301,.079,sg,.043*sg,lite)
            feather([(sg*.433,4.217),(sg*.888,4.367),(sg*1.114,4.358),(sg*1.556,4.481)],-1.938,.156,lite)
        shell(0,-2.035,4.182,.79,.549)
    flush(name+'塔 · 第 02 层海兽卷浪须弥座',center=(0,u,2.36))
    for j in range(11):section(u,j)
    bay(u)
    for z,r,t,ma in ((-.081,.658,.113,lite),(.025,.716,.074,stone),(.093,.603,.106,limestone)):
        pad(0,0,LIP+z,r*2,r*2,t,ma,.131)
    lathe(0,0,LIP,[(.139,.501),(.222,.467),(.331,.264),(.529,.266),(.666,.356),(.83,.284),(.928,.189),(.959,.088)],g.bronze,30,1,.024)
    for j in range(20):
        a=j*2.399963;l=1 if j<10 else .685
        P=[(.153,.404),(.374,.492),(.712,.788),(.798,.968 if j<10 else 1.161)]
        line([(l*r*cos(a),l*r*sin(a),LIP+z)for r,z in P],[.08,.172,.181,.017],cream if j<10 else g.gold,12)
    torus3((0,0,HEAD-.03),(0,0,1),.113,.035,g.bronzelight)
    flush(name+'塔顶 · 莲座与出水环',center=(0,u,LIP))
    release()
def spouts(s,construct=False):
    # Each larger riser takes a quadrant. The second ring follows the folded waterline.
    u=s*31.6
    out=[]
    if construct:g.group('T03　西塔 · 四大四十小莲头'if s<0 else'T13　东塔 · 四大四十小莲头')
    for n,r,big in [(4,4.642,True),(40,7.824,False)]:
        for j in range(n):
            a=tau*j/n+(pi/4 if big else 0)
            R=r+(0 if big else -.306*sin(a*2)**4+1.31*sin(a*2)**24)
            x=u+cos(a)*R;y=sin(a)*R;k=1.82 if big else .76
            z0=.02+.02*(j%3)
            h=z0+k*.947
            out.append(dict(pos=local(x,y,h),angle=a,big=big,index=j,tower=s))
            if not construct:continue
            bay(x,y)
            pad(0,0,-.53,.46*k,.46*k,.64,slate,.049)
            pad(0,0,.107,.384*k,.384*k,.09,stone,.039)
            lathe(0,0,z0,[(h*k,r*k)for h,r in [(.059,.174),(.18,.19),(.256,.171),(.31,.137),(.371,.104),(.59,.098),(.627,.145),(.683,.263),(.724,.215),(.816,.113),(.865,.066),(.936,.05)]],g.bronze if big else g.dark,16 if big else 12,1,.06)
            for m in range(8):
                a2=m*pi/4
                orb(k*.141*cos(a2),k*.141*sin(a2),z0+.80*k,k*.057,k*.054,.141*k,g.bronzelight,7,4,.349,a2)
            cyl(0,0,h-.092*k,.06*k,.092*k,g.bronze,14)
            torus3((0,0,h-.008*k),(0,0,1),.047*k,.013*k,g.gold,16,5)
            cyl(0,0,h-.009*k,.038*k,.011*k,g.shadow,14)
            if big or j%10==9:flush(start(s)+'塔 · '+('大莲头 %02d'%(j+1)if big else '环池铜管 %02d 至 %02d'%(j-8,j+1)),center=(0,u,0))
    if construct:release()
    return out
def build(g):
    out=[]
    for s in (-1,1):core(s);out+=spouts(s,True)
    assert len(out)==88
    return out
