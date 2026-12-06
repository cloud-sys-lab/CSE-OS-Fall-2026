"""
Usage:  python3 scripts/gen_matmul_trace.py [N] [TILE]     (defaults: N=48, TILE=16)
Output: traces/matmul_<variant>.txt.gz (in the project root)
"""

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from pagesim.traces import save_accesses

ELEM = 8                      # bytes per double
PAGE_ALIGN = 4096
BASE_A = 0x10000000


def _layout(n):
    size = -(-(n * n * ELEM) // PAGE_ALIGN) * PAGE_ALIGN   # round up to page boundary
    return BASE_A, BASE_A + size, BASE_A + 2 * size


def make_inputs(n, seed=1):
    rng = random.Random(seed)
    a = [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]
    b = [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]
    return a, b


def reference(a, b):
    n = len(a)
    return [[sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def matmul(variant, a, b, tile=16):
    """Run the multiply; return (C, accesses) with accesses = [(op, address), ...]."""
    n = len(a)
    base_a, base_b, base_c = _layout(n)
    c = [[0] * n for _ in range(n)]
    acc = []
    rec = acc.append

    def addr(base, i, j):
        return base + (i * n + j) * ELEM

    if variant == "ijk":
        for i in range(n):
            for j in range(n):
                s = 0
                for k in range(n):
                    rec(("R", addr(base_a, i, k)))
                    rec(("R", addr(base_b, k, j)))
                    s += a[i][k] * b[k][j]
                c[i][j] = s
                rec(("W", addr(base_c, i, j)))
    elif variant == "ikj":
        for i in range(n):
            for k in range(n):
                rec(("R", addr(base_a, i, k)))
                aik = a[i][k]
                for j in range(n):
                    rec(("R", addr(base_b, k, j)))
                    rec(("R", addr(base_c, i, j)))
                    c[i][j] += aik * b[k][j]
                    rec(("W", addr(base_c, i, j)))
    elif variant == "tiled":
        for ii in range(0, n, tile):
            for kk in range(0, n, tile):
                for jj in range(0, n, tile):
                    for i in range(ii, min(ii + tile, n)):
                        for k in range(kk, min(kk + tile, n)):
                            rec(("R", addr(base_a, i, k)))
                            aik = a[i][k]
                            for j in range(jj, min(jj + tile, n)):
                                rec(("R", addr(base_b, k, j)))
                                rec(("R", addr(base_c, i, j)))
                                c[i][j] += aik * b[k][j]
                                rec(("W", addr(base_c, i, j)))
    else:
        raise ValueError(f"unknown variant {variant!r}")
    return c, acc


VARIANTS = ("ijk", "ikj", "tiled")


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 48
    tile = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    a, b = make_inputs(n)
    expected = reference(a, b)
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "traces")
    os.makedirs(out_dir, exist_ok=True)
    for v in VARIANTS:
        c, accesses = matmul(v, a, b, tile)
        assert c == expected, f"{v}: wrong product"
        path = os.path.join(out_dir, f"matmul_{v}.txt.gz")
        save_accesses(path, accesses)
        print(f"{v:6s} {len(accesses):>9,d} accesses -> traces/matmul_{v}.txt.gz (product verified)")
