#include <stdio.h>
#include <stdlib.h>
#include <ctype.h>
#include "input.h"

int parse_refs(const char *s, int *refs, int max) {
    int n = 0;
    const char *p = s;
    while (*p && n < max) {
        while (*p && !isdigit((unsigned char)*p)) p++;
        if (!*p) break;
        char *end;
        refs[n++] = (int)strtol(p, &end, 10);
        p = end;
    }
    return n;
}

int read_refs_file(const char *path, int *refs, int max) {
    FILE *fp = fopen(path, "r");
    if (!fp) { perror(path); return -1; }

    char line[4096];
    int n = 0;
    while (n < max && fgets(line, sizeof(line), fp))
        n += parse_refs(line, refs + n, max - n);

    fclose(fp);
    return n;
}

void random_refs(int *refs, int n, int max_page, unsigned seed) {
    srand(seed);
    for (int i = 0; i < n; i++) refs[i] = rand() % (max_page + 1);
}
