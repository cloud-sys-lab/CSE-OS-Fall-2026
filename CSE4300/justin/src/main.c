/*
 * pagesim - Page Replacement Algorithm Simulator
 *
 * Usage:
 *   pagesim -f <frames> [-a fifo|lru|opt|clock|all] [-v] "<ref string>"
 *   pagesim -f <frames> -r <length> [-m <max page>] [-s <seed>] [options]
 *   pagesim -f <frames> -i <file> [options]
 *   pagesim -b [-r ... | -i ... | "<ref string>"]   (sweep frames 1..10)
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "simulator.h"
#include "input.h"

static void usage(const char *prog) {
    fprintf(stderr,
        "Usage:\n"
        "  %s -f <frames> [-a fifo|lru|opt|clock|all] [-v] \"<ref string>\"\n"
        "  %s -f <frames> -r <length> [-m <max page>] [-s <seed>] [options]\n"
        "  %s -f <frames> -i <file> [options]\n"
        "  %s -b [-r ... | -i ... | \"<ref string>\"]   (frame sweep 1..10)\n\n"
        "Options:\n"
        "  -f N    number of physical frames (1-%d)\n"
        "  -a ALG  algorithm to run (default: all)\n"
        "  -v      verbose: print frame contents at every step\n"
        "  -r N    generate a random reference string of length N\n"
        "  -m N    max page number for random strings (default 9)\n"
        "  -s N    random seed (default: time)\n"
        "  -i FILE read reference string from file\n"
        "  -b      sweep frame counts 1..10 and print a fault table\n",
        prog, prog, prog, prog, MAX_FRAMES);
}

static void run_sweep(const int *refs, int nrefs, const int *run) {
    printf("\n%-7s", "Frames");
    for (int a = 0; a < ALG_COUNT; a++)
        if (run[a]) printf("%8s", alg_name((Algorithm)a));
    printf("\n");

    int prev[ALG_COUNT] = {0};
    int belady[ALG_COUNT] = {0};
    for (int f = 1; f <= 10; f++) {
        printf("%-7d", f);
        for (int a = 0; a < ALG_COUNT; a++) {
            if (!run[a]) continue;
            Result r = simulate((Algorithm)a, refs, nrefs, f, 0);
            printf("%8d", r.faults);
            if (f > 1 && r.faults > prev[a] && !belady[a]) belady[a] = f;
            prev[a] = r.faults;
        }
        printf("\n");
    }
    for (int a = 0; a < ALG_COUNT; a++)
        if (run[a] && belady[a])
            printf("\nBelady's anomaly detected for %s: faults went UP "
                   "when frames increased to %d.\n",
                   alg_name((Algorithm)a), belady[a]);
}

static void run_compare(const int *refs, int nrefs, int nframes,
                        const int *run, int verbose) {
    Result results[ALG_COUNT];
    for (int a = 0; a < ALG_COUNT; a++)
        if (run[a])
            results[a] = simulate((Algorithm)a, refs, nrefs, nframes, verbose);

    printf("\n%-8s %8s %8s %10s\n", "Algo", "Faults", "Hits", "Hit rate");
    printf("--------------------------------------\n");
    for (int a = 0; a < ALG_COUNT; a++) {
        if (!run[a]) continue;
        printf("%-8s %8d %8d %9.1f%%\n", alg_name((Algorithm)a),
               results[a].faults, results[a].hits,
               100.0 * results[a].hits / nrefs);
    }
}

int main(int argc, char **argv) {
    int nframes = 0, verbose = 0, sweep = 0;
    int rand_len = 0, max_page = 9;
    unsigned seed = (unsigned)time(NULL);
    const char *infile = NULL;
    int run[ALG_COUNT] = {1, 1, 1, 1};
    static int refs[MAX_REFS];
    int nrefs = 0;

    /* Hand-written option parsing (no getopt, so it builds on Windows).
     * Anything that isn't a flag is treated as part of the reference string. */
    const char *ref_args[64];
    int nref_args = 0;

    for (int i = 1; i < argc; i++) {
        const char *arg = argv[i];
        if (arg[0] != '-' || arg[1] == '\0' || arg[2] != '\0') {
            if (nref_args < 64) ref_args[nref_args++] = arg;
            continue;
        }
        char flag = arg[1];

        /* flags that take no value */
        if (flag == 'v') { verbose = 1; continue; }
        if (flag == 'b') { sweep = 1; continue; }
        if (flag == 'h') { usage(argv[0]); return 0; }

        /* flags that take a value */
        if (strchr("farmsi", flag) == NULL) {
            fprintf(stderr, "Unknown option: %s\n\n", arg);
            usage(argv[0]);
            return 1;
        }
        if (i + 1 >= argc) {
            fprintf(stderr, "Option %s needs a value.\n\n", arg);
            usage(argv[0]);
            return 1;
        }
        const char *val = argv[++i];

        switch (flag) {
        case 'f': nframes = atoi(val); break;
        case 'a':
            if (strcmp(val, "all") != 0) {
                int a = alg_from_string(val);
                if (a < 0) {
                    fprintf(stderr, "Unknown algorithm: %s\n", val);
                    return 1;
                }
                memset(run, 0, sizeof(run));
                run[a] = 1;
            }
            break;
        case 'r': rand_len = atoi(val); break;
        case 'm': max_page = atoi(val); break;
        case 's': seed = (unsigned)strtoul(val, NULL, 10); break;
        case 'i': infile = val; break;
        }
    }

    /* ---- build the reference string ---- */
    if (infile) {
        nrefs = read_refs_file(infile, refs, MAX_REFS);
        if (nrefs < 0) return 1;
    } else if (rand_len > 0) {
        if (rand_len > MAX_REFS) rand_len = MAX_REFS;
        if (max_page < 0) max_page = 0;
        random_refs(refs, rand_len, max_page, seed);
        nrefs = rand_len;
        printf("Random reference string (seed %u):\n", seed);
    } else {
        for (int i = 0; i < nref_args && nrefs < MAX_REFS; i++)
            nrefs += parse_refs(ref_args[i], refs + nrefs, MAX_REFS - nrefs);
    }

    if (nrefs == 0) {
        fprintf(stderr, "Error: no reference string given.\n\n");
        usage(argv[0]);
        return 1;
    }
    if (!sweep && (nframes < 1 || nframes > MAX_FRAMES)) {
        fprintf(stderr, "Error: -f must be between 1 and %d.\n\n", MAX_FRAMES);
        usage(argv[0]);
        return 1;
    }

    printf("Reference string (%d refs): ", nrefs);
    for (int i = 0; i < nrefs; i++) printf("%d ", refs[i]);
    printf("\n");

    if (sweep) run_sweep(refs, nrefs, run);
    else       run_compare(refs, nrefs, nframes, run, verbose);
    return 0;
}
