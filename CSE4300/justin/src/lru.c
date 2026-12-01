#include "algorithms.h"

/* LRU: evict the page whose last access is the oldest. */
int victim_lru(Memory *m) {
    int v = 0;
    for (int i = 1; i < m->nframes; i++)
        if (m->last_used[i] < m->last_used[v]) v = i;
    return v;
}
