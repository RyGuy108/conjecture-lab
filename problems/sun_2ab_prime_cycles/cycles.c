/* Insertion-chain search for cycles of 1..n with every 2ab+s prime (s = +1 or -1).

   usage: cycles S LO HI SEED [STATS_EVERY]
   For n = LO..HI keeps a cycle of 1..n as a successor array. Given a cycle for n-1, inserts n
   after the least a with 2an+s and 2n*succ[a]+s prime ("I n a"). Otherwise (or with no cycle for
   n-1) runs a randomized Posa rotation search on the graph G(n) and prints the cycle in full
   ("B n v1 v2 ... vn"); prints "F n" if none is found. With STATS_EVERY = k > 0, for n divisible by
   k it also prints "S n slots deg" where slots = number of valid insertion points in the cycle for
   n-1 and deg = number of j in 1..n-1 with 2nj+s prime.
   Primality: deterministic Miller-Rabin for 64-bit inputs (bases = first 12 primes). */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned __int128 u128;
static uint64_t mulmod(uint64_t a, uint64_t b, uint64_t m) { return (uint64_t)((u128)a * b % m); }
static uint64_t powmod(uint64_t a, uint64_t e, uint64_t m) {
    uint64_t r = 1; a %= m;
    while (e) { if (e & 1) r = mulmod(r, a, m); a = mulmod(a, a, m); e >>= 1; }
    return r;
}
static int is_prime(uint64_t n) {
    static const uint64_t B[12] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    if (n < 2) return 0;
    for (int i = 0; i < 12; i++) { if (n == B[i]) return 1; if (n % B[i] == 0) return 0; }
    uint64_t d = n - 1; int r = 0;
    while (!(d & 1)) { d >>= 1; r++; }
    for (int i = 0; i < 12; i++) {
        uint64_t x = powmod(B[i], d, n);
        if (x == 1 || x == n - 1) continue;
        int ok = 0;
        for (int j = 1; j < r; j++) { x = mulmod(x, x, n); if (x == n - 1) { ok = 1; break; } }
        if (!ok) return 0;
    }
    return 1;
}

static int S;
static int edge(uint64_t a, uint64_t b) { return is_prime(2 * a * b + (uint64_t)(int64_t)S); }

static uint64_t rng = 88172645463325252ULL;
static uint64_t rnd(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

/* Posa rotation-extension search on G(n). Returns 1 and fills cyc[0..n-1] on success. */
static int posa(int n, int *cyc) {
    if (n == 1) { if (!edge(1, 1)) return 0; cyc[0] = 1; return 1; }
    if (n == 2) { if (!edge(1, 2)) return 0; cyc[0] = 1; cyc[1] = 2; return 1; }
    int **adj = malloc((n + 1) * sizeof(int *)); int *deg = calloc(n + 1, sizeof(int));
    for (int v = 1; v <= n; v++) adj[v] = malloc(n * sizeof(int));
    for (int a = 1; a <= n; a++)
        for (int b = a + 1; b <= n; b++)
            if (edge(a, b)) { adj[a][deg[a]++] = b; adj[b][deg[b]++] = a; }
    int found = 0;
    for (int v = 1; v <= n; v++) if (deg[v] < 2) goto done;
    int *path = malloc(n * sizeof(int)), *pos = malloc((n + 1) * sizeof(int));
    for (int restart = 0; restart < 200 && !found; restart++) {
        for (int v = 1; v <= n; v++) pos[v] = -1;
        int len = 0, s = 1 + (int)(rnd() % n);
        path[len] = s; pos[s] = len++;
        long steps = 0, limit = 200L * n + 10000;
        while (steps++ < limit) {
            int e = path[len - 1];
            /* extend with an unvisited neighbour if any (random start in the list) */
            int d = deg[e], off = d ? (int)(rnd() % d) : 0, ext = 0;
            for (int t = 0; t < d; t++) {
                int w = adj[e][(off + t) % d];
                if (pos[w] < 0) { path[len] = w; pos[w] = len++; ext = 1; break; }
            }
            if (ext) continue;
            if (len == n && edge(path[0], e)) {
                memcpy(cyc, path, n * sizeof(int)); found = 1; break;
            }
            /* rotation: pick random neighbour w of e on the path, reverse path after w */
            int w = adj[e][rnd() % d];
            int i = pos[w];
            if (i == len - 2) continue;
            for (int l = i + 1, r = len - 1; l < r; l++, r--) {
                int t = path[l]; path[l] = path[r]; path[r] = t; pos[path[l]] = l; pos[path[r]] = r;
            }
        }
    }
    free(path); free(pos);
done:
    for (int v = 1; v <= n; v++) free(adj[v]);
    free(adj); free(deg);
    return found;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: cycles S LO HI SEED [STATS_EVERY]\n"); return 2; }
    S = atoi(argv[1]); int lo = atoi(argv[2]), hi = atoi(argv[3]);
    rng ^= (uint64_t)atoll(argv[4]) * 0x9E3779B97F4A7C15ULL; if (!rng) rng = 1;
    int stats = argc > 5 ? atoi(argv[5]) : 0;
    if (S != 1 && S != -1) return 2;
    int *succ = calloc(hi + 2, sizeof(int)), *cyc = malloc((hi + 1) * sizeof(int));
    int have = 0; /* is succ a valid cycle on 1..n-1 ? */
    for (int n = lo; n <= hi; n++) {
        if (stats > 0 && n % stats == 0 && have) {
            long slots = 0, dg = 0;
            for (int a = 1; a < n; a++) {
                if (edge(a, n)) { dg++; if (edge(succ[a], n)) slots++; }
            }
            printf("S %d %ld %ld\n", n, slots, dg);
        }
        int done = 0;
        if (have) {
            for (int a = 1; a < n; a++) {
                if (edge(a, n) && edge(succ[a], n)) {
                    succ[n] = succ[a]; succ[a] = n; printf("I %d %d\n", n, a); done = 1; break;
                }
            }
        }
        if (!done) {
            if (posa(n, cyc)) {
                printf("B %d", n);
                for (int k = 0; k < n; k++) { printf(" %d", cyc[k]); succ[cyc[k]] = cyc[(k + 1) % n]; }
                printf("\n"); done = 1;
            } else printf("F %d\n", n);
        }
        have = done;
        fflush(stdout);
    }
    return 0;
}
