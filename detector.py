from collections import defaultdict
from dataclasses import dataclass
from statistics import median
from math import isfinite


@dataclass(frozen=True)
class Trace:
    workflow: str
    version: str
    steps: tuple[str, ...]
    duration_ms: float
    success: bool


def robust_score(value, samples, floor):
    center = median(samples)
    mad = median(abs(x - center) for x in samples)
    return (value - center) / max(1.4826 * mad, floor)


def transitions(steps):
    sequence = ("<start>",) + tuple(steps) + ("<end>",)
    return set(zip(sequence, sequence[1:]))


class TraceDetector:
    def __init__(self, min_samples=20, threshold=4.0):
        if min_samples < 2 or not isfinite(threshold) or threshold <= 0:
            raise ValueError("Invalid detector configuration")
        self.min_samples = min_samples
        self.threshold = threshold
        self.baselines = {}

    def fit(self, traces):
        grouped = defaultdict(list)
        for trace in traces:
            if trace.success and isfinite(trace.duration_ms) and trace.duration_ms >= 0:
                grouped[(trace.workflow, trace.version)].append(trace)
        self.baselines = {
            key: (
                [len(t.steps) for t in group],
                [t.duration_ms for t in group],
                set().union(*(transitions(t.steps) for t in group)),
            )
            for key, group in grouped.items() if len(group) >= self.min_samples
        }
        return self

    def score(self, trace):
        baseline = self.baselines.get((trace.workflow, trace.version))
        if baseline is None:
            return {"status": "insufficient_baseline", "signals": {}}
        if not isfinite(trace.duration_ms) or trace.duration_ms < 0:
            raise ValueError("Invalid trace duration")
        counts, durations, known = baseline
        signals = {
            "step_count": robust_score(len(trace.steps), counts, 1),
            "duration": robust_score(trace.duration_ms, durations, 50),
            "unseen_transitions": sorted(transitions(trace.steps) - known),
            "failed": not trace.success,
        }
        flagged = (abs(signals["step_count"]) >= self.threshold
                   or signals["duration"] >= self.threshold
                   or bool(signals["unseen_transitions"])
                   or signals["failed"])
        return {"status": "flagged" if flagged else "normal", "signals": signals}
