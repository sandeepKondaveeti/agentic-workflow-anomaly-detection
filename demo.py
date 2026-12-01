from detector import Trace, TraceDetector

steps = ("plan", "retrieve", "validate")
baseline = [Trace("routing", "1", steps, 500 + i, True) for i in range(30)]
detector = TraceDetector().fit(baseline)

if __name__ == "__main__":
    for name, trace in [
        ("healthy", Trace("routing", "1", steps, 510, True)),
        ("loop", Trace("routing", "1", ("plan", "retrieve") * 8, 900, True)),
        ("slow", Trace("routing", "1", steps, 3000, True)),
        ("new version", Trace("routing", "2", steps, 510, True)),
    ]:
        print(name, detector.score(trace))
