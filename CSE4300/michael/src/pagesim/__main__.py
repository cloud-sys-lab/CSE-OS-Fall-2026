import argparse
import os
import sys

if __package__ in (None, ""):          # run as `python src/pagesim`
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pagesim.policies import ONLINE_POLICIES, amat, run, summarize
from pagesim.traces import load_trace

ALL_POLICIES = list(ONLINE_POLICIES) + ["MIN"]


def _csv_ints(text):
    try:
        values = [int(x) for x in text.split(",") if x.strip()]
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected comma-separated integers, got {text!r}")
    if not values:
        raise argparse.ArgumentTypeError("expected at least one integer")
    return values


def _policies(text):
    by_lower = {p.lower(): p for p in ALL_POLICIES}
    names = []
    for raw in text.split(","):
        key = raw.strip().lower()
        if key not in by_lower:
            raise argparse.ArgumentTypeError(
                f"unknown policy {raw!r}; choose from {', '.join(ALL_POLICIES)}")
        names.append(by_lower[key])
    return names


def build_parser():
    ap = argparse.ArgumentParser(prog="pagesim", description=__doc__.split("\n\n")[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--trace", help="trace file (R/W <address> lines, .txt or .txt.gz)")
    src.add_argument("--pages", type=_csv_ints, help="page numbers, e.g. 1,2,3,1,4")
    ap.add_argument("--page-size", type=int, default=4096,
                    help="bytes per page when reading a trace file (default 4096)")
    ap.add_argument("--frames", type=_csv_ints, default=[3, 4, 8],
                    help="comma-separated memory sizes in frames (default 3,4,8)")
    ap.add_argument("--policy", type=_policies, default=ALL_POLICIES,
                    help="comma-separated policies (default: all of " + ", ".join(ALL_POLICIES) + ")")
    return ap


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    if args.page_size < 1 or any(f < 1 for f in args.frames):
        ap.error("--page-size and --frames must be positive")
    if args.trace:
        try:
            pages = load_trace(args.trace, args.page_size)
        except (OSError, ValueError) as exc:
            ap.error(f"cannot read trace {args.trace!r}: {exc}")
    else:
        pages = args.pages
    if not pages:
        ap.error("the trace is empty")

    print(f"{len(pages):,} accesses, {len(set(pages))} distinct pages")
    print(f"{'frames':>7} {'policy':<8} {'hits':>9} {'faults':>9} {'hit rate':>9} {'AMAT (us)':>11}")
    for frames in args.frames:
        for pol in args.policy:
            hits, faults, rate = summarize(run(pol, pages, frames))
            print(f"{frames:>7} {pol:<8} {hits:>9,} {faults:>9,} {100 * rate:>8.1f}% "
                  f"{amat(rate) / 1e3:>11.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
