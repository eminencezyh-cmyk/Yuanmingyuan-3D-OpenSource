"""Masonry returns, ramp cheek, lateral turned ends and relief fields behind the stone swags."""
from craft import *
def build(g):
    bay()
    g.group('A10　水龛 · 承拱石及侧向抱鼓')
    for side in (-1,1):
        # Tuck the wall behind both ends of the sloped rail, returning into a full ashlar pier.
        for i in range(21):
            u=i*.47;v=(i+1)*.47
            def y(x):return 23.17-.0154*x*x
            A=[(side*u,y(u)),(side*v,y(v)),(side*v,25.17),(side*u,25.17)]
            z=3.373 if u<7.33 else 3.25-.71*((u-7.33)/2.54)**1.3
            prism(A,-.42,z,cream if i%5 else stone)
            for t,s,d,m in ((.2,.164,-.195,limestone),(.368,.117,-.253,lite),(.486,.078,-.157,stone)):
                prism([(x,y0+d)for x,y0 in A],t,t+s,m)
        # Under the end posts: a pronounced carved return reads in silhouette at a low eye height.
        for j,(x,w) in enumerate(((5.894,.675),(2.361,.566),(7.46,.681))):
            y=23.141-.016*x*x
            cube(x*side,y,1.846,w,.543,2.93,limestone)
            for s in (-1,1):
                pp=spline([(x*side+s*.645,.436),(x*side+s*.617,.692),(x*side+s*.336,1.052),(x*side+s*.292,1.741),(x*side+s*.387,2.799)],5)
                rail(pp,y-.266,.068,lite)
            pad(x*side,y-.051,-.144,1.352,.782,.534,limestone)
            pad(x*side,y-.051,.303,1.424,.816,.074,lite)
            pad(x*side,y-.051,.344,1.472,.835,.234,stone)
            if j==0:
                rosette(x*side,y-.264,1.229,.304,stone,6)
                shell(x*side,y-.291,.801,.746,.482,lite,7)
                drops(x*side,y-.33,2.756,.583,lite)
        # Fan-shaped ashlar edging at the meeting point of the bent flights and the pierced cap.
        q=spline([(6.981,3.027),(7.272,3.798),(7.915,4.308),(8.725,4.209),(9.642,3.448),(10.383,2.389),(11.052,1.535),(11.713,1.119)],6)
        path=[(side*x,z)for x,z in q]
        frieze(path+[(side*11.713,.126),(side*7.062,.126)],22.905,1.338,limestone)
        relief(path,22.176,.337,.456,lite,cream)
        rail([(x,y-.416)for x,y in path],22.24,.065,deep,8)
        for j in range(1,len(q)-3,2):
            x,z=path[j]
            line([(x+.076*side,22.14,z-.409),(x+.053*side,22.111,z-.547),(x-.154*side,22.154,z-.871)],[.086,.088,.041],stone,7)
        scroll(side*7.528,22.045,3.692,.58,.466,.117,side,0)
        # Transition whorl on the outer hanging span.
        for k in range(2):
            P=spline([(7.292,1.667),(8.762,1.06),(9.488,1.557),(9.113,2.035),(8.812,1.733)],5)
            rail([(side*(x+.08*k),z-.171*k)for x,z in P],22.132,.098 if k==0 else .083,lite)
        # Pillars to grade. The facing panels leave a border for the high relief.
        bay(side*5.958,23.399,0,-side*.172)
        pad(0,0,.04,1.12,1.821,3.356,stone,.122)
        bay()
    flush('石垛及曲面过渡 · 环绕基脚')
    # Segmented keystone backing just inside the thick front arch. This closes a slit through the springer.
    P=lr(spline([(0,10.061),(.725,9.876),(1.69,9.342),(2.204,8.524),(2.098,7.941)],6))
    soffit=lr(spline([(0,8.658),(.409,8.65),(.681,8.612),(.819,8.48),(.901,8.23),(1.125,8.062),(1.424,7.827),(1.653,7.60)],6,tight=.369))
    frieze(P+soffit[::-1],23.641,.921,limestone)
    C=lr(spline([(0,9.04),(.665,8.901),(1.396,8.586),(1.679,8.247)],5))
    rail(C,23.046,.077,lite,8)
    for i in range(1,len(C),2):
        u,h=C[i];orb(u,23.133,h-.096,.067,.057,.054,lite,8,4)
    flush('券顶收口与内层珠串')
    release()
