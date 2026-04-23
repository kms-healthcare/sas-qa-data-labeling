# QA Verification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the full QA verification strategy defined in `requirements/brd/QA_Verification_Enstructure_DataLabeling.md` — aligning the automated pytest suite to the v2 PRH taxonomy and adding all missing test coverage, then creating manual QA artifacts (checklists and templates) for the annotation team.

**Architecture:** Foundation work first (taxonomy, markers, new validator functions, synthetic fixtures), then per-epic test additions layered on top. All new validator logic lives in `tests/common/coco_validator.py`; test files consume it. Manual artifacts are standalone markdown files with no code dependency.

**Tech Stack:** Python 3.11, pytest 9.x, COCO JSON format, pytest markers, standard library only for validator logic (no new dependencies).

---

## File Map

### Modified files
| File | What changes |
|---|---|
| `tests/pytest.ini` | Register 7 new markers |
| `tests/conftest.py` | Add FIXTURES_DIR + 5 session-scoped fixture loaders |
| `tests/common/fixtures.py` | Replace v1 `PRH_CLASSES` with v2 taxonomy |
| `tests/common/coco_validator.py` | Add 5 new validation functions + 2 bbox helpers |
| `tests/prh/test_frame_extraction.py` | Add `blurry_skip` exclusion tests |
| `tests/prh/test_prelabeling.py` | Update `PRH_CLASSES` reference |
| `tests/prh/test_annotation_export.py` | Update `PRH_CLASSES`; add 7 new test classes |
| `tests/prh/test_training_pipeline.py` | Update `PRH_CLASSES` |
| `tests/prh/test_model_evaluation.py` | Update `PRH_CLASSES`; reclassify to advisory |
| `tests/prh/test_e2e_pipeline.py` | Update `PRH_CLASSES`; add consolidated package test |
| `tests/prh/conftest.py` | Register `--prh-yolo-dir` CLI option |

### Created files
| File | Purpose |
|---|---|
| `tests/common/test_coco_validator.py` | Unit tests for all COCO validator functions |
| `tests/common/yolo_validator.py` | YOLO format validation helper |
| `tests/common/test_yolo_validator.py` | Unit tests for YOLO validator |
| `tests/fixtures/prh/coco_forklift_v2.json` | Valid v2 forklift bbox export fixture |
| `tests/fixtures/prh/coco_roll_keypoints.json` | Valid 4-point roll keypoint fixture |
| `tests/fixtures/prh/coco_clamp_keypoints.json` | Valid 12-pt and 16-pt clamp keypoint fixture |
| `tests/fixtures/prh/coco_roll_segmentation.json` | Valid roll polygon fixture |
| `tests/fixtures/prh/coco_clamp_mask.json` | Valid clamp-mask polygon fixture |
| `docs/prh/qa-checklists/e1-pilot-checklist.md` | Manual QA checklist for E1 |
| `docs/prh/qa-checklists/e2-forklift-detection-checklist.md` | Manual QA checklist for E2 |
| `docs/prh/qa-checklists/e3-roll-keypoints-checklist.md` | Manual QA checklist for E3 |
| `docs/prh/qa-checklists/e4-clamp-keypoints-checklist.md` | Manual QA checklist for E4 |
| `docs/prh/qa-checklists/e5-roll-segmentation-checklist.md` | Manual QA checklist for E5 |
| `docs/prh/qa-checklists/e6-clamp-segmentation-checklist.md` | Manual QA checklist for E6 |
| `docs/prh/qa-templates/batch-qa-report-template.md` | QA sign-off report template |
| `docs/prh/qa-templates/annotator-calibration-signoff.md` | Per-annotator calibration sign-off form |
| `docs/prh/qa-templates/schema-gap-report-template.md` | Schema gap documentation template |

---

## Part A: Automated Test Suite

---

### Task 1: Register pytest markers

**Files:**
- Modify: `tests/pytest.ini`

- [ ] **Step 1: Add 7 new markers to pytest.ini**

  Replace the `markers` block with:

  ```ini
  [pytest]
  markers =
      smoke: Quick sanity checks
      critical: Must-pass quality gates
      slow: Long-running tests (model training, full video processing)
      prh: Paper Roll Handling pipeline tests
      annotation_critical: Hard blockers before training can begin
      annotation_advisory: Report-only annotation observations
      schema: Category, keypoint-schema, and export-structure checks
      geometry: Polygon, bbox, and keypoint-geometry checks
      attributes: Attribute completeness and consistency checks
      edgecase: Manual-defined difficult scenarios
      quality_temp_gate: Temporary metric checks pending QA sign-off
  testpaths = tests
  addopts = -v --tb=short
  ```

- [ ] **Step 2: Verify no marker warnings**

  Run: `pytest --co -q 2>&1 | head -30`

  Expected: No `PytestUnknownMarkWarning` lines. Collection output lists existing tests.

- [ ] **Step 3: Commit**

  ```bash
  git add tests/pytest.ini
  git commit -m "test: register v2 pytest markers for annotation QA strategy"
  ```

---

### Task 2: Align PRH_CLASSES to v2 taxonomy

**Files:**
- Modify: `tests/common/fixtures.py`
- Modify: `tests/prh/test_annotation_export.py`
- Modify: `tests/prh/test_prelabeling.py`
- Modify: `tests/prh/test_training_pipeline.py`
- Modify: `tests/prh/test_model_evaluation.py`
- Modify: `tests/prh/test_e2e_pipeline.py`

The v1 classes (`paper_roll`, `clamp_single`, `clamp_multi`, `clamp_aligned`, `clamp_misaligned`) do not exist in CVAT's v2 export. Every test that asserts these classes are present will fail against real data. We replace the single-list constant with per-model-type lists because v2 has different classes for each annotation type.

- [ ] **Step 1: Update `tests/common/fixtures.py`**

  Replace the `PRH_CLASSES` block and `get_prh_classes()`:

  ```python
  # v2 taxonomy — one list per annotation type
  PRH_BBOX_CLASSES = ["forklift-with-roll", "forklift-no-roll"]

  PRH_KEYPOINT_CLASSES = ["clamp-2-arm", "clamp-3-arm"]
  # Paper roll keypoints are instance-based; category name is "paper-roll-keypoints"
  PRH_ROLL_KEYPOINT_CLASS = "paper-roll-keypoints"

  PRH_MASK_CLASSES = ["clamp-mask"]
  # Paper roll segmentation instances use "paper-roll-mask"
  PRH_ROLL_MASK_CLASS = "paper-roll-mask"

  # All v2 class names across all 5 model types (used for consolidated validation)
  PRH_ALL_CLASSES = (
      PRH_BBOX_CLASSES
      + [PRH_ROLL_KEYPOINT_CLASS]
      + PRH_KEYPOINT_CLASSES
      + [PRH_ROLL_MASK_CLASS]
      + PRH_MASK_CLASSES
  )


  def get_prh_classes() -> list[str]:
      """Return all PRH v2 class names (used for backwards-compat fixture)."""
      return list(PRH_ALL_CLASSES)
  ```

- [ ] **Step 2: Update PRH_CLASSES in test_annotation_export.py**

  Replace the top-of-file `PRH_CLASSES` constant:

  ```python
  from tests.common.fixtures import (
      PRH_BBOX_CLASSES,
      PRH_KEYPOINT_CLASSES,
      PRH_MASK_CLASSES,
      PRH_ROLL_KEYPOINT_CLASS,
      PRH_ROLL_MASK_CLASS,
      PRH_ALL_CLASSES,
  )
  ```

  Delete the local `PRH_CLASSES = [...]` block. Update `TestPrhClassCompleteness.test_all_prh_classes_present` to validate per-export-type using `PRH_BBOX_CLASSES` (or the appropriate list for the export being tested). For now, change the assertion to use `PRH_ALL_CLASSES` — this will be refined per task below.

- [ ] **Step 3: Update PRH_CLASSES in remaining test files**

  In each of `test_prelabeling.py`, `test_training_pipeline.py`, `test_model_evaluation.py`, `test_e2e_pipeline.py`:

  Remove the local `PRH_CLASSES = [...]` block and add at the top:

  ```python
  from tests.common.fixtures import PRH_ALL_CLASSES as PRH_CLASSES
  ```

- [ ] **Step 4: Verify collection still works**

  Run: `pytest tests/ --co -q 2>&1 | tail -10`

  Expected: Tests collect without `ImportError` or `AttributeError`. Some tests may now report skip or fail at runtime (that is expected — the fixtures and real data are not yet updated).

- [ ] **Step 5: Commit**

  ```bash
  git add tests/common/fixtures.py tests/prh/test_annotation_export.py \
          tests/prh/test_prelabeling.py tests/prh/test_training_pipeline.py \
          tests/prh/test_model_evaluation.py tests/prh/test_e2e_pipeline.py
  git commit -m "test: align PRH_CLASSES to v2 taxonomy across all test files"
  ```

---

### Task 3: Validator — forklift attribute validation

**Files:**
- Create: `tests/common/test_coco_validator.py`
- Modify: `tests/common/coco_validator.py`

CVAT exports annotation-level attributes inside each annotation's `attributes` dict. The validator checks completeness and conditional logic per the BRD Section 7 attribute schema.

- [ ] **Step 1: Write the failing unit test**

  Create `tests/common/test_coco_validator.py`:

  ```python
  """Unit tests for coco_validator validation functions."""
  import pytest
  from tests.common.coco_validator import validate_forklift_attributes


  def _make_ann(category_name: str, attributes: dict) -> dict:
      return {"id": 1, "image_id": 1, "category_id": 1,
              "_category_name": category_name, "attributes": attributes,
              "bbox": [0, 0, 100, 100]}


  class TestValidateForkiftAttributes:
      BASE_ATTRS = {"Clamp Type": "2-arm", "Occlusion Level": "None"}
      ROLL_ATTRS = {
          **BASE_ATTRS,
          "Roll Count": 1,
          "pads-centered-vertically": "True",
          "pads-centered-horizontally": "True",
          "clamp-roll-v-aligned": "True",
          "floor-roll-v-aligned": "False",
      }

      def test_valid_forklift_no_roll(self):
          ann = _make_ann("forklift-no-roll", self.BASE_ATTRS)
          assert validate_forklift_attributes(ann) == []

      def test_valid_forklift_with_roll(self):
          ann = _make_ann("forklift-with-roll", self.ROLL_ATTRS)
          assert validate_forklift_attributes(ann) == []

      def test_missing_clamp_type(self):
          attrs = {k: v for k, v in self.BASE_ATTRS.items() if k != "Clamp Type"}
          ann = _make_ann("forklift-no-roll", attrs)
          errors = validate_forklift_attributes(ann)
          assert any("Clamp Type" in e for e in errors)

      def test_missing_occlusion_level(self):
          attrs = {k: v for k, v in self.BASE_ATTRS.items() if k != "Occlusion Level"}
          ann = _make_ann("forklift-no-roll", attrs)
          errors = validate_forklift_attributes(ann)
          assert any("Occlusion Level" in e for e in errors)

      def test_forklift_with_roll_missing_roll_count(self):
          attrs = {k: v for k, v in self.ROLL_ATTRS.items() if k != "Roll Count"}
          ann = _make_ann("forklift-with-roll", attrs)
          errors = validate_forklift_attributes(ann)
          assert any("Roll Count" in e for e in errors)

      def test_forklift_with_roll_missing_alignment_flag(self):
          attrs = {k: v for k, v in self.ROLL_ATTRS.items()
                   if k != "pads-centered-vertically"}
          ann = _make_ann("forklift-with-roll", attrs)
          errors = validate_forklift_attributes(ann)
          assert any("pads-centered-vertically" in e for e in errors)
  ```

- [ ] **Step 2: Run test to verify it fails**

  Run: `pytest tests/common/test_coco_validator.py::TestValidateForkiftAttributes -v`

  Expected: `ImportError: cannot import name 'validate_forklift_attributes'`

- [ ] **Step 3: Implement `validate_forklift_attributes` in coco_validator.py**

  Add to `tests/common/coco_validator.py`:

  ```python
  _BASE_FORKLIFT_ATTRS = {"Clamp Type", "Occlusion Level"}
  _ROLL_ONLY_ATTRS = {
      "Roll Count",
      "pads-centered-vertically",
      "pads-centered-horizontally",
      "clamp-roll-v-aligned",
      "floor-roll-v-aligned",
  }


  def validate_forklift_attributes(annotation: dict) -> list[str]:
      """Validate CVAT attribute completeness on a forklift bounding-box annotation.

      annotation must have '_category_name' (str) and 'attributes' (dict) keys.
      Returns a list of error strings; empty list means valid.
      """
      errors: list[str] = []
      category = annotation.get("_category_name", "")
      attrs: dict = annotation.get("attributes", {})
      ann_id = annotation.get("id", "?")

      for attr in _BASE_FORKLIFT_ATTRS:
          if attr not in attrs or attrs[attr] in (None, ""):
              errors.append(
                  f"ann_id={ann_id}: missing required attribute '{attr}' "
                  f"on {category}"
              )

      if category == "forklift-with-roll":
          for attr in _ROLL_ONLY_ATTRS:
              if attr not in attrs or attrs[attr] in (None, ""):
                  errors.append(
                      f"ann_id={ann_id}: missing conditional attribute '{attr}' "
                      f"on forklift-with-roll"
                  )

      return errors
  ```

- [ ] **Step 4: Run tests to verify they pass**

  Run: `pytest tests/common/test_coco_validator.py::TestValidateForkiftAttributes -v`

  Expected: 6 tests PASSED.

- [ ] **Step 5: Commit**

  ```bash
  git add tests/common/coco_validator.py tests/common/test_coco_validator.py
  git commit -m "test: add validate_forklift_attributes to coco_validator (PRH-R6)"
  ```

---

### Task 4: Validator — keypoint validation

**Files:**
- Modify: `tests/common/test_coco_validator.py`
- Modify: `tests/common/coco_validator.py`

COCO keypoints are stored as a flat list `[x1, y1, v1, x2, y2, v2, ...]` in `annotation["keypoints"]`. Each group of 3 is `(x, y, visibility)` where visibility 0=unlabeled, 1=occluded, 2=visible. The `categories` entry defines the skeleton under `keypoints: ["name1", "name2", ...]`.

- [ ] **Step 1: Write the failing unit tests**

  Append to `tests/common/test_coco_validator.py`:

  ```python
  from tests.common.coco_validator import (
      validate_roll_keypoints,
      validate_clamp_keypoints,
  )

  ROLL_KP_NAMES = ["Top_Left", "Top_Right", "Bottom_Left", "Bottom_Right"]
  CLAMP_2ARM_KP_NAMES = [
      "base-LL", "arm-LL", "base-LU", "arm-LU",
      "base-RL", "arm-RL", "base-RU", "arm-RU",
      "pad-LL", "pad-LU", "pad-RL", "pad-RU",
  ]
  CLAMP_3ARM_KP_NAMES = CLAMP_2ARM_KP_NAMES + [
      "base-LM", "arm-LM", "base-RM", "arm-RM",
  ]


  def _make_kp_ann(ann_id: int, keypoints: list, num_keypoints: int) -> dict:
      return {"id": ann_id, "image_id": 1, "category_id": 1,
              "keypoints": keypoints, "num_keypoints": num_keypoints}


  class TestValidateRollKeypoints:
      def _valid_kps(self) -> list:
          # 4 visible keypoints: [x, y, 2] * 4
          return [10, 10, 2, 20, 10, 2, 10, 20, 2, 20, 20, 2]

      def test_valid_4_keypoints(self):
          ann = _make_kp_ann(1, self._valid_kps(), 4)
          assert validate_roll_keypoints(ann, ROLL_KP_NAMES) == []

      def test_occluded_keypoint_allowed(self):
          kps = [10, 10, 1, 20, 10, 2, 10, 20, 2, 20, 20, 2]  # one occluded
          ann = _make_kp_ann(1, kps, 3)
          assert validate_roll_keypoints(ann, ROLL_KP_NAMES) == []

      def test_wrong_count_3_keypoints(self):
          kps = [10, 10, 2, 20, 10, 2, 10, 20, 2]  # only 3
          ann = _make_kp_ann(1, kps, 3)
          errors = validate_roll_keypoints(ann, ROLL_KP_NAMES)
          assert any("4" in e for e in errors)

      def test_missing_keypoint_visibility_0_is_violation(self):
          # visibility=0 means "not labeled" — a missing point, should error
          kps = [10, 10, 2, 20, 10, 2, 10, 20, 2, 0, 0, 0]  # 4th is unlabeled
          ann = _make_kp_ann(1, kps, 3)
          errors = validate_roll_keypoints(ann, ROLL_KP_NAMES)
          assert any("unlabeled" in e.lower() or "visibility=0" in e for e in errors)


  class TestValidateClampKeypoints:
      def _make_kps(self, n: int) -> list:
          return [10 * i, 10, 2 for i in range(n)] if False else \
                 [val for i in range(n) for val in (10 * i, 10, 2)]

      def test_valid_12_point_clamp(self):
          ann = _make_kp_ann(1, self._make_kps(12), 12)
          assert validate_clamp_keypoints(ann, "clamp-2-arm", CLAMP_2ARM_KP_NAMES) == []

      def test_valid_16_point_clamp(self):
          ann = _make_kp_ann(1, self._make_kps(16), 16)
          assert validate_clamp_keypoints(ann, "clamp-3-arm", CLAMP_3ARM_KP_NAMES) == []

      def test_wrong_count_11_for_2arm(self):
          ann = _make_kp_ann(1, self._make_kps(11), 11)
          errors = validate_clamp_keypoints(ann, "clamp-2-arm", CLAMP_2ARM_KP_NAMES)
          assert any("12" in e for e in errors)

      def test_wrong_count_17_for_3arm(self):
          ann = _make_kp_ann(1, self._make_kps(17), 17)
          errors = validate_clamp_keypoints(ann, "clamp-3-arm", CLAMP_3ARM_KP_NAMES)
          assert any("16" in e for e in errors)
  ```

- [ ] **Step 2: Run tests to verify they fail**

  Run: `pytest tests/common/test_coco_validator.py -k "Keypoints" -v`

  Expected: `ImportError` for the two new functions.

- [ ] **Step 3: Implement `validate_roll_keypoints` and `validate_clamp_keypoints`**

  Append to `tests/common/coco_validator.py`:

  ```python
  _CLAMP_2ARM_KP_COUNT = 12
  _CLAMP_3ARM_KP_COUNT = 16


  def validate_roll_keypoints(
      annotation: dict, expected_names: list[str]
  ) -> list[str]:
      """Validate a paper-roll keypoint annotation.

      Checks that the flat keypoints list encodes exactly len(expected_names)
      keypoints and that none have visibility=0 (unlabeled).
      annotation["keypoints"] is the flat COCO list [x,y,v, x,y,v, ...].
      """
      errors: list[str] = []
      ann_id = annotation.get("id", "?")
      kps: list = annotation.get("keypoints", [])
      expected_count = len(expected_names)

      if len(kps) % 3 != 0:
          errors.append(
              f"ann_id={ann_id}: keypoints length {len(kps)} is not divisible by 3"
          )
          return errors

      actual_count = len(kps) // 3
      if actual_count != expected_count:
          errors.append(
              f"ann_id={ann_id}: expected {expected_count} keypoints, "
              f"got {actual_count}"
          )

      for i in range(actual_count):
          v = kps[i * 3 + 2]
          if v == 0:
              name = expected_names[i] if i < len(expected_names) else f"kp[{i}]"
              errors.append(
                  f"ann_id={ann_id}: keypoint '{name}' (index {i}) has "
                  f"visibility=0 (unlabeled) — must be 1 (occluded) or 2 (visible)"
              )

      return errors


  def validate_clamp_keypoints(
      annotation: dict, clamp_class: str, expected_names: list[str]
  ) -> list[str]:
      """Validate a clamp keypoint annotation.

      Enforces exact keypoint count: 12 for clamp-2-arm, 16 for clamp-3-arm.
      """
      errors: list[str] = []
      ann_id = annotation.get("id", "?")
      kps: list = annotation.get("keypoints", [])
      expected_count = (
          _CLAMP_2ARM_KP_COUNT if clamp_class == "clamp-2-arm"
          else _CLAMP_3ARM_KP_COUNT
      )

      if len(kps) % 3 != 0:
          errors.append(
              f"ann_id={ann_id}: keypoints length {len(kps)} is not divisible by 3"
          )
          return errors

      actual_count = len(kps) // 3
      if actual_count != expected_count:
          errors.append(
              f"ann_id={ann_id} ({clamp_class}): expected {expected_count} "
              f"keypoints, got {actual_count}"
          )

      for i in range(min(actual_count, len(expected_names))):
          v = kps[i * 3 + 2]
          if v == 0:
              errors.append(
                  f"ann_id={ann_id}: clamp keypoint '{expected_names[i]}' "
                  f"has visibility=0 — must be 1 or 2"
              )

      return errors
  ```

- [ ] **Step 4: Run tests to verify they pass**

  Run: `pytest tests/common/test_coco_validator.py -k "Keypoints" -v`

  Expected: All 8 tests PASSED.

- [ ] **Step 5: Commit**

  ```bash
  git add tests/common/coco_validator.py tests/common/test_coco_validator.py
  git commit -m "test: add roll and clamp keypoint validators (PRH-R3, PRH-R5)"
  ```

---

### Task 5: Validator — instance overlap check

**Files:**
- Modify: `tests/common/test_coco_validator.py`
- Modify: `tests/common/coco_validator.py`

Instance separation is a hard block for roll segmentation (PRH-R4). Two roll masks sharing more than a trivial overlap indicates merged instances.

- [ ] **Step 1: Write the failing unit test**

  Append to `tests/common/test_coco_validator.py`:

  ```python
  from tests.common.coco_validator import check_instance_overlap


  class TestCheckInstanceOverlap:
      def _polygon_ann(self, ann_id: int, polygon: list[float]) -> dict:
          return {"id": ann_id, "image_id": 1, "category_id": 1,
                  "segmentation": [polygon], "bbox": [0, 0, 10, 10]}

      def test_non_overlapping_polygons_ok(self):
          a1 = self._polygon_ann(1, [0, 0, 10, 0, 10, 10, 0, 10])  # left box
          a2 = self._polygon_ann(2, [20, 0, 30, 0, 30, 10, 20, 10])  # right box
          assert check_instance_overlap([a1, a2]) == []

      def test_identical_polygons_flagged(self):
          poly = [0, 0, 10, 0, 10, 10, 0, 10]
          a1 = self._polygon_ann(1, poly)
          a2 = self._polygon_ann(2, poly)
          errors = check_instance_overlap([a1, a2])
          assert len(errors) > 0

      def test_single_annotation_no_error(self):
          a1 = self._polygon_ann(1, [0, 0, 10, 0, 10, 10, 0, 10])
          assert check_instance_overlap([a1]) == []
  ```

- [ ] **Step 2: Run test to verify it fails**

  Run: `pytest tests/common/test_coco_validator.py::TestCheckInstanceOverlap -v`

  Expected: `ImportError: cannot import name 'check_instance_overlap'`

- [ ] **Step 3: Implement `check_instance_overlap`**

  Append to `tests/common/coco_validator.py`:

  ```python
  def _polygon_bbox(polygon: list[float]) -> tuple[float, float, float, float]:
      """Return (x_min, y_min, x_max, y_max) bounding box of polygon coords."""
      xs = polygon[0::2]
      ys = polygon[1::2]
      return min(xs), min(ys), max(xs), max(ys)


  def _bbox_iou(
      a: tuple[float, float, float, float],
      b: tuple[float, float, float, float],
  ) -> float:
      """Intersection-over-union of two axis-aligned bounding boxes."""
      ix1 = max(a[0], b[0])
      iy1 = max(a[1], b[1])
      ix2 = min(a[2], b[2])
      iy2 = min(a[3], b[3])
      if ix2 <= ix1 or iy2 <= iy1:
          return 0.0
      inter = (ix2 - ix1) * (iy2 - iy1)
      area_a = (a[2] - a[0]) * (a[3] - a[1])
      area_b = (b[2] - b[0]) * (b[3] - b[1])
      union = area_a + area_b - inter
      return inter / union if union > 0 else 0.0


  def check_instance_overlap(
      annotations: list[dict], iou_threshold: float = 0.5
  ) -> list[str]:
      """Check that no two segmentation masks overlap more than iou_threshold.

      Uses polygon bounding-box IoU as a fast approximation.
      Returns error strings for pairs that exceed the threshold.
      """
      errors: list[str] = []
      bboxes: list[tuple] = []

      for ann in annotations:
          segs = ann.get("segmentation", [])
          if segs and isinstance(segs[0], list):
              bboxes.append((ann["id"], _polygon_bbox(segs[0])))
          else:
              bboxes.append((ann["id"], None))

      for i in range(len(bboxes)):
          for j in range(i + 1, len(bboxes)):
              id_i, bb_i = bboxes[i]
              id_j, bb_j = bboxes[j]
              if bb_i is None or bb_j is None:
                  continue
              iou = _bbox_iou(bb_i, bb_j)
              if iou > iou_threshold:
                  errors.append(
                      f"ann_id={id_i} and ann_id={id_j} overlap with "
                      f"IoU={iou:.2f} > threshold={iou_threshold:.2f} "
                      f"— likely merged instances"
                  )

      return errors
  ```

- [ ] **Step 4: Run tests to verify they pass**

  Run: `pytest tests/common/test_coco_validator.py::TestCheckInstanceOverlap -v`

  Expected: 3 tests PASSED.

- [ ] **Step 5: Commit**

  ```bash
  git add tests/common/coco_validator.py tests/common/test_coco_validator.py
  git commit -m "test: add instance overlap checker for roll segmentation (PRH-R4)"
  ```

---

### Task 6: Create synthetic COCO fixtures

**Files:**
- Create: `tests/fixtures/prh/coco_forklift_v2.json`
- Create: `tests/fixtures/prh/coco_roll_keypoints.json`
- Create: `tests/fixtures/prh/coco_clamp_keypoints.json`
- Create: `tests/fixtures/prh/coco_roll_segmentation.json`
- Create: `tests/fixtures/prh/coco_clamp_mask.json`
- Modify: `tests/conftest.py`

These are minimal but schema-valid COCO JSON files checked into the repo. They let the new test functions run without needing a real CVAT export.

- [ ] **Step 1: Create the fixture directories**

  Run:
  ```bash
  mkdir -p tests/fixtures/prh
  ```

  Expected: directories created. `tests/fixtures/` did not exist before — this step creates both levels.

- [ ] **Step 2: Create `tests/fixtures/prh/coco_forklift_v2.json`**

  ```json
  {
    "images": [
      {"id": 1, "file_name": "frame_001.jpg", "width": 1920, "height": 1080}
    ],
    "categories": [
      {"id": 1, "name": "forklift-with-roll", "supercategory": "forklift"},
      {"id": 2, "name": "forklift-no-roll", "supercategory": "forklift"}
    ],
    "annotations": [
      {
        "id": 1, "image_id": 1, "category_id": 1,
        "bbox": [100, 200, 400, 600], "area": 240000,
        "attributes": {
          "Clamp Type": "2-arm", "Occlusion Level": "None",
          "Roll Count": 1, "pads-centered-vertically": "True",
          "pads-centered-horizontally": "True",
          "clamp-roll-v-aligned": "True", "floor-roll-v-aligned": "False"
        },
        "segmentation": [], "iscrowd": 0
      },
      {
        "id": 2, "image_id": 1, "category_id": 2,
        "bbox": [1000, 300, 300, 500], "area": 150000,
        "attributes": {
          "Clamp Type": "3-arm", "Occlusion Level": "Partial"
        },
        "segmentation": [], "iscrowd": 0
      }
    ]
  }
  ```

- [ ] **Step 3: Create `tests/fixtures/prh/coco_roll_keypoints.json`**

  ```json
  {
    "images": [
      {"id": 1, "file_name": "frame_001.jpg", "width": 1920, "height": 1080}
    ],
    "categories": [
      {
        "id": 1, "name": "paper-roll-keypoints", "supercategory": "roll",
        "keypoints": ["Top_Left", "Top_Right", "Bottom_Left", "Bottom_Right"],
        "skeleton": []
      }
    ],
    "annotations": [
      {
        "id": 1, "image_id": 1, "category_id": 1,
        "keypoints": [100, 200, 2, 300, 200, 2, 100, 400, 2, 300, 400, 2],
        "num_keypoints": 4,
        "bbox": [100, 200, 200, 200], "area": 40000,
        "segmentation": [], "iscrowd": 0
      }
    ]
  }
  ```

- [ ] **Step 4: Create `tests/fixtures/prh/coco_clamp_keypoints.json`**

  ```json
  {
    "images": [
      {"id": 1, "file_name": "frame_001.jpg", "width": 1920, "height": 1080}
    ],
    "categories": [
      {
        "id": 1, "name": "clamp-2-arm", "supercategory": "clamp",
        "keypoints": [
          "base-LL", "arm-LL", "base-LU", "arm-LU",
          "base-RL", "arm-RL", "base-RU", "arm-RU",
          "pad-LL", "pad-LU", "pad-RL", "pad-RU"
        ],
        "skeleton": []
      },
      {
        "id": 2, "name": "clamp-3-arm", "supercategory": "clamp",
        "keypoints": [
          "base-LL", "arm-LL", "base-LU", "arm-LU",
          "base-RL", "arm-RL", "base-RU", "arm-RU",
          "pad-LL", "pad-LU", "pad-RL", "pad-RU",
          "base-LM", "arm-LM", "base-RM", "arm-RM"
        ],
        "skeleton": []
      }
    ],
    "annotations": [
      {
        "id": 1, "image_id": 1, "category_id": 1,
        "keypoints": [
          50, 100, 2, 80, 110, 2, 50, 200, 2, 80, 210, 2,
          200, 100, 2, 230, 110, 2, 200, 200, 2, 230, 210, 2,
          60, 150, 2, 60, 180, 2, 220, 150, 2, 220, 180, 2
        ],
        "num_keypoints": 12,
        "bbox": [50, 100, 180, 110], "area": 19800,
        "segmentation": [], "iscrowd": 0
      }
    ]
  }
  ```

- [ ] **Step 5: Create `tests/fixtures/prh/coco_roll_segmentation.json`**

  ```json
  {
    "images": [
      {"id": 1, "file_name": "frame_001.jpg", "width": 1920, "height": 1080}
    ],
    "categories": [
      {"id": 1, "name": "paper-roll-mask", "supercategory": "roll"}
    ],
    "annotations": [
      {
        "id": 1, "image_id": 1, "category_id": 1,
        "segmentation": [[100, 200, 300, 200, 300, 400, 100, 400]],
        "bbox": [100, 200, 200, 200], "area": 40000, "iscrowd": 0
      },
      {
        "id": 2, "image_id": 1, "category_id": 1,
        "segmentation": [[400, 200, 600, 200, 600, 400, 400, 400]],
        "bbox": [400, 200, 200, 200], "area": 40000, "iscrowd": 0
      }
    ]
  }
  ```

- [ ] **Step 6: Create `tests/fixtures/prh/coco_clamp_mask.json`**

  ```json
  {
    "images": [
      {"id": 1, "file_name": "frame_001.jpg", "width": 1920, "height": 1080}
    ],
    "categories": [
      {"id": 1, "name": "clamp-mask", "supercategory": "clamp"}
    ],
    "annotations": [
      {
        "id": 1, "image_id": 1, "category_id": 1,
        "segmentation": [[50, 100, 250, 100, 250, 300, 200, 320, 100, 320, 50, 300]],
        "bbox": [50, 100, 200, 220], "area": 44000, "iscrowd": 0
      }
    ]
  }
  ```

- [ ] **Step 7: Add fixture-loading helpers to `tests/conftest.py`**

  Add `import json` to the existing imports block at the top of `tests/conftest.py` (alongside the existing `import pytest` and `from pathlib import Path`). Then append the fixture functions at the bottom of the file:

  ```python
  FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures" / "prh"


  @pytest.fixture(scope="session")
  def prh_fixtures_dir() -> Path:
      """Absolute path to the PRH synthetic COCO fixture directory."""
      return FIXTURES_DIR


  def _load_fixture(name: str) -> dict:
      path = FIXTURES_DIR / name
      with path.open("r", encoding="utf-8") as f:
          return json.load(f)


  @pytest.fixture(scope="session")
  def forklift_fixture() -> dict:
      return _load_fixture("coco_forklift_v2.json")


  @pytest.fixture(scope="session")
  def roll_keypoints_fixture() -> dict:
      return _load_fixture("coco_roll_keypoints.json")


  @pytest.fixture(scope="session")
  def clamp_keypoints_fixture() -> dict:
      return _load_fixture("coco_clamp_keypoints.json")


  @pytest.fixture(scope="session")
  def roll_segmentation_fixture() -> dict:
      return _load_fixture("coco_roll_segmentation.json")


  @pytest.fixture(scope="session")
  def clamp_mask_fixture() -> dict:
      return _load_fixture("coco_clamp_mask.json")
  ```

- [ ] **Step 8: Verify fixtures load correctly**

  Run: `pytest tests/ --co -q 2>&1 | grep "ERROR\|error" | head -10`

  Expected: No fixture loading errors. If a JSON parse error appears, fix the malformed fixture.

- [ ] **Step 9: Commit**

  ```bash
  git add tests/fixtures/ tests/conftest.py
  git commit -m "test: add synthetic COCO fixtures for v2 PRH annotation types"
  ```

---

### Task 7: E2 — Frame extraction blurry_skip tests

**Files:**
- Modify: `tests/prh/test_frame_extraction.py`

PRH-R1 requires that `blurry_skip` frames are excluded from CVAT upload and logged. The test reads an extraction log file (JSON or text) produced by the extraction script.

- [ ] **Step 1: Write the failing test**

  Append to `tests/prh/test_frame_extraction.py`:

  ```python
  @pytest.mark.annotation_critical
  @pytest.mark.prh
  class TestBlurrySkipExclusion:
      """Validate that blurry frames are tagged and excluded (PRH-R1)."""

      def test_extraction_log_exists(self, frames_output_dir: Path):
          """Frame extraction should produce a session log file."""
          log_file = frames_output_dir / "extraction_log.json"
          assert log_file.exists(), (
              f"extraction_log.json not found in {frames_output_dir}. "
              "The extraction script must write a log with blurry_skip counts."
          )

      def test_blurry_skip_count_logged(self, frames_output_dir: Path):
          """Extraction log must record blurry_skip frame count."""
          log_file = frames_output_dir / "extraction_log.json"
          if not log_file.exists():
              pytest.skip("extraction_log.json not present")

          import json
          with log_file.open() as f:
              log = json.load(f)

          assert "blurry_skip_count" in log, (
              "extraction_log.json missing 'blurry_skip_count' key. "
              "Extraction script must log how many frames were tagged blurry_skip."
          )
          assert isinstance(log["blurry_skip_count"], int)

      def test_no_blurry_frames_in_upload_set(self, frames_output_dir: Path):
          """No frame tagged blurry_skip should appear in the upload directory."""
          blurry_files = list(frames_output_dir.glob("*blurry_skip*"))
          assert len(blurry_files) == 0, (
              f"{len(blurry_files)} blurry_skip-tagged frames found in upload dir: "
              f"{[f.name for f in blurry_files[:5]]}. "
              "These must be excluded before CVAT upload."
          )
  ```

- [ ] **Step 2: Run to verify it fails**

  Run: `pytest tests/prh/test_frame_extraction.py::TestBlurrySkipExclusion -v`

  Expected: `test_extraction_log_exists` FAILED (no log file in tmp_path), `test_no_blurry_frames_in_upload_set` PASSED (empty dir has no blurry files).

- [ ] **Step 3: Verify tests pass with a mock log**

  Run: `pytest tests/prh/test_frame_extraction.py::TestBlurrySkipExclusion::test_no_blurry_frames_in_upload_set -v`

  Expected: PASSED. (The log-existence tests skip/fail until a real extraction run is available — this is expected behavior.)

- [ ] **Step 4: Commit**

  ```bash
  git add tests/prh/test_frame_extraction.py
  git commit -m "test: add blurry_skip exclusion validation for frame extraction (PRH-R1)"
  ```

---

### Task 8: E2 — Forklift bbox taxonomy and attribute tests

**Files:**
- Modify: `tests/prh/test_annotation_export.py`

Two new test classes: one for v2 forklift class taxonomy (PRH-R2), one for CVAT attribute completeness (PRH-R6).

- [ ] **Step 1: Write the failing tests using forklift_fixture**

  Append to `tests/prh/test_annotation_export.py`:

  ```python
  from tests.common.coco_validator import validate_forklift_attributes
  from tests.common.fixtures import PRH_BBOX_CLASSES


  @pytest.mark.annotation_critical
  @pytest.mark.schema
  @pytest.mark.prh
  class TestForkiftBboxTaxonomy:
      """Validate forklift bounding box class taxonomy (PRH-R2)."""

      def test_forklift_categories_present(self, forklift_fixture: dict):
          """Export must contain forklift-with-roll and forklift-no-roll categories."""
          errors = validate_categories(forklift_fixture, PRH_BBOX_CLASSES)
          assert errors == [], "\n".join(errors)

      def test_no_unknown_forklift_classes(self, forklift_fixture: dict):
          """Every annotation category must be a known v2 forklift class."""
          cat_id_to_name = {
              c["id"]: c["name"] for c in forklift_fixture.get("categories", [])
          }
          unknown = []
          for ann in forklift_fixture.get("annotations", []):
              name = cat_id_to_name.get(ann["category_id"], "UNKNOWN")
              if name not in PRH_BBOX_CLASSES:
                  unknown.append(
                      f"ann_id={ann['id']}: unknown class '{name}'"
                  )
          assert unknown == [], (
              f"{len(unknown)} annotations use unknown class names:\n"
              + "\n".join(unknown[:10])
          )

      def test_every_image_has_at_least_one_forklift(self, forklift_fixture: dict):
          """Every image in a forklift batch must have at least one bbox annotation."""
          image_ids = {img["id"] for img in forklift_fixture.get("images", [])}
          annotated_ids = {
              ann["image_id"] for ann in forklift_fixture.get("annotations", [])
          }
          missing = image_ids - annotated_ids
          assert missing == set(), (
              f"{len(missing)} images have no forklift annotation: {missing}"
          )


  @pytest.mark.annotation_critical
  @pytest.mark.attributes
  @pytest.mark.prh
  class TestCvatAttributeCompleteness:
      """Validate CVAT attribute completeness on forklift boxes (PRH-R6)."""

      def test_all_forklift_attributes_valid(self, forklift_fixture: dict):
          """Every forklift annotation must have all required attributes."""
          cat_id_to_name = {
              c["id"]: c["name"] for c in forklift_fixture.get("categories", [])
          }
          all_errors = []
          for ann in forklift_fixture.get("annotations", []):
              cat_name = cat_id_to_name.get(ann["category_id"], "")
              if cat_name not in PRH_BBOX_CLASSES:
                  continue
              ann_with_name = {**ann, "_category_name": cat_name}
              errors = validate_forklift_attributes(ann_with_name)
              all_errors.extend(errors)

          assert all_errors == [], (
              f"{len(all_errors)} attribute errors:\n"
              + "\n".join(all_errors[:20])
          )
  ```

- [ ] **Step 2: Verify a bad fixture is rejected**

  Temporarily edit `coco_forklift_v2.json` to remove `"Clamp Type"` from annotation id=1. Run:

  `pytest tests/prh/test_annotation_export.py::TestCvatAttributeCompleteness::test_all_forklift_attributes_valid -v`

  Expected: FAILED with a meaningful error. Revert the fixture.

- [ ] **Step 3: Run to verify the tests pass against the valid fixture**

  Run: `pytest tests/prh/test_annotation_export.py::TestForkiftBboxTaxonomy tests/prh/test_annotation_export.py::TestCvatAttributeCompleteness -v`

  Expected: All 5 tests PASSED (the synthetic fixture is valid).

- [ ] **Step 4: Commit**

  ```bash
  git add tests/prh/test_annotation_export.py
  git commit -m "test: add forklift bbox taxonomy and attribute tests (PRH-R2, PRH-R6)"
  ```

---

### Task 9: E3 — Roll keypoint export tests

**Files:**
- Modify: `tests/prh/test_annotation_export.py`

PRH-R3: every paper roll must have exactly 4 keypoints; occluded keypoints must be present as visibility=1, not absent.

- [ ] **Step 1: Write the failing tests**

  Append to `tests/prh/test_annotation_export.py`:

  ```python
  from tests.common.coco_validator import validate_roll_keypoints
  from tests.common.fixtures import PRH_ROLL_KEYPOINT_CLASS

  _ROLL_KP_NAMES = ["Top_Left", "Top_Right", "Bottom_Left", "Bottom_Right"]


  @pytest.mark.annotation_critical
  @pytest.mark.geometry
  @pytest.mark.prh
  class TestRollKeypointSchema:
      """Validate paper roll keypoint count and occlusion convention (PRH-R3)."""

      def test_roll_keypoint_category_present(self, roll_keypoints_fixture: dict):
          """Export must contain paper-roll-keypoints category."""
          errors = validate_categories(
              roll_keypoints_fixture, [PRH_ROLL_KEYPOINT_CLASS]
          )
          assert errors == [], "\n".join(errors)

      def test_all_roll_keypoints_count_valid(self, roll_keypoints_fixture: dict):
          """Every roll annotation must have exactly 4 keypoints."""
          all_errors = []
          for ann in roll_keypoints_fixture.get("annotations", []):
              if "keypoints" not in ann:
                  continue
              errors = validate_roll_keypoints(ann, _ROLL_KP_NAMES)
              all_errors.extend(errors)

          assert all_errors == [], (
              f"{len(all_errors)} roll keypoint errors:\n"
              + "\n".join(all_errors[:20])
          )

      def test_no_unlabeled_roll_keypoints(self, roll_keypoints_fixture: dict):
          """No roll keypoint may have visibility=0 (unlabeled)."""
          violations = []
          for ann in roll_keypoints_fixture.get("annotations", []):
              kps = ann.get("keypoints", [])
              for i in range(len(kps) // 3):
                  if kps[i * 3 + 2] == 0:
                      violations.append(
                          f"ann_id={ann['id']}: "
                          f"keypoint {_ROLL_KP_NAMES[i] if i < 4 else i} "
                          f"has visibility=0 — must be 1 (occluded) or 2 (visible)"
                      )
          assert violations == [], "\n".join(violations[:10])

      def test_no_duplicate_roll_instance_ids(self, roll_keypoints_fixture: dict):
          """No two roll annotations may share the same annotation ID."""
          ann_ids = [a["id"] for a in roll_keypoints_fixture.get("annotations", [])]
          duplicates = [aid for aid in set(ann_ids) if ann_ids.count(aid) > 1]
          assert duplicates == [], f"Duplicate annotation IDs: {duplicates}"

      def test_roll_keypoint_names_match_schema(self, roll_keypoints_fixture: dict):
          """Category keypoints list must exactly match the 4-point schema."""
          for cat in roll_keypoints_fixture.get("categories", []):
              if cat["name"] == PRH_ROLL_KEYPOINT_CLASS:
                  actual = cat.get("keypoints", [])
                  assert actual == _ROLL_KP_NAMES, (
                      f"Keypoint names mismatch. Expected {_ROLL_KP_NAMES}, "
                      f"got {actual}"
                  )
  ```

- [ ] **Step 2: Run to verify the new tests fail before implementation**

  Run: `pytest tests/prh/test_annotation_export.py::TestRollKeypointSchema -v`

  Expected: `test_no_duplicate_roll_instance_ids` and `test_roll_keypoint_names_match_schema` report `AttributeError` or collection error because the imports or fixture is not yet wired. If they do collect, they will PASS against the valid fixture — confirm they FAIL against an intentionally broken fixture by temporarily editing `coco_roll_keypoints.json` to set `keypoints: ["Wrong", "Names", ...]` in the category. Revert after confirming failure.

- [ ] **Step 3: Run to verify they pass against the valid fixture**

  Run: `pytest tests/prh/test_annotation_export.py::TestRollKeypointSchema -v`

  Expected: 5 tests PASSED.

- [ ] **Step 4: Commit**

  ```bash
  git add tests/prh/test_annotation_export.py
  git commit -m "test: add roll keypoint count and visibility tests (PRH-R3)"
  ```

---

### Task 10: E4 — Clamp keypoint export tests

**Files:**
- Modify: `tests/prh/test_annotation_export.py`

PRH-R5: `clamp-2-arm` must have exactly 12 keypoints; `clamp-3-arm` must have exactly 16.

- [ ] **Step 1: Write the failing tests**

  Append to `tests/prh/test_annotation_export.py`:

  ```python
  from tests.common.coco_validator import validate_clamp_keypoints
  from tests.common.fixtures import PRH_KEYPOINT_CLASSES

  _CLAMP_2ARM_KP_NAMES = [
      "base-LL", "arm-LL", "base-LU", "arm-LU",
      "base-RL", "arm-RL", "base-RU", "arm-RU",
      "pad-LL", "pad-LU", "pad-RL", "pad-RU",
  ]
  _CLAMP_3ARM_KP_NAMES = _CLAMP_2ARM_KP_NAMES + [
      "base-LM", "arm-LM", "base-RM", "arm-RM",
  ]
  _CLAMP_KP_NAMES_BY_CLASS = {
      "clamp-2-arm": _CLAMP_2ARM_KP_NAMES,
      "clamp-3-arm": _CLAMP_3ARM_KP_NAMES,
  }


  @pytest.mark.annotation_critical
  @pytest.mark.schema
  @pytest.mark.prh
  class TestClampKeypointSchema:
      """Validate clamp keypoint count and schema (PRH-R5)."""

      def test_clamp_keypoint_categories_present(
          self, clamp_keypoints_fixture: dict
      ):
          """Export must contain clamp-2-arm and/or clamp-3-arm categories."""
          present = {
              c["name"] for c in clamp_keypoints_fixture.get("categories", [])
          }
          assert present & set(PRH_KEYPOINT_CLASSES), (
              f"No clamp keypoint categories found. Expected one of {PRH_KEYPOINT_CLASSES}"
          )

      def test_clamp_keypoint_counts_exact(self, clamp_keypoints_fixture: dict):
          """clamp-2-arm must have 12 keypoints; clamp-3-arm must have 16."""
          cat_id_to_name = {
              c["id"]: c["name"]
              for c in clamp_keypoints_fixture.get("categories", [])
          }
          all_errors = []
          for ann in clamp_keypoints_fixture.get("annotations", []):
              if "keypoints" not in ann:
                  continue
              cat_name = cat_id_to_name.get(ann["category_id"], "")
              if cat_name not in _CLAMP_KP_NAMES_BY_CLASS:
                  continue
              expected_names = _CLAMP_KP_NAMES_BY_CLASS[cat_name]
              errors = validate_clamp_keypoints(ann, cat_name, expected_names)
              all_errors.extend(errors)

          assert all_errors == [], (
              f"{len(all_errors)} clamp keypoint errors:\n"
              + "\n".join(all_errors[:20])
          )

      def test_no_mixed_clamp_type_instances(self, clamp_keypoints_fixture: dict):
          """An annotation's keypoint count must match its category's skeleton count."""
          cat_id_to_kp_count = {
              c["id"]: len(c.get("keypoints", []))
              for c in clamp_keypoints_fixture.get("categories", [])
          }
          mismatches = []
          for ann in clamp_keypoints_fixture.get("annotations", []):
              if "keypoints" not in ann:
                  continue
              expected = cat_id_to_kp_count.get(ann["category_id"])
              actual = len(ann["keypoints"]) // 3
              if expected is not None and actual != expected:
                  mismatches.append(
                      f"ann_id={ann['id']}: category skeleton has {expected} "
                      f"points but annotation has {actual}"
                  )
          assert mismatches == [], "\n".join(mismatches[:10])

      def test_clamp_arm_ordering_left_to_right(self, clamp_keypoints_fixture: dict):
          """For non-occluded points, left-arm x-coords must be less than right-arm x-coords."""
          cat_id_to_name = {
              c["id"]: c["name"]
              for c in clamp_keypoints_fixture.get("categories", [])
          }
          violations = []
          for ann in clamp_keypoints_fixture.get("annotations", []):
              if "keypoints" not in ann:
                  continue
              cat_name = cat_id_to_name.get(ann["category_id"], "")
              if cat_name not in _CLAMP_KP_NAMES_BY_CLASS:
                  continue
              kps = ann["keypoints"]
              # base-LL (index 0) x vs base-RL (index 4) x — if both visible
              ll_x, ll_v = kps[0], kps[2]
              rl_x, rl_v = kps[12], kps[14]
              if ll_v > 0 and rl_v > 0 and ll_x >= rl_x:
                  violations.append(
                      f"ann_id={ann['id']}: left base-LL x={ll_x} is not "
                      f"left of right base-RL x={rl_x} (arm ordering violated)"
                  )
          assert violations == [], "\n".join(violations[:10])
  ```

- [ ] **Step 2: Run to verify the new arm ordering test fails when expected**

  Temporarily edit `coco_clamp_keypoints.json` to swap the x-coordinates of `base-LL` (index 0) and `base-RL` (index 12) in annotation id=1, making the left arm appear to the right of the right arm. Run:

  ```
  pytest tests/prh/test_annotation_export.py::TestClampKeypointSchema::test_clamp_arm_ordering_left_to_right -v
  ```

  Expected: FAILED with a meaningful arm ordering error. Revert the fixture.

- [ ] **Step 3: Run to verify all clamp tests pass against the valid fixture**

  Run: `pytest tests/prh/test_annotation_export.py::TestClampKeypointSchema -v`

  Expected: 4 tests PASSED.

- [ ] **Step 4: Commit**

  ```bash
  git add tests/prh/test_annotation_export.py
  git commit -m "test: add clamp keypoint count and schema tests (PRH-R5)"
  ```

---

### Task 11: E5 — Roll segmentation tests

**Files:**
- Modify: `tests/prh/test_annotation_export.py`

PRH-R4: roll masks must be separate instances (no merges), polygons must be valid, no out-of-bounds coordinates.

- [ ] **Step 1: Write the failing tests**

  Append to `tests/prh/test_annotation_export.py`:

  ```python
  from tests.common.coco_validator import check_instance_overlap
  from tests.common.fixtures import PRH_ROLL_MASK_CLASS


  @pytest.mark.annotation_critical
  @pytest.mark.geometry
  @pytest.mark.prh
  class TestRollSegmentationMasks:
      """Validate roll instance segmentation mask quality (PRH-R4)."""

      def test_roll_mask_category_present(self, roll_segmentation_fixture: dict):
          """Export must contain paper-roll-mask category."""
          errors = validate_categories(
              roll_segmentation_fixture, [PRH_ROLL_MASK_CLASS]
          )
          assert errors == [], "\n".join(errors)

      def test_roll_masks_are_valid_polygons(self, roll_segmentation_fixture: dict):
          """All roll segmentation polygons must be geometrically valid."""
          image_dims = {
              img["id"]: (img["width"], img["height"])
              for img in roll_segmentation_fixture.get("images", [])
          }
          all_errors = []
          for ann in roll_segmentation_fixture.get("annotations", []):
              img_w, img_h = image_dims.get(ann["image_id"], (0, 0))
              for polygon in ann.get("segmentation", []):
                  if isinstance(polygon, list):
                      errors = validate_polygon(polygon, img_w, img_h)
                      for e in errors:
                          all_errors.append(f"ann_id={ann['id']}: {e}")
          assert all_errors == [], "\n".join(all_errors[:20])

      def test_roll_masks_are_separate_instances(
          self, roll_segmentation_fixture: dict
      ):
          """No two roll masks should overlap significantly (IoU > 0.5)."""
          per_image: dict[int, list] = {}
          for ann in roll_segmentation_fixture.get("annotations", []):
              per_image.setdefault(ann["image_id"], []).append(ann)

          all_errors = []
          for image_id, anns in per_image.items():
              errors = check_instance_overlap(anns, iou_threshold=0.5)
              all_errors.extend(
                  f"image_id={image_id}: {e}" for e in errors
              )

          assert all_errors == [], (
              f"{len(all_errors)} merged mask violations:\n"
              + "\n".join(all_errors[:10])
          )

      def test_frame_edge_polygons_allowed(self, roll_segmentation_fixture: dict):
          """Polygons touching the frame edge are valid (frame-edge roll rule)."""
          image_dims = {
              img["id"]: (img["width"], img["height"])
              for img in roll_segmentation_fixture.get("images", [])
          }
          # This test validates that validate_polygon permits frame-edge coordinates
          # (x=0, y=0, x=width, y=height) without reporting out-of-bounds errors.
          violations = []
          for ann in roll_segmentation_fixture.get("annotations", []):
              img_w, img_h = image_dims.get(ann["image_id"], (1920, 1080))
              for polygon in ann.get("segmentation", []):
                  if not isinstance(polygon, list):
                      continue
                  # Check that the validator does not reject edge-touching coords
                  errors = validate_polygon(polygon, img_w, img_h)
                  boundary_errors = [
                      e for e in errors
                      if "out of bounds" in e and (
                          "x=0" in e or f"x={img_w}" in e
                          or "y=0" in e or f"y={img_h}" in e
                      )
                  ]
                  violations.extend(
                      f"ann_id={ann['id']}: {e}" for e in boundary_errors
                  )
          assert violations == [], (
              "validate_polygon incorrectly rejects frame-edge coordinates:\n"
              + "\n".join(violations[:5])
          )

      def test_elliptical_face_minimum_vertices(self, roll_segmentation_fixture: dict):
          """End-face rolls should have at least 10 polygon vertices."""
          # Advisory check: flag masks with fewer than 10 vertices as likely
          # missing the required elliptical face detail.
          low_vertex = []
          for ann in roll_segmentation_fixture.get("annotations", []):
              for polygon in ann.get("segmentation", []):
                  if isinstance(polygon, list) and len(polygon) // 2 < 10:
                      low_vertex.append(
                          f"ann_id={ann['id']}: {len(polygon)//2} vertices "
                          f"(end-face rolls require ≥10)"
                      )
          # This is advisory — report but do not fail by default.
          # Promote to a blocking assertion when end-face rolls are confirmed present.
          if low_vertex:
              print(
                  f"\n[ADVISORY] {len(low_vertex)} masks may lack elliptical face "
                  f"detail:\n" + "\n".join(low_vertex[:5])
              )
  ```

- [ ] **Step 2: Verify rejection against an invalid fixture**

  Temporarily set annotation id=1's segmentation to `[[100, 200, 300, 200, 300, 400, 100, 400], [150, 250, 250, 250, 250, 350, 150, 350]]` (two overlapping polygons on the same annotation — same image). Run:

  `pytest tests/prh/test_annotation_export.py::TestRollSegmentationMasks::test_roll_masks_are_separate_instances -v`

  Expected: FAILED. Revert the fixture.

- [ ] **Step 3: Run to verify tests pass against the valid fixture**

  Run: `pytest tests/prh/test_annotation_export.py::TestRollSegmentationMasks -v`

  Expected: 5 tests PASSED (the advisory test prints a note, not a failure).

- [ ] **Step 4: Commit**

  ```bash
  git add tests/prh/test_annotation_export.py
  git commit -m "test: add roll segmentation polygon and instance separation tests (PRH-R4)"
  ```

---

### Task 12: E6 — Clamp mask and consolidated package tests

**Files:**
- Modify: `tests/prh/test_annotation_export.py`
- Modify: `tests/prh/test_e2e_pipeline.py`

PRH-R5 (extended): one `clamp-mask` polygon per assembly. Consolidated validation: all 5 model type categories present in final package.

- [ ] **Step 1: Write the clamp mask test**

  Append to `tests/prh/test_annotation_export.py`:

  ```python
  from tests.common.fixtures import PRH_MASK_CLASSES


  @pytest.mark.annotation_critical
  @pytest.mark.schema
  @pytest.mark.prh
  class TestClampMaskSchema:
      """Validate clamp-mask instance segmentation (PRH-R5 extended to masks)."""

      def test_clamp_mask_category_present(self, clamp_mask_fixture: dict):
          """Export must contain clamp-mask category."""
          errors = validate_categories(clamp_mask_fixture, PRH_MASK_CLASSES)
          assert errors == [], "\n".join(errors)

      def test_clamp_masks_are_valid_polygons(self, clamp_mask_fixture: dict):
          """All clamp-mask polygons must be geometrically valid."""
          image_dims = {
              img["id"]: (img["width"], img["height"])
              for img in clamp_mask_fixture.get("images", [])
          }
          all_errors = []
          for ann in clamp_mask_fixture.get("annotations", []):
              img_w, img_h = image_dims.get(ann["image_id"], (0, 0))
              for polygon in ann.get("segmentation", []):
                  if isinstance(polygon, list):
                      errors = validate_polygon(polygon, img_w, img_h)
                      for e in errors:
                          all_errors.append(f"ann_id={ann['id']}: {e}")
          assert all_errors == [], "\n".join(all_errors[:20])

      def test_no_duplicate_clamp_mask_instances(self, clamp_mask_fixture: dict):
          """No two clamp-mask annotations should represent the same assembly."""
          per_image: dict[int, list] = {}
          for ann in clamp_mask_fixture.get("annotations", []):
              per_image.setdefault(ann["image_id"], []).append(ann)

          overlaps = []
          for image_id, anns in per_image.items():
              errors = check_instance_overlap(anns, iou_threshold=0.8)
              overlaps.extend(f"image_id={image_id}: {e}" for e in errors)

          assert overlaps == [], "\n".join(overlaps[:10])

      def test_clamp_mask_polygon_density(self, clamp_mask_fixture: dict):
          """Advisory: flag clamp-mask polygons with excessively high vertex counts.

          Per US-E6-01 AC: straight edges need only 2 points; curved piston housings
          6-10 points. Polygons with >50 vertices likely have unnecessary intermediate
          points on flat surfaces.
          """
          high_density = []
          for ann in clamp_mask_fixture.get("annotations", []):
              for polygon in ann.get("segmentation", []):
                  if isinstance(polygon, list):
                      n_vertices = len(polygon) // 2
                      if n_vertices > 50:
                          high_density.append(
                              f"ann_id={ann['id']}: {n_vertices} vertices "
                              f"(expected <=50 for a clamp assembly)"
                          )
          # Advisory: print but do not assert failure.
          if high_density:
              print(
                  f"\n[ADVISORY] {len(high_density)} clamp-mask polygons have "
                  f"high vertex density:\n" + "\n".join(high_density[:5])
              )

      def test_clamp_mask_vs_roll_mask_no_overlap(
          self, clamp_mask_fixture: dict, roll_segmentation_fixture: dict
      ):
          """Cross-epic: clamp-mask and roll-mask polygons must not substantially
          overlap (IoU > 0.05 indicates annotation boundary confusion between
          clamp assembly and roll surfaces)."""
          from tests.common.coco_validator import _polygon_bbox, _bbox_iou

          roll_bboxes: dict[int, list] = {}
          for ann in roll_segmentation_fixture.get("annotations", []):
              for polygon in ann.get("segmentation", []):
                  if isinstance(polygon, list):
                      roll_bboxes.setdefault(ann["image_id"], []).append(
                          _polygon_bbox(polygon)
                      )

          overlaps = []
          for ann in clamp_mask_fixture.get("annotations", []):
              for polygon in ann.get("segmentation", []):
                  if isinstance(polygon, list):
                      clamp_bbox = _polygon_bbox(polygon)
                      for roll_bbox in roll_bboxes.get(ann["image_id"], []):
                          iou = _bbox_iou(clamp_bbox, roll_bbox)
                          if iou > 0.05:
                              overlaps.append(
                                  f"image_id={ann['image_id']} ann_id={ann['id']}: "
                                  f"clamp-mask overlaps roll-mask bbox (IoU={iou:.3f})"
                              )

          assert overlaps == [], (
              f"{len(overlaps)} clamp-mask/roll-mask cross-type overlaps:\n"
              + "\n".join(overlaps[:10])
          )
  ```

- [ ] **Step 2: Run to verify new tests detect violations**

  Temporarily add an annotation entry to the `clamp_mask_fixture` JSON file (in `tests/fixtures/prh/`) that shares the same `image_id` and the same `segmentation` polygon coordinates as an existing `roll_segmentation_fixture` annotation. Run:

  Run: `pytest tests/prh/test_annotation_export.py::TestClampMaskSchema::test_clamp_mask_vs_roll_mask_no_overlap -v`

  Expected: FAILED with "clamp-mask overlaps roll-mask bbox (IoU=1.000)". Revert the temporary annotation entry.

- [ ] **Step 3: Write the consolidated package test in test_e2e_pipeline.py**

  Append to `tests/prh/test_e2e_pipeline.py`:

  ```python
  from tests.common.fixtures import PRH_ALL_CLASSES


  @pytest.mark.annotation_critical
  @pytest.mark.schema
  @pytest.mark.prh
  class TestConsolidatedPackage:
      """Validate the final 5-model consolidated dataset package (US-E6-02)."""

      def test_all_five_model_classes_present(self, coco_export_path):
          """Final consolidated export must contain all v2 PRH category names."""
          if coco_export_path is None:
              pytest.skip("--prh-coco-path not provided")

          import json
          with open(coco_export_path) as f:
              data = json.load(f)

          present = {c["name"] for c in data.get("categories", [])}
          missing = [cls for cls in PRH_ALL_CLASSES if cls not in present]

          assert missing == [], (
              f"Final consolidated export missing {len(missing)} category names: "
              f"{missing}"
          )
  ```

- [ ] **Step 4: Verify the consolidated test collects and skips without `--prh-coco-path`**

  Run: `pytest tests/prh/test_e2e_pipeline.py::TestConsolidatedPackage -v`

  Expected: 1 test SKIPPED (`--prh-coco-path not provided`). No errors, no failures.

- [ ] **Step 5: Run to verify clamp mask tests pass against valid fixture**

  Run: `pytest tests/prh/test_annotation_export.py::TestClampMaskSchema -v`

  Expected: 5 tests PASSED (the polygon density test prints an advisory note if any polygon exceeds 50 vertices but does not fail).

- [ ] **Step 6: Commit**

  ```bash
  git add tests/prh/test_annotation_export.py tests/prh/test_e2e_pipeline.py
  git commit -m "test: add clamp mask, polygon density, cross-epic IoU, and consolidated package tests (PRH-R5, US-E6-01, US-E6-02)"
  ```

---

### Task 13: YOLO export format validation

**Files:**
- Create: `tests/common/yolo_validator.py`
- Modify: `tests/prh/test_annotation_export.py`

US-E2-04, E3-03, E4-03, E5-03, and E6-02 all require YOLO format validation before delivery. YOLO segmentation format uses one `.txt` file per image: each line is `<class_id> x1 y1 x2 y2 ...` (normalised 0–1 coordinates). YOLO keypoint format adds keypoint triples after the bounding box.

- [ ] **Step 1: Write the failing YOLO validator test**

  Create `tests/common/test_yolo_validator.py` (a unit test for the helper):

  ```python
  """Unit tests for the YOLO format validator helper."""
  import pytest
  from tests.common.yolo_validator import validate_yolo_segmentation_line, validate_yolo_directory


  def test_valid_yolo_segmentation_line():
      line = "0 0.1 0.2 0.3 0.4 0.5 0.6 0.1 0.6"
      errors = validate_yolo_segmentation_line(line, num_classes=7)
      assert errors == []


  def test_yolo_line_rejects_class_out_of_range():
      line = "99 0.1 0.2 0.3 0.4"
      errors = validate_yolo_segmentation_line(line, num_classes=7)
      assert any("class" in e for e in errors)


  def test_yolo_line_rejects_coordinates_out_of_range():
      line = "0 0.1 1.5 0.3 0.4"  # 1.5 > 1.0
      errors = validate_yolo_segmentation_line(line, num_classes=7)
      assert any("coordinate" in e for e in errors)


  def test_yolo_line_rejects_odd_coordinate_count():
      line = "0 0.1 0.2 0.3"  # 3 coords — not even pairs
      errors = validate_yolo_segmentation_line(line, num_classes=7)
      assert any("pair" in e for e in errors)
  ```

- [ ] **Step 2: Run to verify tests fail (validator not yet implemented)**

  Run: `pytest tests/common/test_yolo_validator.py -v`

  Expected: ERROR — `ModuleNotFoundError: No module named 'tests.common.yolo_validator'`

- [ ] **Step 3: Implement `tests/common/yolo_validator.py`**

  Create `tests/common/yolo_validator.py`:

  ```python
  """YOLO format validation helpers for PRH annotation exports.

  YOLO segmentation line format: <class_id> x1 y1 x2 y2 ... (normalised 0-1)
  YOLO keypoint line format:     <class_id> cx cy w h kx1 ky1 kv1 ... (normalised)
  """
  from __future__ import annotations

  import os
  from pathlib import Path


  def validate_yolo_segmentation_line(line: str, num_classes: int) -> list[str]:
      """Validate a single YOLO segmentation annotation line.

      Returns a list of error strings; empty list means valid.
      """
      errors: list[str] = []
      parts = line.strip().split()
      if not parts:
          return ["Empty line"]

      # Class ID
      try:
          class_id = int(parts[0])
      except ValueError:
          return [f"class id '{parts[0]}' is not an integer"]
      if class_id < 0 or class_id >= num_classes:
          errors.append(f"class id {class_id} out of range [0, {num_classes - 1}]")

      # Coordinates
      coords = parts[1:]
      if len(coords) % 2 != 0:
          errors.append(
              f"coordinate count {len(coords)} is odd — expected even x,y pairs"
          )
      for i, val in enumerate(coords):
          try:
              f = float(val)
          except ValueError:
              errors.append(f"coordinate[{i}] '{val}' is not a float")
              continue
          if not (0.0 <= f <= 1.0):
              errors.append(
                  f"coordinate[{i}] value {f:.4f} out of normalised range [0, 1]"
              )

      return errors


  def validate_yolo_directory(yolo_dir: str | Path, num_classes: int) -> list[str]:
      """Validate all .txt annotation files in a YOLO export directory.

      Returns a list of error strings across all files.
      """
      yolo_dir = Path(yolo_dir)
      all_errors: list[str] = []

      txt_files = list(yolo_dir.glob("**/*.txt"))
      if not txt_files:
          all_errors.append(f"No .txt annotation files found in {yolo_dir}")
          return all_errors

      for txt_file in txt_files:
          with open(txt_file) as f:
              for line_num, line in enumerate(f, start=1):
                  line = line.strip()
                  if not line:
                      continue
                  line_errors = validate_yolo_segmentation_line(line, num_classes)
                  for e in line_errors:
                      all_errors.append(f"{txt_file.name}:{line_num}: {e}")

      return all_errors
  ```

- [ ] **Step 4: Run to verify unit tests pass**

  Run: `pytest tests/common/test_yolo_validator.py -v`

  Expected: 4 tests PASSED.

- [ ] **Step 5: Write the integration test for YOLO export directories**

  Append to `tests/prh/test_annotation_export.py`:

  ```python
  from tests.common.yolo_validator import validate_yolo_directory


  @pytest.mark.annotation_critical
  @pytest.mark.schema
  @pytest.mark.prh
  class TestYoloExportFormat:
      """Validate YOLO format export directories before delivery (US-E2-04 through E6-02)."""

      def test_yolo_export_passes_schema_validation(self, request):
          """All .txt files in the YOLO export directory must be schema-valid."""
          yolo_dir = request.config.getoption("--prh-yolo-dir", default=None)
          if not yolo_dir:
              pytest.skip("--prh-yolo-dir not provided")

          from tests.common.fixtures import PRH_ALL_CLASSES
          errors = validate_yolo_directory(yolo_dir, num_classes=len(PRH_ALL_CLASSES))
          assert errors == [], (
              f"{len(errors)} YOLO format errors found:\n" + "\n".join(errors[:20])
          )
  ```

- [ ] **Step 6: Register `--prh-yolo-dir` CLI option in `tests/prh/conftest.py`**

  Add to the `pytest_addoption` function in `tests/prh/conftest.py`:

  ```python
  parser.addoption(
      "--prh-yolo-dir",
      action="store",
      default=None,
      help="Path to the YOLO export directory to validate before delivery",
  )
  ```

- [ ] **Step 7: Commit**

  ```bash
  git add tests/common/yolo_validator.py tests/common/test_yolo_validator.py \
          tests/prh/test_annotation_export.py tests/prh/conftest.py
  git commit -m "test: add YOLO export format validator and integration test (US-E2-04, E3-03, E4-03, E5-03, E6-02)"
  ```

---

### Task 14: Run full suite and fix any import/collection errors

**Files:** Any file with collection errors.

- [ ] **Step 1: Run full suite in collection-only mode**

  Run: `pytest tests/ --co -q 2>&1 | grep -E "ERROR|error|FAILED" | head -20`

  Expected: Zero collection errors. Tests that need external data (COCO export path, video path) will skip — that is correct.

- [ ] **Step 2: Run fixture-based tests only**

  Run: `pytest tests/ -k "fixture or Fixture or Validator or validator" -v`

  Expected: All fixture-based tests PASSED. No import errors.

- [ ] **Step 3: Fix any remaining issues**

  Common issues:
  - Missing import: add it to the relevant test file
  - `PRH_CLASSES` reference still using local constant: update to use imported constant
  - Fixture name mismatch in conftest: verify fixture names match what tests request

- [ ] **Step 4: Final commit if any fixes were made**

  ```bash
  git add -p
  git commit -m "test: fix collection errors after v2 taxonomy migration"
  ```

---

## Part B: Manual QA Artifacts

The following tasks create Markdown files for the annotation team. No TDD applies — verify each file renders correctly and matches the spec in `requirements/brd/QA_Verification_Enstructure_DataLabeling.md`.

---

### Task 15: Create per-epic QA checklists

**Files:**
- Create: `docs/prh/qa-checklists/e1-pilot-checklist.md`
- Create: `docs/prh/qa-checklists/e2-forklift-detection-checklist.md`
- Create: `docs/prh/qa-checklists/e3-roll-keypoints-checklist.md`
- Create: `docs/prh/qa-checklists/e4-clamp-keypoints-checklist.md`
- Create: `docs/prh/qa-checklists/e5-roll-segmentation-checklist.md`
- Create: `docs/prh/qa-checklists/e6-clamp-segmentation-checklist.md`

Each checklist is a QA reviewer's per-batch, per-frame, and per-instance review form. Derive the checklist items directly from the manual checks column of each story QA card in `requirements/brd/QA_Verification_Enstructure_DataLabeling.md`.

- [ ] **Step 1: Create output directories**

  ```bash
  mkdir -p docs/prh/qa-checklists docs/prh/qa-templates
  ```

- [ ] **Step 2: Create `docs/prh/qa-checklists/e1-pilot-checklist.md`**

  ```markdown
  # E1 Pilot Annotation QA Checklist

  **Epic:** E1 — Annotation Foundation & Pilot Validation
  **Batch size:** 50–100 public images
  **QA reviewer:** _______________  **Date:** _______________

  ## US-E1-01: Environment Access
  - [ ] CVAT login with SAS credentials succeeds
  - [ ] RTSP connectivity confirmed (test frame extracted)
  - [ ] Test frame uploads to CVAT workspace without error
  - [ ] Access issues identified, logged, and escalated if any

  ## US-E1-02: Pilot Annotation Coverage
  - [ ] All 5 annotation types applied to pilot set
  - [ ] Forklift bounding boxes present with correct class
  - [ ] All 7 CVAT attributes set on forklift boxes
  - [ ] Paper roll keypoints present (4 per roll)
  - [ ] Clamp keypoints present (12 or 16 per clamp)
  - [ ] Roll segmentation masks present (one per roll)
  - [ ] Clamp segmentation masks present (one per clamp)
  - [ ] Occluded, end-on, and stacked roll scenarios included where possible

  ## US-E1-03: Schema Gap Report
  - [ ] Every ambiguity encountered during pilot documented
  - [ ] Each gap has a resolution from CVAT Manual v1.1 or Enstructure expert
  - [ ] Resolutions distributed to all annotators
  - [ ] SAS PM sign-off obtained

  ## US-E1-04: Per-Frame Effort Benchmark (Advisory)
  - [ ] Annotation time tracked per frame per annotation type during pilot
  - [ ] Benchmark report produced with median and range for each of the 5 annotation types
  - [ ] Extreme outliers (frames >2× median) investigated and documented
  - [ ] Benchmark data used to inform sprint capacity planning for E2–E6
  - [ ] Report attached to E1 delivery package

  ## US-E1-05: Annotator Calibration
  - [ ] Stacked rolls: occluded corners NOT moved to separation line
  - [ ] End-on rolls: all 4 keypoints at ellipse boundary
  - [ ] Partial clamps: annotated, not skipped
  - [ ] Blurry frames: heavy blur = blurry_skip; mild blur = annotate normally
  - [ ] QA reviewer sign-off for each annotator:

  | Annotator | Sign-off | Date |
  |---|---|---|
  | | | |
  | | | |

  **QA reviewer sign-off:** _______________ **Date:** _______________
  ```

- [ ] **Step 3: Create `docs/prh/qa-checklists/e2-forklift-detection-checklist.md`**

  ```markdown
  # E2 Forklift Detection QA Checklist

  **Epic:** E2 — Forklift Detection Batch Delivery
  **Batch ID:** _______________  **Frame count:** _______________
  **QA reviewer:** _______________  **Date:** _______________

  ## US-E2-01: Frame Extraction
  - [ ] Extraction log present with blurry_skip count
  - [ ] No blurry_skip-tagged frames in CVAT upload set
  - [ ] Sample of uploaded frames spot-checked for quality
  - [ ] Total extracted / uploaded / blurry_skip counts recorded

  ## US-E2-02: Bounding Box Geometry (Per-Frame)
  - [ ] Every forklift in every frame has a bounding box (zero missing)
  - [ ] Class is exactly `forklift-with-roll` or `forklift-no-roll` — no blanks
  - [ ] Box padding ≤ 4 px from outermost visible pixel on every box
  - [ ] `forklift-with-roll` boxes enclose all held rolls' outermost edges
  - [ ] Partial and occluded forklifts annotated — not skipped
  - [ ] All CVAT comment flags resolved before batch closes

  ## US-E2-03: CVAT Attributes (Per-Annotation)
  - [ ] `Clamp Type` set on every forklift box
  - [ ] `Occlusion Level` set on every forklift box
  - [ ] `Roll Count` set on every `forklift-with-roll` box
  - [ ] `pads-centered-vertically` set on every `forklift-with-roll` box
  - [ ] `pads-centered-horizontally` set on every `forklift-with-roll` box
  - [ ] `clamp-roll-v-aligned` set on every `forklift-with-roll` box
  - [ ] `floor-roll-v-aligned` set on every `forklift-with-roll` box
  - [ ] `Roll Count` value matches visible roll count in clamp
  - [ ] Attribute coverage rate ≥ 100% documented in QA report

  ## US-E2-04: Export Package
  - [ ] COCO export schema-validated before delivery
  - [ ] YOLO export schema-validated before delivery
  - [ ] Annotation count in exports matches CVAT QA-accepted count
  - [ ] Train/val/test split matches Enstructure-specified ratios
  - [ ] QA sign-off report attached to delivery package

  **QA reviewer sign-off:** _______________ **Date:** _______________
  **Error rate (blanks / total):** _______________
  ```

- [ ] **Step 4: Create `docs/prh/qa-checklists/e3-roll-keypoints-checklist.md`**

  ```markdown
  # E3 Paper Roll Keypoints QA Checklist

  **Epic:** E3 — Paper Roll Keypoints Batch Delivery
  **Batch ID:** _______________  **Frame count:** _______________
  **QA reviewer:** _______________  **Date:** _______________

  ## US-E3-01: Standard Roll Keypoints (Per-Frame)
  - [ ] Every clearly visible roll has exactly 4 keypoints (TL, TR, BR, BL)
  - [ ] No roll has 3 or 5 keypoints — zero count mismatches
  - [ ] Ordering matches schema: TL=1, TR=2, BR=3, BL=4 on every instance
  - [ ] Keypoints placed at outermost ellipse boundary (not centre)
  - [ ] Visible points have visibility=2; no points use visibility=0 (unlabeled)

  ## US-E3-02: Edge Case Rolls (Per-Frame)
  - [ ] Stacked rolls: occluded corners marked Hidden/Occluded — NOT shifted to separation line
  - [ ] End-on rolls: all 4 keypoints at ellipse boundary — no approximation to cylinder base
  - [ ] Occluded rolls (behind forklift structure): visible points annotated, hidden points marked
  - [ ] Partial frame-edge rolls: in-frame keypoints present, out-of-frame points marked
  - [ ] All edge case QA flags resolved in CVAT comments before story closes

  ## US-E3-03: Export Package
  - [ ] COCO export: `keypoints` array has exactly 12 values per instance (4 × [x, y, v])
  - [ ] YOLO export: schema-validated before delivery
  - [ ] Annotation count in exports matches CVAT QA-accepted count
  - [ ] Train/val/test split matches Enstructure-specified ratios
  - [ ] QA sign-off report attached to delivery package

  **QA reviewer sign-off:** _______________ **Date:** _______________
  **Error rate (wrong count or ordering / total):** _______________
  ```

- [ ] **Step 5: Create `docs/prh/qa-checklists/e4-clamp-keypoints-checklist.md`**

  ```markdown
  # E4 Clamp Keypoints QA Checklist

  **Epic:** E4 — Clamp Keypoints Batch Delivery
  **Batch ID:** _______________  **Frame count:** _______________
  **QA reviewer:** _______________  **Date:** _______________

  ## US-E4-01: 2-Arm Clamp Keypoints (Per-Clamp Instance)
  - [ ] Each `clamp-2-arm` instance has exactly 12 keypoints — no more, no fewer
  - [ ] Keypoints: 8 arm points + 4 pad points — composition verified
  - [ ] Arms labeled left-to-right (Arm 1 = leftmost as seen in image)
  - [ ] Ordering consistent across all frames in the batch
  - [ ] Applies to both Single Clamp (2-arm) and Double Clamp (2-arm, 2 pads/side) variants
  - [ ] Split Arm Clamp and Double Triple Clamp NOT annotated (confirmed out of scope)

  ## US-E4-02: 3-Arm Clamp Keypoints (Per-Clamp Instance)
  - [ ] Each `clamp-3-arm` instance has exactly 16 keypoints — no more, no fewer
  - [ ] Keypoints: 12 arm points + 4 pad points — composition verified
  - [ ] Arms labeled left-to-right (Arm 1 = leftmost as seen in image)
  - [ ] Ordering consistent across all frames in the batch
  - [ ] Points hidden by rolls marked Hidden/Occluded — NOT shifted to nearest visible surface
  - [ ] Visible points placed precisely — not approximated

  ## Both Story Types: Occlusion Handling
  - [ ] All CVAT comment flags on keypoint count, ordering, or occlusion resolved before story closes

  ## US-E4-03: Export Package
  - [ ] COCO export: 12-point and 16-point skeletons both present and correctly labelled
  - [ ] YOLO export: schema-validated before delivery
  - [ ] Annotation count in exports matches CVAT QA-accepted count
  - [ ] Train/val/test split matches Enstructure-specified ratios
  - [ ] QA sign-off report (frame count, clamp instance count by type, error rate, exclusion log) attached

  **QA reviewer sign-off:** _______________ **Date:** _______________
  **Error rate (wrong count or ordering / total):** _______________
  **2-arm instance count:** _______  **3-arm instance count:** _______
  ```

- [ ] **Step 6: Create `docs/prh/qa-checklists/e5-roll-segmentation-checklist.md`**

  ```markdown
  # E5 Paper Roll Segmentation QA Checklist

  **Epic:** E5 — Paper Roll Segmentation Batch Delivery
  **Batch ID:** _______________  **Frame count:** _______________
  **QA reviewer:** _______________  **Date:** _______________

  ## US-E5-01: Standard Roll Masks (Per-Frame)
  - [ ] One closed polygon per roll — no merged masks between touching or stacked rolls
  - [ ] Polygon boundary follows the visible roll boundary precisely
  - [ ] No clamp arm pixels included inside any roll mask
  - [ ] All in-scope rolls masked: rolls held in clamp + rolls within ~5 m of forklift
  - [ ] Distant background rolls (beyond ~5 m) excluded
  - [ ] No two rolls share a mask instance
  - [ ] E3 keypoints used as spatial anchors to verify polygon coverage at each corner

  ## US-E5-02: Edge Case Masks (Per-Frame)
  - [ ] Frame-edge rolls: polygon closed along the frame boundary — NOT estimated past edge
  - [ ] End-face rolls: elliptical face included with approximately 12 vertices on the curve
  - [ ] Occlusion boundaries: polygon follows visible edge precisely — no occluding object pixels inside
  - [ ] Partially off-frame rolls: annotated, NOT skipped
  - [ ] All edge case QA flags resolved in CVAT comments before story closes

  ## US-E5-03: Export Package
  - [ ] COCO export: per-instance roll polygons, no merged instances
  - [ ] YOLO export: schema-validated before delivery
  - [ ] Annotation count in exports matches CVAT QA-accepted count
  - [ ] Train/val/test split matches Enstructure-specified ratios
  - [ ] QA sign-off report (frame count, roll instance count, edge case count, error rate, exclusion log) attached

  **QA reviewer sign-off:** _______________ **Date:** _______________
  **Error rate (merged or boundary violations / total):** _______________
  ```

- [ ] **Step 7: Create `docs/prh/qa-checklists/e6-clamp-segmentation-checklist.md`**

  ```markdown
  # E6 Clamp Segmentation QA Checklist

  **Epic:** E6 — Clamp Segmentation Batch Delivery
  **Batch ID:** _______________  **Frame count:** _______________
  **QA reviewer:** _______________  **Date:** _______________

  ## US-E6-01: Clamp Assembly Masks (Per-Clamp Instance)

  ### Inclusion Boundary
  - [ ] One polygon per clamp assembly, assigned class `clamp-mask` — no merged or split instances
  - [ ] Mask includes: arm surfaces, pistons, hydraulic cylinders, mounting body/carriage plate, protective arm covers
  - [ ] No two clamp assemblies share a mask instance

  ### Exclusion Boundary
  - [ ] Mask excludes: paper roll surfaces, forklift mast/carriage beyond the clamp mount point
  - [ ] Parts fully hidden behind rolls are excluded
  - [ ] Chains and hoses excluded unless structurally prominent (visible and load-bearing in the frame)

  ### Polygon Density
  - [ ] Straight edges: minimum 2 points per segment — no unnecessary intermediate vertices
  - [ ] Curved piston housings: 6–10 points per curve to represent the arc accurately
  - [ ] Polygon density rules applied consistently across all clamp instances and frames
  - [ ] All inclusion boundary, exclusion, and polygon density QA flags resolved in CVAT before story closes

  ## US-E6-02: Final Consolidated Package
  - [ ] Clamp segmentation COCO export schema-validated
  - [ ] Clamp segmentation YOLO export schema-validated
  - [ ] Annotation count in exports matches QA-accepted count in CVAT
  - [ ] Consolidated package contains all 5 model type exports:
    - [ ] Forklift detection (E2): bounding boxes + attributes — COCO + YOLO
    - [ ] Paper roll keypoints (E3): 4-point skeleton — COCO + YOLO
    - [ ] Clamp keypoints (E4): 12-pt / 16-pt skeletons — COCO + YOLO
    - [ ] Paper roll segmentation (E5): instance masks — COCO + YOLO
    - [ ] Clamp segmentation (E6): instance masks — COCO + YOLO
  - [ ] Train/val/test split matches Enstructure-specified ratios across all model types
  - [ ] Final QA sign-off report covering all 5 model types included

  **QA reviewer sign-off:** _______________ **Date:** _______________
  **Final package handed off to Enstructure:** [ ] Yes  **Date:** _______________
  ```

- [ ] **Step 8: Commit checklists**

  ```bash
  git add docs/prh/qa-checklists/
  git commit -m "docs: add per-epic QA review checklists for E1–E6"
  ```

---

### Task 16: Create QA templates

**Files:**
- Create: `docs/prh/qa-templates/batch-qa-report-template.md`
- Create: `docs/prh/qa-templates/annotator-calibration-signoff.md`
- Create: `docs/prh/qa-templates/schema-gap-report-template.md`

- [ ] **Step 1: Create `docs/prh/qa-templates/batch-qa-report-template.md`**

  ```markdown
  # Batch QA Sign-Off Report

  | Field | Value |
  |---|---|
  | Epic | |
  | Batch ID | |
  | Frame count | |
  | Annotation count (total) | |
  | QA reviewer | |
  | Review date | |
  | Delivery date | |

  ## Annotation Counts

  | Type | Count | Errors found | Error rate |
  |---|---|---|---|
  | Forklift bounding boxes | | | |
  | Roll keypoint instances | | | |
  | Clamp keypoint instances | | | |
  | Roll segmentation masks | | | |
  | Clamp segmentation masks | | | |

  ## Exclusion Log

  | Reason | Frame count |
  |---|---|
  | blurry_skip (heavy blur) | |
  | Low-quality / unusable | |
  | Out-of-scope clamp type | |

  ## Error Log (Blocking Findings)

  | Rule ID | Frame ID | Annotation ID | Violation | Resolution |
  |---|---|---|---|---|
  | | | | | |

  ## Attribute Coverage

  | Attribute | % complete |
  |---|---|
  | Clamp Type | |
  | Occlusion Level | |
  | Roll Count (forklift-with-roll only) | |
  | pads-centered-vertically | |
  | pads-centered-horizontally | |
  | clamp-roll-v-aligned | |
  | floor-roll-v-aligned | |

  ## Sign-Off

  - [ ] All blocking errors resolved
  - [ ] Export schema validated (COCO + YOLO)
  - [ ] Annotation count reconciled with CVAT
  - [ ] Train/val/test split confirmed

  **QA reviewer sign-off:** _______________ **Date:** _______________
  **Delivery approved:** YES / NO
  ```

- [ ] **Step 2: Create `docs/prh/qa-templates/annotator-calibration-signoff.md`**

  ```markdown
  # Annotator Calibration Sign-Off Form

  **Annotator name:** _______________
  **QA reviewer:** _______________
  **Date:** _______________
  **Epic:** E1 Pilot

  ## Edge Case Calibration Checks

  | Scenario | Pass | Fail | Notes |
  |---|---|---|---|
  | Stacked rolls: occluded corners NOT moved to separation line | | | |
  | End-on rolls: all 4 keypoints at ellipse boundary | | | |
  | Partial clamps: annotated, not skipped | | | |
  | Heavy blur: tagged blurry_skip, not annotated | | | |
  | Mild blur: annotated normally | | | |
  | Multiple forklifts: each annotated independently | | | |
  | Damaged/partial roll: annotated as roll instance | | | |

  ## Baseline Error Rate

  | Annotation type | Errors / Total | Error rate |
  |---|---|---|
  | Forklift bounding boxes | / | |
  | Roll keypoints | / | |
  | Clamp keypoints | / | |
  | Roll segmentation | / | |
  | Clamp segmentation | / | |

  ## Decision

  - [ ] **PASSED** — annotator cleared for production annotation
  - [ ] **FAILED** — additional review required before production work assigned

  **QA reviewer sign-off:** _______________ **Date:** _______________
  ```

- [ ] **Step 3: Create `docs/prh/qa-templates/schema-gap-report-template.md`**

  ```markdown
  # Schema Gap Report

  **Project:** Enstructure Data Labeling — PRH AI Pipeline
  **Author:** _______________  **Date:** _______________
  **Status:** Draft / Resolved

  ## Summary

  Total gaps identified: ___  Resolved: ___  Pending: ___

  ## Gap Log

  | Gap ID | Annotation type | Scenario | Conflicting interpretations | Resolution | Source | Resolved by | Date |
  |---|---|---|---|---|---|---|---|
  | GAP-001 | | | | | CVAT Manual v1.1 / Enstructure expert | | |

  ## Distribution Record

  - [ ] Resolutions communicated to all annotators
  - [ ] SAS PM sign-off obtained
  - [ ] CVAT Labeling Manual updated (if applicable)

  **SAS PM sign-off:** _______________ **Date:** _______________
  ```

- [ ] **Step 4: Commit templates**

  ```bash
  git add docs/prh/qa-templates/
  git commit -m "docs: add batch QA report, calibration sign-off, and schema gap templates"
  ```

---

## Verification

After all tasks complete, run this final check:

```bash
# All fixture-based tests pass
pytest tests/ -k "fixture or Validator" -v

# No collection errors
pytest tests/ --co -q 2>&1 | grep -c "ERROR"
# Expected: 0

# New markers are registered
pytest tests/ --co -q 2>&1 | grep -c "PytestUnknownMarkWarning"
# Expected: 0

# Count new test functions added
pytest tests/prh/test_annotation_export.py --co -q | wc -l
# Expected: more than the original 10 test functions
```
