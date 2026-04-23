"""Metric calculation helpers and quality gate definitions for PRH testing."""

from __future__ import annotations

import numpy as np


def calculate_iou(mask1: np.ndarray, mask2: np.ndarray) -> float:
    """Compute Intersection-over-Union between two binary masks."""
    intersection = np.logical_and(mask1, mask2).sum()
    union = np.logical_or(mask1, mask2).sum()
    if union == 0:
        return 0.0
    return float(intersection / union)


def check_quality_gate(
    metric_name: str, value: float, minimum: float, target: float
) -> dict:
    """Evaluate a single quality gate.

    Returns a dict with name, value, minimum, target, passed (bool),
    and status ('pass', 'fail', or 'warning').
    """
    if value < minimum:
        status = "fail"
        passed = False
    elif value < target:
        status = "warning"
        passed = True
    else:
        status = "pass"
        passed = True

    return {
        "name": metric_name,
        "value": value,
        "minimum": minimum,
        "target": target,
        "passed": passed,
        "status": status,
    }


# PRH quality gates: metric_name -> (minimum, target)
# For latency_p95 the gate is inverted (lower is better), so minimum is the
# upper bound and target is the desired ceiling.
PRH_QUALITY_GATES: dict[str, dict[str, float]] = {
    "recall": {"minimum": 0.95, "target": 0.98},
    "precision": {"minimum": 0.85, "target": 0.90},
    "f1": {"minimum": 0.90, "target": 0.94},
    "map50": {"minimum": 0.75, "target": 0.85},
    "latency_p95": {"minimum": 150.0, "target": 100.0},
}


def evaluate_all_gates(metrics: dict[str, float]) -> list[dict]:
    """Run every PRH quality gate against the supplied metrics.

    For latency_p95 the comparison is inverted: the value must be at or
    below the thresholds (lower is better).
    """
    results: list[dict] = []
    for name, gate in PRH_QUALITY_GATES.items():
        if name not in metrics:
            continue

        value = metrics[name]
        minimum = gate["minimum"]
        target = gate["target"]

        if name == "latency_p95":
            # Lower is better: fail if above minimum, warn if above target
            if value > minimum:
                status = "fail"
                passed = False
            elif value > target:
                status = "warning"
                passed = True
            else:
                status = "pass"
                passed = True

            results.append(
                {
                    "name": name,
                    "value": value,
                    "minimum": minimum,
                    "target": target,
                    "passed": passed,
                    "status": status,
                }
            )
        else:
            results.append(check_quality_gate(name, value, minimum, target))

    return results
