// Review by account D: independent recheck of the "any lists" step of planar_non4choosable_small.
//
// Claim rechecked. G is a triangulation of the sphere, z a vertex, Q = G - z. If the graph
// polynomial P_Q = prod_{uv in E(Q), u<v} (x_u - x_v) has a monomial prod x_v^{e_v} with a nonzero
// coefficient and e_v <= 2 on the neighbours of z, e_v <= 3 elsewhere, then (Alon's Combinatorial
// Nullstellensatz) Q can be coloured from any lists of size 3 on N(z) and 4 elsewhere, so G can be
// coloured from any lists with z precoloured and 4 colours at every other vertex.
//
// This file shares no code with gadget_search/ns_disk.c and differs from it in three ways: it
// works with P_Q, not P_G; it evaluates on the grid {0,1,2} for N(z) and {0,1,2,3} elsewhere, so
// it sums over a different set of colourings; and it works modulo 2^31 - 1, not 2^61 - 1.
//
// Coefficient formula (Lagrange interpolation in each variable; holds over any field): if
// deg P <= sum e_v and A_v = {0, ..., e_v}, the coefficient of prod x_v^{e_v} in P is
//     sum over a in prod A_v of  P(a) / prod_v prod_{b in A_v, b != a_v} (a_v - b).
// Here deg P_Q = |E(Q)| = 3n - 3 - m (n vertices, m = deg z), and the caps add up to 3n - m, so
// e is the cap vector lowered by 3 in all: by 3 at one vertex, by 2 and 1, or by 1 at three.
// The program checks |E(Q)| = 3n - 3 - m for every pair, which the formula needs.
// A residue that is nonzero modulo a prime proves the integer coefficient nonzero.
//
// Input: plantri planar code on stdin. argv[1] = "m4": every graph must have minimum degree >= 4
// and every vertex is tried as z. argv[1] = "deg3": z runs over the vertices of degree 3 of the
// graphs in which every other vertex has degree >= 4. Every graph is checked to be a simple
// triangulation of the sphere from its rotation system (all faces triangles, V - E + F = 2).
// Output: one UNCERTIFIED line per pair with no certificate (same layout as ns_disk.c, so the two
// lists can be compared), and a SUMMARY line on stderr. With a second argument "count" it also
// prints, for every pair, how many monomials of each kind have a nonzero residue (used to compare
// with an exact expansion of the polynomial on small graphs).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned long long u64;
#define MOD 2147483647ULL
#define MAXN 40

static u64 mm(u64 a, u64 b) { return a * b % MOD; }
static u64 fromint(int x) { return x >= 0 ? (u64)x : MOD - (u64)(-x); }
static u64 power(u64 a, u64 e) { u64 r = 1; for (; e; e >>= 1, a = mm(a, a)) if (e & 1) r = mm(r, a); return r; }
static u64 inverse(u64 a) { return power(a, MOD - 2); }

static void die(const char *msg, long g) { fprintf(stderr, "ERROR at graph %ld: %s\n", g, msg); exit(2); }

static int N, deg[MAXN], rot[MAXN][MAXN], adjm[MAXN][MAXN];

static int read_graph(FILE *fp, long g) {
    int c = getc(fp);
    if (c == EOF) return 0;
    if (c == 0 || c >= MAXN) die("unsupported size", g);
    N = c;
    for (int v = 0; v < N; v++) {
        deg[v] = 0;
        for (;;) {
            c = getc(fp);
            if (c == EOF) die("truncated input", g);
            if (c == 0) break;
            if (c > N) die("neighbour out of range", g);
            rot[v][deg[v]++] = c - 1;
        }
    }
    return 1;
}

// simple, symmetric, connected, every face of the rotation system a triangle, Euler's formula
static void check_triangulation(long g) {
    int E2 = 0;
    memset(adjm, 0, sizeof adjm);
    for (int v = 0; v < N; v++)
        for (int i = 0; i < deg[v]; i++) {
            int u = rot[v][i];
            if (u == v) die("loop", g);
            if (adjm[v][u]) die("multiple edge", g);
            adjm[v][u] = 1;
            E2++;
        }
    for (int v = 0; v < N; v++)
        for (int u = 0; u < N; u++)
            if (adjm[v][u] != adjm[u][v]) die("adjacency not symmetric", g);
    if (E2 != 2 * (3 * N - 6)) die("edge count is not 3N - 6", g);
    int seen[MAXN] = {0}, stack[MAXN], top = 0, reached = 1;
    seen[0] = 1; stack[top++] = 0;
    while (top) {
        int v = stack[--top];
        for (int i = 0; i < deg[v]; i++) { int u = rot[v][i]; if (!seen[u]) { seen[u] = 1; reached++; stack[top++] = u; } }
    }
    if (reached != N) die("not connected", g);
    static int used[MAXN][MAXN];
    memset(used, 0, sizeof used);
    int faces = 0;
    for (int v = 0; v < N; v++)
        for (int i = 0; i < deg[v]; i++) {
            if (used[v][i]) continue;
            int a = v, ia = i, len = 0;
            do {
                used[a][ia] = 1; len++;
                int b = rot[a][ia], ib = -1;
                for (int j = 0; j < deg[b]; j++) if (rot[b][j] == a) ib = j;
                a = b; ia = (ib + 1) % deg[b];
                if (len > 3) die("a face is not a triangle", g);
            } while (!(a == v && ia == i));
            if (len != 3) die("a face is not a triangle", g);
            faces++;
        }
    if (N - (3 * N - 6) + faces != 2) die("Euler's formula fails", g);
}

// ---- one pair (G, z)
static int n, cap[MAXN], qadj[MAXN][MAXN], order[MAXN], colour[MAXN];
static u64 invd[4][4];      // invd[k][a] = 1 / prod_{b <= k, b != a} (a - b)
static u64 lower[4][4][4];  // lower[k][d][a] = d'(k, a) / d'(k - d, a) if a <= k - d, else 0
static unsigned char *COL; static u64 *W; static long ncol, capcol;

static void enumerate(int i, u64 w) {
    if (i == n) {
        if (ncol == capcol) {
            capcol = capcol ? 2 * capcol : 1 << 14;
            COL = realloc(COL, (size_t)capcol * MAXN); W = realloc(W, (size_t)capcol * sizeof(u64));
            if (!COL || !W) { fprintf(stderr, "out of memory\n"); exit(2); }
        }
        for (int v = 0; v < n; v++) COL[ncol * MAXN + v] = (unsigned char)colour[v];
        W[ncol++] = w;
        return;
    }
    int v = order[i];
    for (int a = 0; a <= cap[v]; a++) {
        u64 x = mm(w, invd[cap[v]][a]);
        int ok = 1;
        for (int j = 0; j < i && ok; j++) {
            int u = order[j];
            if (!qadj[v][u]) continue;
            if (colour[u] == a) ok = 0;
            // factor (x_lo - x_hi) for the edge, lo < hi in local labels
            else x = mm(x, u < v ? fromint(colour[u] - a) : fromint(a - colour[u]));
        }
        if (!ok) continue;
        colour[v] = a;
        enumerate(i + 1, x);
    }
}

// returns 3, 21 or 111 for the kind of lowering that gave a nonzero coefficient, 0 if none did.
// With counting on it does not stop early: cnt[] gets the number of nonzero residues of each kind.
static int counting; static long cnt[3];
static int certify(void) {
    int first = 0;
    cnt[0] = cnt[1] = cnt[2] = 0;
    for (int v = 0; v < n; v++) {              // one vertex lowered by 3
        if (cap[v] < 3) continue;
        u64 s = 0;
        for (long j = 0; j < ncol; j++) s += mm(W[j], lower[3][3][COL[j * MAXN + v]]);
        if (s % MOD) { if (!counting) return 3; cnt[0]++; if (!first) first = 3; }
    }
    for (int a = 0; a < n; a++)                // one lowered by 2, another by 1
        for (int b = 0; b < n; b++) {
            if (a == b) continue;
            u64 s = 0;
            for (long j = 0; j < ncol; j++) {
                const unsigned char *c = COL + j * MAXN;
                u64 f = mm(lower[cap[a]][2][c[a]], lower[cap[b]][1][c[b]]);
                if (f) s = (s + mm(W[j], f)) % MOD;
            }
            if (s) { if (!counting) return 21; cnt[1]++; if (!first) first = 21; }
        }
    for (int a = 0; a < n; a++)                // three lowered by 1
        for (int b = a + 1; b < n; b++)
            for (int d = b + 1; d < n; d++) {
                u64 s = 0;
                for (long j = 0; j < ncol; j++) {
                    const unsigned char *c = COL + j * MAXN;
                    u64 f = mm(mm(lower[cap[a]][1][c[a]], lower[cap[b]][1][c[b]]), lower[cap[d]][1][c[d]]);
                    if (f) s = (s + mm(W[j], f)) % MOD;
                }
                if (s) { if (!counting) return 111; cnt[2]++; if (!first) first = 111; }
            }
    return first;
}

int main(int argc, char **argv) {
    if (argc < 2 || (strcmp(argv[1], "m4") && strcmp(argv[1], "deg3"))) { fprintf(stderr, "usage: planar_ns_check m4|deg3 < planar_code\n"); return 2; }
    int deg3 = !strcmp(argv[1], "deg3");
    counting = argc > 2 && !strcmp(argv[2], "count");
    for (int k = 0; k < 4; k++)
        for (int a = 0; a <= k; a++) {
            int p = 1;
            for (int b = 0; b <= k; b++) if (b != a) p *= a - b;
            invd[k][a] = inverse(fromint(p));
        }
    for (int k = 0; k < 4; k++)
        for (int d = 0; d <= k; d++)
            for (int a = 0; a < 4; a++) {
                if (a > k - d) { lower[k][d][a] = 0; continue; }
                // d'(k, a) / d'(k - d, a) = invd[k - d][a] / invd[k][a]
                lower[k][d][a] = mm(invd[k - d][a], inverse(invd[k][a]));
            }
    char header[16];
    if (fread(header, 1, 15, stdin) != 15 || memcmp(header, ">>planar_code<<", 15)) { fprintf(stderr, "bad header\n"); return 2; }
    long graphs = 0, pairs = 0, by3 = 0, by21 = 0, by111 = 0, unc = 0;
    while (read_graph(stdin, graphs + 1)) {
        graphs++;
        check_triangulation(graphs);
        int mind = MAXN, low = 0;
        for (int v = 0; v < N; v++) { if (deg[v] < mind) mind = deg[v]; if (deg[v] < 4) low++; }
        if (mind < 3) die("a vertex of degree < 3", graphs);
        if (!deg3 && mind < 4) die("m4 input has a vertex of degree < 4", graphs);
        for (int z = 0; z < N; z++) {
            if (deg3 && !(deg[z] == 3 && low == 1)) continue;
            int loc[MAXN], k = 0, m = deg[z], edges = 0;
            for (int v = 0; v < N; v++) loc[v] = v == z ? -1 : k++;
            n = N - 1;
            memset(qadj, 0, sizeof qadj);
            for (int v = 0; v < N; v++)
                for (int u = 0; u < N; u++)
                    if (v != z && u != z && adjm[v][u]) { qadj[loc[v]][loc[u]] = 1; edges++; }
            edges /= 2;
            if (edges != 3 * n - 3 - m) die("|E(Q)| is not 3n - 3 - m", graphs);
            int isb[MAXN];
            for (int v = 0; v < N; v++) if (v != z) { isb[loc[v]] = adjm[z][v]; cap[loc[v]] = adjm[z][v] ? 2 : 3; }
            int placed[MAXN] = {0};
            for (int i = 0; i < n; i++) {      // next vertex: most neighbours already placed
                int best = -1, bs = -1;
                for (int v = 0; v < n; v++) {
                    if (placed[v]) continue;
                    int s = 0;
                    for (int u = 0; u < n; u++) if (placed[u] && qadj[v][u]) s++;
                    if (s > bs) { bs = s; best = v; }
                }
                order[i] = best; placed[best] = 1;
            }
            ncol = 0;
            enumerate(0, 1);
            int kind = certify();
            pairs++;
            if (counting) printf("COUNT graph=%ld z=%d monomials=%ld,%ld,%ld\n", graphs, z, cnt[0], cnt[1], cnt[2]);
            if (kind == 3) by3++; else if (kind == 21) by21++; else if (kind == 111) by111++;
            else {
                unc++;
                printf("UNCERTIFIED graph=%ld N=%d z=%d m=%d gridcolourings=%ld edges=", graphs, N, z, m, ncol);
                for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (qadj[i][j]) printf("%d-%d,", i, j);
                printf(" boundary=");
                for (int i = 0; i < n; i++) if (isb[i]) printf("%d,", i);
                printf("\n");
                fflush(stdout);
            }
        }
    }
    fprintf(stderr, "SUMMARY mode=%s graphs=%ld pairs=%ld by3=%ld by21=%ld by111=%ld uncertified=%ld\n",
            argv[1], graphs, pairs, by3, by21, by111, unc);
    return 0;
}
