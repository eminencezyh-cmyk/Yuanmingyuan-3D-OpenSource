# 从铜版画到三维庭院 · Reading the reconstruction

[项目首页](../README.md) · [English home](../README.en.md) · [模型目录](CATALOG.md)

## 从西面开始

海晏堂西面的看点在于水池、石蚌、双阶与二层入口如何相互遮挡。建议先看故宫博物院的[《圆明园铜版画册·海晏堂西面》](https://www.dpm.org.cn/collection/paint/370850.html)，再打开第 01 组的主工程。把相机移到池边，留意石蚌上缘在门口的哪个位置。沿石阶向上走，石蚌退到脚下，生肖坐像的排列才完整显现。

海晏堂的四个立面在[清代西洋楼铜版画册](https://www.dpm.org.cn/collection/paint/228650.html)中各有图版。[MIT Visualizing Cultures 的图版解读](https://visualizingcultures.mit.edu/garden_perfect_brightness_02/ymy2_essay02.html)还列出远瀛观、大水法和观水法的正面图。把它们放在同一个模型里，可以检查不同方向的建筑尺度能否相容。

## 第 03 组 · 七图对读

完整解压 03-xiyanglou.zip。保持两份工程相邻，打开 **Seven-Views.blend**，进入相机视图。用左右方向键在第 1321 到 1327 帧切换。可在相机数据属性的背景图像中调节透明度。F12 渲染三维场景，图版只用于视口对照。

| 图号 | 图名 | 工程帧 | 参与取景 / 全部点 | 焦距 mm | 像面中位偏差 px |
| --- | --- | ---: | ---: | ---: | ---: |
| 十 | 海晏堂西面 | 1321 | 10 / 12 | 34.79 | 12.38 |
| 十一 | 海晏堂北面 | 1322 | 10 / 12 | 20.78 | 34.71 |
| 十二 | 海晏堂东面 | 1323 | 7 / 9 | 37.73 | 3.39 |
| 十三 | 海晏堂南面 | 1324 | 10 / 12 | 18.81 | 36.43 |
| 十四 | 远瀛观正面 | 1325 | 12 / 12 | 14.25 | 10.79 |
| 十五 | 大水法正面 | 1326 | 9 / 11 | 26.54 | 25.82 |
| 十六 | 观水法正面 | 1327 | 8 / 10 | 31.84 | 34.28 |

焦距以 36 毫米画幅宽度换算。偏差以整页等比缩放至 1,200 像素宽后计算，反映选定图像特征的吻合程度。手工刻线、纸张折痕、构图取舍、相机假设和几何推拟都会影响测量。不能把像素差直接换算为建筑实测误差。

第十二图中，东面的折梯是主要参照物。第十图中，北侧鼎冠与模型仍有高度差。把视图从第十四图切换到第十五图，可以看到两幅图对同一区域采用了不同的构图取舍。工程保留了这些差异，便于继续研究。

[取点与相机参数](../source/Xiyanglou-Qianlong/docs/plate-fit.json) · [图版来源](../ATTRIBUTION.md) · [相机设置源码](../source/Xiyanglou-Qianlong/src/seven.py)

## 从海晏堂走向远瀛观

联景中以海晏堂为原点，+X 朝南、+Y 朝东、+Z 朝上。大水法一组向东平移 144.15 米。这是两套数字模型的拼接参数。原有资料对两景间距的估算有出入，过渡地带的树木与路径作了推拟。详见[拼接脚本](../source/Xiyanglou-Qianlong/src/join.py)。

由海晏堂向东，穿过双塔之间的庭院，朝北可见远瀛观高台，向南回望则可看见观水法。比对时可参照圆明园遗址公园的[远瀛观介绍](https://www.yuanmingyuanpark.cn/cgll/zyjd/ccy/201101/t20110105_231506.html)与[考古现场记录](https://www.yuanmingyuanpark.cn/xw/202005/t20200518_4405220.html)。

## 第 08 组 · 观水法与朝露分镜

[第 14–16 幅铜版画](https://visualizingcultures.mit.edu/garden_perfect_brightness_02/ymy2_essay02.html)分别提供远瀛观、大水法与观水法的正面视角。第 08 组把这些视角放进同一场景。观看[24 镜](dashuifa/README.md)时，可以从第 3 镜的轴线感受庭院深度，也可以在第 2、23 镜回望[观水法的石屏、御座和双鹤](https://visualizingcultures.mit.edu/garden_perfect_brightness_02/gallery/pages/ymy2016_GrandFtn_throne.htm)。局部金属表面、织物、雕纹与喷水表现服务于近距离镜头。

## 第 09 组 · 从线法山望向湖东

[《西洋楼透视图铜版画》](https://www.dpm.org.cn/ancient/yuanmingqing/160017.html)末四图提供西门、山亭、东门和湖东画面的观察次序。第 09 组将这些视点放在同一场地。工程中的摄影机 01、05、13、18 保留第十七至二十图供对照，正式渲染时关闭。

从[第 20 镜转到第 21 镜](xianfashan/README.md)，原先沿一条街排列的门窗逐渐露出侧面。这里以有进深的屋面、分景墙和一面山景画布演示透视。画背的斜撑、板材、紧固件及其尺寸是对构造的推拟。街道末端的风景是本项目用 ImageGen 新绘的画面，不能作为清代原画的证据。地样量点、比例推算、视点取舍与资料出处见[重建包](../source/Xianfashan/README.md)中的 `docs/research.md` 和 `docs/measurements.csv`。

## 第 10 组 · 从西园穿堂至东桥

铜版图第六图画西面的五楼，第七图画东面的石龛。两图的共同线索是中轴上的开口。第 10 组将门洞、雀室和水桥连在一个场景里，可用 [11、12 号相机](yangquelong/README.md)从两个方向查看。

两幅版画能约束外观和透视，无法单独确定穿堂进深和各层标高。[资料与尺寸说明](yangquelong/ATTRIBUTION.md)列出模型采用的尺度。孔雀的种类、雌雄位置、羽色与动作均为创作取舍。

## 哪些部分仍有推测

- **建筑**　版画与遗址可以互相约束立面和相对位置。未保留下来的背面、局部构造、室内布置及材料颜色含有推拟。
- **生肖**　模型采用铜兽首与石身的组合。四肢姿态、衣纹、持物、部分兽首造型和朝向由制作者推演。各坐像可单独打开检查。
- **水钟**　时辰切换、正午齐喷和阶旁流水由程序控制。日景主场景的 `noon_seconds` 设为 60 秒，服务于演示。水压、管径、下落时间及流态也属于动画设计。
- **环境**　雨、落叶、锈色、光照与摄影机运动体现创作选择。远景地势只参与天际线，不用于复原清代园址的精确高程。

## English reading guide

The model interprets the late Qianlong-period Western Mansions. Compare the [Palace Museum’s Haiyantang west view](https://www.dpm.org.cn/collection/paint/370850.html) and [MIT’s annotated sequence of engravings](https://visualizingcultures.mit.edu/garden_perfect_brightness_02/ymy2_essay02.html) with the joined site in set 03. Frames 1321–1324 correspond to the west, north, east and south facades of Haiyantang. Frames 1325–1327 show Yuanyingguan, the Great Fountain and the viewing court.

The table describes marked points, effective focal length and median image-plane residual at a reference page width of 1,200 pixels. These values quantify image alignment only. Engraved perspective, interpretation of the marks and the modeled surfaces all contribute to residuals. The two courts share one scene, with paths and plantings inferred across their junction.

Details of lost sculptures, interiors, paint, planting, water pressure and timing remain conjectural. The noon interval and rainfall are presentation choices. For corrections, please include the file, object or frame, the corresponding image or archival record, and the change you propose.

Set 09 follows plates 17–20 from the west gate to the perspective scenery beyond Fanghe. The [last three camera moves](xianfashan/README.md) show how shallow facades, a painted landscape and timber supports can create depth from one viewpoint. The supports are hypothetical and the backdrop is an ImageGen painting made for this reconstruction.

Set 10 connects the two elevations in plates VI and VII through a shared passage. The [evidence notes](yangquelong/ATTRIBUTION.md) identify the modeled dimensions and the assumptions behind the garden and peafowl.
