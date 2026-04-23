"""Tests for YOLO26-seg training pipeline of the PRH use case.

Validates data split integrity, class coverage across splits,
and training convergence indicators.
"""

import json
import random
from pathlib import Path

import pytest


PRH_CLASSES = [
    "paper_roll",
    "clamp_single",
    "clamp_multi",
    "clamp_aligned",
    "clamp_misaligned",
]

# Expected split ratios
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15
SPLIT_TOLERANCE = 0.05  # ±5% tolerance


@pytest.mark.critical
@pytest.mark.prh
class TestDataSplitIntegrity:
    """Validate train/val/test split correctness."""

    def _load_split_image_ids(self, split_dir: Path) -> set[str]:
        """Load image filenames from a split directory."""
        extensions = ("*.jpg", "*.jpeg", "*.png")
        files = set()
        for ext in extensions:
            files.update(f.stem for f in split_dir.glob(ext))
        return files

    def test_split_directories_exist(self, training_data_dir: Path):
        """Train, val, and test directories should exist."""
        for split in ["train", "val", "test"]:
            split_images = training_data_dir / split / "images"
            assert split_images.exists(), (
                f"Missing split directory: {split_images}"
            )

    def test_split_ratios(self, training_data_dir: Path):
        """Data split should follow 70/15/15 ratio."""
        train_ids = self._load_split_image_ids(
            training_data_dir / "train" / "images"
        )
        val_ids = self._load_split_image_ids(
            training_data_dir / "val" / "images"
        )
        test_ids = self._load_split_image_ids(
            training_data_dir / "test" / "images"
        )

        total = len(train_ids) + len(val_ids) + len(test_ids)
        if total == 0:
            pytest.skip("No images found in split directories")

        actual_train = len(train_ids) / total
        actual_val = len(val_ids) / total
        actual_test = len(test_ids) / total

        print(f"\n--- Data Split Ratios ---")
        print(f"  Train: {len(train_ids)} ({actual_train:.1%})")
        print(f"  Val:   {len(val_ids)} ({actual_val:.1%})")
        print(f"  Test:  {len(test_ids)} ({actual_test:.1%})")
        print(f"  Total: {total}")

        assert abs(actual_train - TRAIN_RATIO) <= SPLIT_TOLERANCE, (
            f"Train ratio {actual_train:.1%} deviates from "
            f"expected {TRAIN_RATIO:.0%} (±{SPLIT_TOLERANCE:.0%})"
        )
        assert abs(actual_val - VAL_RATIO) <= SPLIT_TOLERANCE, (
            f"Val ratio {actual_val:.1%} deviates from "
            f"expected {VAL_RATIO:.0%} (±{SPLIT_TOLERANCE:.0%})"
        )
        assert abs(actual_test - TEST_RATIO) <= SPLIT_TOLERANCE, (
            f"Test ratio {actual_test:.1%} deviates from "
            f"expected {TEST_RATIO:.0%} (±{SPLIT_TOLERANCE:.0%})"
        )

    def test_no_data_leakage(self, training_data_dir: Path):
        """No image should appear in more than one split."""
        train_ids = self._load_split_image_ids(
            training_data_dir / "train" / "images"
        )
        val_ids = self._load_split_image_ids(
            training_data_dir / "val" / "images"
        )
        test_ids = self._load_split_image_ids(
            training_data_dir / "test" / "images"
        )

        train_val = train_ids & val_ids
        train_test = train_ids & test_ids
        val_test = val_ids & test_ids

        leaks = []
        if train_val:
            leaks.append(f"train∩val: {len(train_val)} images")
        if train_test:
            leaks.append(f"train∩test: {len(train_test)} images")
        if val_test:
            leaks.append(f"val∩test: {len(val_test)} images")

        assert len(leaks) == 0, (
            f"Data leakage detected between splits: {'; '.join(leaks)}. "
            "This will cause inflated validation/test metrics."
        )


@pytest.mark.critical
@pytest.mark.prh
class TestClassCoverageAcrossSplits:
    """Validate all PRH classes appear in each split."""

    def _load_split_labels(self, split_dir: Path) -> dict[int, int]:
        """Load YOLO label files and count class occurrences."""
        labels_dir = split_dir / "labels"
        if not labels_dir.exists():
            return {}

        class_counts: dict[int, int] = {}
        for label_file in labels_dir.glob("*.txt"):
            with open(label_file) as f:
                for line in f:
                    parts = line.strip().split()
                    if parts:
                        cls_id = int(parts[0])
                        class_counts[cls_id] = class_counts.get(cls_id, 0) + 1
        return class_counts

    def test_all_classes_in_train(self, training_data_dir: Path):
        """Training split should contain all 5 PRH classes."""
        counts = self._load_split_labels(training_data_dir / "train")
        if not counts:
            pytest.skip("No training labels found")

        missing = [
            PRH_CLASSES[i]
            for i in range(len(PRH_CLASSES))
            if i not in counts
        ]
        assert len(missing) == 0, (
            f"Training split missing classes: {missing}"
        )

    def test_all_classes_in_val(self, training_data_dir: Path):
        """Validation split should contain all 5 PRH classes."""
        counts = self._load_split_labels(training_data_dir / "val")
        if not counts:
            pytest.skip("No validation labels found")

        missing = [
            PRH_CLASSES[i]
            for i in range(len(PRH_CLASSES))
            if i not in counts
        ]
        assert len(missing) == 0, (
            f"Validation split missing classes: {missing}"
        )

    def test_all_classes_in_test(self, training_data_dir: Path):
        """Test split should contain all 5 PRH classes."""
        counts = self._load_split_labels(training_data_dir / "test")
        if not counts:
            pytest.skip("No test labels found")

        missing = [
            PRH_CLASSES[i]
            for i in range(len(PRH_CLASSES))
            if i not in counts
        ]
        assert len(missing) == 0, (
            f"Test split missing classes: {missing}"
        )


@pytest.mark.slow
@pytest.mark.prh
class TestTrainingConvergence:
    """Validate training results from MLflow or training logs."""

    def test_training_results_exist(self, training_results_dir: Path):
        """Training should produce results directory with metrics."""
        assert training_results_dir.exists(), (
            f"Training results not found at {training_results_dir}"
        )

        # YOLO training produces results.csv
        results_csv = training_results_dir / "results.csv"
        assert results_csv.exists(), (
            f"results.csv not found in {training_results_dir}. "
            "Training may not have completed."
        )

    def test_loss_decreased(self, training_results_dir: Path):
        """Training loss should decrease from first to last epoch."""
        import csv

        results_csv = training_results_dir / "results.csv"
        if not results_csv.exists():
            pytest.skip("No results.csv found")

        with open(results_csv) as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        if len(rows) < 2:
            pytest.skip("Not enough epochs to check convergence")

        # Check box loss decreased (column name may vary by YOLO version)
        loss_cols = [
            col.strip() for col in rows[0].keys()
            if "loss" in col.lower() and "box" in col.lower()
        ]
        if not loss_cols:
            # Fallback: check any loss column
            loss_cols = [
                col.strip() for col in rows[0].keys()
                if "loss" in col.lower()
            ]

        if not loss_cols:
            pytest.skip("No loss columns found in results.csv")

        col = loss_cols[0]
        first_loss = float(rows[0][col].strip())
        last_loss = float(rows[-1][col].strip())

        assert last_loss < first_loss, (
            f"Training loss did not decrease: "
            f"first epoch {col}={first_loss:.4f}, "
            f"last epoch {col}={last_loss:.4f}. "
            "Model may not be learning."
        )

    def test_no_overfitting(self, training_results_dir: Path):
        """Validation metrics should not diverge significantly from training."""
        import csv

        results_csv = training_results_dir / "results.csv"
        if not results_csv.exists():
            pytest.skip("No results.csv found")

        with open(results_csv) as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        if len(rows) < 10:
            pytest.skip("Not enough epochs to assess overfitting")

        # Check if val loss is significantly higher than train loss in final epochs
        val_loss_cols = [
            col.strip() for col in rows[0].keys()
            if "val" in col.lower() and "loss" in col.lower()
        ]
        train_loss_cols = [
            col.strip() for col in rows[0].keys()
            if "train" in col.lower() and "loss" in col.lower()
        ]

        if not val_loss_cols or not train_loss_cols:
            pytest.skip("Cannot distinguish train/val loss columns")

        # Compare last 5 epochs
        last_5 = rows[-5:]
        avg_val_loss = sum(
            float(r[val_loss_cols[0]].strip()) for r in last_5
        ) / len(last_5)
        avg_train_loss = sum(
            float(r[train_loss_cols[0]].strip()) for r in last_5
        ) / len(last_5)

        # Val loss should not be more than 2x train loss
        if avg_train_loss > 0:
            ratio = avg_val_loss / avg_train_loss
            assert ratio < 2.0, (
                f"Possible overfitting: val/train loss ratio = {ratio:.2f} "
                f"(avg val loss = {avg_val_loss:.4f}, "
                f"avg train loss = {avg_train_loss:.4f}). "
                "Consider more data, augmentation, or regularization."
            )
