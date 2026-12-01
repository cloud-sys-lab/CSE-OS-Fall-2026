#ifndef SIMULATOR_H
#define SIMULATOR_H

#include "algorithms.h"

typedef struct {
    int faults;
    int hits;
} Result;

/*
 * Run one algorithm over a reference string with the given number of
 * frames. 
 */
Result simulate(Algorithm alg, const int *refs, int nrefs,
                int nframes, int verbose);

#endif
