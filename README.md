# Data Labelling QA — PRH Pipeline

**Project:** Industrial Safety Solution (ISS) — Enstructure / Port of Wilmington  
**Use Case:** Paper Roll Handling (PRH) — Forklift Clamp Alignment Detection  
**Partners:** KMS Technology (annotation lab) → SAS (production model training)  
**Environment:** Self-hosted, air-gapped lab server | VPN/SSH access | All services on-prem

---

## Overview

This repository contains the QA test suite that validates the PRH data labelling pipeline. QA owns validation of **outputs and data quality** — it does not test infrastructure, training code, or ML model internals.

**Pipeline (5 layers):**

```
1. Capture       Frigate v0.17 (2 fps extraction)
        ↓
2. Curation      Marimo + FiftyOne v1.13 + Cleanlab v2.9 + DINOv2-ViT-L (dedup)
        ↓
3. Annotation    CVAT v2.59.1 + SAM 3.1  ← QA validates exports here
        ↓
4. Pre-label     YOLO26 + RF-DETR ensemble + SAM 3.1 + MLflow v3.10  ← QA validates metrics here
        ↓
5. Storage       PostgreSQL + Redis + MinIO
```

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

---

## Repository Structure

```
tests/
├── conftest.py                  # Session-scoped fixtures (project_root, test_data_dir)
├── pytest.ini                   # Markers, test paths, default options
├── common/
│   ├── datumaro_validator.py    # Reusable Datumaro schema, polygon, and class validators
│   ├── fixtures.py              # Data loaders (Datumaro JSON, golden set, frame counting)
│   └── metrics.py               # Quality gate definitions and IoU helpers
└── prh/
    ├── conftest.py              # PRH CLI options and path fixtures
    ├── test_annotation_export.py  # Phase 1: Datumaro schema, polygon, class balance, attributes, skeletons
    ├── test_frame_extraction.py   # Stage 1/2: FFmpeg frame extraction validation
    ├── test_prelabeling.py        # Stage 4: SAM pre-label coverage and Datumaro format
    ├── test_training_pipeline.py  # Phase 2: Data split integrity (70/15/15)
    ├── test_model_evaluation.py   # Phase 3: MLflow metric gates (recall, mAP, latency)
    └── test_e2e_pipeline.py       # Smoke: full pipeline stage connectivity
docs/
├── prh/
│   ├── test-strategy-v2.md      # Authoritative QA strategy (v4.0, 2026-04-07)
│   ├── test-strategy.md         # Previous version (reference only)
│   └── qa-training-guide.md     # Tool setup and onboarding guide
requirements/
├── [SAS]QA best practice.md     # Worker Safety Edge AI QA standards
└── KMS_ISS_Annotation_Lab.md    # Lab architecture and pipeline specification
```

---

## PRH Test Scripts — Details

### `test_annotation_export.py` — Annotation Export Validation (Phase 1)

Validates the CVAT annotation export in Datumaro 1.0 JSON format.

| Test Class | What is Tested | Expected Outcome |
|------------|---------------|-----------------|
| `TestDatumSchemaCompliance` | Datumaro JSON schema structure, item fields (`id`, `image`, `size`), and annotation fields (`label_id`, `type`) | All items and annotations conform to Datumaro 1.0 schema; every item has a valid image path and positive dimensions |
| `TestPrhClassCompleteness` | Presence of all 8 PRH label classes; annotation count distribution; class balance (no class < 5%) | All 8 classes exist in the export; distribution is printed for visibility; no class falls below the 5% minimum share |
| `TestPolygonValidity` | Polygon coordinate bounds, vertex count ≥ 3, non-zero area, and valid label_id references | Zero polygon geometry errors; all polygons have positive area; every `label_id` maps to a defined category |
| `TestSkeletonValidity` | Keypoint counts per skeleton label (`roll-keypoints`: 4, `clamp-2-arm`: 12, `clamp-3-arm`: 16); visibility flags (0/1/2) | Each skeleton has exactly the expected number of keypoints; all visibility values are 0, 1, or 2 |
| `TestAttributeCompleteness` | Required CVAT attributes on forklift bboxes (`clamp-type`, `occlusion-level`, etc.); `clamp-type` ↔ skeleton class consistency | Every forklift bbox carries all required attributes; `clamp-type` value matches the skeleton annotation in the same frame |

### `test_frame_extraction.py` — Frame Extraction Validation (Stage 1–2)

Validates FFmpeg video frame extraction quality.

| Test Class | What is Tested | Expected Outcome |
|------------|---------------|-----------------|
| `TestFrameExtraction` | Frame count vs. video duration (1 fps), frame decodability (OpenCV), resolution consistency across frames, minimum resolution (640×480) | Frame count matches duration ±1; zero corrupt frames; all frames share the same resolution ≥ 640×480 |
| `TestFrameExtractionRate` | Near-duplicate detection via pixel-level difference (< 1% threshold) | Near-duplicate frames ≤ 10% of total; flags idle-camera periods that waste annotation effort |

### `test_prelabeling.py` — Pre-labeling Validation (Stage 4)

Validates SAM2/SAM3 AI-generated pre-labels before human review in CVAT.

| Test Class | What is Tested | Expected Outcome |
|------------|---------------|-----------------|
| `TestPrelabelingOutput` | Datumaro file existence, valid JSON structure, annotation count > 0, item coverage ≥ 50% | Pre-label file is valid JSON with at least one annotation; ≥ 50% of items have pre-labels |
| `TestPrelabelingQuality` | PRH class presence in pre-labels, polygon coordinate validity, zero-area mask detection, oversized mask detection (> 80% of image) | At least one PRH class present; all polygons valid; zero degenerate masks; oversized masks ≤ 5% |

### `test_training_pipeline.py` — Training Data Split Validation (Phase 2)

Validates YOLO training data integrity before model training.

| Test Class | What is Tested | Expected Outcome |
|------------|---------------|-----------------|
| `TestDataSplitIntegrity` | Existence of train/val/test directories, split ratio 70/15/15 (±5%), no data leakage between splits | All three split directories exist; ratios within tolerance; zero images shared across splits |
| `TestClassCoverageAcrossSplits` | All 5 PRH training classes present in each split | Every split contains annotations for all 5 classes — no missing class in any split |
| `TestTrainingConvergence` | Existence of training results directory and `results.csv` | Training produced output metrics for post-training analysis |

### `test_model_evaluation.py` — Model Quality Gate Validation (Phase 3)

Validates the trained YOLO26-seg model against safety-critical thresholds.

| Test Class | What is Tested | Expected Outcome |
|------------|---------------|-----------------|
| `TestModelMetricsAgainstGates` | Recall ≥ 0.95, Precision ≥ 0.85, F1 ≥ 0.90, mAP@0.5 ≥ 0.75, per-class recall | All metrics meet minimum thresholds; per-class recall printed and verified individually |
| `TestInferenceLatency` | P95 inference latency over 50 runs on 640×640 input | P95 latency ≤ 150 ms — required for real-time safety detection |

### `test_e2e_pipeline.py` — End-to-End Pipeline Smoke Test

Validates connectivity across all 5 pipeline stages.

| Test Class | What is Tested | Expected Outcome |
|------------|---------------|-----------------|
| `TestE2EPipelineStages` | Video accessibility, FFmpeg frame extraction, Datumaro export loadability, model loading, inference output on sample frame | Each stage produces valid output; model detects objects and optionally produces segmentation masks |
| `TestE2EGoldenTestSet` | Golden test set (≥ 10 expert-labeled frames) existence, annotation presence, model inference on golden set | Golden set has images + annotations; model produces detections on ≥ 70% of golden images |

---

## Quick Start

### Prerequisites

- Python 3.11+
- VPN/SSH access to the lab server
- Lab server services running: CVAT (`localhost:8080`), FiftyOne (`localhost:5151`), MLflow (`<server>:5000`)

### Install dependencies

```bash
pip install pytest pytest-cov pytest-xdist pytest-timeout pytest-mock
pip install jsonschema
# Optional — for dataset QA tests:
pip install fiftyone>=1.13 cleanlab>=2.9 mlflow>=3.10
```

### Run the test suite

```powershell
# Activate virtual environment
.venv\Scripts\Activate.ps1

# Smoke tests only (no external files needed)
pytest .\tests\prh\ -m smoke -v

# Run annotation export tests with Datumaro JSON
pytest .\tests\prh\test_annotation_export.py --prh-datumaro-path=datumaro_json_format.json -v

# Run pre-labeling tests
pytest .\tests\prh\test_prelabeling.py --prh-datumaro-path=datumaro_json_format.json -v

# Run frame extraction tests
pytest .\tests\prh\test_frame_extraction.py --prh-video-path=path\to\sample.mp4 -v

# Run training pipeline tests
pytest .\tests\prh\test_training_pipeline.py --prh-training-data-dir=path\to\yolo_data\ -v

# Run model evaluation tests
pytest .\tests\prh\test_model_evaluation.py --prh-model-path=path\to\weights.pt -v

# Run e2e pipeline tests
pytest .\tests\prh\test_e2e_pipeline.py --prh-datumaro-path=datumaro_json_format.json --prh-video-path=path\to\sample.mp4 --prh-model-path=path\to\weights.pt -v

# Full PRH suite with all options
pytest .\tests\prh\ -v `
  --prh-datumaro-path=datumaro_json_format.json `
  --prh-video-path=path\to\sample.mp4 `
  --prh-training-data-dir=path\to\yolo_data\ `
  --prh-training-results-dir=path\to\results\ `
  --prh-model-path=path\to\weights.pt `
  --prh-golden-dir=path\to\golden_set\

# Critical gates only (CI/CD)
pytest .\tests\prh\ -m critical -v

# With coverage
pytest .\tests\prh\ --cov=tests --cov-report=term-missing
```

### Pytest markers

| Marker | When to use |
|--------|-------------|
| `smoke` | Quick sanity checks — no heavy dependencies |
| `critical` | Must-pass quality gates — blocks batch approval or model promotion |
| `slow` | Long-running tests (model eval, full video processing) |
| `prh` | All PRH pipeline tests |

---

## QA Scope

### In scope

| Area | Pipeline Layer | What QA validates |
|------|---------------|-------------------|
| **Annotation Quality** | Layer 3 output (Datumaro 1.0 export) | Schema, polygon geometry, category IDs, class completeness, attribute completeness, `frame_metadata`, `clamp_quality` scores, null-free `attributes` |
| **Dataset QA** | Layer 2/3 (Curation + Annotation) | Class distribution, near-duplicate rate, label error rate (Cleanlab), annotator agreement |
| **Model Output** | Layer 4 output (MLflow metrics) | Recall, precision, F1, mAP vs. quality gates; overfitting; regression vs. previous best run |

### Out of scope

Frigate infrastructure, Marimo curation notebooks, DINOv2 dedup code, pre-labeling model scripts, training execution, `clamp_quality` score computation code, MLflow/MinIO administration. QA catches bugs in those systems through their output quality — not by testing the systems directly.

---

## 6-Gate Annotation Quality System

All six gates must pass before a batch is approved for the training pool.

| Gate | Metric | Threshold | Blocking |
|------|--------|-----------|---------|
| **Gate 1** Data Volume | Annotations per class | ≥ 200 per class | Yes |
| **Gate 2** Class Balance | Max single-class share | ≤ 75% of total | Yes |
| **Gate 3** Label Accuracy | Cleanlab issue score ≥ 0.5 | < 3% of annotations | Yes |
| **Gate 4** Attribute Completeness | Per clamp state machine | 100% — no missing required, no prohibited present | Yes |
| **Gate 5** Annotator Agreement | IoU on ≥ 50 double-annotated frames | Detection ≥ 0.75 / Segmentation ≥ 0.85 / Attributes ≥ 90% | Yes |
| **Gate 6** Privacy | Identifiable faces in export | Zero | Yes |

---

## Model Quality Gates

Evaluated against MLflow metrics after every training run.

| Metric | Minimum | Target | Action if below minimum |
|--------|---------|--------|------------------------|
| Recall (all classes) | 0.95 | 0.98 | BLOCK promotion — P0 issue |
| Precision (all classes) | 0.85 | 0.90 | BLOCK promotion — P1 issue |
| F1 Score | 0.90 | 0.94 | BLOCK promotion |
| mAP@0.5 | 0.75 | 0.85 | BLOCK promotion — P1 issue |
| mAP@0.5:0.95 | 0.60 | 0.70 | WARN only |
| Inference latency P95 | < 150 ms | < 100 ms | BLOCK deployment |

Safety-critical attribute threshold: `alignment` accuracy ≥ **0.97** — an incorrect alignment classification during `pick_up` means an unsafe clamp operation goes undetected.

---

## Testing Phases

| Phase | Trigger | Key Activities | Gate |
|-------|---------|---------------|------|
| **1 — Batch Validation** | CVAT export complete | 6-gate annotation checks + metadata + polygon validation | All 6 gates pass |
| **2 — Pre-Training Dataset** | All batches merged | Split integrity (70/15/15), no leakage, golden set exclusion | Dataset composition met |
| **3 — Model Validation** | Training run complete | MLflow metric gates, overfitting check, regression vs. baseline | All metrics ≥ minimum |
| **4 — Acceptance** | Phase 3 passed | Golden test set (50–100 frames) + domain expert sign-off | Gates + sign-off |
| **5 — Regression** | New batch added / retrained | Full pytest suite vs. historical baseline | No metric drop > 2% |
| **6 — Round Validation** | KMS prepares SAS delivery | All 6 gates + correction rates + quality certificate JSON | Delivery package complete |

---

## Tools

| Tool | Version | Access | QA Permission |
|------|---------|--------|---------------|
| CVAT | 2.59.1 | `http://localhost:8080` via SSH tunnel | Reviewer (export) |
| FiftyOne | 1.13 | `http://localhost:5151` via SSH tunnel | Full |
| Cleanlab | 2.9 | Lab server via FiftyOne integration | Full |
| MLflow | 3.10 | `http://<server>:5000` via VPN | **Read-only** |
| Marimo | 0.20 | `http://<server>:<port>` via VPN | Read-only analysis |
| MinIO | — | `http://localhost:9000` via SSH tunnel | Read only |
| pytest | ≥ 8.0 | Lab server terminal | Full |

See [docs/prh/qa-training-guide.md](docs/prh/qa-training-guide.md) for setup instructions.

---

## Key Documents

| Document | Purpose |
|----------|---------|
| [docs/prh/test-strategy-v2.md](docs/prh/test-strategy-v2.md) | Authoritative QA strategy v4.0 — scope, gates, phases, workflow |
| [docs/prh/qa-training-guide.md](docs/prh/qa-training-guide.md) | Tool installation and onboarding |
| [requirements/KMS_ISS_Annotation_Lab.md](requirements/KMS_ISS_Annotation_Lab.md) | Lab architecture and pipeline specification |
| [requirements/[SAS]QA best practice.md](<requirements/[SAS]QA best practice.md>) | Worker Safety Edge AI QA standards |
