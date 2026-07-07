#!/usr/bin/env python3
"""
Convert YOLO-format labels to Proposal Generator format (class=0 for all objects).

Usage:
    python scripts/convert_labels.py --dir datasets/drone-bird/labels/train
    python scripts/convert_labels.py --dir datasets/drone-bird/labels/val
"""
import argparse
import os
from pathlib import Path


def convert_labels(label_dir, backup=False):
    """Rewrite all .txt label files so every line starts with '0' (object) instead of original class ID."""
    label_dir = Path(label_dir)
    if not label_dir.exists():
        print(f"[ERROR] Directory not found: {label_dir}")
        return

    txt_files = sorted(label_dir.glob("*.txt"))
    if not txt_files:
        print(f"[WARN] No .txt files found in {label_dir}")
        return

    for label_path in txt_files:
        with open(label_path, "r") as f:
            lines = f.readlines()

        new_lines = []
        modified = False
        for line in lines:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 5:
                continue  # skip malformed lines

            # Original: class x_center y_center width height
            # Proposal:  0      x_center y_center width height
            if parts[0] != "0":
                modified = True
            new_lines.append("0 " + " ".join(parts[1:5]) + "\n")

        if modified and backup:
            # Create a .bak backup
            bak_path = label_path.with_suffix(".txt.bak")
            label_path.rename(bak_path)
            print(f"  [BACKUP] {label_path.name} → {bak_path.name}")

        with open(label_path, "w") as f:
            f.writelines(new_lines)

        n_objs = len(new_lines)
        status = "MODIFIED" if modified else "unchanged"
        print(f"  {status:>10}  {label_path.name}  ({n_objs} objects)")

    print(f"\nDone. Processed {len(txt_files)} files in {label_dir}")


def check_labels(label_dir):
    """Verify that all labels in a directory use class=0."""
    label_dir = Path(label_dir)
    issues = 0
    for label_path in sorted(label_dir.glob("*.txt")):
        with open(label_path, "r") as f:
            for line in f:
                parts = line.strip().split()
                if parts and parts[0] != "0":
                    print(f"  [ISSUE] {label_path.name}: class={parts[0]}, expected 0")
                    issues += 1
    if issues == 0:
        print(f"[OK] All labels in {label_dir} use class=0")
    else:
        print(f"[WARN] {issues} lines with non-zero class found")


def main():
    parser = argparse.ArgumentParser(description="Convert YOLO labels to Proposal Generator format")
    parser.add_argument("--dir", required=True, help="Label directory containing .txt files")
    parser.add_argument("--backup", action="store_true", help="Create .bak backups before modifying")
    parser.add_argument("--check", action="store_true", help="Only check labels, don't modify")
    args = parser.parse_args()

    if args.check:
        check_labels(args.dir)
    else:
        convert_labels(args.dir, backup=args.backup)


if __name__ == "__main__":
    main()
