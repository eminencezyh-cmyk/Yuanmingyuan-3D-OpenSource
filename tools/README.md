# 分包下载与校验 · Download tools

[项目首页](../README.md) · [按图找模型](../docs/GALLERY.md) · [按文件名找模型](../docs/CATALOG.md) · [Releases](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases)

查看模型可以直接从发行页下载 ZIP。批量下载、断点续传或核对完整性，可在仓库根目录运行以下命令。只需要 Python 3.10 或以上版本的标准库。命令只处理十个模型包。生成工程所需的附加素材见[源码指南](../source/README.md)。

Download a ZIP manually from Releases or use Python 3.10+ from the repository root. No additional Python packages are needed. The commands below handle the ten model archives only. See the [build guide](../source/README.md) for optional source inputs.

## 养雀笼 · 晨光过廊 / The Aviary at Dawn

第 10 组使用 v1.3.0。第一条命令取得 67 号动画版，可在第 2490 帧看蓝孔雀侧影。第二条取得 68 号基础版，保留十二个取景机位。第三条下载并解压整包，包含两份工程、说明和授权文件。按需选择一条即可。

Choose one command below. File 67 contains the 22-shot animation. File 68 contains the base scene with 12 survey cameras. The third command gets both files with documentation and licenses.

```sh
python tools/get_one.py 67
python tools/get_one.py 68
python tools/get_models.py 10 --extract
```

[养雀笼专题 · Scene guide](../docs/yangquelong/README.md) · [离线重建包 · Offline rebuild kit](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.3.0/Yangquelong-Rebuild.zip)

## 线法山与湖东线法画 / Perspective Hill and the Painted Street

只需 65 号影院版可执行第一条。第二条取得 65、66 两份模型、分镜说明与授权文件。两种下载方式任选一种。第 09 组使用 v1.2.0。各组仍沿用首次发行的下载链接。

Use the first command for the cinema scene alone or the second for the complete set. For the offline generator see the [build instructions](../source/Xianfashan/README.md).

```sh
python tools/get_one.py 65
python tools/get_models.py 09 --extract
```

## 大水法 · 朝露 / Dashuifa at Dawn

下载第 08 组中的摄影版（约 566 MiB），或改用下面第二个命令下载整个分包。二选一即可。组 01–07 仍从 v1.0.0 下载，第 08 组从 v1.1.0 下载。详见[24 镜对照](../docs/dashuifa/README.md)。

Choose **one** of these commands. The first downloads just the camera scene. The second retrieves both complete scenes with documentation and checksums.

```sh
python tools/get_one.py 63
```

```sh
python tools/get_models.py 08 --extract
```

## 只取一个模型 · Retrieve one model

在[模型目录](../docs/CATALOG.md)中查 ID，或运行下列命令。文件 ID 是 01–68，指向某份 .blend。分包编号是 01–10，指向整个 ZIP。

The first command lists individual IDs. The second searches for a dragon. The final command gets just the seated dragon and the nine-second animation, keeping their original paths under `downloads/selected`.

```sh
python tools/get_one.py --list
python tools/get_one.py --find dragon
python tools/get_one.py 12 57
```

例如 `12` 是海晏堂独立龙首坐像，`57` 是 9 秒辰龙建模演示。默认把选中的工程、许可与署名文件放在 `downloads/selected`。选 `44` 时会自动补齐同目录的西洋楼场景 `43`。对已有 ZIP 也可用 `python tools/get_one.py 12 --local downloads` 离线提取。

分包采用 ZIP 的存储模式。工具按[文件位置](../docs/byte-ranges.json)请求所需字节，再按[目录](../docs/catalog.json)中的 SHA-256 核验。如果网络不支持分段读取，使用下方的整包下载命令。模型被重新打包后，原始字节位置可能失效。

The tool requests exact byte ranges from the stored ZIP entries and verifies the SHA-256 of each file. If your network does not support partial downloads, use the full archive commands below. ID 44 automatically includes its linked master, ID 43. For offline extraction from existing ZIP files, use `--local downloads`.

## 浏览分包 · List available sets

```sh
python tools/get_models.py --list
```

## 下载海晏堂与辰龙 · Get the hall and dragon

```sh
python tools/get_models.py 01 06 --extract
```

下载到 `downloads`，逐包核对 SHA-256，然后验证 ZIP 内的每个模型。加 `--extract` 时保留 ZIP，并解压到独立同名文件夹。已存在的解压目录不会被替换。

Archive and individual model hashes are both checked. With `--extract`, the ZIP is retained alongside its extracted folder. Existing extracted folders are left untouched. Open the reported Blender file when verification is complete.

## 下载全部模型 · Download all model ZIPs

```sh
python tools/get_models.py all
```

十个 ZIP 合计约 7.32 GiB。若全部解压并保留压缩包，请预留约 16 GiB。加 `--dest` 可指定存放目录。如果下载中断，请重跑同一命令。服务器支持时会从 `.part` 文件续传。遇到摘要不符的完整文件会停止处理该分包并保留原件。

The archives total about 7.32 GiB. Reserve about 16 GiB to keep all ZIPs and unpack them. Use `--dest` for a different folder. Run the same command to resume an interrupted transfer where the server supports byte ranges. A mismatched ZIP is left in place for review.

## 离线核验 · Offline verification

```sh
python tools/get_models.py all --dest downloads --verify-only
```

`--verify-only` 不联网。可把 `all` 换成已有分包的编号。若发现下载错误，会列出未通过的编号。编辑过的 Blender 工程会有新的文件摘要，请用原始 ZIP 核验。

No network connection is made in this mode. Replace `all` with the desired numbers to check a subset. Verify the original ZIPs, since edited .blend files will have different hashes.

## 复查场景 · Inspect the scenes

- [文件清单与逐项 SHA-256](../docs/catalog.json)
- [十个模型包与重建素材的校验清单](../docs/SHA256SUMS.txt)
- [雨景额外素材的校验值](../docs/rain-inputs.sha256)
- [预览所用机位与帧号](../docs/preview-frames.json)
- [从早期工程重建雨景](../source/Haiyantang-Rain60/README.md)

## 用 Blender 再检查 · Check extracted scenes in Blender

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/check_models.py -- --root downloads --sets 01 06
```

这一步用于完整解压的原始分包，省略 `--sets 01 06` 则检查全部十组。只读打开场景，核对几何数量、相机、帧号、贴图和链接库。第 04 组额外逐帧核对 35 段三维镜头的来源与切换。第 10 组检查 22 个镜头是否连续，以及两只孔雀的骨架是否绑定动画。已修改或另存的工程会产生不同的文件摘要。

This read-only Blender check expects entire extracted sets. Omit `--sets 01 06` to audit every set. It checks geometry counts, cameras, frames, packed textures and library links. For set 04 it checks the source mapping of every frame across all 35 shots. For set 10 it checks all 22 camera cuts and verifies that both peafowl rigs have animation actions. Run it on unmodified archives.

## 生成离线图册 · Build the offline atlas

```sh
python tools/build_atlas.py
```

用浏览器打开 `build/Yuanmingyuan-Atlas.html`。图像和目录都在一个文件里，离线可搜索和筛选。下载模型和查看资料来源需要网络连接。

Open `build/Yuanmingyuan-Atlas.html` in a browser. All previews and search data are embedded. Only downloads and external source links need a connection.

## 从单件模型渲染图册机位 · Render one preview

例如单独取得海晏堂龙首，随后离线渲染一帧。此示例从仓库根目录运行，输出到 `build/previews`，不改变原工程。

```sh
python tools/get_one.py 12
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/render_preview.py -- 12 --root downloads/selected
```

整包已解压到 `downloads` 时可省略 `--root`。将 12 换成其他文件 ID 即可查看对应机位。`--frame` 可指定帧号，`--samples` 控制采样数。默认用 CPU，支持 OptiX 的设备可加 `--optix`。如目标图片已存在，请使用 `--out` 指定其他目录。

For any file ID in the catalog, this command loads the released camera and renders one PNG using the settings in [preview-frames.json](../docs/preview-frames.json). The default root is `downloads` for full archives. Individual files go under `downloads/selected`. The default device is CPU. Use `--optix` on a compatible GPU. Override the frame or sample count with `--frame` and `--samples`. Set `--out` to avoid overwriting an existing image. The tool does not save changes to the Blender file.
