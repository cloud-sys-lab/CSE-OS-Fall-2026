
## Layout

```
src/pagesim/     the policies (policies.py), trace reader/writer (traces.py), command line (__main__.py)
tests/           unit tests (policies, traces, command line)
scripts/         gen_matmul_trace.py: runs a real matrix multiplication and records its memory accesses
experiments/     run_experiments.py, run_trace_experiments.py, plot_locality.py; output in results/
traces/          the recorded matrix-multiplication traces (gzip)
docs/            design document
slides/          presentation
```

## Setup

Python 3.8 or newer. Only the charts need an extra package:

```
pip install -r requirements.txt
```

## Run

From the project root (use `python3` on Mac or Linux, `python` or `py` on Windows):

```
python -m unittest discover tests            # 21 tests
python experiments/run_experiments.py        # synthetic workloads -> experiments/results/
python scripts/gen_matmul_trace.py           # record the matrix-multiplication traces -> traces/
python experiments/run_trace_experiments.py  # policies on those traces -> experiments/results/
python experiments/plot_locality.py          # which page each access touches
```

Try a single policy on your own input:

```
python src/pagesim --pages 1,2,3,4,1,2,5,1,2,3,4,5 --frames 3,4 --policy FIFO,LRU,MIN
python src/pagesim --trace traces/matmul_ijk.txt.gz --page-size 512 --frames 24,48
```

A trace file has one access per line, `R 0x10000040` or `W 0x10020a08` (a bare address also works), and can be gzipped.
