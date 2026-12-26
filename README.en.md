# Yuanmingyuan · The Western Mansions

[Downloads](#downloads) · [64-file catalog](docs/CATALOG.md) · [Build from source](source/README.md) · [中文](README.md)

![View across the zodiac water clock towards Haiyantang](images/haiyantang.jpg)

**New · [Dashuifa at Dawn](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.1.0/08-dashuifa-dawn.zip)**　Open `Dashuifa-Dawn-Camera.blend` in set 08. Jump to frame 3758 for the opening panorama. [Browse all 24 shots](docs/dashuifa/README.md) · [Release notes](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/tag/v1.1.0)

Walk from the twelve bronze heads at Haiyantang, past the reservoir and on towards the Great Fountain beneath Yuanyingguan. The project brings two courtyards in Beijing’s Old Summer Palace into Blender. Explore the full site or open individual fountains, sculptures and buildings for close study.

<a id="downloads"></a>

## Downloads

**64 Blender projects in 8 independent archives, 6.26 GiB in total.** Tested in Blender 5.3.1. Textures are packed. No add-ons are required to open or edit the scenes.

| Catalog | Files | Highlights | ZIP |
| --- | ---: | --- | ---: |
| [01 Haiyantang & the zodiac clock](docs/CATALOG.md#set-01) | 20 | Hall, reservoir, fountains, twelve separate figures and clock demonstration | [894 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/01-haiyantang.zip) |
| [02 Dashuifa & Yuanyingguan](docs/CATALOG.md#set-02) | 22 | Palace, niche, throne, towers, stag and hounds | [1,063 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/02-dashuifa.zip) |
| [03 Two courtyards & seven views](docs/CATALOG.md#set-03) | 2 | Two walking routes and seven historical camera matches | [352 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/03-xiyanglou.zip) |
| [04 Rain at Haiyantang](docs/CATALOG.md#set-04) | 2 | 50-second master and 96-second, 35-shot scene edit | [1,325 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/04-rain-studio.zip) |
| [05 Details in rain](docs/CATALOG.md#set-05) | 10 | Mouth jets, fountain sheets, carvings, bronze and stairs | [1,347 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/05-rain-details.zip) |
| [06 Modeling the dragon](docs/CATALOG.md#set-06) | 4 | Nine-second build sequence and two reflected eye studies | [47.3 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/06-dragon.zip) |
| [07 Early studies](docs/CATALOG.md#set-07) | 2 | First west-front study and early rain version | [256 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.0.0/07-early-studies.zip) |
| [08 Dashuifa at Dawn](docs/CATALOG.md#set-08) | 2 | 64-second camera revision and complete base scene, 24 shots | [1,131 MiB](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.1.0/08-dashuifa-dawn.zip) |

[All release files](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases) · [Checksums](docs/SHA256SUMS.txt) · [JSON catalog](docs/catalog.json)

**First visit**　Open `Haiyantang-Qianlong/Haiyantang.blend` from set 01. Go to frame 1321 for the noon fountain. Individual animals are in `models/zodiac`. For the nine-second dragon demonstration alone, get set 06.

**One model only**　From a current main-branch checkout, `python tools/get_one.py 12` retrieves the 19.6 MiB seated dragon. See the [single-file guide](tools/README.md) for details. GitHub's Code menu provides scripts and documentation. The additional input archives are only needed to build from source.

[Model gallery](docs/GALLERY.md) · [Historical evidence](docs/HISTORY.md) · [Validation](docs/VALIDATION.md) · [Download tools](tools/README.md) · [Offline atlas](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.1.0/Yuanmingyuan-Atlas.html)

## The zodiac clock

![The twelve figures in the order of the two-hour watches](images/zodiac.jpg)

Set 01 includes a 42-second demonstration in `study/Water-Clock.blend`. This plate orders the figures by time. In the courtyard, six figures sit on each bank.

## The Great Fountain and Yuanyingguan

![Panorama from the opening shot](images/dawn/01.jpg)

[Set 08](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/releases/download/v1.1.0/08-dashuifa-dawn.zip) contains two complete, independent scenes with 45 packed images each. Choose **63** for the camera version, or **64** for the base scene. For the earlier studies of individual parts, use set 02. The 64-second edit draws on 23 cameras. Its opening and closing shots share one continuous move.

| Bronze deer · F1815 | Water curtain · F2483 | Round window · F3293 |
| --- | --- | --- |
| ![Bronze stag](images/dawn/12.jpg) | ![Water curtain](images/dawn/16.jpg) | ![Glazed window](images/dawn/21.jpg) |

[24 shots and frame numbers](docs/dashuifa/README.md) · [Recreate the two camera adjustments](source/Dashuifa-Dawn/README.md) · [Get file 63 only](tools/README.md)

| Facing the palace | A walk through the two courtyards |
| --- | --- |
| ![The chase at the Great Fountain](images/dashuifa.jpg) | ![Aerial view of the joined courtyards](images/xiyanglou.jpg) |

In set 03, keep `Seven-Views.blend` next to `Xiyanglou.blend`. In camera view, step through frames 1321–1327 to compare seven Qing engravings with the reconstruction.

## Rain at Haiyantang

![The hall in rain, brass door rings, the dragon and the cascade](images/rain.jpg)

Open `Rain-F12.blend` in set 04. Select the scene named “西楼十二辰 · 96 秒三维联剪” to access 35 editable 3D shots at 60 fps. Study mouths, water sheets and stone carvings in set 05. The archives contain no soundtrack or edited movie.

[Rain build](source/Haiyantang-Rain60/README.md) · [Shot list and frame guide](docs/SHOTS.md)

## Interpretation and reuse

This is an artistic reconstruction based on historical images, site evidence and architectural interpretation. Some dimensions, colors, lost objects, planting and water behavior are conjectural. Please include a plate, object name or frame number and sources when submitting [corrections](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource/issues).

Original models, renders, animations and documentation use [CC BY 4.0](LICENSE-MODELS.md). When sharing, credit [eminencezyh-cmyk](https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource), link to the license and note changes. Original code uses [MIT](LICENSE). [Upstream asset credits](ATTRIBUTION.md) list textures, skies, rocks and archival plates.
