"""Curated performance-testing answers for common questions."""

import re


_ANSWERS = [
    (
        ("what is performance testing", "performance testing definition"),
        "Performance testing evaluates how a system performs under a specified workload, including speed, responsiveness, stability, scalability, and resource usage.",
    ),
    (
        ("load testing",),
        "Load testing verifies system behavior under an expected workload to assess response time, throughput, resource utilization, and error rate.",
    ),
    (
        ("stress testing",),
        "Stress testing pushes a system beyond normal capacity to identify failure points, recovery behavior, and degradation patterns.",
    ),
    (
        ("spike testing",),
        "Spike testing applies sudden, large increases or decreases in load to observe whether the system remains stable and recovers.",
    ),
    (
        ("endurance testing", "soak testing"),
        "Endurance (soak) testing runs a sustained workload for a long period to detect leaks, resource growth, degradation, or instability.",
    ),
    (
        ("tps", "transactions per second"),
        "TPS is the number of completed transactions per second. Throughput is a broader measure of completed work or transferred data per time unit; in transaction reports they are often close but are not always identical.",
    ),
    (
        ("little's law", "littles law"),
        "Little's Law is L = lambda x W: concurrent items in a system equal arrival throughput multiplied by average time in the system. For example, 100 TPS with 2 seconds average time gives 200 concurrent requests, subject to consistent units and steady-state assumptions.",
    ),
    (
        ("percentile", "95th"),
        "A percentile shows the value below which a percentage of observations fall. The 95th percentile means 95% of observations are below that value; it does not mean 95% of all values are equal to or below the average.",
    ),
    (
        ("pacing",),
        "Pacing controls the start interval between iterations. If 600 iterations are required in 1 hour, iteration pacing is 3600 / 600 = 6 seconds plus or minus think-time/workflow considerations.",
    ),
    (
        ("think time",),
        "Think time represents simulated user delay between actions. It should reflect realistic behavior and is not always simply removed or fixed; workload calculations must account for pacing and iteration duration.",
    ),
    (
        ("apdex",),
        "Apdex summarizes user satisfaction by categorizing response times as satisfied, tolerating, or frustrated, using an application-defined threshold T.",
    ),
]


def curated_answer(question: str) -> str | None:
    normalized = re.sub(
        r"[^a-z0-9%]+", " ", question.lower().replace("'", "").replace("’", "")
    ).strip()
    normalized = re.sub(r"\s+", " ", normalized)
    for phrases, answer in _ANSWERS:
        if any(phrase in normalized for phrase in phrases):
            return answer
    return None
