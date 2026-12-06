"""Tests for the command line (src/pagesim/__main__.py)."""

import contextlib
import io
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from pagesim.__main__ import main
from pagesim.traces import save_accesses

BELADY = "1,2,3,4,1,2,5,1,2,3,4,5"


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = main(list(argv))
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def row(text, frames, policy):
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 6 and parts[0] == str(frames) and parts[1] == policy:
            return parts
    raise AssertionError(f"no row for {frames} frames / {policy}:\n{text}")


class CommandLine(unittest.TestCase):
    def test_belady_numbers_on_a_page_list(self):
        code, out, _ = run_cli("--pages", BELADY, "--frames", "3,4", "--policy", "FIFO,LRU,MIN")
        self.assertEqual(code, 0)
        self.assertEqual(row(out, 3, "FIFO")[3], "9")     # faults column
        self.assertEqual(row(out, 4, "FIFO")[3], "10")
        self.assertEqual(row(out, 4, "LRU")[3], "8")
        self.assertEqual(row(out, 3, "MIN")[2], "5")      # hits column: 12 refs - 7 faults

    def test_policy_names_are_case_insensitive_and_default_is_all(self):
        _, out, _ = run_cli("--pages", BELADY, "--frames", "3", "--policy", "lru")
        self.assertIn("LRU", out)
        self.assertNotIn("FIFO", out)
        _, out, _ = run_cli("--pages", BELADY, "--frames", "3")
        for name in ("FIFO", "Random", "LRU", "Clock", "ARC", "MIN"):
            self.assertIn(name, out)

    def test_reads_a_trace_file_and_applies_the_page_size(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.txt.gz")
            save_accesses(path, [("R", 0), ("R", 600), ("W", 1200), ("R", 0)])
            _, out, _ = run_cli("--trace", path, "--page-size", "512", "--frames", "3", "--policy", "LRU")
        self.assertIn("4 accesses, 3 distinct pages", out)
        self.assertEqual(row(out, 3, "LRU")[2:4], ["1", "3"])   # 1 hit, 3 faults

    def test_bad_input_exits_with_an_error_message(self):
        for argv in (["--pages", BELADY, "--policy", "bogus"],
                     ["--pages", "1,x,3"],
                     ["--pages", BELADY, "--frames", "0"],
                     ["--trace", "/no/such/file.txt"],
                     []):
            code, _, err = run_cli(*argv)
            self.assertEqual(code, 2, argv)
            self.assertTrue(err.strip(), argv)


if __name__ == "__main__":
    unittest.main()
