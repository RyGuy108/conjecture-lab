/* fill.c -- exhaustive generation of plane graphs obtained by filling the
 * complement of a fixed core with new faces of allowed sizes.
 *
 * The complement of the core is one open disk ("region"). We repeatedly take
 * the region with the shortest boundary and the face F on the region side of
 * its first boundary edge (b0,b1). F is b0,b1,y1..y_{k-2}; each y is a new
 * vertex or a later boundary vertex (increasing boundary index). Placing F
 * splits the region into sub-regions. Since F is determined by the final
 * plane graph, every completion is produced exactly once per labelled core.
 *
 * Every completed graph (simple, min degree >= 3) is tested: 3-connected,
 * Hamiltonian, and for each vertex v whether G-v is Hamiltonian.
 *
 * usage: fill core_file NV Q P [jobs job splitdepth] [outprefix]
 *   NV = final vertex count, Q = number of new 4-faces, P = new 5-faces.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXV 64
#define MAXR 24
#define MAXL 64

typedef uint64_t set;

static int NV, nv;               /* target / current vertex count */
static unsigned char adj[MAXV][MAXV];
static int deg[MAXV];
static int Qrem, Prem;           /* remaining 4- and 5-faces */
static int E2total;              /* final 2E */
static int Tsum;                 /* sum over all NV slots of max(deg,3) */
static int jobs = 1, job = 0, splitdepth = 0;
static long long splitcount = 0;
static long long ncomplete = 0, nnotham = 0, nnot3c = 0, nhypo = 0, nalmost = 0;
static int bestbad = 999;
static FILE *fhypo, *falmost, *fnear;
#define MAXF 80
static int fcyc[MAXF][8], fsz[MAXF], nfaces = 0;
static FILE *fjson;

typedef struct {
    int nreg;
    int len[MAXR];
    unsigned char v[MAXR][MAXL];
} State;

/* ---------------- Hamiltonicity ---------------- */
static set nb[MAXV];
static int hn;
static set hfull;
static int hstart;

static int hdfs(int x, set vis, int cnt)
{
    if (cnt == hn) return (nb[x] >> hstart) & 1;
    set cand = nb[x] & ~vis;
    /* forced moves: an unvisited vertex with only one free neighbour besides x
       must be visited next -- keep it simple: just a degree check */
    set rest = hfull & ~vis;
    /* prune: every unvisited vertex needs >= 2 neighbours among unvisited+ends */
    set ends = ((set)1 << x) | ((set)1 << hstart);
    set r = rest;
    while (r) {
        int y = __builtin_ctzll(r); r &= r - 1;
        set av = nb[y] & (rest | ends);
        int c = __builtin_popcountll(av);
        if (c < 2) return 0;
        if (c == 2 && !(av & ((set)1 << x)) && cnt < hn - 1) {
            /* fine */
        }
    }
    /* if some unvisited neighbour of x has exactly 2 options one being x, go there */
    set c2 = cand;
    while (c2) {
        int y = __builtin_ctzll(c2); c2 &= c2 - 1;
        set av = nb[y] & (rest | ends);
        if (__builtin_popcountll(av) == 2 && y != hstart) {
            /* y must be entered from x or from its other option; try y first */
            if (hdfs(y, vis | ((set)1 << y), cnt + 1)) return 1;
            cand &= ~((set)1 << y);
            /* if y's only other option is also an end it cannot be fixed later */
        }
    }
    while (cand) {
        int y = __builtin_ctzll(cand); cand &= cand - 1;
        if (hdfs(y, vis | ((set)1 << y), cnt + 1)) return 1;
    }
    return 0;
}

/* is the graph on vertex set S (with nb restricted) Hamiltonian? */
static int hamS(set S)
{
    hfull = S;
    hn = __builtin_popcountll(S);
    /* start at a vertex of minimum degree in S */
    int best = -1, bd = 99;
    set s = S;
    while (s) {
        int y = __builtin_ctzll(s); s &= s - 1;
        int d = __builtin_popcountll(nb[y] & S);
        if (d < 2) return 0;
        if (d < bd) { bd = d; best = y; }
    }
    hstart = best;
    /* restrict nb to S */
    set save[MAXV];
    for (int i = 0; i < nv; i++) { save[i] = nb[i]; nb[i] &= S; }
    int r = hdfs(best, (set)1 << best, 1);
    for (int i = 0; i < nv; i++) nb[i] = save[i];
    return r;
}

static int connected_without(set S)
{
    if (!S) return 1;
    int s = __builtin_ctzll(S);
    set seen = (set)1 << s, fr = seen;
    while (fr) {
        int y = __builtin_ctzll(fr); fr &= fr - 1;
        set nw = nb[y] & S & ~seen;
        seen |= nw; fr |= nw;
    }
    return seen == S;
}

static int threeconn(void)
{
    set all = (nv == 64) ? ~(set)0 : (((set)1 << nv) - 1);
    for (int a = 0; a < nv; a++)
        for (int b = a + 1; b < nv; b++)
            if (!connected_without(all & ~((set)1 << a) & ~((set)1 << b))) return 0;
    return 1;
}

static void write_g6(FILE *f)
{
    char buf[1024];
    int p = 0;
    buf[p++] = 63 + nv;
    int k = 0, x = 0;
    for (int j = 1; j < nv; j++)
        for (int i = 0; i < j; i++) {
            x = (x << 1) | adj[i][j];
            if (++k == 6) { buf[p++] = 63 + x; k = 0; x = 0; }
        }
    if (k) { x <<= (6 - k); buf[p++] = 63 + x; }
    buf[p] = 0;
    fprintf(f, "%s\n", buf);
    fflush(f);
}

static void complete(void)
{
    ncomplete++;
    for (int i = 0; i < nv; i++) {
        nb[i] = 0;
        for (int j = 0; j < nv; j++) if (adj[i][j]) nb[i] |= (set)1 << j;
    }
    set all = ((set)1 << nv) - 1;
    if (hamS(all)) return;
    if (!threeconn()) { nnot3c++; return; }
    nnotham++;
    int bad = 0, badv = -1, badlist[MAXV];
    for (int v = 0; v < nv; v++) {
        if (!hamS(all & ~((set)1 << v))) {
            badlist[bad] = v; bad++; badv = v;
            if (bad > bestbad + 3 && bad > 3) break;
        }
    }
    if (bad == 0) { nhypo++; write_g6(fhypo); fprintf(stderr, "HYPO FOUND\n"); }
    else if (bad == 1) { nalmost++; write_g6(falmost); }
    if (bad < bestbad) { bestbad = bad; fprintf(stderr, "best bad %d (v%d) at complete #%lld\n", bad, badv, ncomplete); }
    if (bad <= 2 && fnear) write_g6(fnear);
    if (bad <= 1 && fjson) {
        fprintf(fjson, "{\"n\": %d, \"bad\": [", nv);
        for (int i = 0; i < bad; i++) fprintf(fjson, "%s%d", i ? ", " : "", badlist[i]);
        fprintf(fjson, "], \"faces\": [");
        for (int i = 0; i < nfaces; i++) {
            fprintf(fjson, "%s[", i ? ", " : "");
            for (int t = 0; t < fsz[i]; t++) fprintf(fjson, "%s%d", t ? ", " : "", fcyc[i][t]);
            fprintf(fjson, "]");
        }
        fprintf(fjson, "]}\n");
        fflush(fjson);
    }
}

/* ---------------- generation ---------------- */
static int maxsize_ok(void)
{
    return Tsum <= E2total;
}
static int maxsize_ok_slow(void)
{
    /* sum of max(deg,3) over existing vertices + 3 per future vertex <= 2E */
    int s = 0;
    for (int i = 0; i < nv; i++) s += deg[i] < 3 ? 3 : deg[i];
    s += 3 * (NV - nv);
    return s <= E2total;
}

static void addedge(int a, int b) { adj[a][b] = adj[b][a] = 1; Tsum += (deg[a] >= 3) + (deg[b] >= 3); deg[a]++; deg[b]++; }
static void deledge(int a, int b) { adj[a][b] = adj[b][a] = 0; deg[a]--; deg[b]--; Tsum -= (deg[a] >= 3) + (deg[b] >= 3); }

static void fill(State *st, int depth);

/* place face F given by sequence ys; all edges of F are already in the graph */
static void place(State *st, int r, int k, int *ys, int nnew, int depth)
{
    int L = st->len[r];
    unsigned char *B = st->v[r];
    int cyc[8], isb[8], bidx[8];
    cyc[0] = B[0]; isb[0] = 1; bidx[0] = L;
    cyc[1] = B[1]; isb[1] = 1; bidx[1] = 1;
    int t = 0;
    for (int j = 0; j < k - 2; j++) {
        if (ys[j] < 0) { cyc[2 + j] = nv + t; t++; isb[2 + j] = 0; bidx[2 + j] = -1; }
        else { cyc[2 + j] = B[ys[j]]; isb[2 + j] = 1; bidx[2 + j] = ys[j]; }
    }
    int oldnv = nv;
    nv += nnew;
    State ns;
    ns.nreg = 0;
    int ok = 1;
    int pos = 1;
    /* new sub-regions first (into the tail of ns after copying others later) */
    int tmpn = 0, tmplen[8];
    unsigned char tmpv[8][MAXL];
    while (pos < k) {
        int q = pos + 1;
        while (q < k && !isb[q]) q++;
        int ia = bidx[pos];
        int ib = (q == k) ? L : bidx[q];
        int nn = q - pos - 1;
        if (!(nn == 0 && ib == ia + 1)) {
            int m = 0;
            unsigned char *R = tmpv[tmpn];
            for (int u = ia; u <= ib; u++) R[m++] = B[u % L];
            for (int u = q - 1; u > pos; u--) R[m++] = cyc[u];
            if (m < 3) { ok = 0; break; }
            tmplen[tmpn++] = m;
        }
        pos = q;
    }
    if (ok && st->nreg - 1 + tmpn > MAXR) ok = 0;
    if (ok) {
        for (int i = 0; i < k && ok; i++) if (isb[i]) {
            int x = cyc[i];
            if (deg[x] >= 3) continue;
            int found = 0;
            for (int q2 = 0; q2 < tmpn && !found; q2++)
                for (int u = 0; u < tmplen[q2]; u++) if (tmpv[q2][u] == x) { found = 1; break; }
            for (int q2 = 0; q2 < st->nreg && !found; q2++) if (q2 != r)
                for (int u = 0; u < st->len[q2]; u++) if (st->v[q2][u] == x) { found = 1; break; }
            if (!found) ok = 0;
        }
    }
    if (ok) {
        for (int q = 0; q < st->nreg; q++) if (q != r) {
            ns.len[ns.nreg] = st->len[q];
            memcpy(ns.v[ns.nreg], st->v[q], st->len[q]);
            ns.nreg++;
        }
        for (int q = 0; q < tmpn; q++) {
            ns.len[ns.nreg] = tmplen[q];
            memcpy(ns.v[ns.nreg], tmpv[q], tmplen[q]);
            ns.nreg++;
        }
        if (k == 4) Qrem--; else Prem--;
        fsz[nfaces] = k;
        for (int u = 0; u < k; u++) fcyc[nfaces][u] = cyc[u];
        nfaces++;
        fill(&ns, depth + 1);
        nfaces--;
        if (k == 4) Qrem++; else Prem++;
    }
    nv = oldnv;
}

/* choose y_j; prevv/prevb: previous F vertex and its boundary index (-1 if new).
   Edges of F are added as they are fixed, so the degree bound prunes early. */
static void gen(State *st, int r, int k, int *ys, int j, int last, int nnew, int depth, int prevv, int prevb)
{
    int L = st->len[r];
    unsigned char *B = st->v[r];
    if (j == k - 2) {
        int b0 = B[0];
        if (prevb == L - 1) { place(st, r, k, ys, nnew, depth); return; }
        if (prevb >= 0 && adj[prevv][b0]) return;
        addedge(prevv, b0);
        if (Tsum <= E2total) place(st, r, k, ys, nnew, depth);
        deledge(prevv, b0);
        return;
    }
    if (nv + nnew < NV) {
        int id = nv + nnew;
        ys[j] = -1;
        addedge(prevv, id);
        if (Tsum <= E2total) gen(st, r, k, ys, j + 1, last, nnew + 1, depth, id, -1);
        deledge(prevv, id);
    }
    for (int m = last + 1; m < L; m++) {
        int v = B[m];
        ys[j] = m;
        if (prevb >= 0 && m == prevb + 1) {
            gen(st, r, k, ys, j + 1, m, nnew, depth, v, m);
            continue;
        }
        if (prevb >= 0 && adj[prevv][v]) continue;
        addedge(prevv, v);
        if (Tsum <= E2total) gen(st, r, k, ys, j + 1, m, nnew, depth, v, m);
        deledge(prevv, v);
    }
}

static void fill(State *st, int depth)
{
    if (st->nreg == 0) {
        if (nv == NV && Qrem == 0 && Prem == 0) complete();
        return;
    }
    if (Qrem + Prem < st->nreg) return;
    /* identity check: sum(L-2) + 2*(NV-nv) == 2Q + 3P */
    int s = 0;
    for (int q = 0; q < st->nreg; q++) s += st->len[q] - 2;
    if (s + 2 * (NV - nv) != 2 * Qrem + 3 * Prem) return;
    if (depth == splitdepth && jobs > 1) {
        if ((splitcount++ % jobs) != job) return;
    }
    int r = 0;
    for (int q = 1; q < st->nreg; q++) if (st->len[q] < st->len[r]) r = q;
    int ys[8];
    if (Qrem > 0) gen(st, r, 4, ys, 0, 1, 0, depth, st->v[r][1], 1);
    if (Prem > 0) gen(st, r, 5, ys, 0, 1, 0, depth, st->v[r][1], 1);
}

int main(int argc, char **argv)
{
    if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "r");
    NV = atoi(argv[2]); Qrem = atoi(argv[3]); Prem = atoi(argv[4]);
    if (argc >= 8) { jobs = atoi(argv[5]); job = atoi(argv[6]); splitdepth = atoi(argv[7]); }
    const char *pre = argc >= 9 ? argv[8] : "out";
    int n, m;
    if (fscanf(f, "%d %d", &n, &m) != 2) return 1;
    nv = n;
    int coreq = 0;
    for (int i = 0; i < m; i++) { int a, b; if (fscanf(f, "%d %d", &a, &b) != 2) return 1; addedge(a, b); }
    State st; st.nreg = 1;
    if (fscanf(f, "%d", &st.len[0]) != 1) return 1;
    for (int i = 0; i < st.len[0]; i++) { int x; if (fscanf(f, "%d", &x) != 1) return 1; st.v[0][i] = x; }
    {   /* optional core faces: lines "F a b c d" */
        char tag[8];
        while (fscanf(f, "%7s", tag) == 1 && tag[0] == 'F') {
            int k = 4;
            for (int t = 0; t < k; t++) if (fscanf(f, "%d", &fcyc[nfaces][t]) != 1) return 1;
            fsz[nfaces++] = k;
        }
    }
    fclose(f);
    /* core faces: Euler for the core disk: F_core = 1 - n + m ; count core edge ends */
    Tsum = 0;
    for (int i = 0; i < NV; i++) Tsum += deg[i] < 3 ? 3 : deg[i];
    int fcore = 1 - n + m;
    (void)coreq;
    /* final 2E = 2*(core edges) + new edge ends... use Euler on sphere:
       F = fcore + Q + P, E = NV + F - 2 */
    int F = fcore + Qrem + Prem;
    E2total = 2 * (NV + F - 2);
    char fn[256];
    snprintf(fn, sizeof fn, "%s.hypo.g6", pre); fhypo = fopen(fn, "w");
    snprintf(fn, sizeof fn, "%s.almost.g6", pre); falmost = fopen(fn, "w");
    snprintf(fn, sizeof fn, "%s.near.g6", pre); fnear = fopen(fn, "w");
    snprintf(fn, sizeof fn, "%s.witness.jsonl", pre); fjson = fopen(fn, "w");
    fprintf(stderr, "core n=%d m=%d boundary=%d, NV=%d Q=%d P=%d, 2E=%d\n", n, m, st.len[0], NV, Qrem, Prem, E2total);
    fill(&st, 0);
    printf("complete %lld notham_3conn %lld notham_not3conn %lld hypo %lld almost %lld bestbad %d splitnodes %lld\n",
           ncomplete, nnotham, nnot3c, nhypo, nalmost, bestbad, splitcount);
    return 0;
}
