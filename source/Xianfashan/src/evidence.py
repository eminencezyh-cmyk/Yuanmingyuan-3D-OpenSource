"""Keep originals, orthogonal linework and interpretive perspective plates distinct."""
from pathlib import Path
import json,hashlib,math,sys
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs'
def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,payload):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(payload,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
def sha(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
COP=read(DOC/'plates.json')
CAD='https://commons.wikimedia.org/wiki/File:CADAL11107133_圓明園專號—國立北平圖書館館刊第七卷第三四號.djvu?page='
PARK='https://www.yuanmingyuanpark.cn/'
refs=[
 ('P','故宫博物院 · 《圆明园长春园图》','https://www.dpm.org.cn/ancient/yuanmingqing/160017.html','图册名称、景观次序和版次。'),
 ('C','西洋楼透视图铜版画 · 第十七至二十景',COP['credit_url'],'同一藏本的四幅原图。透视、细部和远近比例带有绘制者的取舍。'),
 ('S','圆明园遗址公园 · 线法山',PARK+'cgll/zyjd/ccy/201101/t20110105_231503.html','山高约 8 米，蹬道宽约 1.5 米，三折、黄绿矮墙、八角亭与东西牌楼。'),
 ('W','圆明园遗址公园 · 线法画',PARK+'cgll/zyjd/ccy/201101/t20110105_231502.html','方河与岸东分列的布景墙。简介使用七道的说法。'),
 ('Y','朱翊纶、曹新 · 图像学视角下圆明园西洋楼几何学设计方法探源，图 8、表 1',PARK+'xs/ktsb/202505/t20250506_4768240.html','19 世纪样式雷图的尺度记录。表列南北六列序号与后墙，段落计数不同。采用能对应地样的部分。'),
 ('M','MIT Visualizing Cultures · Perspective Hill，图 17 至 20','https://visualizingcultures.mit.edu/garden_perfect_brightness_02/ymy2_essay02.html','五对分景侧墙和立体、绘画相结合的解释。'),
 ('J','张复合 · 圆明园“西洋楼”与中国近代建筑史，第 7 页图 2 下图','https://www.tup.tsinghua.edu.cn/upload/books/yz/061622-01.pdf#page=7','金毓丰 1980 年平面，取比例尺、跨院轴距与方河范围。'),
 ('D7','国立北平图书馆馆刊 · 圆明园专号，地样第 7 叶',CAD+'7','同心环及开口、八角台基、分院墙。原图上东左北。'),
 ('D6','同刊 · 地样第 6 叶',CAD+'6','东门的转折翼墙、叠石、轩前与方河西岸。'),
 ('D5','同刊 · 地样第 5 叶',CAD+'5','方河东岸曲折池角、六对横向短构件与一条长墙。'),
 ('D8','同刊 · 地样第 8 叶',CAD+'8','前景双塔中心距与地样间接标尺。只作对照，各叶缩放会有差异。'),
 ('O','谢满禄旧影今夕（五）','https://www.mhymy.com/xgjy/3705.html','西门七组琉璃顶饰和中圆侧方的图文旁证。使用旧照辨认遗存，现代复原图不作为尺寸依据。'),
 ('G','圆明园遗址公园 · 圆明园首次修复琉璃，再现彩色西洋楼',PARK+'xw/202012/t20201231_4445252.html','白色石材与彩釉构件的关系。黄绿、天青与翡翠釉作为色彩依据，部位分配含推测。'),
 ('T','故宫学研究院 · 连延楼阁仿西洋','https://www.dpm.org.cn/learing_detail/379500.html','铜版图可结合遗存及图档来读。门楼、绘墙及山体留存程度不一。')]
plates=[
 ('西门正面','西向立面，向东看','中间圆券，两侧方口，四道突出壁柱，七组主顶饰，侧墙、带状铺路与修剪植株。',[1255,762,1490,970],[[63,231],[1021,231],[471,421],[617,421],[546,43],[546,661]]),
 ('登山与石亭','从西院向东','低墙对开，柱头花瓶。环路开口交错，山上乔木露干。亭体八面、角脊翘起、双层收顶。',[1240,346,1540,1570],[[369,252],[641,252],[466,348],[539,348],[503,17],[504,456]]),
 ('螺蛳牌楼','从山脚向东','立面折转，檐口起伏，三门之上有冠饰、贝壳和花木纹。两侧叠石，门后透水。',[1170,806,1690,990],[[20,330],[1115,330],[485,405],[637,405],[265,35],[564,638]]),
 ('湖东线法画','由水面向东看','东岸曲阶、成对的洞门、两列退缩的屋面、房舍与山景。视点和画面取舍有待校核。',[173,612,3670,1040],[[40,88],[1086,89],[102,156],[162,156],[132,14],[133,281]])]
def build():
    items=[]
    for p,detail,sample_w in zip(COP['pages'],plates,[1080,995,1140,1120]):
        a=ROOT/p['file'];assert a.exists() and sha(a)==p['sha256']
        name,view,features,roi,marks=detail
        xy=[[round(roi[0]+x*roi[2]/sample_w,2),round(roi[1]+y*roi[2]/sample_w,2)]for x,y in marks]
        items.append(dict(**p,label=name,view=view,projection='drawn perspective',metric=False,observations=features,crop_xywh=roi,
              landmarks_in_source_px=xy,ratio_height_to_span=round((marks[5][1]-marks[4][1])/(marks[1][0]-marks[0][0]),3),
              ratio_opening_to_span=round((marks[3][0]-marks[2][0])/(marks[1][0]-marks[0][0]),3)))
    write(DOC/'reference_manifest.json',dict(title='线法山及湖东线法画 · 图源登记',period='清乾隆后期意象，后世地样校读',units='m',metric_axis='U East, V North, Z Up → Blender (-V,U,Z)',references=[dict(id=i,title=n,url=u,use=s)for i,n,u,s in refs],
         assumptions=['版画有透视和局部夸饰，不能直接把像素距离换成米。','画面量点依次为整面左右、门净宽两侧、顶与底。第二十图先取双门总跨度，再量北门的净宽和高度。','图面坐标以原始图左上角为原点。手工读数容许约一至三处刻线宽度的误差。','总平面只控制整体位置。六、七叶约束局部形制，旧地样与后世研究图的细部各有省略。','未找到原物的正交施工立面和同期完整色样。相机比对只作构图诊断。'],plates=items))
    print('Evidence',len(items),'plates',len(refs),'sources')
if __name__=='__main__':build()