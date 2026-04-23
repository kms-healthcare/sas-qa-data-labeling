"""Unit tests for Datumaro 1.0 validation utilities."""

from __future__ import annotations

import pytest

from tests.common.datumaro_validator import (
    build_label_map,
    check_class_balance,
    get_class_distribution,
    polygon_area,
    validate_categories,
    validate_datumaro_schema,
    validate_polygon,
)


class TestBuildLabelMap:
    def test_basic_mapping(self):
        data = {
            "categories": {
                "label": {
                    "labels": [
                        {"name": "forklift-with-roll", "parent": "", "attributes": []},
                        {"name": "forklift-no-roll", "parent": "", "attributes": []},
                        {"name": "clamp-mask", "parent": "", "attributes": []},
                    ]
                }
            }
        }
        result = build_label_map(data)
        assert result == {0: "forklift-with-roll", 1: "forklift-no-roll", 2: "clamp-mask"}

    def test_empty_labels(self):
        data = {"categories": {"label": {"labels": []}}}
        assert build_label_map(data) == {}


class TestPolygonArea:
    def test_unit_square(self):
        # 1x1 square: (0,0), (1,0), (1,1), (0,1)
        points = [0.0, 0.0, 1.0, 0.0, 1.0, 1.0, 0.0, 1.0]
        assert polygon_area(points) == pytest.approx(1.0)

    def test_triangle(self):
        # right triangle: (0,0), (4,0), (0,3) -> area = 6
        points = [0.0, 0.0, 4.0, 0.0, 0.0, 3.0]
        assert polygon_area(points) == pytest.approx(6.0)

    def test_degenerate_line(self):
        points = [0.0, 0.0, 1.0, 1.0]
        assert polygon_area(points) == 0.0

    def test_empty(self):
        assert polygon_area([]) == 0.0


class TestValidateDatumSchema:
    def test_valid_schema(self):
        data = {
            "info": {},
            "categories": {
                "label": {
                    "labels": [{"name": "a", "parent": "", "attributes": []}]
                }
            },
            "items": [
                {
                    "id": "frame_0001",
                    "annotations": [],
                    "image": {"path": "frame_0001.jpg", "size": [720, 1280]},
                }
            ],
        }
        errors = validate_datumaro_schema(data)
        assert errors == []

    def test_missing_categories(self):
        data = {"info": {}, "items": []}
        errors = validate_datumaro_schema(data)
        assert any("categories" in e for e in errors)

    def test_missing_items(self):
        data = {
            "info": {},
            "categories": {"label": {"labels": []}},
        }
        errors = validate_datumaro_schema(data)
        assert any("items" in e for e in errors)

    def test_missing_label_in_categories(self):
        data = {"info": {}, "categories": {}, "items": []}
        errors = validate_datumaro_schema(data)
        assert any("label" in e for e in errors)

    def test_items_not_list(self):
        data = {
            "info": {},
            "categories": {"label": {"labels": []}},
            "items": "bad",
        }
        errors = validate_datumaro_schema(data)
        assert any("list" in e for e in errors)


class TestValidatePolygon:
    def test_valid_polygon(self):
        errors = validate_polygon([10, 10, 100, 10, 100, 100, 10, 100], 200, 200)
        assert errors == []

    def test_odd_coordinates(self):
        errors = validate_polygon([10, 10, 100], 200, 200)
        assert any("odd" in e for e in errors)

    def test_too_few_vertices(self):
        errors = validate_polygon([10, 10, 20, 20], 200, 200)
        assert any("3 vertices" in e for e in errors)

    def test_out_of_bounds(self):
        errors = validate_polygon([10, 10, 300, 10, 300, 300], 200, 200)
        assert len(errors) > 0


class TestValidateCategories:
    def test_all_present(self):
        data = {
            "categories": {
                "label": {
                    "labels": [
                        {"name": "forklift-with-roll"},
                        {"name": "forklift-no-roll"},
                    ]
                }
            }
        }
        errors = validate_categories(data, ["forklift-with-roll", "forklift-no-roll"])
        assert errors == []

    def test_missing_class(self):
        data = {
            "categories": {
                "label": {
                    "labels": [{"name": "forklift-with-roll"}]
                }
            }
        }
        errors = validate_categories(data, ["forklift-with-roll", "clamp-mask"])
        assert any("clamp-mask" in e for e in errors)


class TestGetClassDistribution:
    def test_distribution(self):
        data = {
            "categories": {
                "label": {
                    "labels": [
                        {"name": "forklift-with-roll"},
                        {"name": "forklift-no-roll"},
                    ]
                }
            },
            "items": [
                {
                    "id": "frame_0001",
                    "annotations": [
                        {"label_id": 0, "type": "bbox"},
                        {"label_id": 0, "type": "bbox"},
                        {"label_id": 1, "type": "bbox"},
                    ],
                    "image": {"path": "f.jpg", "size": [100, 100]},
                }
            ],
        }
        dist = get_class_distribution(data)
        assert dist == {"forklift-with-roll": 2, "forklift-no-roll": 1}


class TestCheckClassBalance:
    def test_balanced(self):
        dist = {"a": 50, "b": 50}
        errors = check_class_balance(dist, min_ratio=0.05)
        assert errors == []

    def test_imbalanced(self):
        dist = {"a": 100, "b": 1}
        errors = check_class_balance(dist, min_ratio=0.05)
        assert any("b" in e for e in errors)

    def test_empty(self):
        errors = check_class_balance({}, min_ratio=0.05)
        assert any("No annotations" in e for e in errors)
