/* Tabu search for an r-colouring of {1..N} with no monochromatic k-term progression.

   Build: gcc -O2 -o vdw_tabu vdw_tabu.c
   Run:   ./vdw_tabu N r k seed maxsteps tenure sym [init.txt] > out.txt

   init.txt (optional): whitespace-separated colours c(1) c(2) ...; positions beyond its
   length (or all, without a file) get random colours.
   sym = 0: free moves.  sym = s > 0: palindromic up to a colour shift, c(N+1-i) =
   (c(i) + s) mod r, enforced from the start (position i decides its twin) and kept by
   twin moves (s = r gives an exact palindrome).
   Cost = number of monochromatic progressions. Each step picks a random monochromatic
   progression, tries every non-tabu (position, colour) move on its terms (aspiration if a
   move beats the best cost), makes the best one (ties at random; 2% random moves), and
   marks the position tabu for tenure + rand()%tenure steps. Stops at cost 0 and prints
   the colouring, one line, colours 0..r-1. Search code only: verify.py re-checks. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int N, R, K, SYM;
static int *col;
static int nap;
static int *aps;          /* nap * K positions (0-based) */
static int *pstart, *plist; /* progressions through each position */
static int *monopos, *monolist, nmono;
static unsigned long long rng = 88172645463325252ULL;
static unsigned rnd(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return (unsigned)(rng >> 11); }

static int ismono(int a) {
    int *p = aps + (long)a * K, c = col[p[0]];
    for (int i = 1; i < K; i++) if (col[p[i]] != c) return 0;
    return 1;
}
static void setmono(int a, int m) {
    if (m && monopos[a] < 0) { monopos[a] = nmono; monolist[nmono++] = a; }
    else if (!m && monopos[a] >= 0) {
        int i = monopos[a], last = monolist[--nmono];
        monolist[i] = last; monopos[last] = i; monopos[a] = -1;
    }
}
static int twin(int i) { return N - 1 - i; }

/* change in cost if position x (and its twin under SYM) takes colour c */
static int stamp_ctr = 1; static int *stamp;
static int delta(int x, int c) {
    int xs[2], cs[2], nx = 1, old[2];
    xs[0] = x; cs[0] = c;
    if (SYM) { int y = twin(x); if (y != x) { xs[1] = y; cs[1] = (c + SYM) % R; nx = 2; } else if ((c + SYM) % R != c) return 1 << 28; }
    int before = 0, after = 0;
    stamp_ctr++;
    for (int j = 0; j < nx; j++)
        for (int q = pstart[xs[j]]; q < pstart[xs[j] + 1]; q++) {
            int a = plist[q]; if (stamp[a] == stamp_ctr) continue; stamp[a] = stamp_ctr;
            before += (monopos[a] >= 0);
        }
    for (int j = 0; j < nx; j++) { old[j] = col[xs[j]]; col[xs[j]] = cs[j]; }
    stamp_ctr++;
    for (int j = 0; j < nx; j++)
        for (int q = pstart[xs[j]]; q < pstart[xs[j] + 1]; q++) {
            int a = plist[q]; if (stamp[a] == stamp_ctr) continue; stamp[a] = stamp_ctr;
            after += ismono(a);
        }
    for (int j = nx - 1; j >= 0; j--) col[xs[j]] = old[j];
    return after - before;
}
static void apply(int x, int c) {
    int xs[2] = {x, -1}, cs[2] = {c, 0}, nx = 1;
    if (SYM) { int y = twin(x); if (y != x) { xs[1] = y; cs[1] = (c + SYM) % R; nx = 2; } }
    for (int j = 0; j < nx; j++) col[xs[j]] = cs[j];
    for (int j = 0; j < nx; j++)
        for (int q = pstart[xs[j]]; q < pstart[xs[j] + 1]; q++) setmono(plist[q], ismono(plist[q]));
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage: N r k seed maxsteps tenure sym [init]\n"); return 2; }
    N = atoi(argv[1]); R = atoi(argv[2]); K = atoi(argv[3]);
    rng ^= (unsigned long long)atoll(argv[4]) * 2654435761ULL; for (int i = 0; i < 10; i++) rnd();
    long long maxsteps = atoll(argv[5]); int tenure = atoi(argv[6]); SYM = atoi(argv[7]);
    col = malloc(sizeof(int) * N);
    for (int i = 0; i < N; i++) col[i] = rnd() % R;
    if (argc > 8) {
        FILE *f = fopen(argv[8], "r"); int v, i = 0;
        if (!f) { perror("init"); return 2; }
        while (i < N && fscanf(f, "%d", &v) == 1) col[i++] = v;
        fclose(f);
    }
    if (SYM) for (int i = 0; i < N; i++) if (i < twin(i)) col[twin(i)] = (col[i] + SYM) % R;
    nap = 0;
    for (int a = 0; a < N; a++) for (int d = 1; a + (K - 1) * d < N; d++) nap++;
    aps = malloc(sizeof(int) * (long)nap * K);
    int *deg = calloc(N + 1, sizeof(int)); long t = 0;
    for (int a = 0; a < N; a++) for (int d = 1; a + (K - 1) * d < N; d++) {
        for (int i = 0; i < K; i++) { aps[t * K + i] = a + i * d; deg[a + i * d]++; }
        t++;
    }
    pstart = malloc(sizeof(int) * (N + 1)); pstart[0] = 0;
    for (int i = 0; i < N; i++) pstart[i + 1] = pstart[i] + deg[i];
    plist = malloc(sizeof(int) * (long)pstart[N]);
    int *fill = calloc(N, sizeof(int));
    for (int a = 0; a < nap; a++) for (int i = 0; i < K; i++) { int x = aps[(long)a * K + i]; plist[pstart[x] + fill[x]++] = a; }
    monopos = malloc(sizeof(int) * nap); monolist = malloc(sizeof(int) * nap); stamp = calloc(nap, sizeof(int));
    for (int a = 0; a < nap; a++) monopos[a] = -1;
    nmono = 0;
    for (int a = 0; a < nap; a++) if (ismono(a)) setmono(a, 1);
    long long *tabu = calloc(N, sizeof(long long));
    int best = nmono;
    fprintf(stderr, "N=%d r=%d k=%d progressions=%d initial cost=%d\n", N, R, K, nap, nmono);
    for (long long step = 1; step <= maxsteps && nmono > 0; step++) {
        int a = monolist[rnd() % nmono];
        int *p = aps + (long)a * K;
        int bx = -1, bc = -1, bd = 1 << 30, ties = 0;
        if (rnd() % 100 < 2) {
            bx = p[rnd() % K]; bc = (col[bx] + 1 + rnd() % (R - 1)) % R;
            if (SYM && twin(bx) == bx && (bc + SYM) % R != bc) bx = -1;
        } else {
            for (int i = 0; i < K; i++) {
                int x = p[i];
                for (int c = 0; c < R; c++) {
                    if (c == col[x]) continue;
                    int dl = delta(x, c);
                    if (dl >= (1 << 27)) continue;
                    int istabu = tabu[x] > step || (SYM && tabu[twin(x)] > step);
                    if (istabu && nmono + dl >= best) continue;
                    if (dl < bd) { bd = dl; bx = x; bc = c; ties = 1; }
                    else if (dl == bd && rnd() % (++ties) == 0) { bx = x; bc = c; }
                }
            }
        }
        if (bx < 0) continue;
        apply(bx, bc);
        tabu[bx] = step + tenure + rnd() % (tenure + 1);
        if (SYM) tabu[twin(bx)] = tabu[bx];
        if (nmono < best) { best = nmono; fprintf(stderr, "step %lld cost %d\n", step, best); }
        if (step % 2000000 == 0) fprintf(stderr, "step %lld cost %d best %d\n", step, nmono, best);
    }
    if (nmono == 0) {
        for (int i = 0; i < N; i++) printf("%d%c", col[i], i + 1 < N ? ' ' : '\n');
        fprintf(stderr, "FOUND N=%d\n", N);
        return 0;
    }
    fprintf(stderr, "NOT FOUND best=%d\n", best);
    return 1;
}
