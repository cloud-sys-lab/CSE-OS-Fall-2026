"""
Usage:  python3 experiments/run_experiments.py
Output: experiments/results/results.csv, hit_rate_by_workload.png,
        belady_anomaly.png, summary.txt
"""

import csv
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from pagesim.policies import run, summarize, amat

POLICIES = ["FIFO", "Random", "LRU", "Clock", "ARC", "MIN"]
SIZES = list(range(10, 201, 10))
TRACE_LEN = 10_000
SEED = 2026
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")


# ---------------------------------------------------------------- workloads
def uniform_random(n_pages=200, length=TRACE_LEN, seed=SEED):
    """No locality at all: every page equally likely."""
    rng = random.Random(seed)
    return [rng.randrange(n_pages) for _ in range(length)]


def hot_cold(n_pages=200, hot_frac=0.2, hot_prob=0.8, length=TRACE_LEN, seed=SEED):
    """80/20 workload: 80% of references go to 20% of the pages."""
    rng = random.Random(seed)
    hot = int(n_pages * hot_frac)
    return [rng.randrange(hot) if rng.random() < hot_prob else rng.randrange(hot, n_pages)
            for _ in range(length)]


def looping(loop_pages=100, length=TRACE_LEN):
    """Cyclic sweep 0..99, 0..99, ... (worst case for LRU/FIFO when cache < loop)."""
    return [i % loop_pages for i in range(length)]


def scan_plus_hot(hot_pages=20, scan_pages=2000, length=TRACE_LEN, seed=SEED):
    """A small hot set re-used constantly while a long one-time scan streams by.

    Models e.g. a database scan or file copy polluting the cache.
    """
    rng = random.Random(seed)
    trace, scan_ptr = [], 0
    while len(trace) < length:
        if rng.random() < 0.5:
            trace.append(rng.randrange(hot_pages))
        else:
            trace.append(hot_pages + scan_ptr % scan_pages)
            scan_ptr += 1
    return trace


WORKLOADS = {
    "Uniform random (200 pages)": uniform_random(),
    "80/20 hot-cold (200 pages)": hot_cold(),
    "Loop over 100 pages": looping(),
    "Hot set + one-time scan": scan_plus_hot(),
}

BELADY_TRACE = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]


# ------------------------------------------------------------------ running
def sweep():
    rows = []
    for wname, trace in WORKLOADS.items():
        for pol in POLICIES:
            for cap in SIZES:
                h, f, rate = summarize(run(pol, trace, cap))
                rows.append({"workload": wname, "policy": pol, "frames": cap,
                             "hits": h, "faults": f, "hit_rate": round(rate, 4),
                             "amat_us": round(amat(rate) / 1e3, 3)})
    return rows


def write_csv(rows):
    with open(os.path.join(OUT, "results.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def write_summary(rows, cap=50):
    lines = [f"Hit rate (%) at {cap} frames, trace length {TRACE_LEN}", ""]
    header = f"{'workload':32s}" + "".join(f"{p:>9s}" for p in POLICIES)
    lines.append(header)
    for wname in WORKLOADS:
        cells = []
        for pol in POLICIES:
            r = next(x for x in rows if x["workload"] == wname
                     and x["policy"] == pol and x["frames"] == cap)
            cells.append(f"{100 * r['hit_rate']:9.1f}")
        lines.append(f"{wname:32s}" + "".join(cells))
    lines += ["", "Belady trace 1,2,3,4,1,2,5,1,2,3,4,5 - page faults by frame count", ""]
    lines.append(f"{'frames':8s}" + "".join(f"{p:>8s}" for p in ("FIFO", "LRU", "MIN")))
    for n in range(1, 8):
        cells = [summarize(run(p, BELADY_TRACE, n))[1] for p in ("FIFO", "LRU", "MIN")]
        lines.append(f"{n:<8d}" + "".join(f"{c:8d}" for c in cells))
    text = "\n".join(lines)
    with open(os.path.join(OUT, "summary.txt"), "w") as fh:
        fh.write(text + "\n")
    print(text)


# ------------------------------------------------------------------- charts
# Categorical slots 1-5 of the validated reference palette (light mode), in
# fixed order; color follows the policy, never its rank. MIN is the offline
# reference, drawn dashed in the primary ink color.
COLORS = {"FIFO": "#257de0", "Random": "#f47230", "LRU": "#00b894",
          "Clock": "#f2a600", "ARC": "#ee7fac", "MIN": "#191919"}
INK, INK2, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


def style(ax):
    ax.set_facecolor("white")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(BASE)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK2, labelsize=9)


def line_kwargs(pol):
    if pol == "MIN":
        return dict(color=COLORS[pol], linestyle=(0, (5, 3)), linewidth=1.8, label="MIN (optimal)")
    return dict(color=COLORS[pol], linewidth=2, label=pol)


def chart_hit_rates(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5), facecolor="white", sharey=True)
    for ax, wname in zip(axes.flat, WORKLOADS):
        style(ax)
        for pol in POLICIES:
            pts = [r for r in rows if r["workload"] == wname and r["policy"] == pol]
            ax.plot([r["frames"] for r in pts], [100 * r["hit_rate"] for r in pts],
                    **line_kwargs(pol))
        ax.set_title(wname, loc="left", fontsize=11, color=INK, fontweight="bold")
        ax.set_ylim(0, 102)
    for ax in axes[1]:
        ax.set_xlabel("Physical frames (cache size)", color=INK2, fontsize=9)
    for ax in axes[:, 0]:
        ax.set_ylabel("Hit rate (%)", color=INK2, fontsize=9)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=6, frameon=False,
               fontsize=10, labelcolor=INK2)
    fig.suptitle("Page replacement hit rate vs. memory size", x=0.06, ha="left",
                 fontsize=14, color=INK, fontweight="bold")
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    fig.savefig(os.path.join(OUT, "hit_rate_by_workload.png"), dpi=170, facecolor="white")
    plt.close(fig)


def chart_belady():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    frames = list(range(1, 8))
    fig, ax = plt.subplots(figsize=(7.5, 4.6), facecolor="white")
    style(ax)
    for pol in ("FIFO", "LRU", "MIN"):
        faults = [summarize(run(pol, BELADY_TRACE, n))[1] for n in frames]
        kw = line_kwargs(pol)
        ax.plot(frames, faults, marker="o", markersize=7, markeredgecolor="white",
                markeredgewidth=1.5, **kw)
    f3 = summarize(run("FIFO", BELADY_TRACE, 3))[1]
    f4 = summarize(run("FIFO", BELADY_TRACE, 4))[1]
    ax.annotate(f"FIFO: {f3} faults at 3 frames,\n{f4} at 4 frames", xy=(4, f4),
                xytext=(4.6, f4 + 0.6), fontsize=9, color=INK2,
                arrowprops=dict(arrowstyle="-", color=BASE))
    ax.set_xlabel("Physical frames", color=INK2, fontsize=9)
    ax.set_ylabel("Page faults (12 references)", color=INK2, fontsize=9)
    ax.set_ylim(0, 13)
    ax.set_title("Belady's anomaly: more frames, more FIFO faults", loc="left",
                 fontsize=12, color=INK, fontweight="bold")
    ax.legend(frameon=False, labelcolor=INK2, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "belady_anomaly.png"), dpi=170, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    rows = sweep()
    write_csv(rows)
    write_summary(rows)
    chart_hit_rates(rows)
    chart_belady()
    print("\nWrote experiments/results/ (csv, summary, 2 charts)")
