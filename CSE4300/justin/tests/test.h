/* Tiny test helpers: no external framework needed. */
#ifndef TEST_H
#define TEST_H

#include <stdio.h>

extern int tests_run;
extern int tests_failed;

#define ASSERT_EQ(expected, actual) do {                                   \
        tests_run++;                                                       \
        int e_ = (expected), a_ = (actual);                                \
        if (e_ != a_) {                                                    \
            tests_failed++;                                                \
            printf("  FAIL %s:%d: %s == %s (expected %d, got %d)\n",       \
                   __FILE__, __LINE__, #expected, #actual, e_, a_);        \
        }                                                                  \
    } while (0)

#define RUN_TEST(fn) do {                                                  \
        int before_ = tests_failed;                                        \
        fn();                                                              \
        printf("%s %s\n", tests_failed == before_ ? "[PASS]" : "[FAIL]", #fn); \
    } while (0)

#endif
