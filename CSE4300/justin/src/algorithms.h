#ifndef ALGORITHMS_H
#define ALGORITHMS_H

#include "memory.h"

typedef enum { ALG_FIFO, ALG_LRU, ALG_OPT, ALG_CLOCK, ALG_COUNT } Algorithm;

/* Name lookups (defined in simulator.c). */
const char *alg_name(Algorithm alg);
int         alg_from_string(const char *s);  /* Algorithm or -1 */

/*
 * Victim selection. Each is called only when every frame is full and
 * returns the index of the frame to evict.
 */
int victim_fifo(Memory *m);                                     /* fifo.c  */
int victim_lru(Memory *m);                                      /* lru.c   */
int victim_opt(Memory *m, const int *refs, int nrefs, int now); /* opt.c   */
int victim_clock(Memory *m);                                    /* clock.c */

#endif
