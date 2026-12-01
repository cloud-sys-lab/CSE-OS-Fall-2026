#ifndef INPUT_H
#define INPUT_H

#define MAX_REFS 10000

/* Parse integers out of a string like "7 0 1 2" or "7,0,1,2".
 * Returns the number of values stored in refs (at most max). */
int parse_refs(const char *s, int *refs, int max);

/* Read a whitespace/comma-separated reference string from a file.
 * Returns the count read, or -1 if the file can't be opened. */
int read_refs_file(const char *path, int *refs, int max);

/* Fill refs with n random pages in [0, max_page]. */
void random_refs(int *refs, int n, int max_page, unsigned seed);

#endif
