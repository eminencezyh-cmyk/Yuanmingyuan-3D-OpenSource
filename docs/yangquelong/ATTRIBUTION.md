# 养雀笼 · 复原依据与素材鸣谢
## The Aviary · References and credits

[专题页](README.md)　·　[镜头与对焦参数](shots.json)　·　[18 张图像清单](textures.json)　·　[全项目鸣谢](../../ATTRIBUTION.md)

本文对应第 10 组的 67 号动画工程与 68 号基础工程。图册使用这两份场景的无字渲染。建筑、雕花、喷水塔、孔雀网格与动作由本系列制作。庭院复用本系列的树木、湖石和材质节点，按此处的庭院尺度重新布置。

This page covers the cinema and base scenes, catalogue items 67 and 68. The gallery shows clean renders from the two projects. The garden reuses project-authored trees, stone meshes and shaders.

## 两幅铜版图 · Plates VI and VII

清乾隆年间内府雕版[《西洋楼透视图铜版画》二十幅](https://commons.wikimedia.org/wiki/File:西洋楼透视图铜版画.20幅.清乾隆年间内府雕版.pdf)，曼彻斯特大学图书馆藏，书格整理，Zeroiszen 上传至 Wikimedia Commons。文件页标注 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。第六图《养雀笼西面》与第七图《养雀笼东面》供造型、透视与构图比对。页首两张宽幅图均来自三维模型，原版画可在上述图册中查阅。

The comparison views follow the west and east elevations in the Qianlong-period album of the Western Mansions. University of Manchester Library collection, digital edition via Shuge and Zeroiszen on Wikimedia Commons. The linked edition is marked CC0 1.0.

| 部位 | 使用的线索 | 本模型中的选择 |
| --- | --- | --- |
| 西侧五楼 | 第六图中的屋顶高低、柱廊和喷水塔，以及[人民网关于归还石构件的报道](https://art.people.com.cn/n/2013/0812/c206244-22527280.html) | 24 根廊柱按六列四进布置，中央屋脊装饰约高 12 米。 |
| 穿堂与雀室 | 两图门洞的相对位置，[北京旅游网的景点介绍](https://www.visitbeijing.com.cn/article/47Qq47WMPiT)与[香港历史博物馆图录](https://hk.history.museum/documents/Collections-and-Services/Museum-Collection/经历的风雨.pdf#page=5)中有关穿堂、铜网和石龛的记述 | 穿堂净宽约 2.9 米，拱顶约高 6 米。按中轴贯通两面，雀室分列南北。 |
| 东门与叠泉 | 第七图中弧形檐口、对称石龛、中央铁花门与桥的位置 | 门墙约宽 20.7 米，顶饰约高 13.7 米。门扇向外打开约 76°，水从上盏落到下盏。 |

这些尺寸用于推敲视点和通行关系。版画无法确定建筑的全部进深、背檐、材料颜色和园墙外植被。上述数字是模型取值，不能用作历史测绘数据。

The dimensions above describe the model. Depth, rear construction, finishes, garden layout and water heights remain estimates.

## 蓝孔雀 · Indian peafowl

形体与羽色参考[雄鸟照片](https://commons.wikimedia.org/wiki/File:Peacock_on_tree_%2852077240794%29.jpg)、[雌鸟照片](https://commons.wikimedia.org/wiki/File:Indian_Peafowl_or_Peahen.jpg)与[密歇根大学 Animal Diversity Web 的物种资料](https://animaldiversity.org/accounts/Pavo_cristatus/)。照片仅用于观察，不随包分发。冠羽、羽轴、面部短羽和尾屏眼斑由三维几何与材质生成。鸟种、数量、南北分室及其行为均属场景演绎。

The linked photographs and species account informed the birds’ anatomy and plumage. No photographic reference is embedded in the models. Species, placement and behaviour are artistic choices.

## 纹理与天光 · Textures and lighting

下表列出 [Poly Haven](https://polyhaven.com/license) 的八组素材，合计 15 个图像文件，沿用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。场景选用部分色彩、位移与粗糙度图，以及一张天空环境图。部分图像经过缩放或格式转换。

| 素材 / Asset | 作者 / Credit | 文件 / Maps |
| --- | --- | --- |
| [Bark Willow 02](https://polyhaven.com/a/bark_willow_02) | Charlotte Baglioni | 色彩、位移 |
| [Forest Ground 04](https://polyhaven.com/a/forest_ground_04) | Rob Tuytel、Rico Cilliers | 色彩、位移 |
| [Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) | Greg Zaal、Jarod Guest | 4K HDR 天空 |
| [Marble Rock 01](https://polyhaven.com/a/marble_rock_01) | Amal Kumar | 色彩、位移 |
| [Rock Pitted Mossy](https://polyhaven.com/a/rock_pitted_mossy) | Dimitrios Savva、Rico Cilliers | 色彩、位移 |
| [White Plaster Rough 01](https://polyhaven.com/a/white_plaster_rough_01) | Rob Tuytel | 色彩、位移 |
| [Wood Table](https://polyhaven.com/a/wood_table) | Dimitrios Savva | 色彩、粗糙度 |
| [Worn Rock Natural 01](https://polyhaven.com/a/worn_rock_natural_01) | Rob Tuytel、Dimitrios Savva | 色彩、位移 |

These 15 Poly Haven images retain their upstream CC0 1.0 terms. The [image manifest](textures.json) records the file names, author credits, source links, dimensions, color spaces, byte sizes and SHA-256 digests of all 18 image assets used by the scene.

## 表面细节与检查工具 · Surface detail

材质制作使用了是栗子老师呀（Dalizi2026）发布的 [lizi-pbr-skill](https://github.com/Dalizi2026/lizi-pbr-skill) 做节点检查，并选用三张细节图。依据工具的[上游素材说明](https://github.com/Dalizi2026/lizi-pbr-skill/blob/ffe593bf3cd32ac20569e8ffe23ffcb7dd80b94c/LICENSE)，这些贴图保留 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 标注。

| 图像 | 用途 |
| --- | --- |
| `edge_wear_grunge.png` | 边缘磨损遮罩。图样说明中另列出 Poly Haven 的 [Peeling Painted Wall](https://polyhaven.com/a/peeling_painted_wall) 剥落纹理来源。 |
| `impact_chips_dents.png` | 局部磕碰、凹痕和缺口的高度变化。 |
| `micro_scratches.png` | 表面的细小弧形划痕。 |

以下是原工具要求保留的署名，范围为上述图样及材质检查辅助。模型包与重建包均不附带该工具的代码、提示词、预设或文档。打开工程无需安装该工具。

> 由「栗子老师的材质 Skill」生成 · 完全免费开源（https://github.com/Dalizi2026/lizi-pbr-skill | 抖音：是栗子老师呀），严禁倒卖。

The tool credit above applies to the material review and the listed detail maps. The three maps retain the upstream CC0 terms described by the author. The tool, prompts, presets and documentation are separate from this release.

## 项目署名 · Project credit

原创模型、动作、渲染图与说明文档 © 2026 [eminencezyh-cmyk](https://github.com/eminencezyh-cmyk) · [圆明园西洋楼三维复原](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource) · [CC BY 4.0](../../LICENSE-MODELS.md)。发布衍生作品时请注明修改。原创源码见 [MIT 许可](../../LICENSE)，第三方素材沿用各自许可。
