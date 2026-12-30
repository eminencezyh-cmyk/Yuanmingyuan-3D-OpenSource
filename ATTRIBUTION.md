# 素材来源与署名 · Asset credits

[圆明园西洋楼三维复原 / Yuanmingyuan · The Western Mansions](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource) · eminencezyh-cmyk

本表覆盖整套工程。不同工程只使用其中一部分素材。工程内的模型、编排与渲染图适用 LICENSE-MODELS.md。第三方素材保留原有许可。
This project-wide register covers all packages. Individual files use subsets of these sources. Upstream assets keep their original terms.

## 环境光、石材、树皮与岩石 · Environments, materials and rocks

下列 HDRI、纹理及苔石模型来自 [Poly Haven](https://polyhaven.com/license)，按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 提供。部分纹理经过缩放或通道转换。苔石在场景中作了取舍、缩放和重排。

| Poly Haven asset | Creator |
| --- | --- |
| [bark willow 02](https://polyhaven.com/a/bark_willow_02) | Charlotte Baglioni |
| [forest ground 04](https://polyhaven.com/a/forest_ground_04) | Rob Tuytel, Rico Cilliers |
| [kloofendal 48d partly cloudy puresky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) | Greg Zaal, Jarod Guest |
| [kloofendal overcast puresky](https://polyhaven.com/a/kloofendal_overcast_puresky) | Greg Zaal |
| [lichen rock](https://polyhaven.com/a/lichen_rock) | Rico Cilliers |
| [marble rock 01](https://polyhaven.com/a/marble_rock_01) | Amal Kumar |
| [marble rock 02](https://polyhaven.com/a/marble_rock_02) | Amal Kumar |
| [rock moss set 01](https://polyhaven.com/a/rock_moss_set_01) | Kless Gyzen |
| [rock moss set 02](https://polyhaven.com/a/rock_moss_set_02) | Kless Gyzen |
| [rock pitted mossy](https://polyhaven.com/a/rock_pitted_mossy) | Dimitrios Savva, Rico Cilliers |
| [rock surface](https://polyhaven.com/a/rock_surface) | Amal Kumar |
| [white plaster rough 01](https://polyhaven.com/a/white_plaster_rough_01) | Rob Tuytel |
| [wood table](https://polyhaven.com/a/wood_table) | Dimitrios Savva |
| [worn mossy plasterwall](https://polyhaven.com/a/worn_mossy_plasterwall) | Amal Kumar |
| [worn rock natural 01](https://polyhaven.com/a/worn_rock_natural_01) | Rob Tuytel, Dimitrios Savva |
| [crepe satin](https://polyhaven.com/a/crepe_satin) | colormass, Rico Cilliers |
| [rosewood veneer 02](https://polyhaven.com/a/rosewood_veneer_02) | Jenelle van Heerden |
| [sandy gravel 02](https://polyhaven.com/a/sandy_gravel_02) | Dario Barresi |
| [velour velvet](https://polyhaven.com/a/velour_velvet) | colormass, Rico Cilliers |

[Leaf Set 028](https://ambientcg.com/view?id=LeafSet028) by ambientCG · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) · [Source terms](https://docs.ambientcg.com/license/). 雨景落叶使用了色彩、法线与粗糙度数据。

## 朝露 · 表面细节与材质检查 / Surface detail and material review

第 08 组制作时使用了是栗子老师呀（Dalizi2026）发布的 [lizi-pbr-skill](https://github.com/Dalizi2026/lizi-pbr-skill/tree/ffe593bf3cd32ac20569e8ffe23ffcb7dd80b94c) 检查材质。按该版本的[素材许可说明](https://github.com/Dalizi2026/lizi-pbr-skill/blob/ffe593bf3cd32ac20569e8ffe23ffcb7dd80b94c/LICENSE)，以下七张表面细节图沿用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。不分发工具代码、提示词、预设和文档。打开模型不需要安装此工具。

The following detail maps keep their upstream CC0 terms as documented by the tool author. The tool, its prompts, presets and documentation are separate from this distribution.

- `dust_speckle.png`, `fingerprints_smudges.png`, `micro_scratches.png`, `oil_grime_streaks.png`
- `pitting_micro_dents.png`, `surface_roughness_var.png`, `wood_grain_pores.png`

## 远景地形 · Distant terrain

Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. Global ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration. Mapzen terrain tiles via AWS Open Data.

[Mapzen terrain attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) · [Terrain tiles](https://registry.opendata.aws/terrain-tiles/)

地形用于拟合远处的山脊轮廓，不能用来测量清代园址高程。Terrain data informs the distant skyline only.

## 铜版画 · Engravings

[《西洋楼透视图铜版画》二十幅](https://commons.wikimedia.org/wiki/File:西洋楼透视图铜版画.20幅.清乾隆年间内府雕版.pdf)，清乾隆年间内府雕版。英国曼彻斯特大学图书馆藏，书格整理，Zeroiszen 上传至 Wikimedia Commons。第 10 至 16 图经切页、裁切和缩放，作为第 03 组的机位对照底图。文件页标注 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。

Plates 10–16 from the Qianlong-period album of the Western Mansions, University of Manchester Library, digitized edition via Shuge and Zeroiszen on Wikimedia Commons. Cropped and scaled copies are packed into the comparison cameras. The models are an independent interpretation.

- Wikimedia file description revision 1179529697
- Source PDF SHA-256 · 58421c72e058c8774aecfbc7c25a40e08fad1fbbc6cca914d8380fd07c3c04ec

## 线法山与湖东线法画 · Perspective Hill and the Painted Street

- 第 09 组使用上列同套铜版图的第 17–20 图。四张对照图只挂在摄影机背景中，默认关闭。开源重建包中列出图源和各页校验值。
- 街尽头的远山画布 `Fanghe-Hills.png` 由本项目使用 ImageGen 新绘，作为当代布景使用。画中景物与颜色属创作，不能作为清代原画的证据。其余景墙、楼面、瓦顶、门窗及背架使用三维几何。原作者在享有权利的范围内按本项目模型许可分享这张布景图。
- 西侧远景沿用本仓库第 08 组的建筑轮廓和山脊数据，改动了网格、坐标、材质与远雾。重建包的 `docs/sources.md`、`docs/Beijing-Relief.json` 与 `docs/Dawn-West.json` 记录来源及改动。上游地形和 Poly Haven 素材保留原许可。

Group 09 includes plates 17–20 of the album credited above for camera comparison. The valley at the end of the street is a new ImageGen scenic painting. It is shared under the project model license to the extent that the author holds rights. No historical accuracy is claimed for the painting or its colors. The distant skyline reuses simplified architecture and terrain from group 08 with local transforms, materials and haze. Original third-party terms apply.

## 养雀笼 · 晨光过廊 / The Aviary at Dawn

第 10 组以西洋楼铜版图第六、七图为参照。离线重建包保留两张对照图。工程内嵌 Poly Haven 的 15 个纹理及环境图文件，另有三张来自栗子老师材质工具的 CC0 图样 `edge_wear_grunge.png`、`micro_scratches.png`、`impact_chips_dents.png`。逐项作者、来源、上游署名与校验值见[专题鸣谢](docs/yangquelong/ATTRIBUTION.md)及[18 份图像清单](docs/yangquelong/textures.json)。

Group 10 uses plates VI and VII for comparison. See [source credits](docs/yangquelong/ATTRIBUTION.md) for the 15 Poly Haven files and three CC0 surface maps, with individual hashes in the [manifest](docs/yangquelong/textures.json). The reference photographs of birds are linked only.

## 范围 · Scope

仓库中的链接用于查证资料。未随包分发外部参考视频、配乐、商业曲库或其他受限资料。模型中的雨景、动态水流和摄影机是可编辑的视觉设计。
Links are provided as references. No music, external videos or sound recordings are part of the model release.
