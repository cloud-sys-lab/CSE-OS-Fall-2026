#include "algorithms.h"

/*
 * CLOCK (second chance): sweep the hand around the frames. A frame with
 * its reference bit set gets a second chance (bit cleared, hand moves on);
 * the first frame found with bit 0 is evicted.
 */
int victim_clock(Memory *m) {
    for (;;) {
        if (m->ref_bit[m->hand] == 0) {
            int v = m->hand;
            m->hand = (m->hand + 1) % m->nframes;
            return v;
        }
        m->ref_bit[m->hand] = 0;
        m->hand = (m->hand + 1) % m->nframes;
    }
}
