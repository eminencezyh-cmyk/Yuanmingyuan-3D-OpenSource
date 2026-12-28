# 画中游 · 线法山与湖东线法画
# Perspective Hill and the Painted Street

[首页](../../README.md)　·　[第 09 组 ZIP](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.2.0/09-xianfashan.zip)　·　[源码与重建](../../source/Xianfashan/README.md)　·　[离线重建包](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.2.0/Xianfashan-Rebuild.zip)　·　[帧表 CSV](edit.csv)　·　[摄影机参数 JSON](shots.json)

![线法山全景](../../images/xianfashan/hill.jpg)

## 街道从哪里开始变成一幅画？

打开 65 号 `Xianfashan-Cinema.blend`，分别输入 **3150** 和 **3390**。第一帧顺着石铺路看向远山，第二帧从斜后方看景墙与木撑。试着从第一处机位按小键盘 0 退出摄影机，再横移视点。近处屋檐会相互错开，远山依然留在同一面画墙上。

In file 65, compare frames **3150** and **3390**. Move sideways in the viewport to separate the shallow facades from the painted landscape. The rear construction is a proposal for how the effect could work.

| 第 3150 帧 · On axis | 第 3390 帧 · Behind the facades |
| :---: | :---: |
| [![街道正面](../../images/xianfashan/street.jpg)](../../images/xianfashan/street.jpg) | [![斜看背架](../../images/xianfashan/back.jpg)](../../images/xianfashan/back.jpg) |

## 22 个镜头 · Shot guide

从第 1 帧开始，共 3600 帧，每秒 60 帧。**影院版**先俯瞰全景，接着走到西门。**基础版**从西门起，先前的第 6 镜是全景。两版均有 22 个机位。中帧图来自影院版无字渲染，点图放大。开场的第 1 帧另列在页首。

The table lists inclusive ranges in the 60 fps cinema timeline and the corresponding base frames. Original camera numbers stay attached to the cameras after the reorder. Click any still for a larger view.

| 镜 / Shot | 中帧 / Still | 机位 / Camera | 影院版 / Cinema | 基础版 / Base | 镜头 / Lens |
| ---: | :---: | --- | ---: | ---: | ---: |
| 01 | <a href="../../images/xianfashan/01.jpg"><img width="215" src="../../images/xianfashan/01.jpg" alt="线法山与湖东线法画"></a> | 线法山与湖东线法画<br>Aerial of the spiral path | 1–180<br>**f90** | 841–1020 | 21.8 mm<br>f/9.5 |
| 02 | <a href="../../images/xianfashan/02.jpg"><img width="215" src="../../images/xianfashan/02.jpg" alt="西门"></a> | 西门<br>Cypresses and the west gate | 181–375<br>**f278** | 1–195 | 18.8 mm<br>f/8 |
| 03 | <a href="../../images/xianfashan/03.jpg"><img width="215" src="../../images/xianfashan/03.jpg" alt="石刻方门"></a> | 石刻方门<br>Stone surrounds | 376–510<br>**f443** | 196–330 | 40 mm<br>f/5.6 |
| 04 | <a href="../../images/xianfashan/04.jpg"><img width="215" src="../../images/xianfashan/04.jpg" alt="琉璃花冠"></a> | 琉璃花冠<br>The gilded crest | 511–645<br>**f578** | 331–465 | 43.85 mm<br>f/5.6 |
| 05 | <a href="../../images/xianfashan/05.jpg"><img width="215" src="../../images/xianfashan/05.jpg" alt="券洞借景"></a> | 券洞借景<br>Through the arch | 646–825<br>**f735** | 466–645 | 29.5 mm<br>f/7.1 |
| 06 | <a href="../../images/xianfashan/06.jpg"><img width="215" src="../../images/xianfashan/06.jpg" alt="山前望亭"></a> | 山前望亭<br>Pavilion above the wall | 826–1020<br>**f923** | 646–840 | 43.25 mm<br>f/8 |
| 07 | <a href="../../images/xianfashan/07.jpg"><img width="215" src="../../images/xianfashan/07.jpg" alt="环山甬道"></a> | 环山甬道<br>The winding path | 1021–1185<br>**f1103** | 1021–1185 | 33 mm<br>f/5.6 |
| 08 | <a href="../../images/xianfashan/08.jpg"><img width="215" src="../../images/xianfashan/08.jpg" alt="八角亭"></a> | 八角亭<br>Octagonal pavilion | 1186–1365<br>**f1275** | 1186–1365 | 21.85 mm<br>f/7.1 |
| 09 | <a href="../../images/xianfashan/09.jpg"><img width="215" src="../../images/xianfashan/09.jpg" alt="翼兽与瓦当"></a> | 翼兽与瓦当<br>Ridge beast and tile ends | 1366–1500<br>**f1433** | 1366–1500 | 58 mm<br>f/6.3 |
| 10 | <a href="../../images/xianfashan/10.jpg"><img width="215" src="../../images/xianfashan/10.jpg" alt="藻井"></a> | 藻井<br>Looking up at the ceiling | 1501–1635<br>**f1568** | 1501–1635 | 16.7 mm<br>f/3.5 |
| 11 | <a href="../../images/xianfashan/11.jpg"><img width="215" src="../../images/xianfashan/11.jpg" alt="东望牌楼"></a> | 东望牌楼<br>Facing the east gate | 1636–1800<br>**f1718** | 1636–1800 | 55 mm<br>f/8 |
| 12 | <a href="../../images/xianfashan/12.jpg"><img width="215" src="../../images/xianfashan/12.jpg" alt="玲珑石"></a> | 玲珑石<br>Sky through the rock | 1801–1935<br>**f1868** | 1801–1935 | 57 mm<br>f/4.5 |
| 13 | <a href="../../images/xianfashan/13.jpg"><img width="215" src="../../images/xianfashan/13.jpg" alt="螺蛳牌楼"></a> | 螺蛳牌楼<br>The shell archway | 1936–2130<br>**f2033** | 1936–2130 | 20.41 mm<br>f/8 |
| 14 | <a href="../../images/xianfashan/14.jpg"><img width="215" src="../../images/xianfashan/14.jpg" alt="花瓶与枝蔓"></a> | 花瓶与枝蔓<br>Vase and climbing vines | 2131–2250<br>**f2190** | 2131–2250 | 43.1 mm<br>f/4.8 |
| 15 | <a href="../../images/xianfashan/15.jpg"><img width="215" src="../../images/xianfashan/15.jpg" alt="借景方河"></a> | 借景方河<br>A glimpse of the river | 2251–2415<br>**f2333** | 2251–2415 | 42 mm<br>f/8 |
| 16 | <a href="../../images/xianfashan/16.jpg"><img width="215" src="../../images/xianfashan/16.jpg" alt="夹岸树影"></a> | 夹岸树影<br>Shadows on the bank | 2416–2565<br>**f2490** | 2416–2565 | 37 mm<br>f/7.1 |
| 17 | <a href="../../images/xianfashan/17.jpg"><img width="215" src="../../images/xianfashan/17.jpg" alt="临水曲阶"></a> | 临水曲阶<br>Curved steps at the water | 2566–2715<br>**f2640** | 2566–2715 | 40 mm<br>f/5.6 |
| 18 | <a href="../../images/xianfashan/18.jpg"><img width="215" src="../../images/xianfashan/18.jpg" alt="湖东线法画"></a> | 湖东线法画<br>The view across Fanghe | 2716–2910<br>**f2813** | 2716–2910 | 135 mm<br>f/9 |
| 19 | <a href="../../images/xianfashan/19.jpg"><img width="215" src="../../images/xianfashan/19.jpg" alt="临水券门"></a> | 临水券门<br>Arch on the east bank | 2911–3075<br>**f2993** | 2911–3075 | 30.66 mm<br>f/5.6 |
| 20 | <a href="../../images/xianfashan/20.jpg"><img width="215" src="../../images/xianfashan/20.jpg" alt="西洋街景"></a> | 西洋街景<br>Street and vanishing point | 3076–3225<br>**f3150** | 3076–3225 | 36.3 mm<br>f/6.3 |
| 21 | <a href="../../images/xianfashan/21.jpg"><img width="215" src="../../images/xianfashan/21.jpg" alt="分景墙与画屏"></a> | 分景墙与画屏<br>Side walls and the painted screen | 3226–3390<br>**f3308** | 3226–3390 | 26 mm<br>f/8 |
| 22 | <a href="../../images/xianfashan/22.jpg"><img width="215" src="../../images/xianfashan/22.jpg" alt="线法山"></a> | 线法山<br>Back toward the hill | 3391–3600<br>**f3495** | 3391–3600 | 49.5 mm<br>f/9 |

## 如何对图 · Comparing the engravings

在摄影机数据属性里，给原编号 01、05、13、18 的摄影机启用背景图像，按小键盘 0 查看第十七至二十图。它们是构图参照，正式渲染不会显示。画街尽头的远山是本次用 ImageGen 新绘的布景，画背构造、建筑尺寸与色彩均含推拟。

Original cameras 01, 05, 13 and 18 carry plates 17–20 as disabled backgrounds. They are used for comparison only. The painted valley is a contemporary ImageGen backdrop. The [historical notes](../HISTORY.md) and [credits](../../ATTRIBUTION.md) distinguish sources from artistic choices.

原创模型与图片 © 2026 eminencezyh-cmyk · [CC BY 4.0](../../LICENSE-MODELS.md) · [代码 MIT](../../LICENSE)
