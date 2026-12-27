"""Deterministic CSV performance report analysis."""

import pandas as pd
import numpy as np


ALIASES = {
    "average_response_time": ("average response time", "avg response time", "average", "mean response time"),
    "min_response_time": ("minimum response time", "min response time"),
    "max_response_time": ("maximum response time", "max response time"),
    "p90": ("90th percentile", "p90", "90 percentile"),
    "p95": ("95th percentile", "p95", "95 percentile"),
    "p99": ("99th percentile", "p99", "99 percentile"),
    "tps": ("tps", "transactions per second"),
    "throughput": ("throughput",),
    "error_rate": ("error rate", "error percentage"),
    "cpu": ("cpu utilization", "cpu"),
    "memory": ("memory utilization", "memory"),
    "concurrent_users": ("concurrent users", "users"),
}


def _normalize(name: str) -> str:
    return " ".join(str(name).strip().lower().replace("_", " ").split())


def detect_columns(columns) -> dict[str, str]:
    detected = {}
    normalized = {_normalize(column): str(column) for column in columns}
    for canonical, aliases in ALIASES.items():
        for alias in aliases:
            if alias in normalized:
                detected[canonical] = normalized[alias]
                break
    return detected


def analyze_report(frame: pd.DataFrame) -> dict:
    if frame.empty:
        raise ValueError("The report is empty.")
    detected = detect_columns(frame.columns)
    summaries = {}
    for canonical, column in detected.items():
        numeric = pd.to_numeric(frame[column], errors="coerce").dropna()
        if numeric.empty:
            continue
        summaries[canonical] = {
            "column": column,
            "count": int(numeric.count()),
            "mean": float(numeric.mean()),
            "minimum": float(numeric.min()),
            "maximum": float(numeric.max()),
            "p95": float(numeric.quantile(0.95)),
        }

    issues = []
    response = summaries.get("average_response_time") or summaries.get("p95")
    if response and response["maximum"] > response["mean"] * 1.5:
        issues.append("Response-time values show unusually high peaks; investigate workload and infrastructure evidence.")
    throughput = summaries.get("throughput") or summaries.get("tps")
    if throughput and throughput["maximum"] > 0 and throughput["minimum"] < throughput["mean"] * 0.7:
        issues.append("Throughput/TPS drops are present; investigate application, network, and dependency behavior.")
    cpu = summaries.get("cpu")
    if cpu and cpu["maximum"] >= 85:
        issues.append("CPU utilization reached a high level; CPU saturation is a hypothesis requiring monitoring evidence.")
    error = summaries.get("error_rate")
    if error and error["maximum"] >= 5:
        issues.append("The error rate reached a concerning level; correlate with application logs and dependencies.")

    trends = {}
    for canonical in ("average_response_time", "tps", "throughput", "cpu", "error_rate"):
        column = detected.get(canonical)
        if not column:
            continue
        numeric = pd.to_numeric(frame[column], errors="coerce").fillna(0)
        if len(numeric) >= 2:
            trends[canonical] = [float(value) for value in numeric.tail(100)]

    return {
        "detected_columns": detected,
        "summary": summaries,
        "potential_issues": issues,
        "trends": trends,
    }

