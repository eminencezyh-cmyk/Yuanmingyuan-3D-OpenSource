#!/usr/bin/env python3
"""Build a self-contained, bilingual HTML viewer from the repository's images."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent


def as_data(path):
    image = (ROOT / path).resolve()
    if not image.is_relative_to((ROOT / "images").resolve()) or image.suffix != ".jpg":
        raise ValueError("Expected a local project JPEG")
    return "data:image/jpeg;base64," + base64.b64encode(image.read_bytes()).decode("ascii")


def read(name):
    return json.loads((ROOT / "docs" / name).read_text(encoding="utf8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "Yuanmingyuan-Atlas.html")
    dest = parser.parse_args().output
    if dest.suffix.lower() != ".html" or dest.resolve() == (HERE / "atlas.template.html").resolve():
        parser.error("Choose an .html output file separate from the template")
    catalog = read("catalog.json")
    previews = read("preview-frames.json")
    frames = {r["id"]: r for r in previews}
    if len(previews) != len(frames):
        raise ValueError("Duplicate preview ID")
    for item in catalog["models"]:
        shot = frames.pop(item["id"])
        if item["file"] != shot["file"] or item["package"] != shot["package"]:
            raise ValueError("Preview does not match its model")
        item["img"] = as_data(shot["image"])
        item["frame"] = shot["frame"]
        item["view"] = shot["scene"]
        if shot.get("camera"):
            item["preview_camera"] = shot["camera"]
            item["fit"] = "tall" if shot["height"] > shot["width"] else "wide"
    if frames:
        raise ValueError("Unmatched preview")
    catalog["cover"] = as_data("images/haiyantang.jpg")
    text = json.dumps(catalog, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    template = (HERE / "atlas.template.html").read_text(encoding="utf-8-sig")
    if template.count("{{CATALOG_JSON}}") != 1:
        raise ValueError("Missing template data slot")
    output = template.replace("{{CATALOG_JSON}}", text)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(output.encode("utf8"))
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    dest.with_suffix(".sha256").write_bytes(f"{digest}  {dest.name}\n".encode("utf8"))
    print(f"Built {dest} with {len(catalog['models'])} images. SHA-256 {digest}")


if __name__ == "__main__":
    main()
