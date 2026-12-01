#ifndef MEMORY_H
#define MEMORY_H

#define MAX_FRAMES 64
#define EMPTY      -1

/* Physical memory: a set of frames plus per-algorithm bookkeeping. */
typedef struct {
    int  frames[MAX_FRAMES];     /* page held in each frame (EMPTY if none) */
    int  nframes;
    int  fifo_next;              /* FIFO: next frame to evict (circular)    */
    long last_used[MAX_FRAMES];  /* LRU: time of last access per frame      */
    int  ref_bit[MAX_FRAMES];    /* CLOCK: reference bits                   */
    int  hand;                   /* CLOCK: clock hand position              */
} Memory;

void mem_init(Memory *m, int nframes);
int  mem_find_page(const Memory *m, int page);   /* frame index or -1 */
int  mem_find_empty(const Memory *m);            /* frame index or -1 */

#endif
