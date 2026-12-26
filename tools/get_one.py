#!/usr/bin/env python3
"""Retrieve specific Blender files from the uncompressed release ZIPs by HTTP range."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.request import Request, urlopen

from get_models import BLOCK, ROOT, catalog, download_url, hash_file


def plan():
    index = json.loads((ROOT / "docs" / "byte-ranges.json").read_text(encoding="utf8"))
    files = {}
    require(index["version"] == "v1.1.0", "Use the matching range index")
    for group, models in catalog().values():
        for item in models:
            entry = index["models"][str(item["id"])]
            require(entry["filename"] == group["filename"], "Mismatched package")
            require(entry["archive_bytes"] == group["bytes"], "Archive length mismatch")
            start, length = entry["offset"], item["bytes"]
            require(0 <= start < start + length <= group["bytes"], "Invalid range")
            files[item["id"]] = (item, entry)
    return files


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inspect(item):
    print(f"{item['id']:02}  {item['package'][:2]}  {item['bytes'] / BLOCK:6.1f} MiB  "
          f"{item['zh']} / {item['en']}  {item['file']}")


def selected(ids, files):
    done = set()

    def visit(number):
        if number in done:
            return
        done.add(number)
        item, _ = files[number]
        for lib in item["linked_blend"]:
            relative = Path(item["file"]).parent / lib.removeprefix("//")
            match = [i for i, (other, _) in files.items()
                     if other["package"] == item["package"] and other["file"] == relative.as_posix()]
            require(len(match) == 1, "Cannot resolve the linked library")
            yield from visit(match[0])
        yield files[number]

    for number in ids:
        yield from visit(number)


def retrieve(item, position, dest, local):
    package = dest / item["package"]
    path = (package / item["file"]).resolve()
    require(package.resolve().is_relative_to(dest) and path.is_relative_to(package.resolve()),
            "Path is outside the selected folder")
    if path.exists():
        require(path.is_file() and hash_file(path) == item["sha256"], f"Existing file differs: {path}")
        print("Already verified", path)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    length, start, total = item["bytes"], position["offset"], position["archive_bytes"]
    end = start + length - 1
    archive = position["filename"]
    print(f"Reading {item['file']} ({length/BLOCK:.1f} MiB)", flush=True)
    request = Request(download_url(archive), headers={"User-Agent": "Yuanmingyuan-3D/1.1",
                                              "Range": f"bytes={start}-{end}",
                                              "Accept-Encoding": "identity"})
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        part = Path(tmp) / "model.partial"
        digest = hashlib.sha256()
        with ((local / archive).open("rb") if local else urlopen(request, timeout=180)) as source:
            if local:
                require((local / archive).stat().st_size == total, "Wrong local ZIP length")
                source.seek(start)
            else:
                require(source.status == 206 and source.headers.get("Content-Range") == f"bytes {start}-{end}/{total}",
                        f"Partial requests are unavailable. Use get_models.py {item['package'][:2]} instead.")
            with part.open("xb") as out:
                remaining = length
                while remaining:
                    chunk = source.read(min(remaining, BLOCK))
                    require(chunk, "Transfer ended early. Retry this file.")
                    digest.update(chunk)
                    out.write(chunk)
                    remaining -= len(chunk)
        require(digest.hexdigest() == item["sha256"], "Unexpected file hash, leaving output unchanged")
        require(not path.exists(), "The target was created by another process")
        part.rename(path)
    for name in ("LICENSE-MODELS.md", "ATTRIBUTION.md"):
        if not (package / name).exists():
            shutil.copyfile(ROOT / name, package / name)
    print("SHA-256 OK", path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="*", type=int, help="File numbers from --list, e.g. 12 57")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--find", help="Search Chinese or English labels and file names")
    parser.add_argument("--dest", type=Path, default=ROOT / "downloads" / "selected")
    parser.add_argument("--local", type=Path, help="Read from a folder of release ZIPs without network")
    args = parser.parse_args()
    files = plan()
    if args.list or args.find or not args.models:
        print("ID  Set       Size  Subject / Path")
        term = (args.find or "").casefold()
        for number in sorted(files):
            item, _ = files[number]
            if term in " ".join(item[k] for k in ("zh", "en", "file")).casefold():
                inspect(item)
        return
    if not all(number in files for number in args.models):
        parser.error("Choose model numbers from 1 through 64. Use --list to find them.")
    for item, position in selected(args.models, files):
        retrieve(item, position, args.dest.resolve(), args.local)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as err:
        sys.exit(str(err))
