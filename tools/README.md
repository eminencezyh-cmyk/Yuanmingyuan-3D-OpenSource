# 分包下载与校验 · Download tools

[项目首页](../README.md) · [按图找模型](../docs/GALLERY.md) · [按文件名找模型](../docs/CATALOG.md) · [Releases](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases)

查看模型可以直接从发行页下载 ZIP。批量下载、断点续传或核对完整性，可在仓库根目录运行以下命令。只需要 Python 3.10 或以上版本的标准库。命令只处理七个模型包。生成工程所需的附加素材见[源码指南](../source/README.md)。

Download a ZIP manually from Releases or use Python 3.10+ from the repository root. No additional Python packages are needed. The commands below handle the seven model archives only. See the [build guide](../source/README.md) for optional source inputs.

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

七个 ZIP 合计约 5.16 GiB。若全部解压并保留压缩包，请预留约 11 GiB。加 `--dest` 可指定存放目录。如果下载中断，请重跑同一命令。服务器支持时会从 `.part` 文件续传。遇到摘要不符的完整文件会停止处理该分包并保留原件。

The archives total 5.16 GiB. Reserve about 11 GiB to keep all ZIPs and unpack them. Use `--dest` for a different folder. Run the same command to resume an interrupted transfer where the server supports byte ranges. A mismatched ZIP is left in place for review.

## 离线核验 · Offline verification

```sh
python tools/get_models.py all --dest downloads --verify-only
```

`--verify-only` 不联网。可把 `all` 换成已有分包的编号。若发现下载错误，会列出未通过的编号。编辑过的 Blender 工程会有新的文件摘要，请用原始 ZIP 核验。

No network connection is made in this mode. Replace `all` with the desired numbers to check a subset. Verify the original ZIPs, since edited .blend files will have different hashes.

## 复查场景 · Inspect the scenes

- [文件清单与逐项 SHA-256](../docs/catalog.json)
- [七个模型包与日景重建素材的校验清单](../docs/SHA256SUMS.txt)
- [雨景额外素材的校验值](../docs/rain-inputs.sha256)
- [预览所用机位与帧号](../docs/preview-frames.json)
- [从早期工程重建雨景](../source/Haiyantang-Rain60/README.md)
