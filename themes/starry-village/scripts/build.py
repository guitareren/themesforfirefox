#!/usr/bin/env python3
"""Validate theme/manifest.json and package theme/ into a Firefox .xpi archive."""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
THEME_DIR = ROOT_DIR / "theme"
DIST_DIR = ROOT_DIR / "dist"
OUTPUT_XPI = DIST_DIR / "starry-village-firefox.xpi"

EXCLUDED_NAMES = {".DS_Store", "Thumbs.db"}

VALID_ALIGNMENTS = {
    "bottom",
    "center",
    "left",
    "right",
    "top",
    "center bottom",
    "center center",
    "center top",
    "left bottom",
    "left center",
    "left top",
    "right bottom",
    "right center",
    "right top",
}
VALID_TILINGS = {"no-repeat", "repeat", "repeat-x", "repeat-y"}


def validate_manifest(manifest_path: Path) -> dict:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")

    data = json.loads(manifest_path.read_text(encoding="utf-8"))

    required_top_keys = ("manifest_version", "name", "version", "theme")
    missing = [k for k in required_top_keys if k not in data]
    if missing:
        raise ValueError(f"manifest.json is missing required keys: {', '.join(missing)}")

    if data["manifest_version"] != 2:
        raise ValueError(f"Expected manifest_version 2, got {data['manifest_version']!r}")

    theme_obj = data.get("theme", {})
    theme_images = theme_obj.get("images", {})
    theme_props = theme_obj.get("properties", {})

    # Verify referenced theme images (both single string paths and additional_backgrounds list)
    for key, val in theme_images.items():
        if isinstance(val, str):
            target = THEME_DIR / val
            if not target.is_file():
                raise FileNotFoundError(f"Manifest theme.images.{key} not found: {target}")
        elif isinstance(val, list):
            for idx, rel_path in enumerate(val):
                if not isinstance(rel_path, str):
                    raise ValueError(f"Manifest theme.images.{key}[{idx}] must be a string")
                target = THEME_DIR / rel_path
                if not target.is_file():
                    raise FileNotFoundError(
                        f"Manifest theme.images.{key}[{idx}] not found: {target}"
                    )
        else:
            raise ValueError(f"Unexpected type for theme.images.{key}: {type(val).__name__}")

    # Verify additional_backgrounds alignment and tiling arrays match image count
    add_bgs = theme_images.get("additional_backgrounds", [])
    if add_bgs:
        alignments = theme_props.get("additional_backgrounds_alignment")
        if alignments is not None:
            if len(alignments) != len(add_bgs):
                raise ValueError(
                    f"additional_backgrounds_alignment length ({len(alignments)}) "
                    f"!= additional_backgrounds length ({len(add_bgs)})"
                )
            for val in alignments:
                if val not in VALID_ALIGNMENTS:
                    raise ValueError(f"Invalid additional_backgrounds_alignment value: {val!r}")

        tilings = theme_props.get("additional_backgrounds_tiling")
        if tilings is not None:
            if len(tilings) != len(add_bgs):
                raise ValueError(
                    f"additional_backgrounds_tiling length ({len(tilings)}) "
                    f"!= additional_backgrounds length ({len(add_bgs)})"
                )
            for val in tilings:
                if val not in VALID_TILINGS:
                    raise ValueError(f"Invalid additional_backgrounds_tiling value: {val!r}")

    # Verify referenced icons exist
    for size, rel_path in data.get("icons", {}).items():
        target = THEME_DIR / rel_path
        if not target.is_file():
            raise FileNotFoundError(f"Manifest icons.{size} not found: {target}")

    return data


def build_xpi() -> Path:
    manifest_path = THEME_DIR / "manifest.json"
    manifest = validate_manifest(manifest_path)

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    if OUTPUT_XPI.exists():
        OUTPUT_XPI.unlink()

    files_to_pack = sorted(
        p
        for p in THEME_DIR.rglob("*")
        if p.is_file() and p.name not in EXCLUDED_NAMES and not p.name.endswith(".svg")
    )

    with zipfile.ZipFile(
        OUTPUT_XPI, mode="w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as zf:
        for file_path in files_to_pack:
            arcname = file_path.relative_to(THEME_DIR).as_posix()
            zf.write(file_path, arcname=arcname)

    print(f"Validated: {manifest['name']} v{manifest['version']} (MV{manifest['manifest_version']})")
    print(f"Built XPI: {OUTPUT_XPI} ({OUTPUT_XPI.stat().st_size:,} bytes)")
    print("Archive contents:")
    with zipfile.ZipFile(OUTPUT_XPI, mode="r") as zf:
        for info in zf.infolist():
            print(f"  - {info.filename:<32} {info.file_size:>8,} bytes")

    return OUTPUT_XPI


def main() -> int:
    try:
        build_xpi()
    except Exception as exc:
        print(f"Build failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
