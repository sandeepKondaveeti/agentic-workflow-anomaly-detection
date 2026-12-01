import unittest
from detector import Trace, TraceDetector


class DetectorTests(unittest.TestCase):
    def setUp(self):
        self.steps = ("plan", "retrieve", "validate")
        self.model = TraceDetector().fit([
            Trace("routing", "1", self.steps, 500 + i, True)
            for i in range(30)
        ])

    def test_normal(self):
        self.assertEqual(self.model.score(Trace("routing", "1", self.steps, 510, True))["status"], "normal")

    def test_loop(self):
        trace = Trace("routing", "1", ("plan", "retrieve") * 8, 510, True)
        self.assertEqual(self.model.score(trace)["status"], "flagged")

    def test_new_version_abstains(self):
        trace = Trace("routing", "2", self.steps, 510, True)
        self.assertEqual(self.model.score(trace)["status"], "insufficient_baseline")

    def test_slow_execution(self):
        trace = Trace("routing", "1", self.steps, 3000, True)
        self.assertEqual(self.model.score(trace)["status"], "flagged")

    def test_failed_runs_do_not_train(self):
        detector = TraceDetector().fit([Trace("routing", "1", self.steps, 500, False)] * 30)
        self.assertEqual(detector.score(Trace("routing", "1", self.steps, 500, True))["status"], "insufficient_baseline")
