#!/usr/bin/env python3
"""Rename ebook files to a consistent lowercase, underscore naming pattern.

Example:
    My Book Title.PDF -> my_book_title.pdf
"""

from __future__ import annotations

import argparse
from pathlib import Path

EBOOK_EXTENSIONS = {
    ".pdf",
    ".epub",
    ".mobi",
    ".azw",
    ".azw3",
    ".djvu",
    ".fb2",
    ".txt",
    ".rtf",
    ".doc",
    ".docx",
}


def normalized_name(path: Path) -> str:
    stem = "_".join(path.stem.lower().split())
    suffix = path.suffix.lower()
    return f"{stem}{suffix}"


def unique_target(directory: Path, base_name: str) -> Path:
    target = directory / base_name
    if not target.exists():
        return target

    stem = Path(base_name).stem
    suffix = Path(base_name).suffix
    index = 1
    while True:
        candidate = directory / f"{stem}_{index}{suffix}"
        if not candidate.exists():
            return candidate
        index += 1


def rename_ebooks(folder: Path, recursive: bool, dry_run: bool) -> None:
    if not folder.exists():
        raise ValueError(f"Path does not exist: {folder}")

    if folder.is_file():
        iterator = (folder,)
    elif folder.is_dir():
        iterator = folder.rglob("*") if recursive else folder.iterdir()
    else:
        raise ValueError(f"Invalid path: {folder}")
    renamed = 0

    for path in iterator:
        if not path.is_file() or path.suffix.lower() not in EBOOK_EXTENSIONS:
            continue

        new_name = normalized_name(path)
        if path.name == new_name:
            continue

        destination = unique_target(path.parent, new_name)
        action = f"{path.name} -> {destination.name}"

        if dry_run:
            print(f"[DRY RUN] {action}")
        else:
            path.rename(destination)
            print(action)
        renamed += 1

    if dry_run:
        print(f"\nDry run complete. {renamed} file(s) would be renamed.")
    else:
        print(f"\nDone. Renamed {renamed} file(s).")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Rename ebook files to lowercase, underscore-separated names. "
            "Accepts a directory or a single file path."
        )
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=str(Path.home() / "library"),
        help="Target directory or file (default: ~/library)",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Rename files in subdirectories too.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would change without renaming files.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    rename_ebooks(Path(args.path).expanduser(), args.recursive, args.dry_run)


if __name__ == "__main__":
    main()
