/* Simulated annealing for a P_k^n-cover of fixed length L: minimise the number of uncovered
 * k-subsets. Moves: change one symbol; delete a symbol and insert a random one nearby (a local
 * shift). Usage: cover_anneal n k L seed iterations T0 T1. Prints the cover if cost reaches 0.
 * Search heuristic only; verify.py re-checks every output. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

static int n, k, L;
static int s[8192], cnt[1 << 13];
static int uncovered;
static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

static int wmask(int p) { int mk = 0; for (int j = 0; j < k; j++) { int b = 1 << s[p + j]; if (mk & b) return -1; mk |= b; } return mk; }
static void addw(int p, int d) { int mk = wmask(p); if (mk < 0) return; if (d > 0) { if (cnt[mk]++ == 0) uncovered--; } else { if (--cnt[mk] == 0) uncovered++; } }
/* windows touching positions [a, b] */
static void touch(int a, int b, int d) { int lo = a - k + 1; if (lo < 0) lo = 0; int hi = b; if (hi > L - k) hi = L - k; for (int p = lo; p <= hi; p++) addw(p, d); }

int main(int argc, char **argv) {
    n = atoi(argv[1]); k = atoi(argv[2]); L = atoi(argv[3]);
    rs = strtoull(argv[4], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    long long iters = atoll(argv[5]); double T0 = atof(argv[6]), T1 = atof(argv[7]);
    int total = 0; for (int x = 0; x < (1 << n); x++) if (__builtin_popcount(x) == k) total++;
    for (int i = 0; i < L; i++) s[i] = i < n ? i % n : rnd() % n;
    for (int i = 0; i < L; i++) s[i] = i % n; /* start: periodic */
    for (int i = n; i < L; i++) s[i] = rnd() % n;
    memset(cnt, 0, sizeof cnt); uncovered = total;
    for (int p = 0; p + k <= L; p++) addw(p, 1);
    int best = uncovered; static int bests[8192]; memcpy(bests, s, sizeof(int) * L);
    for (long long it = 0; it < iters && best > 0; it++) {
        double T = T0 * pow(T1 / T0, (double)it / iters);
        int old = uncovered;
        if (rnd() % 3) {
            int p = rnd() % L, a = rnd() % n, o = s[p]; if (a == o) continue;
            touch(p, p, -1); s[p] = a; touch(p, p, 1);
            int d = uncovered - old;
            if (d > 0 && urand() >= exp(-d / T)) { touch(p, p, -1); s[p] = o; touch(p, p, 1); }
        } else {
            int p = rnd() % L, q = p + (int)(rnd() % 31) - 15; if (q < 0 || q >= L || q == p) continue;
            int a = p < q ? p : q, b = p < q ? q : p;
            static int save[64]; for (int i = a; i <= b; i++) save[i - a] = s[i];
            touch(a, b, -1);
            int sym = rnd() % n;
            if (p < q) { for (int i = p; i < q; i++) s[i] = s[i + 1]; s[q] = sym; }
            else { for (int i = p; i > q; i--) s[i] = s[i - 1]; s[q] = sym; }
            touch(a, b, 1);
            int d = uncovered - old;
            if (d > 0 && urand() >= exp(-d / T)) { touch(a, b, -1); for (int i = a; i <= b; i++) s[i] = save[i - a]; touch(a, b, 1); }
        }
        if (uncovered < best) { best = uncovered; memcpy(bests, s, sizeof(int) * L); }
    }
    fprintf(stderr, "n=%d k=%d L=%d best uncovered=%d\n", n, k, L, best);
    if (best == 0) { for (int i = 0; i < L; i++) putchar(bests[i] < 10 ? '0' + bests[i] : 'a' + bests[i] - 10); putchar('\n'); return 0; }
    return 1;
}
