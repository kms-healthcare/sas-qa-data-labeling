"""Unit tests for Datumaro fixtures."""

from __future__ import annotations

import json
from pathlib import Path

from tests.common.fixtures import (
    PRH_CLASSES,
    get_prh_classes,
    load_datumaro_annotations,
)


def test_prh_classes_updated():
    expected = [
        "forklift-with-roll",
        "forklift-no-roll",
        "clamp-mask",
        "roll-mask",
        "clamp-2-arm",
        "clamp-3-arm",
        "blurry_skip",
        "roll-keypoints",
    ]
    assert PRH_CLASSES == expected
    assert get_prh_classes() == expected


def test_load_datumaro_annotations(tmp_path: Path):
    datumaro_data = {
        "info": {},
        "categories": {"label": {"labels": []}},
        "items": [],
    }
    f = tmp_path / "annotations.json"
    f.write_text(json.dumps(datumaro_data))
    result = load_datumaro_annotations(f)
    assert "items" in result
    assert "categories" in result
