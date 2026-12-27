"""Deterministic two-report comparison."""

import pandas as pd

from app.report_analyzer import detect_columns


def _metric_values(frame: pd.DataFrame) -> dict[str, float]:
    values = {}
    for canonical, column in detect_columns(frame.columns).items():
        numeric = pd.to_numeric(frame[column], errors="coerce").dropna()
        if not numeric.empty:
            values[canonical] = float(numeric.mean())
    return values


def compare_reports(baseline: pd.DataFrame, current: pd.DataFrame) -> dict:
    if baseline.empty or current.empty:
        raise ValueError("Both reports must contain data.")
    baseline_values = _metric_values(baseline)
    current_values = _metric_values(current)
    lower_is_better = {
        "average_response_time", "min_response_time", "max_response_time",
        "p90", "p95", "p99", "error_rate", "cpu", "memory",
    }
    comparisons = {}
    for metric in sorted(set(baseline_values) & set(current_values)):
        baseline_value = baseline_values[metric]
        current_value = current_values[metric]
        change = 0.0 if baseline_value == 0 else (
            (current_value - baseline_value) / abs(baseline_value) * 100
        )
        improved = change < 0 if metric in lower_is_better else change > 0
        comparisons[metric] = {
            "baseline": baseline_value,
            "current": current_value,
            "percent_change": change,
            "direction": "improved" if improved and abs(change) > 0 else (
                "degraded" if abs(change) > 0 else "unchanged"
            ),
        }
    improved = [m for m, v in comparisons.items() if v["direction"] == "improved"]
    degraded = [m for m, v in comparisons.items() if v["direction"] == "degraded"]
    return {"comparisons": comparisons, "improved": improved, "degraded": degraded}

