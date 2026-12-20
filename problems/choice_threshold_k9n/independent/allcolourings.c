/*
 * allcolourings.c: brute-force check that a 7-list assignment on K_{9,n} has no proper
 * colouring, by trying every colouring of the small side.
 *
 * Independent of verify.py (no minimal hitting sets): K_{9,n} with lists S_1..S_9 on the small
 * side and lists L_1..L_n on the large side has a proper list colouring iff some choice
 * c_1 in S_1, ..., c_9 in S_9 leaves every large-side vertex a free colour, i.e. no L_k is
 * contained in C = {c_1, ..., c_9}. (Given such a choice, colour the small side by it and each
 * large-side vertex by a colour of L_k outside C; conversely a proper colouring restricted to
 * the small side is such a choice.) The program enumerates all prod |S_i| = 7^9 = 40,353,607
 * choices and, for each, tests every 7-subset of C against a hash set of the large-side lists.
 * It passes iff every choice has a large-side list inside C, i.e. the assignment admits no
 * proper colouring and K_{9,n} is not 7-choosable.
 *
 * Input: JSON with "small_side" (9 lists of 7 ints) and "large_side" (n lists of 7 ints), as
 * in assignment.json.gz; an "n" field, if present, must equal the number of large-side lists;
 * all other keys are skipped. Files ending in .gz are read through `gzip -dc`; "-" is stdin.
 * Several files may be given; each is checked separately.
 *
 * Build and run (repo root):
 *   gcc -O2 -o /tmp/allcolourings problems/choice_threshold_k9n/independent/allcolourings.c
 *   /tmp/allcolourings problems/choice_threshold_k9n/assignment.json.gz [more files ...]
 * Exit 0 iff every file passes.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define SMALL 9
#define LSIZE 7

/* ------------------------------------------------------------------ input buffer */
static char *buf;
static size_t len, pos;

static int read_all(const char *path) {
    FILE *f;
    int is_pipe = 0;
    size_t n = strlen(path);
    if (strcmp(path, "-") == 0) {
        f = stdin;
    } else if (n > 3 && strcmp(path + n - 3, ".gz") == 0) {
        char cmd[4200];
        if (strchr(path, '\'') || n > 4000) {
            fprintf(stderr, "unsupported path %s\n", path);
            return 0;
        }
        snprintf(cmd, sizeof cmd, "gzip -dc -- '%s'", path);
        f = popen(cmd, "r");
        is_pipe = 1;
    } else {
        f = fopen(path, "rb");
    }
    if (!f) {
        fprintf(stderr, "cannot open %s\n", path);
        return 0;
    }
    size_t cap = 1 << 20;
    len = 0;
    buf = malloc(cap + 1);
    for (;;) {
        if (len == cap) {
            cap *= 2;
            buf = realloc(buf, cap + 1);
        }
        size_t got = fread(buf + len, 1, cap - len, f);
        if (got == 0) break;
        len += got;
    }
    buf[len] = 0;
    int bad = is_pipe ? pclose(f) != 0 : (f != stdin && fclose(f) != 0);
    if (bad || len == 0) {
        fprintf(stderr, "could not read %s\n", path);
        return 0;
    }
    pos = 0;
    return 1;
}

/* ------------------------------------------------------------------ minimal JSON */
static void ws(void) {
    while (pos < len && (buf[pos] == ' ' || buf[pos] == '\n' || buf[pos] == '\r' || buf[pos] == '\t')) pos++;
}

static int expect(char c) {
    ws();
    if (pos < len && buf[pos] == c) {
        pos++;
        return 1;
    }
    return 0;
}

/* string at pos (after ws); copies up to cap-1 chars into out if out != NULL */
static int parse_string(char *out, size_t cap) {
    ws();
    if (pos >= len || buf[pos] != '"') return 0;
    pos++;
    size_t k = 0;
    while (pos < len && buf[pos] != '"') {
        if (buf[pos] == '\\') pos++;
        if (out && k + 1 < cap) out[k++] = buf[pos];
        pos++;
    }
    if (out) out[k] = 0;
    if (pos >= len) return 0;
    pos++;
    return 1;
}

static int skip_value(void) {
    ws();
    if (pos >= len) return 0;
    char c = buf[pos];
    if (c == '"') return parse_string(NULL, 0);
    if (c == '[' || c == '{') {
        char close = c == '[' ? ']' : '}';
        pos++;
        if (expect(close)) return 1;
        for (;;) {
            if (c == '{') {
                if (!parse_string(NULL, 0) || !expect(':')) return 0;
            }
            if (!skip_value()) return 0;
            if (expect(',')) continue;
            return expect(close);
        }
    }
    size_t start = pos;
    while (pos < len && !strchr(",]} \n\r\t", buf[pos])) pos++;
    return pos > start;
}

/* a non-negative JSON integer (no sign, fraction or exponent) */
static int parse_int(long long *v) {
    ws();
    size_t start = pos;
    long long x = 0;
    while (pos < len && buf[pos] >= '0' && buf[pos] <= '9') {
        x = x * 10 + (buf[pos] - '0');
        if (x > 1000000000000LL) return 0;
        pos++;
    }
    if (pos == start) return 0;
    if (pos < len && strchr(".eE-+", buf[pos])) return 0; /* a float or signed value */
    *v = x;
    return 1;
}

/* an array of lists of exactly LSIZE ints; returns count, -1 on error */
static long parse_lists(long long **out) {
    size_t cap = 1024;
    long n = 0;
    long long *a = malloc(cap * LSIZE * sizeof *a);
    if (!expect('[')) return -1;
    if (expect(']')) {
        *out = a;
        return 0;
    }
    for (;;) {
        if (!expect('[')) return -1;
        if ((size_t)n == cap) {
            cap *= 2;
            a = realloc(a, cap * LSIZE * sizeof *a);
        }
        for (int k = 0; k < LSIZE; k++) {
            if (k && !expect(',')) return -1;
            if (!parse_int(&a[n * LSIZE + k])) return -1;
        }
        if (!expect(']')) return -1; /* a list with more than LSIZE entries */
        n++;
        if (expect(',')) continue;
        if (expect(']')) break;
        return -1;
    }
    *out = a;
    return n;
}

/* ------------------------------------------------------------------ hash set of masks */
static uint64_t *table;
static uint64_t tmask;
static int tbits;

static inline uint64_t slot(uint64_t key) { return (key * 0x9E3779B97F4A7C15ULL) >> (64 - tbits); }

static int insert(uint64_t key) { /* 1 if new */
    uint64_t i = slot(key);
    while (table[i]) {
        if (table[i] == key) return 0;
        i = (i + 1) & tmask;
    }
    table[i] = key;
    return 1;
}

static inline int member(uint64_t key) {
    uint64_t i = slot(key);
    while (table[i]) {
        if (table[i] == key) return 1;
        i = (i + 1) & tmask;
    }
    return 0;
}

/* ------------------------------------------------------------------ the check */
static int check_file(const char *path) {
    clock_t t0 = clock();
    printf("== %s\n", path);
    if (!read_all(path)) return 0;
    long long *small = NULL, *large = NULL, nfield = -1;
    long nsmall = -1, nlarge = -1;
    if (!expect('{')) goto bad_json;
    if (!expect('}')) {
        for (;;) {
            char key[64];
            if (!parse_string(key, sizeof key) || !expect(':')) goto bad_json;
            if (strcmp(key, "small_side") == 0) {
                if ((nsmall = parse_lists(&small)) < 0) goto bad_json;
            } else if (strcmp(key, "large_side") == 0) {
                if ((nlarge = parse_lists(&large)) < 0) goto bad_json;
            } else if (strcmp(key, "n") == 0) {
                if (!parse_int(&nfield)) goto bad_json;
            } else if (!skip_value()) {
                goto bad_json;
            }
            if (expect(',')) continue;
            if (expect('}')) break;
            goto bad_json;
        }
    }
    if (nsmall != SMALL) {
        printf("FAIL: small_side has %ld lists, expected %d (or lists not of size %d)\n", nsmall, SMALL, LSIZE);
        return 0;
    }
    if (nlarge < 1) {
        printf("FAIL: large_side missing or empty\n");
        return 0;
    }
    if (nfield >= 0 && nfield != nlarge) {
        printf("FAIL: n = %lld but large_side has %ld lists\n", nfield, nlarge);
        return 0;
    }
    /* every list has LSIZE distinct colours */
    for (long r = 0; r < SMALL + nlarge; r++) {
        long long *x = r < SMALL ? small + r * LSIZE : large + (r - SMALL) * LSIZE;
        for (int p = 0; p < LSIZE; p++)
            for (int q = 0; q < p; q++)
                if (x[p] == x[q]) {
                    printf("FAIL: a list repeats colour %lld\n", x[p]);
                    return 0;
                }
    }
    /* universe = colours of the small side, as bit positions */
    long long uni[64];
    int nu = 0;
    for (int r = 0; r < SMALL * LSIZE; r++) {
        int seen = 0;
        for (int k = 0; k < nu; k++) seen |= uni[k] == small[r];
        if (!seen) {
            if (nu == 64) {
                printf("FAIL: more than 64 colours on the small side (unsupported)\n");
                return 0;
            }
            uni[nu++] = small[r];
        }
    }
    uint64_t sbit[SMALL][LSIZE];
    for (int r = 0; r < SMALL; r++)
        for (int p = 0; p < LSIZE; p++)
            for (int k = 0; k < nu; k++)
                if (uni[k] == small[r * LSIZE + p]) sbit[r][p] = 1ULL << k;
    /* hash set of large-side lists inside the universe (others can never be inside C) */
    for (tbits = 4; (1L << tbits) < 2 * nlarge + 16; tbits++) {}
    tmask = (1ULL << tbits) - 1;
    table = calloc((size_t)1 << tbits, sizeof *table);
    long outside = 0, dups = 0, stored = 0;
    for (long r = 0; r < nlarge; r++) {
        uint64_t m = 0;
        int ok = 1;
        for (int p = 0; p < LSIZE && ok; p++) {
            int k = 0;
            while (k < nu && uni[k] != large[r * LSIZE + p]) k++;
            if (k == nu) ok = 0;
            else m |= 1ULL << k;
        }
        if (!ok) outside++;
        else if (insert(m)) stored++;
        else dups++;
    }
    printf("small side: 9 lists over %d colours; large side: %ld lists (%ld distinct inside the "
           "small side's colours, %ld duplicates, %ld using other colours)\n",
           nu, nlarge, stored, dups, outside);

    /* all choices c_1..c_9 */
    long long hist[SMALL + 1] = {0}, total = 0, lookups = 0;
    int idx[SMALL];
    uint64_t pre[SMALL + 1];
    pre[0] = 0;
    for (int r = 0; r < SMALL; r++) {
        idx[r] = 0;
        pre[r + 1] = pre[r] | sbit[r][0];
    }
    for (;;) {
        uint64_t base = pre[SMALL - 1];
        for (int last = 0; last < LSIZE; last++) {
            uint64_t c = base | sbit[SMALL - 1][last];
            int k = __builtin_popcountll(c);
            hist[k]++;
            total++;
            int found = 0;
            if (k == LSIZE) {
                lookups++;
                found = member(c);
            } else if (k > LSIZE) {
                /* all 7-subsets: drop k - 7 of the k colours (k <= 9, so 1 or 2) */
                uint64_t b1 = c;
                while (b1 && !found) {
                    uint64_t l1 = b1 & -b1;
                    b1 ^= l1;
                    if (k == LSIZE + 1) {
                        lookups++;
                        found = member(c ^ l1);
                    } else {
                        uint64_t b2 = b1;
                        while (b2 && !found) {
                            uint64_t l2 = b2 & -b2;
                            b2 ^= l2;
                            lookups++;
                            found = member(c ^ l1 ^ l2);
                        }
                    }
                }
            }
            if (!found) {
                printf("FAIL: the choice");
                for (int r = 0; r < SMALL - 1; r++) printf(" %lld", small[r * LSIZE + idx[r]]);
                printf(" %lld", small[(SMALL - 1) * LSIZE + last]);
                printf(" (lists 1..9) uses colours {");
                int first = 1;
                for (int q = 0; q < nu; q++)
                    if (c >> q & 1) {
                        printf(first ? "%lld" : ", %lld", uni[q]);
                        first = 0;
                    }
                printf("}, which contain no large-side list: a proper colouring exists\n");
                return 0;
            }
        }
        /* odometer over lists 0..SMALL-2 */
        int r = SMALL - 2;
        while (r >= 0 && ++idx[r] == LSIZE) idx[r--] = 0;
        if (r < 0) break;
        for (int q = r; q < SMALL - 1; q++) pre[q + 1] = pre[q] | sbit[q][idx[q]];
    }
    printf("choices checked: %lld (expected 7^9 = 40353607); by number of distinct colours:", total);
    for (int k = 1; k <= SMALL; k++)
        if (hist[k]) printf(" %d:%lld", k, hist[k]);
    printf("; hash lookups: %lld\n", lookups);
    printf("OK: every colouring of the small side contains a large-side list, so K_{9,%ld} with "
           "these lists has no proper colouring (%.1f s)\n",
           nlarge, (double)(clock() - t0) / CLOCKS_PER_SEC);
    free(table);
    free(small);
    free(large);
    free(buf);
    return total == 40353607LL;

bad_json:
    printf("FAIL: could not parse %s near byte %zu\n", path, pos);
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: %s ASSIGNMENT.json[.gz] [MORE ...]\n", argv[0]);
        return 2;
    }
    int ok = 1, passed = 0;
    for (int a = 1; a < argc; a++) {
        int r = check_file(argv[a]);
        passed += r;
        ok &= r;
    }
    printf("%d of %d file(s) passed\n", passed, argc - 1);
    return ok ? 0 : 1;
}
