"""Read-only Blender audit for unmodified, extracted release archives."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy

ROOT = Path(__file__).resolve().parents[1]


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def load(name):
    return json.loads((ROOT / "docs" / name).read_text(encoding="utf-8"))


def inspect_edit():
    shots = load("shots.json")
    edit = bpy.data.scenes["西楼十二辰 · 96 秒三维联剪"]
    sources = {"A": bpy.data.scenes["西楼十二辰 · 增拍十八镜"],
               "B": bpy.data.scenes["雨落海晏堂 · 午正 · 摄影"]}
    require(edit.render.use_sequencer and edit.sequence_editor is not None, "Edit disabled")
    strips = sorted(edit.sequence_editor.strips, key=lambda x: x.left_handle)
    require(len(shots) == len(strips) == 35, "Unexpected shot count")
    cursor = 1
    for shot, strip in zip(shots, strips):
        source = sources[shot["source"][0]]
        require(strip.type == "SCENE" and strip.scene == source, f"Source mismatch for {shot['id']}")
        require(not strip.mute and not strip.use_reverse_frames, "Disabled or reversed shot")
        require(strip.scene_input == "CAMERA" and strip.scene_camera == source.objects[shot["camera"]],
                f"Camera mismatch for {shot['id']}")
        require(cursor == strip.left_handle == shot["first"], "Gap or overlap")
        require(strip.right_handle == shot["last"] + 1, "Shot duration mismatch")
        for frame in range(strip.left_handle, strip.right_handle):
            local_frame = frame - strip.content_start + source.frame_start
            expected = shot["source_first"] + frame - shot["first"]
            require(local_frame == expected <= shot["source_last"], f"Timing mismatch at {frame}")
        cursor = strip.right_handle
    require(cursor == edit.frame_end + 1 == 5761, "Incomplete edit")
    print("Timing OK: 35 camera strips, 5,760 frames")


def inspect_aviary(scene):
    markers = sorted(scene.timeline_markers, key=lambda marker: marker.frame)
    require(len(markers) == 22 and scene.frame_start == 1 and scene.frame_end == 3600,
            "Unexpected Aviary timeline")
    next_frame = scene.frame_start
    for number, marker in enumerate(markers, 1):
        camera = marker.camera
        require(camera and camera.type == "CAMERA" and camera.get("镜号") == number,
                f"Missing or incorrect camera for Aviary shot {number}")
        require(next_frame == marker.frame == camera.get("起帧") and camera["止帧"] >= next_frame,
                f"Timing mismatch for Aviary shot {number}")
        next_frame = camera["止帧"] + 1
    require(next_frame == scene.frame_end + 1, "Incomplete Aviary edit")
    birds = [o for o in scene.objects if o.type == "ARMATURE"]
    require(len(birds) == 2 and all(o.animation_data and o.animation_data.action for o in birds),
            "Missing peafowl animation")
    print("Timing OK: 22 camera shots, 3,600 frames and two animated peafowl rigs")


def inspect_file(item, folder):
    base = (folder / item["package"]).resolve()
    path = (base / item["file"]).resolve()
    require(base.is_relative_to(folder) and path.is_relative_to(base), "Path outside archive")
    require(path.stat().st_size == item["bytes"], f"Wrong file length for {path.name}")
    with path.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    require(digest == item["sha256"], f"Unrecognized revision of {path.name}")
    result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=True, use_scripts=False)
    require("FINISHED" in result, "Blender could not open the scene")
    db = bpy.data
    counts = {
        "objects": len(db.objects),
        "meshes": len(db.meshes),
        "vertices": sum(len(m.vertices) for m in db.meshes),
        "faces": sum(len(m.polygons) for m in db.meshes),
        "materials": len(db.materials),
        "cameras": len(db.cameras),
        "packed_images": sum(bool(im.packed_file) for im in db.images),
    }
    for name, value in counts.items():
        require(value == item[name], f"{name} in {item['file']}: {value} vs {item[name]}")
    require(all(im.packed_file for im in db.images if im.source == "FILE"), "External image")
    require(not db.sounds and not db.movieclips, "Unexpected sound or movie data")
    require(not any(t.use_module for t in db.texts), "Auto-run text")
    require(not any(x.is_missing for x in db.all_ids), "Missing linked data")
    links = [lib.filepath.replace("\\", "/") for lib in db.libraries]
    require(links == item["linked_blend"], "Unexpected library")
    for lib in db.libraries:
        target = Path(bpy.path.abspath(lib.filepath)).resolve()
        require(target.is_relative_to(base) and target.is_file(), "Library outside package")
    # Appended data may keep provenance paths. It is local and has no live library link.
    weak = {d.library_weak_reference.filepath for d in db.all_ids if d.library_weak_reference}
    paths = set(bpy.utils.blend_paths(absolute=False, packed=False))
    require(not paths - weak - {lib.filepath for lib in db.libraries}, "Unexpected external path")
    require(bpy.context.scene.name == item["active_scene"], "Unexpected active scene")
    require(len(db.scenes) == len(item["scenes"]), "Scene count mismatch")
    for expected in item["scenes"]:
        sc = db.scenes[expected["name"]]
        sequence = Counter(t.type for t in sc.sequence_editor.strips_all) if sc.sequence_editor else {}
        current = dict(name=sc.name, start=sc.frame_start, end=sc.frame_end, current=sc.frame_current,
                       camera=sc.camera.name if sc.camera else None, fps=sc.render.fps,
                       res=[sc.render.resolution_x, sc.render.resolution_y], markers=len(sc.timeline_markers),
                       engine=sc.render.engine, strips=dict(sequence))
        require(current == expected, f"Scene settings changed in {sc.name}")
    if item["file"].endswith("/Rain-F12.blend"):
        inspect_edit()
    if item["file"] == "Yangquelong/Yangquelong-Cinema.blend":
        inspect_aviary(bpy.context.scene)
    print("PASS", item["package"], item["file"], flush=True)


def main():
    require(bpy.app.background and not bpy.context.preferences.filepaths.use_scripts_auto_execute,
            "Use Blender in background mode with --disable-autoexec.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "downloads")
    catalog = load("catalog.json")
    parser.add_argument("--sets", nargs="+", choices=[p["id"][:2] for p in catalog["packages"]])
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    items = [x for x in catalog["models"] if not args.sets or x["package"][:2] in args.sets]
    for item in items:
        inspect_file(item, args.root.resolve())
    print(f"Verified {len(items)} Blender files in Blender {bpy.app.version_string}", flush=True)


if __name__ == "__main__":
    main()
