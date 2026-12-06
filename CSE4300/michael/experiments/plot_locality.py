"""
Usage:  python3 scripts/gen_matmul_trace.py && python3 experiments/plot_locality.py
Output: experiments/results/matmul_locality.png
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

from pagesim.traces import load_trace
from run_experiments import INK, INK2, style

PAGE_SIZE = 512
N_ACCESSES = 8000
PANELS = [("ijk", "ijk: B is walked down a column"),
          ("ikj", "ikj: B and C are walked along rows"),
          ("tiled", "tiled: one 16 x 16 block at a time")]
MATRIX_COLORS = {"A": "#5b6b73", "B": "#ec4647", "C": "#6a4ce2"}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    traces = {k: load_trace(os.path.join(ROOT, "traces", f"matmul_{k}.txt.gz"), PAGE_SIZE)
              for k, _ in PANELS}
    base = min(min(t) for t in traces.values())
    pages_per_matrix = 40            # each 48 x 48 matrix is padded to 40 pages of 512 bytes
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.4), facecolor="white", sharey=True)
    for ax, (key, title) in zip(axes, PANELS):
        style(ax)
        pages = [p - base for p in traces[key][:N_ACCESSES]]
        for i, name in enumerate("ABC"):
            lo, hi = i * pages_per_matrix, (i + 1) * pages_per_matrix
            xs = [x for x, p in enumerate(pages) if lo <= p < hi]
            ys = [pages[x] for x in xs]
            ax.scatter(xs, ys, s=2.5, color=MATRIX_COLORS[name], label=f"matrix {name}", linewidths=0)
        ax.set_title(title, loc="left", fontsize=10.5, color=INK, fontweight="bold")
        ax.set_xlabel(f"Access number (first {N_ACCESSES:,})", color=INK2, fontsize=9)
    axes[0].set_ylabel("Page number (from start of A)", color=INK2, fontsize=9)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=10, labelcolor=INK2, markerscale=5)
    fig.suptitle("Which page each access touches", x=0.04, ha="left", fontsize=13,
                 color=INK, fontweight="bold")
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    out = os.path.join(HERE, "results", "matmul_locality.png")
    fig.savefig(out, dpi=170, facecolor="white")
    print("wrote experiments/results/matmul_locality.png")


if __name__ == "__main__":
    main()
