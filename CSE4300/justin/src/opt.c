#include "algorithms.h"

/* OPT: evict the page whose next use is farthest in the future (or never). */
int victim_opt(Memory *m, const int *refs, int nrefs, int now) {
    int v = 0;
    int farthest = -1;
    for (int i = 0; i < m->nframes; i++) {
        int next = nrefs;                     /* "never used again" */
        for (int j = now + 1; j < nrefs; j++) {
            if (refs[j] == m->frames[i]) { next = j; break; }
        }
        if (next > farthest) { farthest = next; v = i; }
        if (next == nrefs) break;             /* can't beat "never" */
    }
    return v;
}
