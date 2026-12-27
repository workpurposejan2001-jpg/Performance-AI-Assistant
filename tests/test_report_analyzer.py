import pandas as pd

from app.report_analyzer import analyze_report
from app.report_comparator import compare_reports


def test_analyze_available_columns():
    frame = pd.DataFrame({
        "Average Response Time": [1.0, 2.0, 3.0],
        "TPS": [100, 90, 80],
        "CPU Utilization": [50, 60, 70],
    })
    result = analyze_report(frame)
    assert "average_response_time" in result["summary"]
    assert "tps" in result["summary"]


def test_compare_reports():
    baseline = pd.DataFrame({"Average Response Time": [2.0], "TPS": [100]})
    current = pd.DataFrame({"Average Response Time": [4.0], "TPS": [80]})
    result = compare_reports(baseline, current)
    assert result["comparisons"]["average_response_time"]["percent_change"] == 100.0
    assert "average_response_time" in result["degraded"]
