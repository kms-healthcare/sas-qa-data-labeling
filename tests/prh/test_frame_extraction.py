"""Tests for FFmpeg frame extraction stage of the PRH pipeline.

Validates that video frames are correctly extracted at 1fps with
proper resolution and no corruption.
"""

import subprocess
from pathlib import Path

import cv2
import pytest


@pytest.mark.smoke
@pytest.mark.prh
class TestFrameExtraction:
    """Validate FFmpeg frame extraction output."""

    def test_frames_extracted(self, frames_output_dir: Path):
        """At least one frame was extracted from the video."""
        frame_files = list(frames_output_dir.glob("*.jpg")) + list(
            frames_output_dir.glob("*.png")
        )
        assert len(frame_files) > 0, (
            f"No frames found in {frames_output_dir}. "
            "Verify FFmpeg extraction ran successfully."
        )

    def test_frame_count_matches_duration(
        self, sample_video_path: Path, frames_output_dir: Path
    ):
        """Frame count should match video duration (1fps extraction)."""
        # Get video duration using ffprobe
        result = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(sample_video_path),
            ],
            capture_output=True,
            text=True,
        )
        duration_sec = float(result.stdout.strip())

        frame_files = list(frames_output_dir.glob("*.jpg")) + list(
            frames_output_dir.glob("*.png")
        )
        frame_count = len(frame_files)

        # Allow ±1 frame tolerance for rounding
        assert abs(frame_count - int(duration_sec)) <= 1, (
            f"Expected ~{int(duration_sec)} frames (1fps × {duration_sec:.1f}s), "
            f"got {frame_count} frames."
        )

    def test_frames_not_corrupt(self, frames_output_dir: Path):
        """All extracted frames should be decodable by OpenCV."""
        frame_files = sorted(
            list(frames_output_dir.glob("*.jpg"))
            + list(frames_output_dir.glob("*.png"))
        )
        corrupt_frames = []

        for frame_path in frame_files:
            img = cv2.imread(str(frame_path))
            if img is None:
                corrupt_frames.append(frame_path.name)

        assert len(corrupt_frames) == 0, (
            f"{len(corrupt_frames)} corrupt frames detected: "
            f"{corrupt_frames[:10]}{'...' if len(corrupt_frames) > 10 else ''}"
        )

    def test_frame_resolution_consistent(self, frames_output_dir: Path):
        """All frames should have the same resolution."""
        frame_files = sorted(
            list(frames_output_dir.glob("*.jpg"))
            + list(frames_output_dir.glob("*.png"))
        )
        if not frame_files:
            pytest.skip("No frames to check")

        first_img = cv2.imread(str(frame_files[0]))
        expected_h, expected_w = first_img.shape[:2]
        mismatched = []

        for frame_path in frame_files[1:]:
            img = cv2.imread(str(frame_path))
            if img is not None:
                h, w = img.shape[:2]
                if h != expected_h or w != expected_w:
                    mismatched.append(
                        f"{frame_path.name}: {w}x{h} (expected {expected_w}x{expected_h})"
                    )

        assert len(mismatched) == 0, (
            f"{len(mismatched)} frames have inconsistent resolution: "
            f"{mismatched[:5]}"
        )

    def test_frame_resolution_minimum(self, frames_output_dir: Path):
        """Frames should meet minimum resolution for annotation quality."""
        frame_files = list(frames_output_dir.glob("*.jpg")) + list(
            frames_output_dir.glob("*.png")
        )
        if not frame_files:
            pytest.skip("No frames to check")

        img = cv2.imread(str(frame_files[0]))
        h, w = img.shape[:2]
        min_width, min_height = 640, 480

        assert w >= min_width and h >= min_height, (
            f"Frame resolution {w}x{h} is below minimum {min_width}x{min_height}. "
            "Low resolution degrades annotation and model quality."
        )


@pytest.mark.prh
class TestFrameExtractionRate:
    """Validate extraction rate configuration."""

    def test_no_duplicate_frames(self, frames_output_dir: Path):
        """Check for near-duplicate frames that waste annotation effort."""
        frame_files = sorted(
            list(frames_output_dir.glob("*.jpg"))
            + list(frames_output_dir.glob("*.png"))
        )
        if len(frame_files) < 2:
            pytest.skip("Need at least 2 frames to check duplicates")

        duplicate_pairs = []
        prev_img = cv2.imread(str(frame_files[0]), cv2.IMREAD_GRAYSCALE)

        for frame_path in frame_files[1:]:
            curr_img = cv2.imread(str(frame_path), cv2.IMREAD_GRAYSCALE)
            if curr_img is None:
                continue

            # Structural similarity via absolute difference
            if prev_img.shape == curr_img.shape:
                diff = cv2.absdiff(prev_img, curr_img)
                mean_diff = diff.mean()
                # Threshold: frames with <1% pixel difference are near-duplicates
                if mean_diff < 2.55:  # 1% of 255
                    duplicate_pairs.append(frame_path.name)

            prev_img = curr_img

        # Allow up to 10% near-duplicates (static camera may have idle periods)
        max_duplicates = max(1, int(len(frame_files) * 0.10))
        assert len(duplicate_pairs) <= max_duplicates, (
            f"{len(duplicate_pairs)} near-duplicate frames detected "
            f"(threshold: {max_duplicates}). Consider scene-change filtering."
        )
