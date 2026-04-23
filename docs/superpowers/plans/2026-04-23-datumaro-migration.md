# COCO → Datumaro 1.0 Migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace all COCO format references with Datumaro 1.0 across the entire QA test framework — validators, fixtures, test scripts, CLI options, docs, and strategy.

**Architecture:** In-place migration. Rename `coco_validator.py` → `datumaro_validator.py`, rewrite all validation functions to operate on the Datumaro 1.0 JSON schema (`info`/`categories`/`items` with nested annotations). Update all consuming test files, fixtures, CLI options, and documentation.

**Tech Stack:** Python 3.11+, pytest, stdlib `json` (no new dependencies). Removes `pycocotools`.

**Spec:** `docs/superpowers/specs/2026-04-23-datumaro-migration-design.md`

**CVAT Labeling Manual:** `requirements/CVAT_Labeling_Manual.md` — defines annotation rules (5 models, attributes, skeleton keypoints, quality checklist) that validation tests must enforce.

---

### Task 1: Create `tests/common/datumaro_validator.py`

**Files:**
- Create: `tests/common/datumaro_validator.py`
- Test: `tests/common/test_datumaro_validator.py`

- [ ] **Step 1: Write the failing tests for `build_label_map` and `polygon_area`**

Create `tests/common/test_datumaro_validator.py`:

```python
"""Unit tests for Datumaro 1.0 validation utilities."""

from __future__ import annotations

import pytest

from tests.common.datumaro_validator import build_label_map, polygon_area


class TestBuildLabelMap:
    def test_basic_mapping(self):
        data = {
            "categories": {
                "label": {
                    "labels": [
                        {"name": "forklift-with-roll", "parent": "", "attributes": []},
                        {"name": "forklift-no-roll", "parent": "", "attributes": []},
                        {"name": "clamp-mask", "parent": "", "attributes": []},
                    ]
                }
            }
        }
        result = build_label_map(data)
        assert result == {0: "forklift-with-roll", 1: "forklift-no-roll", 2: "clamp-mask"}

    def test_empty_labels(self):
        data = {"categories": {"label": {"labels": []}}}
        assert build_label_map(data) == {}


class TestPolygonArea:
    def test_unit_square(self):
        # 1x1 square: (0,0), (1,0), (1,1), (0,1)
        points = [0.0, 0.0, 1.0, 0.0, 1.0, 1.0, 0.0, 1.0]
        assert polygon_area(points) == pytest.approx(1.0)

    def test_triangle(self):
        # right triangle: (0,0), (4,0), (0,3) -> area = 6
        points = [0.0, 0.0, 4.0, 0.0, 0.0, 3.0]
        assert polygon_area(points) == pytest.approx(6.0)

    def test_degenerate_line(self):
        points = [0.0, 0.0, 1.0, 1.0]
        assert polygon_area(points) == 0.0

    def test_empty(self):
        assert polygon_area([]) == 0.0
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/common/test_datumaro_validator.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'tests.common.datumaro_validator'`

- [ ] **Step 3: Write the failing tests for `validate_datumaro_schema`**

Append to `tests/common/test_datumaro_validator.py`:

```python
from tests.common.datumaro_validator import validate_datumaro_schema


class TestValidateDatumSchema:
    def test_valid_schema(self):
        data = {
            "info": {},
            "categories": {
                "label": {
                    "labels": [{"name": "a", "parent": "", "attributes": []}]
                }
            },
            "items": [
                {
                    "id": "frame_0001",
                    "annotations": [],
                    "image": {"path": "frame_0001.jpg", "size": [720, 1280]},
                }
            ],
        }
        errors = validate_datumaro_schema(data)
        assert errors == []

    def test_missing_categories(self):
        data = {"info": {}, "items": []}
        errors = validate_datumaro_schema(data)
        assert any("categories" in e for e in errors)

    def test_missing_items(self):
        data = {
            "info": {},
            "categories": {"label": {"labels": []}},
        }
        errors = validate_datumaro_schema(data)
        assert any("items" in e for e in errors)

    def test_missing_label_in_categories(self):
        data = {"info": {}, "categories": {}, "items": []}
        errors = validate_datumaro_schema(data)
        assert any("label" in e for e in errors)

    def test_items_not_list(self):
        data = {
            "info": {},
            "categories": {"label": {"labels": []}},
            "items": "bad",
        }
        errors = validate_datumaro_schema(data)
        assert any("list" in e for e in errors)
```

- [ ] **Step 4: Write the failing tests for `validate_polygon`, `validate_categories`, `get_class_distribution`, `check_class_balance`**

Append to `tests/common/test_datumaro_validator.py`:

```python
from tests.common.datumaro_validator import (
    check_class_balance,
    get_class_distribution,
    validate_categories,
    validate_polygon,
)


class TestValidatePolygon:
    def test_valid_polygon(self):
        errors = validate_polygon([10, 10, 100, 10, 100, 100, 10, 100], 200, 200)
        assert errors == []

    def test_odd_coordinates(self):
        errors = validate_polygon([10, 10, 100], 200, 200)
        assert any("odd" in e for e in errors)

    def test_too_few_vertices(self):
        errors = validate_polygon([10, 10, 20, 20], 200, 200)
        assert any("3 vertices" in e for e in errors)

    def test_out_of_bounds(self):
        errors = validate_polygon([10, 10, 300, 10, 300, 300], 200, 200)
        assert len(errors) > 0


class TestValidateCategories:
    def test_all_present(self):
        data = {
            "categories": {
                "label": {
                    "labels": [
                        {"name": "forklift-with-roll"},
                        {"name": "forklift-no-roll"},
                    ]
                }
            }
        }
        errors = validate_categories(data, ["forklift-with-roll", "forklift-no-roll"])
        assert errors == []

    def test_missing_class(self):
        data = {
            "categories": {
                "label": {
                    "labels": [{"name": "forklift-with-roll"}]
                }
            }
        }
        errors = validate_categories(data, ["forklift-with-roll", "clamp-mask"])
        assert any("clamp-mask" in e for e in errors)


class TestGetClassDistribution:
    def test_distribution(self):
        data = {
            "categories": {
                "label": {
                    "labels": [
                        {"name": "forklift-with-roll"},
                        {"name": "forklift-no-roll"},
                    ]
                }
            },
            "items": [
                {
                    "id": "frame_0001",
                    "annotations": [
                        {"label_id": 0, "type": "bbox"},
                        {"label_id": 0, "type": "bbox"},
                        {"label_id": 1, "type": "bbox"},
                    ],
                    "image": {"path": "f.jpg", "size": [100, 100]},
                }
            ],
        }
        dist = get_class_distribution(data)
        assert dist == {"forklift-with-roll": 2, "forklift-no-roll": 1}


class TestCheckClassBalance:
    def test_balanced(self):
        dist = {"a": 50, "b": 50}
        errors = check_class_balance(dist, min_ratio=0.05)
        assert errors == []

    def test_imbalanced(self):
        dist = {"a": 100, "b": 1}
        errors = check_class_balance(dist, min_ratio=0.05)
        assert any("b" in e for e in errors)

    def test_empty(self):
        errors = check_class_balance({}, min_ratio=0.05)
        assert any("No annotations" in e for e in errors)
```

- [ ] **Step 5: Create `datumaro_validator.py` with all functions**

Create `tests/common/datumaro_validator.py`:

```python
"""Datumaro 1.0 format validation utilities for annotation quality checks."""

from __future__ import annotations


def build_label_map(data: dict) -> dict[int, str]:
    """Build label_id -> name mapping from Datumaro categories.

    label_id is positional (index into categories.label.labels[]).
    """
    return {
        i: label["name"]
        for i, label in enumerate(data["categories"]["label"]["labels"])
    }


def polygon_area(points: list[float]) -> float:
    """Shoelace formula for polygon area from flat [x1,y1,x2,y2,...] list."""
    n = len(points) // 2
    if n < 3:
        return 0.0
    area = 0.0
    for i in range(n):
        x1, y1 = points[2 * i], points[2 * i + 1]
        x2, y2 = points[2 * ((i + 1) % n)], points[2 * ((i + 1) % n) + 1]
        area += x1 * y2 - x2 * y1
    return abs(area) / 2.0


def validate_datumaro_schema(data: dict) -> list[str]:
    """Validate top-level Datumaro 1.0 JSON structure.

    Checks that 'categories' (with 'label.labels'), and 'items' exist
    and have correct types.
    """
    errors: list[str] = []

    if "categories" not in data:
        errors.append("Missing required key: 'categories'")
    elif not isinstance(data["categories"], dict):
        errors.append(f"'categories' must be a dict, got {type(data['categories']).__name__}")
    elif "label" not in data["categories"]:
        errors.append("Missing required key: 'categories.label'")
    elif "labels" not in data["categories"]["label"]:
        errors.append("Missing required key: 'categories.label.labels'")

    if "items" not in data:
        errors.append("Missing required key: 'items'")
    elif not isinstance(data["items"], list):
        errors.append(f"'items' must be a list, got {type(data['items']).__name__}")

    return errors


def validate_polygon(
    polygon: list[float], img_width: int, img_height: int
) -> list[str]:
    """Validate a single polygon annotation.

    Checks coordinate count is even, has at least 3 vertices (6 coords),
    and all points lie within image bounds.
    """
    errors: list[str] = []

    if len(polygon) % 2 != 0:
        errors.append(f"Polygon has odd number of coordinates ({len(polygon)})")
        return errors

    if len(polygon) < 6:
        errors.append(
            f"Polygon needs at least 3 vertices (6 coords), got {len(polygon)}"
        )

    for i in range(0, len(polygon), 2):
        x, y = polygon[i], polygon[i + 1]
        if x < 0 or x > img_width:
            errors.append(f"x={x} out of bounds [0, {img_width}] at index {i}")
        if y < 0 or y > img_height:
            errors.append(f"y={y} out of bounds [0, {img_height}] at index {i + 1}")

    return errors


def validate_categories(
    data: dict, expected_classes: list[str]
) -> list[str]:
    """Verify all expected classes exist in Datumaro label categories."""
    errors: list[str] = []
    labels = data.get("categories", {}).get("label", {}).get("labels", [])
    present = {label["name"] for label in labels}
    for cls in expected_classes:
        if cls not in present:
            errors.append(f"Missing expected category: '{cls}'")
    return errors


def get_class_distribution(data: dict) -> dict[str, int]:
    """Return annotation count per label name."""
    label_map = build_label_map(data)
    distribution: dict[str, int] = {name: 0 for name in label_map.values()}
    for item in data.get("items", []):
        for ann in item.get("annotations", []):
            label_name = label_map.get(ann["label_id"])
            if label_name is not None:
                distribution[label_name] = distribution.get(label_name, 0) + 1
    return distribution


def check_class_balance(
    distribution: dict[str, int], min_ratio: float = 0.05
) -> list[str]:
    """Check whether any class falls below the minimum ratio of total annotations."""
    errors: list[str] = []
    total = sum(distribution.values())
    if total == 0:
        errors.append("No annotations found; cannot assess class balance")
        return errors

    for cls, count in distribution.items():
        ratio = count / total
        if ratio < min_ratio:
            errors.append(
                f"Class '{cls}' ratio {ratio:.3f} is below minimum {min_ratio:.3f} "
                f"({count}/{total})"
            )
    return errors
```

- [ ] **Step 6: Run all validator tests to verify they pass**

Run: `pytest tests/common/test_datumaro_validator.py -v`
Expected: All PASS

- [ ] **Step 7: Delete old `coco_validator.py`**

Delete `tests/common/coco_validator.py`.

- [ ] **Step 8: Commit**

```bash
git add tests/common/datumaro_validator.py tests/common/test_datumaro_validator.py
git rm tests/common/coco_validator.py
git commit -m "feat: replace coco_validator with datumaro_validator"
```

---

### Task 2: Update `tests/common/fixtures.py`

**Files:**
- Modify: `tests/common/fixtures.py`

- [ ] **Step 1: Write failing test for updated fixtures**

Create `tests/common/test_fixtures.py`:

```python
"""Unit tests for Datumaro fixtures."""

from __future__ import annotations

import json
from pathlib import Path

from tests.common.fixtures import (
    PRH_CLASSES,
    get_prh_classes,
    load_datumaro_annotations,
)


def test_prh_classes_updated():
    expected = [
        "forklift-with-roll",
        "forklift-no-roll",
        "clamp-mask",
        "roll-mask",
        "clamp-2-arm",
        "clamp-3-arm",
        "blurry_skip",
        "roll-keypoints",
    ]
    assert PRH_CLASSES == expected
    assert get_prh_classes() == expected


def test_load_datumaro_annotations(tmp_path: Path):
    datumaro_data = {
        "info": {},
        "categories": {"label": {"labels": []}},
        "items": [],
    }
    f = tmp_path / "annotations.json"
    f.write_text(json.dumps(datumaro_data))
    result = load_datumaro_annotations(f)
    assert "items" in result
    assert "categories" in result
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/common/test_fixtures.py -v`
Expected: FAIL — `ImportError: cannot import name 'load_datumaro_annotations'`

- [ ] **Step 3: Update `fixtures.py`**

Replace the full content of `tests/common/fixtures.py` with:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/common/test_fixtures.py -v`
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add tests/common/fixtures.py tests/common/test_fixtures.py
git commit -m "feat: update fixtures for Datumaro 1.0 format and PRH taxonomy"
```

---

### Task 3: Update `tests/prh/conftest.py`

**Files:**
- Modify: `tests/prh/conftest.py`

- [ ] **Step 1: Update CLI option and fixture names**

Replace the full content of `tests/prh/conftest.py` with:

```python
"""PRH-specific pytest fixtures and CLI options."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.common.fixtures import get_prh_classes


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register PRH-specific command-line options."""
    group = parser.getgroup("prh", "PRH test configuration")
    group.addoption(
        "--prh-video-path",
        type=str,
        default=None,
        help="Path to sample PRH test video",
    )
    group.addoption(
        "--prh-datumaro-path",
        type=str,
        default=None,
        help="Path to Datumaro 1.0 export JSON for PRH annotations",
    )
    group.addoption(
        "--prh-golden-dir",
        type=str,
        default=None,
        help="Path to golden test set directory",
    )
    group.addoption(
        "--prh-model-path",
        type=str,
        default=None,
        help="Path to PRH model weights file",
    )
    group.addoption(
        "--prh-training-data-dir",
        type=str,
        default=None,
        help="Path to YOLO training data directory (with train/val/test splits)",
    )
    group.addoption(
        "--prh-training-results-dir",
        type=str,
        default=None,
        help="Path to YOLO training results directory",
    )


@pytest.fixture
def prh_classes() -> list[str]:
    """The 8 PRH label classes."""
    return get_prh_classes()


@pytest.fixture
def sample_video_path(request: pytest.FixtureRequest) -> Path | None:
    """Path to the sample PRH test video, or None if not provided."""
    raw = request.config.getoption("--prh-video-path")
    return Path(raw) if raw else None


@pytest.fixture
def frames_output_dir(tmp_path: Path) -> Path:
    """Temporary directory for extracted video frames."""
    d = tmp_path / "frames"
    d.mkdir()
    return d


@pytest.fixture
def datumaro_export_path(request: pytest.FixtureRequest) -> Path | None:
    """Path to the Datumaro 1.0 export JSON, or None if not provided."""
    raw = request.config.getoption("--prh-datumaro-path")
    return Path(raw) if raw else None


@pytest.fixture
def golden_test_set_dir(request: pytest.FixtureRequest) -> Path | None:
    """Path to the golden test set directory, or None if not provided."""
    raw = request.config.getoption("--prh-golden-dir")
    return Path(raw) if raw else None


@pytest.fixture
def model_weights_path(request: pytest.FixtureRequest) -> Path | None:
    """Path to the PRH model weights, or None if not provided."""
    raw = request.config.getoption("--prh-model-path")
    return Path(raw) if raw else None


@pytest.fixture
def training_data_dir(request: pytest.FixtureRequest) -> Path | None:
    """Path to YOLO training data directory (train/val/test splits)."""
    raw = request.config.getoption("--prh-training-data-dir")
    return Path(raw) if raw else None
```

- [ ] **Step 2: Verify no import errors**

Run: `pytest tests/prh/conftest.py --collect-only 2>&1 | head -20`
Expected: No import errors

- [ ] **Step 3: Commit**

```bash
git add tests/prh/conftest.py
git commit -m "feat: rename CLI option and fixture from coco to datumaro"
```

---

### Task 4: Rewrite `tests/prh/test_annotation_export.py`

**Files:**
- Modify: `tests/prh/test_annotation_export.py`

- [ ] **Step 1: Replace full file content**

Replace the full content of `tests/prh/test_annotation_export.py` with:

```python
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
```

- [ ] **Step 2: Verify the file has no syntax errors**

Run: `python -c "import ast; ast.parse(open('tests/prh/test_annotation_export.py').read()); print('OK')"`
Expected: `OK`

- [ ] **Step 3: Verify imports resolve**

Run: `pytest tests/prh/test_annotation_export.py --collect-only 2>&1 | head -20`
Expected: Tests collected (may skip due to missing `--prh-datumaro-path`)

- [ ] **Step 4: Commit**

```bash
git add tests/prh/test_annotation_export.py
git commit -m "feat: rewrite test_annotation_export for Datumaro 1.0 with attribute and skeleton checks"
```

---

### Task 5: Rewrite `tests/prh/test_prelabeling.py`

**Files:**
- Modify: `tests/prh/test_prelabeling.py`

- [ ] **Step 1: Replace full file content**

Replace the full content of `tests/prh/test_prelabeling.py` with:

```python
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

        label_map = build_label_map(data)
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
```

- [ ] **Step 2: Verify syntax and imports**

Run: `python -c "import ast; ast.parse(open('tests/prh/test_prelabeling.py').read()); print('OK')"`
Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add tests/prh/test_prelabeling.py
git commit -m "feat: rewrite test_prelabeling for Datumaro 1.0 format"
```

---

### Task 6: Update `tests/prh/test_e2e_pipeline.py`

**Files:**
- Modify: `tests/prh/test_e2e_pipeline.py`

- [ ] **Step 1: Update Datumaro-related tests in e2e pipeline**

In `tests/prh/test_e2e_pipeline.py`, make these changes:

1. Remove `PRH_CLASSES` constant (no longer used in this file).
2. Rename `test_stage3_coco_export_loadable` → `test_stage3_datumaro_export_loadable`.
3. Update the `coco_export_path` fixture references → `datumaro_export_path`.
4. Update schema checks from COCO keys to Datumaro keys.
5. Update `test_frame_filenames_match_coco_images` → `test_frame_filenames_match_datumaro_items`.

Replace the full content of `tests/prh/test_e2e_pipeline.py` with:

```python
"""End-to-end pipeline smoke test for the PRH use case.

Validates the full pipeline from sample video to model inference,
ensuring all stages produce expected outputs and handoffs work correctly.
"""

import json
import subprocess
from pathlib import Path

import cv2
import pytest


@pytest.mark.smoke
@pytest.mark.prh
class TestE2EPipelineStages:
    """Validate each pipeline stage produces expected output."""

    def test_stage1_video_accessible(self, sample_video_path: Path):
        """Source video should be accessible and readable."""
        assert sample_video_path.exists(), (
            f"Sample video not found: {sample_video_path}"
        )

        cap = cv2.VideoCapture(str(sample_video_path))
        assert cap.isOpened(), (
            f"Cannot open video: {sample_video_path}"
        )

        ret, frame = cap.read()
        cap.release()

        assert ret and frame is not None, (
            "Cannot read first frame from video"
        )

    def test_stage2_frame_extraction(
        self, sample_video_path: Path, tmp_path: Path
    ):
        """FFmpeg should extract frames at 1fps."""
        output_dir = tmp_path / "frames"
        output_dir.mkdir()

        result = subprocess.run(
            [
                "ffmpeg",
                "-i", str(sample_video_path),
                "-vf", "fps=1",
                "-q:v", "2",
                str(output_dir / "frame_%04d.jpg"),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )

        assert result.returncode == 0, (
            f"FFmpeg extraction failed: {result.stderr[:500]}"
        )

        frames = list(output_dir.glob("*.jpg"))
        assert len(frames) > 0, "No frames extracted"
        print(f"\n  Extracted {len(frames)} frames")

    def test_stage3_datumaro_export_loadable(self, datumaro_export_path: Path):
        """Datumaro 1.0 annotation export should be valid JSON."""
        if not datumaro_export_path.exists():
            pytest.skip("No Datumaro export available")

        with open(datumaro_export_path) as f:
            data = json.load(f)

        assert "categories" in data, "Datumaro missing 'categories' key"
        assert "items" in data, "Datumaro missing 'items' key"

        total_annotations = sum(
            len(item.get("annotations", []))
            for item in data.get("items", [])
        )

        print(f"\n  Items: {len(data['items'])}")
        print(f"  Annotations: {total_annotations}")
        labels = data.get("categories", {}).get("label", {}).get("labels", [])
        print(f"  Labels: {len(labels)}")

    def test_stage4_model_loadable(self, model_weights_path: Path):
        """Trained model should load without errors."""
        if not model_weights_path.exists():
            pytest.skip("No model weights available")

        try:
            from ultralytics import YOLO
        except ImportError:
            pytest.skip("ultralytics not installed")

        model = YOLO(str(model_weights_path))
        assert model is not None, "Failed to load model"

        if hasattr(model, "names"):
            num_classes = len(model.names)
            print(f"\n  Model classes: {num_classes}")
            print(f"  Class names: {model.names}")

    def test_stage5_inference_produces_output(
        self, model_weights_path: Path, sample_video_path: Path
    ):
        """Model inference on sample frame should produce detections."""
        if not model_weights_path.exists():
            pytest.skip("No model weights available")

        try:
            from ultralytics import YOLO
        except ImportError:
            pytest.skip("ultralytics not installed")

        model = YOLO(str(model_weights_path))

        cap = cv2.VideoCapture(str(sample_video_path))
        ret, frame = cap.read()
        cap.release()

        if not ret:
            pytest.skip("Cannot read frame from video")

        results = model.predict(frame, verbose=False)
        assert len(results) > 0, "Inference returned no results"

        result = results[0]
        num_detections = len(result.boxes) if result.boxes is not None else 0
        has_masks = result.masks is not None
        print(f"\n  Detections: {num_detections}")
        print(f"  Segmentation masks: {'yes' if has_masks else 'no'}")


@pytest.mark.critical
@pytest.mark.prh
class TestE2EGoldenTestSet:
    """Validate model against golden test set (expert-labeled frames)."""

    def test_golden_set_exists(self, golden_test_set_dir: Path):
        """Golden test set directory should exist with images."""
        if not golden_test_set_dir.exists():
            pytest.skip("Golden test set not configured")

        images = (
            list(golden_test_set_dir.glob("*.jpg"))
            + list(golden_test_set_dir.glob("*.png"))
        )
        assert len(images) >= 10, (
            f"Golden test set has only {len(images)} images. "
            "Expected ≥10 for meaningful evaluation."
        )

    def test_golden_set_annotations_exist(self, golden_test_set_dir: Path):
        """Golden test set should have corresponding annotations."""
        if not golden_test_set_dir.exists():
            pytest.skip("Golden test set not configured")

        annotations_file = golden_test_set_dir / "annotations.json"
        if not annotations_file.exists():
            labels_dir = golden_test_set_dir / "labels"
            assert labels_dir.exists(), (
                "Golden test set has no annotations.json or labels/ directory"
            )
            labels = list(labels_dir.glob("*.txt"))
            assert len(labels) > 0, "No label files in golden test set"

    def test_inference_on_golden_set(
        self,
        model_weights_path: Path,
        golden_test_set_dir: Path,
    ):
        """Model should detect objects in golden test set images."""
        if not model_weights_path.exists():
            pytest.skip("No model weights available")
        if not golden_test_set_dir.exists():
            pytest.skip("Golden test set not configured")

        try:
            from ultralytics import YOLO
        except ImportError:
            pytest.skip("ultralytics not installed")

        model = YOLO(str(model_weights_path))

        images = sorted(
            list(golden_test_set_dir.glob("*.jpg"))
            + list(golden_test_set_dir.glob("*.png"))
        )

        total_detections = 0
        images_with_detections = 0

        for img_path in images:
            results = model.predict(str(img_path), verbose=False)
            if results and results[0].boxes is not None:
                n_det = len(results[0].boxes)
                total_detections += n_det
                if n_det > 0:
                    images_with_detections += 1

        detection_rate = (
            images_with_detections / len(images) if images else 0
        )

        print(f"\n--- Golden Test Set Results ---")
        print(f"  Images tested: {len(images)}")
        print(f"  Images with detections: {images_with_detections}")
        print(f"  Detection rate: {detection_rate:.1%}")
        print(f"  Total detections: {total_detections}")

        assert detection_rate >= 0.50, (
            f"Detection rate on golden test set is {detection_rate:.1%}. "
            f"Expected ≥50%. Model may need retraining."
        )


@pytest.mark.prh
class TestPipelineHandoffs:
    """Validate data format compatibility between pipeline stages."""

    def test_frame_filenames_match_datumaro_items(
        self, frames_output_dir: Path, datumaro_export_path: Path
    ):
        """Frame filenames should correspond to Datumaro item image paths."""
        if not datumaro_export_path.exists():
            pytest.skip("No Datumaro export available")

        frame_names = {
            f.name
            for f in frames_output_dir.glob("*.jpg")
        } | {
            f.name
            for f in frames_output_dir.glob("*.png")
        }

        if not frame_names:
            pytest.skip("No frames found")

        with open(datumaro_export_path) as f:
            data = json.load(f)

        datumaro_filenames = {
            item["image"]["path"] for item in data.get("items", [])
        }

        overlap = frame_names & datumaro_filenames
        if datumaro_filenames:
            match_rate = len(overlap) / len(datumaro_filenames)
            print(f"\n  Frame↔Datumaro filename match rate: {match_rate:.1%}")
            print(f"  Matched: {len(overlap)}/{len(datumaro_filenames)}")

            assert match_rate >= 0.80, (
                f"Only {match_rate:.1%} of Datumaro items match extracted frames. "
                "Possible filename mismatch between extraction and annotation."
            )
```

- [ ] **Step 2: Verify syntax**

Run: `python -c "import ast; ast.parse(open('tests/prh/test_e2e_pipeline.py').read()); print('OK')"`
Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add tests/prh/test_e2e_pipeline.py
git commit -m "feat: update e2e pipeline tests for Datumaro 1.0 format"
```

---

### Task 7: Update `README.md`

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Update all COCO references to Datumaro**

Apply these replacements in `README.md`:

1. Object classes table: Replace with new PRH taxonomy:

```markdown
**PRH object classes:**

| label_id | Name | Annotation Type |
|----------|------|-----------------|
| 0 | `forklift-with-roll` | Bounding box |
| 1 | `forklift-no-roll` | Bounding box |
| 2 | `clamp-mask` | Segmentation polygon |
| 3 | `roll-mask` | Segmentation polygon |
| 4 | `clamp-2-arm` | Skeleton (12 keypoints) |
| 17 | `clamp-3-arm` | Skeleton (16 keypoints) |
| 34 | `blurry_skip` | Tag |
| 35 | `roll-keypoints` | Skeleton (4 keypoints) |
```

2. Repository structure: `coco_validator.py` → `datumaro_validator.py`, description updates.

3. Dependencies: Remove `pycocotools`, keep `jsonschema`.

```markdown
pip install pytest pytest-cov pytest-xdist pytest-timeout pytest-mock
pip install jsonschema
```

4. CLI usage: `--prh-coco-path` → `--prh-datumaro-path`, `export.json` → `datumaro_export.json`.

```markdown
# Full PRH suite against a real Datumaro 1.0 export
pytest tests/prh/ -v \
  --prh-datumaro-path /path/to/datumaro_export.json \
  --prh-video-path /path/to/sample.mp4 \
  --prh-training-data-dir /path/to/yolo_data/ \
  --prh-training-results-dir /path/to/results/ \
  --prh-model-path /path/to/weights.pt \
  --prh-golden-dir /path/to/golden_set/
```

5. QA scope table: "COCO export" → "Datumaro 1.0 export", "Layer 3 output (COCO export)" → "Layer 3 output (Datumaro 1.0 export)".

6. File descriptions in repo structure:
   - `coco_validator.py` → `datumaro_validator.py  # Reusable Datumaro schema, polygon, and class validators`
   - `fixtures.py` → `fixtures.py              # Data loaders (Datumaro JSON, golden set, frame counting)`
   - `test_annotation_export.py` → `test_annotation_export.py  # Phase 1: Datumaro schema, polygon, class balance, attributes, skeletons`
   - `test_prelabeling.py` → `test_prelabeling.py        # Stage 4: SAM pre-label coverage and Datumaro format`
   - `test_e2e_pipeline.py` → `test_e2e_pipeline.py       # Smoke: full pipeline stage connectivity`

- [ ] **Step 2: Verify no broken markdown**

Run: `head -50 README.md` to spot-check.

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: update README for Datumaro 1.0 migration"
```

---

### Task 8: Update `docs/prh/test-strategy-prh-keypoints-v2.md`

**Files:**
- Modify: `docs/prh/test-strategy-prh-keypoints-v2.md`

- [ ] **Step 1: Replace all COCO references**

Apply these replacements throughout the file:

- `COCO` → `Datumaro 1.0` (case-sensitive, context-aware)
- `COCO JSON` → `Datumaro 1.0 JSON`
- `COCO export` → `Datumaro 1.0 export`
- `COCO format` → `Datumaro 1.0 format`
- `coco_validator` → `datumaro_validator`
- `coco_export_path` → `datumaro_export_path`
- `--prh-coco-path` → `--prh-datumaro-path`
- Old class names (`paper_roll`, `clamp_single`, `clamp_multi`, `clamp_aligned`, `clamp_misaligned`) → new taxonomy (`forklift-with-roll`, `forklift-no-roll`, `clamp-mask`, `roll-mask`, `clamp-2-arm`, `clamp-3-arm`, `blurry_skip`, `roll-keypoints`)
- `pycocotools` → remove references

- [ ] **Step 2: Commit**

```bash
git add docs/prh/test-strategy-prh-keypoints-v2.md
git commit -m "docs: update test strategy v2 for Datumaro 1.0"
```

---

### Task 9: Update `docs/prh/qa-guideline-prh.md`

**Files:**
- Modify: `docs/prh/qa-guideline-prh.md`

- [ ] **Step 1: Replace all COCO references**

Same pattern as Task 8:
- `COCO` → `Datumaro 1.0` (context-aware)
- Class names, CLI options, file references updated

- [ ] **Step 2: Commit**

```bash
git add docs/prh/qa-guideline-prh.md
git commit -m "docs: update QA guideline for Datumaro 1.0"
```

---

### Task 10: Update `tests/prh/test_cases_US_E1_02.md`

**Files:**
- Modify: `tests/prh/test_cases_US_E1_02.md`

- [ ] **Step 1: Replace all COCO references and code snippets**

Apply these changes throughout the ~1200-line file:

- `COCO` → `Datumaro 1.0`
- `pilot_coco_v2.json` → `pilot_datumaro_v2.json`
- `coco_export_path` → `datumaro_export_path`
- `--prh-coco-path` → `--prh-datumaro-path`
- All embedded code snippets: update from COCO structure (`data["images"]`, `data["annotations"]`, `data["categories"]`, `ann["category_id"]`, `ann["segmentation"]`) → Datumaro structure (`data["items"]`, item-nested annotations, `ann["label_id"]`, `ann["points"]`, `ann["type"]`)
- Old class names → new taxonomy
- `validate_coco_schema` → `validate_datumaro_schema`
- `from tests.common.coco_validator import ...` → `from tests.common.datumaro_validator import ...`

- [ ] **Step 2: Commit**

```bash
git add tests/prh/test_cases_US_E1_02.md
git commit -m "docs: update test cases for Datumaro 1.0"
```

---

### Task 11: Run full test suite and fix any issues

**Files:**
- All modified files

- [ ] **Step 1: Run unit tests for validators and fixtures**

Run: `pytest tests/common/test_datumaro_validator.py tests/common/test_fixtures.py -v`
Expected: All PASS

- [ ] **Step 2: Collect all PRH tests (dry run)**

Run: `pytest tests/prh/ --collect-only 2>&1`
Expected: All test files collect without import errors. Tests that need `--prh-datumaro-path` etc. will be collected but skip at runtime.

- [ ] **Step 3: Run against sample Datumaro export**

Run: `pytest tests/prh/test_annotation_export.py -v --prh-datumaro-path datumaro_json_format.json`
Expected: Tests run against the sample file. Some may fail due to sample data characteristics — document any expected failures.

- [ ] **Step 4: Verify no references to old COCO patterns remain**

Run: `grep -rn "coco\|COCO\|pycocotools\|category_id\|load_coco" tests/ --include="*.py"`
Expected: Zero matches (no stale COCO references in Python test files).

Run: `grep -rn "coco_export_path\|--prh-coco-path\|coco_validator" tests/ docs/ README.md`
Expected: Zero matches.

- [ ] **Step 5: Final commit**

```bash
git add -A
git commit -m "chore: verify clean migration — no stale COCO references"
```
