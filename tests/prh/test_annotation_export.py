"""Tests for CVAT annotation export (Datumaro 1.0 format) of the PRH pipeline.

Validates that exported annotations are schema-compliant, complete,
and have balanced class distribution for model training.

Annotation rules reference: requirements/CVAT_Labeling_Manual.md
"""

import json
from pathlib import Path

import pytest

from tests.common.datumaro_validator import (
    build_label_map,
    check_class_balance,
    get_class_distribution,
    polygon_area,
    validate_categories,
    validate_datumaro_schema,
    validate_polygon,
)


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

# Skeleton label -> expected keypoint count (from CVAT Labeling Manual §6)
SKELETON_POINT_COUNTS = {
    "roll-keypoints": 4,   # Top_Left, Top_Right, Bottom_Left, Bottom_Right
    "clamp-2-arm": 12,     # 8 arm pts + 4 pad/edge pts
    "clamp-3-arm": 16,     # 12 arm pts + 4 pad/edge pts
}

# Required attributes per forklift bbox class (from CVAT Labeling Manual §8)
FORKLIFT_BASE_ATTRS = {"clamp-type", "occlusion-level"}
FORKLIFT_WITH_ROLL_ATTRS = FORKLIFT_BASE_ATTRS | {
    "roll-count",
    "pads-centered-vertically",
    "pads-centered-horizontally",
    "clamp-roll-v-aligned",
    "floor-roll-v-aligned",
}


@pytest.mark.smoke
@pytest.mark.prh
class TestDatumSchemaCompliance:
    """Validate Datumaro 1.0 JSON export structure."""

    def test_datumaro_schema_valid(self, datumaro_export_path: Path):
        """Exported Datumaro JSON should have valid schema."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        errors = validate_datumaro_schema(data)
        assert len(errors) == 0, (
            f"Datumaro schema validation failed:\n" + "\n".join(errors)
        )

    def test_items_populated(self, datumaro_export_path: Path):
        """Datumaro export should contain item entries."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        items = data.get("items", [])
        assert len(items) > 0, "Datumaro export has no items"

        # Each item must have required fields
        for item in items[:10]:  # Spot check first 10
            assert "id" in item, f"Item missing 'id': {item}"
            assert "image" in item, f"Item missing 'image': {item.get('id')}"
            assert "path" in item["image"], f"Item image missing 'path': {item['id']}"
            assert "size" in item["image"], f"Item image missing 'size': {item['id']}"
            h, w = item["image"]["size"]
            assert h > 0 and w > 0, f"Invalid image size for {item['id']}: {item['image']['size']}"

    def test_annotations_present(self, datumaro_export_path: Path):
        """Datumaro export items should contain annotations."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        total_annotations = sum(
            len(item.get("annotations", []))
            for item in data.get("items", [])
        )
        assert total_annotations > 0, "Datumaro export has no annotations across all items"

        # Spot check annotation structure
        for item in data["items"][:10]:
            for ann in item.get("annotations", [])[:5]:
                assert "label_id" in ann, f"Annotation missing 'label_id' in item {item['id']}"
                assert "type" in ann, f"Annotation missing 'type' in item {item['id']}"


@pytest.mark.critical
@pytest.mark.prh
class TestPrhClassCompleteness:
    """Validate all PRH classes are present and balanced."""

    def test_all_prh_classes_present(self, datumaro_export_path: Path):
        """All 8 PRH top-level label classes must be in the export."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        errors = validate_categories(data, PRH_CLASSES)
        assert len(errors) == 0, (
            f"PRH class validation failed:\n" + "\n".join(errors)
        )

    def test_class_distribution(self, datumaro_export_path: Path):
        """Report class distribution for visibility."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        distribution = get_class_distribution(data)
        total = sum(distribution.values())

        print("\n--- PRH Class Distribution ---")
        for cls, count in sorted(distribution.items()):
            pct = (count / total * 100) if total > 0 else 0
            print(f"  {cls}: {count} ({pct:.1f}%)")
        print(f"  TOTAL: {total}")

        assert total > 0, "No annotations found in export"

    def test_class_balance_minimum(self, datumaro_export_path: Path):
        """No class should be below 5% of total annotations."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        distribution = get_class_distribution(data)
        errors = check_class_balance(distribution, min_ratio=0.05)

        assert len(errors) == 0, (
            f"Class balance check failed (min 5%):\n" + "\n".join(errors)
        )


@pytest.mark.critical
@pytest.mark.prh
class TestPolygonValidity:
    """Validate polygon annotations are geometrically correct."""

    def test_all_polygons_valid(self, datumaro_export_path: Path):
        """All polygon annotations should have valid geometry."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        label_map = build_label_map(data)
        all_errors = []

        for item in data.get("items", []):
            h, w = item["image"]["size"]
            for ann in item.get("annotations", []):
                if ann["type"] != "polygon":
                    continue
                errors = validate_polygon(ann["points"], w, h)
                for err in errors:
                    all_errors.append(f"item={item['id']}, label={label_map.get(ann['label_id'])}: {err}")

        assert len(all_errors) == 0, (
            f"{len(all_errors)} polygon errors found:\n"
            + "\n".join(all_errors[:20])
        )

    def test_polygon_areas_nonzero(self, datumaro_export_path: Path):
        """Polygon annotations should have non-zero area."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        label_map = build_label_map(data)
        zero_area = []

        for item in data.get("items", []):
            for ann in item.get("annotations", []):
                if ann["type"] != "polygon":
                    continue
                area = polygon_area(ann["points"])
                if area <= 0:
                    zero_area.append(
                        f"item={item['id']}, label={label_map.get(ann['label_id'])}"
                    )

        assert len(zero_area) == 0, (
            f"{len(zero_area)} polygons have zero area:\n"
            + "\n".join(zero_area[:10])
        )

    def test_annotation_label_references_valid(self, datumaro_export_path: Path):
        """All annotations should reference valid label_ids."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        label_map = build_label_map(data)
        invalid = []

        for item in data.get("items", []):
            for ann in item.get("annotations", []):
                if ann["label_id"] not in label_map:
                    invalid.append(
                        f"item={item['id']}: label_id={ann['label_id']} not in taxonomy"
                    )

        assert len(invalid) == 0, (
            f"{len(invalid)} annotations reference non-existent labels:\n"
            + "\n".join(invalid[:10])
        )


@pytest.mark.critical
@pytest.mark.prh
class TestSkeletonValidity:
    """Validate skeleton annotations match CVAT Labeling Manual §6 keypoint counts."""

    def test_skeleton_keypoint_counts(self, datumaro_export_path: Path):
        """Skeleton annotations must have the correct number of keypoints."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        label_map = build_label_map(data)
        errors = []

        for item in data.get("items", []):
            for ann in item.get("annotations", []):
                if ann["type"] != "skeleton":
                    continue
                label_name = label_map.get(ann["label_id"], "")
                expected_pts = SKELETON_POINT_COUNTS.get(label_name)
                if expected_pts is None:
                    continue
                # Points are triplets: [x, y, v, x, y, v, ...]
                actual_pts = len(ann.get("points", [])) // 3
                if actual_pts != expected_pts:
                    errors.append(
                        f"item={item['id']}, {label_name}: expected {expected_pts} keypoints, "
                        f"got {actual_pts}"
                    )

        assert len(errors) == 0, (
            f"Skeleton keypoint count errors:\n" + "\n".join(errors[:20])
        )

    def test_skeleton_visibility_values(self, datumaro_export_path: Path):
        """Skeleton visibility flags must be 0, 1, or 2."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        label_map = build_label_map(data)
        errors = []

        for item in data.get("items", []):
            for ann in item.get("annotations", []):
                if ann["type"] != "skeleton":
                    continue
                points = ann.get("points", [])
                for i in range(2, len(points), 3):
                    v = points[i]
                    if v not in (0, 1, 2):
                        errors.append(
                            f"item={item['id']}, {label_map.get(ann['label_id'])}: "
                            f"visibility={v} at index {i}, expected 0/1/2"
                        )

        assert len(errors) == 0, (
            f"Invalid skeleton visibility values:\n" + "\n".join(errors[:20])
        )


@pytest.mark.critical
@pytest.mark.prh
class TestAttributeCompleteness:
    """Validate CVAT attributes on forklift bboxes per Labeling Manual §8."""

    def test_forklift_bbox_attributes(self, datumaro_export_path: Path):
        """Every forklift bbox must have the required PRH attributes."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        label_map = build_label_map(data)
        errors = []

        for item in data.get("items", []):
            for ann in item.get("annotations", []):
                if ann["type"] != "bbox":
                    continue
                label_name = label_map.get(ann["label_id"], "")
                attrs = ann.get("attributes", {})

                if label_name == "forklift-with-roll":
                    missing = FORKLIFT_WITH_ROLL_ATTRS - set(attrs.keys())
                    if missing:
                        errors.append(
                            f"item={item['id']}, forklift-with-roll: missing attrs {missing}"
                        )
                elif label_name == "forklift-no-roll":
                    missing = FORKLIFT_BASE_ATTRS - set(attrs.keys())
                    if missing:
                        errors.append(
                            f"item={item['id']}, forklift-no-roll: missing attrs {missing}"
                        )

        assert len(errors) == 0, (
            f"Attribute completeness errors:\n" + "\n".join(errors[:20])
        )

    def test_clamp_type_matches_skeleton(self, datumaro_export_path: Path):
        """clamp-type attribute on bbox must match skeleton class in same item (Manual §8, §10.3)."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        label_map = build_label_map(data)
        errors = []

        for item in data.get("items", []):
            # Find skeleton class(es) in this item
            skeleton_classes = set()
            for ann in item.get("annotations", []):
                if ann["type"] == "skeleton":
                    name = label_map.get(ann["label_id"], "")
                    if name in ("clamp-2-arm", "clamp-3-arm"):
                        skeleton_classes.add(name)

            # Check bbox clamp-type attribute consistency
            for ann in item.get("annotations", []):
                if ann["type"] != "bbox":
                    continue
                label_name = label_map.get(ann["label_id"], "")
                if label_name not in ("forklift-with-roll", "forklift-no-roll"):
                    continue
                clamp_type = ann.get("attributes", {}).get("clamp-type")
                if clamp_type and skeleton_classes:
                    expected_skeleton = f"clamp-{clamp_type}"
                    if expected_skeleton not in skeleton_classes:
                        errors.append(
                            f"item={item['id']}: clamp-type='{clamp_type}' but "
                            f"skeleton classes are {skeleton_classes}"
                        )

        assert len(errors) == 0, (
            f"clamp-type / skeleton class mismatches:\n" + "\n".join(errors[:20])
        )


@pytest.mark.prh
class TestAnnotationCompleteness:
    """Validate annotation coverage across the dataset."""

    def test_annotation_coverage(self, datumaro_export_path: Path):
        """Track what percentage of items have annotations."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        total_items = len(data.get("items", []))
        annotated = sum(
            1 for item in data["items"] if len(item.get("annotations", [])) > 0
        )
        coverage = annotated / total_items if total_items > 0 else 0

        print(f"\n--- Annotation Coverage ---")
        print(f"  Annotated: {annotated}/{total_items} ({coverage:.1%})")

        assert coverage >= 0.80, (
            f"Annotation coverage is {coverage:.1%}. "
            f"Expected ≥80% of items to be annotated."
        )

    def test_mask_sizes_reasonable(self, datumaro_export_path: Path):
        """Polygon mask areas should be reasonable relative to image size."""
        with open(datumaro_export_path) as f:
            data = json.load(f)

        label_map = build_label_map(data)
        oversized = []

        for item in data.get("items", []):
            h, w = item["image"]["size"]
            img_area = h * w
            if img_area == 0:
                continue
            for ann in item.get("annotations", []):
                if ann["type"] != "polygon":
                    continue
                area = polygon_area(ann["points"])
                ratio = area / img_area
                if ratio > 0.80:
                    oversized.append(
                        f"item={item['id']}, {label_map.get(ann['label_id'])}: {ratio:.1%} of image"
                    )

        total_polygons = sum(
            1 for item in data["items"]
            for ann in item.get("annotations", [])
            if ann["type"] == "polygon"
        )
        max_oversized = max(1, int(total_polygons * 0.05))
        assert len(oversized) <= max_oversized, (
            f"{len(oversized)} polygons cover >80% of their image: "
            f"{oversized[:5]}"
        )
