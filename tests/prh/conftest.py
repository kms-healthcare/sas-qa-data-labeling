"""PRH-specific pytest fixtures and CLI options."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.common.fixtures import get_prh_classes


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register PRH-specific command-line options."""
    group = parser.getgroup("prh", "PRH test configuration")
    group.addoption(
        "--prh-video-path",
        type=str,
        default=None,
        help="Path to sample PRH test video",
    )
    group.addoption(
        "--prh-datumaro-path",
        type=str,
        default=None,
        help="Path to Datumaro 1.0 export JSON for PRH annotations",
    )
    group.addoption(
        "--prh-golden-dir",
        type=str,
        default=None,
        help="Path to golden test set directory",
    )
    group.addoption(
        "--prh-model-path",
        type=str,
        default=None,
        help="Path to PRH model weights file",
    )
    group.addoption(
        "--prh-training-data-dir",
        type=str,
        default=None,
        help="Path to YOLO training data directory (with train/val/test splits)",
    )
    group.addoption(
        "--prh-training-results-dir",
        type=str,
        default=None,
        help="Path to YOLO training results directory",
    )


@pytest.fixture
def prh_classes() -> list[str]:
    """The 8 PRH label classes."""
    return get_prh_classes()


@pytest.fixture
def sample_video_path(request: pytest.FixtureRequest) -> Path | None:
    """Path to the sample PRH test video, or None if not provided."""
    raw = request.config.getoption("--prh-video-path")
    return Path(raw) if raw else None


@pytest.fixture
def frames_output_dir(tmp_path: Path) -> Path:
    """Temporary directory for extracted video frames."""
    d = tmp_path / "frames"
    d.mkdir()
    return d


@pytest.fixture
def datumaro_export_path(request: pytest.FixtureRequest) -> Path | None:
    """Path to the Datumaro 1.0 export JSON, or None if not provided."""
    raw = request.config.getoption("--prh-datumaro-path")
    return Path(raw) if raw else None


@pytest.fixture
def golden_test_set_dir(request: pytest.FixtureRequest) -> Path | None:
    """Path to the golden test set directory, or None if not provided."""
    raw = request.config.getoption("--prh-golden-dir")
    return Path(raw) if raw else None


@pytest.fixture
def model_weights_path(request: pytest.FixtureRequest) -> Path | None:
    """Path to the PRH model weights, or None if not provided."""
    raw = request.config.getoption("--prh-model-path")
    return Path(raw) if raw else None


@pytest.fixture
def training_data_dir(request: pytest.FixtureRequest) -> Path | None:
    """Path to YOLO training data directory (train/val/test splits)."""
    raw = request.config.getoption("--prh-training-data-dir")
    return Path(raw) if raw else None
