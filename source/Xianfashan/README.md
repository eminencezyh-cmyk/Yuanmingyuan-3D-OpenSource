# 画中游 · 线法山与湖东线法画

[项目 / Project](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource) · [开箱即用的模型 / Ready-made scenes](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.2.0/09-xianfashan.zip) · [完整重建包 / Offline build kit](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.2.0/Xianfashan-Rebuild.zip)

## 先准备重建包

若想从空场景搭建，请解压 **Xianfashan-Rebuild.zip**，在含本说明、`assets`、`docs`、`references`、`src` 和 `cinema-release` 的目录下运行。Git 仓库保留两套代码，构建用的地形、树木、石材、绘景、四张对照图等另放在上方完整重建包中。运行时无需联网。只想改机位可直接打开 65 号工程。用 66 号工程可跳到第二步。

The offline kit contains the same scripts as the repository plus geometry arrays, textures, reference plates and project notes. Run the commands from the extracted kit in a fresh output directory. Blender 5.3.1 includes the Python modules used by the build. Use the ready-made scenes if you just want to explore or render.

## 1　从空场景生成基础版 / Build the base scene

以下示例在 PowerShell 中运行。让 `$blender` 指向自己的 Blender 可执行文件。用 CPU 即可建模。构建会占用数 GB 内存，建议一次只执行一条 Blender 命令。每条命令成功后继续。再次运行请换用空目录。

```powershell
$blender = (Get-Command blender).Source
$out = Join-Path $PWD 'my-film'
New-Item -ItemType Directory -Path $out -ErrorAction Stop | Out-Null
& $blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 13 -P .\src\atelier.py -- --part all --lod final --device CPU --to "$out\Base.blend" --record "$out\build.json"
```

## 2　增加近景构件和调度摄影机 / Refine and recut

`Detail.blend` 与同名的 `Detail.json` 必须放在一起。第一步可用第 66 号替代，令 `$base` 指向已解压的 `Xianfashan.blend`。请保留空的输出目录。第三条命令会重新打开文件，向构建记录写入检查结果。

```powershell
$base = "$out\Base.blend"
& $blender -b --factory-startup --disable-autoexec -t 4 $base --python-exit-code 13 -P .\cinema-release\refine.py -- "$out\Detail.blend" arc complete
& $blender -b --factory-startup --disable-autoexec -t 4 "$out\Detail.blend" --python-exit-code 13 -P .\cinema-release\conform.py -- "$out\Cinema.blend"
& $blender -b --factory-startup --disable-autoexec -t 4 "$out\Cinema.blend" --python-exit-code 13 -P .\cinema-release\conform.py -- "$out\Cinema.json" --verify
```

The last two commands read the intermediate file and its companion JSON, move the hill panorama to frame 1 and verify the saved camera tracks. Generated files are working copies. Blender version, device, packing paths, metadata and the additional public-release credits can change the file hashes.

## 3　找出街景的接缝 / Find the illusion

选择影院版第 3150 帧，顺着路面往远处看，再到第 3308 帧查看侧后方。第 3390 帧更容易看见屋后木撑。可在时间线上按 F12 渲染单帧，或用小键盘 0 离开摄影机自由转动。

| 想调整的内容 / Subject | 从这里开始 / File |
| --- | --- |
| 中轴和尺寸 / Layout | `src/layout.py` · `docs/measurements.csv` |
| 山、路和树 / Terrain and trees | `src/mound.py` · `src/planting.py` |
| 门楼、亭子和脊饰 / Gates and pavilion | `src/west.py` · `src/east.py` · `src/pavilion.py` · `src/acroteria.py` |
| 街景透视 / Stage perspective | `src/theatre.py` · `docs/backdrop.md` |
| 湖水、落叶 / River and leaves | `src/river.py` · `src/drift.py` |
| 近景与画背 / Close views and bracing | `cinema-release/ornament.py` · `cinema-release/finish.py` |
| 镜头与时间 / Camera timing | `cinema-release/vision.py` · `cinema-release/conform.py` · `docs/cinema-shots.json` |

研究依据与局限见重建包 `docs/research.md`、`docs/workshop.md` 和 `docs/sources.md`。远山为 ImageGen 新绘画布。建筑细部、颜色、植栽与画背构造含艺术推拟。辅助研究脚本可能需要自备的原始参考资料。以上建模流程只用包内输入。

Original code is MIT licensed. Original scenes, stills and documentation are CC BY 4.0. See `LICENSE`, `LICENSE-MODELS.md` and `ATTRIBUTION.md` in the kit for credits and upstream terms. The valley artwork is a contemporary ImageGen interpretation. No music, footage or editing project is included.
