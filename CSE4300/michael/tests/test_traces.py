"""Tests for the trace loader and the matrix-multiplication trace generator."""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

from gen_matmul_trace import ELEM, VARIANTS, _layout, make_inputs, matmul, reference
from pagesim.traces import load_accesses, load_trace, save_accesses


class TraceIO(unittest.TestCase):
    def test_round_trip_plain_and_gzip(self):
        accesses = [("R", 0x1000), ("W", 0x1ff8), ("R", 0x2000)]
        with tempfile.TemporaryDirectory() as d:
            for name in ("t.txt", "t.txt.gz"):
                path = os.path.join(d, name)
                save_accesses(path, accesses)
                self.assertEqual(load_accesses(path), accesses)

    def test_page_numbers_use_page_size(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.txt")
            save_accesses(path, [("R", 0), ("R", 4095), ("R", 4096), ("W", 8192)])
            self.assertEqual(load_trace(path, 4096), [0, 0, 1, 2])
            self.assertEqual(load_trace(path, 2048), [0, 1, 2, 4])

    def test_accepts_bare_addresses_comments_and_blank_lines(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.txt")
            with open(path, "w") as fh:
                fh.write("# a comment\n\n0x2000\n8192  # decimal\nr 0x3000\n")
            self.assertEqual(load_trace(path, 4096), [2, 2, 3])


class MatmulTraces(unittest.TestCase):
    N, TILE = 12, 4

    def setUp(self):
        self.a, self.b = make_inputs(self.N, seed=3)
        self.expected = reference(self.a, self.b)

    def test_every_variant_computes_the_correct_product(self):
        for v in VARIANTS:
            c, _ = matmul(v, self.a, self.b, self.TILE)
            self.assertEqual(c, self.expected, v)

    def test_addresses_stay_inside_the_three_matrices(self):
        base_a, base_b, base_c = _layout(self.N)
        ends = {base_a: base_a + self.N * self.N * ELEM,
                base_b: base_b + self.N * self.N * ELEM,
                base_c: base_c + self.N * self.N * ELEM}
        for v in VARIANTS:
            _, acc = matmul(v, self.a, self.b, self.TILE)
            for _, addr in acc:
                self.assertTrue(any(b <= addr < e for b, e in ends.items()), (v, hex(addr)))
                self.assertEqual(addr % ELEM, 0)

    def test_ijk_access_counts(self):
        n = self.N
        _, acc = matmul("ijk", self.a, self.b)
        self.assertEqual(sum(1 for op, _ in acc if op == "R"), 2 * n ** 3)
        self.assertEqual(sum(1 for op, _ in acc if op == "W"), n * n)

    def test_tiled_reorders_ikj_accesses(self):
        """Tiling changes order, not the B/C work. A[i][k] is re-read once per
        column block (N/TILE times) instead of once, as in the real loop nest."""
        from collections import Counter
        base_a, _, _ = _layout(self.N)
        a_end = base_a + self.N * self.N * ELEM

        def split(acc):
            a_part = Counter(x for x in acc if base_a <= x[1] < a_end)
            rest = Counter(x for x in acc if not base_a <= x[1] < a_end)
            return a_part, rest

        _, ikj = matmul("ikj", self.a, self.b)
        _, tiled = matmul("tiled", self.a, self.b, self.TILE)
        ikj_a, ikj_rest = split(ikj)
        tiled_a, tiled_rest = split(tiled)
        self.assertEqual(ikj_rest, tiled_rest)           # B and C: identical multiset
        blocks = self.N // self.TILE
        self.assertEqual(tiled_a, Counter({k: v * blocks for k, v in ikj_a.items()}))
        self.assertNotEqual(ikj, tiled)                   # but a different order


if __name__ == "__main__":
    unittest.main()
