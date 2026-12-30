"""Render one gallery view in a clean background session without editing its .blend."""
import argparse
import json
from pathlib import Path
import sys

import bpy


ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools"))
from check_models import inspect_file, require  # noqa: E402


def main():
    require(bpy.app.background and not bpy.context.preferences.filepaths.use_scripts_auto_execute,
            "Start with -b --factory-startup --disable-autoexec.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_id", type=int, help="File ID from docs/CATALOG.md")
    parser.add_argument("--root", type=Path, default=ROOT / "downloads")
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "previews")
    parser.add_argument("--frame", type=int)
    parser.add_argument("--samples", type=int)
    parser.add_argument("--optix", action="store_true", help="Use an available NVIDIA OptiX device")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    catalog = json.loads((ROOT / "docs" / "catalog.json").read_text(encoding="utf8"))
    views = json.loads((ROOT / "docs" / "preview-frames.json").read_text(encoding="utf8"))
    models = {m["id"]: m for m in catalog["models"]}
    if args.model_id not in models:
        parser.error(f"Use a file ID from {min(models)} to {max(models)}.")
    model = models[args.model_id]
    view = next(v for v in views if v["id"] == args.model_id)
    require((view["package"], view["file"]) == (model["package"], model["file"]),
            "Preview does not match its model")
    inspect_file(model, args.root.resolve())
    scene = bpy.data.scenes[view["scene"]]
    bpy.context.window.scene = scene
    frame = view["frame"] if args.frame is None else args.frame
    if not scene.frame_start <= frame <= scene.frame_end:
        parser.error(f"This scene spans frames {scene.frame_start} to {scene.frame_end}.")
    samples = view["samples"] if args.samples is None else args.samples
    if samples < 1:
        parser.error("Choose a positive sample count.")
    if args.optix:
        pref = bpy.context.preferences.addons["cycles"].preferences
        pref.compute_device_type = "OPTIX"
        pref.refresh_devices()
        for device in pref.devices:
            device.use = device.type == "OPTIX"
        require(any(device.use for device in pref.devices), "OptiX unavailable. Retry without --optix.")
    for sc in bpy.data.scenes:
        render = sc.render
        scale = max(view["width"], view["height"]) / max(render.resolution_x, render.resolution_y)
        render.resolution_x = round(render.resolution_x * scale)
        render.resolution_y = round(render.resolution_y * scale)
        render.resolution_percentage = 100
        render.image_settings.file_format = "PNG"
        render.image_settings.color_mode = "RGBA"
        render.image_settings.color_depth = "8"
        render.use_motion_blur = False
        render.use_persistent_data = False
        render.use_stamp = False
        render.use_overwrite = False
        sc.cycles.samples = samples
        sc.cycles.device = "GPU" if args.optix else "CPU"
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
        sc.cycles.denoising_use_gpu = False
        sc.cycles.max_bounces = 5
        sc.cycles.use_adaptive_sampling = False
    folder = args.out.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{args.model_id:02d}-frame-{frame:04d}.png"
    require(not target.exists() and not target.is_symlink(), f"Choose another output folder. Exists: {target}")
    scene.frame_set(frame)
    # Survey cameras can have a different aspect ratio from the saved viewport.
    # On animated scenes a custom frame follows the bound timeline camera.
    if view.get("camera"):
        camera = scene.objects.get(view["camera"])
        require(camera and camera.type == "CAMERA", "Missing preview camera")
        if any(marker.camera for marker in scene.timeline_markers):
            require(frame != view["frame"] or scene.camera == camera, "Unexpected timeline camera")
        else:
            scene.camera = camera
        scene.render.resolution_x = view["width"]
        scene.render.resolution_y = view["height"]
    scene.render.filepath = str(target)
    result = bpy.ops.render.render(write_still=True, scene=scene.name)
    require("FINISHED" in result and target.is_file(), "Render failed")
    print("Saved", target)


if __name__ == "__main__":
    main()
