"""Test data loading utilities for PRH annotation and model testing."""

from __future__ import annotations

import json
from pathlib import Path

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp"}

PRH_CLASSES = [
    "forklift-with-roll",
    "forklift-no-roll",
    "clamp-mask",
    "roll-mask",
    "clamp-2-arm",
    "clamp-3-arm",
    "blurry_skip",
    "roll-keypoints",
]


def load_datumaro_annotations(path: Path) -> dict:
    """Load and return a Datumaro 1.0 JSON annotation file."""
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_golden_test_set(golden_dir: Path) -> tuple[list[Path], dict]:
    """Load golden test set images and their annotations.

    Expects *golden_dir* to contain image files and a single
    ``annotations.json`` in Datumaro 1.0 format.

    Returns (image_paths, datumaro_annotations).
    """
    image_paths = sorted(
        p for p in golden_dir.iterdir() if p.suffix.lower() in IMAGE_EXTENSIONS
    )
    annotation_file = golden_dir / "annotations.json"
    annotations = load_datumaro_annotations(annotation_file)
    return image_paths, annotations


def get_prh_classes() -> list[str]:
    """Return the 8 PRH label classes."""
    return list(PRH_CLASSES)


def count_frames_in_directory(frames_dir: Path) -> int:
    """Count image files in a directory (non-recursive)."""
    return sum(
        1 for p in frames_dir.iterdir() if p.suffix.lower() in IMAGE_EXTENSIONS
    )
