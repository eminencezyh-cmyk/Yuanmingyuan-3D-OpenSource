#!/usr/bin/env python3
"""Download, verify and optionally unpack Blender model archives."""
import argparse
from contextlib import nullcontext
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "https://github.com/eminencezyh-cmyk/Yuanmingyuan-3D-OpenSource"
BLOCK = 1024 * 1024
SIMPLE_FILES = {"ATTRIBUTION.md", "LICENSE-MODELS.md", "README.md", "SHA256SUMS.txt"}


def download_url(name):
    # Each package remains on the release that first shipped its bytes.
    version = {
        "08-dashuifa-dawn.zip": "v1.1.0",
        "09-xianfashan.zip": "v1.2.0",
        "10-yangquelong.zip": "v1.3.0",
    }.get(name, "v1.0.0")
    return f"{PROJECT}/releases/download/{version}/{name}"


def stream_hash(stream):
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(BLOCK), b""):
        digest.update(block)
    return digest.hexdigest()


def hash_file(path):
    with path.open("rb") as src:
        return stream_hash(src)


def catalog(*, expected_version=None):
    path = ROOT / "docs" / "catalog.json"
    hashes = (ROOT / "docs" / "SHA256SUMS.txt").read_text(encoding="utf8").splitlines()
    expected = {line.split("  ", 1)[1]: line[:64] for line in hashes}
    if hash_file(path) != expected["catalog.json"]:
        raise ValueError("Catalog checksum changed. Use the original files from docs/.")
    data = json.loads(path.read_text(encoding="utf8"))
    if expected_version is not None and data["version"] != expected_version:
        raise ValueError("Use the range index from the same release as the catalog.")
    result = {}
    for package in data["packages"]:
        name = package["filename"]
        if name != package["id"] + ".zip" or name != Path(name).name or "\\" in name:
            raise ValueError("Invalid archive name")
        if expected[name] != package["sha256"] or package["url"] != download_url(name):
            raise ValueError("Inconsistent download metadata")
        key = package["id"][:2]
        models = [m for m in data["models"] if m["package"] == package["id"]]
        if len(models) != package["count"]:
            raise ValueError(f"{key} has an inconsistent file list")
        result[key] = (package, models)
    return result


def fetch(package, dest, offline):
    name = package["filename"]
    final = dest / name
    expected = package["bytes"]
    if final.is_symlink():
        raise ValueError(f"Refusing a symbolic link at {final}")
    if not final.exists():
        if offline:
            raise FileNotFoundError(final)
        part = final.with_suffix(".zip.part")
        if part.is_symlink():
            raise ValueError(f"Refusing a symbolic link at {part}")
        offset = part.stat().st_size if part.exists() else 0
        if offset > expected:
            raise ValueError(f"Unexpected partial download size at {part}")
        if offset < expected:
            req = Request(download_url(name), headers={"User-Agent": "Yuanmingyuan-3D/1.3"})
            if offset:
                req.add_header("Range", f"bytes={offset}-")
            print(f"Downloading {name} ({expected / BLOCK:.1f} MiB)", flush=True)
            with urlopen(req, timeout=180) as response:
                if response.status == 206:
                    header = response.headers.get("Content-Range", "")
                    if not header.startswith(f"bytes {offset}-"):
                        raise OSError("Server returned a different byte range")
                    mode = "ab"
                elif response.status == 200:
                    mode, offset = "wb", 0
                else:
                    raise OSError(f"Unexpected HTTP status {response.status}")
                written, reported = offset, -1
                with part.open(mode) as sink:
                    for block in iter(lambda: response.read(BLOCK), b""):
                        written += len(block)
                        if written > expected:
                            raise OSError(f"The response exceeded the expected size of {name}")
                        sink.write(block)
                        pct = int(100 * written / expected)
                        if pct // 10 > reported:
                            reported = pct // 10
                            print(f"  {pct}%", flush=True)
        if part.stat().st_size < expected:
            raise OSError(f"Incomplete file {part}. Run the same command to resume.")
        if hash_file(part) != package["sha256"]:
            raise ValueError(f"Checksum mismatch at {part}. Move this partial file aside before retrying.")
        part.rename(final)
    elif not final.is_file() or final.stat().st_size != expected or hash_file(final) != package["sha256"]:
        raise ValueError(f"Existing file differs from the release. Move it aside before retrying: {final}")
    print(f"SHA-256 OK  {name}")
    return final


def check_contents(path, package, models, extract):
    prefix = package["id"]
    expected = {f"{prefix}/{m['file']}": m for m in models}
    allowed = set(expected) | {f"{prefix}/{n}" for n in SIMPLE_FILES}
    target = path.parent / prefix
    if extract and (target.exists() or target.is_symlink()):
        raise FileExistsError(f"Extraction would replace {target}. Choose a fresh --dest.")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(allowed) or set(names) != allowed:
            raise ValueError(f"Unexpected ZIP contents in {path.name}")
        for name in names:
            p = PurePosixPath(name)
            if p.is_absolute() or ".." in p.parts or ":" in name or "\\" in name:
                raise ValueError("Invalid archive entry")
            record = expected.get(name)
            size = archive.getinfo(name).file_size
            if (record and record["bytes"] != size) or (not record and size > BLOCK):
                raise ValueError(f"Unexpected file size: {name}")
        with tempfile.TemporaryDirectory(dir=path.parent) if extract else nullcontext() as folder:
            for name in names:
                record = expected.get(name)
                with archive.open(name) as src:
                    if extract:
                        output = Path(folder) / name
                        output.parent.mkdir(parents=True, exist_ok=True)
                        with output.open("xb") as out:
                            shutil.copyfileobj(src, out, BLOCK)
                        actual = hash_file(output)
                    else:
                        actual = stream_hash(src)
                if record and actual != record["sha256"]:
                    raise ValueError(f"Model checksum mismatch: {name}")
            if extract:
                (Path(folder) / prefix).rename(target)
    print(f"Verified {len(models)} Blender files in {path.name}")
    if extract:
        print("Open", target / package["start"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sets", nargs="*", help="Archive numbers, such as 01 06, or all")
    parser.add_argument("--list", action="store_true", help="List packages without downloading")
    parser.add_argument("--dest", type=Path, default=ROOT / "downloads")
    parser.add_argument("--verify-only", action="store_true", help="Use local ZIPs only, with no network")
    parser.add_argument("--extract", action="store_true", help="Unpack after checking the release hashes")
    args = parser.parse_args()
    items = catalog()
    if args.list or not args.sets:
        for key, (package, models) in items.items():
            print(f"{key}  {package['bytes'] / BLOCK:7.1f} MiB   {len(models):2d}   {package['title']}")
        return 0
    keys = list(items) if args.sets == ["all"] else list(dict.fromkeys(k.zfill(2) for k in args.sets))
    if any(key not in items for key in keys):
        parser.error(f"Select {min(items)} through {max(items)}, or all")
    dest = args.dest.resolve()
    dest.mkdir(exist_ok=True, parents=True)
    failed = []
    for key in keys:
        try:
            pkg, models = items[key]
            archive = fetch(pkg, dest, args.verify_only)
            check_contents(archive, pkg, models, args.extract)
        except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, HTTPError, URLError) as err:
            print(f"{key}: {err}", file=sys.stderr)
            failed.append(key)
    if failed:
        print("Not verified:", *failed, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
