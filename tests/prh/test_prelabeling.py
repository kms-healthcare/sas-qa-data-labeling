"""Tests for SAM2/SAM3 pre-labeling stage of the PRH pipeline.

Validates that AI-generated pre-labels have sufficient quality
for human annotators to review and correct in CVAT.

Output format: Datumaro 1.0 JSON.
"""

import json
from pathlib import Path

import pytest

from tests.common.datumaro_validator import (
    build_label_map,
    polygon_area,
    validate_polygon,
)


@pytest.mark.smoke
@pytest.mark.prh
class TestPrelabelingOutput:
    """Validate pre-labeling output format and basic quality."""

    def test_prelabel_file_exists(self, datumaro_export_path: Path):
        """Pre-labeling output Datumaro JSON file should exist."""
        assert datumaro_export_path.exists(), (
            f"Pre-label Datumaro export not found at {datumaro_export_path}"
        )

    def test_prelabel_valid_json(self, datumaro_export_path: Path):
        """Pre-labeling output should be valid JSON."""
        with open(datumaro_export_path) as f:
            data = json.load(f)
        assert isinstance(data, dict), "Datumaro data should be a JSON object"

    def test_prelabel_has_annotations(self, datumaro_export_path: Path):
        """Pre-labeling should produce at least some annotations."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        total_annotations = sum(
            len(item.get("annotations", []))
            for item in data.get("items", [])
        )
        assert total_annotations > 0, (
            "Pre-labeling produced zero annotations. "
            "Check SAM2/SAM3 model and input frames."
        )

    def test_prelabel_covers_items(self, datumaro_export_path: Path):
        """Most items should have at least one pre-label annotation."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        total_items = len(data.get("items", []))
        if total_items == 0:
            pytest.skip("No items in Datumaro export")

        annotated = sum(
            1 for item in data["items"] if len(item.get("annotations", [])) > 0
        )
        coverage = annotated / total_items

        assert coverage >= 0.50, (
            f"Pre-labeling coverage is {coverage:.1%} "
            f"({annotated}/{total_items} items). "
            "Expected ≥50%."
        )


@pytest.mark.critical
@pytest.mark.prh
class TestPrelabelingQuality:
    """Validate pre-label quality for PRH-specific requirements."""

    def test_prh_classes_present(
        self, datumaro_export_path: Path, prh_classes: list[str]
    ):
        """Pre-labels should include at least some PRH-relevant classes."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        label_map = build_label_map(data)
        category_names = set(label_map.values())
        present_classes = category_names & set(prh_classes)

        assert len(present_classes) >= 1, (
            f"No PRH classes found in pre-labels. "
            f"Found categories: {category_names}. "
            f"Expected at least one of: {prh_classes}"
        )

    def test_polygon_annotations_valid(self, datumaro_export_path: Path):
        """All polygon annotations should have valid coordinates."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        invalid_annotations = []

        for item in data.get("items", []):
            h, w = item["image"]["size"]
            if w == 0 or h == 0:
                continue

            for ann in item.get("annotations", []):
                if ann["type"] != "polygon":
                    continue

                points = ann.get("points", [])

                if len(points) % 2 != 0:
                    invalid_annotations.append(
                        f"item={item['id']}: odd number of coordinates ({len(points)})"
                    )
                    continue

                if len(points) < 6:
                    invalid_annotations.append(
                        f"item={item['id']}: too few vertices ({len(points) // 2})"
                    )
                    continue

                xs = points[0::2]
                ys = points[1::2]
                if any(x < 0 or x > w for x in xs) or any(
                    y < 0 or y > h for y in ys
                ):
                    invalid_annotations.append(
                        f"item={item['id']}: coordinates out of bounds"
                    )

        assert len(invalid_annotations) == 0, (
            f"{len(invalid_annotations)} invalid polygon annotations: "
            f"{invalid_annotations[:10]}"
        )

    def test_no_empty_masks(self, datumaro_export_path: Path):
        """Polygon annotations should not have zero-area masks."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        zero_area = []
        for item in data.get("items", []):
            for ann in item.get("annotations", []):
                if ann["type"] != "polygon":
                    continue
                area = polygon_area(ann.get("points", []))
                if area <= 0:
                    zero_area.append(f"item={item['id']}")

        assert len(zero_area) == 0, (
            f"{len(zero_area)} annotations have zero or negative area: "
            f"{zero_area[:10]}"
        )

    def test_mask_sizes_reasonable(self, datumaro_export_path: Path):
        """Mask areas should be reasonable relative to image size."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        oversized = []
        total_polygons = 0

        for item in data.get("items", []):
            h, w = item["image"]["size"]
            img_area = h * w
            if img_area == 0:
                continue

            for ann in item.get("annotations", []):
                if ann["type"] != "polygon":
                    continue
                total_polygons += 1
                ann_area = polygon_area(ann.get("points", []))
                ratio = ann_area / img_area if img_area > 0 else 0

                if ratio > 0.80:
                    oversized.append(
                        f"item={item['id']}: {ratio:.1%} of image"
                    )

        max_oversized = max(1, int(total_polygons * 0.05))
        assert len(oversized) <= max_oversized, (
            f"{len(oversized)} annotations cover >80% of their image: "
            f"{oversized[:5]}"
        )
