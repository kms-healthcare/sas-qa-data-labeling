"""Global pytest configuration and shared session-scoped fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def project_root() -> Path:
    """Absolute path to the repository root."""
    return PROJECT_ROOT


@pytest.fixture(scope="session")
def test_data_dir() -> Path:
    """Absolute path to the shared test data directory."""
    d = PROJECT_ROOT / "tests" / "data"
    d.mkdir(exist_ok=True)
    return d
