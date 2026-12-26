"""Rebuild the two shot-specific changes in file 63 from the verified base scene (64).

Run with Blender 5.3.1 in background mode. See README.md in this directory.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.anim_utils import action_get_channelbag_for_slot

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from tines import certify, digest, fix, key_name, loop_fp, mesh_name, vertex_fp

LOTUS = "朝 05　莲心出泉"


def keys(owner):
    ad = owner.animation_data
    return action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves


def stepped(owner, ob, key, poses):
    for f, v in poses:
        setattr(ob, key, v)
        assert ob.keyframe_insert(data_path=key, frame=f)
    channel = next(i for i in keys(owner) if i.data_path == ob.path_from_id(key))
    assert len(channel.keyframe_points) == len(poses)
    for p in channel.keyframe_points:
        p.interpolation = "CONSTANT"
    channel.update()
    return channel


def coords(pts):
    xs = np.empty((len(pts), 3), "f")
    pts.foreach_get("co", xs.ravel())
    return xs


def arrays(m):
    a = coords(m.vertices)
    ind = np.empty(len(m.loops), "i")
    m.loops.foreach_get("vertex_index", ind)
    assert digest(a) == vertex_fp and digest(ind) == loop_fp
    return a, ind.reshape((-1, 4))


def fix_cam(obj, cam):
    m = obj.data
    assert not m.shape_keys and m.users == 1
    p, fs = arrays(m)
    new, report = fix(p, fs)
    certify(report)
    obj.shape_key_add(name="鹿角 · 基础", from_mix=False)
    area_key = obj.shape_key_add(name=key_name, from_mix=False)
    area_key.data.foreach_set("co", new.ravel())
    m.update()
    assert digest(coords(area_key.data)) == report["adjusted_fingerprint"]
    assert digest(coords(m.shape_keys.key_blocks[0].data)) == report["initial_fingerprint"]
    stepped(m.shape_keys, area_key, "value", [(1, 0.0), (1905.5, 1.0), (2040.5, 0.0)])
    assert abs(cam.data.clip_start - 0.023) < 1.0e-5
    stepped(cam.data, cam.data, "clip_start", [(1, 0.023), (860.5, 0.39), (862.5, 0.023)])
    obj["镜头套筒"] = "第 13 镜，1906 至 2040 帧。铜套末端内收，保留八个喷口唇缘与水道的轴线。"
    cam["近裁剪距离"] = "仅 861 和 862 帧抬到 0.39 米，避开贴近镜头的两颗飞沫。"
    bpy.context.scene["摄影修订"] = (
        "从 3758 帧的全景开始。第 1973 帧可以查看铜套衔接。第 862 帧复现铜莲前的近裁剪调整。"
    )
    return report


def check_keys(obj, cam, rep):
    m = obj.data
    assert (
        len(m.shape_keys.key_blocks) == 2
        and digest(coords(m.shape_keys.key_blocks[0].data)) == vertex_fp
    )
    assert digest(coords(m.shape_keys.key_blocks[key_name].data)) == rep["adjusted_fingerprint"]
    tune = next(i for i in keys(m.shape_keys) if key_name in i.data_path)
    near = next(i for i in keys(cam.data) if i.data_path == "clip_start")
    assert all(x.interpolation == "CONSTANT" for f in (tune, near) for x in f.keyframe_points)
    checks = 0
    count1 = 0
    count2 = 0
    for i in range(1, 3841):
        for phase in (-0.2025, 0.0, 0.2025):
            assert abs(tune.evaluate(i + phase) - int(1906 <= i <= 2040)) < 1.0e-6, i
            assert abs(near.evaluate(i + phase) - (0.39 if i in (861, 862) else 0.023)) < 1.0e-6, i
            checks += 1
        count1 += int(tune.evaluate(i) > 0.5)
        count2 += int(near.evaluate(i) > 0.2)
    assert count1 == 135 and count2 == 2 and checks == 11520
    print("CHANNELS", count1, count2, checks, flush=True)
    return {"shutter_samples": checks, "edited_shape_frames": count1, "near_lens_frames": count2}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=ROOT / "downloads", help="Folder containing 08-dashuifa-dawn/"
    )
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "Dawn-rebuilt.blend")
    parser.add_argument(
        "--check", action="store_true", help="Compare file 63 with a fresh calculation"
    )
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    if not bpy.app.background or bpy.context.preferences.filepaths.use_scripts_auto_execute:
        parser.error("Start with -b --factory-startup --disable-autoexec")
    if not __debug__:
        parser.error("Run without Python optimization. Mesh checks use assertions.")
    target = args.output.resolve()
    if not args.check and (
        target.suffix.lower() != ".blend" or target.exists() or args.output.is_symlink()
    ):
        parser.error("Choose a fresh .blend filename")
    catalog = json.loads((ROOT / "docs" / "catalog.json").read_text(encoding="utf8"))
    number = 63 if args.check else 64
    entry = next(m for m in catalog["models"] if m["id"] == number)
    source = (args.root / entry["package"] / entry["file"]).resolve()
    assert source.is_relative_to(args.root.resolve()) and source != target
    with source.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != entry["sha256"]:
            parser.error(f"Use the original, unmodified model {number} from set 08")
    result = bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=True, use_scripts=False)
    if "FINISHED" not in result:
        raise RuntimeError("Could not open the base scene")
    scene = bpy.context.scene
    obj, cam = scene.objects[mesh_name], scene.objects[LOTUS]
    if args.check:
        vertices, faces = arrays(obj.data)
        _, report = fix(vertices, faces)
        certify(report)
    else:
        report = fix_cam(obj, cam)
        guide = bpy.data.texts.get("00 · 阅读说明 | START HERE")
        if guide:
            text = guide.as_string().replace(
                "64 · 基础版 · Base scene", "摄影修订重建 · Rebuilt camera revision"
            )
            guide.clear()
            guide.write(text)
    check_keys(obj, cam, report)
    scene.frame_set(3758)
    bpy.context.view_layer.update()
    assert abs(cam.data.clip_start - 0.023) < 1.0e-5
    assert not bpy.data.libraries and not bpy.data.sounds and len(bpy.data.images) == 45
    print("Fitted vertices", report["changed"], "of", report["total"])
    print("Adjusted geometry SHA-256", report["adjusted_fingerprint"])
    if args.check:
        print("Verified scene 63 against an independent fit.")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    result = bpy.ops.wm.save_as_mainfile(
        filepath=str(target), copy=True, compress=True, relative_remap=False, check_existing=False
    )
    if "FINISHED" not in result or not target.is_file():
        raise RuntimeError("Save failed")
    print("Rebuilt", target.name)


if __name__ == "__main__":
    main()
