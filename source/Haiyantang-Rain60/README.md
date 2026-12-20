# 雨落海晏堂 · Rain at Haiyantang

[主页](../../README.md) · [源码入口](../README.md) · [35 镜机位表](../../docs/SHOTS.md)

如果只想研究最终造型，直接打开第 04 组中的 **Rain60.blend**。这里演示如何从早期雨景重新构造 50 秒的雨景主场景，包含 3,000 帧、17 个机位和 18 项细化步骤。96 秒的镜头编排和横幅特写保留在独立的 Rain-F12.blend 里。

## 准备文件

1. 下载或克隆[当前仓库主分支](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/archive/refs/heads/main.zip)，在仓库根目录中运行下面的命令。
2. 从[模型发行页](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/tag/v1.0.0)取得 `07-early-studies.zip`，解压到仓库的 `downloads` 文件夹。保留原始 `07-early-studies/Haiyantang-Rain/Rain.blend`。
3. 在仓库根目录解压 [rain-inputs.zip](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/rain-inputs.zip)（50.0 MiB），合并同名的 `source` 目录。程序会核对所有输入文件的 SHA-256。可另行查看[压缩包校验值](../../docs/rain-inputs.sha256)和[素材登记表](../../ATTRIBUTION.md)。

测试使用 Blender 5.3.1 和 Python 3.12。启动工具只需要 Python 3.10 或更高版本的标准库，实际建模在 Blender 自带的环境中运行。请给 13 个阶段的场景与中间文件预留约 9 GiB。若系统找不到 Blender，可在命令尾加 `--blender` 和可执行文件的完整路径。

```sh
python tools/rebuild_rain.py downloads/07-early-studies/Haiyantang-Rain/Rain.blend
```

最终文件位于 `build/rain/12/Rain60.blend`。每个阶段另存一份可打开的工程。中断后可在命令尾加入 `--resume` 继续。修改源码后如需从头计算，请用 `--out build/rain-new` 选择新目录。源文件只读入。脚本不会下载素材，也不会执行工程中内嵌的 Python 代码。

### 水珠位置 · Surface droplets

默认使用 [beads.npz](beads.npz) 中的十二组静态附着水珠。它来自第 04 组的可编辑网格，按 [CC BY 4.0](../../LICENSE-MODELS.md) 开放。这样可以避免曲面边缘附近的微小计算差异改变水珠数量。改过兽首轮廓后，可用 `--resample-drops --out build/rain-edited` 根据新的表面重新布点。滑动水珠仍由程序生成。

The default build uses the original positions and ring widths of the twelve static bead meshes. This small reference dataset uses the model license. Add `--resample-drops --out build/rain-edited` after changing a head to recompute droplet contacts against the new geometry. Sliding droplets are procedural in both modes.

## 细节从哪里改

| 内容 | 代码 | 检查方法 |
| --- | --- | --- |
| 机位、时间线与水钟 | [prepare60.py](src/prepare60.py) · [lenses.py](src/lenses.py) | 在 2460 与 2461 帧之间看正午切换 |
| 滴水与雨叶 | [capillary.py](src/capillary.py) · [leaf60.py](src/leaf60.py) | 第 1、2 镜的檐滴、叶片和水环 |
| 琉璃瓦与石作边缘 | [roof60.py](src/roof60.py) · [edgecraft.py](src/edgecraft.py) | 看近景轮廓、倒角与釉面 |
| 石蚌、跌水与水滴 | [shellflow.py](src/shellflow.py) · [pressure.py](src/pressure.py) · [whitewater60.py](src/whitewater60.py) | 比较水膜边缘、落点与泡沫 |
| 雕饰、手部与铜首 | [garland60.py](src/garland60.py) · [grasp60.py](src/grasp60.py) · [castfinish.py](src/castfinish.py) | 检查石雕、持物与接触面 |
| 兽口与射流 | [spring60.py](src/spring60.py) · [nostrils60.py](src/nostrils60.py) | 第 2461 帧前后检查喷口衔接 |

[建模顺序](stages.json) · [输入校验值](input-files.json) · [重建工具](../../tools/rebuild_rain.py)

## English

This workflow builds the 50-second Rain60 master from the early Rain.blend. For the separate 35-shot, 96-second edit, use Rain-F12.blend in set 04. Its additional shots are native Blender scenes.

Use the current main branch. Extract set 07 into `downloads` and [rain-inputs.zip](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/rain-inputs.zip) into the repository root. Run the command above from that root with Python 3.10+ and Blender 5.3.1. The tool validates all inputs, executes 13 background builds and retains the intermediate .blend files for study. Reserve roughly 9 GiB. Set `--blender` to an executable path if necessary. To resume an interrupted build, pass `--resume`. After changing the source, use a fresh `--out` directory.

The last master is `build/rain/12/Rain60.blend`. Geometry, frame timing and camera structure can be compared to the release. File hashes may differ because Blender stores new internal identifiers and the packaged version has normalized metadata.
