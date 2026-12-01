#include "algorithms.h"

/* FIFO: evict the page that has been in memory the longest. */
int victim_fifo(Memory *m) {
    int v = m->fifo_next;
    m->fifo_next = (m->fifo_next + 1) % m->nframes;
    return v;
}
