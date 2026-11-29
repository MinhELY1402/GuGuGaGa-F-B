"""Check Vietnamese food ImageFolder splits without loading a model."""

import argparse
import json
import os
from pathlib import Path

from PIL import Image

from food_labels import CLASSES

SPLITS = ("train", "val", "test")
# Match the extensions supported by torchvision.datasets.ImageFolder.
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".ppm", ".bmp", ".pgm", ".tif", ".tiff", ".webp"}


def image_paths(directory):
    for folder, folders, files in os.walk(directory):
        base = Path(folder)
        folders.sort()
        for name in sorted(files):
            path = base / name
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
                yield path


def audit_dataset(root, splits=SPLITS):
    report = {"splits": {}, "issues": []}
    for split in splits:
        directory = root / split
        counts = {}
        report["splits"][split] = {"images_per_class": counts}
        if not directory.is_dir():
            report["issues"].append({"type": "missing_split", "path": split})
            continue

        found = {path.name for path in directory.iterdir() if path.is_dir()}
        for label in sorted(set(CLASSES) - found):
            report["issues"].append({"type": "missing_class", "path": f"{split}/{label}"})
        for label in sorted(found - set(CLASSES)):
            report["issues"].append({"type": "unexpected_class", "path": f"{split}/{label}"})
        for label in sorted(found):
            counts[label] = 0
            for path in image_paths(directory / label):
                counts[label] += 1
                try:
                    with Image.open(path) as image:
                        image.load()
                except (OSError, ValueError, Image.DecompressionBombError):
                    report["issues"].append({
                        "type": "unreadable_image", "path": path.relative_to(root).as_posix(),
                    })
            if not counts[label]:
                report["issues"].append({"type": "empty_class", "path": f"{split}/{label}"})
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    if not args.data_dir.is_dir():
        parser.error(f"Dataset directory does not exist: {args.data_dir}")
    report = audit_dataset(args.data_dir)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
