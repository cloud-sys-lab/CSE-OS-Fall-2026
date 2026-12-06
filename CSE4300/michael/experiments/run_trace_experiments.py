"""
Usage:  python3 scripts/gen_matmul_trace.py && python3 experiments/run_trace_experiments.py
Output: experiments/results/trace_results.csv, trace_summary.txt, matmul_traces.png
"""

import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from pagesim.policies import run, summarize
from pagesim.traces import load_trace
from run_experiments import COLORS, INK, INK2, style, line_kwargs

PAGE_SIZE = 512
POLICIES = ["FIFO", "Random", "LRU", "Clock", "ARC", "MIN"]
SIZES = list(range(8, 113, 8))
VARIANTS = [("ijk", "ijk loop order (B walked down columns)"),
            ("ikj", "ikj loop order (rows only)"),
            ("tiled", "Tiled ikj (16 x 16 blocks)")]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "results")
OVERLAP_WIDTH = {"LRU": 5.5, "Clock": 3.6, "ARC": 1.8}


def main():
    rows, pages_touched = [], {}
    for key, _ in VARIANTS:
        trace = load_trace(os.path.join(ROOT, "traces", f"matmul_{key}.txt.gz"), PAGE_SIZE)
        pages_touched[key] = (len(trace), len(set(trace)))
        for pol in POLICIES:
            for cap in SIZES:
                h, f, rate = summarize(run(pol, trace, cap))
                rows.append({"variant": key, "policy": pol, "frames": cap,
                             "hits": h, "faults": f, "hit_rate": round(rate, 4)})

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "trace_results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    def get(v, p, f):
        return next(r for r in rows if r["variant"] == v and r["policy"] == p
                    and r["frames"] == f)

    lines = [f"Matrix multiplication traces, {PAGE_SIZE}-byte pages", ""]
    for key, _ in VARIANTS:
        n, d = pages_touched[key]
        lines.append(f"{key}: {n:,} accesses, {d} distinct pages")
    for cap in (24, 48, 80):
        lines += ["", f"Page faults at {cap} frames", f"{'variant':8s}" +
                  "".join(f"{p:>9s}" for p in POLICIES)]
        for key, _ in VARIANTS:
            lines.append(f"{key:8s}" + "".join(f"{get(key, p, cap)['faults']:9d}"
                                                for p in POLICIES))
    text = "\n".join(lines)
    with open(os.path.join(OUT, "trace_summary.txt"), "w") as fh:
        fh.write(text + "\n")
    print(text)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), facecolor="white", sharey=True)
    for ax, (key, title) in zip(axes, VARIANTS):
        style(ax)
        for pol in POLICIES:
            pts = [r for r in rows if r["variant"] == key and r["policy"] == pol]
            kw = line_kwargs(pol)
            # LRU, Clock and ARC often tie exactly; stack them as wide-to-thin
            # so every line stays visible where they overlap.
            if pol in OVERLAP_WIDTH:
                kw["linewidth"] = OVERLAP_WIDTH[pol]
                kw["zorder"] = 10 - OVERLAP_WIDTH[pol]
            ax.plot([r["frames"] for r in pts], [r["faults"] for r in pts], **kw)
        ax.set_yscale("log")
        ax.set_title(title, loc="left", fontsize=10.5, color=INK, fontweight="bold")
        ax.set_xlabel("Physical frames", color=INK2, fontsize=9)
    axes[0].set_ylabel("Page faults (log scale)", color=INK2, fontsize=9)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=6, frameon=False, fontsize=10, labelcolor=INK2)
    fig.suptitle("Matrix multiplication (48 x 48): page faults vs. memory size", x=0.04, ha="left",
                 fontsize=13, color=INK, fontweight="bold")
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    fig.savefig(os.path.join(OUT, "matmul_traces.png"), dpi=170, facecolor="white")
    print("\nWrote experiments/results/trace_results.csv, trace_summary.txt, matmul_traces.png")


if __name__ == "__main__":
    main()
