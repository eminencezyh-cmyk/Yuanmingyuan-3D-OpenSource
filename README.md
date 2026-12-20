# 圆明园西洋楼 · 三维复原

[下载模型](#downloads)　·　[62 份工程目录](docs/CATALOG.md)　·　[重建源码](source/README.md)　·　[English](README.en.md)

![从西面望向海晏堂，十二生肖水钟环绕石蚌](images/haiyantang.jpg)

沿着海晏堂的弧形水池，可以看清十二尊生肖坐像的姿态。走上两侧石阶，经过正楼和蓄水楼，再往东便是大水法与远瀛观。这里收录了两院的总场景，也把屋顶、喷泉、铜兽和石雕拆成了可单独编辑的 Blender 工程。

<a id="downloads"></a>

## 选择下载

**62 份工程，7 个独立模型包，共 5.16 GiB。** 用 Blender 5.3.1 打开。贴图已打包，查看和编辑模型无需安装插件。

| 分包目录 | 工程数 | 主要内容 | 下载 ZIP |
| --- | ---: | --- | ---: |
| [01 海晏堂与十二生肖水钟](docs/CATALOG.md#set-01) | 20 | 正楼、蓄水楼、十二尊独立生肖坐像、喷泉和水钟演示 | [894 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/01-haiyantang.zip) |
| [02 大水法与远瀛观](docs/CATALOG.md#set-02) | 22 | 高台与正殿、石龛、观水法、双塔、逐鹿群塑 | [1,063 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/02-dashuifa.zip) |
| [03 西洋楼两院联景](docs/CATALOG.md#set-03) | 2 | 跨院漫游与七张清代铜版画机位对照 | [352 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/03-xiyanglou.zip) |
| [04 雨落海晏堂](docs/CATALOG.md#set-04) | 2 | 50 秒基础场景与 96 秒、35 镜三维联剪 | [1,325 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/04-rain-studio.zip) |
| [05 石作、铜铸与水法](docs/CATALOG.md#set-05) | 10 | 石刻、铜首、兽口射流、双鱼石蚌与阶水 | [1,347 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/05-rain-details.zip) |
| [06 辰龙成形](docs/CATALOG.md#set-06) | 4 | 9 秒建模演示、材质与两种眼部倒影 | [47.3 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/06-dragon.zip) |
| [07 早期习作](docs/CATALOG.md#set-07) | 2 | 初版西立面与早期雨景 | [256 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/07-early-studies.zip) |

[全部发行文件](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/tag/v1.0.0)　·　[文件校验值](docs/SHA256SUMS.txt)　·　[机器可读目录](docs/catalog.json)

**第一次打开**　建议先取第 01 组，打开 `Haiyantang-Qianlong/Haiyantang.blend`，定位到第 1321 帧看十二水柱齐喷。想单看兽首，请进入 `models/zodiac`。只看辰龙建模过程，下载第 06 组即可。

**只想取一件**　[查看单件下载方法](tools/README.md)。例如从[主分支](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/archive/refs/heads/main.zip)解压目录运行 `python tools/get_one.py 12`，可以只下载 19.6 MiB 的龙首坐像。GitHub 的 Code 按钮提供源码和文档。

[逐件看图](docs/GALLERY.md)　·　[复原依据与取舍](docs/HISTORY.md)　·　[下载与验证记录](docs/VALIDATION.md)　·　[下载与校验工具](tools/README.md)　·　[下载离线图册](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/Yuanmingyuan-Atlas.html)

## 十二生肖水钟

![十二生肖独立模型与各自对应的时辰](images/zodiac.jpg)

第 01 组的 `study/Water-Clock.blend` 把十二时辰压缩到 42 秒。子鼠到亥猪依次出水，午时另有齐喷段落。上图按时辰排列，庭院里则沿水池两侧分列。

## 大水法与远瀛观

| 正对远瀛观的逐鹿池 | 海晏堂与大水法的空间关系 |
| --- | --- |
| ![大水法、逐鹿铜像及正殿](images/dashuifa.jpg) | ![西洋楼联景鸟瞰](images/xiyanglou.jpg) |

第 03 组的 `Seven-Views.blend` 可在第 1321–1327 帧逐张比对清代铜版画。它引用同一文件夹的 `Xiyanglou.blend`，请将两份工程放在一起。

## 雨落海晏堂

![雨幕西楼、门环、辰龙、双鱼悬泉与全院](images/rain.jpg)

打开第 04 组的 `Rain-F12.blend`，在顶部场景菜单选择「西楼十二辰 · 96 秒三维联剪」。35 个镜头由可编辑的三维场景组成。第 05 组保留水口、阶水与石雕等局部研究。模型包不含配乐、音效和剪辑成片。

[雨景重建步骤](source/Haiyantang-Rain60/README.md)　·　[35 镜机位与帧号](docs/SHOTS.md)

## 复原边界与使用许可

这是依据清代图像、遗址资料和形制分析所做的艺术复原。局部尺寸、色彩、未存器物、植物和水流均含推拟。欢迎在 [Issues](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/issues) 附上图号、对象名或帧号和资料出处。

- 原创模型、渲染图、动画及文档按 [CC BY 4.0](LICENSE-MODELS.md) 开放，可修改与商用，公开使用请署名并说明改动。
- 原创代码采用 [MIT](LICENSE)。外部纹理、环境光、岩石和图版见 [素材来源](ATTRIBUTION.md)。

> 署名参考　《圆明园西洋楼三维复原》· [eminencezyh-cmyk](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)　如有修改，请补充说明。
