"""Indoor shell. The documented room bays are filled with reversible joinery.
The plaque is a drawn reading aid, without external font dependencies.
"""
from yy_detail import *

def bays(w,d,n,m,centre=False):
    # Grey-white flags, an inset ceiling, plank ribs, and a perimeter rafter seat.
    k=random.Random(9817+int(100*w))
    nx=round(w/.598)
    ny=round(d/.598)
    for i in range(nx):
        x=(i+.5)*w/nx-w*.5
        for j in range(ny):
            y=(j+.5)*d/ny-d*.5
            cube(x,y,FLOOR-.01,w/nx-.005,d/ny-.005,.031,k.choice((limestone,marble,marble,stone,stone)))
    for x in range(n+1):
        u=w*(x/n-.5)
        for z,ww,h,ma in [(5.525,.154,.169,timber),(5.614,.237,.066,wood),(5.665,.286,.043,redwood),(5.486,.161,.023,gold)]:
            cube(u,0,z,ww,d,h,ma)
    for y in range(m+1):
        v=d*(y/m-.5)
        for z,dd,h,ma in [(5.484,.182,.159,timber),(5.557,.215,.068,wood),(5.614,.237,.049,redwood),
                          (5.688,.319,.053,teal),(5.411,.201,.022,gold)]:
            cube(0,v,z,w,dd,h,ma)
    for i in range(n):
        for j in range(m):
            x=w*((i+.5)/n-.5);y=d*((j+.5)/m-.5)
            cube(x,y,5.734,w/n-.134,d/m-.122,.079,cream)
            for k in (-1,1):
                cube(x+k*(w/n*.5-.25),y,5.688,.042,d/m-.483,.027,wood)
                cube(x,y+k*(d/m*.5-.25),5.688,w/n-.501,.044,.029,wood)
                cube(x+k*(w/n*.5-.286),y,5.687,.021,d/m-.55,.021,gold)
                cube(x,y+k*(d/m*.5-.286),5.686,w/n-.572,.022,.026,gold)
            if centre:
                lathe(x,y,5.641,[(0,.147),(.017,.181),(.028,.21),(.054,.201),(.072,.178)],wood,18)
                orb(x,y,5.634,.081,.081,.041,bronzelight,12,5)
                for l in range(8):
                    a=l*tau/8
                    orb(x+.227*cos(a),y+.227*sin(a),5.682,.128,.064,.048,teal,9,5,0,a)
def post(luxe=False):
    block(0,0,.627,.481,.48,.184,limestone)
    lathe(0,0,.713,[(0,.239),(.024,.235),(.052,.2),(.138,.221),(.192,.204),(.206,.163),(.239,.167)],stone,24)
    lathe(0,0,.944,[(0,.169),(.317,.168),(2.431,.146),(3.859,.141),(3.949,.182)],redwood if luxe else wood,28)
    for z in (.964,1.071,4.627,4.699):
        lathe(0,0,z,[(0,.165 if z>3 else .178),(.021,.168 if z>3 else .186),(.037,.165 if z>3 else .177)],bronzelight,24)
    splay_foot(0,0,4.739,[(0,.273,.299),(.069,.321,.353),(.161,.381,.394),(.196,.427,.414),
           (.242,.362,.376),(.391,.467,.433),(.439,.486,.448),(.568,.495,.464)],timber)
    for j in (-1,1):
        for k in (0,1):
            frame(0,0,0,k*pi)
            scroll(j*.383,.122,4.963,.163,.156,.068,wood,j,2.145,1.204,16)
            leaf(j*.12,.187,4.832,j*.331,.266,.074,.058,wood,j*.084,True)
            block(j*.325,.056,5.133,.618,.257,.136,timber)
        frame()
def crossbeam(w):
    for z,th,h,ma in ((5.179,.416,.134,wood),(5.328,.309,.195,timber),(5.43,.393,.074,redwood),(5.471,.43,.038,bronze)):
        block(0,0,z,w,th,h,ma)
    # Small pierced spandrels leave the central bay clear.
    for s in (0,1):
        frame(0,0,0,s*pi)
        for j in (-1,1):
            p=j*(w*.5-.091)
            block(p,.058,4.547,.182,.175,1.171,timber)
            for k in range(6):
                x=p-j*(k+.5)*.17
                h=.497-.055*k
                block(x,.051,5.129-.5*h,.033,.145,h,redwood)
            start=(p,4.064)
            pth=bez(start,(p-j*.041,4.919),(p-j*.919,4.66),(p-j*1.127,5.169),16)
            roll(pth,.134,.108,wood,.083,'s')
            scroll(p-j*.423,.095,4.997,.197,.161,.055,wood,j,.821,1.124,14)
            blossom(p-j*.211,.128,4.844,.118,gold,6)
        frame()
def round_floor():
    # Low circular inlay marking the round element in the plan. The 1793 instrument is omitted.
    lathe(0,0,FLOOR+.003,[(0,2.164),(.021,2.157),(.039,2.093),(.044,2.067)],limestone,96)
    for r,t,ma in ((2.068,.022,bronze),(1.992,.019,wood),(1.761,.016,bronze),(.452,.018,bronze),(.393,.012,bronzelight)):
        g.loop(0,0,FLOOR+.043,r,r,t,ma)
    for i in range(32):
        a=tau*i/32
        x,y=cos(a),sin(a)
        rod((x*1.77,y*1.77,FLOOR+.047),(x*1.99,y*1.99,FLOOR+.047),.009,timber,5)
        if i%2==0:
            p=[(.429,.0),(.892,.125),(1.569,.084),(1.727,.0),(1.569,-.084),(.892,-.125)]
            prism([(x*u-y*v,y*u+x*v) for u,v in p],FLOOR+.044,FLOOR+.051,stone)
    lathe(0,0,FLOOR+.043,[(0,.389),(.012,.384)],stone,42)
def nameboard():
    # The documented nominal plaque size is 2.56 by .96 m, with a three-cun painted surround.
    block(0,.022,0,2.56,.108,.96,timber)
    block(0,.076,0,2.523,.043,.922,teal)
    block(0,.102,0,2.368,.027,.768,dark)
    border(0,.102,0,2.473,.873,.032,gold,.037)
    border(0,.121,0,2.336,.733,.018,bronzelight,.019)
    for j in (-1,1):
        block(j*.897,0,.549,.053,.05,.26,bronze)
        for s in (-1,1):
            blossom(j*1.19,.105,.392*s,.048,gold,6,bronze)
            scroll(j*1.113,.096,.4*s,.064,.032,.014,bronzelight,j,.221)
    # Hand-drawn traditional characters, right to left. No facsimile of the original hand is implied.
    def word(x,data):
        for stroke in data:
            p=[]
            for p0,p1 in zip(stroke,stroke[1:]):
                for k in range(4):
                    t=k/4
                    p.append((x+(lerp(p0[0],p1[0],t)-50)*.00675,-.118,(50-lerp(p0[1],p1[1],t))*.00675))
            p.append((x+(stroke[-1][0]-50)*.00675,-.118,(50-stroke[-1][1])*.00675))
            line(p,[.0053+.0091*sin(pi*i/(len(p)-1))**.619 for i in range(len(p))],gold,7)
    word(.726,[
      [(11,12),(22,21),(23,25)],[(8,42),(23,38),(18,51),(23,54),(19,73)],[(7,84),(18,76),(33,78),(57,86),(93,86),(88,90)],
      [(35,19),(83,14)],[(55,7),(55,29)],[(29,31),(89,26)],[(39,35),(41,49)],[(40,36),(77,33),(75,46)],[(40,48),(76,44)],
      [(57,47),(47,55),(33,64),(27,65)],[(49,55),(48,74),(62,66)],[(79,49),(67,58)],[(58,50),(71,63),(88,70)]])
    word(0,[
      [(8,13),(19,20),(21,23)],[(6,36),(14,40),(16,44)],[(8,76),(12,81),(21,54),(13,86)],
      [(51,4),(57,13)],[(22,18),(89,12)],[(34,17),(31,27),(83,23)],
      [(39,30),(40,44)],[(39,31),(77,28),(76,41)],[(40,44),(76,40)],
      [(26,51),(25,77),(19,92)],[(26,51),(41,48),(39,87),(34,90),(31,85)],[(26,62),(39,60)],[(25,73),(39,71)],
      [(55,46),(49,70),(64,84)],[(44,62),(67,60)],[(63,53),(58,74),(44,90)],
      [(72,49),(72,72),(65,88)],[(72,50),(84,47),(84,75),(87,85),(94,86),(93,76)],[(75,63),(80,70)]])
    word(-.726,[
      [(5,17),(51,13)],[(19,7),(20,23)],[(38,6),(35,23)],
      [(9,28),(11,40)],[(10,28),(25,26),(24,39),(11,40)],[(31,26),(32,39)],[(32,26),(48,24),(46,37),(32,39)],
      [(21,42),(15,54),(6,65)],[(35,42),(38,48)],[(16,52),(54,49)],[(16,52),(14,90)],
      [(17,63),(49,60)],[(17,74),(48,71)],[(34,52),(33,82)],[(13,86),(54,82)],
      [(61,13),(61,64)],[(61,14),(87,11),(85,61)],[(61,30),(85,27)],[(61,46),(85,43)],[(60,62),(86,59)],
      [(68,62),(65,74),(56,85),(45,92)],[(77,61),(76,81),(79,87),(92,86),(94,76)]])
def furnishings():
    group('Y17　远瀛观 · 明殿、后庑与两侧廊')
    mid=(MID_IN+REAR_IN)*.5
    place('great-room','明殿 · 梁格地坪',partial(bays,2*ROOM,REAR_IN-MID_IN,6,6,True),0,mid)
    place('round-inlay','明殿 · 地样圆位',round_floor,0,12.385)
    rearscreen=REAR_IN-3.31
    for j,nm in ((-1,'西'),(1,'东')):
        x=(WING+WING_END)*.5*j
        place('aisle-room',nm+'廊 · 顶格与地坪',partial(bays,WING_END-WING,16.72,2,8),x,(SOUTH_IN+REAR_IN)*.5)
        for v in (SOUTH_IN+4,SOUTH_IN+8.54,SOUTH_IN+13.34):
            place('aisle-head',nm+'廊 · 随梁花牙',partial(crossbeam,WING_END-WING),x,v)
            for k in (-1,1):
                place('plain-post',nm+'廊 · 楠木分间柱',post,x+k*1.972,v)
        place('inner-post',nm+'侧 · 后庑漆柱',partial(post,True),j*2.494,rearscreen)
    place('inner-head','后庑 · 横梁',partial(crossbeam,ROOM*2),0,rearscreen)
    group('Y18　远瀛观 · 室内玻璃心匾')
    place('board','御题 · 遠瀛觀〔字样拟写〕',nameboard,0,rearscreen-.219,4.641)
