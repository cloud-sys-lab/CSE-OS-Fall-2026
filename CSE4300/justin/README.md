# pagesim: Page Replacement Simulator

Simulates FIFO, LRU, Optimal (OPT), and Clock (second chance) page replacement and compares their page faults.

## Compiling

You need `gcc`. On Windows, install it through MinGW-w64 or MSYS2 and make sure `gcc --version` works in your terminal. Run these commands from the `pagesim` folder (the one that holds `src` and `tests`).

**Build the simulator:**

```
gcc -Wall -Wextra -std=c11 -O2 -o pagesim src/main.c src/memory.c src/fifo.c src/lru.c src/opt.c src/clock.c src/simulator.c src/input.c
```

**Build and run the tests:**

```
gcc -Wall -Wextra -std=c11 -O2 -o run_tests tests/test_main.c src/memory.c src/fifo.c src/lru.c src/opt.c src/clock.c src/simulator.c src/input.c
```

On Windows, gcc adds `.exe` for you, so you get `pagesim.exe` and `run_tests.exe`.

| Terminal | Run the tests | Run the simulator |
|---|---|---|
| Command Prompt | `run_tests` | `pagesim -f 3 "1 2 3 4"` |
| PowerShell | `.\run_tests` | `.\pagesim -f 3 "1 2 3 4"` |
| Mac / Linux / Git Bash | `./run_tests` | `./pagesim -f 3 "1 2 3 4"` |

## Usage

The examples below use `pagesim`. In PowerShell or Bash, put `.\` or `./` in front.

```
pagesim -f 3 "7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1"   # compare all algorithms
pagesim -f 3 -a lru -v "1 2 3 4 1 2 5"                   # step-by-step trace
pagesim -f 4 -r 50 -m 9 -s 42                            # random reference string
pagesim -f 3 -i refs.txt                                 # read from a file
pagesim -b "1 2 3 4 1 2 5 1 2 3 4 5"                     # sweep 1-10 frames (Belady's anomaly)
```

Options:

| Flag | Meaning |
|---|---|
| `-f N` | number of physical frames (1-64) |
| `-a ALG` | `fifo`, `lru`, `opt`, `clock` or `all` (default `all`) |
| `-v` | print the frames at every step |
| `-r N` | generate a random reference string of length N |
| `-m N` | highest page number for random strings (default 9) |
| `-s N` | random seed (default: current time) |
| `-i FILE` | read the reference string from a file |
| `-b` | sweep 1 to 10 frames and print a fault table |
| `-h` | show help |

## Layout

```
src/
  memory.h/.c      frame table and lookup helpers
  algorithms.h     algorithm enum + victim-selection interface
  fifo.c           FIFO victim selection
  lru.c            LRU victim selection
  opt.c            Optimal victim selection
  clock.c          Clock / second-chance victim selection
  simulator.h/.c   main simulation loop and verbose trace output
  input.h/.c       reference string parsing (args, file, random)
  main.c           command-line interface, comparison table, frame sweep
tests/
  test.h           minimal ASSERT_EQ / RUN_TEST macros
  test_main.c      unit tests for each module
```

## Adding an algorithm

To add one (e.g. LFU):

1. Add it to the `Algorithm` enum in `algorithms.h` and to `ALG_NAMES` in `simulator.c`.
2. Write `victim_lfu()` in a new file, `src/lfu.c`.
3. Add a case for it in `choose_victim()` in `simulator.c`.
4. Add `src/lfu.c` to both gcc commands above.
