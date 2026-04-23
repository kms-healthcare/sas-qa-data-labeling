# Design Spec: COCO → Datumaro 1.0 Full Migration

**Date:** 2026-04-23  
**Status:** Approved  
**Approach:** Direct In-Place Migration (Approach A)  
**Scope:** Full replacement — code, tests, fixtures, docs, strategy  

---

## 1. Context

The PRH annotation pipeline has switched from COCO format to Datumaro 1.0 as the dataset export format end-to-end. The entire QA test framework — validators, fixtures, test scripts, CLI options, strategy docs, and test case documentation — was built around COCO JSON structure. Zero Datumaro references exist in the codebase today.

This spec defines the in-place migration from COCO to Datumaro 1.0 across all affected files.

## 2. Datumaro 1.0 Schema Model

### 2.1 Top-Level Structure

```json
{
  "info": {},
  "categories": {
    "label": {
      "labels": [ { "name": "...", "parent": "...", "attributes": [] }, ... ],
      "label_groups": [],
      "attributes": ["clamp-roll-v-aligned", "clamp-type", ...]
    },
    "points": {
      "items": [ { "label_id": <int>, "labels": [...], "joints": [...] }, ... ]
    }
  },
  "items": [
    {
      "id": "<frame-id>",
      "annotations": [ ... ],
      "attr": { "frame": <int> },
      "image": { "path": "<filename>", "size": [<height>, <width>] }
    }
  ]
}
```

Key differences from COCO:

- No separate `images` array — image metadata is embedded per `item`
- No separate `annotations` array — annotations are nested per `item`
- `label_id` is positional (index into `categories.label.labels[]`), not an explicit `id` field
- Annotation types are first-class via `type` field: `polygon`, `bbox`, `skeleton`
- Parent-child label hierarchy (e.g., `base-LU` has `parent: "clamp-2-arm"`)
- `image.size` is `[height, width]` (NumPy convention, reversed from COCO)

### 2.2 PRH Taxonomy

| label_id | Name | Parent | Annotation Type | Purpose |
|----------|------|--------|-----------------|---------|
| 0 | `forklift-with-roll` | — | `bbox` | Forklift bboxes |
| 1 | `forklift-no-roll` | — | `bbox` | Forklift bboxes |
| 2 | `clamp-mask` | — | `polygon` | Clamp segmentation |
| 3 | `roll-mask` | — | `polygon` | Roll segmentation |
| 4 | `clamp-2-arm` | — | `skeleton` (12 pts) | Clamp keypoints |
| 5–16 | `base-LU`, `arm-LU`, etc. | `clamp-2-arm` | (child) | 12 keypoint names |
| 17 | `clamp-3-arm` | — | `skeleton` (16 pts) | Clamp keypoints |
| 18–33 | `base-LU`, `arm-LU`, etc. | `clamp-3-arm` | (child) | 16 keypoint names |
| 34 | `blurry_skip` | — | (tag) | Frame exclusion |
| 35 | `roll-keypoints` | — | `skeleton` (4 pts) | Roll keypoints |
| 36–39 | `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right` | `roll-keypoints` | (child) | 4 keypoint names |

### 2.3 Attributes

Global attributes defined on `categories.label.attributes`:

- `clamp-roll-v-aligned`
- `clamp-type`
- `floor-roll-v-aligned`
- `occluded`
- `occlusion-level`
- `pads-centered-horizontally`
- `pads-centered-vertically`
- `roll-count`

These appear as annotation-level `attributes` dicts (e.g., forklift bbox annotations carry `clamp-type`, `occlusion-level`, `roll-count`, etc.).

### 2.4 Skeleton Definitions

From `categories.points.items`:

- `clamp-2-arm` (label_id 4): 12 keypoint labels, 6 joint pairs
- `clamp-3-arm` (label_id 17): 16 keypoint labels, 8 joint pairs
- `roll-keypoints` (label_id 35): 4 keypoint labels, 0 joints

Skeleton point encoding: `[x1, y1, v1, x2, y2, v2, ...]` — triplets with visibility `v ∈ {0, 1, 2}` (0 = not labeled, 1 = occluded, 2 = visible).

## 3. File-by-File Migration

### 3.1 Files Changed

#### `tests/common/coco_validator.py` → rename to `datumaro_validator.py`

| Current Function | New Function | Changes |
|---|---|---|
| `validate_coco_schema()` | `validate_datumaro_schema()` | Check `categories.label.labels`, `items`, item-level `image` with `path` and `size` |
| `validate_polygon()` | `validate_polygon()` | Same logic; image dims from `item["image"]["size"]` as `[h, w]` |
| `validate_categories()` | `validate_categories()` | Walk `categories.label.labels[].name` instead of `categories[].name` |
| `get_class_distribution()` | `get_class_distribution()` | Iterate `items[].annotations`, resolve `label_id` via positional index |
| `check_class_balance()` | `check_class_balance()` | No change (operates on distribution dict) |

New helpers added:

- `build_label_map(data) -> dict[int, str]`: positional label_id → name mapping
- `polygon_area(points) -> float`: Shoelace formula for area from flat `[x1,y1,x2,y2,...]` list (Datumaro has no `area` field)

#### `tests/common/fixtures.py`

| Current | New |
|---|---|
| `load_coco_annotations()` | `load_datumaro_annotations()` |
| `load_golden_test_set()` | Same name, expects Datumaro-format `annotations.json` |
| `PRH_CLASSES` | `['forklift-with-roll', 'forklift-no-roll', 'clamp-mask', 'roll-mask', 'clamp-2-arm', 'clamp-3-arm', 'blurry_skip', 'roll-keypoints']` |
| `get_prh_classes()` | Returns updated list |

#### `tests/prh/conftest.py`

| Current | New |
|---|---|
| `--prh-coco-path` CLI option | `--prh-datumaro-path` |
| `coco_export_path` fixture | `datumaro_export_path` fixture |
| Help text references COCO | References Datumaro 1.0 |

#### `tests/prh/test_annotation_export.py`

- All `data["images"]` / `data["annotations"]` / `data["categories"]` → Datumaro equivalents
- Image dimensions: `h, w = item["image"]["size"]` (height-first)
- Annotation iteration: nested per item, not flat
- Annotation type dispatch: `ann["type"] == "polygon"` instead of `"segmentation" in ann`
- `label_id` replaces `category_id`
- `PRH_CLASSES` updated
- Fixture: `coco_export_path` → `datumaro_export_path`

#### `tests/prh/test_prelabeling.py`

- Same structural changes as `test_annotation_export.py`
- Datumaro schema for pre-label output
- Category lookups via label index

#### `tests/prh/test_e2e_pipeline.py`

- `test_stage3_coco_export_loadable` → `test_stage3_datumaro_export_loadable`
- Checks `items` key instead of `images`/`annotations`/`categories`

#### `tests/prh/test_cases_US_E1_02.md`

- All "COCO" → "Datumaro 1.0"
- `pilot_coco_v2.json` → `pilot_datumaro_v2.json`
- Code snippets updated to Datumaro schema
- Category names updated to new taxonomy
- `coco_export_path` → `datumaro_export_path`

#### `docs/prh/test-strategy-prh-keypoints-v2.md`

- "COCO export" → "Datumaro 1.0 export" throughout
- Pipeline QA touchpoints table updated
- Category references updated

#### `README.md`

- `coco_validator.py` → `datumaro_validator.py`
- `--prh-coco-path` → `--prh-datumaro-path`
- `pycocotools` dependency removed
- Usage examples updated

#### `docs/prh/qa-guideline-prh.md`

- All COCO references → Datumaro 1.0

### 3.2 Files Unchanged

| File | Reason |
|---|---|
| `tests/conftest.py` | Session fixtures — format-agnostic |
| `tests/pytest.ini` | Markers unchanged |
| `tests/common/metrics.py` | Operates on metric values, not export format |
| `tests/common/__init__.py` | Empty |
| `tests/prh/__init__.py` | Empty |
| `tests/prh/test_frame_extraction.py` | Validates video frames, not export format |
| `tests/prh/test_training_pipeline.py` | Validates YOLO directory structure, not export format |
| `tests/prh/test_model_evaluation.py` | Talks to ultralytics YOLO API, not export format |

## 4. Validation Logic Patterns

### 4.1 Label Resolution

```python
def build_label_map(data: dict) -> dict[int, str]:
    """Build label_id -> name mapping from Datumaro categories."""
    return {
        i: label["name"]
        for i, label in enumerate(data["categories"]["label"]["labels"])
    }
```

### 4.2 Image Dimension Destructuring

```python
# CRITICAL: Datumaro size is [height, width], not [width, height]
h, w = item["image"]["size"]
```

### 4.3 Annotation Iteration

```python
# Datumaro: annotations nested per item
for item in data["items"]:
    h, w = item["image"]["size"]
    for ann in item["annotations"]:
        label_name = label_map[ann["label_id"]]
        ...
```

### 4.4 Annotation Type Dispatch

| COCO pattern | Datumaro pattern |
|---|---|
| `"segmentation" in ann` | `ann["type"] == "polygon"` |
| `"bbox" in ann` | `ann["type"] == "bbox"` |
| `"keypoints" in ann` | `ann["type"] == "skeleton"` |
| `ann["segmentation"]` (list of polygons) | `ann["points"]` (flat coordinate list) |
| `ann["bbox"]` → `[x, y, w, h]` | `ann["bbox"]` → `[x, y, w, h]` (same format) |
| `ann["category_id"]` | `ann["label_id"]` |
| `ann.get("area", 0)` | `polygon_area(ann["points"])` (computed) |

### 4.5 Area Computation

```python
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
```

### 4.6 Skeleton Keypoint Count Validation

| Skeleton Label | Expected Keypoints | Expected `len(ann["points"])` |
|---|---|---|
| `roll-keypoints` (label_id 35) | 4 | 12 (4 × 3 triplets) |
| `clamp-2-arm` (label_id 4) | 12 | 36 (12 × 3 triplets) |
| `clamp-3-arm` (label_id 17) | 16 | 48 (16 × 3 triplets) |

### 4.7 Attribute Validation on Bboxes

Datumaro attribute keys (kebab-case):

**All forklift bboxes (base):**
- `clamp-type`: `"2-arm"` | `"3-arm"`
- `occlusion-level`: `"none"` | `"partial"` | `"heavy"`

**`forklift-with-roll` bboxes (conditional, 7 total including base):**
- `roll-count`: float (e.g., `3.0`)
- `pads-centered-vertically`: bool
- `pads-centered-horizontally`: bool
- `clamp-roll-v-aligned`: bool
- `floor-roll-v-aligned`: bool

Note: `occluded` (bool) and `rotation` (float) also appear on bbox annotations but are CVAT system attributes, not PRH-specific. Attribute validation tests should check the PRH attributes listed above, not these system fields.

## 5. Risks and Mitigations

| Risk | Severity | Mitigation |
|---|---|---|
| `image.size` is `[h, w]` not `[w, h]` | High — silent geometry bugs | Explicit `h, w = item["image"]["size"]` destructuring everywhere. Code review checkpoint. |
| `label_id` is positional | Medium — wrong class if labels reorder | `build_label_map()` resolves by index. Tests validate expected label names at specific indices. |
| No `area` field on annotations | Medium — tests that used `ann["area"]` break | `polygon_area()` helper computes from points. |
| Attribute key naming differences | Low — kebab-case vs old mixed case | Tests validate against actual Datumaro keys. Strategy doc updated to match. |
| Skeleton point encoding | Low — same triplet format as COCO | Verified from sample: `[x, y, v, ...]` with `v ∈ {0, 1, 2}`. |

## 6. Dependency Changes

| Remove | Add | Reason |
|---|---|---|
| `pycocotools` | — | No longer needed; Datumaro JSON parsed with stdlib `json` |

## 7. Test Data Fixtures

Referenced in test cases doc (not yet created in repo):

- `tests/fixtures/pilot_coco_v2.json` → `tests/fixtures/pilot_datumaro_v2.json`
- `tests/fixtures/negative_cases/` → schemas updated for Datumaro format

## 8. Reference

- Sample Datumaro export: `datumaro_json_format.json` (root of repo)
- Current v2 strategy: `docs/prh/test-strategy-prh-keypoints-v2.md`
- Current test cases: `tests/prh/test_cases_US_E1_02.md`
