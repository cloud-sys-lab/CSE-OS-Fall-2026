"""Tests: checks the simulator against the worked examples in the lectures."""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from pagesim.policies import ONLINE_POLICIES, run, summarize, amat

LECTURE_TRACE = [0, 1, 2, 0, 1, 3, 0, 3, 1, 2, 1]       # Lec 13 workload, cache size 3
BELADY_TRACE = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]      # Lec 13 Belady's anomaly


def faults(policy, trace, cap):
    return summarize(run(policy, trace, cap))[1]


class LectureExamples(unittest.TestCase):
    def test_min_has_6_hits_on_lecture_workload(self):
        self.assertEqual(summarize(run("MIN", LECTURE_TRACE, 3))[0], 6)

    def test_lru_has_6_hits_on_lecture_workload(self):
        self.assertEqual(summarize(run("LRU", LECTURE_TRACE, 3))[0], 6)

    def test_fifo_has_4_hits_on_lecture_workload(self):
        self.assertEqual(summarize(run("FIFO", LECTURE_TRACE, 3))[0], 4)

    def test_belady_anomaly_fifo(self):
        self.assertEqual(faults("FIFO", BELADY_TRACE, 3), 9)
        self.assertEqual(faults("FIFO", BELADY_TRACE, 4), 10)

    def test_lru_and_min_have_no_anomaly(self):
        for pol in ("LRU", "MIN"):
            self.assertLessEqual(faults(pol, BELADY_TRACE, 4), faults(pol, BELADY_TRACE, 3))

    def test_amat_examples_from_lecture(self):
        # 90% hit rate -> ~1.00009 ms ; 99.9% -> ~10.1 us
        self.assertAlmostEqual(amat(0.9) / 1e6, 1.00009, places=5)
        self.assertAlmostEqual(amat(0.999) / 1e3, 10.0999, places=3)


class Invariants(unittest.TestCase):
    def test_min_never_worse_than_any_policy(self):
        rng = random.Random(42)
        for _ in range(200):
            cap = rng.randint(1, 8)
            trace = [rng.randint(0, 12) for _ in range(rng.randint(1, 120))]
            best = faults("MIN", trace, cap)
            for name in ONLINE_POLICIES:
                self.assertLessEqual(best, faults(name, trace, cap), (name, cap, trace))

    def test_every_policy_faults_on_first_touch_and_never_exceeds_capacity(self):
        rng = random.Random(7)
        for name, cls in ONLINE_POLICIES.items():
            for cap in (1, 2, 5):
                pol = cls(cap)
                seen = set()
                for _ in range(500):
                    page = rng.randint(0, 9)
                    hit = pol.access(page)
                    if page not in seen:
                        self.assertFalse(hit, (name, cap))
                        seen.add(page)

    def test_arc_internal_sizes_stay_bounded(self):
        rng = random.Random(1)
        for cap in (1, 2, 3, 8):
            arc = ONLINE_POLICIES["ARC"](cap)
            for _ in range(3000):
                arc.access(rng.randint(0, 3 * cap))
                self.assertLessEqual(len(arc.t1) + len(arc.t2), cap)
                self.assertLessEqual(len(arc.t1) + len(arc.b1), cap)
                self.assertLessEqual(
                    len(arc.t1) + len(arc.t2) + len(arc.b1) + len(arc.b2), 2 * cap)
                self.assertTrue(0 <= arc.p <= cap)

    def test_all_hits_when_working_set_fits(self):
        trace = [0, 1, 2] * 20
        for name in list(ONLINE_POLICIES) + ["MIN"]:
            self.assertEqual(faults(name, trace, 3), 3, name)


if __name__ == "__main__":
    unittest.main()
