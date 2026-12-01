#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include "simulator.h"

static const char *ALG_NAMES[ALG_COUNT] = { "FIFO", "LRU", "OPT", "CLOCK" };

const char *alg_name(Algorithm alg) {
    return (alg >= 0 && alg < ALG_COUNT) ? ALG_NAMES[alg] : "?";
}

int alg_from_string(const char *s) {
    for (int i = 0; i < ALG_COUNT; i++) {
        const char *a = ALG_NAMES[i];
        const char *b = s;
        while (*a && *b && tolower((unsigned char)*a) == tolower((unsigned char)*b)) {
            a++; b++;
        }
        if (*a == '\0' && *b == '\0') return i;
    }
    return -1;
}

static void print_frames(const Memory *m, Algorithm alg) {
    printf("[");
    for (int i = 0; i < m->nframes; i++) {
        if (m->frames[i] == EMPTY) printf("  -");
        else                       printf("%3d", m->frames[i]);
        if (alg == ALG_CLOCK) {
            printf("%c", (m->frames[i] != EMPTY && m->ref_bit[i]) ? '*' : ' ');
            printf("%c", i == m->hand ? '<' : ' ');
        }
    }
    printf(" ]");
}

static int choose_victim(Algorithm alg, Memory *m,
                         const int *refs, int nrefs, int now) {
    switch (alg) {
    case ALG_FIFO:  return victim_fifo(m);
    case ALG_LRU:   return victim_lru(m);
    case ALG_OPT:   return victim_opt(m, refs, nrefs, now);
    case ALG_CLOCK: return victim_clock(m);
    default:        return 0;
    }
}

Result simulate(Algorithm alg, const int *refs, int nrefs,
                int nframes, int verbose) {
    Memory m;
    Result r = {0, 0};
    mem_init(&m, nframes);

    if (verbose) {
        printf("\n=== %s with %d frame%s ===\n", alg_name(alg), nframes,
               nframes == 1 ? "" : "s");
        if (alg == ALG_CLOCK)
            printf("(* = reference bit set, < = clock hand)\n");
        printf("%5s %5s  %-*s %s\n", "Step", "Page",
               nframes * (alg == ALG_CLOCK ? 5 : 3) + 2, "Frames", "Result");
    }

    for (int t = 0; t < nrefs; t++) {
        int page = refs[t];
        int idx = mem_find_page(&m, page);
        int hit = (idx >= 0);
        int evicted = EMPTY;

        if (hit) {
            r.hits++;
        } else {
            r.faults++;
            idx = mem_find_empty(&m);
            if (idx < 0) {
                idx = choose_victim(alg, &m, refs, nrefs, t);
                evicted = m.frames[idx];
            } else if (alg == ALG_CLOCK) {
                m.hand = (idx + 1) % m.nframes;   /* hand passes new frame */
            }
            m.frames[idx] = page;
        }
        m.last_used[idx] = t;
        m.ref_bit[idx] = 1;

        if (verbose) {
            printf("%5d %5d  ", t + 1, page);
            print_frames(&m, alg);
            if (hit)                   printf("  hit\n");
            else if (evicted != EMPTY) printf("  FAULT (evicted %d)\n", evicted);
            else                       printf("  FAULT\n");
        }
    }
    return r;
}
