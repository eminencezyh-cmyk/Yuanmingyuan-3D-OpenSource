# 发布验证 · Release checks

[项目首页](../README.md) · [发行页](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases) · [图册](GALLERY.md) · [复查命令](../tools/README.md)

## v1.3.0　养雀笼 · 晨光过廊 / The Aviary at Dawn

2026 年 12 月 30 日，在 Blender 5.3.1 后台以出厂设置、禁用脚本自动运行的方式检查第 10 组。前九组的模型条目、文件地址和校验值保持不变。

- 解压两个 ZIP，核对模型包内 5 份文件和重建包内 60 份文件的 SHA-256。整组解压与按索引单独提取的 67、68 号文件完全一致。两个工程均能独立打开，各含 18 张内嵌图像，无缺失依赖、外链工程、视频或声音。
- 发布副本与各自制作原件逐网格比对了顶点、面角索引、面起始位置和材质索引，并核对贴图、首帧网格对象变换及材质槽。动画版检查了 22 镜的首、中、尾共 66 个相机时刻，另在 9 个时刻比对骨骼姿态和形态键取值，结果一致。时间线连续覆盖 1–3600 帧。
- 单独解压离线重建包，从空场景生成 68 号基础版，再构建 67 号动画版。重新打开两份生成文件，核对物件、几何、相机、贴图和喷水动画，并检查两只孔雀各 12 根骨骼的动画。详见[重建记录](../source/Yangquelong/validation.json)。
- 在 Edge 离线检查 1420、390 和 320 像素三种宽度下的中英文筛选、键盘操作、68 张图片和下载地址。图册可由仓库工具逐字节重建。

The two scenes open independently in Blender 5.3.1. The grouped and individual extraction paths return identical files. The camera checks cover 66 samples in 22 shots. Nine frames were sampled separately for bone poses and shape keys. The [offline rebuild](../source/Yangquelong/README.md) was tested in a clean directory.

### 第 10 组公开下载复查 · Public download check

通过 [v1.3.0 发行页](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/tag/v1.3.0)以未登录方式下载全部 6 个附件。模型包共 389,723,942 字节，分 24 段下载。重建包共 88,286,550 字节，分 6 段下载。两份 ZIP 的 SHA-256 与[公开清单](SHA256SUMS.txt)一致，包内 5 份及 60 份文件均通过逐项校验。另检查了 67、68 号工程起始位置的独立下载请求。

用仓库下载工具解压公开模型包，两份工程均通过 Blender 5.3.1 复查。另下载[发行提交](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/commit/531bfec6b62dfba4cfad72c0f1207e5d44040b97)的源码归档，核对本次变更的 70 个文件。重建包中的 18 份 Python 文件和该提交中的代码逐字节一致。

All six assets were downloaded without signing in. The range requests covered both ZIPs in full. Every entry in both checksum manifests passed. Both public scenes reopened in Blender 5.3.1, and the 18 Python files in the build kit match the release commit.

## v1.2.0　画中游 · Perspective Hill and the Painted Street

2026 年 12 月 28 日，使用 Blender 5.3.1 后台模式、默认配置和禁用自动脚本的环境检查第 09 组。前八组的文件、地址和校验值保留原样。

- 用仓库工具检验并解压第 09 组，再从本地 ZIP 单独提取 65、66 号文件，SHA-256 分别与[目录](catalog.json)一致。两份场景均可独立打开。每份有 20 张内嵌图像和 22 台摄影机，无缺失数据、外部链接库、音频或视频。
- 解压离线重建包，从空文件生成基础版，再生成影院版。对照制作原件、压缩包里的公开版和重建结果，逐网格核对顶点坐标、面起始位置、面角顶点索引、材质索引和 UV，另核对贴图内容、第一帧的网格对象变换及材质槽。这些检查全部通过。压缩文件自身因路径、设备设置和署名信息等存在差异。
- 影院版有 5304 个对象、337 份网格和 78 份材质。基础版有 5255 个对象、297 份网格和 74 份材质。两份工程包含大量相同几何，不能把两版的数量相加当作单一场景统计。
- 两版均按每镜首、中、末各取一帧，分别比对 66 组机位矩阵、焦距与焦点距离。验证[22 镜表](xianfashan/README.md)在两份工程中均完整覆盖第 1–3600 帧。重建的影院版同时检查 3578 对镜头内相邻帧。
- 在公开版抽查 11 张 Cycles 渲染图。影院版取第 1、578、1433、2190、2813、3150、3308、3390、3495 帧，基础版取第 930、3150 帧。另从解压的工程重新渲染[图册预览](GALLERY.md#group-09)，尺寸 960 × 540，每像素 16 采样。
- 对离线图册测试 1420、390、320 像素宽度，检查 66 份工程的筛选、搜索和下载链接。测试在离线环境完成。

Both scenes were rebuilt from the offline kit, opened without script auto-execution and compared with their production files. Stored mesh data, packed images and sampled camera transforms matched. These checks concern the digital scene and do not establish historical accuracy.

### 第 09 组公开下载复查 · Public download check

从 [v1.2.0 公开发行页](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/tag/v1.2.0)以未登录方式下载并校验全部 6 个附件。模型包共 740,959,540 字节，离线重建包共 119,681,428 字节。分段下载覆盖两个 ZIP 的全部内容，两个文件的 SHA-256 都与[公开清单](SHA256SUMS.txt)一致。校验重建包内 126 个文件，再用仓库工具从下载的模型包中分别取出 65、66 号工程。两份均在 Blender 5.3.1 中重新打开并通过检查。

All six assets were downloaded without signing in and matched the published build. The range checks covered every byte of both archives. Both public scenes reopened successfully in Blender 5.3.1, and all 126 files in the rebuild manifest passed verification.

## v1.1.0　朝露 · Dashuifa at Dawn

2026 年 12 月 26 日，使用 Blender 5.3.1 后台模式、默认配置和禁用自动脚本的环境检查第 08 组。第 01–07 组的下载地址与 ZIP 校验值保持不变。

- 校验 `08-dashuifa-dawn.zip` 的 1,185,870,292 字节和 SHA-256，重新解压并独立打开两个场景。每份包含 3779 个对象、701 个网格、155 份材质、45 张内嵌图像。两份场景存在大量相同几何。
- 与制作原件对照，核验几何数量、动作、材质、相机、分镜和贴图。四张织物贴图移除了带来源路径的 JPEG 元数据，压缩图像数据未改动。发布副本无外部链接库、音频、视频和缺失 ID。
- 在摄影版抽查第 83、862、1973、2483、3135、3758 帧，在基础版抽查第 1815、1973 帧。再从解压后的两份文件各渲染一张 960 × 540、16 采样的[图册预览](GALLERY.md#group-08)。
- 核对[镜头表](dashuifa/README.md)，24 镜正好覆盖 3840 个工程帧。从 64 号基础版重算鹿角连接处，4055 个顶点发生调整，结果与 63 号摄影版保存的形态键一致。逐帧在三个快门时刻核对两个动画通道。

The new archive was unpacked and both scenes were loaded independently with automatic script execution disabled. The gallery views were rendered from the extracted files. The fitted geometry and the two stepped animation channels were checked by [rebuilding from the base file](../source/Dashuifa-Dawn/README.md). These are sampled renders, with exhaustive frame mapping and channel checks.

### 公开下载复查 · Public download check

从 [v1.1.0 公开发行页](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/tag/v1.1.0)以未登录方式分段读取第 08 组。用 `get_one.py` 下载两份完整工程，再取 ZIP 其余三个区段。按字节顺序计算整包 SHA-256，结果与[发布清单](SHA256SUMS.txt)一致。下载得到的 63、64 号文件均通过 `check_models.py` 的 Blender 复查。目录、校验表和离线图册也通过未登录下载核验。

The anonymous range requests covered every byte of the ZIP. Both downloaded projects reopened in Blender 5.3.1 and matched the published catalog. The public offline gallery and its checksum match the local build.

## v1.0.0　原始七组 · Original seven archives

首版使用 Blender 5.3.1，在独立目录操作发布副本。测试日期为 2026 年 12 月 20 日。原始工程单独保留。

### 归档检查

- **62 份 .blend，67 个场景**　逐个打开导出前的文件和重新解压的副本，核对对象、网格、顶点、多边形、相机、材质、动作、时间线、帧率与当前镜头。独立版本保留了未在当前场景中使用、但仍有研究价值的网格和动作。
- **图像与引用**　逐文件验证已打包图像的内容摘要。第 03 组的 Seven-Views.blend 通过相对路径引用同目录中的 Xiyanglou.blend。其他 61 份工程没有外部 Blender 链接库。附加到本地的数据块保留相对来源记录，可在不加载源文件的情况下使用。
- **声音与隐私**　从发布副本中移除声音数据、剪辑声轨和工作记录。扫描本地绝对路径。第 59 号工程一张反射图的 PNG 文本块包含制作路径，已在保留图像数据块的情况下移除。
- **画面**　每份工程都在关闭自动执行脚本的独立 Blender 环境中打开，并实际渲染至少一个画面。参阅[62 张预览](GALLERY.md)和[帧号清单](preview-frames.json)。这些是抽帧检查，完整长片没有随模型重新渲染。
- **96 秒联剪**　第 04 组含 35 段三维场景条。核对 1–5,760 帧的来源场景、机位和原始帧号，覆盖连续无缺口。时间线为每秒 60 帧。详见[机位表](SHOTS.md)。

### 从公开链接下载 · Anonymous download verification

表格中的通过表示从公开链接下载的 ZIP 与本地发行文件逐字节摘要相同，且 ZIP 内部 CRC 复查通过。分包共 5,540,965,428 字节，约 5.16 GiB。随后用[公开检查工具](../tools/check_models.py)重新打开七个下载包中的 62 份工程，全部通过 Blender 复查。

| ZIP | 文件数 / Models | 字节 / Bytes | 下载核对 / Download |
| --- | ---: | ---: | --- |
| `01-haiyantang.zip` | 20 | 937,814,671 | 通过 / Pass |
| `02-dashuifa.zip` | 22 | 1,114,349,562 | 通过 / Pass |
| `03-xiyanglou.zip` | 2 | 368,581,144 | 通过 / Pass |
| `04-rain-studio.zip` | 2 | 1,389,712,451 | 通过 / Pass |
| `05-rain-details.zip` | 10 | 1,412,935,820 | 通过 / Pass |
| `06-dragon.zip` | 4 | 49,619,995 | 通过 / Pass |
| `07-early-studies.zip` | 2 | 267,951,785 | 通过 / Pass |

[主要分包及目录摘要](SHA256SUMS.txt) · [雨景补充输入摘要](rain-inputs.sha256) · [每份模型摘要](catalog.json)

### 从源码重建 · Rebuild results

在独立目录按[重建指南](../source/README.md)重新生成以下七份工程。表中均为原始网格统计，未应用修改器。同一数据块的多个实例只计一次。

| ID | 工程 | 对象 / Objects | 顶点 / Vertices | 多边形 / Faces | 相机 / Cameras |
| ---: | --- | ---: | ---: | ---: | ---: |
| 01 | `Haiyantang.blend` | 4,237 | 3,820,693 | 3,057,000 | 25 |
| 21 | `Dashuifa.blend` | 3,551 | 5,600,014 | 4,892,067 | 27 |
| 43 | `Xiyanglou.blend` | 6,613 | 9,355,262 | 7,898,799 | 59 |
| 44 | `Seven-Views.blend` | 6,620 | 9,355,262 | 7,898,799 | 66 |
| 47 | `Rain60.blend` | 6,013 | 13,892,431 | 12,975,473 | 42 |
| 58 | `Dragon-Cycles.blend` | 92 | 90,930 | 87,625 | 1 |
| 61 | `Haiyantang.blend` | 186 | 873,263 | 584,935 | 9 |

七个工程的对象、网格、顶点、多边形和相机计数与对应发行文件一致。联景重建后有三份无对象使用的远坡材质，发行版保存时已清除。雨景的静态水珠位置随源码保存，允许切换到程序化重采样。比较雨景 622 份网格时，对顶点数组不同的网格按局部坐标双向搜索最近点。本次观察到的最大最近点距离约 0.0002774 个局部坐标单位。此数值衡量构建差异，与历史复原精度无关。

These checks compare counts and dependencies from the original files and exported copies. All 62 files were reopened from clean archives with automatic script execution disabled and rendered at selected frames. The edit in set 04 was checked against the complete 35-shot timeline. The second file in set 03 needs its adjacent master. Previews are spot checks, not a full animation render.

For each package marked **Pass**, a fresh public download matched the local release SHA-256 and passed ZIP integrity checks. All 62 downloaded files were extracted and reopened successfully with the published [Blender audit tool](../tools/check_models.py). The seven source builds above matched their reference object, mesh, vertex, face and camera counts. The joined build retained three unused distant-hill materials. Small numerical differences remain in regenerated geometry. Use the distributed .blend files as the versioned reference, and compare SHA-256 only for unmodified downloads.

## 边界 · Scope

场景是可编辑的艺术复原。测试不代表对考古精度、其他 Blender 版本、每一帧的视觉表现、所有平台或硬件作出保证。详细使用条件见[许可说明](../LICENSE-MODELS.md)。

The scenes are editable interpretations. The checks cover the listed Blender version, test files and sampled views. They do not certify archaeological accuracy or every frame on every device.
