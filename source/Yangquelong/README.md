# 养雀笼 · 晨光过廊 ｜ The Aviary at Dawn

[项目主页](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource) · [两份 Blender 工程](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.3.0/10-yangquelong.zip) · [完整离线重建包](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.3.0/Yangquelong-Rebuild.zip)

从西园沿中轴穿过中式门廊，经过两侧孔雀栖息的雀室，再到东水院回望西式石龛。东西两面共用同一座建筑。场景以《西洋楼透视图铜版画》第六、七图为主要参照，色彩、尺度、植栽、鸟种和动作含艺术推拟。

| 编号 | 文件 | 用途 |
| --- | --- | --- |
| 67 | `Yangquelong/Yangquelong-Cinema.blend` | 60 秒竖屏动画，1080 × 1920、每秒 60 帧。22 个镜头、两只孔雀的骨骼表演、眼睑、细绒、树木微风和喷泉 |
| 68 | `Yangquelong/Yangquelong.blend` | 基础模型，12 个取景点和喷水动画。孔雀为静态姿势，方便重新绑定 |

只想改模型或看动作，可以解压 `10-yangquelong.zip`，用 Blender 打开相应工程。动画版第 1 帧俯望西园，第 1098 帧看冠羽与眼纹，第 1236 帧看拖尾，第 1557 帧看雌孔雀俯首，第 3600 帧在桥外回望东门。两份工程均可在关闭自动执行脚本的情况下打开。

## 从空场景重建

Git 仓库中的本目录提供建模与验证代码。请下载 `Yangquelong-Rebuild.zip` 并解压，在其中包含 `src`、`cinema`、`assets` 和本说明的 `Yangquelong-Rebuild` 目录中运行。包内附有 18 张纹理和环境图、13 个树石几何数组、两张对照铜版图和素材记录。构建用 Blender 自带的 Python 和 NumPy，运行时无需联网、渲染或安装插件。

以下命令适用于 PowerShell。若 Blender 未加入 PATH，将第一行改成 Blender 可执行文件的路径。建议用 Blender 5.3.1，按顺序运行，每个进程只用两个渲染线程。选择新的输出目录。基础版会同时写入同名的 JSON 构建记录。

```powershell
$blender = (Get-Command blender -ErrorAction Stop).Source
$out = Join-Path $PWD 'build/Yangquelong'
New-Item -Path $out -ItemType Directory -ErrorAction Stop | Out-Null
$base = Join-Path $out 'Yangquelong.blend'
$cinema = Join-Path $out 'Yangquelong-Cinema.blend'

& $blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 13 -P ./src/make.py -- $base
if ($LASTEXITCODE -ne 0) { throw '基础版重建失败' }

& $blender -b --factory-startup --disable-autoexec -t 2 $base --python-exit-code 13 -P ./cinema/direct.py -- $cinema
if ($LASTEXITCODE -ne 0) { throw '动画版重建失败' }
```

第二步会读入基础版并另存新文件。也可将 `$base` 指向下载并解压的未修改 68 号工程，再运行第二步。请只在 Blender 后台使用这些生成脚本。

## 复核两个输出

```powershell
foreach ($scene in $base, $cinema) {
    & $blender -b --factory-startup --disable-autoexec -t 2 $scene --python-exit-code 13 -P ./verify.py
    if ($LASTEXITCODE -ne 0) { throw "检查未通过 $scene" }
}
```

[验证记录](validation.json)列出重开后的场景统计。检查覆盖贴图打包、网格数量、分辨率、水流动画、镜头切换与孔雀骨骼。动画版为每个镜头抽查首、中、末三帧。此检查不会渲染图片。不同版本、打包路径、保存时间和发行版附加说明会影响工程摘要。规格检查对应原版内容，修改模型后可据实际情况调整。

## 从哪里修改

| 内容 | 入口 |
| --- | --- |
| 取景与布置 | `src/make.py`、`src/layout.py` |
| 西园五楼、东面水法、雀室 | `src/west.py`、`src/east.py`、`src/passage.py` |
| 庭院、石桥、植被与湖石 | `src/courts.py`、`src/planting.py`、`src/rocks.py` |
| 材质与天光 | `src/palette.py`、`src/dawn.py` |
| 孔雀体态、羽毛和面部细节 | `src/peafowl.py`、`cinema/plumage_detail.py` |
| 双鸟动作、眼睑与跟焦定位 | `cinema/bird_motion.py` |
| 22 个镜头、景深和运镜 | `cinema/cut.py`、`cinema/direct.py` |

离线包中的 `docs/references.md` 记载尺寸推定及局限，`docs/camera-book.json` 列出原版镜头的帧范围，`ATTRIBUTION.md` 标注图像来源。所有建模输入和生成脚本的校验值见包内 `SHA256SUMS.txt`。不含音乐、音效、成片或剪辑工程。原创代码按 MIT 许可分享，原创模型、动画和文档按 CC BY 4.0 分享，第三方素材保留原许可。

### English quick start

Download the ready-made models to explore the two scenes, or extract the offline kit to rebuild them. Run the PowerShell commands above from its root using Blender 5.3.1. Build the base scene first, then run the camera and rig pass with that saved scene as input. The verifier reopens both files without rendering. No network, external add-on or GPU is required for the build. Render devices may be changed in Blender before shooting. The reconstruction is an artistic interpretation based on plates 6 and 7. Audio and edited video are excluded. See `LICENSE`, `LICENSE-MODELS.md` and `ATTRIBUTION.md` in the kit for credits and license terms.
