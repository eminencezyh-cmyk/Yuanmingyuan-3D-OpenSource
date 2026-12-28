"""Technical drawing generated from the same coordinate model as the scene."""
from layout import *
from evidence import read,write,sha
from pathlib import Path
from html import escape
import csv,math,sys
reg=read(DATA/'registration_report.json');obs=read(DATA/'plan_observations.json')
manifest=read(DATA/'reference_manifest.json')
rows=[
('前景衔接','大水法双塔中点至山心',142.10,'142.13 / 142.04','J + D7 + D8','总图和地样同向。两景采用同一条视觉中轴，横向读差约 0.56 米。'),
('西院','首道院界至山心',-WEST_BOUND,'95.95','J','本景向西开口，院外接景和背景林分组。'),
('西院','西牌楼轴至山心',-WEST,'61.28','J','总图取中。第七叶未详绘这座牌楼。'),
('西院','西门檐部宽',W_GATE['span'],'平面约 32.91','C17 + J','总图符号包括两侧收头。主体及披肩分开建，檐宽根据立面门洞折中。'),
('西院','西门最高处',W_GATE['crown'],'高宽比 0.645','C17','由图上檐宽乘以读图比例推定。'),
('西院','西门中券净宽',W_GATE['width'],'净宽比 0.152','C17','两旁方口净宽 2.04 米。'),
('西院','内院西墙距山心',-FIRST,'37.16','J + D7','内门宽度另参考地样。'),
('山庭','庭院南北宽',NORTH*2,'62.30','J','图面中心略偏。建模时以山心作对称处理。'),
('山庭','土山高',TOP,'约 8','S','指亭基外的平台，不含台阶、亭身和宝顶。'),
('山庭','道路净宽',TRACK_WIDTH,'约 1.50','S','本次取作石面宽。'),
('山庭','外圈直径',RINGS[0]*2,'58.59 / 39.89','D7 + J','按第七叶作外圈。金图尺寸与第三环接近，保留分歧。'),
('山庭','上部平台圈直径',RINGS[-1]*2,'8.92','D7','按地样最内线推算。'),
('山庭','八角亭对边宽',PAV['flats'],'地样多重八角线','C18 + D7','外墙对边距。亭基、柱头和檐口分别外挑。'),
('山庭','上檐宝顶标高',DOME,'亭高与檐宽约 1.61','C18','从场坪到最高处。顶上金属件、屋面及部分装饰推拟。'),
('东院','内院东墙距山心',SECOND,'38.11','J','中间通行。'),
('东院','螺蛳牌楼距山心',EAST,'62.84','J + D6','轴线由总图定，转折翼墙由地样控制。'),
('东院','东门主体宽',E_GATE['span'],'26.84 / 36.64','J + D6','后者含展开翼墙，比例沿用别叶。取总图控制体量。'),
('东院','东门最高处',E_GATE['crown'],'高宽比 0.551','C19','取侧楼宝顶。中央冠饰稍低。'),
('东院','东门中券净宽',E_GATE['width'],'净宽比 0.139','C19','两侧方口各约 1.88 米。'),
('方河','山心至西岸',RIVER_W,'90.96','J + D6','由池壁外轮廓控制。'),
('方河','东西长',RIVER_E-RIVER_W,'153.87','J','长边取规则部分，踏步、池角另做。'),
('方河','南北宽',BASIN*2,'45.05 / 47.38','J + D6','取总图。D6 的木刻或扫描缩放不能与总图一一重合。'),
('方河','相对水位',WATER_Z,'未注明','C20','依东岸踏步和倒影推定。'),
('线法画','首对门墙距山心',TOWN,'254.53','J + D5','两门与五对景片分列。'),
('线法画','长墙距山心',BACK,'284.09','J','与首对沿轴间距 29.55 米。'),
('线法画','长墙长度',80*CHI,'8 丈','Y','原表记高 3 尺 5 寸。模型中将这一尺度用于基墙，画面另立可编辑背板。')]
for i,dim in enumerate(RINGS,1):rows.append(('六环',f'第 {i} 环半径',dim,str(round(reg['d7_diameters'][i-1]/2,3)),'D7','圆心拟合后取整。'))
for obj in town_placements():
    k=obj['row'];n='北'if obj['side']==1 else'南'
    table=(Y_N if n=='北' else Y_S)[k-1]
    rows.append(('分景墙',n+str(k)+' 墙长',obj['size'],str(table[0])+' 尺' if table[0]else'借对面','Y + D5','以 0.32 米折算一营造尺，首道门墙另加拱券。'))
    rows.append(('分景墙',n+str(k)+' 墙厚',obj['depth'],str(table[1])+' 尺' if table[1]else'借对面','Y + D5','净距由总图与收分视线控制，未硬套每条间距。'))
def format_rows():
    with (DATA/'measurements.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['区域','对象','采用值 m','原图或文献读数','来源','取值办法与限制'])
        for area,name,value,raw,ref,why in rows:w.writerow([area,name,format(value,'.3f'),raw,ref,why])
    print(len(rows),'dimensions')
class Sheet:
    def __init__(self,w,h):
        self.d=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;fill:#153b37}.muted{fill:#51675e}.gold{fill:#8b5820}.number{font-family:Consolas,monospace}</style>',
        f'<rect width="{w}" height="{h}" fill="#faf7ee"/>']
    def box(self,x,y,w,h,color,stroke='none',sw=1,r=0):
        self.d.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{color}" stroke="{stroke}" stroke-width="{sw}" rx="{r}"/>')
    def poly(self,L,c='#315f55',w=1,fill='none',closed=False,dash='none'):
        p=' '.join(f'{x:.2f},{y:.2f}'for x,y in L)
        t='polygon'if closed else'polyline'
        self.d.append(f'<{t} points="{p}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{dash}"/>')
    def txt(self,x,y,msg,size=16,anchor='start',style='',weight=400):
        self.d.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" class="{style}">{escape(str(msg))}</text>')
    def circle(self,x,y,r,c,fill='none',sw=1):
        self.d.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" stroke="{c}" fill="{fill}" stroke-width="{sw}"/>')
    def save(self,name):
        (DATA/name).write_text('\n'.join(self.d+['</svg>']),encoding='utf8')
def site():
    p=Sheet(1540,1000);green='#376451';ink='#183d38';accent='#b56235';gray='#aeb7a7';light='#a2b796'
    p.txt(58,55,'线法山  ·  一条视线穿过四幅铜版图',34,weight=650)
    p.txt(60,90,'从大水法东侧的院界到湖东线法画，建筑、道路与池岸采用同一套米制坐标。',17,style='muted')
    p.txt(1470,53,'长春园    /    西洋楼东段',18,'end','gold',600)
    p.txt(1470,87,'数字复原推拟图    ·    上北下南',15,'end','muted')
    p.poly([(60,111),(1480,111)],gray)
    s=3.52;cx=408;cy=309
    def xy(u,v):return cx+s*u,cy-s*v
    def rect(a,b,h,m,c,stroke='none',sw=1):p.box(*xy(a,m),s*(b-a),s*(m-h),c,stroke,sw)
    rect(WEST_BOUND,EAST_BOUND,-NORTH,NORTH,'#e0e8d6',green,2)
    rect(WEST_BOUND,EAST_BOUND,-1.94,1.94,'#f4e5bc')
    for u in (FIRST,SECOND):
        for z in [-1,1]:p.poly([xy(u,z*NORTH),xy(u,z*2.6)],ink,3)
    for u,span in [(WEST,24.),(EAST,26.84)]:
        for z in (-1,1):
            p.poly([xy(u,z*1.95),xy(u,z*6.)],ink,9)
            p.poly([xy(u,z*8.),xy(u,z*span/2)],ink,10)
            if u==WEST:p.poly([xy(u,z*span/2),xy(u,z*31.15)],ink,2)
            else:
                p.poly([xy(u-10,z*17),xy(u+1,z*23),xy(u+11,z*19)],gray,8)
    for left,right,n in [(WEST_BOUND,WEST,6),(WEST,FIRST,4),(SECOND,EAST,3)]:
        for i in range(n):
            for j in range(5):
                for t in [-1,1]:
                    p.circle(*xy(left+(right-left)*(i+.52)/n,t*(5+5.25*j)),3.65,green,light,.8)
    for i,r in enumerate(RINGS):p.circle(*xy(0,0),r*s,green,['#b4c6a1','#c2d2af','#ccdbbb','#d4e2c4','#e4ebd5','#f5edd6'][i],1.1)
    p.poly([xy(3.65*cos((i+.5)*pi/4),3.65*sin((i+.5)*pi/4))for i in range(8)],ink,2,ink,True)
    corners=[(RIVER_W+1.6,BASIN),(RIVER_E-1.8,BASIN),(RIVER_E,BASIN-2.7),(RIVER_E,-BASIN+2.7),(RIVER_E-1.8,-BASIN),(RIVER_W+1.6,-BASIN),(RIVER_W,-BASIN+2.7),(RIVER_W,BASIN-2.7)]
    p.poly([xy(*x)for x in corners],'#448182',1.8,'#add1cf',True)
    for u in (RIVER_W,RIVER_E):
        for i in range(5):p.poly([xy(u+(i*.3 if u==RIVER_W else -i*.42),v)for v in (-5.,5.)],ink,.72)
    for i in range(24):
        for sign in (-1,1):p.circle(*xy(93+i*6.46,sign*26.8),3.45,green,light,.6)
    for a in town_placements():
        u=a['u'];h=a['depth']/2;v=a['v'];w=a['size']*.5;rect(u-h,u+h,v-w,v+w,ink)
    rect(BACK-.56,BACK+.56,-12.8,12.8,ink)
    p.poly([xy(WEST_BOUND,0),xy(BACK+2,0)],accent,1.1,dash='8 7')
    p.txt(cx+s*168,cy-19,'方  河',26,'middle','',650)
    p.txt(cx+s*168,cy+35,'153.90 × 45.05 m',18,'middle','number')
    for u,msg,oy in [(WEST,'17　西门',0),(0,'18　山亭',0),(EAST,'19　东门',0),(RIVER_W,'西岸',33),(RIVER_E,'东岸',33),(TOWN+16,'20　线法画',0)]:
        x,y=xy(u,NORTH);p.txt(x,151+oy,msg,17,'middle','',650);p.poly([(x,162+oy),(x,193)],green,1.2)
    for u in (WEST_BOUND,WEST,FIRST,0,SECOND,EAST,RIVER_W,RIVER_E,BACK,EAST_BOUND):
        x,y=xy(u,-NORTH);p.poly([(x,y),(x,y+9)],green)
        p.txt(x,y+29,f'{u:+.1f}'if u else '0',14,'middle','number')
    p.txt(66,480,'← 西接大水法    ·    横向标数为相对山心的东西距离，单位为米。',15,style='muted')
    for i in range(4):p.box(1106+44*i,471,44,7,ink if i%2==0 else '#faf7ee',ink)
    p.txt(1299,480,'50 m',14,style='number')
    p.poly([(1440,476),(1440,445),(1436,456),(1444,456),(1440,445)],ink,1.6)
    p.txt(1454,465,'北',14)
    p.poly([(60,505),(1480,505)],gray)
    p.txt(60,552,'沿六环上山',23,weight=650)
    p.txt(560,552,'同一座山，为什么图上的直径不同？',23,weight=650)
    cx,cy=269,754;s=5.74
    p.circle(cx,cy,HILLSIDE*s,'#c0ceae','#e0ebd5')
    for i,r in enumerate(RINGS):
        for h in (0,1):
            a=gap_axis(i)+pi*h;o=open_half(i)
            p.poly([xy(r*cos(a+o+(pi-2*o)*j/180),r*sin(a+o+(pi-2*o)*j/180))for j in range(181)],green,2.1)
    for start,spin,col in [(pi,1,'#ce9962'),(pi,-1,accent)]:
        p.poly([xy(u,v)for u,v,z in climb(start,spin)],col,3.1)
    p.poly([xy(3.48*cos((i+.5)*pi/4),3.48*sin((i+.5)*pi/4))for i in range(8)],ink,1,ink,True)
    p.txt(269,963,'西入口的两条上山路线    ·    东侧也可登顶',15,'middle','muted')
    for i,t in enumerate(['金毓丰总图上的圆约 39.9 米。地样第七叶的六圈断线，最外圈约 58.6 米。','总图里的圆和地样第三圈接近。建模时保留外侧两圈，把道路分成三组转折。','登山路径为推演方案。原址台阶、坡度和墙高都还需要现场数据来确认。']):
        p.txt(560,593+i*31,t,17,style='muted')
    p.txt(560,712,'从西侧登山到亭基    /    路线纵断面',20,weight=650)
    pts=list(climb());d=[0.]
    for a,b in zip(pts[:-1],pts[1:]):d.append(d[-1]+dist(a,b))
    for h in range(0,9,2):
        y=902-h*17.5
        p.poly([(599,y),(1466,y)],gray,.8,dash='2 6')
        p.txt(580,y+5,str(h),14,'end','number')
    P=[(599+867*dd/d[-1],902-17.5*q[2])for dd,q in zip(d,pts)]
    p.poly(P+[(1466,902),(599,902)],'none',0,'#e3e7ce',True)
    p.poly(P,accent,3)
    for i in range(6):
        pt=next(x for x in P if x[1]<=902-17.5*RAD[i]+.001);p.circle(*pt,4,ink,'#faf7ee',2)
        if i in (1,3,5):p.txt(pt[0],pt[1]-11,f'{RAD[i]:.2f} m',13,'middle','number')
    p.txt(598,933,'入口    0 m',15,style='muted');p.txt(1466,933,'亭基    约 172 m',15,'end','muted')
    p.txt(560,970,'高度方向放大约 3.5 倍。长度沿模型的道路中心线计算，图上不含亭基台阶。',15,style='muted')
    p.save('site.svg')
if __name__=='__main__':format_rows();site()