# 从源码重建 · Build from source

[主页](../README.md) · [模型目录](../docs/CATALOG.md) · [下载页](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases)

只想查看或编辑模型，可直接下载对应的编号 ZIP。这里保留用于构造建筑、雕塑、水景、庭院和动画的 Blender Python 源码。除第 09、10 组另有说明外，命令从本仓库根目录运行。请使用干净的工作目录，重建会写入对应的同名工程。

To open an existing model, use its numbered ZIP. These scripts construct selected scenes from their geometry definitions. Run from a fresh checkout except for sets 09 and 10, which use separate build kits. Rebuilding writes the listed files and may replace a previous local build.

**测试环境 / Tested environment**　Blender 5.3.1 · Python and NumPy as bundled with Blender. Command examples use `blender` on PATH.

## 1　辰龙 · Dragon

这一步只需仓库源码。造型分组、曲面、细部和铜材质分别在 [build_dragon.py](Haiyantang-Dragon/src/build_dragon.py)、[dragon_forms.py](Haiyantang-Dragon/src/dragon_forms.py) 和 [dragon_light.py](Haiyantang-Dragon/src/dragon_light.py) 中。输出到 `build/dragon/Dragon.blend`。

The nine-second animation needs no separate inputs. The script creates an editable scene and camera and construction reports.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/Haiyantang-Dragon/src/build_dragon.py -- --dest build/dragon
```

## 2　海晏堂与大水法 · The two daylight scenes

从 [Releases](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases) 取 `source-inputs.zip`，在仓库根目录解压，让其中的 `source` 和已有目录合并。包含 44 个输入文件，逐项校验值见 [input-files.json](input-files.json)。其中有材质、环境光、地形和七幅铜版画对照图。授权和出处见 [ATTRIBUTION.md](../ATTRIBUTION.md)。

Extract `source-inputs.zip` at the root, merging the source folders. Verify that `source/Haiyantang-Qianlong/assets` now contains the HDR environment. The following commands are independent. Each produces the named master blend in its own project folder.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/Haiyantang-Qianlong/src/build.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/Dashuifa-Qianlong/src/build.py
```

| 入口 / Entry point | 可编辑内容 / What it builds |
| --- | --- |
| [architecture.py](Haiyantang-Qianlong/src/architecture.py) · [reservoir.py](Haiyantang-Qianlong/src/reservoir.py) | 海晏堂、蓄水楼与连廊 · Hall and reservoir |
| [sculpt_heads.py](Haiyantang-Qianlong/src/sculpt_heads.py) · [sculpt_robes.py](Haiyantang-Qianlong/src/sculpt_robes.py) | 生肖兽首与衣纹 · Zodiac heads and robes |
| [hydraulic.py](Haiyantang-Qianlong/src/hydraulic.py) | 水力钟控制与水束 · Water clock and animated jets |
| [yuanying.py](Dashuifa-Qianlong/src/yuanying.py) · [yy_roof.py](Dashuifa-Qianlong/src/yy_roof.py) | 远瀛观与屋顶 · Yuanyingguan |
| [hunt.py](Dashuifa-Qianlong/src/hunt.py) · [flow.py](Dashuifa-Qianlong/src/flow.py) | 逐鹿群塑与水景 · The chase and fountain system |

## 3　联览与七图 · Assembling the site

按顺序完成上面的两个日景，再运行下面两行。第一行生成 `Xiyanglou.blend`，第二行生成与其相邻的 `Seven-Views.blend`。后者会读取前者和配准数据。请保持两份工程相邻。

Build both daylight scenes first. Then run these commands in order. The second scene links the first by a relative path. It uses the SHA-256 of the locally rebuilt master to check consistency before fitting the seven historical views.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/Xiyanglou-Qianlong/src/join.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/Xiyanglou-Qianlong/src/seven.py
```

## 4　早期西面 · Early facade

早期体块研究不需要单独下载素材。No additional inputs are required.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/Haiyantang/haiyantang.py -- save
```

## 复现范围 · Scope

独立拆件、雨景的不同迭代与摄影机调整以发行包中的原生可编辑工程为准。上述命令覆盖主日景、联景、七图、早期西面与辰龙演示。重新保存产生的内部标识和文件摘要会变化。包内校验值仅用于验证下载文件。

The numbered archives are the editable source of record for the component studies, rain variants and shot adjustments. The commands above reconstruct six starting scenes. Blender may generate different internal identifiers and file hashes on each build. Use release checksums only for unmodified downloads.

原创代码见 [MIT](../LICENSE)，模型、图片和文档见 [CC BY 4.0](../LICENSE-MODELS.md)。Original code is MIT licensed. Original models, images and documentation use CC BY 4.0.

## 5　雨景 · Rain

[从早期雨景重建 50 秒主场景](Haiyantang-Rain60/README.md) · Rebuild the Rain60 master and inspect its 18 refinement passes. Use the **current main branch** for this additional workflow.

## 6　大水法与远瀛观 · 朝露 / Dashuifa at Dawn

[重建摄影修订](Dashuifa-Dawn/README.md)　·　[24 镜对照](../docs/dashuifa/README.md)

第 08 组以 64 号完整基础版为输入，重建 63 号摄影版的鹿角铜套形态键和莲心镜头的近裁剪动画。场景本身保存在原生 Blender 文件中。第 02 组的日景生成脚本对应早期版本。

Use base scene 64 to reproduce the fitted bronze ferrules and near-plane animation in scene 63. The earlier daylight scripts in section 2 describe a separate version.

## 线法山与湖东线法画 · Perspective Hill and the Painted Street

第 09 组有独立的[离线重建包](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.2.0/Xianfashan-Rebuild.zip)。解压后可从空场景建立 66 号基础版，再添加构件、重新安排开场，得到 65 号影院版。也可以直接以 66 号工程开始第二步。仓库保留[建模代码与命令](Xianfashan/README.md)，素材与文献笔记随重建包分发。

Unpack the separate kit and follow the [build instructions](Xianfashan/README.md). It includes all inputs for a fresh build. The ready-made base scene, file 66, can also serve as the input for step 2.

## 养雀笼 · 晨光过廊 / The Aviary at Dawn

解压第 10 组的[离线重建包](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.3.0/Yangquelong-Rebuild.zip)，按[建模与动画步骤](Yangquelong/README.md)生成 68 号基础版，再添加两只孔雀的骨架、眼睑和 22 镜相机，得到 67 号动画版。也可直接以发布的 68 号工程为起点。

The [build guide](Yangquelong/README.md) covers both stages. The separate kit supplies the scene inputs, code and verification tools for an offline build.
