"""Look up one of the 24 edits or translate frame numbers in either direction."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read_shots():
    data = json.loads((ROOT / "docs/dashuifa/shots.json").read_text(encoding="utf8"))
    shots = data["shots"]
    if data["fps"] != 60 or data["frames"] != 3840 or len(shots) != 24:
        raise ValueError("Unexpected timeline")
    spans = []
    for index, row in enumerate(shots, 1):
        if row["shot"] != index:
            raise ValueError("Unsorted shots")
        a, b = row["edit_first"], row["edit_last"]
        c, d = row["source_first"], row["source_last"]
        if a != len(spans) + 1 or b < a or d - c != b - a or not c <= row["preview_frame"] <= d:
            raise ValueError(f"Inconsistent shot {index}")
        spans.extend(range(c, d + 1))
    if sorted(spans) != list(range(1, data["frames"] + 1)):
        raise ValueError("Repeated or missing source frames")
    return shots


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--shot", type=int, help="Shot number, 1 to 24")
    group.add_argument("--frame", type=int, help="Edited frame, 1 to 3840")
    group.add_argument("--source", type=int, help="Blender frame, 1 to 3840")
    args = parser.parse_args()
    for row in read_shots():
        n = row["shot"]
        a, b = row["edit_first"], row["edit_last"]
        c, d = row["source_first"], row["source_last"]
        if args.frame is not None:
            if not a <= args.frame <= b:
                continue
            a = b = args.frame
            c = d = c + a - row["edit_first"]
        elif args.source is not None:
            if not c <= args.source <= d:
                continue
            c = d = args.source
            a = b = a + c - row["source_first"]
        elif args.shot is not None and args.shot != n:
            continue
        edit = str(a) if a == b else f"{a}-{b}"
        source = str(c) if c == d else f"{c}-{d}"
        print(f"{n:02}  Edit {edit:>9}  Blender {source:>9}  {row['camera']} / {row['en']}")
        if any(v is not None for v in vars(args).values()):
            return
    if any(v is not None for v in vars(args).values()):
        parser.error("Select a shot from 1 through 24 or a frame from 1 through 3840.")


if __name__ == "__main__":
    main()
