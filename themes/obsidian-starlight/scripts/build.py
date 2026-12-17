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
OUTPUT_XPI = DIST_DIR / "obsidian-starlight-firefox.xpi"

EXCLUDED_NAMES = {".DS_Store", "Thumbs.db"}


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

    # Verify referenced theme images exist
    theme_images = data.get("theme", {}).get("images", {})
    for key, rel_path in theme_images.items():
        if isinstance(rel_path, str):
            target = THEME_DIR / rel_path
            if not target.is_file():
                raise FileNotFoundError(f"Manifest theme.images.{key} not found: {target}")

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

    # Note: SVG source stays in theme/images/header.svg for reference/editing,
    # while the .xpi packages runtime files (manifest.json, PNGs).
    with zipfile.ZipFile(OUTPUT_XPI, mode="w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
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
