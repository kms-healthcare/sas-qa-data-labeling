# QA Verification Strategy — Enstructure Data Labeling (PRH AI Pipeline)

| Field | Value |
|---|---|
| Document Type | QA Verification Strategy |
| Project | Enstructure Data Labeling |
| Version | 1.0 |
| Date | 2026-04-20 |
| Status | Draft |
| Prepared By | SAS QA Team |


---

## Table of Contents

1. [Foundation Prerequisites (One-Time, Pre-E1)](#1-foundation-prerequisites-one-time-pre-e1)
2. [Story QA Cards — Epic by Epic](#2-story-qa-cards--epic-by-epic)
   - [Epic 1: Annotation Foundation & Pilot Validation](#epic-1-annotation-foundation--pilot-validation)
   - [Epic 2: Forklift Detection Batch Delivery](#epic-2-forklift-detection-batch-delivery)
   - [Epic 3: Paper Roll Keypoints Batch Delivery](#epic-3-paper-roll-keypoints-batch-delivery)
   - [Epic 4: Clamp Keypoints Batch Delivery](#epic-4-clamp-keypoints-batch-delivery)
   - [Epic 5: Paper Roll Segmentation Batch Delivery](#epic-5-paper-roll-segmentation-batch-delivery)
   - [Epic 6: Clamp Segmentation Batch Delivery](#epic-6-clamp-segmentation-batch-delivery)
3. [Cross-Reference Index](#3-cross-reference-index)

---

## 1. Foundation Prerequisites (One-Time, Pre-E1)

Before any epic-level QA starts, these cross-cutting items must be resolved.

### 1.1 Taxonomy Alignment

The existing test suite uses v1 classes (`paper_roll`, `clamp_single`, `clamp_multi`, `clamp_aligned`, `clamp_misaligned`) across all 6 test files. The manual-aligned v2 taxonomy is:

| v2 Class | Type | Used In |
|---|---|---|
| `forklift-with-roll` | Bounding box | E2 |
| `forklift-no-roll` | Bounding box | E2 |
| `clamp-2-arm` | Keypoint skeleton (12 pts) | E4 |
| `clamp-3-arm` | Keypoint skeleton (16 pts) | E4 |
| `clamp-mask` | Instance segmentation | E6 |
| Paper roll (instance-based, no top-level class name) | Keypoint (4 pts) + segmentation | E3, E5 |

**Preparation required:** Update `PRH_CLASSES` constants in all test files and `tests/common/coco_validator.py` to match v2 taxonomy before any automated tests run. This is a blocking prerequisite — all automated tests will produce false results against v1 class names.

### 1.2 Marker Extensions

Current markers in `tests/pytest.ini`: `smoke`, `critical`, `slow`, `prh`.

Test strategy v2 proposes 7 new markers that must be registered before epic testing begins:

| Marker | Purpose |
|---|---|
| `annotation_critical` | Hard blockers before training |
| `annotation_advisory` | Report-only annotation observations |
| `schema` | Category, keypoint-schema, and export-structure checks |
| `geometry` | Polygon, bbox, and keypoint-geometry checks |
| `attributes` | Attribute completeness and consistency checks |
| `edgecase` | Manual-defined difficult scenarios |
| `quality_temp_gate` | Temporary metric checks pending QA sign-off |

**Preparation required:** Register all 7 markers in `tests/pytest.ini`. Tag existing tests with appropriate markers. New tests written per-epic will use both base and extended markers.

### 1.3 Test Data Strategy

Each epic requires representative test data. Two tiers are used:

- **Synthetic fixtures** — Minimal JSON fixtures in `tests/fixtures/` that exercise schema validation without real images. Built once during foundation, extended per epic.
- **Golden sets** — Small curated sets of real annotated frames (sourced from E1 pilot output) used for integration-level validation. Available after E1 pilot completes.

**Preparation required:** Create `tests/fixtures/` directory structure. Build initial synthetic COCO fixture with v2 category IDs. Define golden set curation criteria (minimum frame count, scenario coverage).

### 1.4 CVAT Attribute Validation Infrastructure

No existing test covers CVAT attribute completeness. Attribute validation logic must be added to `tests/common/coco_validator.py` before E2 testing starts:

- Attribute presence check: all 7 attributes populated on every applicable box
- Conditional enforcement: `forklift-with-roll` requires all 7; `forklift-no-roll` requires Clamp Type + Occlusion Level only
- `Roll Count` consistency: value must match the number of roll annotation instances in the clamp for that image

**Preparation required:** Implement attribute validation functions in `coco_validator.py`. Create test fixtures with valid and invalid attribute combinations. Define attribute-to-class conditional rules in test configuration.

---

## 2. Story QA Cards — Epic by Epic

### Epic 1: Annotation Foundation & Pilot Validation

**Epic-level QA prep (before E1 testing starts):**
- Register extended pytest markers in `pytest.ini`
- Align `PRH_CLASSES` constants to v2 taxonomy across all 6 test files and `coco_validator.py`
- Create initial synthetic COCO fixture with v2 category IDs in `tests/fixtures/`
- Prepare manual review checklist template (reused and extended across all epics)

---

#### US-E1-01 — CVAT Environment Access Verification

| Aspect | Detail |
|---|---|
| **QA type** | Manual only |
| **Manual checks** | CVAT login with SAS credentials succeeds; RTSP stream connects and returns frames; test frame uploads to CVAT workspace without error; access issues identified and logged |
| **Automated tests** | None — infrastructure verification, not annotation data |
| **Test rules** | N/A |
| **Blocking / Advisory** | Blocking (gates entire project) |
| **Story-specific prep** | Obtain CVAT credentials from Enstructure before sprint start; confirm VPN/network access to PII-server; prepare RTSP connection test script; document escalation path for access failures |

---

#### US-E1-02 — Pilot Annotation on 50–100 Public Images (All 5 Types)

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | All 5 annotation types applied to pilot set; CVAT attributes populated on forklift boxes (Clamp Type, Occlusion Level, Roll Count, alignment flags); occluded, end-on, and stacked scenarios represented where possible; internal review completed before schema gap report and calibration sign-off are written |
| **Automated tests** | `tests/prh/test_annotation_export.py`: v2 category validation against pilot COCO export, bbox class taxonomy check, keypoint count validation, polygon closure and instance separation check, metal-exclusion heuristic. `tests/prh/test_prelabeling.py`: annotation coverage check (annotated image ratio) |
| **Test rules** | PRH-R2 (forklift bbox classes), PRH-R3 (roll keypoints), PRH-R4 (roll mask instance separation and polygon validity), PRH-R5 (clamp keypoints), PRH-R6 (attributes) — all applied at pilot level |
| **Blocking / Advisory** | Blocking (gates E2–E6) |
| **Story-specific prep** | Source 50–100 public forklift/paper-roll images representative of PRH scenarios; create CVAT pilot project workspace; build first golden-set fixture from pilot export output for downstream test calibration |

---

#### US-E1-03 — Schema Gap Report

| Aspect | Detail |
|---|---|
| **QA type** | Manual only |
| **Manual checks** | Every ambiguity encountered during pilot documented with scenario and conflicting interpretations; each gap has a resolution sourced from CVAT Labeling Manual v1.1 or Enstructure domain expert; resolutions distributed to all annotators; SAS PM sign-off obtained |
| **Automated tests** | None — document deliverable, not annotation data |
| **Test rules** | N/A |
| **Blocking / Advisory** | Blocking (unresolved gaps = schema drift in production batches) |
| **Story-specific prep** | Prepare gap report template before pilot begins; identify Enstructure domain expert contact for ambiguity resolution; set resolution SLA before sprint start |

---

#### US-E1-04 — Per-Frame Effort Benchmark by Annotation Type

| Aspect | Detail |
|---|---|
| **QA type** | Manual only |
| **Manual checks** | Annotation time tracked per frame per annotation type across pilot set; benchmark report produced with median and range per type (forklift bbox, roll keypoints, clamp keypoints, roll segmentation, clamp segmentation); benchmarks broken down by standard vs. edge case complexity; data feeds E2–E6 sprint capacity planning |
| **Automated tests** | None — planning metric, not annotation data |
| **Test rules** | N/A |
| **Blocking / Advisory** | Advisory (informs sprint planning; does not block delivery) |
| **Story-specific prep** | Prepare time-tracking mechanism before pilot (CVAT activity log or manual stopwatch sheet); prepare benchmark report template; define complexity categories (standard / edge case) before timing begins |

---

#### US-E1-05 — Annotator Calibration Sign-off on Edge Cases

| Aspect | Detail |
|---|---|
| **QA type** | Manual only |
| **Manual checks** | Each annotator demonstrates correct handling of: stacked rolls (occluded corners NOT moved to separation line), end-on rolls (all 4 keypoints at ellipse boundary), partial clamps (annotated not skipped), blurry frames (`blurry_skip` vs. mild blur); QA reviewer signs off each annotator individually; QA error-rate baseline established from pilot outputs |
| **Automated tests** | None — human calibration assessment |
| **Test rules** | PRH-R7 (edge case handling) — verified manually at calibration stage |
| **Blocking / Advisory** | Blocking (uncalibrated annotators produce systematic errors in E2+) |
| **Story-specific prep** | Create calibration test set with known-correct and known-incorrect annotations for each edge case type; prepare individual annotator sign-off form; define error rate baseline thresholds before sign-off |

---

### Epic 2: Forklift Detection Batch Delivery

**Epic-level QA prep (before E2 testing starts, builds on E1):**
- Add CVAT attribute validation logic to `tests/common/coco_validator.py`
- Create synthetic COCO fixture with `forklift-with-roll` and `forklift-no-roll` categories including all 7 attributes
- Build golden-set subset from E1 pilot: frames with forklift bounding boxes + attributes for integration testing
- Add `blurry_skip` tag validation to `tests/prh/test_frame_extraction.py`

---

#### US-E2-01 — Frame Extraction & Quality Filtering

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Spot-check sample of uploaded frames for visual quality; verify `blurry_skip` exclusion log counts are reasonable; confirm no visibly blurry frames appear in the CVAT upload set |
| **Automated tests** | `tests/prh/test_frame_extraction.py`: frame count vs. video duration, resolution checks, decode-ability. **New:** `blurry_skip` tag presence validation in extraction log, duplicate frame suppression check |
| **Test rules** | PRH-R1 (frame readiness, crop zone inclusion) |
| **Blocking / Advisory** | Blocking (degraded frames contaminate all downstream annotation) |
| **Story-specific prep** | Prepare sample video segment for automated test extraction; define `blurry_skip` detection threshold or manual tagging protocol; add `blurry_skip` test fixture to `tests/fixtures/`; prepare extraction session log template |

---

#### US-E2-02 — Forklift Bounding Box Geometry & Classification

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Every forklift in every frame has a bounding box — zero missing instances including partial forklifts; class is exactly `forklift-with-roll` or `forklift-no-roll`; box padding ≤ 4 px from outermost visible pixel; `forklift-with-roll` boxes enclose all held rolls' outermost edges; CVAT comment flags resolved before story closes |
| **Automated tests** | `tests/prh/test_annotation_export.py`: v2 category taxonomy enforcement, bbox geometry bounds check (no out-of-image coordinates), class value validation. **New:** bbox padding heuristic (box-to-forklift-area ratio), zero-missing-instance check per image (at least one bbox per image containing a forklift) |
| **Test rules** | PRH-R2 (forklift bbox class taxonomy and box semantics) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Add `forklift-with-roll` / `forklift-no-roll` categories to test fixtures; implement bbox padding validation logic in `coco_validator.py`; prepare per-frame manual review checklist (BRD Section 9.2 per-frame checks) |

---

#### US-E2-03 — CVAT Attribute Schema Population & Validation

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | All 7 attributes set on every applicable box — zero blank fields; `Roll Count` value matches the number of roll instances visible in the clamp on every `forklift-with-roll` box; attribute coverage rate documented in QA report |
| **Automated tests** | `tests/prh/test_annotation_export.py`: **New:** attribute completeness check (no null/blank values), conditional attribute enforcement (`forklift-with-roll` requires all 7; `forklift-no-roll` requires Clamp Type + Occlusion Level), `Roll Count` consistency against annotation instance count per image |
| **Test rules** | PRH-R6 (attribute completeness and conditional consistency) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Implement attribute validation functions in `coco_validator.py`; create test fixtures with valid/invalid attribute combinations; define attribute-to-class conditional rules in test config file |

---

#### US-E2-04 — COCO + YOLO Export & Delivery Package

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Annotation count in exports matches QA-accepted count in CVAT (zero annotation loss); QA sign-off report assembled with frame count, annotation count, attribute coverage rate, error rate, and exclusion log; delivery package complete |
| **Automated tests** | `tests/prh/test_annotation_export.py`: COCO schema validation, YOLO format validation, image-annotation referential integrity (no orphan annotations, no missing image references), category completeness. `tests/prh/test_training_pipeline.py`: train/val/test split ratios match Enstructure-specified values, no image leakage between splits |
| **Test rules** | PRH-R2 (export schema integrity), PRH-R8 (split integrity) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Add YOLO format validation to test suite (currently COCO-only); create export count reconciliation test; confirm split ratios with Enstructure (TBD-06 from BRD) before first export |

---

### Epic 3: Paper Roll Keypoints Batch Delivery

**Epic-level QA prep (before E3 testing starts, builds on E2):**
- Add keypoint count validation to `coco_validator.py` (exactly 4 keypoints per roll instance)
- Add keypoint visibility/occlusion flag validation (COCO `visibility` field: 0=not labeled, 1=occluded, 2=visible)
- Create synthetic COCO fixtures with paper roll keypoint skeletons — standard and edge case variants (occluded, end-on, stacked)
- Extend golden set with E2 frames that include rolls for keypoint integration testing
- Prepare edge case reference sheet for manual reviewers: stacked roll separation line rule, end-on ellipse rule, occluded corner estimation rule

---

#### US-E3-01 — Paper Roll Keypoint Annotation — Standard Cases

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Each in-scope roll has exactly 4 labeled keypoints: `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`; points placed at outermost visible corners of roll face; all in-scope rolls annotated (clamp-held + within ~5 m); distant background rolls excluded; no two rolls share a keypoint instance; keypoint label ordering consistent across all frames |
| **Automated tests** | `tests/prh/test_annotation_export.py`: **New:** keypoint count = 4 per roll instance (reject on 3 or 5), keypoint name validation against schema enum, no duplicate instance IDs, instance count > 0 per annotated image. `tests/prh/test_prelabeling.py`: annotated image ratio meets coverage threshold |
| **Test rules** | PRH-R3 (roll keypoint count, naming, visibility), PRH-R1 (crop zone coverage) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Create test fixture with valid 4-point roll skeleton; create negative fixtures with wrong keypoint count (3, 5) to verify rejection; add keypoint name enum (`Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`) to `coco_validator.py` |

---

#### US-E3-02 — Paper Roll Keypoint Annotation — Edge Cases (Occluded, End-On, Stacked)

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Occluded corners marked `Occluded` in CVAT — not skipped or repositioned to nearest visible point; end-on rolls have all 4 keypoints placed at ellipse boundary, not behind the face; stacked-roll occluded corners NOT moved to visible roll separation line; E1 calibration rules strictly followed; CVAT comment flags resolved before story closes |
| **Automated tests** | `tests/prh/test_annotation_export.py`: **New:** occluded keypoints present with `visibility=1` (not absent — a missing point is a schema violation), no instance has fewer than 4 keypoints even under heavy occlusion. `tests/prh/test_e2e_pipeline.py`: edge case frames appear in golden set with schema-valid annotations |
| **Test rules** | PRH-R3 (occlusion handling) — Blocking; PRH-R7 (edge case coverage) — Advisory |
| **Blocking / Advisory** | Blocking for keypoint presence and count; Advisory for edge case frequency tracking |
| **Story-specific prep** | Create edge case fixtures: roll with 2 occluded corners (`visibility=1`), end-on roll with 4 points on ellipse, stacked roll pair with correct separation; prepare manual review reference images showing correct vs. incorrect occluded corner placement |

---

#### US-E3-03 — COCO + YOLO Export & Delivery of Roll Keypoint Batch

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Annotation count in exports matches CVAT QA-accepted count; 4-point skeleton schema present in both formats; QA sign-off report includes frame count, roll count, edge case count, error rate, exclusion log |
| **Automated tests** | `tests/prh/test_annotation_export.py`: COCO + YOLO schema validation with keypoint skeleton structure, annotation count reconciliation, category definition includes roll keypoint schema. `tests/prh/test_training_pipeline.py`: split ratios match spec, no image leakage between splits |
| **Test rules** | PRH-R3 (keypoint export schema), PRH-R8 (split integrity) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Extend YOLO format validation to cover keypoint export format (differs from bbox-only YOLO); add skeleton definition validation to COCO schema checker; prepare QA sign-off report template for roll keypoint batch |

---

### Epic 4: Clamp Keypoints Batch Delivery

**Epic-level QA prep (before E4 testing starts, builds on E2; can run in parallel with E3):**
- Add clamp keypoint schema validation to `coco_validator.py`: `clamp-2-arm` = exactly 12 keypoints, `clamp-3-arm` = exactly 16 keypoints
- Add keypoint naming convention validation (`{location}-{side}{level}` pattern)
- Add arm ordering validation: Arm 1 keypoints must be leftmost in image x-coordinates
- Create synthetic fixtures for both clamp types — valid and invalid (wrong count, wrong ordering, wrong naming)
- Prepare clamp type identification visual reference for manual reviewers: distinguishing 2-arm variants (single, double) from 3-arm, and out-of-scope types (split arm, double triple)

---

#### US-E4-01 — 2-Arm Clamp Keypoint Annotation (12-Point Schema)

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Each `clamp-2-arm` instance has exactly 12 keypoints (8 arm + 4 pad); arms labeled left-to-right as seen in image (Arm 1 = leftmost); keypoint ordering consistent across all frames; applies to both Single Clamp and Double Clamp variants; points hidden by rolls marked `Hidden/Occluded` — not skipped or shifted; visible points placed precisely; Split Arm and Double Triple Clamp variants NOT annotated; CVAT flags resolved |
| **Automated tests** | `tests/prh/test_annotation_export.py`: **New:** keypoint count = 12 for every `clamp-2-arm` instance (hard reject on 11 or 13), keypoint names validated against 12-point schema (`base-LL`, `arm-LL`, `base-LU`, `arm-LU`, `base-RL`, `arm-RL`, `base-RU`, `arm-RU`, `pad-LL`, `pad-LU`, `pad-RL`, `pad-RU`), left-arm x-coords < right-arm x-coords for non-occluded points, no out-of-scope clamp categories present |
| **Test rules** | PRH-R5 (clamp keypoint schema — 12-pt count, naming, ordering) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Create 12-point fixture with correct naming and left-to-right ordering; create negative fixtures: 11-point, 13-point, reversed arm order; add clamp keypoint name enum to `coco_validator.py`; prepare visual reference showing keypoint placement on 2-arm clamp |

---

#### US-E4-02 — 3-Arm Clamp Keypoint Annotation (16-Point Schema)

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Each `clamp-3-arm` instance has exactly 16 keypoints (12 arm + 4 pad); arms labeled left-to-right; ordering consistent across frames; points hidden by rolls marked `Hidden/Occluded` — not skipped or shifted; visible points placed precisely; out-of-scope clamp types excluded; CVAT flags resolved |
| **Automated tests** | `tests/prh/test_annotation_export.py`: **New:** keypoint count = 16 for every `clamp-3-arm` instance (hard reject on 15 or 17), keypoint names include mid-level additions (`base-LM`, `arm-LM`, `base-RM`, `arm-RM`) plus all 12 from 2-arm schema, left-arm x-coords < mid-arm x-coords < right-arm x-coords for non-occluded points |
| **Test rules** | PRH-R5 (clamp keypoint schema — 16-pt count, naming, ordering) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Create 16-point fixture extending 12-point with mid-level keypoints; create negative fixtures: 15-point, 17-point, mid-arm in wrong position; prepare visual reference for 3-arm clamp keypoint placement and mid-arm identification |

---

#### US-E4-03 — COCO + YOLO Export & Delivery of Clamp Keypoint Batch

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Annotation count in exports matches CVAT; both skeleton schemas present (12-pt and 16-pt); QA sign-off report includes frame count, clamp instance count by type, error rate, exclusion log |
| **Automated tests** | `tests/prh/test_annotation_export.py`: COCO + YOLO schema with both skeleton definitions, annotation count reconciliation, no mixed-type instances (2-arm skeleton on 3-arm category or vice versa). `tests/prh/test_training_pipeline.py`: split ratios, no leakage |
| **Test rules** | PRH-R5 (clamp export schema), PRH-R8 (split integrity) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Extend YOLO keypoint validation to handle dual skeleton schemas (12-pt and 16-pt in same export); add cross-validation: category ID must match skeleton point count |

---

### Epic 5: Paper Roll Segmentation Batch Delivery

**Epic-level QA prep (before E5 testing starts, builds on E3; can run in parallel with E4):**
- Add polygon geometry validation to `coco_validator.py`: closed polygon check, minimum vertex count, no self-intersection
- Add instance separation validation: no two roll masks overlap beyond IoU tolerance threshold
- Add metal exclusion heuristic: roll mask should not contain pixels in clamp keypoint bounding regions (cross-reference E4 keypoints where available)
- Create synthetic fixtures with valid and invalid polygons: merged masks, open polygons, clamp-pixel contamination cases
- Extend golden set with E3 keypoint-annotated frames — keypoints serve as spatial anchors for mask boundary verification

---

#### US-E5-01 — Paper Roll Instance Segmentation Mask — Standard Cases

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | One closed polygon per roll — no merged masks between touching or stacked rolls; polygon boundary follows visible roll boundary precisely; no clamp arm pixels inside any roll mask; all in-scope rolls masked (clamp-held + within ~5 m); distant background rolls excluded; no two rolls share a mask instance; E3 keypoints used as spatial anchors to verify polygon coverage at each corner; CVAT flags resolved |
| **Automated tests** | `tests/prh/test_annotation_export.py`: **New:** polygon closure validation, no zero-area or degenerate polygons, mask instance count matches roll keypoint instance count from E3 (cross-epic consistency check), no duplicate instance IDs. `tests/prh/test_prelabeling.py`: polygon area reasonableness check (area not too small or image-sized) |
| **Test rules** | PRH-R4 (roll mask instance separation, metal exclusion, polygon validity), PRH-R1 (crop zone) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Create valid polygon fixtures (single roll, two adjacent non-overlapping rolls); create negative fixtures: merged mask, open polygon, degenerate polygon; add polygon geometry functions to `coco_validator.py` (area calculation, closure check, self-intersection detection); define acceptable polygon area range heuristic |

---

#### US-E5-02 — Paper Roll Instance Segmentation Mask — Edge Cases

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Frame-edge rolls: polygon closed along the frame boundary — not estimated past visible edge; end-face-visible rolls: elliptical face included in polygon with approximately 12 vertices to represent curve accurately; occlusion boundaries: polygon follows visible occlusion edge precisely — no pixels from occluding object inside mask; no clamp pixels inside any roll mask even at tight occlusion boundaries; partially off-frame rolls annotated not skipped; CVAT flags resolved |
| **Automated tests** | `tests/prh/test_annotation_export.py`: **New:** frame-edge polygon validation (vertices at image boundary are valid), minimum vertex count for curved surfaces (≥ 10 for elliptical end faces), polygon-within-image-bounds check (allows frame-edge contact but rejects out-of-bounds). `tests/prh/test_e2e_pipeline.py`: edge case golden set coverage |
| **Test rules** | PRH-R4 (polygon boundary rules for edge cases), PRH-R7 (edge case coverage) — Blocking for polygon validity; Advisory for edge case frequency |
| **Blocking / Advisory** | Blocking for polygon geometry validity; Advisory for edge case frequency tracking |
| **Story-specific prep** | Create frame-edge polygon fixture (vertices touching image boundary); create elliptical face fixture with ~12 vertices; prepare manual review reference images: correct vs. incorrect frame-edge closure, correct vs. incorrect occlusion boundary tracing |

---

#### US-E5-03 — COCO + YOLO Export & Delivery of Roll Segmentation Batch

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Annotation count in exports matches CVAT; per-instance roll polygons with no merges confirmed; QA sign-off report includes frame count, roll instance count, edge case count, error rate, exclusion log |
| **Automated tests** | `tests/prh/test_annotation_export.py`: COCO + YOLO schema with segmentation polygon format, annotation count reconciliation, no annotations referencing missing images. `tests/prh/test_training_pipeline.py`: split ratios match spec, no image leakage between splits |
| **Test rules** | PRH-R4 (segmentation export schema), PRH-R8 (split integrity) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Extend YOLO segmentation format validation (polygon coordinate pairs format differs from keypoint YOLO); add mask-count-per-image reconciliation test |

---

### Epic 6: Clamp Segmentation Batch Delivery

**Epic-level QA prep (before E6 testing starts, builds on E4; can run in parallel with E5):**
- Add clamp mask inclusion/exclusion validation to `coco_validator.py`: class must be `clamp-mask`, one polygon per clamp assembly
- Add polygon density validation: straight edges ≥ 2 pts, curved piston housings 6–10 pts per curve (vertices-per-perimeter-length ratio heuristic)
- Add clamp-vs-roll mask overlap check: `clamp-mask` and roll segmentation mask should not overlap significantly (IoU < threshold)
- Create synthetic fixtures for `clamp-mask` polygons: correct inclusion boundaries and invalid variants (roll pixels included, insufficient vertex density)
- Prepare consolidated export validation: all 5 model types present in single final delivery package

---

#### US-E6-01 — Clamp Assembly Segmentation Mask

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | One polygon per clamp assembly, class `clamp-mask` — no merged or split instances; mask includes: arm surfaces, pistons, hydraulic cylinders, mounting body/carriage plate, protective arm covers; mask excludes: paper roll surfaces, forklift mast/carriage beyond clamp mount, parts fully hidden behind rolls; chains and hoses excluded unless structurally prominent; straight edges ≥ 2 pts; curved piston housings 6–10 pts per curve; density consistent across all instances; no two assemblies share a mask; CVAT flags resolved |
| **Automated tests** | `tests/prh/test_annotation_export.py`: **New:** `clamp-mask` category validation, one instance per clamp assembly (no split masks), polygon density heuristic (minimum vertex count per perimeter length), `clamp-mask` vs. roll-mask IoU < threshold (cross-epic check using E5 output). `tests/prh/test_prelabeling.py`: polygon area reasonableness |
| **Test rules** | PRH-R5 (clamp schema extended to masks), PRH-R4 (mask exclusion rules) — Blocking |
| **Blocking / Advisory** | Blocking |
| **Story-specific prep** | Create `clamp-mask` polygon fixture with correct inclusion boundaries; create negative fixture: roll pixels inside clamp mask, insufficient vertex density on curves; implement polygon density validator in `coco_validator.py`; prepare inclusion/exclusion visual reference for manual reviewers (what to include and exclude with annotated example photos) |

---

#### US-E6-02 — Final COCO + YOLO Export & Consolidated Dataset Delivery

| Aspect | Detail |
|---|---|
| **QA type** | Manual + Automated |
| **Manual checks** | Clamp segmentation export counts match CVAT; consolidated package includes all 5 model types from E2–E6; train/val/test splits consistent across all model types; final QA sign-off report covers all 5 types; package handed off to Enstructure |
| **Automated tests** | `tests/prh/test_annotation_export.py`: COCO + YOLO schema for clamp masks, annotation count reconciliation. `tests/prh/test_training_pipeline.py`: split ratios across all 5 model types, no cross-split leakage. `tests/prh/test_e2e_pipeline.py`: **New:** consolidated package validation — all 5 category types present, all export formats present, golden-set frames have annotations for all applicable types. `tests/prh/test_model_evaluation.py`: temporary metric reporting only — not release-blocking per test strategy v2 Section 10 governance |
| **Test rules** | PRH-R5 + PRH-R4 (export schema), PRH-R8 (split integrity + metric governance) — Blocking for splits; Advisory for metrics |
| **Blocking / Advisory** | Blocking for export completeness and split integrity; Advisory for model metrics until QA sign-off is recorded per test strategy v2 Section 10 |
| **Story-specific prep** | Build consolidated export validation test checking all 5 model types in one pass; create final golden-set fixture spanning all annotation types; prepare final QA report template aggregating all epic-level reports (E2–E6); confirm metric thresholds remain Advisory until explicit QA sign-off |

---

## 3. Cross-Reference Index

### 3.1 Story → Test Rules & Test Files

| Story | PRH Rules | Test Files | QA Type | Level |
|---|---|---|---|---|
| US-E1-01 | — | — | Manual only | Blocking |
| US-E1-02 | PRH-R2, R3, R4, R5, R6 | `tests/prh/test_annotation_export.py`, `tests/prh/test_prelabeling.py` | Manual + Auto | Blocking |
| US-E1-03 | — | — | Manual only | Blocking |
| US-E1-04 | — | — | Manual only | Advisory |
| US-E1-05 | PRH-R7 | — | Manual only | Blocking |
| US-E2-01 | PRH-R1 | `tests/prh/test_frame_extraction.py` | Manual + Auto | Blocking |
| US-E2-02 | PRH-R2 | `tests/prh/test_annotation_export.py` | Manual + Auto | Blocking |
| US-E2-03 | PRH-R6 | `tests/prh/test_annotation_export.py` | Manual + Auto | Blocking |
| US-E2-04 | PRH-R2, R8 | `tests/prh/test_annotation_export.py`, `tests/prh/test_training_pipeline.py` | Manual + Auto | Blocking |
| US-E3-01 | PRH-R1, R3 | `tests/prh/test_annotation_export.py`, `tests/prh/test_prelabeling.py` | Manual + Auto | Blocking |
| US-E3-02 | PRH-R3, R7 | `tests/prh/test_annotation_export.py`, `tests/prh/test_e2e_pipeline.py` | Manual + Auto | Blocking + Advisory |
| US-E3-03 | PRH-R3, R8 | `tests/prh/test_annotation_export.py`, `tests/prh/test_training_pipeline.py` | Manual + Auto | Blocking |
| US-E4-01 | PRH-R5 | `tests/prh/test_annotation_export.py` | Manual + Auto | Blocking |
| US-E4-02 | PRH-R5 | `tests/prh/test_annotation_export.py` | Manual + Auto | Blocking |
| US-E4-03 | PRH-R5, R8 | `tests/prh/test_annotation_export.py`, `tests/prh/test_training_pipeline.py` | Manual + Auto | Blocking |
| US-E5-01 | PRH-R1, R4 | `tests/prh/test_annotation_export.py`, `tests/prh/test_prelabeling.py` | Manual + Auto | Blocking |
| US-E5-02 | PRH-R4, R7 | `tests/prh/test_annotation_export.py`, `tests/prh/test_e2e_pipeline.py` | Manual + Auto | Blocking + Advisory |
| US-E5-03 | PRH-R4, R8 | `tests/prh/test_annotation_export.py`, `tests/prh/test_training_pipeline.py` | Manual + Auto | Blocking |
| US-E6-01 | PRH-R4, R5 | `tests/prh/test_annotation_export.py`, `tests/prh/test_prelabeling.py` | Manual + Auto | Blocking |
| US-E6-02 | PRH-R4, R5, R8 | `tests/prh/test_annotation_export.py`, `tests/prh/test_training_pipeline.py`, `tests/prh/test_e2e_pipeline.py`, `tests/prh/test_model_evaluation.py` | Manual + Auto | Blocking + Advisory |

---

### 3.2 Rule → Stories (Reverse Lookup)

| Rule | Summary | Affected Stories | Level |
|---|---|---|---|
| PRH-R1 | Crop zone coverage, frame readiness, partial object handling | US-E2-01, US-E3-01, US-E5-01 | Blocking |
| PRH-R2 | Forklift bbox class taxonomy and box semantics | US-E1-02, US-E2-02, US-E2-04 | Blocking |
| PRH-R3 | Roll keypoints — 4-pt count, naming, occlusion handling | US-E1-02, US-E3-01, US-E3-02, US-E3-03 | Blocking |
| PRH-R4 | Roll mask — instance separation, metal exclusion, polygon validity | US-E1-02, US-E5-01, US-E5-02, US-E5-03, US-E6-01, US-E6-02 | Blocking |
| PRH-R5 | Clamp keypoint schemas (12-pt / 16-pt) and clamp mask class | US-E1-02, US-E4-01, US-E4-02, US-E4-03, US-E6-01, US-E6-02 | Blocking |
| PRH-R6 | CVAT attribute completeness and conditional logic | US-E1-02, US-E2-03 | Blocking |
| PRH-R7 | Edge case handling — blur, foreshortening, multi-forklift, damaged rolls | US-E1-05, US-E3-02, US-E5-02 | Advisory (unless export-invalid) |
| PRH-R8 | Split integrity, no leakage, metric governance | US-E2-04, US-E3-03, US-E4-03, US-E5-03, US-E6-02 | Blocking (splits); Advisory (metrics) |

---

### 3.3 Test File → Stories Coverage

| Test File | Stories Covered | Primary Focus |
|---|---|---|
| `tests/prh/test_frame_extraction.py` | US-E2-01 | Frame quality, `blurry_skip` tagging, extraction counts |
| `tests/prh/test_prelabeling.py` | US-E1-02, US-E3-01, US-E5-01, US-E6-01 | Coverage checks, polygon sanity, annotation presence |
| `tests/prh/test_annotation_export.py` | US-E1-02, US-E2-02, US-E2-03, US-E2-04, US-E3-01, US-E3-02, US-E3-03, US-E4-01, US-E4-02, US-E4-03, US-E5-01, US-E5-02, US-E5-03, US-E6-01, US-E6-02 | Primary gate — schema, taxonomy, keypoints, masks, attributes |
| `tests/prh/test_training_pipeline.py` | US-E2-04, US-E3-03, US-E4-03, US-E5-03, US-E6-02 | Split ratios, no leakage, class presence across splits |
| `tests/prh/test_e2e_pipeline.py` | US-E3-02, US-E5-02, US-E6-02 | Golden set coverage, edge case presence, stage handoff |
| `tests/prh/test_model_evaluation.py` | US-E6-02 | Temporary metric reporting (Advisory only until QA sign-off) |

---

### 3.4 Stories with Manual-Only Verification

Four stories have no automated test coverage — manual verification is the only QA mechanism::

| Story | Reason |
|---|---|
| US-E1-01 | Infrastructure access verification — no annotation artifact produced |
| US-E1-03 | Document deliverable — schema gap report content cannot be automated |
| US-E1-04 | Planning metric — effort benchmark data is a human observation |
| US-E1-05 | Human calibration assessment — annotator sign-off requires reviewer judgment |

Two additional checks within automated stories require human reviewer discretion and cannot be fully automated:
- **US-E2-02:** Box padding ≤ 4 px exact pixel measurement requires visual verification against each forklift silhouette
- **US-E6-01:** Chain/hose structural prominence judgment requires domain knowledge the automated test cannot replicate

---

*Document Version 1.0 — Prepared by SAS QA Team — 2026-04-20*
*Source: BRD_Enstructure_DataLabeling.md | EPICS_Enstructure_DataLabeling.md | US_Enstructure_DataLabeling_E1–E6.md | test-strategy-prh-keypoints-v2.md*
*Status: Draft*
