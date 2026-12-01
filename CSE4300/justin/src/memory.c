#include <string.h>
#include "memory.h"

void mem_init(Memory *m, int nframes) {
    memset(m, 0, sizeof(*m));
    m->nframes = nframes;
    for (int i = 0; i < nframes; i++) {
        m->frames[i] = EMPTY;
        m->last_used[i] = -1;
    }
}

int mem_find_page(const Memory *m, int page) {
    for (int i = 0; i < m->nframes; i++)
        if (m->frames[i] == page) return i;
    return -1;
}

int mem_find_empty(const Memory *m) {
    return mem_find_page(m, EMPTY);
}
