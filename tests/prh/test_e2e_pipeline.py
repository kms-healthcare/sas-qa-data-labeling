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
