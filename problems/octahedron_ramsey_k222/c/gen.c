/* gen: CNF for "a red/blue colouring of K_n with no monochromatic K_{2,2,2}",
   optionally invariant under a permutation sigma with the given cycle lengths
   (cycles on consecutive vertex blocks: s..s+L-1, s+i -> s+(i+1) mod L).
   Variable = edge orbit under <sigma> (true = red). Clauses: for every copy (6-set and
   one of its 15 perfect matchings as the three parts), not all red and not all blue.
   Duplicate clauses (same orbit set) are emitted once (exact comparison).
   Optional: -fix FILE   fix the colours of all edges inside the first m vertices to the
                          m x m 0/1 matrix in FILE (unit clauses), for extension problems.
             -swap        add unit clause for variable 1 = red (colour-swap symmetry).
   usage: gen n cycles(comma list, sum n) [-fix FILE] [-swap] > out.cnf
   Also writes the edge -> variable map to stderr as lines "u v var". */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n, var[32][32], nv;
static int perm[32];

typedef struct { uint8_t len; uint16_t v[12]; } clause_t;
static clause_t *pool; static long npool, cappool;
static uint32_t *table; static uint64_t tmask;

static uint64_t hcl(const clause_t *c) {
    uint64_t h = 1469598103934665603ULL ^ c->len;
    for (int i = 0; i < c->len; i++) { h ^= c->v[i]; h *= 1099511628211ULL; }
    return h ^ (h >> 29);
}
static int insert(const clause_t *c) {
    uint64_t h = hcl(c) & tmask;
    while (table[h]) {
        clause_t *d = &pool[table[h] - 1];
        if (d->len == c->len && !memcmp(d->v, c->v, c->len * sizeof(uint16_t))) return 0;
        h = (h + 1) & tmask;
    }
    if (npool == cappool) { cappool = cappool ? 2 * cappool : 1 << 20; pool = realloc(pool, cappool * sizeof *pool); }
    pool[npool++] = *c; table[h] = (uint32_t)npool;
    return 1;
}
static int cmpu16(const void *a, const void *b) { return *(const uint16_t *)a - *(const uint16_t *)b; }

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage\n"); return 2; }
    n = atoi(argv[1]);
    int s = 0; char *tok = strtok(argv[2], ",");
    while (tok) { int L = atoi(tok); for (int i = 0; i < L; i++) perm[s + i] = s + (i + 1) % L; s += L; tok = strtok(NULL, ","); }
    if (s != n || n > 32 || n < 6) { fprintf(stderr, "cycles must sum to n\n"); return 2; }
    const char *fix = NULL; int swap = 0;
    for (int i = 3; i < argc; i++) { if (!strcmp(argv[i], "-fix")) fix = argv[++i]; else if (!strcmp(argv[i], "-swap")) swap = 1; }
    memset(var, 0, sizeof var); nv = 0;
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (!var[u][v]) {
        nv++; int a = u, b = v;
        do { var[a][b] = var[b][a] = nv; a = perm[a]; b = perm[b]; } while (!(a == u && b == v) && !(a == v && b == u));
        /* walk the full orbit (the loop stops when we return to {u,v}) */
    }
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) fprintf(stderr, "%d %d %d\n", u, v, var[u][v]);
    tmask = (1ULL << 25) - 1; table = calloc(tmask + 1, sizeof *table);
    int w[6];
    static const int M[15][6] = { /* the 15 perfect matchings of {0..5}: parts (p0 p1)(p2 p3)(p4 p5) */
        {0,1,2,3,4,5},{0,1,2,4,3,5},{0,1,2,5,3,4},{0,2,1,3,4,5},{0,2,1,4,3,5},{0,2,1,5,3,4},
        {0,3,1,2,4,5},{0,3,1,4,2,5},{0,3,1,5,2,4},{0,4,1,2,3,5},{0,4,1,3,2,5},{0,4,1,5,2,3},
        {0,5,1,2,3,4},{0,5,1,3,2,4},{0,5,1,4,2,3}};
    long copies = 0;
    for (w[0] = 0; w[0] < n; w[0]++) for (w[1] = w[0]+1; w[1] < n; w[1]++) for (w[2] = w[1]+1; w[2] < n; w[2]++)
    for (w[3] = w[2]+1; w[3] < n; w[3]++) for (w[4] = w[3]+1; w[4] < n; w[4]++) for (w[5] = w[4]+1; w[5] < n; w[5]++)
    for (int m = 0; m < 15; m++) {
        int part[6]; for (int k = 0; k < 6; k++) part[M[m][k]] = k / 2;
        clause_t c; c.len = 0; uint16_t tmp[12]; int t = 0;
        for (int a = 0; a < 6; a++) for (int b = a + 1; b < 6; b++) if (part[a] != part[b]) tmp[t++] = (uint16_t)var[w[a]][w[b]];
        qsort(tmp, 12, sizeof tmp[0], cmpu16);
        for (int k = 0; k < 12; k++) if (k == 0 || tmp[k] != tmp[k - 1]) c.v[c.len++] = tmp[k];
        copies++; insert(&c);
    }
    long units = 0; int fixm = 0; static char fx[32][40];
    if (fix) { FILE *f = fopen(fix, "r"); if (!f) { perror(fix); return 1; }
        while (fixm < 32 && fgets(fx[fixm], sizeof fx[fixm], f)) { if (strcspn(fx[fixm], "\r\n") == 0) continue; fixm++; } fclose(f);
        units = (long)fixm * (fixm - 1) / 2; }
    printf("c K_%d no monochromatic K222, cycles %s, %ld copies\n", n, argv[2], copies);
    printf("p cnf %d %ld\n", nv, 2 * npool + units + swap);
    if (swap) printf("1 0\n");
    for (int u = 0; u < fixm; u++) for (int v = u + 1; v < fixm; v++) printf("%d 0\n", fx[u][v] == '1' ? var[u][v] : -var[u][v]);
    for (long i = 0; i < npool; i++) {
        for (int k = 0; k < pool[i].len; k++) printf("-%d ", pool[i].v[k]); printf("0\n");
        for (int k = 0; k < pool[i].len; k++) printf("%d ", pool[i].v[k]); printf("0\n");
    }
    fprintf(stderr, "vars %d clauses %ld (distinct orbit sets %ld of %ld copies)\n", nv, 2 * npool + units + swap, npool, copies);
    return 0;
}
