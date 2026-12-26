# 大水法 · 从基础版重建摄影修订

[第 08 组与 24 镜](../../docs/dashuifa/README.md)　·　[Model catalog](../../docs/CATALOG.md#set-08)　·　[MIT](../../LICENSE)

以下命令在仓库根目录运行。下载工具使用 Python 3.10 及以上版本，摄影修订脚本在 Blender 5.3.1 自带的 Python 与 NumPy 环境中运行。若只想打开成片场景，下载 63 即可。

## 重建 · Rebuild

```sh
python tools/get_one.py 64
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/Dashuifa-Dawn/rebuild_camera.py -- --root downloads/selected
```

从未修改的 64 号基础版生成 `build/Dawn-rebuilt.blend`。可用 `--output` 指定新的输出路径。程序校验输入文件和鹿角网格，遇到同名输出会停止。整组解压至 `downloads/08-dashuifa-dawn` 时使用 `--root downloads`。

1. **第 13 镜，工程帧 1906–2040。** `tines.py` 沿八根铜套的轴线测量相交位置，调整连接处 4055 个顶点。用形态键保留两套顶点位置，面和顶点的总数均不变。只有特写期间使用修订形状。
2. **第 5 镜，工程帧 861、862。** 相机的近裁剪距离从 0.023 米短暂调至 0.39 米，避开贴近镜头的飞沫。其他帧保留原值。
3. **检查动画。** 两个通道都使用恒定插值，避免把修订延伸到相邻镜头。每帧检查三个快门时刻，共 11520 个时刻。最后定位到第 3758 帧。

## 对照已发布的摄影版 · Compare with file 63

```sh
python tools/get_one.py 63
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/Dashuifa-Dawn/rebuild_camera.py -- --root downloads/selected --check
```

`--check` 读取 63，在内存中从基础网格重新计算铜套位置，对比摄影版形态键的顶点数据，并核验两个动画通道。不会写出文件。几何校验相同即可，重新保存的 Blender 文件可能带有不同内部标识。

This is a reproducible patch from the released **base scene** (64) to the two camera-specific adjustments in **63**. The original scene, including architecture, materials, animation and packed textures, is editable in the base file. These scripts assume that scene as input. The earlier [daylight reconstruction](../README.md) is a separate version.

The first command pair writes a new Blender file. The second checks the released camera file without saving. Both validate the input SHA-256, mesh topology, fitted geometry, face orientation and stepped animation channels. File hashes may change when saving a new Blender project.

## 查找剪辑帧 · Locate a shot

```sh
python source/Dashuifa-Dawn/frames.py --frame 1
python source/Dashuifa-Dawn/frames.py --shot 23
python source/Dashuifa-Dawn/frames.py --source 3758
```

无参数打印 24 镜列表。`--frame` 把成片帧号换成工程帧号，`--source` 反向查询，`--shot` 查看整个镜头。所有帧号从 1 起计。No Blender install is required for this lookup. All frame numbers are one-based and inclusive.
