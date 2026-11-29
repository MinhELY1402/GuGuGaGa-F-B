"""Check Vietnamese food ImageFolder splits without loading a model."""

import argparse
import json
from pathlib import Path

from food_labels import CLASSES

SPLITS = ("train", "val", "test")


def audit_dataset(root, splits=SPLITS):
    report = {"splits": {}, "issues": []}
    for split in splits:
        directory = root / split
        counts = {}
        report["splits"][split] = counts
        if not directory.is_dir():
            report["issues"].append({"type": "missing_split", "path": split})
            continue

        found = {path.name for path in directory.iterdir() if path.is_dir()}
        for label in sorted(set(CLASSES) - found):
            report["issues"].append({"type": "missing_class", "path": f"{split}/{label}"})
        for label in sorted(found - set(CLASSES)):
            report["issues"].append({"type": "unexpected_class", "path": f"{split}/{label}"})
        report["splits"][split] = {"classes_present": len(found)}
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
