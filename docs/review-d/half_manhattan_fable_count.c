/* Reviewer's counter for problems/half_manhattan_polygons (account D, 2026-12-25).
 *
 * Written from the definition in STATEMENT.md: directed cycles on Z^2 in which a horizontal edge on a row of
 * even y goes east and on a row of odd y goes west, and a vertical edge goes either way; a(n) counts the cycles of
 * length 2n whose highest row is y = 0, up to horizontal translation.  The reformulation of STATEMENT.md (rows of
 * alternating parity on every vertical line) is not used anywhere: every edge is given its direction.
 *
 *   brute N          depth-first search for the cycles through the origin with no vertex above row 0 and none to
 *                    the left of the origin on row 0; prints a(2..N)
 *   sweep ORI F LMAX [noprune]
 *                    the cycles inside a strip with F vertices across, which use both sides of the strip, by a
 *                    sweep along the strip, layer by layer.  ORI = A: the layers are the rows y = 0, -1, -2, ...
 *                    (the strip is F - 1 wide; the cycle starts on row 0).  ORI = B: the layers are the columns
 *                    (the strip is the rows y = 0, ..., -(F - 1); the cycle starts on the first column).
 *                    Prints one line "ORI F layer length count" for every layer on which cycles close: `layer` is
 *                    the height of the cycle for A and its width for B.  LMAX is the largest length counted.
 *
 * The sweep keeps, for every vertex of the current layer, whether it is the end of a piece of the cycle built so
 * far, which end is its partner, and whether the piece is still missing an edge out of this vertex (a head) or an
 * edge into it (a tail).  The edges inside a layer are decided one at a time, from position 0 on, and states that
 * have become equal are added up after each; then every end must go on to the next layer.  A piece is closed
 * only when no other piece is left.
 *
 * Pruning (off with `noprune`): a state is dropped when its length plus a lower bound for the edges still needed
 * exceeds LMAX.  A wrong bound would lose cycles, so the counts with and without pruning are compared (`small`).  The bound: every line between two neighbouring positions across the strip with an odd number of
 * ends on one side must be crossed once more; a side of the strip not used yet costs twice the distance to the
 * nearest end; and since only cycles at least as long (A) or longer (B) than the strip is wide are wanted, every
 * layer still to come up to that one costs two edges.  The calling script uses only those cycles.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned __int128 u128;

static void print128(u128 v) {
    char buf[48];
    int i = 47;
    buf[i] = 0;
    if (v == 0) buf[--i] = '0';
    while (v) { buf[--i] = (char)('0' + (int)(v % 10)); v /= 10; }
    fputs(buf + i, stdout);
}

/* ------------------------------------------------------------------------------------------------ brute force */

#define BS 80
static unsigned char used[BS][BS];
static int bn;
static uint64_t bcount[64];

static int allowed(int x, int y, int dx, int dy) { /* may one step from (x, y) by (dx, dy)? y <= 0 */
    if (dy != 0) return 1;
    return ((y & 1) == 0) ? dx == 1 : dx == -1;
}

static void walk(int x, int y, int len) {
    static const int DX[4] = {1, -1, 0, 0}, DY[4] = {0, 0, 1, -1};
    for (int d = 0; d < 4; d++) {
        if (!allowed(x, y, DX[d], DY[d])) continue;
        int nx = x + DX[d], ny = y + DY[d];
        if (ny > 0 || (ny == 0 && nx < 0)) continue;
        if (nx == 0 && ny == 0) {
            if (len + 1 >= 4) bcount[(len + 1) / 2]++;
            continue;
        }
        if (len + 1 >= 2 * bn) continue;
        /* the way back to the origin needs at least |nx| + |ny| steps */
        if (len + 1 + abs(nx) + abs(ny) > 2 * bn) continue;
        if (used[nx + BS / 2][-ny]) continue;
        used[nx + BS / 2][-ny] = 1;
        walk(nx, ny, len + 1);
        used[nx + BS / 2][-ny] = 0;
    }
}

/* ------------------------------------------------------------------------------------------------------ sweep */

typedef struct { uint64_t key; u128 val; } Ent;
typedef struct { Ent *e; size_t cap, n; } Map;

static void map_init(Map *m, size_t cap) {
    m->cap = cap;
    m->n = 0;
    m->e = calloc(cap, sizeof(Ent));
    if (!m->e) { fprintf(stderr, "out of memory\n"); exit(3); }
}

static void map_add(Map *m, uint64_t key, u128 val);

static void map_grow(Map *m) {
    Map bigger;
    map_init(&bigger, m->cap * 2);
    for (size_t i = 0; i < m->cap; i++)
        if (m->e[i].key) map_add(&bigger, m->e[i].key, m->e[i].val);
    free(m->e);
    *m = bigger;
}

static void map_add(Map *m, uint64_t key, u128 val) {
    if ((m->n + 1) * 10 > m->cap * 6) map_grow(m);
    uint64_t h = key * 0x9E3779B97F4A7C15ull;
    h ^= h >> 29;
    size_t i = (size_t)(h & (m->cap - 1));
    while (m->e[i].key && m->e[i].key != key) i = (i + 1) & (m->cap - 1);
    if (!m->e[i].key) { m->e[i].key = key; m->n++; }
    m->e[i].val += val;
}

enum { FRESH = 0, HEAD = 1, TAIL = 2, DONE = 3 };

static int F, ORI, LMAX, PRUNE = 1, LAYER;
static int kind[32], mate[32];
static u128 cur_val;
static Map *target;
static u128 closed[512][160]; /* [layer][length] */
static size_t peak;

/* key: 2 bits a position (0 nothing, 1 left end and head, 2 left end and tail, 3 right end), then the two side
   flags, then one bit "the position whose next edge is decided now already has its two edges", then the length */
static uint64_t make_key(int flags, int len, int at) {
    uint64_t key = 0;
    for (int q = 0; q < F; q++) {
        uint64_t code = 0;
        if (kind[q] == HEAD || kind[q] == TAIL) code = mate[q] > q ? (kind[q] == HEAD ? 1 : 2) : 3;
        key |= code << (2 * q);
    }
    if (at >= 0 && kind[at] == DONE) key |= 1ull << 50;
    /* the top bit is always set: the table uses the key 0 for an empty place */
    return key | ((uint64_t)flags << 48) | ((uint64_t)len << 51) | (1ull << 63);
}

/* A lower bound for the edges still to come that cross the lines between neighbouring positions.  With an odd
   number of ends before a line, one more edge crosses it.  If no piece has an end on each side of the line and
   there are ends on both sides, the pieces on the two sides are still to be joined into one cycle, which takes
   two more edges across the line.  A side of the strip not used yet costs twice the distance to the nearest
   end, because the piece that will use it comes from an end and goes back to an end. */
static int lines_needed(int flags) {
    int need = 0, before = 0, open = 0, total = 0, first = -1, last = -1;
    for (int q = 0; q < F; q++)
        if (kind[q] == HEAD || kind[q] == TAIL) { total++; if (first < 0) first = q; last = q; }
    if (!total) return 0;
    for (int q = 0; q + 1 < F; q++) {
        if (kind[q] == HEAD || kind[q] == TAIL) {
            before++;
            open += mate[q] > q ? 1 : -1;
        }
        if (before & 1) need++;
        else if (open == 0 && before > 0 && before < total) need += 2;
    }
    if (!(flags & 1)) need += 2 * first;
    if (!(flags & 2)) need += 2 * (F - 1 - last);
    return need;
}

/* All edges of the layer are decided. Every end goes on to the next layer. */
static void emit(int len, int flags) {
    int ends = 0;
    for (int q = 0; q < F; q++) {
        if (kind[q] == HEAD || kind[q] == TAIL) {
            if (ORI == 'B') {
                /* the edge to the next column on row -q goes east when q is even: a head needs it to go east,
                   a tail needs it to go west */
                int east = (q & 1) == 0;
                if ((kind[q] == HEAD) != east) return;
            }
            ends++;
        }
    }
    if (ends == 0) return;
    len += ends;
    if (len > LMAX) return;
    if (PRUNE) {
        int need = lines_needed(flags);
        int wanted = ORI == 'A' ? F - 1 : F; /* the first layer on which a wanted cycle can close */
        if (wanted > LAYER + 1) need += 2 * (wanted - (LAYER + 1));
        if (len + need > LMAX) return;
    }
    for (int q = 0; q < F; q++)
        if (kind[q] == DONE) kind[q] = FRESH; /* the vertices of the next layer are fresh; the caller restores */
    map_add(target, make_key(flags, len, -1), cur_val);
}

/* The edges before position `at` are decided; the one after it is next. */
static void put(int at, int len, int flags) {
    if (len > LMAX) return;
    if (at == F - 1) {
        int saved[32];
        memcpy(saved, kind, sizeof saved);
        emit(len, flags);
        memcpy(kind, saved, sizeof saved);
        return;
    }
    if (PRUNE) {
        /* Lines across the strip: as in emit, with all ends, since an end stays an end until an edge not yet
           decided joins it, and such an edge is still to be counted.  Edges to the next layer: one for every end
           before `at` (its edges in this layer are decided), and two if a wanted cycle cannot close on this layer. */
        int need = lines_needed(flags), fixed = 0, any = 0;
        for (int q = 0; q < F; q++)
            if (kind[q] == HEAD || kind[q] == TAIL) { any = 1; if (q < at) fixed++; }
        int wanted = ORI == 'A' ? F - 1 : F;
        if (any && wanted > LAYER && fixed < 2) fixed = 2;
        need += fixed;
        if (wanted > LAYER + 1) need += 2 * (wanted - (LAYER + 1));
        if (len + need > LMAX) return;
    }
    int saved[32];
    memcpy(saved, kind, sizeof saved);
    for (int q = 0; q < at; q++)
        if (kind[q] == DONE) kind[q] = FRESH;
    map_add(target, make_key(flags, len, at), cur_val);
    memcpy(kind, saved, sizeof saved);
}

static void edge(int a, int b, int j, int len, int flags) { /* add the edge a -> b, where {a, b} = {j, j + 1} */
    if (!(kind[a] == FRESH || kind[a] == HEAD)) return;
    if (!(kind[b] == FRESH || kind[b] == TAIL)) return;
    if (len + 1 > LMAX) return;
    if (j == 0) flags |= 1;
    if (j + 1 == F - 1) flags |= 2;
    if (kind[a] == HEAD && kind[b] == TAIL && mate[a] == b) {
        for (int q = 0; q < F; q++)
            if (q != a && q != b && (kind[q] == HEAD || kind[q] == TAIL)) return;
        if (flags == 3) closed[LAYER][len + 1] += cur_val;
        return;
    }
    int t = kind[a] == HEAD ? mate[a] : a, h = kind[b] == TAIL ? mate[b] : b;
    int ka = kind[a], kb = kind[b], ma = mate[a], mb = mate[b], mt = mate[t], mh = mate[h];
    kind[a] = ka == HEAD ? DONE : TAIL;
    kind[b] = kb == TAIL ? DONE : HEAD;
    mate[t] = h;
    mate[h] = t;
    put(j + 1, len + 1, flags);
    mate[t] = mt;
    mate[h] = mh;
    mate[a] = ma;
    mate[b] = mb;
    kind[a] = ka;
    kind[b] = kb;
}

static void decide(int j, int len, int flags) { /* the edge between the positions j and j + 1 */
    put(j + 1, len, flags);
    if (ORI == 'A') {
        /* positions are x; the layer is the row y = -LAYER: east on even rows */
        if ((LAYER & 1) == 0) edge(j, j + 1, j, len, flags);
        else edge(j + 1, j, j, len, flags);
    } else {
        edge(j, j + 1, j, len, flags);
        edge(j + 1, j, j, len, flags);
    }
}

static void load(uint64_t key, int at) {
    int stack[32], top = 0;
    for (int q = 0; q < F; q++) {
        int code = (int)((key >> (2 * q)) & 3);
        mate[q] = -1;
        if (code == 0) kind[q] = FRESH;
        else if (code == 3) {
            int p = stack[--top];
            mate[q] = p;
            mate[p] = q;
            kind[q] = kind[p] == HEAD ? TAIL : HEAD;
        } else {
            kind[q] = code == 1 ? HEAD : TAIL;
            stack[top++] = q;
        }
    }
    if ((key >> 50) & 1) kind[at] = DONE;
}

static int sweep(void) {
    Map cur, nxt;
    map_init(&cur, 1 << 10);
    for (int q = 0; q < F; q++) { kind[q] = FRESH; mate[q] = -1; }
    map_add(&cur, 1ull << 63, 1); /* layer 0, nothing yet */
    for (LAYER = 0; cur.n; LAYER++) {
        if (LAYER >= 511) { fprintf(stderr, "too many layers\n"); return 3; }
        for (int j = 0; j + 1 < F; j++) {
            map_init(&nxt, 1 << 10);
            target = &nxt;
            for (size_t i = 0; i < cur.cap; i++) {
                if (!cur.e[i].key) continue;
                uint64_t key = cur.e[i].key & ~(1ull << 63);
                load(key, j);
                cur_val = cur.e[i].val;
                decide(j, (int)(key >> 51), (int)((key >> 48) & 3));
            }
            if (nxt.n > peak) peak = nxt.n;
            free(cur.e);
            cur = nxt;
        }
    }
    for (int layer = 0; layer < 512; layer++)
        for (int len = 0; len <= LMAX; len++)
            if (closed[layer][len]) {
                printf("%c %d %d %d ", ORI, F, layer, len);
                print128(closed[layer][len]);
                printf("\n");
            }
    fprintf(stderr, "%c F=%d LMAX=%d: at most %zu states at a time\n", ORI, F, LMAX, peak);
    return 0;
}

int main(int argc, char **argv) {
    if (argc == 3 && !strcmp(argv[1], "brute")) {
        bn = atoi(argv[2]);
        if (bn < 2 || bn > 18) return 2;
        used[BS / 2][0] = 1;
        walk(0, 0, 0);
        for (int n = 2; n <= bn; n++) printf("%d %llu\n", n, (unsigned long long)bcount[n]);
        return 0;
    }
    if (argc >= 5 && !strcmp(argv[1], "sweep")) {
        ORI = argv[2][0];
        F = atoi(argv[3]);
        LMAX = atoi(argv[4]);
        if (argc >= 6 && !strcmp(argv[5], "noprune")) PRUNE = 0;
        if ((ORI != 'A' && ORI != 'B') || F < 2 || F > 24 || LMAX < 4 || LMAX > 150) return 2;
        return sweep();
    }
    fprintf(stderr, "usage: brute N | sweep A|B F LMAX [noprune]\n");
    return 2;
}
