"""
flatten_folders.py

Moves every file from each subfolder of the script's directory into the
script's directory, then deletes any subfolders that become empty.

Usage:
    python flatten_folders.py            # do it for real
    python flatten_folders.py --dry-run  # just print what would happen

Behavior:
- Recurses into nested subfolders (files at any depth are moved up).
- If a destination filename already exists in the script's directory,
  the moved file is renamed with a numeric suffix, e.g. "image (1).png".
- After moving files, every subfolder that is empty is deleted
  (deepest first). The script itself and the script's directory
  are never touched.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def unique_destination(
    dest_dir: Path, filename: str, reserved: set[Path]
) -> Path:
    """Return a path inside dest_dir that does not yet exist.

    `reserved` is a set of paths already planned for use in this run; it
    lets dry-run mode predict collisions without actually creating files.
    If the chosen filename is taken, append " (1)", " (2)", ... before
    the file extension until we find a free name.
    """

    def taken(p: Path) -> bool:
        return p.exists() or p in reserved

    candidate = dest_dir / filename
    if not taken(candidate):
        return candidate

    stem = candidate.stem
    suffix = candidate.suffix
    counter = 1
    while True:
        candidate = dest_dir / f"{stem} ({counter}){suffix}"
        if not taken(candidate):
            return candidate
        counter += 1


def move_files(root: Path, script_path: Path, dry_run: bool) -> int:
    """Move every file under each subfolder of `root` into `root`.

    Returns the number of files moved (or that would be moved in dry-run).
    """
    moved = 0
    reserved: set[Path] = set()
    for sub in sorted(p for p in root.iterdir() if p.is_dir()):
        # Walk the subtree and move every file up to `root`.
        for file_path in sorted(sub.rglob("*")):
            if not file_path.is_file():
                continue
            if file_path.resolve() == script_path.resolve():
                # Defensive: never move the script itself.
                continue

            dest = unique_destination(root, file_path.name, reserved)
            print(f"MOVE  {file_path}  ->  {dest}")
            if dry_run:
                reserved.add(dest)
            else:
                shutil.move(str(file_path), str(dest))
            moved += 1
    return moved


def remove_empty_dirs(root: Path, dry_run: bool) -> int:
    """Delete every empty subfolder of `root` (deepest first).

    Returns the number of folders deleted (or that would be deleted).
    """
    removed = 0
    # Collect all subdirectories, deepest first.
    all_dirs: list[Path] = []
    for sub in root.iterdir():
        if sub.is_dir():
            all_dirs.extend(p for p in sub.rglob("*") if p.is_dir())
            all_dirs.append(sub)

    all_dirs.sort(key=lambda p: len(p.parts), reverse=True)

    for d in all_dirs:
        try:
            is_empty = not any(d.iterdir())
        except FileNotFoundError:
            continue
        if is_empty:
            print(f"RMDIR {d}")
            if not dry_run:
                d.rmdir()
            removed += 1
    return removed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would happen without changing anything.",
    )
    args = parser.parse_args()

    script_path = Path(__file__).resolve()
    root = script_path.parent
    print(f"Working in: {root}")
    if args.dry_run:
        print("(dry-run mode — no files will be moved or deleted)")

    moved = move_files(root, script_path, args.dry_run)
    removed = remove_empty_dirs(root, args.dry_run)

    print()
    print(f"Files moved:    {moved}")
    print(f"Folders removed: {removed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
