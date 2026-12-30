# 工程目录 · Model catalog

[项目主页](../README.md) · [English](../README.en.md) · [版本下载](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases) · [JSON](catalog.json) · [SHA-256](SHA256SUMS.txt)

**单件下载**　取得[主分支源码](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/archive/refs/heads/main.zip)并解压，在仓库根目录运行 `python tools/get_one.py 12`，其中 12 是下表的 ID。可一次指定多个编号。详见[下载指南](../tools/README.md)。

Use the ID with `python tools/get_one.py 12` from a main-branch checkout to download an individual file. Set numbers and file IDs are independent.

68 份文件分为十组。按文件名在对应 ZIP 中寻找工程。每份文件附所属场景、相机及几何统计，完整信息见 JSON。

Find each file inside its numbered archive. **Faces** counts stored mesh polygons once per data-block, before modifiers. **Images** includes packed images from linked libraries. Figures overlap across study files, so adding them would count the same geometry multiple times.

面数按网格数据块计数，未经修改器求值，同一文件内共享的网格只计一次。贴图计数包含链接库图像。各研究版中有相同几何，跨文件不做累加。列表中的尺寸以 MiB 为单位。

[01 海晏堂与十二生肖水钟](#set-01) · [02 大水法与远瀛观](#set-02) · [03 西洋楼两院联景](#set-03) · [04 雨落海晏堂](#set-04) · [05 石作、铜铸与水法](#set-05) · [06 辰龙成形](#set-06) · [07 早期习作](#set-07) · [08 大水法与远瀛观 · 朝露](#set-08) · [09 线法山与湖东线法画](#set-09) · [10 养雀笼](#set-10)

<a id="set-01"></a>

## 01　海晏堂与十二生肖水钟 · Haiyantang & the zodiac water clock

`01-haiyantang.zip`　·　894.4 MiB

建议打开 Haiyantang-Qianlong/Haiyantang.blend，主相机从西院靠近。第 1321 帧适合看午正齐喷。models/zodiac 下有十二个独立坐像。study/Water-Clock.blend 以 42 秒演示各时辰。主场景中 W00 集合内的水力钟可用 manual_seconds 调整。

Open Haiyantang-Qianlong/Haiyantang.blend. Try frame 1321 for the noon jets. Individual figures are in models/zodiac. Use study/Water-Clock.blend for a 42-second time demonstration. The clock in collection W00 has a manual_seconds control.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 01 | 海晏堂 · 午正<br>Haiyantang, noon | `Haiyantang-Qianlong/Haiyantang.blend` | 3,057,000 | 17 | 172.9 |
| 02 | 西楼 · 十一间<br>Main hall, eleven bays | `Haiyantang-Qianlong/models/01-Hall.blend` | 292,041 | 7 | 32.0 |
| 03 | 锡海 · 水车房与连廊<br>Reservoir and pump house | `Haiyantang-Qianlong/models/02-Reservoir.blend` | 220,715 | 11 | 39.1 |
| 04 | 十二时辰 · 兽首人身<br>Zodiac ensemble | `Haiyantang-Qianlong/models/03-Zodiac.blend` | 777,277 | 3 | 42.4 |
| 05 | 西面水法 · 石蚌与水力钟<br>Fountain and terraces | `Haiyantang-Qianlong/models/04-Fountain.blend` | 1,495,710 | 6 | 100.2 |
| 06 | 园林 · 东西庭<br>Garden and forecourt | `Haiyantang-Qianlong/models/05-Garden.blend` | 1,048,534 | 14 | 76.2 |
| 07 | 贝壳与双鱼 · 单体<br>Giant shell and twin fish | `Haiyantang-Qianlong/models/06-Shell.blend` | 104,617 | 5 | 24.8 |
| 08 | 生肖坐像 · 鼠<br>Zodiac · Rat | `Haiyantang-Qianlong/models/zodiac/01-鼠.blend` | 58,358 | 3 | 19.3 |
| 09 | 生肖坐像 · 牛<br>Zodiac · Ox | `Haiyantang-Qianlong/models/zodiac/02-牛.blend` | 61,380 | 3 | 19.4 |
| 10 | 生肖坐像 · 虎<br>Zodiac · Tiger | `Haiyantang-Qianlong/models/zodiac/03-虎.blend` | 78,299 | 3 | 19.9 |
| 11 | 生肖坐像 · 兔<br>Zodiac · Rabbit | `Haiyantang-Qianlong/models/zodiac/04-兔.blend` | 59,381 | 3 | 19.3 |
| 12 | 生肖坐像 · 龙<br>Zodiac · Dragon | `Haiyantang-Qianlong/models/zodiac/05-龙.blend` | 66,890 | 3 | 19.6 |
| 13 | 生肖坐像 · 蛇<br>Zodiac · Snake | `Haiyantang-Qianlong/models/zodiac/06-蛇.blend` | 68,934 | 3 | 19.7 |
| 14 | 生肖坐像 · 马<br>Zodiac · Horse | `Haiyantang-Qianlong/models/zodiac/07-马.blend` | 76,620 | 3 | 19.9 |
| 15 | 生肖坐像 · 羊<br>Zodiac · Goat | `Haiyantang-Qianlong/models/zodiac/08-羊.blend` | 62,994 | 3 | 19.5 |
| 16 | 生肖坐像 · 猴<br>Zodiac · Monkey | `Haiyantang-Qianlong/models/zodiac/09-猴.blend` | 56,822 | 3 | 19.2 |
| 17 | 生肖坐像 · 鸡<br>Zodiac · Rooster | `Haiyantang-Qianlong/models/zodiac/10-鸡.blend` | 61,539 | 3 | 19.4 |
| 18 | 生肖坐像 · 狗<br>Zodiac · Dog | `Haiyantang-Qianlong/models/zodiac/11-狗.blend` | 57,084 | 3 | 19.2 |
| 19 | 生肖坐像 · 猪<br>Zodiac · Pig | `Haiyantang-Qianlong/models/zodiac/12-猪.blend` | 68,976 | 3 | 19.6 |
| 20 | 十二时辰 · 固定机位<br>Water clock demonstration | `Haiyantang-Qianlong/study/Water-Clock.blend` | 3,057,000 | 17 | 172.9 |

<a id="set-02"></a>

## 02　大水法与远瀛观 · Dashuifa & Yuanyingguan

`02-dashuifa.zip`　·　1,062.7 MiB

先打开 Dashuifa-Qianlong/Dashuifa.blend。第 819 帧可观察喷泉。models 中有正殿、石龛、观水法、塔池与后院。models/casts 下有梅花公鹿、十只猎犬和两件卷尾铜兽。

Start at Dashuifa-Qianlong/Dashuifa.blend and try frame 819. Separate architectural studies are under models. The casts folder holds the stag, ten hounds and two curled-tail bronzes.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 21 | 大水法 · 逐鹿<br>The Great Fountain | `Dashuifa-Qianlong/Dashuifa.blend` | 4,892,067 | 17 | 228.3 |
| 22 | 远瀛观 · 高台与正殿<br>Yuanyingguan | `Dashuifa-Qianlong/models/01-Yuanyingguan.blend` | 646,969 | 9 | 43.9 |
| 23 | 石龛 · 蚌冠与七折跌水<br>Stone niche and cascades | `Dashuifa-Qianlong/models/02-Niche.blend` | 428,682 | 5 | 35.6 |
| 24 | 十犬逐鹿 · 十三尊合组<br>The chase, complete group | `Dashuifa-Qianlong/models/03-Hunt.blend` | 761,462 | 5 | 46.8 |
| 25 | 大水法 · 三池全套<br>Three fountain pools | `Dashuifa-Qianlong/models/04-Fountains.blend` | 2,149,947 | 12 | 137.4 |
| 26 | 御苑 · 甬路、山石和树木<br>Garden and paths | `Dashuifa-Qianlong/models/05-Garden.blend` | 1,844,819 | 17 | 125.8 |
| 27 | 观水法 · 石屏与御座<br>Guanshuifa and throne | `Dashuifa-Qianlong/models/06-Guanshuifa.blend` | 353,041 | 9 | 37.4 |
| 28 | 两塔 · 十三级石塔与莲花泉<br>Twin fountain towers | `Dashuifa-Qianlong/models/07-Towers.blend` | 510,330 | 4 | 64.4 |
| 29 | 北院 · 五库与七路<br>Northern court and stores | `Dashuifa-Qianlong/models/08-Stores.blend` | 101,669 | 11 | 35.6 |
| 30 | D01 · 梅花公鹿<br>Sika stag | `Dashuifa-Qianlong/models/casts/D01-梅花公鹿.blend` | 79,444 | 5 | 24.3 |
| 31 | D02 · 西北内猎犬<br>Inner NW hound | `Dashuifa-Qianlong/models/casts/D02-西北内猎犬.blend` | 55,342 | 5 | 23.5 |
| 32 | D03 · 西北外猎犬<br>Outer NW hound | `Dashuifa-Qianlong/models/casts/D03-西北外猎犬.blend` | 54,626 | 5 | 23.5 |
| 33 | D04 · 西中列猎犬<br>Middle west hound | `Dashuifa-Qianlong/models/casts/D04-西中列猎犬.blend` | 55,372 | 5 | 23.5 |
| 34 | D05 · 西南内猎犬<br>Inner SW hound | `Dashuifa-Qianlong/models/casts/D05-西南内猎犬.blend` | 54,312 | 5 | 23.5 |
| 35 | D06 · 西南外猎犬<br>Outer SW hound | `Dashuifa-Qianlong/models/casts/D06-西南外猎犬.blend` | 54,582 | 5 | 23.5 |
| 36 | D07 · 东北内猎犬<br>Inner NE hound | `Dashuifa-Qianlong/models/casts/D07-东北内猎犬.blend` | 55,344 | 5 | 23.5 |
| 37 | D08 · 东北外猎犬<br>Outer NE hound | `Dashuifa-Qianlong/models/casts/D08-东北外猎犬.blend` | 54,700 | 5 | 23.5 |
| 38 | D09 · 东中列猎犬<br>Middle east hound | `Dashuifa-Qianlong/models/casts/D09-东中列猎犬.blend` | 55,276 | 5 | 23.5 |
| 39 | D10 · 东南内猎犬<br>Inner SE hound | `Dashuifa-Qianlong/models/casts/D10-东南内猎犬.blend` | 54,216 | 5 | 23.5 |
| 40 | D11 · 东南外猎犬<br>Outer SE hound | `Dashuifa-Qianlong/models/casts/D11-东南外猎犬.blend` | 54,806 | 5 | 23.5 |
| 41 | D12 · 西端卷尾铜兽<br>Western curled-tail bronze | `Dashuifa-Qianlong/models/casts/D12-西端卷尾铜兽.blend` | 66,802 | 5 | 23.9 |
| 42 | D13 · 东端卷尾铜兽<br>Eastern curled-tail bronze | `Dashuifa-Qianlong/models/casts/D13-东端卷尾铜兽.blend` | 66,640 | 5 | 23.9 |

<a id="set-03"></a>

## 03　西洋楼两院联景 · The two courtyards

`03-xiyanglou.zip`　·　351.5 MiB

两份文件必须相邻。先用 Xiyanglou-Qianlong/Xiyanglou.blend 看两院，再打开 Seven-Views.blend。在相机视图中按方向键浏览 1321 至 1327 帧，依次对应铜版画第十至十六图。背景图只在查看机位时显示。

Keep both files together. Xiyanglou-Qianlong/Xiyanglou.blend contains both courtyards. Seven-Views.blend links it. Step through frames 1321–1327 in camera view to compare engravings 10–16. Reference overlays are viewport-only.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 43 | 西洋楼 · 两院联览<br>Linked courtyards | `Xiyanglou-Qianlong/Xiyanglou.blend` | 7,898,799 | 17 | 334.1 |
| 44 | 乾隆七图 · 对读<br>Seven engraving comparisons | `Xiyanglou-Qianlong/Seven-Views.blend` | 7,898,799 | 24 | 17.4 |

<a id="set-04"></a>

## 04　雨落海晏堂 · Rain at Haiyantang

`04-rain-studio.zip`　·　1,325.3 MiB

打开 Haiyantang-Rain60/Rain-F12.blend，在顶部场景选择器切换到“西楼十二辰 · 96 秒三维联剪”。1–5760 帧共 35 镜，60 fps。第 4921 帧可查看午正齐喷。编辑请进入对应的来源场景。若只需 50 秒基础场景，请打开 Rain60.blend。

Open Haiyantang-Rain60/Rain-F12.blend and choose the scene containing “96 秒三维联剪”. The 35 shots span frames 1–5760 at 60 fps. Try frame 4921 for the noon jets. Edit the source scenes to change camera or geometry. Rain60.blend is the 50-second base scene.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 45 | 雨落海晏堂 · 35 镜与四个场景<br>Rain, 35-shot edit and three source scenes | `Haiyantang-Rain60/Rain-F12.blend` | 19,005,596 | 34 | 746.8 |
| 47 | 雨落海晏堂 · 午正<br>Rain, 50-second base scene | `Haiyantang-Rain60/Rain60.blend` | 12,975,473 | 34 | 578.5 |

<a id="set-05"></a>

## 05　石作、铜铸与水法 · Rain detail studies

`05-rain-details.zip`　·　1,347.5 MiB

Outlets.blend 重点展示兽首口腔与射流。models 中是四份独立组件。long/Water-Study.blend 的三处水景可在场景菜单中切换。long/Carvings.blend 的四个特写分别始于 1、133、283、421 帧。三份 Fountain 文件保留不同迭代，便于比较。

Outlets.blend focuses on the mouths and jets. Four stand-alone components are under models. Switch between three scenes in long/Water-Study.blend. The four views in long/Carvings.blend start at frames 1, 133, 283 and 421. Compare the three Fountain iterations separately.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 46 | 海晏堂 · 口内起水<br>Mouth and jet studies | `Haiyantang-Rain60/Outlets.blend` | 2,697,366 | 10 | 170.7 |
| 48 | 西楼细部 · 石作与铜铸<br>Stone and bronze details | `Haiyantang-Rain60/long/Carvings.blend` | 2,440,154 | 12 | 111.0 |
| 49 | 石上悬泉 · 边缘研究<br>Fountain edge study | `Haiyantang-Rain60/long/Fountain-Edges.blend` | 1,903,011 | 10 | 80.1 |
| 50 | 石上悬泉 · 流态研究<br>Fountain flow study | `Haiyantang-Rain60/long/Fountain-Flow.blend` | 1,903,011 | 10 | 80.7 |
| 51 | 石上悬泉 · 基础版本<br>Fountain, base study | `Haiyantang-Rain60/long/Fountain.blend` | 1,903,011 | 10 | 79.6 |
| 52 | 三处水法 · 石蚌、抱梯与石狮<br>Three water features | `Haiyantang-Rain60/long/Water-Study.blend` | 2,757,407 | 20 | 144.8 |
| 53 | 海晏堂 · 水池、抱梯、石蚌与射流<br>Pool, terraces and jets | `Haiyantang-Rain60/models/Fountain.blend` | 2,851,864 | 23 | 202.3 |
| 54 | 海晏堂 · 园林与院墙<br>Garden and walls in rain | `Haiyantang-Rain60/models/Garden.blend` | 1,538,239 | 16 | 91.6 |
| 55 | 海晏堂 · 正楼与蓄水楼<br>Hall and reservoir in rain | `Haiyantang-Rain60/models/Hall.blend` | 4,158,066 | 19 | 178.7 |
| 56 | 十二生肖 · 铜首石身与须弥座<br>Zodiac figures in rain | `Haiyantang-Rain60/models/Zodiac.blend` | 4,209,098 | 11 | 208.1 |

<a id="set-06"></a>

## 06　辰龙成形 · Modeling the dragon

`06-dragon.zip`　·　47.3 MiB

打开 Haiyantang-Dragon/Dragon.blend，从第 1 帧逐步查看至 540 帧。第 476 帧可观察成形后的铜首。src/Dragon-Cycles.blend 是出图场景。两份以“辰龙”命名的工程使用不同倒影。动画是 9 秒的造型过程演示。

Open Haiyantang-Dragon/Dragon.blend and step through frames 1–540. Inspect the finished bronze at frame 476. src/Dragon-Cycles.blend is the render scene. The two additional eye studies use different reflections. The nine-second sequence visualizes the modeling process.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 57 | 辰龙 · 成形演示<br>Dragon modeling demonstration | `Haiyantang-Dragon/Dragon.blend` | 87,625 | 0 | 5.8 |
| 58 | 辰龙 · Cycles 出图<br>Dragon render scene | `Haiyantang-Dragon/src/Dragon-Cycles.blend` | 87,625 | 0 | 5.8 |
| 59 | 辰龙入画 · 龙睛映瓦<br>Eye study · roof reflection | `Haiyantang-Overture/edit/Blender/辰龙_龙睛映瓦.blend` | 87,625 | 1 | 9.6 |
| 60 | 辰龙入画 · 龙睛入园<br>Eye study · garden reflection | `Haiyantang-Overture-R2/edit/Blender/辰龙_龙睛入园.blend` | 87,625 | 1 | 26.1 |

<a id="set-07"></a>

## 07　早期习作 · Early studies

`07-early-studies.zip`　·　255.5 MiB

Haiyantang/Haiyantang.blend 是早期西面布局，Haiyantang-Rain/Rain.blend 为早期雨景。建议与第 01、04 组对看，了解造型和材质如何演变。

Haiyantang/Haiyantang.blend is an early west-front study. Haiyantang-Rain/Rain.blend explores rain. Compare them to sets 01 and 04 to trace the development of the materials and geometry.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 61 | 海晏堂 · 初版西面<br>Early west facade | `Haiyantang/Haiyantang.blend` | 584,935 | 0 | 18.8 |
| 62 | 雨时 · 初版场景<br>Early rain scene | `Haiyantang-Rain/Rain.blend` | 4,444,066 | 25 | 236.7 |

<a id="set-08"></a>

## 08　大水法与远瀛观 · 朝露 / Dashuifa at Dawn

[`08-dashuifa-dawn.zip`](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.1.0/08-dashuifa-dawn.zip)　·　1,130.9 MiB　·　[24 镜 / Shot gallery](dashuifa/README.md)

建议先打开 63 号摄影版。第 3758 帧可看开场全景，第 1973 帧可对比鹿角出水口。两份工程均可独立使用。

Open 63 at frame 3758 for the opening panorama. Compare frame 1973 in both scenes for the antler fittings. Both files are self-contained.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 63 | 大水法与远瀛观 · 朝露摄影版<br>Dashuifa at Dawn · Camera revision | `Dashuifa-Dawn/Dashuifa-Dawn-Camera.blend` | 11,214,587 | 45 | 566.2 |
| 64 | 大水法与远瀛观 · 朝露基础版<br>Dashuifa at Dawn · Base scene | `Dashuifa-Dawn/Dashuifa-Dawn.blend` | 11,214,587 | 45 | 564.7 |

<a id="set-09"></a>

## 09　线法山与湖东线法画 / Perspective Hill and the Painted Street

[`09-xianfashan.zip`](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.2.0/09-xianfashan.zip)　·　706.6 MiB　·　[22 镜 / Shot guide](xianfashan/README.md)　·　[独立重建包 / Offline kit](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.2.0/Xianfashan-Rebuild.zip)

65 号从山亭全景开始，第 3150 帧和第 3390 帧分别可看画街正面和木架背面。66 号沿用西门开场。两份工程均可独立打开。

Start with file 65. Compare frames 3150 and 3390 to see how the street fits together. File 66 approaches from the west gate. Both are independent.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 65 | 线法山与湖东线法画 · 影院版<br>Perspective Hill and the Painted Street · Cinema | `Xianfashan/Xianfashan-Cinema.blend` | 8,144,864 | 20 | 380.0 |
| 66 | 线法山与湖东线法画 · 基础版<br>Perspective Hill and the Painted Street · Base | `Xianfashan/Xianfashan.blend` | 6,850,960 | 20 | 326.6 |

<a id="set-10"></a>

## 10　养雀笼 · 晨光过廊 / The Aviary at Dawn

[`10-yangquelong.zip`](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.3.0/10-yangquelong.zip)　·　371.7 MiB　·　[22 镜导览 / Shot guide](yangquelong/README.md)　·　[离线重建包 / Offline kit](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.3.0/Yangquelong-Rebuild.zip)

67 号是 60 秒的竖幅动画工程。第 1034–1043 帧可逐帧看孔雀眨眼，第 2490 帧看侧影。68 号可用 11 和 12 号机位对照东西立面。两份工程各自独立，均含喷泉动画。

File 67 has a 60-second portrait sequence with two animated peafowl. File 68 has 12 study cameras including the west and east elevations. Both scenes include animated water.

| ID | 场景 / Subject | 文件 / Path | 面 / Faces | 贴图 / Images | MiB |
| ---: | --- | --- | ---: | ---: | ---: |
| 67 | 养雀笼 · 晨光过廊 · 动画版<br>The Aviary at Dawn · Cinema | `Yangquelong/Yangquelong-Cinema.blend` | 3,552,211 | 18 | 194.3 |
| 68 | 养雀笼 · 晨光过廊 · 基础版<br>The Aviary at Dawn · Base | `Yangquelong/Yangquelong.blend` | 3,509,497 | 18 | 177.4 |
