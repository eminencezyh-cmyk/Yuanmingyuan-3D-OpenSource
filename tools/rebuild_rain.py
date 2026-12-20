"""Rebuild the rain master from an extracted, unmodified early study.

Run with standard Python 3.10+ and Blender 5.3.1. This tool never downloads
files, edits the base .blend or runs embedded Blender scripts.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
RAIN = ROOT / "source" / "Haiyantang-Rain60"
SRC = RAIN / "src"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="07-early-studies/Haiyantang-Rain/Rain.blend")
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "rain")
    parser.add_argument("--blender", default="blender", help="Blender executable")
    parser.add_argument("--threads", type=int, default=6)
    parser.add_argument("--resample-drops", action="store_true",
                        help="Recompute the positions of droplets after editing a head")
    parser.add_argument("--resume", action="store_true", help="Reuse completed local stages")
    args = parser.parse_args()
    config = load(RAIN / "stages.json")
    base = args.base.resolve()
    if not base.is_file() or sha256(base) != config["base_sha256"]:
        parser.error("Use the unmodified Rain.blend from 07-early-studies.zip")
    for file, expected in load(RAIN / "input-files.json").items():
        asset = (ROOT / file).resolve()
        if not asset.is_relative_to(RAIN.resolve()) or not asset.is_file() or sha256(asset) != expected:
            parser.error(f"Extract rain-inputs.zip in the repository root. Check {file}")
    if args.threads < 1:
        parser.error("Use at least one thread")
    out = args.out.resolve()
    if out in base.parents or out.is_relative_to(RAIN):
        parser.error("Use an output folder separate from your inputs and scripts")
    out.mkdir(parents=True, exist_ok=True)
    batches = [[]] + config["steps"]
    start = time.monotonic()
    for number, batch in enumerate(batches):
        print(f"[{number + 1}/{len(batches)}] {' '.join(batch) or 'Retime, cameras, rain and rockery'}", flush=True)
        dest = out / f"{number:02d}"
        target = dest / "Rain60.blend"
        report = dest / "docs" / "build.json"
        if target.exists() or report.exists():
            if not args.resume or not (target.is_file() and report.is_file()):
                parser.error(f"Use a new output directory or --resume. Existing stage {dest}")
            state = load(report)
            if state["sha256"] != sha256(target) or state["source_sha256"] != config["base_sha256"]:
                parser.error(f"Checksum mismatch at {dest}. Choose another --out directory.")
            mode = "resampled" if args.resample_drops else "reference"
            if state.get("bead_mode", mode) != mode:
                parser.error("Choose a fresh --out when changing droplet mode")
            if [p["module"] for p in state.get("passes", [])] != sum(config["steps"][:number], []):
                parser.error(f"Stage order mismatch in {dest}")
        else:
            command = [args.blender, "-b", "--factory-startup", "--disable-autoexec",
                       "-t", str(args.threads), str(base), "--python-exit-code", "1", "-P"]
            if number:
                command.extend([str(SRC / "refine.py"), "--", "--dest", str(dest),
                                "--media", str(RAIN), "--stages", *batch])
            else:
                command.extend([str(SRC / "prepare60.py"), "--", "--root", str(dest),
                                "--media", str(RAIN), "--details", "--jets"])
            if args.resample_drops and "wetcast" in batch:
                command.append("--resample-drops")
            subprocess.run(command, cwd=ROOT, check=True)
            if not target.is_file() or not report.is_file() or load(report)["sha256"] != sha256(target):
                raise RuntimeError(f"Blender did not produce a verified stage at {dest}")
        base = target
    result = load(report)
    if result["objects"] != 6013 or result["frames"] != 3000 or result["fps"] != 60:
        raise RuntimeError("Unexpected object count or timeline")
    print(f"Ready in {time.monotonic()-start:.1f} s\n{base}")


if __name__ == "__main__":
    main()
