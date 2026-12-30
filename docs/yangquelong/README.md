# 养雀笼 · 晨光过廊
## The Aviary · Morning Light in the Passage

[项目首页](../../README.md)　·　[第 10 组模型 ZIP](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.3.0/10-yangquelong.zip)　·　[22 镜导览](#shots)　·　[重建源码](../../source/Yangquelong/)　·　[离线重建包](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.3.0/Yangquelong-Rebuild.zip)　·　[依据与鸣谢](ATTRIBUTION.md)

## 穿过这座门，再回头看

从西园沿石路走近，先看到朱柱和高低错落的琉璃屋顶。穿过两间雀室之间的拱廊，走到桥上回头，眼前是一整面弧形石墙。找一找下图正中的门洞，便能把两幅景象接起来。

| 西园望向五楼 · West | 东桥回望石龛 · East |
| :---: | :---: |
| [![西面五楼、柱廊、喷水塔和花畦](../../images/yangquelong/68.jpg)](../../images/yangquelong/68.jpg) | [![东面龛墙、铁花门与水桥](../../images/yangquelong/east.jpg)](../../images/yangquelong/east.jpg) |
| 基础版 11 号机位 · 参照第六图 | 基础版 12 号机位 · 参照第七图 |

Both views show the same building. Find the opening between the red columns on the west and follow it through the aviary to the carved stone gate on the east. These renders use cameras 11 and 12 in the base scene. The proportions and colors are interpretations of the two engravings.

## 选择工程 · Choose a scene

用 Blender 5.3.1 打开解压后的文件。两份工程均已打包 18 张贴图及环境图，查看时可保持自动执行脚本关闭。模型包提供可编辑的三维场景。配乐、剪辑工程和视频文件不在本次发布范围内。

| 编号 | 压缩包内路径 | 适合查看 |
| ---: | --- | --- |
| **67** | `Yangquelong/Yangquelong-Cinema.blend` | 竖幅动画。沿时间线播放，22 个镜头随标记切换。雌雄孔雀、水柱和水面都有动作。 |
| **68** | `Yangquelong/Yangquelong.blend` | 基础模型。12 个独立机位，孔雀保持静态，喷水塔保留水流动画。 |

- **看动画**　打开 67 号工程，按小键盘 `0` 可进出相机视图。第 10 集合包含 22 台动画相机。跳到下表的粗体帧号，按 `F12` 渲染单帧。复杂场景在视口中可能无法实时播放。
- **看立面**　打开 68 号工程，从第 09 集合选中一台相机。把鼠标移到三维视图上，按 `Ctrl` + 小键盘 `0` 设为活动相机。前十台采用 1080 × 1920。复现页首两张宽幅图时，分别将输出分辨率设为 2400 × 1418 和 2400 × 1478，百分比设为 100%。
- **改模型**　用另存副本保留原场景。重复构件会共享网格，若只调整某一件，先将其网格数据独立化。叶片、羽毛等含薄面，材质使用空间坐标和顶点色。导入其他引擎前需另做 UV 和烘焙。

Open **67** in Blender 5.3.1 for the animated cut. Timeline markers select the cameras in collection 10. Use **68** to inspect the architecture without camera cuts. Select a camera in collection 09 and press Ctrl + Numpad 0 over the 3D viewport. Set the output size for the two wide views as indicated above. The 18 image assets are packed into both files.

## 从一眨眼看懂动作 · A blink in ten frames

| 第 7 镜 · 眼睑与冠羽 | 第 8 镜 · 尾屏眼斑 | 第 16 镜 · 另一侧的面纹 |
| :---: | :---: | :---: |
| <a href="../../images/yangquelong/07.jpg"><img src="../../images/yangquelong/07.jpg" width="214" alt="雄孔雀侧脸与冠羽"></a> | <a href="../../images/yangquelong/08.jpg"><img src="../../images/yangquelong/08.jpg" width="214" alt="长覆羽上的眼斑与羽轴"></a> | <a href="../../images/yangquelong/67.jpg"><img src="../../images/yangquelong/67.jpg" width="214" alt="铜网前的蓝孔雀，摄影机拍向它的另一侧"></a> |
| f1098 · Crest | f1257 · Eyespots | f2490 · Profile |

1. 在 67 号工程的第 7 镜，从 **1034** 逐帧走到 **1043**。观察第 1038、1039 帧的眼睑。选中 `雄孔雀 · 眨眼`，在网格数据中查看形态键。它们保存了眼睑开合时的几种形状。
2. 在大纲中搜索 `雄孔雀 · 动作骨架` 或 `雌孔雀 · 动作骨架`。每只鸟有 12 根骨骼。由颈根一路向上看，头部转向时，冠羽会稍后跟上。回到第 6 镜看俯首，注意脚趾与地面的接触。
3. 对比 **1098** 和 **2490** 帧。两次都对焦在眼睛上，镜头从鸟的两侧观察。对焦距离随眼睛变化，构图只跟随部分头部运动，画面里仍看得出抬头的幅度。
4. 在 **771** 帧和 **2802** 帧附近往返播放。西庭翻尾水法与东庭叠泉的水柱两端固定，中段由错开相位的形态键驱动。水面的两层动态细纹改变反射。水景采用几何和材质动画，未进行流体模拟。

Step through frames **1034–1043** in file 67 to see the eyelids close and reopen. Each bird uses a 12-bone rig plus eyelid shape keys. Compare frames **1098** and **2490** for eye tracking from opposite sides. At **771** and **2802**, check the fixed ends of the moving water streams.

<a id="shots"></a>

## 22 个镜头 · Shot guide

[剪辑帧表 CSV](edit.csv)　·　[相机与对焦参数 JSON](shots.json)

67 号工程的时间线从第 1 帧到第 3600 帧，60 帧/秒，共 60 秒，竖幅 1080 × 1920。每段均含首尾帧。单击下图可放大查看无字中帧。JSON 为每镜记录首帧、中帧和尾帧的相机位置、旋转四元数及对焦距离。位置和距离以米计，四元数顺序为 W、X、Y、Z。

All ranges are inclusive. Bold frame numbers identify the clean render previews. The JSON file records position in metres, rotation in WXYZ order and focus distance in metres at the first, middle and last frames of each shot.

| 镜 / Shot | 中帧 / Still | 景名与看点 / Subject | 帧段 / Frames | 焦距与光圈 / Lens |
| ---: | :---: | --- | ---: | ---: |
| 01 | <a href="../../images/yangquelong/01.jpg"><img src="../../images/yangquelong/01.jpg" alt="圆明园·养雀笼 · West garden on axis" width="105"></a> | **圆明园·养雀笼**<br>West garden on axis<br><br>镜头向前、向下，沿石路靠近西侧门廊。 | 1–240<br>**f120** | 23 mm<br>f/11 |
| 02 | <a href="../../images/yangquelong/02.jpg"><img src="../../images/yangquelong/02.jpg" alt="西园·花畦 · Parterres from above" width="105"></a> | **西园·花畦**<br>Parterres from above<br><br>从花畦上方认出五组屋顶，留意后面的白石栏杆。 | 241–408<br>**f324** | 22.6 mm<br>f/16 |
| 03 | <a href="../../images/yangquelong/03.jpg"><img src="../../images/yangquelong/03.jpg" alt="养雀笼·五楼 · The five roof bays" width="105"></a> | **养雀笼·五楼**<br>The five roof bays<br><br>侧看朱柱的间距和屋顶高低，中央一楼最高。 | 409–564<br>**f486** | 24 mm<br>f/8 |
| 04 | <a href="../../images/yangquelong/04.jpg"><img src="../../images/yangquelong/04.jpg" alt="五楼·檐下彩画 · Painted eaves" width="105"></a> | **五楼·檐下彩画**<br>Painted eaves<br><br>沿瓦当看过去，梁下的彩画渐渐露出。 | 565–702<br>**f633** | 44 mm<br>f/7.1 |
| 05 | <a href="../../images/yangquelong/05.jpg"><img src="../../images/yangquelong/05.jpg" alt="西庭·翻尾水法 · Fish-tail fountain" width="105"></a> | **西庭·翻尾水法**<br>Fish-tail fountain<br><br>沿翻卷的石刻鱼尾向下找水流的落点。 | 703–840<br>**f771** | 38 mm<br>f/5.6 |
| 06 | <a href="../../images/yangquelong/06.jpg"><img src="../../images/yangquelong/06.jpg" alt="北雀室·蓝孔雀 · Peacock in the north chamber" width="105"></a> | **北雀室·蓝孔雀**<br>Peacock in the north chamber<br><br>雄鸟俯首再抬头，脚趾仍贴着地面。 | 841–1014<br>**f927** | 41 mm<br>f/7.1 |
| 07 | <a href="../../images/yangquelong/07.jpg"><img src="../../images/yangquelong/07.jpg" alt="蓝孔雀·冠羽 · The crest" width="105"></a> | **蓝孔雀·冠羽**<br>The crest<br><br>把时间线拖过第 1038 帧，观察眼睑合拢和张开。 | 1015–1182<br>**f1098** | 59 mm<br>f/7.1 |
| 08 | <a href="../../images/yangquelong/08.jpg"><img src="../../images/yangquelong/08.jpg" alt="蓝孔雀·尾屏眼斑 · Eyespots on the train" width="105"></a> | **蓝孔雀·尾屏眼斑**<br>Eyespots on the train<br><br>长覆羽上的眼斑排成几道错开的弧线。 | 1183–1332<br>**f1257** | 53 mm<br>f/6.3 |
| 09 | <a href="../../images/yangquelong/09.jpg"><img src="../../images/yangquelong/09.jpg" alt="北雀室·回眸 · A glance back" width="105"></a> | **北雀室·回眸**<br>A glance back<br><br>正面望向北雀室，观察头颈先后转动。 | 1333–1488<br>**f1410** | 42 mm<br>f/5.6 |
| 10 | <a href="../../images/yangquelong/10.jpg"><img src="../../images/yangquelong/10.jpg" alt="南雀室·雌孔雀 · Peahen in the south chamber" width="105"></a> | **南雀室·雌孔雀**<br>Peahen in the south chamber<br><br>雌鸟胸前的浅色羽片与绿色颈羽相接。 | 1489–1656<br>**f1572** | 48 mm<br>f/8 |
| 11 | <a href="../../images/yangquelong/11.jpg"><img src="../../images/yangquelong/11.jpg" alt="南雀室·顾盼 · Peahen in profile" width="105"></a> | **南雀室·顾盼**<br>Peahen in profile<br><br>从白色眼纹看向头顶，冠羽随头部摆动。 | 1657–1824<br>**f1740** | 63 mm<br>f/6.3 |
| 12 | <a href="../../images/yangquelong/12.jpg"><img src="../../images/yangquelong/12.jpg" alt="养雀笼·穿堂 · Through the passage" width="105"></a> | **养雀笼·穿堂**<br>Through the passage<br><br>从铜网之间向东走，拱门框住远处树影。 | 1825–1962<br>**f1893** | 26 mm<br>f/9 |
| 13 | <a href="../../images/yangquelong/13.jpg"><img src="../../images/yangquelong/13.jpg" alt="穿堂·券顶 · Under the vault" width="105"></a> | **穿堂·券顶**<br>Under the vault<br><br>仰望穿堂，顺着券石的接缝看拱顶的进深。 | 1963–2112<br>**f2037** | 27 mm<br>f/8 |
| 14 | <a href="../../images/yangquelong/14.jpg"><img src="../../images/yangquelong/14.jpg" alt="东门·铁花 · Ironwork above the gate" width="105"></a> | **东门·铁花**<br>Ironwork above the gate<br><br>门扇向外打开，半圆花窗仍留在拱券内。 | 2113–2262<br>**f2187** | 39 mm<br>f/6.3 |
| 15 | <a href="../../images/yangquelong/15.jpg"><img src="../../images/yangquelong/15.jpg" alt="北雀室·金翎 · Wing coverts" width="105"></a> | **北雀室·金翎**<br>Wing coverts<br><br>近看翼羽的黑白波纹和短羽之间层叠的边界。 | 2263–2412<br>**f2337** | 85 mm<br>f/8 |
| 16 | <a href="../../images/yangquelong/16.jpg"><img src="../../images/yangquelong/16.jpg" alt="蓝孔雀·侧影 · Peacock in profile" width="105"></a> | **蓝孔雀·侧影**<br>Peacock in profile<br><br>从另一侧看雄鸟，背景换成了朱柱和铜网。 | 2413–2568<br>**f2490** | 57 mm<br>f/7.1 |
| 17 | <a href="../../images/yangquelong/17.jpg"><img src="../../images/yangquelong/17.jpg" alt="东庭·花门 · The east gate" width="105"></a> | **东庭·花门**<br>The east gate<br><br>回到东庭，从铁门外回望刚才走过的穿堂。 | 2569–2724<br>**f2646** | 28 mm<br>f/7.1 |
| 18 | <a href="../../images/yangquelong/18.jpg"><img src="../../images/yangquelong/18.jpg" alt="东水法·叠泉 · Cascading bowls" width="105"></a> | **东水法·叠泉**<br>Cascading bowls<br><br>从上方的悬瓶沿水柱看到下方的石盏。 | 2725–2880<br>**f2802** | 42 mm<br>f/6.3 |
| 19 | <a href="../../images/yangquelong/19.jpg"><img src="../../images/yangquelong/19.jpg" alt="东门·雕龛 · Carved niche" width="105"></a> | **东门·雕龛**<br>Carved niche<br><br>把雕龛的深度和伸出的翼柱放在一起看。 | 2881–3042<br>**f2961** | 27 mm<br>f/9 |
| 20 | <a href="../../images/yangquelong/20.jpg"><img src="../../images/yangquelong/20.jpg" alt="东水院·石桥 · On the stone bridge" width="105"></a> | **东水院·石桥**<br>On the stone bridge<br><br>沿石桥前行，门洞逐渐靠近画面中央。 | 3043–3192<br>**f3117** | 21.4 mm<br>f/9 |
| 21 | <a href="../../images/yangquelong/21.jpg"><img src="../../images/yangquelong/21.jpg" alt="东水院·临波 · Along the water" width="105"></a> | **东水院·临波**<br>Along the water<br><br>压低视线，水面起伏将白石门墙的倒影分开。 | 3193–3372<br>**f3282** | 21.9 mm<br>f/10 |
| 22 | <a href="../../images/yangquelong/22.jpg"><img src="../../images/yangquelong/22.jpg" alt="圆明园·养雀笼 · East elevation across the canal" width="105"></a> | **圆明园·养雀笼**<br>East elevation across the canal<br><br>摄影机从中轴后退升起，露出水渠两岸和整座东门。 | 3373–3600<br>**f3486** | 23.5 mm<br>f/12 |

## 复原边界 · Interpretation

西面门廊和东面石龛以清代西洋楼铜版图第六、七图为主要依据。两幅画提供了相反方向的外观，建筑进深、绝对尺度、配色、林木与动物行为含创作判断。两只蓝孔雀及其分室位置是本场景的选择。园墙外的林地服务于镜头构图，使用时请留意可见范围。

The facades follow plates VI and VII. Depth, dimensions, finish, planting, species, placement and movement of the birds are interpretive choices. The landscape beyond the garden walls is a backdrop.

[复原依据与素材鸣谢](ATTRIBUTION.md)　·　[贴图来源和校验值](textures.json)　·　[发行页](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/tag/v1.3.0)

原创模型与图片 © 2026 eminencezyh-cmyk · [CC BY 4.0](../../LICENSE-MODELS.md) · [代码 MIT](../../LICENSE)
