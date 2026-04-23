"""Tests for model evaluation against PRH quality gates.

Validates that the trained YOLO26-seg model meets minimum
recall, precision, mAP, and latency thresholds for safe deployment.
"""

import time
from pathlib import Path

import cv2
import numpy as np
import pytest


PRH_CLASSES = [
    "paper_roll",
    "clamp_single",
    "clamp_multi",
    "clamp_aligned",
    "clamp_misaligned",
]

# Quality gates from test strategy
QUALITY_GATES = {
    "recall": {"minimum": 0.95, "target": 0.98},
    "precision": {"minimum": 0.85, "target": 0.90},
    "f1_score": {"minimum": 0.90, "target": 0.94},
    "map50": {"minimum": 0.75, "target": 0.85},
    "latency_p95_ms": {"minimum": 150, "target": 100},
}


@pytest.mark.critical
@pytest.mark.prh
class TestModelMetricsAgainstGates:
    """Validate model metrics meet PRH quality gates."""

    @pytest.fixture
    def model_metrics(self, model_weights_path: Path) -> dict:
        """Load model and evaluate on validation set.

        Returns dict with keys: recall, precision, f1_score, map50,
        per_class_recall, per_class_precision.
        """
        try:
            from ultralytics import YOLO
        except ImportError:
            pytest.skip("ultralytics not installed")

        if not model_weights_path.exists():
            pytest.skip(f"Model weights not found: {model_weights_path}")

        model = YOLO(str(model_weights_path))

        # Run validation
        results = model.val()

        metrics = {
            "recall": float(results.results_dict.get("metrics/recall(B)", 0)),
            "precision": float(results.results_dict.get("metrics/precision(B)", 0)),
            "map50": float(results.results_dict.get("metrics/mAP50(B)", 0)),
            "map50_95": float(results.results_dict.get("metrics/mAP50-95(B)", 0)),
        }

        # Calculate F1
        r, p = metrics["recall"], metrics["precision"]
        metrics["f1_score"] = 2 * r * p / (r + p) if (r + p) > 0 else 0

        # Per-class metrics if available
        if hasattr(results, "box") and hasattr(results.box, "class_result"):
            per_class = results.box.class_result
            metrics["per_class_recall"] = {
                PRH_CLASSES[i]: float(per_class[i][1])
                for i in range(min(len(PRH_CLASSES), len(per_class)))
            }
            metrics["per_class_precision"] = {
                PRH_CLASSES[i]: float(per_class[i][0])
                for i in range(min(len(PRH_CLASSES), len(per_class)))
            }

        return metrics

    def test_recall_minimum(self, model_metrics: dict):
        """Model recall must meet minimum threshold (≥0.95)."""
        recall = model_metrics["recall"]
        minimum = QUALITY_GATES["recall"]["minimum"]

        assert recall >= minimum, (
            f"Recall {recall:.4f} is below minimum {minimum}. "
            "Missing unsafe handling events = injury risk. "
            "Action: expand training data, adjust confidence threshold."
        )

    def test_precision_minimum(self, model_metrics: dict):
        """Model precision must meet minimum threshold (≥0.85)."""
        precision = model_metrics["precision"]
        minimum = QUALITY_GATES["precision"]["minimum"]

        assert precision >= minimum, (
            f"Precision {precision:.4f} is below minimum {minimum}. "
            "Excessive false alarms = operator fatigue. "
            "Action: review false positive patterns, improve training data."
        )

    def test_f1_score_minimum(self, model_metrics: dict):
        """Model F1-score must meet minimum threshold (≥0.90)."""
        f1 = model_metrics["f1_score"]
        minimum = QUALITY_GATES["f1_score"]["minimum"]

        assert f1 >= minimum, (
            f"F1-score {f1:.4f} is below minimum {minimum}. "
            "Recall={}, Precision={}.".format(
                model_metrics["recall"], model_metrics["precision"]
            )
        )

    def test_map50_minimum(self, model_metrics: dict):
        """Model mAP@0.5 must meet minimum threshold (≥0.75)."""
        map50 = model_metrics["map50"]
        minimum = QUALITY_GATES["map50"]["minimum"]

        assert map50 >= minimum, (
            f"mAP@0.5 {map50:.4f} is below minimum {minimum}. "
            "Detection quality is insufficient for safety-critical deployment."
        )

    def test_recall_per_class(self, model_metrics: dict):
        """Each PRH class should meet recall minimum individually."""
        per_class = model_metrics.get("per_class_recall", {})
        if not per_class:
            pytest.skip("Per-class metrics not available")

        minimum = QUALITY_GATES["recall"]["minimum"]
        failures = []

        print("\n--- Per-Class Recall ---")
        for cls, recall in per_class.items():
            status = "PASS" if recall >= minimum else "FAIL"
            print(f"  {cls}: {recall:.4f} [{status}]")
            if recall < minimum:
                failures.append(f"{cls}: {recall:.4f}")

        assert len(failures) == 0, (
            f"Classes below recall minimum ({minimum}): "
            + ", ".join(failures)
        )


@pytest.mark.critical
@pytest.mark.prh
class TestInferenceLatency:
    """Validate inference speed meets real-time requirements."""

    def test_latency_p95(self, model_weights_path: Path):
        """Inference latency P95 should be under 150ms."""
        try:
            from ultralytics import YOLO
        except ImportError:
            pytest.skip("ultralytics not installed")

        if not model_weights_path.exists():
            pytest.skip(f"Model weights not found: {model_weights_path}")

        model = YOLO(str(model_weights_path))

        # Warm up
        dummy = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
        for _ in range(5):
            model.predict(dummy, verbose=False)

        # Measure inference time over 50 runs
        latencies = []
        for _ in range(50):
            test_img = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
            start = time.perf_counter()
            model.predict(test_img, verbose=False)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies.append(elapsed_ms)

        latencies.sort()
        p95_idx = int(len(latencies) * 0.95)
        p95 = latencies[p95_idx]
        p99 = latencies[int(len(latencies) * 0.99)]
        mean_latency = sum(latencies) / len(latencies)

        print(f"\n--- Inference Latency ---")
        print(f"  Mean:  {mean_latency:.1f}ms")
        print(f"  P95:   {p95:.1f}ms")
        print(f"  P99:   {p99:.1f}ms")
        print(f"  Min:   {latencies[0]:.1f}ms")
        print(f"  Max:   {latencies[-1]:.1f}ms")

        max_p95 = QUALITY_GATES["latency_p95_ms"]["minimum"]
        assert p95 <= max_p95, (
            f"Inference latency P95 = {p95:.1f}ms exceeds maximum {max_p95}ms. "
            "Real-time safety detection requires faster inference. "
            "Action: use smaller model, optimize batch size, check GPU utilization."
        )


@pytest.mark.prh
class TestModelArtifacts:
    """Validate model training produced expected artifacts."""

    def test_weights_file_exists(self, model_weights_path: Path):
        """Trained model weights file should exist."""
        assert model_weights_path.exists(), (
            f"Model weights not found at {model_weights_path}"
        )

    def test_weights_file_size(self, model_weights_path: Path):
        """Model weights should have reasonable file size."""
        if not model_weights_path.exists():
            pytest.skip("Model weights not found")

        size_mb = model_weights_path.stat().st_size / (1024 * 1024)

        # YOLO medium model typically 40-100MB
        assert 1 < size_mb < 500, (
            f"Model weights size {size_mb:.1f}MB seems unusual. "
            "Expected 40-100MB for YOLO-seg medium model."
        )

        print(f"\n  Model size: {size_mb:.1f}MB")
