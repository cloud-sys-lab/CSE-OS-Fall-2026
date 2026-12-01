/*
 * Basic unit tests for pagesim.
 * Expected fault counts come from standard OS textbook examples
 * (Silberschatz, Operating System Concepts) and hand traces.
 */

#include "test.h"
#include "../src/memory.h"
#include "../src/simulator.h"
#include "../src/input.h"

int tests_run = 0;
int tests_failed = 0;

/* Classic textbook string: 20 references. */
static const int BOOK[] = {7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1};
static const int BOOK_N = 20;

/* Belady's anomaly string. */
static const int BELADY[] = {1,2,3,4,1,2,5,1,2,3,4,5};
static const int BELADY_N = 12;

#define FAULTS(alg, refs, n, f) (simulate((alg), (refs), (n), (f), 0).faults)

/* ---------- memory.c ---------- */

static void test_mem_init_empty(void) {
    Memory m;
    mem_init(&m, 4);
    ASSERT_EQ(4, m.nframes);
    for (int i = 0; i < 4; i++) ASSERT_EQ(EMPTY, m.frames[i]);
    ASSERT_EQ(0, mem_find_empty(&m));
}

static void test_mem_find_page(void) {
    Memory m;
    mem_init(&m, 3);
    m.frames[0] = 5; m.frames[1] = 8;
    ASSERT_EQ(0, mem_find_page(&m, 5));
    ASSERT_EQ(1, mem_find_page(&m, 8));
    ASSERT_EQ(-1, mem_find_page(&m, 42));
    ASSERT_EQ(2, mem_find_empty(&m));
}

/* ---------- individual victim functions ---------- */

static void test_victim_fifo_rotates(void) {
    Memory m;
    mem_init(&m, 3);
    ASSERT_EQ(0, victim_fifo(&m));
    ASSERT_EQ(1, victim_fifo(&m));
    ASSERT_EQ(2, victim_fifo(&m));
    ASSERT_EQ(0, victim_fifo(&m));   /* wraps around */
}

static void test_victim_lru_picks_oldest(void) {
    Memory m;
    mem_init(&m, 3);
    m.last_used[0] = 5; m.last_used[1] = 2; m.last_used[2] = 9;
    ASSERT_EQ(1, victim_lru(&m));
}

static void test_victim_opt_picks_farthest(void) {
    Memory m;
    mem_init(&m, 3);
    m.frames[0] = 1; m.frames[1] = 2; m.frames[2] = 3;
    /* After time 0: 2 used next, then 1, then 3 last. */
    int refs[] = {9, 2, 1, 3};
    ASSERT_EQ(2, victim_opt(&m, refs, 4, 0));
}

static void test_victim_opt_prefers_never_used(void) {
    Memory m;
    mem_init(&m, 3);
    m.frames[0] = 1; m.frames[1] = 2; m.frames[2] = 3;
    int refs[] = {9, 1, 3, 1, 3};    /* page 2 is never used again */
    ASSERT_EQ(1, victim_opt(&m, refs, 5, 0));
}

static void test_victim_clock_second_chance(void) {
    Memory m;
    mem_init(&m, 3);
    m.ref_bit[0] = 1; m.ref_bit[1] = 0; m.ref_bit[2] = 1;
    m.hand = 0;
    ASSERT_EQ(1, victim_clock(&m));   /* frame 0 gets a second chance */
    ASSERT_EQ(0, m.ref_bit[0]);       /* ...and its bit was cleared   */
    ASSERT_EQ(2, m.hand);             /* hand moved past the victim   */
}

static void test_victim_clock_all_bits_set(void) {
    Memory m;
    mem_init(&m, 3);
    m.ref_bit[0] = m.ref_bit[1] = m.ref_bit[2] = 1;
    m.hand = 1;
    ASSERT_EQ(1, victim_clock(&m));
}

/* ---------- full simulations ---------- */

static void test_textbook_3_frames(void) {
    ASSERT_EQ(15, FAULTS(ALG_FIFO, BOOK, BOOK_N, 3));
    ASSERT_EQ(12, FAULTS(ALG_LRU,  BOOK, BOOK_N, 3));
    ASSERT_EQ(9,  FAULTS(ALG_OPT,  BOOK, BOOK_N, 3));
}

static void test_hits_plus_faults_equals_refs(void) {
    for (int a = 0; a < ALG_COUNT; a++) {
        Result r = simulate((Algorithm)a, BOOK, BOOK_N, 3, 0);
        ASSERT_EQ(BOOK_N, r.hits + r.faults);
    }
}

static void test_belady_anomaly_fifo(void) {
    ASSERT_EQ(9,  FAULTS(ALG_FIFO, BELADY, BELADY_N, 3));
    ASSERT_EQ(10, FAULTS(ALG_FIFO, BELADY, BELADY_N, 4));  /* more frames, more faults */
}

static void test_one_frame_every_change_faults(void) {
    int refs[] = {1, 1, 2, 2, 1};
    for (int a = 0; a < ALG_COUNT; a++)
        ASSERT_EQ(3, FAULTS((Algorithm)a, refs, 5, 1));
}

static void test_enough_frames_only_cold_misses(void) {
    /* BOOK uses 6 distinct pages, so with 10 frames only first-touch faults. */
    for (int a = 0; a < ALG_COUNT; a++)
        ASSERT_EQ(6, FAULTS((Algorithm)a, BOOK, BOOK_N, 10));
}

static void test_opt_is_never_worse(void) {
    for (int f = 1; f <= 6; f++) {
        int opt = FAULTS(ALG_OPT, BOOK, BOOK_N, f);
        for (int a = 0; a < ALG_COUNT; a++) {
            tests_run++;
            if (opt > FAULTS((Algorithm)a, BOOK, BOOK_N, f)) {
                tests_failed++;
                printf("  FAIL: OPT worse than %s at %d frames\n",
                       alg_name((Algorithm)a), f);
            }
        }
    }
}

static void test_clock_hand_trace(void) {
    /* Hand-traced: 1 2 3 2 4 1 5 with 3 frames -> 6 faults, 1 hit. */
    int refs[] = {1, 2, 3, 2, 4, 1, 5};
    Result r = simulate(ALG_CLOCK, refs, 7, 3, 0);
    ASSERT_EQ(6, r.faults);
    ASSERT_EQ(1, r.hits);
}

/* ---------- input.c ---------- */

static void test_parse_refs_spaces_and_commas(void) {
    int refs[10];
    int n = parse_refs("7 0,1, 2  10", refs, 10);
    ASSERT_EQ(5, n);
    ASSERT_EQ(7, refs[0]);
    ASSERT_EQ(0, refs[1]);
    ASSERT_EQ(10, refs[4]);
}

static void test_parse_refs_respects_max(void) {
    int refs[3];
    ASSERT_EQ(3, parse_refs("1 2 3 4 5", refs, 3));
}

static void test_parse_refs_empty(void) {
    int refs[3];
    ASSERT_EQ(0, parse_refs("", refs, 3));
}

static void test_random_refs_in_range_and_seeded(void) {
    int a[50], b[50];
    random_refs(a, 50, 4, 123);
    random_refs(b, 50, 4, 123);
    int ok_range = 1, same = 1;
    for (int i = 0; i < 50; i++) {
        if (a[i] < 0 || a[i] > 4) ok_range = 0;
        if (a[i] != b[i]) same = 0;
    }
    ASSERT_EQ(1, ok_range);
    ASSERT_EQ(1, same);   /* same seed -> same string */
}

static void test_alg_from_string(void) {
    ASSERT_EQ(ALG_FIFO,  alg_from_string("fifo"));
    ASSERT_EQ(ALG_LRU,   alg_from_string("LRU"));
    ASSERT_EQ(ALG_CLOCK, alg_from_string("Clock"));
    ASSERT_EQ(-1,        alg_from_string("lfu"));
}

int main(void) {
    printf("Running pagesim tests...\n\n");

    RUN_TEST(test_mem_init_empty);
    RUN_TEST(test_mem_find_page);

    RUN_TEST(test_victim_fifo_rotates);
    RUN_TEST(test_victim_lru_picks_oldest);
    RUN_TEST(test_victim_opt_picks_farthest);
    RUN_TEST(test_victim_opt_prefers_never_used);
    RUN_TEST(test_victim_clock_second_chance);
    RUN_TEST(test_victim_clock_all_bits_set);

    RUN_TEST(test_textbook_3_frames);
    RUN_TEST(test_hits_plus_faults_equals_refs);
    RUN_TEST(test_belady_anomaly_fifo);
    RUN_TEST(test_one_frame_every_change_faults);
    RUN_TEST(test_enough_frames_only_cold_misses);
    RUN_TEST(test_opt_is_never_worse);
    RUN_TEST(test_clock_hand_trace);

    RUN_TEST(test_parse_refs_spaces_and_commas);
    RUN_TEST(test_parse_refs_respects_max);
    RUN_TEST(test_parse_refs_empty);
    RUN_TEST(test_random_refs_in_range_and_seeded);
    RUN_TEST(test_alg_from_string);

    printf("\n%d checks, %d failed\n", tests_run, tests_failed);
    return tests_failed ? 1 : 0;
}
