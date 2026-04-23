"""Datumaro 1.0 format validation utilities for annotation quality checks."""

from __future__ import annotations


def build_label_map(data: dict) -> dict[int, str]:
    """Build label_id -> name mapping from Datumaro categories.

    label_id is positional (index into categories.label.labels[]).
    """
    return {
        i: label["name"]
        for i, label in enumerate(data["categories"]["label"]["labels"])
    }


def polygon_area(points: list[float]) -> float:
    """Shoelace formula for polygon area from flat [x1,y1,x2,y2,...] list."""
    n = len(points) // 2
    if n < 3:
        return 0.0
    area = 0.0
    for i in range(n):
        x1, y1 = points[2 * i], points[2 * i + 1]
        x2, y2 = points[2 * ((i + 1) % n)], points[2 * ((i + 1) % n) + 1]
        area += x1 * y2 - x2 * y1
    return abs(area) / 2.0


def validate_datumaro_schema(data: dict) -> list[str]:
    """Validate top-level Datumaro 1.0 JSON structure.

    Checks that 'categories' (with 'label.labels'), and 'items' exist
    and have correct types.
    """
    errors: list[str] = []

    if "categories" not in data:
        errors.append("Missing required key: 'categories'")
    elif not isinstance(data["categories"], dict):
        errors.append(f"'categories' must be a dict, got {type(data['categories']).__name__}")
    elif "label" not in data["categories"]:
        errors.append("Missing required key: 'categories.label'")
    elif "labels" not in data["categories"]["label"]:
        errors.append("Missing required key: 'categories.label.labels'")

    if "items" not in data:
        errors.append("Missing required key: 'items'")
    elif not isinstance(data["items"], list):
        errors.append(f"'items' must be a list, got {type(data['items']).__name__}")

    return errors


def validate_polygon(
    polygon: list[float], img_width: int, img_height: int
) -> list[str]:
    """Validate a single polygon annotation.

    Checks coordinate count is even, has at least 3 vertices (6 coords),
    and all points lie within image bounds.
    """
    errors: list[str] = []

    if len(polygon) % 2 != 0:
        errors.append(f"Polygon has odd number of coordinates ({len(polygon)})")
        return errors

    if len(polygon) < 6:
        errors.append(
            f"Polygon needs at least 3 vertices (6 coords), got {len(polygon)}"
        )

    for i in range(0, len(polygon), 2):
        x, y = polygon[i], polygon[i + 1]
        if x < 0 or x > img_width:
            errors.append(f"x={x} out of bounds [0, {img_width}] at index {i}")
        if y < 0 or y > img_height:
            errors.append(f"y={y} out of bounds [0, {img_height}] at index {i + 1}")

    return errors


def validate_categories(
    data: dict, expected_classes: list[str]
) -> list[str]:
    """Verify all expected classes exist in Datumaro label categories."""
    errors: list[str] = []
    labels = data.get("categories", {}).get("label", {}).get("labels", [])
    present = {label["name"] for label in labels}
    for cls in expected_classes:
        if cls not in present:
            errors.append(f"Missing expected category: '{cls}'")
    return errors


def get_class_distribution(data: dict) -> dict[str, int]:
    """Return annotation count per label name."""
    label_map = build_label_map(data)
    distribution: dict[str, int] = {name: 0 for name in label_map.values()}
    for item in data.get("items", []):
        for ann in item.get("annotations", []):
            label_name = label_map.get(ann["label_id"])
            if label_name is not None:
                distribution[label_name] = distribution.get(label_name, 0) + 1
    return distribution


def check_class_balance(
    distribution: dict[str, int], min_ratio: float = 0.05
) -> list[str]:
    """Check whether any class falls below the minimum ratio of total annotations."""
    errors: list[str] = []
    total = sum(distribution.values())
    if total == 0:
        errors.append("No annotations found; cannot assess class balance")
        return errors

    for cls, count in distribution.items():
        ratio = count / total
        if ratio < min_ratio:
            errors.append(
                f"Class '{cls}' ratio {ratio:.3f} is below minimum {min_ratio:.3f} "
                f"({count}/{total})"
            )
    return errors
