# PRH Test Strategy: Keypoints, Instance Segmentation & Clamp Types

**Product area:** Paper Roll Handling (PRH) — Annotation & Model Pipeline
**Date:** 2026-04-13 | **Updated:** 2026-04-13
**Author:** QA
**Status:** Draft
**References:**
- KMS-SAS-ENS Annotation Pipeline Design & Strategy (docx)
- KMS Work Scope v2 (docx)
- [SAS QA Best Practice](../../requirements/[SAS]QA%20best%20practice.md)
- Existing test suite: `tests/prh/`

---

## Table of Contents

1. [Scope & What Is Changing](#1-scope--what-is-changing)
2. [Out of Scope](#2-out-of-scope)
3. [Annotation Pipeline & QA Touchpoints](#3-annotation-pipeline--qa-touchpoints)
4. [Test Phases & Approaches](#4-test-phases--approaches)
5. [Testing Workflow](#5-testing-workflow)
6. [Risk Model](#6-risk-model)
7. [Test Portfolio (Layered)](#7-test-portfolio-layered)
8. [Quality Signals & Gates](#8-quality-signals--gates)
9. [Feature Matrix vs Test Matrix](#9-feature-matrix-vs-test-matrix)
10. [Test Implementation Plan](#10-test-implementation-plan)
11. [Test Environment](#11-test-environment)
12. [Testing Tools](#12-testing-tools)
13. [CI/CD Stages](#13-cicd-stages)
14. [Flake Management](#14-flake-management)
15. [Test Data Strategy](#15-test-data-strategy)
16. [Deliverables](#16-deliverables)
17. [Definition of Done](#17-definition-of-done)
18. [Appendix A: COCO Keypoint Format Reference](#appendix-a-coco-keypoint-format-reference)
19. [Appendix B: OKS (Object Keypoint Similarity)](#appendix-b-oks-object-keypoint-similarity)
20. [Appendix C: ML Quality Gate Metric Definitions](#appendix-c-ml-quality-gate-metric-definitions)

---

## 1. Scope & What Is Changing

### New Annotation Capabilities

The PRH pipeline is expanding from bounding-box + polygon segmentation to a richer annotation schema that includes **keypoints**, **instance segmentation**, and **clamp-type differentiation**.

| Feature | Description | Priority |
|---------|-------------|----------|
| **Forklift bbox** | Bounding box for forklift with/without paper roll | High |
| **Paper Roll Keypoints** | 4 keypoints (Top-Left, Top-Right, Bottom-Left, Bottom-Right), visible + occluded | High |
| **Single Clamp (clamp_2_arm)** | 2 pairs of arms attached to one arm; 12 keypoints | **High** |
| **Double Clamp (clamp_2_arm)** | 2 pairs of arms, each arm to a small pad; 12 keypoints | **High** |
| **Triple Clamp (clamp_3_arm)** | 3 pairs of arms, each arm to a small pad; 16 keypoints | **Medium** |
| **Instance Segmentation** | Polygon masks for clamps and paper rolls | High |

### Updated Class Taxonomy

Previous (5 classes):

```
paper_roll, clamp_single, clamp_multi, clamp_aligned, clamp_misaligned
```

New (expanded — to be confirmed against CVAT project labels):

```
paper_roll          — bbox + 4 keypoints + instance segmentation
forklift            — bbox (with/without paper roll attribute)
clamp_2_arm         — single/double clamp; bbox + 12 keypoints + instance segmentation
clamp_3_arm         — triple clamp; bbox + 16 keypoints + instance segmentation
```

### Keypoint Schemas

**Paper Roll — 4 keypoints:**

| Index | Name | Description |
|-------|------|-------------|
| 0 | top_left | Top-left corner of paper roll |
| 1 | top_right | Top-right corner of paper roll |
| 2 | bottom_left | Bottom-left corner of paper roll |
| 3 | bottom_right | Bottom-right corner of paper roll |

Visibility flag per COCO spec: `0` = not labeled, `1` = labeled but occluded, `2` = labeled and visible.

**Single/Double Clamp (clamp_2_arm) — 12 keypoints:**

| Index | Name | Description |
|-------|------|-------------|
| 0–5 | arm_pair_1_kp0…kp5 | First pair of arms (6 keypoints) |
| 6–11 | arm_pair_2_kp0…kp5 | Second pair of arms (6 keypoints) |

**Triple Clamp (clamp_3_arm) — 16 keypoints:**

| Index | Name | Description |
|-------|------|-------------|
| 0–5 | arm_pair_1_kp0…kp5 | First pair of arms |
| 6–11 | arm_pair_2_kp0…kp5 | Second pair of arms |
| 12–15 | arm_pair_3_kp0…kp3 | Third pair of arms (4 keypoints) |

> **Note:** Exact keypoint names/indices must be confirmed from the CVAT annotation spec or the COCO export `categories[].keypoints` field before test implementation.

---

## 2. Out of Scope

The following areas are explicitly **not** covered by this test strategy:

| Excluded Area | Reason |
|---------------|--------|
| **Edge AI / ESP integration testing** | Covered by separate SAS ESP test strategy; PRH QA owns annotation & model pipeline only |
| **Camera hardware / stream quality** | Camera QA is a separate concern (stream uptime, FPS, calibration); PRH tests start from extracted frames |
| **Real-time alert delivery & routing** | Downstream of model inference; owned by ESP/alert platform team |
| **CVAT UI/UX testing** | CVAT is a third-party tool; we validate its *exports*, not its interface |
| **Annotator workflow / task assignment** | Operational process, not a testable artifact; annotator guidelines are a separate document |
| **Model architecture selection / hyperparameter tuning** | ML engineering responsibility; QA validates outputs against quality gates, not design choices |
| **Performance / load testing of inference at scale** | Deferred until model is deployed to edge hardware; current focus is annotation pipeline correctness |
| **Security testing (auth, encryption, access control)** | Covered by platform-level security testing; no PRH-specific security surface |
| **Compliance / regulatory testing** | Tracked separately under [SAS QA Best Practice](../../requirements/[SAS]QA%20best%20practice.md) |

---

## 3. Annotation Pipeline & QA Touchpoints

### Pipeline Stages

```
┌──────────┐    ┌──────────────┐    ┌─────────────┐    ┌────────────┐    ┌──────────────┐    ┌────────────┐
│  Video   │───▶│    Frame     │───▶│ Pre-labeling │───▶│  Human     │───▶│ COCO Export  │───▶│  YOLO      │
│  Source  │    │  Extraction  │    │ (SAM2/SAM3)  │    │ Annotation │    │ (CVAT)       │    │  Training  │
│          │    │  (FFmpeg)    │    │              │    │ (CVAT)     │    │              │    │            │
└──────────┘    └──────────────┘    └─────────────┘    └────────────┘    └──────────────┘    └────────────┘
                      │QA                 │QA                                  │QA                 │QA
                      ▼                   ▼                                    ▼                   ▼
               ┌──────────────┐    ┌─────────────┐                      ┌──────────────┐    ┌────────────┐
               │test_frame_   │    │test_pre-     │                      │test_annot-   │    │test_train- │
               │extraction.py │    │labeling.py   │                      │ation_export  │    │ing_pipeline│
               └──────────────┘    └─────────────┘                      │.py           │    │.py         │
                                                                        └──────────────┘    └────────────┘

                                                                                                  │
                                                                                                  ▼
                                                                                           ┌────────────┐
                                                                                           │  Model     │───▶ Deployment
                                                                                           │ Evaluation │
                                                                                           └────────────┘
                                                                                                 │QA
                                                                                                 ▼
                                                                                           ┌────────────┐
                                                                                           │test_model_ │
                                                                                           │evaluation  │
                                                                                           │.py         │
                                                                                           └────────────┘
```

### QA Touchpoints by Pipeline Stage

| Stage | Input | Output | QA Responsibility | Test File |
|-------|-------|--------|-------------------|-----------|
| **1. Frame Extraction** | Raw video | JPEG frames at 1 FPS | Validate frame count, resolution (≥640×480), no corruption, no near-duplicates | `test_frame_extraction.py` |
| **2. Pre-labeling** | Frames | COCO JSON with AI-generated polygons + keypoints | Validate pre-label format, coverage (≥50% images), polygon geometry, PRH classes present | `test_prelabeling.py` |
| **3. Human Annotation** | Pre-labels in CVAT | Corrected annotations in CVAT | *Out of scope* — annotator guidelines separate; QA validates exports | — |
| **4. COCO Export** | CVAT project | COCO JSON with bbox, segmentation, keypoints | **Primary QA focus:** schema compliance, keypoint counts, visibility flags, class completeness, instance separation, polygon validity | `test_annotation_export.py` |
| **5. Training** | COCO JSON → YOLO format splits | Trained YOLO model weights | Validate 70/15/15 split, no data leakage, all classes in all splits, loss convergence, no overfitting | `test_training_pipeline.py` |
| **6. Model Evaluation** | Model weights + golden test set | Metrics (recall, precision, mAP, OKS, mask IoU) | Validate model meets quality gates, per-class recall, keypoint OKS, inference latency | `test_model_evaluation.py` |
| **7. E2E Pipeline** | Video → model inference | End-to-end validated output | Validate full pipeline chain, golden set detection rate, stage handoff integrity | `test_e2e_pipeline.py` |

### Where Keypoint QA Is Critical

Keypoint testing is concentrated at **stages 2, 4, and 6**:

- **Pre-labeling (stage 2):** SAM2/SAM3 must produce keypoint placeholders or predictions that annotators can correct
- **COCO Export (stage 4):** *Highest risk.* Wrong keypoint count, swapped indices, or invalid visibility flags cascade into bad training data
- **Model Evaluation (stage 6):** OKS metric validates that the model learned correct keypoint positions from the annotation data

---

## 4. Test Phases & Approaches

### Test Phases

Testing follows the annotation pipeline lifecycle in four distinct phases:

| Phase | When | What We Test | Approach | Blocking? |
|-------|------|-------------|----------|-----------|
| **Phase 1: Data Preparation** | After frame extraction + pre-labeling | Frames are extractable, correct FPS/resolution, pre-labels have valid format and cover PRH classes | Automated smoke tests, run on every new video batch | No (advisory) |
| **Phase 2: Annotation Quality** | After CVAT export | COCO schema, keypoint schemas per category, visibility flags, instance segmentation, class completeness and balance | Automated critical tests, run on every COCO export | **Yes — blocks training** |
| **Phase 3: Training Validation** | After YOLO training completes | Split integrity (70/15/15), no leakage, all classes in all splits, loss convergence, no overfitting | Automated critical + slow tests, run post-training | **Yes — blocks evaluation** |
| **Phase 4: Model Quality Gates** | Before model deployment | Recall, precision, mAP, OKS per category, mask IoU, inference latency, golden set detection rate | Automated quality gates against thresholds | **Yes — blocks release** |

### Test Approaches

| Approach | Description | Applied To |
|----------|-------------|-----------|
| **Schema Validation** | Validate COCO JSON structure, field types, array lengths against the spec. Deterministic, fast, no ML required | Annotation export, keypoint counts, visibility flags |
| **Data Integrity Checks** | Cross-reference between pipeline stages (frame filenames ↔ COCO images, annotation IDs ↔ image IDs, category IDs ↔ annotation category references) | Export integrity, split leakage, handoff validation |
| **Statistical Distribution Analysis** | Validate class balance (≥5% per class), keypoint visibility distribution (annotated set should have both visible and occluded), annotation coverage (≥80% images annotated) | Class balance, visibility coverage, annotation completeness |
| **Geometric Validation** | Validate polygon geometry (even coords, ≥3 vertices, within bounds, non-zero area), keypoints within bbox, instance mask non-overlap | Polygon quality, keypoint-to-bbox consistency |
| **Threshold-Based Quality Gates** | Compare model metrics against minimum/target thresholds. Binary pass/fail decisions | Recall, precision, mAP, OKS, mask IoU, latency |
| **Golden Set Evaluation** | Run model inference on expert-labeled reference images and compare to ground truth. Provides repeatable regression detection | Model accuracy, OKS per category, detection rate |
| **Regression Testing** | Re-run full test suite when annotation schema changes, new classes added, or model retrained. Catch regressions in previously passing tests | End-to-end after any pipeline change |

---

## 5. Testing Workflow

### Day-to-Day Workflow

```
Developer/Annotator Action              QA Testing Response
─────────────────────────               ──────────────────────────────

1. New video batch arrives          →   Run: pytest -m smoke -m prh
   Frames extracted (FFmpeg)            Validates: frame count, resolution, no corruption

2. Pre-labeling runs (SAM2/SAM3)   →   Run: pytest tests/prh/test_prelabeling.py
                                        Validates: pre-label format, coverage, polygon quality

3. Annotators complete CVAT tasks   →   Run: pytest tests/prh/test_annotation_export.py -m critical
   COCO JSON exported                   Validates: schema, keypoints, instance seg, class balance
                                        ⚠️ BLOCKS TRAINING if critical tests fail

4. Training data split + YOLO       →   Run: pytest tests/prh/test_training_pipeline.py -m critical
   training completes                   Validates: split ratios, no leakage, convergence
                                        ⚠️ BLOCKS EVALUATION if critical tests fail

5. Model evaluation on golden set   →   Run: pytest tests/prh/test_model_evaluation.py -m critical
                                        Validates: recall, precision, mAP, OKS, latency
                                        ⚠️ BLOCKS RELEASE if quality gates fail

6. Full pipeline validation         →   Run: pytest -m prh --tb=long
                                        Validates: E2E, all stages, handoffs
```

### Automated CI Triggers

| Trigger | Test Scope | Markers | Max Duration |
|---------|-----------|---------|-------------|
| PR opened / updated | Smoke + critical unit tests | `-m "smoke or critical" -m prh` | ≤ 15 min |
| Merge to main | Full PRH suite | `-m prh` | ≤ 30 min |
| Nightly schedule | Full suite + slow + golden set | `-m prh` (all markers) | ≤ 60 min |
| Pre-release | Full suite + strict mode | `-m prh --maxfail=0` | ≤ 60 min |
| COCO export updated | Annotation export tests | `test_annotation_export.py -m critical` | ≤ 10 min |
| Model weights updated | Model evaluation tests | `test_model_evaluation.py -m critical` | ≤ 20 min |

### Failure Response Process

1. **Test fails in CI** → Capture failing command, error output, and test marker
2. **Classify** → Environment issue / known flake / genuine regression
3. **If regression** → Block pipeline progression; file defect with priority matching risk level (P0/P1/P2)
4. **If flake** → Quarantine with owner + 14-day expiry; do not block pipeline
5. **If environment** → Fix environment; re-run only failed tests
6. **Report** → Update pipeline health dashboard; notify team via alert channel

---

## 6. Risk Model

### Critical Journeys & Failure Modes

| # | Journey | Failure Modes | Impact | Likelihood | Risk | Primary Tests |
|---|---------|---------------|--------|------------|------|---------------|
| J1 | Keypoint annotation export | Wrong keypoint count, swapped indices, missing visibility flags | **P0** — incorrect model training | Med | **Critical** | Unit + Integration |
| J2 | Clamp-type classification | clamp_2_arm / clamp_3_arm mislabeled, wrong keypoint schema per type | **P0** — model learns wrong anatomy | Med | **Critical** | Unit + Integration |
| J3 | Instance segmentation export | Invalid polygons, missing masks, overlapping instances not separated | **P1** — degraded segmentation model | Med | **High** | Integration |
| J4 | Forklift bbox with/without roll | Missing attribute, inconsistent bbox when roll present/absent | **P1** — detection regression | Low | **High** | Integration |
| J5 | Paper roll keypoint visibility | Occluded keypoints labeled as visible (or vice versa) | **P1** — model learns incorrect occlusion | Med | **High** | Unit + Integration |
| J6 | Model inference on new classes | Keypoint regression head wrong output shape, mAP regression | **P0** — broken inference | Med | **Critical** | Integration + E2E |
| J7 | Training data split leakage | Keypoint annotations leak across train/val/test | **P1** — inflated metrics | Low | **High** | Unit |
| J8 | COCO schema with keypoints | Malformed `keypoints` / `num_keypoints` fields | **P0** — training crash | Med | **Critical** | Unit |

### Risk Coverage Targets

| Priority | Coverage Target | Review |
|----------|----------------|--------|
| P0 Critical | 100% | Independent audit |
| P1 High | ≥ 95% | Senior QA review |
| P2 Medium | ≥ 80% | Peer review |
| P3 Low | ≥ 60% | Self-review |

---

## 7. Test Portfolio (Layered)

### Test Pyramid for PRH Keypoints

```text
           /\
          /E2E\          5-10% — Full pipeline: video → export → train → infer
         /------\
        /Integr. \       20-30% — COCO export validation, model load, inference shape
       /----------\
      /  Unit      \     60-70% — Keypoint schema, polygon geometry, visibility flags
     /--------------\
```

### Layer Breakdown

#### L1 — Unit Tests (60-70%)

Fast, isolated, no external dependencies. Run on every PR.

| Test Area | What to Validate | Priority |
|-----------|-----------------|----------|
| **Keypoint count per category** | `paper_roll` → 4 kp, `clamp_2_arm` → 12 kp, `clamp_3_arm` → 16 kp | P0 |
| **Keypoint coordinate bounds** | All `(x, y)` within image dimensions | P0 |
| **Visibility flag values** | Each flag ∈ `{0, 1, 2}` (COCO spec) | P0 |
| **`num_keypoints` consistency** | `num_keypoints` field matches count of visible+occluded keypoints | P0 |
| **Keypoint name/order** | `categories[].keypoints` array matches expected schema | P0 |
| **Instance segmentation polygons** | Even coordinate count, ≥ 3 vertices, within bounds, non-zero area | P1 |
| **Bbox ↔ keypoint consistency** | All keypoints fall within or near the annotation bbox | P1 |
| **Clamp type ↔ keypoint schema** | `clamp_2_arm` annotations never have 16 kp; `clamp_3_arm` never has 12 kp | P0 |
| **Forklift attribute validation** | `with_roll` / `without_roll` attribute present and boolean | P1 |
| **Class balance (updated classes)** | Each class ≥ 5% of total annotations | P2 |

#### L2 — Integration Tests (20-30%)

Validate boundaries between pipeline stages with real data.

| Test Area | What to Validate | Priority |
|-----------|-----------------|----------|
| **COCO export round-trip** | Export from CVAT → load → keypoints parseable | P0 |
| **Model input shape** | Keypoint regression head accepts correct tensor shape per clamp type | P0 |
| **Training data splits with keypoints** | Keypoint annotations present in all splits; no leakage | P1 |
| **Pre-labeling with keypoints** | SAM2/SAM3 pre-labels include keypoint predictions or placeholders | P1 |
| **Multi-instance separation** | Multiple clamps in one image have distinct instance IDs and non-overlapping segmentation masks | P1 |
| **Golden test set coverage** | Golden set includes all clamp types and keypoint visibility states | P1 |

#### L3 — E2E Tests (5-10%)

Critical path only. Expensive — run nightly or pre-release.

| Test Area | What to Validate | Priority |
|-----------|-----------------|----------|
| **Full pipeline with keypoints** | Video → frame extraction → annotation → COCO export → training → inference | P0 |
| **Inference output shape** | Model outputs correct keypoint count for each detected clamp type | P0 |
| **Quality gates with keypoint metrics** | OKS (Object Keypoint Similarity) or per-keypoint accuracy meets thresholds | P1 |

---

## 8. Quality Signals & Gates

### What Blocks Merge (PR Gate)

| Gate | Condition | Budget |
|------|-----------|--------|
| Lint + type check | Zero errors | < 1 min |
| Unit tests (`-m "smoke or critical"`) | 100% pass | < 5 min |
| COCO schema validation | Zero keypoint schema errors | < 2 min |
| **Total PR gate** | All green | **p50 ≤ 8 min, p95 ≤ 15 min** |

### What Blocks Deploy (Release Gate)

| Gate | Condition |
|------|-----------|
| Full test suite (`-m prh`) | 100% pass for `critical`, ≥ 95% overall |
| Model quality gates | Recall ≥ 0.95, Precision ≥ 0.85, mAP@0.5 ≥ 0.75 |
| Keypoint accuracy (OKS) | OKS ≥ 0.70 (clamp_2_arm), OKS ≥ 0.65 (clamp_3_arm) |
| Instance segmentation IoU | Mean mask IoU ≥ 0.75 |
| Class coverage audit | All new classes have direct test evidence |
| Golden test set pass rate | ≥ 90% detection on golden set |

### ML-Specific Quality Gates (Extended)

See [Appendix C](#appendix-c-ml-quality-gate-metric-definitions) for full metric definitions, formulas, and interpretation guidance.

| Metric | Minimum | Target | Scope |
|--------|---------|--------|-------|
| Recall (overall) | ≥ 0.95 | ≥ 0.98 | All classes |
| Precision (overall) | ≥ 0.85 | ≥ 0.90 | All classes |
| F1-Score | ≥ 0.90 | ≥ 0.94 | All classes |
| mAP@0.5 | ≥ 0.75 | ≥ 0.85 | All classes |
| Latency P95 | ≤ 150 ms | ≤ 100 ms | Edge hardware |
| **OKS (clamp_2_arm)** | ≥ 0.70 | ≥ 0.80 | Single/double clamp keypoints |
| **OKS (clamp_3_arm)** | ≥ 0.65 | ≥ 0.75 | Triple clamp keypoints |
| **OKS (paper_roll)** | ≥ 0.75 | ≥ 0.85 | Paper roll 4-keypoint |
| **Mask IoU (instance seg)** | ≥ 0.75 | ≥ 0.85 | Clamps + paper rolls |
| **Per-class recall** | ≥ 0.90 | ≥ 0.95 | Each class individually |

---

## 9. Feature Matrix vs Test Matrix

Every new feature must map to at least one automated test. Release is blocked if critical features have no direct evidence.

| Feature ID | Feature | Coverage | Evidence | Risk | Owner | Due |
|-----------|---------|----------|----------|------|-------|-----|
| PRH-KP-01 | Paper roll 4 keypoints (visible) | `none` → **TBD** | `test_annotation_export.py::TestKeypointSchema` | P0 | — | — |
| PRH-KP-02 | Paper roll 4 keypoints (occluded) | `none` → **TBD** | `test_annotation_export.py::TestKeypointVisibility` | P1 | — | — |
| PRH-KP-03 | clamp_2_arm 12 keypoints | `none` → **TBD** | `test_annotation_export.py::TestClampKeypointCount` | P0 | — | — |
| PRH-KP-04 | clamp_3_arm 16 keypoints | `none` → **TBD** | `test_annotation_export.py::TestClampKeypointCount` | P0 | — | — |
| PRH-KP-05 | Clamp type ↔ keypoint schema match | `none` → **TBD** | `test_annotation_export.py::TestClampTypeKeypointConsistency` | P0 | — | — |
| PRH-SEG-01 | Instance seg for clamps | `indirect` | `test_annotation_export.py::TestPolygonValidity` | P1 | — | — |
| PRH-SEG-02 | Instance seg for paper rolls | `indirect` | `test_annotation_export.py::TestPolygonValidity` | P1 | — | — |
| PRH-SEG-03 | Multi-instance separation | `none` → **TBD** | `test_annotation_export.py::TestInstanceSeparation` | P1 | — | — |
| PRH-BB-01 | Forklift bbox (with roll) | `none` → **TBD** | `test_annotation_export.py::TestForkliftBbox` | P1 | — | — |
| PRH-BB-02 | Forklift bbox (without roll) | `none` → **TBD** | `test_annotation_export.py::TestForkliftBbox` | P1 | — | — |
| PRH-MDL-01 | Model inference keypoint output shape | `none` → **TBD** | `test_model_evaluation.py::TestKeypointInference` | P0 | — | — |
| PRH-MDL-02 | OKS quality gate | `none` → **TBD** | `test_model_evaluation.py::TestKeypointOKS` | P1 | — | — |
| PRH-E2E-01 | Full pipeline with keypoints | `none` → **TBD** | `test_e2e_pipeline.py::TestE2EKeypoints` | P0 | — | — |

---

## 10. Test Implementation Plan

### Phase 1 — Schema Validation & Infrastructure (Week 1–2)

| # | Work Item | File(s) | Priority | Depends On |
|---|-----------|---------|----------|------------|
| 1.1 | Create `keypoint_validator.py` with `validate_keypoint_count`, `validate_keypoint_coordinates`, `validate_visibility_flags`, `validate_keypoints_within_bbox` | `tests/common/keypoint_validator.py` | P0 | — |
| 1.2 | Update `PRH_CLASSES` from 5-class to 4-class schema (`paper_roll`, `forklift`, `clamp_2_arm`, `clamp_3_arm`) | `tests/common/fixtures.py` | P0 | — |
| 1.3 | Add `keypoint_categories` fixture mapping category → expected keypoint count | `tests/prh/conftest.py` | P0 | 1.2 |
| 1.4 | Update `PRH_CLASSES` in all existing test files (`test_annotation_export.py`, `test_e2e_pipeline.py`, `test_model_evaluation.py`, `test_training_pipeline.py`) to reference new 4-class list | `tests/prh/*.py` | P0 | 1.2 |
| 1.5 | Add `TestKeypointSchema` — validate `categories[].keypoints` array length per category (4/12/16), keypoint names match spec, skeleton connectivity defined | `tests/prh/test_annotation_export.py` | P0 | 1.1 |
| 1.6 | Add `TestKeypointAnnotations` — validate `annotation.keypoints` array length = 3 × num_kp, coordinates within image bounds, visibility flags ∈ {0,1,2}, `num_keypoints` consistency, keypoints within bbox, no all-zero keypoints | `tests/prh/test_annotation_export.py` | P0 | 1.1 |
| 1.7 | Add `TestClampTypeKeypointConsistency` — verify `clamp_2_arm` never has 16 kp, `clamp_3_arm` never has 12 kp | `tests/prh/test_annotation_export.py` | P0 | 1.1 |

### Phase 2 — Visibility, Instance Segmentation & Forklift (Week 2–3)

| # | Work Item | File(s) | Priority | Depends On |
|---|-----------|---------|----------|------------|
| 2.1 | Add `TestKeypointVisibility` — verify dataset contains occluded (v=1), visible (v=2), and mixed-visibility annotations | `tests/prh/test_annotation_export.py` | P1 | 1.6 |
| 2.2 | Add `TestInstanceSegmentation` — validate segmentation masks exist for all `clamp_2_arm`, `clamp_3_arm`, `paper_roll` annotations; multi-instance unique IDs; masks non-overlapping ≤10% | `tests/prh/test_annotation_export.py` | P1 | 1.2 |
| 2.3 | Add `TestForkliftBbox` — validate forklift annotations exist, have bbox, indicate with/without paper roll | `tests/prh/test_annotation_export.py` | P1 | 1.2 |
| 2.4 | Update `test_prelabeling.py::TestPrelabelingQuality` — verify pre-labels include keypoint placeholders for new categories | `tests/prh/test_prelabeling.py` | P1 | 1.2 |
| 2.5 | Update golden test set with keypoint ground truth for all clamp types and visibility states | Golden test set data | P1 | — |

### Phase 3 — Model Evaluation & Inference (Week 3–4)

| # | Work Item | File(s) | Priority | Depends On |
|---|-----------|---------|----------|------------|
| 3.1 | Implement `calculate_oks` function in `keypoint_validator.py` | `tests/common/keypoint_validator.py` | P0 | 1.1 |
| 3.2 | Add `TestKeypointInference` — validate model outputs correct keypoint count per category (12 for clamp_2_arm, 16 for clamp_3_arm, 4 for paper_roll) | `tests/prh/test_model_evaluation.py` | P0 | 1.3, 3.1 |
| 3.3 | Add `TestKeypointOKS` — validate OKS meets minimum thresholds (0.70/0.65/0.75) against golden set | `tests/prh/test_model_evaluation.py` | P1 | 2.5, 3.1 |
| 3.4 | Add `TestInstanceSegmentationMetrics` — validate mask IoU ≥ 0.75 against golden set | `tests/prh/test_model_evaluation.py` | P1 | 2.5 |
| 3.5 | Update `QUALITY_GATES` dict and `PRH_QUALITY_GATES` in `tests/common/metrics.py` with OKS and mask IoU thresholds | `tests/common/metrics.py` | P1 | — |

### Phase 4 — E2E & Release Audit (Week 4–5)

| # | Work Item | File(s) | Priority | Depends On |
|---|-----------|---------|----------|------------|
| 4.1 | Add `TestE2EKeypoints` — validate E2E export includes keypoints, model predictions meet OKS thresholds on golden set | `tests/prh/test_e2e_pipeline.py` | P0 | 3.2, 3.3 |
| 4.2 | Run release coverage audit — fill Feature Matrix (Section 9) with actual coverage status and evidence | This document | P0 | All above |

---

## 11. Test Environment

### Local Development

| Component | Specification |
|-----------|---------------|
| **OS** | Windows 10/11 |
| **Python** | 3.10+ (match CI version) |
| **Virtual env** | `venv` or `conda` |
| **GPU** | Optional for local; required for model evaluation + latency tests |
| **Disk** | ≥ 10 GB free (golden test set + model weights + training data) |

### CI Environment

| Component | Specification |
|-----------|---------------|
| **Runner** | GitHub Actions / Azure DevOps agent |
| **Python** | 3.10 (pinned) |
| **GPU** | Not required for PR gate (smoke/critical tests); GPU runner for nightly model evaluation |
| **Timeout** | PR gate: 20 min; nightly: 60 min |
| **Artifacts** | JUnit XML reports (`reports/*.xml`) |

### Test Data Paths (CLI Options)

All test data paths are injected via pytest CLI options (see `tests/prh/conftest.py`):

| Option | Purpose | Required For |
|--------|---------|-------------|
| `--prh-video-path` | Sample test video | Frame extraction, E2E |
| `--prh-coco-path` | COCO export JSON | Annotation export, pre-labeling |
| `--prh-golden-dir` | Golden test set (images + annotations.json) | Model evaluation, OKS |
| `--prh-model-path` | YOLO model weights (.pt) | Model evaluation, inference, E2E |
| `--prh-training-data-dir` | YOLO training splits (train/val/test) | Training pipeline |
| `--prh-training-results-dir` | Training output (results.csv) | Training convergence |

Tests gracefully skip when required paths are not provided (via `pytest.skip`).

### Environment Setup

```bash
# 1. Create virtual environment
python -m venv .venv
.venv\Scripts\activate      # Windows

# 2. Install dependencies
pip install pytest ultralytics opencv-python numpy ruff mypy

# 3. Run smoke tests (no data deps)
pytest -m smoke -m prh -v

# 4. Run full suite with data
pytest -m prh \
  --prh-coco-path=path/to/export.json \
  --prh-model-path=path/to/best.pt \
  --prh-golden-dir=path/to/golden/ \
  --prh-video-path=path/to/sample.mp4 \
  --prh-training-data-dir=path/to/yolo_data/ \
  --prh-training-results-dir=path/to/results/
```

---

## 12. Testing Tools

### Core Stack

| Tool | Purpose | Why |
|------|---------|-----|
| **[pytest](https://pytest.org/)** | Test framework | Industry standard for Python; fixtures, markers, parameterization; existing test suite already uses it |
| **[Ultralytics YOLO](https://docs.ultralytics.com/)** | Model inference in tests | Same framework used for training; validates model load/predict/eval |
| **[OpenCV (cv2)](https://opencv.org/)** | Frame validation | Read frames, check resolution, detect corruption, duplicate detection |
| **[NumPy](https://numpy.org/)** | Metric computation | IoU, OKS calculation, array operations |
| **[FFmpeg / FFprobe](https://ffmpeg.org/)** | Video processing | Frame extraction (1 FPS), duration measurement |

### Code Quality

| Tool | Purpose |
|------|---------|
| **[Ruff](https://docs.astral.sh/ruff/)** | Linting + formatting (fast, replaces flake8/isort/black) |
| **[mypy](https://mypy-lang.org/)** | Static type checking |

### Annotation Platform

| Tool | Purpose |
|------|---------|
| **[CVAT](https://www.cvat.ai/)** | Annotation platform (human review of pre-labels). QA validates *exports*, not CVAT itself |
| **SAM2/SAM3** | Pre-labeling model. QA validates output format and quality |

### Data Versioning

| Tool | Purpose |
|------|---------|
| **Git LFS or [DVC](https://dvc.org/)** | Golden test set and model weights versioning |

### Not Used (and Why)

| Tool | Reason for Exclusion |
|------|---------------------|
| Robot Framework | No acceptance/BDD tests needed; pytest sufficient for all PRH test types |
| k6 / Locust | No load/performance testing in scope (see Out of Scope) |
| Playwright | No UI testing needed |
| Great Expectations / Deepchecks | Custom COCO validators already implemented in `tests/common/`; adding a framework adds dependency without benefit |

---

## 13. CI/CD Stages

### PR Gate (Pre-Merge)

```bash
# 1) Static checks
ruff check tests/ tests/common/ tests/prh/
mypy tests/ --ignore-missing-imports

# 2) Fast correctness (smoke + critical, < 8 min)
pytest -m "smoke or critical" -m prh --maxfail=3 -q

# 3) COCO schema validation (if export available)
pytest tests/prh/test_annotation_export.py -m critical -q
```

### Post-Merge (Mainline)

```bash
# Full PRH suite
pytest -m prh --tb=short --junitxml=reports/prh-results.xml
```

### Nightly (Scheduled)

```bash
# Full suite + slow tests + golden set evaluation
pytest -m prh --tb=long --junitxml=reports/prh-nightly.xml

# Model quality gates
pytest tests/prh/test_model_evaluation.py -v --tb=long

# E2E pipeline
pytest tests/prh/test_e2e_pipeline.py -v --tb=long
```

### Release Gate

```bash
# All tests must pass
pytest -m prh --maxfail=0 --tb=long --junitxml=reports/prh-release.xml

# Explicit quality gate check
pytest tests/prh/test_model_evaluation.py -m critical --maxfail=0
```

---

## 14. Flake Management

- **SLO:** Suite flake rate ≤ 1% weekly
- **Quarantine:** Flaky tests get `@pytest.mark.skip(reason="flaky: TICKET-XXX, owner=..., expires=YYYY-MM-DD")`
- **Deflake owner:** Test author or last modifier
- **Expiry:** 14 calendar days max; if not fixed, escalate or delete

---

## 15. Test Data Strategy

### Golden Test Set Requirements (Updated)

The golden test set must cover all new annotation types:

| Category | Min Images | Keypoint States | Instance Count |
|----------|-----------|----------------|----------------|
| paper_roll | 20 | visible (10), occluded (5), mixed (5) | 1–3 per image |
| clamp_2_arm (single) | 15 | all 12 kp visible (8), partial occluded (7) | 1–2 per image |
| clamp_2_arm (double) | 15 | all 12 kp visible (8), partial occluded (7) | 1–2 per image |
| clamp_3_arm (triple) | 10 | all 16 kp visible (5), partial occluded (5) | 1 per image |
| forklift (with roll) | 10 | N/A | 1 per image |
| forklift (without roll) | 10 | N/A | 1 per image |

**Total minimum:** ~80 images with verified ground-truth keypoint annotations.

### Data Versioning

- Golden test set tracked via Git LFS or DVC
- Version tag matches model version: `golden-v2.0.0` for keypoint-enabled models
- Schema change = new golden set version required

---

## 16. Deliverables

### Documents

| Deliverable | Description | Location |
|-------------|-------------|----------|
| **This test strategy** | Risk-based strategy for PRH keypoints, instance seg, clamp types | `docs/prh/test-strategy-prh-keypoints.md` |
| **QA best practice** | Cross-project QA reference document | `requirements/[SAS]QA best practice.md` |

### Test Code

| Deliverable | Description | Location |
|-------------|-------------|----------|
| **Keypoint validator module** | Reusable keypoint validation utilities (count, coordinates, visibility, OKS) | `tests/common/keypoint_validator.py` |
| **Updated annotation export tests** | New test classes for keypoint schema, visibility, instance seg, forklift bbox | `tests/prh/test_annotation_export.py` |
| **Updated model evaluation tests** | Keypoint inference shape, OKS quality gates, mask IoU gates | `tests/prh/test_model_evaluation.py` |
| **Updated E2E tests** | End-to-end keypoint pipeline validation | `tests/prh/test_e2e_pipeline.py` |
| **Updated fixtures & conftest** | New 4-class taxonomy, keypoint category fixture | `tests/common/fixtures.py`, `tests/prh/conftest.py` |

### Test Data

| Deliverable | Description | Location |
|-------------|-------------|----------|
| **Updated golden test set** | ~80 images with keypoint ground truth for all categories and visibility states | Golden test set directory (Git LFS/DVC) |

### Reports (Generated per CI Run)

| Deliverable | Description | Format |
|-------------|-------------|--------|
| **JUnit XML report** | Test results for CI integration | `reports/prh-results.xml` |
| **Release coverage audit** | Feature matrix vs test matrix gap analysis | Section 9 of this document (updated per release) |

---

## 17. Definition of Done

- [ ] All P0 features in Feature Matrix have `direct` test coverage
- [ ] Unit tests cover keypoint schema, counts, visibility, and clamp-type consistency
- [ ] Integration tests validate COCO export with keypoints round-trips correctly
- [ ] Model evaluation includes OKS and mask IoU quality gates
- [ ] Golden test set updated with all new clamp types and visibility states
- [ ] CI PR gate runs in ≤ 15 min (p95)
- [ ] Flake SLO ≤ 1% for new test classes
- [ ] Class taxonomy migration documented (old 5-class → new 4-class)

---

## Appendix A: COCO Keypoint Format Reference

```json
{
  "categories": [
    {
      "id": 1,
      "name": "clamp_2_arm",
      "keypoints": ["kp0", "kp1", "kp2", "kp3", "kp4", "kp5",
                     "kp6", "kp7", "kp8", "kp9", "kp10", "kp11"],
      "skeleton": [[0,1], [2,3], [4,5], [6,7], [8,9], [10,11]]
    }
  ],
  "annotations": [
    {
      "id": 1,
      "image_id": 100,
      "category_id": 1,
      "bbox": [100, 200, 300, 400],
      "segmentation": [[x1,y1, x2,y2, ...]],
      "keypoints": [x0,y0,v0, x1,y1,v1, ..., x11,y11,v11],
      "num_keypoints": 12
    }
  ]
}
```

Where `v` (visibility): `0` = not labeled, `1` = labeled but occluded, `2` = labeled and visible.

## Appendix B: OKS (Object Keypoint Similarity)

$$
OKS = \frac{\sum_i \exp\left(-\frac{d_i^2}{2 s^2 \sigma_i^2}\right) \cdot \delta(v_i > 0)}{\sum_i \delta(v_i > 0)}
$$

Where:
- $d_i$ = Euclidean distance between predicted and ground-truth keypoint $i$
- $s$ = object scale (square root of area)
- $\sigma_i$ = per-keypoint standard deviation (controls tolerance)
- $v_i$ = ground-truth visibility flag

OKS ranges from 0 (no match) to 1 (perfect match). Standard COCO evaluation uses OKS thresholds at 0.50, 0.75, and 0.95.

## Appendix C: ML Quality Gate Metric Definitions

Detailed definitions for every metric in the [ML-Specific Quality Gates](#ml-specific-quality-gates-extended) table.

### C.1 Recall (Sensitivity / True Positive Rate)

$$
\text{Recall} = \frac{TP}{TP + FN}
$$

| Term | Meaning |
|------|---------|
| TP (True Positive) | Model correctly detects an object that exists |
| FN (False Negative) | Model misses an object that exists |

**Why critical for PRH:** A missed paper roll or clamp = undetected unsafe handling. False negatives are the highest safety risk.

**Threshold rationale:**
- **Minimum 0.95:** At most 5% of real objects can be missed. Below this, the system is unreliable for safety-critical deployment.
- **Target 0.98:** Operational excellence — near-zero misses.

**How measured:** Ultralytics `model.val()` → `metrics/recall(B)`. Evaluated on the validation set at the default confidence threshold (0.25) and IoU threshold (0.50).

---

### C.2 Precision (Positive Predictive Value)

$$
\text{Precision} = \frac{TP}{TP + FP}
$$

| Term | Meaning |
|------|---------|
| TP (True Positive) | Model correctly detects an object that exists |
| FP (False Positive) | Model detects an object that does not exist |

**Why it matters:** Excessive false positives cause **alert fatigue** — operators stop trusting the system.

**Threshold rationale:**
- **Minimum 0.85:** At most 15% of detections are false alarms.
- **Target 0.90:** Acceptable operator trust level.

**Trade-off with recall:** Raising confidence threshold increases precision but decreases recall. For safety-critical PRH, recall is prioritized over precision.

**How measured:** Ultralytics `model.val()` → `metrics/precision(B)`.

---

### C.3 F1-Score (Harmonic Mean of Precision and Recall)

$$
F_1 = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}
$$

**Why used:** Provides a single balanced number when both false positives and false negatives matter. Unlike arithmetic mean, the harmonic mean penalizes extreme imbalance between precision and recall.

| Precision | Recall | F1 |
|-----------|--------|----|
| 0.90 | 0.98 | 0.94 |
| 0.85 | 0.95 | 0.90 |
| 0.70 | 0.99 | 0.82 |

**Threshold rationale:**
- **Minimum 0.90:** Both precision and recall must be reasonably high.
- **Target 0.94:** Consistent with recall ≥ 0.98 and precision ≥ 0.90.

**How measured:** Computed from recall and precision values in `tests/prh/test_model_evaluation.py`.

---

### C.4 mAP@0.5 (Mean Average Precision at IoU 0.5)

Measures detection quality across all classes and confidence thresholds.

**Calculation steps:**
1. For each class, rank all detections by confidence score (high → low)
2. At each detection, compute precision and recall at that threshold
3. Plot the Precision-Recall (PR) curve
4. Compute **Average Precision (AP)** = area under the PR curve (interpolated)
5. **mAP@0.5** = mean of AP across all classes

$$
\text{mAP@0.5} = \frac{1}{N} \sum_{c=1}^{N} AP_c \quad \text{where IoU threshold} = 0.5
$$

A detection counts as TP only if its bounding box overlaps ground truth with $IoU \geq 0.5$.

**Why used:** Unlike recall/precision at a single threshold, mAP evaluates model quality across *all* operating points. It is the standard metric for COCO-style object detection benchmarks.

**Threshold rationale:**
- **Minimum 0.75:** Acceptable detection quality for deployment.
- **Target 0.85:** Strong detection across all PRH classes.

**How measured:** Ultralytics `model.val()` → `metrics/mAP50(B)`.

---

### C.5 Latency P95 (95th Percentile Inference Time)

The inference time (ms) below which 95% of all predictions complete.

**Why P95, not mean:**
- Mean hides tail latency spikes
- P95 captures worst-case performance that operators actually experience
- For real-time safety, consistent latency matters more than average speed

**Threshold rationale:**
- **Maximum 150 ms:** Upper bound for real-time detection. Above this, the system cannot keep up with 15 FPS video streams.
- **Target 100 ms:** Comfortable margin for 30 FPS processing.

**How measured:** 50 inference runs on 640×640 synthetic images after 5 warm-up runs. See `TestInferenceLatency` in `test_model_evaluation.py`.

**Factors affecting latency:** Model size, GPU/CPU hardware, batch size, input resolution, TensorRT optimization.

---

### C.6 OKS (Object Keypoint Similarity)

Measures how accurately predicted keypoints match ground-truth positions. See [Appendix B](#appendix-b-oks-object-keypoint-similarity) for the full formula.

**Per-category thresholds and rationale:**

| Category | Keypoints | Minimum OKS | Target OKS | Rationale |
|----------|-----------|-------------|------------|----------|
| `clamp_2_arm` | 12 | 0.70 | 0.80 | High priority; critical for clamp arm positioning accuracy |
| `clamp_3_arm` | 16 | 0.65 | 0.75 | Medium priority; more keypoints = harder to predict accurately; relaxed threshold |
| `paper_roll` | 4 | 0.75 | 0.85 | Fewer keypoints on a simpler geometry; higher accuracy expected |

**Interpretation:**

| OKS Range | Quality |
|-----------|---------|
| 0.90–1.00 | Excellent — keypoints nearly pixel-perfect |
| 0.75–0.90 | Good — minor positional errors, acceptable for downstream use |
| 0.50–0.75 | Fair — noticeable errors, may degrade clamp alignment analysis |
| < 0.50 | Poor — keypoints unreliable, model needs retraining |

**Key parameters:**
- **Sigmas ($\sigma_i$):** Per-keypoint tolerance. Tighter sigmas for anatomically precise points (e.g., arm tips), looser for center points. Must be calibrated from annotation variance in the golden set.
- **Scale ($s$):** Object area normalizes distance, so large and small objects are evaluated fairly.

**How measured:** `calculate_oks()` in `tests/common/keypoint_validator.py`, evaluated against golden test set ground truth.

---

### C.7 Mask IoU (Instance Segmentation Intersection-over-Union)

$$
\text{IoU} = \frac{|M_{pred} \cap M_{gt}|}{|M_{pred} \cup M_{gt}|}
$$

Where $M_{pred}$ is the predicted binary mask and $M_{gt}$ is the ground-truth binary mask.

**Why used:** Bounding boxes are coarse; for clamp and paper roll shapes (non-rectangular, irregular outlines), mask IoU measures how well the model captures the actual object boundary.

**Threshold rationale:**
- **Minimum 0.75:** Predicted mask covers at least 75% of the true object region with at most 25% overshoot.
- **Target 0.85:** Tight boundary alignment suitable for downstream clamp–roll proximity analysis.

**Interpretation:**

| Mask IoU Range | Quality |
|----------------|---------|
| 0.85–1.00 | Excellent — near pixel-perfect segmentation |
| 0.75–0.85 | Good — minor boundary errors |
| 0.50–0.75 | Fair — noticeable boundary leakage |
| < 0.50 | Poor — mask is unreliable |

**How measured:** `calculate_iou()` in `tests/common/metrics.py`. Mean mask IoU is computed across all matched prediction–ground-truth instance pairs in the golden test set.

---

### C.8 Per-Class Recall

Same formula as overall recall (C.1), but computed for each class independently:

$$
\text{Recall}_{class} = \frac{TP_{class}}{TP_{class} + FN_{class}}
$$

**Why needed in addition to overall recall:** Overall recall can mask poor performance on rare classes. If `clamp_3_arm` has only 5% of annotations but 40% recall, overall recall may still look acceptable while the model effectively ignores triple clamps.

**Threshold rationale:**
- **Minimum 0.90 per class:** No individual class may fall below 90% recall, even if overall recall is high.
- **Target 0.95 per class:** Consistent performance across all PRH object types.

**How measured:** Ultralytics per-class validation results. See `test_recall_per_class` in `test_model_evaluation.py`.

---

### C.9 Confusion Matrix Interpretation (PRH Context)

|  | Predicted: Object | Predicted: No Object |
|--|-------------------|---------------------|
| **Actual: Object** | TP — Correct detection | FN — **Missed object (SAFETY RISK)** |
| **Actual: No Object** | FP — False alarm (fatigue risk) | TN — Correct rejection |

**PRH safety principle:** $FN \gg FP$ in severity. A missed clamp or paper roll is far more dangerous than a false alarm. This is why recall thresholds (0.95) are set higher than precision thresholds (0.85).

---

### C.10 Metric Relationships

```text
                    ┌─────────────┐
                    │  Confidence  │
                    │  Threshold   │
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              ▼            │            ▼
        ┌──────────┐       │      ┌───────────┐
        │ Recall ↑ │◄──────┼─────▶│Precision ↓│   (inverse relationship)
        └────┬─────┘       │      └─────┬─────┘
             │             │            │
             └──────┬──────┘            │
                    ▼                   │
              ┌──────────┐              │
              │ F1-Score  │◄────────────┘
              └──────────┘
                    │
                    ▼
              ┌──────────┐
              │ mAP@0.5  │   (summarizes P-R curve across all thresholds)
              └──────────┘

        ┌──────────┐     ┌──────────┐
        │   OKS    │     │ Mask IoU │   (independent of confidence;
        └──────────┘     └──────────┘    evaluate localization quality)
```

**Key insight:** Recall, precision, F1, and mAP all depend on the confidence threshold. OKS and mask IoU are computed on matched detections and measure *localization quality* independent of detection threshold.
