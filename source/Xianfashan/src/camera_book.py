"""A one-minute camera study. Camera left is north when looking down the garden axis.
Coordinates are in world metres. Twenty-two separate cameras allow every shot to be re-edited.
"""
from math import *
from pathlib import Path
import json
import layout as L
from evidence import DOC,write
from mound_options import grow_z
FPS=60
TITLE='画中游'
def plan():
    def track(id,name,frames,lens,iris,eye0,eye1,aim0,aim1,note,plate=None,drift=(0.,0.,0.),bias=(0.,0.,0.),focus=(1.,1.),curve=None):
        first=sum(s['length']for s in results)+1
        assert id==len(results)+1
        results.append(dict(id=id,name=name,length=frames,first=first,last=first+frames-1,mid=first+(frames-1)//2,
           lens=lens,aperture=iris,eye=[eye0,eye1],target=[aim0,aim1],drift=drift,bias=bias,focus=focus,path=curve,
           note=note,plate=plate,seconds=frames/FPS))
    results=[]
    track(1,'十七图 · 列柏迎门',195,18.8,8.,
       (0.,-94.47,5.371),(0.,-89.861,4.161),(0.,-61.3,6.011),(0.,-61.3,5.662),
       '从整齐的树阵向前推。以券口套住远方的八角亭。',17)
    track(2,'白石 · 方门',135,40.,5.6,
       (-9.497,-74.272,3.481),(-7.01,-72.53,4.028),(-5.29,-61.741,5.311),(-4.57,-61.664,6.09),
       '沿方门向内侧横移，光影先后扫过门套和深券。',17,drift=(.02,-.133,.05))
    track(3,'花冠 · 流金',135,65.,5.6,
       (-3.876,-71.831,11.64),(-1.846,-71.188,12.771),(-.302,-62.636,12.341),(.038,-62.59,13.334),
       '仰起视线，从压檐石滑向卷花。用反光带出釉面和铜边的区别。',17,drift=(-.04,-.124,.047))
    track(4,'一重门 · 借景',180,29.5,7.1,
       (.161,-64.288,1.68),(.066,-57.013,1.91),(.12,-36.7,3.201),(.0,-26.1,5.189),
       '穿过第一道真券洞。近处石壁从两侧退出，山头逐渐露出。',17,focus=(.304,.991))
    track(5,'十八图 · 露亭',195,31.85,8.,
       (0.,-56.827,3.159),(0.,-51.91,4.398),(0.,0.,6.313),(0.,0.,6.817),
       '保持中轴，先从夹墙上看山，再读出亭与树的高度。',18)
    track(6,'回环 · 俯看登山路',180,21.8,9.5,
       (55.41,-30.88,101.72),(51.72,-22.01,90.438),(0.,-2.83,2.),(0.,-3.76,3.),
       '高处俯看。西门、环山甬道、八角亭和东门同时入画。向前下沉，沿中轴指向方河。',18,drift=(.167,.13,.053))
    track(7,'琉璃 · 转山',165,33.,5.6,
       (0,0,0),(0,0,0),(0,0,0),(0,0,0),
       '在第二道弧形甬道内沿前行，贴近压顶砖，向上一个弯看。',18,curve=dict(kind='walk',ring=1,a=4.236,b=4.061))
    track(8,'山巅 · 双檐八方',180,21.85,7.1,
       (0,0,0),(0,0,0),(0.,0.,13.828),(0.,0.,13.903),
       '从树梢上方绕到八角亭前。两层瓦檐的转角依次显露。',18,curve=dict(kind='orbit',a=3.853,b=3.518,r0=15.431,r1=14.794,h0=12.827,h1=14.06))
    track(9,'檐角 · 一列瓦当',135,58.,6.3,
       (6.911,-5.548,13.306),(7.375,-3.653,13.768),(1.288,-3.151,13.274),(1.247,-3.151,13.138),
       '横移读出角脊、瓦垄和滴水，保留瓦下檐口。',18)
    track(10,'藻井 · 抬头',135,16.7,3.5,
       (-.533,-1.364,9.287),(.401,-1.319,9.515),(-.022,.0,11.363),(.0,.097,11.544),
       '人在亭中仰视。用小范围横移分开檩条、八角藻井和垂珠。',18,drift=(.0,-.046,.019))
    track(11,'山上看东门',165,55.,8.,
       (-.123,-2.006,10.034),(-.023,-.211,10.123),(.061,45.11,8.277),(.023,58.021,7.83),
       '隔着亭门看向第二座牌楼，沿前景门框慢慢推进。',18)
    track(12,'玲珑 · 石中见天',135,57.,4.5,
       (10.349,40.157,1.219),(11.472,40.649,1.546),(16.28,45.63,1.652),(16.358,45.57,2.368),
       '从林下低处绕向石峰。俯仰之间，孔里的远景会随视角改变。',19,focus=(.947,.973))
    track(13,'十九图 · 螺蛳牌楼',195,20.41,8.,
       (-.16,26.641,7.206),(.051,31.316,6.194),(0.,62.85,6.593),(0.,62.85,6.289),
       '让门前树阵、两侧叠石和三门同时入画。中券第一次泄出水光。',19)
    track(14,'石瓶 · 枝蔓',120,48.5,4.8,
       (-6.231,55.723,2.332),(-4.773,55.998,2.933),(-4.808,61.012,1.918),(-4.574,60.978,3.078),
       '视线从花瓶抬到攀缘纹。侧光强调花叶在白石上的投影。',19)
    track(15,'门后是方河',165,42.,8.,
       (.181,56.126,2.725),(.086,61.946,2.217),(.0,99.139,2.774),(.0,128.817,1.791),
       '向中券靠近，拉长门洞里的纵深，把远处的画街引进来。',19,focus=(.221,.981))
    track(16,'树影 · 长岸',150,37.,7.1,
       (-10.904,86.917,4.814),(-8.228,90.63,4.074),(-12.261,128.7,-.335),(-7.958,136.175,.276),
       '掠过西岸，顺着树列向湖东转身，先看水面反光。',20)
    track(17,'水际 · 曲阶',150,40.,5.6,
       (5.315,96.985,.015),(3.714,96.719,-.139),(2.417,94.729,-.926),(1.411,94.882,-.961),
       '贴水掠过西岸曲阶。叶片随波起伏，石阶从水下的深色逐渐过渡到阳光下的浅色。',20)
    track(18,'二十图 · 湖东线法画',195,135.,9.,
       (0.,92.161,3.281),(0.,97.182,2.729),(0.,252.81,3.815),(0.,252.81,3.811),
       '在水上用长焦压缩两岸的距离。两排分景墙看起来像一条很深的街。',20)
    track(19,'岸东 · 双券之一',165,35.25,5.6,
       (-10.923,236.984,2.143),(-12.429,239.274,2.471),(-13.728,254.55,4.163),(-14.097,254.55,4.341),
       '贴近北边的洞门，让券后立面和窗扇产生错位。',20)
    track(20,'入画 · 消失点',150,43.,6.3,
       (.66,252.978,1.713),(.092,257.112,1.683),(0.,280.771,2.292),(0.,281.851,2.129),
       '向东岸走进去。观察实景路面如何与最里一面山景画墙相接。',20)
    track(21,'斜看 · 十面布景',165,31.,8.,
       (19.131,249.707,16.531),(22.786,253.931,17.902),(.834,267.114,2.928),(1.192,268.737,2.671),
       '从高处斜看，逐层露出景墙的厚度和错开的位置。',20,drift=(.321,-.354,.13))
    track(22,'回望 · 门与山',210,49.5,9.,
       (2.66,137.146,14.897),(10.97,147.15,23.89),(.52,59.068,7.018),(3.25,57.745,9.85),
       '从水面回望，向东南侧后退上升。山亭从门楣后露出，西边的水塔与亭顶渐渐错开。',19)
    assert results[-1]['last']==60*FPS
    return results
def blend(a,b,t,bow=(0.,0.,0.)):return tuple(x+(y-x)*t+4.*q*t*(1.-t)for x,y,q in zip(a,b,bow))
def shot_pose(s,frame):
    p=(frame-s['first'])/(s['length']-1)
    t=p-.178*sin(2*pi*p)/tau
    move=s['path']
    eye=blend(*s['eye'],t,s['drift']);aim=blend(*s['target'],t,s['bias'])
    if move:
        a=move['a']+(move['b']-move['a'])*t
        if move['kind']=='orbit':
            r=move['r0']+(move['r1']-move['r0'])*t
            eye=L.polar(r,a,move['h0']+(move['h1']-move['h0'])*t)
        elif move['kind']=='walk':
            i=move['ring'];r=L.TRACK_R[i]
            eye=L.path(i,a,-.134+.126*t);eye=L.xyz(*eye[:2],eye[2]+.927+.166*t)
            th=a-.206-.025*t
            aim=L.path(i,th,.771-.501*t);aim=L.xyz(*aim[:2],aim[2]+.424+.261*t)
        else:raise ValueError(move)
    dx,dy,dz=(b-a for a,b in zip(eye,aim))
    focus=hypot(dx,dy,dz)*(s['focus'][0]+(s['focus'][1]-s['focus'][0])*L.finish((p-.061)/.818))
    angle=atan2(-dx,dy);height=pi*.5+atan2(dz,hypot(dx,dy))
    return dict(eye=eye,target=aim,angle=(height,0.,angle),focus=focus)
def timing():
    full=plan();rows=[]
    for s in full:
        poses=[shot_pose(s,f)for f in range(s['first'],s['last']+1)]
        travel=sum(dist(a['eye'],b['eye'])for a,b in zip(poses,poses[1:]))
        fastest=max(dist(a['eye'],b['eye'])*FPS for a,b in zip(poses,poses[1:]))
        closest=min(q['focus']for q in poses)
        assert closest>.31 and fastest<6.
        row={k:s[k]for k in ['id','name','first','mid','last','seconds','plate','lens','aperture','note']}
        row.update(travel_m=round(travel,5),max_speed_mps=round(fastest,4),min_focus_m=round(closest,4),
            poses=[dict(eye=[round(x,6)for x in q['eye']],target=[round(x,6)for x in q['target']],focus=round(q['focus'],6))
                for q in [poses[0],poses[(len(poses)-1)//2],poses[-1]]])
        rows.append(row)
    return rows
if __name__=='__main__':
    roll=timing();write(DOC/'shots.json',roll)
    print(len(roll),roll[-1]['last'],max(q['max_speed_mps']for q in roll))
