/* Review checker (account D): is there a linear r-identifying [n,k] code?  usage: lin n r k
 *
 * Works on the parity-check side. Every [n,k] code has, after permuting coordinates, a
 * parity-check matrix H = [I_m | h_1 <= ... <= h_k], m = n-k. With E_s = {e : wt(e) <= r,
 * He = s}: I(x) = x + E_{Hx}. So C is r-identifying iff every E_s is nonempty and there are
 * no x != y = x+d with E_{Hy} = E_{Hx} + d. Such a d equals e0 + f for e0 the first element
 * of E_s and some f in E_t, which is all that needs testing. Stops counting at 1 unless n<=11.
 */
#include <stdio.h>
#include <stdlib.h>
#define MAXB 4096
static int n, r, k, m, nb, ball[MAXB], col[16], syn[1 << 16], cnt[1 << 12], E[1 << 12][MAXB / 2];
static long tried, found;

static int identifying(void) {
    int S = 1 << m;
    for (int s = 0; s < S; s++) cnt[s] = 0;
    for (int i = 0; i < nb; i++) {
        int e = ball[i], s = 0;
        for (int v = e; v; v &= v - 1) s ^= col[__builtin_ctz(v)];
        if (cnt[s] >= MAXB / 2) { fprintf(stderr, "overflow\n"); exit(3); }
        E[s][cnt[s]++] = e;
    }
    for (int s = 0; s < S; s++) if (!cnt[s]) return 0;
    for (int s = 0; s < S; s++)
        for (int t = s; t < S; t++) {
            if (cnt[s] != cnt[t]) continue;
            for (int j = 0; j < cnt[t]; j++) {
                int d = E[s][0] ^ E[t][j], i = 0;
                if (!d) continue;
                while (i < cnt[s] && __builtin_popcount(E[s][i] ^ d) <= r) i++;
                if (i == cnt[s]) return 0;
            }
        }
    return 1;
}

static void rec(int pos, int min) {
    if (found && n == 12) return;
    if (pos == n) { tried++; found += identifying(); return; }
    for (int v = min; v < (1 << m); v++) { col[pos] = v; rec(pos + 1, v); }
}

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    n = atoi(argv[1]); r = atoi(argv[2]); k = atoi(argv[3]); m = n - k;
    for (int e = 0; e < (1 << n); e++) if (__builtin_popcount(e) <= r) ball[nb++] = e;
    for (int i = 0; i < m; i++) col[i] = 1 << i;
    rec(m, 0);
    printf("n=%d r=%d k=%d tried=%ld identifying=%ld%s\n", n, r, k, tried, found,
           found && n == 12 ? " (stopped at first)" : "");
    return 0;
}
