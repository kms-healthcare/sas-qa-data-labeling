# PRH QA Guideline: Tools, Environment Setup & Sample Scripts

**Product area:** Paper Roll Handling (PRH) — Annotation & Model Pipeline  
**Date:** 2026-04-14  
**Author:** QA  
**Status:** Draft  
**References:**
- [PRH Test Strategy](test-strategy-prh-keypoints.md)
- [SAS QA Best Practice](../../requirements/[SAS]QA%20best%20practice.md)
- Existing test suite: `tests/prh/`

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Testing Tools Overview](#2-testing-tools-overview)
3. [Environment Setup](#3-environment-setup)
4. [Pytest Configuration & Usage](#4-pytest-configuration--usage)
5. [Running Tests — Commands & Scenarios](#5-running-tests--commands--scenarios)
6. [Sample Reusable Scripts](#6-sample-reusable-scripts)
7. [Code Quality Tools (Ruff & mypy)](#7-code-quality-tools-ruff--mypy)
8. [CVAT Export Validation Workflow](#8-cvat-export-validation-workflow)
9. [Model Evaluation Workflow](#9-model-evaluation-workflow)
10. [Troubleshooting](#10-troubleshooting)
11. [Appendix A — Quality Gate Metric Definitions](#appendix-a--quality-gate-metric-definitions)

---

## 1. Purpose

This document is for **QA engineers working on the PRH pipeline**. It answers:

- **What tools** are used for testing and why
- **How to install** each tool and verify it works
- **How to run tests** — with ready-to-use commands for every scenario
- **Sample scripts** that can be reused or adapted during test execution
- **How to set up** the local QA environment from scratch

This is an internal, hands-on companion to the [PRH Test Strategy](test-strategy-prh-keypoints.md).

---

## 2. Testing Tools Overview

### Core Testing Stack

| Tool | Version | Purpose | Install |
|------|---------|---------|---------|
| **[pytest](https://docs.pytest.org/)** | ≥ 7.0 | Test framework — all unit, integration, and E2E tests | `pip install pytest` |
| **[Ultralytics YOLO](https://docs.ultralytics.com/)** | ≥ 8.0 | Model loading, inference, and evaluation inside tests | `pip install ultralytics` |
| **[OpenCV (cv2)](https://docs.opencv.org/)** | ≥ 4.5 | Frame reading, resolution checks, corruption detection, duplicate detection | `pip install opencv-python` |
| **[NumPy](https://numpy.org/)** | ≥ 1.24 | Array ops, IoU/OKS computation | `pip install numpy` |
| **[FFmpeg / FFprobe](https://ffmpeg.org/)** | ≥ 5.0 | Video frame extraction at 1 FPS, video duration measurement | System install (see below) |

### Code Quality Tools

| Tool | Purpose | Install |
|------|---------|---------|
| **[Ruff](https://docs.astral.sh/ruff/)** | Fast Python linter + formatter (replaces flake8, isort, black) | `pip install ruff` |
| **[mypy](https://mypy-lang.org/)** | Static type checking | `pip install mypy` |

### Not Used (and Why)

| Tool | Reason |
|------|--------|
| Robot Framework | No acceptance/BDD tests needed; pytest covers all PRH test types |
| k6 / Locust | No load/performance testing in scope (edge hardware testing deferred) |
| Playwright | No UI testing needed (CVAT UI is out of scope) |
| Great Expectations / Deepchecks | Custom Datumaro 1.0 validators already implemented in `tests/common/`; avoids unnecessary dependency |

---

## 3. Environment Setup

### 3.1 Prerequisites

| Requirement | Minimum | How to Verify |
|-------------|---------|---------------|
| **Windows** | 10 or 11 | — |
| **Python** | 3.10+ | `python --version` |
| **Git** | 2.30+ | `git --version` |
| **FFmpeg** | 5.0+ | `ffmpeg -version` |
| **GPU (optional)** | CUDA-capable | Required only for model evaluation and latency tests |
| **Disk** | ≥ 10 GB free | Golden test set + model weights + training data |

### 3.2 Install FFmpeg (Windows)

FFmpeg is a system-level dependency (not a Python package).

**Option A — winget (recommended):**

```powershell
winget install --id Gyan.FFmpeg -e
```

**Option B — Chocolatey:**

```powershell
choco install ffmpeg
```

**Option C — Manual:**

1. Download from <https://www.gyan.dev/ffmpeg/builds/> (full build)
2. Extract to `C:\ffmpeg\`
3. Add `C:\ffmpeg\bin` to your system `PATH`

**Verify:**

```powershell
ffmpeg -version
ffprobe -version
```

### 3.3 Create Python Virtual Environment

```powershell
# Navigate to repository root
cd C:\Project\SAS\IDE\data_labelling

# Create virtual environment
python -m venv .venv

# Activate
.venv\Scripts\activate

# Verify
python --version
pip --version
```

### 3.4 Install Python Dependencies

```powershell
# Core testing dependencies
pip install pytest ultralytics opencv-python numpy

# Code quality
pip install ruff mypy

# Verify installations
pytest --version
ruff --version
mypy --version
python -c "import cv2; print('OpenCV', cv2.__version__)"
python -c "import numpy; print('NumPy', numpy.__version__)"
python -c "from ultralytics import YOLO; print('Ultralytics OK')"
```

### 3.5 Verify Environment — Quick Smoke Test

```powershell
# From repository root with venv activated
pytest -m smoke -m prh -v --co
```

This runs test **collection only** (`--co`) — it lists all smoke+prh tests without executing them. If it prints the test list with no import errors, the environment is correctly configured.

---

## 4. Pytest Configuration & Usage

### 4.1 Configuration File

The project uses `tests/pytest.ini`:

```ini
[pytest]
markers =
    smoke: Quick sanity checks
    critical: Must-pass quality gates
    slow: Long-running tests (model training, full video processing)
    prh: Paper Roll Handling pipeline tests
testpaths = tests
addopts = -v --tb=short
```

### 4.2 Test Markers Explained

| Marker | When to Use | Typical Duration | CI Trigger |
|--------|-------------|------------------|------------|
| `smoke` | Quick sanity — run first on any change | < 30 sec | Every PR |
| `critical` | Must-pass quality gates — blocks merge/deploy | < 5 min | Every PR |
| `slow` | Long-running (training convergence, full video processing) | 5–60 min | Nightly only |
| `prh` | All PRH pipeline tests (superset) | < 30 min | Merge to main |

### 4.3 CLI Options for Test Data Paths

Tests require external data (video, COCO export, model weights, etc.). Paths are injected via CLI options — tests gracefully skip when data is not provided.

| Option | Purpose | Required By |
|--------|---------|------------|
| `--prh-video-path` | Sample test video file | Frame extraction, E2E |
| `--prh-datumaro-path` | Datumaro 1.0 export JSON from CVAT | Annotation export, pre-labeling |
| `--prh-golden-dir` | Golden test set directory (images + annotations.json) | Model evaluation, OKS |
| `--prh-model-path` | YOLO model weights (.pt) | Model evaluation, inference, E2E |
| `--prh-training-data-dir` | YOLO training splits (train/val/test) | Training pipeline |
| `--prh-training-results-dir` | Training output directory (results.csv) | Training convergence |

### 4.4 Test File Layout

```
tests/
├── conftest.py                     # Global session-scoped fixtures (project_root, test_data_dir)
├── pytest.ini                      # Markers, test paths, default options
├── common/
│   ├── __init__.py
│   ├── datumaro_validator.py       # Datumaro 1.0 schema/polygon/class validation utilities
│   ├── fixtures.py                 # Data loading: load_coco_annotations, load_golden_test_set, PRH_CLASSES
│   ├── metrics.py                  # Quality gate evaluation: PRH_QUALITY_GATES, calculate_iou, check_quality_gate
└── prh/
    ├── __init__.py
    ├── conftest.py                 # PRH CLI options + fixtures (datumaro_export_path, model_weights_path, etc.)
    ├── test_annotation_export.py   # Datumaro 1.0 schema, class completeness, polygon validity, annotation coverage
    ├── test_e2e_pipeline.py        # Full pipeline: video → frames → Datumaro 1.0 → model → inference
    ├── test_frame_extraction.py    # FFmpeg output: frame count, resolution, corruption, duplicates
    ├── test_model_evaluation.py    # Quality gates: recall, precision, F1, mAP, latency P95
    ├── test_prelabeling.py         # SAM2/SAM3 pre-label: format, coverage, polygon quality
    └── test_training_pipeline.py   # Split ratios, data leakage, class coverage, convergence
```

---

## 5. Running Tests — Commands & Scenarios

### 5.1 Quick Reference Commands

```powershell
# Activate virtual environment first
.venv\Scripts\activate
```

#### Smoke Tests (no data dependencies)

```powershell
# List available smoke tests
pytest -m "smoke and prh" -v --co

# Run smoke tests
pytest -m "smoke and prh" -v
```

#### Critical Quality Gates (with data)

```powershell
# Annotation export validation
pytest tests/prh/test_annotation_export.py -m critical -v ^
    --prh-datumaro-path=path\to\datumaro_export.json

# Model quality gates
pytest tests/prh/test_model_evaluation.py -m critical -v ^
    --prh-model-path=path\to\best.pt

# Training pipeline
pytest tests/prh/test_training_pipeline.py -m critical -v ^
    --prh-training-data-dir=path\to\training_data
```

#### Full PRH Suite (all data)

```powershell
pytest -m prh -v ^
    --prh-datumaro-path=path\to\datumaro_export.json ^
    --prh-model-path=path\to\best.pt ^
    --prh-video-path=path\to\sample.mp4 ^
    --prh-golden-dir=path\to\golden_set ^
    --prh-training-data-dir=path\to\training_data ^
    --prh-training-results-dir=path\to\results
```

#### Generate JUnit XML (for CI integration)

```powershell
pytest -m prh -v ^
    --junitxml=reports/prh-results.xml ^
    --prh-datumaro-path=path\to\datumaro_export.json
```

### 5.2 Scenario-Based Commands

| Scenario | Command |
|----------|---------|
| **New video batch arrived** | `pytest tests/prh/test_frame_extraction.py -m smoke -v --prh-video-path=<path>` |
| **Pre-labeling completed** | `pytest tests/prh/test_prelabeling.py -v --prh-datumaro-path=<path>` |
| **Datumaro 1.0 export from CVAT** | `pytest tests/prh/test_annotation_export.py -m critical -v --prh-datumaro-path=<path>` |
| **Training finished** | `pytest tests/prh/test_training_pipeline.py -m critical -v --prh-training-data-dir=<path> --prh-training-results-dir=<path>` |
| **Model ready for evaluation** | `pytest tests/prh/test_model_evaluation.py -m critical -v --prh-model-path=<path>` |
| **Pre-release full validation** | `pytest -m prh --maxfail=0 --tb=long -v` (with all `--prh-*` options) |
| **Only failed tests from last run** | `pytest --lf -v` (reruns last failures) |
| **Stop on first failure** | `pytest -m prh -x -v --prh-datumaro-path=<path>` |

### 5.3 CI/CD Pipeline Commands

**PR Gate (pre-merge, ≤ 15 min):**

```powershell
ruff check tests/ tests/common/ tests/prh/
mypy tests/ --ignore-missing-imports
pytest -m "smoke or critical" -m prh --maxfail=3 -q
```

**Post-Merge (mainline):**

```powershell
pytest -m prh --tb=short --junitxml=reports/prh-results.xml
```

**Nightly (scheduled):**

```powershell
pytest -m prh --tb=long --junitxml=reports/prh-nightly.xml -v
```

**Release Gate:**

```powershell
pytest -m prh --maxfail=0 --tb=long --junitxml=reports/prh-release.xml -v
```

---

## 6. Sample Reusable Scripts

### 6.1 Validate a Datumaro 1.0 Export (standalone)

Use this script after every CVAT export to quickly validate the Datumaro 1.0 JSON before feeding it to training.

```python
#!/usr/bin/env python
"""Validate a Datumaro 1.0 export JSON file — run from repository root.

Usage:
    python scripts/validate_datumaro_export.py path/to/datumaro_export.json
"""

import json
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tests.common.datumaro_validator import (
    check_class_balance,
    get_class_distribution,
    validate_categories,
    validate_datumaro_schema,
    validate_polygon,
)
from tests.common.fixtures import PRH_CLASSES


def validate_export(datumaro_path: str) -> int:
    """Validate Datumaro 1.0 export and print results. Returns 0 on success, 1 on failure."""
    with open(datumaro_path, encoding="utf-8") as f:
        data = json.load(f)

    all_errors = []

    # 1. Schema validation
    errors = validate_datumaro_schema(data)
    if errors:
        all_errors.extend(errors)
        print("[FAIL] Schema validation:")
        for e in errors:
            print(f"  - {e}")
    else:
        print("[PASS] Schema validation")

    # 2. Category validation
    errors = validate_categories(data, PRH_CLASSES)
    if errors:
        all_errors.extend(errors)
        print("[FAIL] Category validation:")
        for e in errors:
            print(f"  - {e}")
    else:
        print("[PASS] All PRH classes present")

    # 3. Class distribution and balance
    distribution = get_class_distribution(data)
    total = sum(distribution.values())
    print(f"\n--- Class Distribution ({total} total annotations) ---")
    for cls, count in sorted(distribution.items()):
        pct = (count / total * 100) if total > 0 else 0
        print(f"  {cls}: {count} ({pct:.1f}%)")

    errors = check_class_balance(distribution, min_ratio=0.05)
    if errors:
        all_errors.extend(errors)
        print("[WARN] Class balance issues:")
        for e in errors:
            print(f"  - {e}")
    else:
        print("[PASS] Class balance (all ≥ 5%)")

    # 4. Polygon validation (sample first 100 annotations)
    image_dims = {
        img["id"]: (img["width"], img["height"])
        for img in data.get("images", [])
    }
    polygon_errors = []
    for ann in data.get("annotations", [])[:100]:
        img_w, img_h = image_dims.get(ann["image_id"], (0, 0))
        if img_w == 0:
            continue
        for polygon in ann.get("segmentation", []):
            if isinstance(polygon, list):
                errs = validate_polygon(polygon, img_w, img_h)
                polygon_errors.extend(errs)

    if polygon_errors:
        all_errors.extend(polygon_errors[:10])
        print(f"[WARN] {len(polygon_errors)} polygon issues (showing first 10):")
        for e in polygon_errors[:10]:
            print(f"  - {e}")
    else:
        print("[PASS] Polygon geometry (sampled 100 annotations)")

    # 5. Annotation coverage
    total_images = len(data.get("images", []))
    annotated_ids = {a["image_id"] for a in data.get("annotations", [])}
    coverage = len(annotated_ids) / total_images if total_images > 0 else 0
    print(f"\n--- Coverage ---")
    print(f"  Annotated: {len(annotated_ids)}/{total_images} ({coverage:.1%})")
    if coverage < 0.80:
        all_errors.append(f"Annotation coverage {coverage:.1%} below 80%")
        print(f"[WARN] Coverage below 80% threshold")
    else:
        print(f"[PASS] Coverage ≥ 80%")

    # Summary
    print(f"\n{'=' * 40}")
    if all_errors:
        print(f"RESULT: {len(all_errors)} issue(s) found")
        return 1
    else:
        print("RESULT: All checks passed")
        return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <datumaro_export.json>")
        sys.exit(2)
    sys.exit(validate_export(sys.argv[1]))
```

### 6.2 Quick Model Inference Test (standalone)

Use this to manually verify model inference on a single image or directory before running the full test suite.

```python
#!/usr/bin/env python
"""Quick model inference check on a directory of images.

Usage:
    python scripts/quick_inference.py path/to/model.pt path/to/images/
"""

import sys
import time
from pathlib import Path


def run_inference(model_path: str, images_dir: str) -> None:
    try:
        from ultralytics import YOLO
    except ImportError:
        print("ERROR: pip install ultralytics")
        sys.exit(1)

    model = YOLO(model_path)
    images = sorted(Path(images_dir).glob("*.jpg")) + sorted(Path(images_dir).glob("*.png"))

    if not images:
        print(f"No images found in {images_dir}")
        sys.exit(1)

    print(f"Model: {model_path}")
    print(f"Images: {len(images)}")
    print(f"Classes: {model.names}")
    print("-" * 50)

    total_detections = 0
    latencies = []

    for img_path in images:
        start = time.perf_counter()
        results = model.predict(str(img_path), verbose=False)
        elapsed_ms = (time.perf_counter() - start) * 1000
        latencies.append(elapsed_ms)

        n_det = len(results[0].boxes) if results[0].boxes is not None else 0
        has_masks = results[0].masks is not None
        total_detections += n_det

        print(f"  {img_path.name}: {n_det} detections, masks={'yes' if has_masks else 'no'}, {elapsed_ms:.0f}ms")

    latencies.sort()
    p95 = latencies[int(len(latencies) * 0.95)] if latencies else 0
    mean_lat = sum(latencies) / len(latencies) if latencies else 0

    print("-" * 50)
    print(f"Total detections: {total_detections}")
    print(f"Detection rate: {sum(1 for l in latencies if l > 0) / len(images):.0%} of images")
    print(f"Latency — Mean: {mean_lat:.0f}ms, P95: {p95:.0f}ms")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <model.pt> <images_dir>")
        sys.exit(2)
    run_inference(sys.argv[1], sys.argv[2])
```

### 6.3 Check Training Data Split Integrity (standalone)

Use this before training to verify the data split is correct.

```python
#!/usr/bin/env python
"""Check YOLO training data split integrity.

Usage:
    python scripts/check_splits.py path/to/training_data/
"""

import sys
from pathlib import Path


def check_splits(data_dir: str) -> int:
    base = Path(data_dir)
    errors = []

    # Collect image stems per split
    splits = {}
    for split in ["train", "val", "test"]:
        img_dir = base / split / "images"
        if not img_dir.exists():
            errors.append(f"Missing: {img_dir}")
            splits[split] = set()
            continue
        stems = {p.stem for p in img_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}}
        splits[split] = stems

    total = sum(len(s) for s in splits.values())
    if total == 0:
        print("ERROR: No images found in any split")
        return 1

    # Print ratios
    print(f"--- Split Ratios (total: {total}) ---")
    for name, stems in splits.items():
        ratio = len(stems) / total
        print(f"  {name}: {len(stems)} images ({ratio:.1%})")

    # Check leakage
    train_val = splits["train"] & splits["val"]
    train_test = splits["train"] & splits["test"]
    val_test = splits["val"] & splits["test"]

    if train_val:
        errors.append(f"Leakage train∩val: {len(train_val)} images")
    if train_test:
        errors.append(f"Leakage train∩test: {len(train_test)} images")
    if val_test:
        errors.append(f"Leakage val∩test: {len(val_test)} images")

    # Check label files exist for each image
    for split in ["train", "val", "test"]:
        labels_dir = base / split / "labels"
        if not labels_dir.exists():
            errors.append(f"Missing labels dir: {labels_dir}")
            continue
        for stem in splits[split]:
            if not (labels_dir / f"{stem}.txt").exists():
                errors.append(f"Missing label: {split}/labels/{stem}.txt")
                if len(errors) > 20:
                    errors.append("... (truncated)")
                    break

    # Check class coverage per split
    for split in ["train", "val", "test"]:
        labels_dir = base / split / "labels"
        if not labels_dir.exists():
            continue
        class_ids = set()
        for label_file in labels_dir.glob("*.txt"):
            with open(label_file) as f:
                for line in f:
                    parts = line.strip().split()
                    if parts:
                        class_ids.add(int(parts[0]))
        print(f"  {split} class IDs: {sorted(class_ids)}")

    if errors:
        print(f"\n[FAIL] {len(errors)} issue(s):")
        for e in errors[:20]:
            print(f"  - {e}")
        return 1
    else:
        print("\n[PASS] All split checks passed")
        return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: python {sys.argv[0]} <training_data_dir>")
        sys.exit(2)
    sys.exit(check_splits(sys.argv[1]))
```

### 6.4 Frame Extraction with FFmpeg

Standard command to extract frames at 1 FPS from a PRH video.

```powershell
# Create output directory
mkdir frames_output

# Extract at 1 FPS, JPEG quality 2 (high)
ffmpeg -i path\to\video.mp4 -vf "fps=1" -q:v 2 frames_output\frame_%04d.jpg

# Check result
echo "Frames extracted:"
(Get-ChildItem frames_output\*.jpg).Count
```

To get video duration (useful for verifying frame count):

```powershell
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 path\to\video.mp4
```

Expected: frame count ≈ duration in seconds (±1 frame tolerance).

---

## 7. Code Quality Tools (Ruff & mypy)

### 7.1 Ruff — Linting & Formatting

Ruff replaces flake8, isort, and black with a single fast tool.

```powershell
# Lint check (reports issues)
ruff check tests/ tests/common/ tests/prh/

# Lint + auto-fix (safe fixes only)
ruff check tests/ --fix

# Format check (reports formatting issues)
ruff format tests/ --check

# Auto-format
ruff format tests/
```

### 7.2 mypy — Static Type Checking

```powershell
# Type check entire test suite
mypy tests/ --ignore-missing-imports

# Type check a specific file
mypy tests/prh/test_annotation_export.py --ignore-missing-imports
```

### 7.3 Pre-Commit Quality Check (run before every PR)

```powershell
# Full quality check sequence
ruff check tests/ tests/common/ tests/prh/
mypy tests/ --ignore-missing-imports
pytest -m "smoke or critical" -m prh --maxfail=3 -q
```

---


## 8. CVAT Export Validation Workflow

This is the most common QA workflow — run it every time annotations are exported from CVAT.

### Step-by-Step

```
1. Annotator completes task in CVAT
2. Export as Datumaro 1.0 JSON from CVAT
3. QA validates export ← YOU ARE HERE
4. If PASS → proceed to training split
5. If FAIL → file defect, return to annotator
```

### Commands

```powershell
# Quick standalone validation (no pytest needed)
python scripts/validate_datumaro_export.py path\to\datumaro_export.json

# Full pytest validation (critical tests)
pytest tests/prh/test_annotation_export.py -m critical -v ^
    --prh-datumaro-path=path\to\datumaro_export.json

# Detailed validation (all annotation tests including coverage and balance)
pytest tests/prh/test_annotation_export.py -v ^
    --prh-datumaro-path=path\to\datumaro_export.json
```

### What Gets Checked

| Check | Test Class | Blocking? |
|-------|-----------|-----------|
| Datumaro 1.0 schema structure (items, annotations, categories) | `TestDatumaroSchemaCompliance` | Yes |
| All PRH classes present in categories | `TestPrhClassCompleteness` | Yes |
| Class balance (each ≥ 5%) | `TestPrhClassCompleteness` | Yes |
| Polygon geometry (even coords, ≥ 3 vertices, within bounds) | `TestPolygonValidity` | Yes |
| Annotation→image references valid | `TestPolygonValidity` | Yes |
| Annotation→category references valid | `TestPolygonValidity` | Yes |
| Annotation coverage ≥ 80% | `TestAnnotationCompleteness` | Advisory |
| No duplicate annotation IDs | `TestAnnotationCompleteness` | Advisory |

---

## 9. Model Evaluation Workflow

Run this after training completes, before deploying the model.

### Step-by-Step

```
1. Training finishes → model weights file (.pt)
2. QA validates training pipeline integrity
3. QA runs model quality gates ← YOU ARE HERE
4. If PASS → proceed to deployment / golden set evaluation
5. If FAIL → blocks release, file defect
```

### Commands

```powershell
# Training pipeline validation (split integrity, convergence)
pytest tests/prh/test_training_pipeline.py -m critical -v ^
    --prh-training-data-dir=path\to\training_data ^
    --prh-training-results-dir=path\to\results

# Model quality gates (recall, precision, mAP, latency)
pytest tests/prh/test_model_evaluation.py -m critical -v ^
    --prh-model-path=path\to\best.pt

# Golden test set evaluation
pytest tests/prh/test_e2e_pipeline.py::TestE2EGoldenTestSet -v ^
    --prh-model-path=path\to\best.pt ^
    --prh-golden-dir=path\to\golden_set
```

### Quality Gate Thresholds

| Metric | Minimum (must pass) | Target (desired) |
|--------|---------------------|-------------------|
| Recall | ≥ 0.95 | ≥ 0.98 |
| Precision | ≥ 0.85 | ≥ 0.90 |
| F1-Score | ≥ 0.90 | ≥ 0.94 |
| mAP@0.5 | ≥ 0.75 | ≥ 0.85 |
| Latency P95 | ≤ 150 ms | ≤ 100 ms |
| Golden set detection rate | ≥ 50% | ≥ 90% |

> **Safety principle:** Recall is the most critical metric. A missed paper roll or clamp = undetected unsafe handling = injury risk. False negatives are more dangerous than false positives.

See [Appendix A — Quality Gate Metric Definitions](#appendix-a--quality-gate-metric-definitions) for formulas, interpretation, and measurement details.

---

## 10. Troubleshooting

### Common Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| `ModuleNotFoundError: tests.common` | Running pytest from wrong directory | Run from repository root: `cd C:\Project\SAS\IDE\data_labelling` |
| Tests all skipped | CLI data path options not provided | Add `--prh-datumaro-path=...` or other required options |
| `ffmpeg not found` | FFmpeg not installed or not in PATH | Install FFmpeg (see Section 3.2), restart terminal |
| `CUDA out of memory` | GPU memory insufficient for model inference | Reduce batch size or use `device=cpu` flag |
| `ultralytics not installed` | Missing dependency | `pip install ultralytics` |
| Flaky test failures | Intermittent environment issues | Re-run only failed: `pytest --lf -v`; if persistent, file as flaky |
| `pytest: error: unrecognized arguments: --prh-*` | Running from wrong test root or conftest not loaded | Ensure `tests/prh/conftest.py` exists and pytest runs from repo root |
| Model weights too large for Git | Binary file in repo | Use Git LFS or DVC for model weights and golden test sets |

### Getting Help

1. Check this document and the [PRH Test Strategy](test-strategy-prh-keypoints.md)
2. Review test output — assertion messages include actionable guidance
3. Run with verbose traceback: `pytest -v --tb=long`
4. Check the [SAS QA Best Practice](../../requirements/[SAS]QA%20best%20practice.md) for cross-project guidance

---

## Appendix A — Quality Gate Metric Definitions

Detailed definitions for every metric in the [Quality Gate Thresholds](#quality-gate-thresholds) table.

### A.1 Recall (Sensitivity / True Positive Rate)

> **Recall = TP / (TP + FN)**

| Term | Meaning |
|------|---------|
| TP (True Positive) | Model correctly detects an object that exists |
| FN (False Negative) | Model misses an object that exists |

**Why critical for PRH:** A missed paper roll or clamp = undetected unsafe handling. False negatives are the highest safety risk.

**Thresholds:**
- **Minimum 0.95** — At most 5% of real objects can be missed. Below this, the system is unreliable for safety-critical deployment.
- **Target 0.98** — Operational excellence; near-zero misses.

**How measured:** Ultralytics `model.val()` → `metrics/recall(B)`. Evaluated on the validation set at default confidence threshold (0.25) and IoU threshold (0.50). Test: `TestModelMetricsAgainstGates::test_recall_minimum` in `test_model_evaluation.py`.

---

### A.2 Precision (Positive Predictive Value)

> **Precision = TP / (TP + FP)**

| Term | Meaning |
|------|---------|
| TP (True Positive) | Model correctly detects an object that exists |
| FP (False Positive) | Model detects an object that does not exist |

**Why it matters:** Excessive false positives cause **alert fatigue** — operators stop trusting the system.

**Thresholds:**
- **Minimum 0.85** — At most 15% of detections are false alarms.
- **Target 0.90** — Acceptable operator trust level.

**Trade-off with recall:** Raising the confidence threshold increases precision but decreases recall. For safety-critical PRH, recall is prioritized over precision.

**How measured:** Ultralytics `model.val()` → `metrics/precision(B)`. Test: `TestModelMetricsAgainstGates::test_precision_minimum`.

---

### A.3 F1-Score (Harmonic Mean of Precision and Recall)

> **F1 = 2 × (Precision × Recall) / (Precision + Recall)**

**Why used:** Provides a single balanced number when both false positives and false negatives matter. Unlike the arithmetic mean, the harmonic mean penalizes extreme imbalance.

| Precision | Recall | F1 |
|-----------|--------|----|
| 0.90 | 0.98 | 0.94 |
| 0.85 | 0.95 | 0.90 |
| 0.70 | 0.99 | 0.82 |

**Thresholds:**
- **Minimum 0.90** — Both precision and recall must be reasonably high.
- **Target 0.94** — Consistent with recall ≥ 0.98 and precision ≥ 0.90.

**How measured:** Computed from recall and precision in `test_model_evaluation.py`. Test: `TestModelMetricsAgainstGates::test_f1_score_minimum`.

---

### A.4 mAP@0.5 (Mean Average Precision at IoU 0.5)

Measures detection quality across all classes and confidence thresholds.

**Calculation:**

1. For each class, rank all detections by confidence (high → low)
2. At each detection, compute precision and recall at that threshold
3. Plot the Precision-Recall (PR) curve
4. Compute **Average Precision (AP)** = area under the PR curve (interpolated)
5. **mAP@0.5** = mean of AP across all classes

> **mAP\@0.5 = (1/N) × Σ AP_c,  where IoU threshold = 0.5**

A detection counts as TP only if its bounding box overlaps ground truth with IoU ≥ 0.5.

**Why used:** Unlike recall/precision at a single threshold, mAP evaluates model quality across *all* operating points. It is the standard metric for COCO-style object detection.

**Thresholds:**
- **Minimum 0.75** — Acceptable detection quality for deployment.
- **Target 0.85** — Strong detection across all PRH classes.

**How measured:** Ultralytics `model.val()` → `metrics/mAP50(B)`. Test: `TestModelMetricsAgainstGates::test_map50_minimum`.

---

### A.5 Latency P95 (95th Percentile Inference Time)

The inference time (in milliseconds) below which 95% of all predictions complete.

**Why P95 instead of mean:**
- Mean hides tail latency spikes
- P95 captures worst-case performance that operators actually experience
- For real-time safety, consistent latency matters more than average speed

**Thresholds:**
- **Maximum 150 ms** — Upper bound for real-time detection. Above this, the system cannot keep up with 15 FPS video streams.
- **Target ≤ 100 ms** — Comfortable margin for 30 FPS processing.

**How measured:** 50 inference runs on 640×640 synthetic images after 5 warm-up runs. Test: `TestInferenceLatency::test_latency_p95` in `test_model_evaluation.py`.

**Factors affecting latency:** Model size, GPU/CPU hardware, batch size, input resolution, TensorRT optimization.

---

### A.6 Golden Set Detection Rate

Percentage of golden test set images where the model produces at least one detection.

> **Detection Rate = (Images with ≥ 1 detection) / Total golden images**

**Why used:** The golden test set contains expert-labeled reference images covering all PRH classes and edge cases. A low detection rate indicates the model fails on known-good images.

**Thresholds:**
- **Minimum 50%** — Sanity check; model must detect objects in at least half the golden images.
- **Target ≥ 90%** — Reliable detection across the full range of PRH scenarios.

**How measured:** Model inference on every image in the golden test set directory. Test: `TestE2EGoldenTestSet::test_inference_on_golden_set` in `test_e2e_pipeline.py`.

---

### A.7 Confusion Matrix Interpretation (PRH Context)

```
                        Predicted Positive    Predicted Negative
Actual Positive         TP (correct detect)   FN (MISSED — safety risk)
Actual Negative         FP (false alarm)      TN (correct no-detect)
```

| Outcome | PRH Impact | Priority |
|---------|-----------|----------|
| **True Positive** | Correctly detected paper roll / clamp / forklift | Good |
| **False Negative** | **Missed object — unsafe handling not flagged** | **Critical safety risk** |
| **False Positive** | False alarm — operator fatigue over time | Moderate risk |
| **True Negative** | Correctly identified safe / empty frame | Good |

> In worker safety systems, false negatives are far more dangerous than false positives. This is why the recall minimum (0.95) is higher than the precision minimum (0.85).

---

### A.8 Per-Class Recall

Recall computed independently for each object class.

**Why needed in addition to overall recall:** Overall recall can mask poor performance on rare classes. A model with 99% recall on `roll-mask` but 70% recall on `clamp-3-arm` has an aggregate recall that looks acceptable — but the clamp class is dangerously under-detected.

**Threshold:** Each class must individually achieve recall ≥ 0.90 (minimum), target ≥ 0.95.

**How measured:** Ultralytics per-class metrics via `results.box.class_result`. Test: `TestModelMetricsAgainstGates::test_recall_per_class`.

---

### A.9 Metric Summary Table

| Metric | Formula / Method | Minimum | Target | Measured By | Safety Rationale |
|--------|-----------------|---------|--------|-------------|------------------|
| Recall | TP / (TP + FN) | ≥ 0.95 | ≥ 0.98 | `model.val()` | Missed objects = injury risk |
| Precision | TP / (TP + FP) | ≥ 0.85 | ≥ 0.90 | `model.val()` | False alarms = operator fatigue |
| F1-Score | 2 × P × R / (P + R) | ≥ 0.90 | ≥ 0.94 | Computed | Balanced quality indicator |
| mAP@0.5 | Mean AP across classes | ≥ 0.75 | ≥ 0.85 | `model.val()` | Overall detection quality |
| Latency P95 | 95th percentile inference time | ≤ 150 ms | ≤ 100 ms | 50-run benchmark | Real-time processing requirement |
| Golden set detection rate | Images with ≥ 1 detection / total | ≥ 50% | ≥ 90% | Inference on golden set | Regression guard on known-good data |
| Per-class recall | Per-class TP / (TP + FN) | ≥ 0.90 | ≥ 0.95 | `model.val()` | Prevents rare-class blind spots |
