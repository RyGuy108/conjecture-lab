/* The damage number of the Kneser graph KG(n, k), straight from the rules of the game.
 *
 * Written by the reviewer, account D (model claude-fable-5-2), for the review of problems/kneser_damage_number.
 * It uses no lemma of PROOF.md and nothing from that folder.
 *
 *   cc -O3 -o game kneser_damage_number_fable_game.c && ./game N K        (at most 21 vertices: KG(5,2), KG(6,2), KG(7,2))
 *
 * Rules (STATEMENT.md). The cop chooses a vertex, then the robber. In each round the cop moves to a neighbour or
 * stays, then the robber does. The cop catches the robber by being on its vertex. A vertex is damaged if the robber is
 * on it at the end of a round (or after choosing the start) and is not caught in the next cop move. The cop wants few
 * damaged vertices, the robber many.
 *
 * States. V[W][c][r] is the value when the set W is damaged, the robber stands on r in W (so r is damaged already),
 * the cop on c != r, and the robber is to move. The robber moves to r2 in N[r] (it may stay). Then the cop moves to
 * c2 in N[c]. If r2 is in N[c] the cop catches the robber and the game ends with |W| damaged vertices, so such a move
 * gains nothing and is left out. Otherwise r2 is damaged after the cop's move, and the play goes on from
 * (W + r2, c2, r2) with the robber to move; the cop picks the c2 with the least value.
 *
 *   V[W][c][r] = max( |W| , max over r2 in N[r] - N[c] of  min over c2 in N[c] of V[W + r2][c2][r2] ).
 *
 * The damaged set only grows, so the sets are treated from the largest to the smallest. Inside one set W the equation
 * refers to itself (r2 in W). A play that stays in W for ever damages |W| vertices, so the value is the LEAST solution:
 * start from |W| and repeat until nothing changes.
 *
 * Start. The cop chooses c0, the robber r0. If r0 is in N[c0] it is caught at once: 0. Otherwise the cop moves to c2
 * in N[c0], r0 is damaged, and the robber is to move: min over c2 of V[{r0}][c2][r0].
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXV 21

static int nv, kk;
static uint32_t vert[MAXV];  /* the k-sets as bit masks of points */
static uint32_t closed[MAXV]; /* N[v] as a bit mask of vertices */
static int nb[MAXV][MAXV], deg[MAXV];
static uint8_t *V;

static inline uint8_t *at(uint32_t W) { return V + (size_t)W * nv * nv; }

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: game N K\n"); return 2; }
    int n = atoi(argv[1]);
    kk = atoi(argv[2]);
    nv = 0;
    for (uint32_t s = 0; s < (1u << n); s++)
        if (__builtin_popcount(s) == kk) {
            if (nv == MAXV) { fprintf(stderr, "too many vertices\n"); return 2; }
            vert[nv++] = s;
        }
    for (int a = 0; a < nv; a++) {
        closed[a] = 1u << a;
        deg[a] = 0;
        nb[a][deg[a]++] = a; /* staying comes first */
        for (int b = 0; b < nv; b++)
            if (b != a && !(vert[a] & vert[b])) { closed[a] |= 1u << b; nb[a][deg[a]++] = b; }
    }
    size_t bytes = ((size_t)1 << nv) * nv * nv;
    V = malloc(bytes);
    if (!V) { fprintf(stderr, "no memory for %zu bytes\n", bytes); return 2; }
    memset(V, 0, bytes);
    uint8_t M[MAXV][MAXV]; /* M[c][r2] = min over c2 in N[c] of V[W][c2][r2], for r2 in W */
    unsigned long long sweeps = 0, sets = 0;
    for (int size = nv; size >= 1; size--) {
        uint32_t W = (1u << size) - 1, last = W << (nv - size);
        for (;;) {
            uint8_t *cur = at(W);
            sets++;
            /* the part that does not change: the robber stays inside W, value |W|; or leaves W */
            static uint8_t base[MAXV][MAXV];
            for (int c = 0; c < nv; c++)
                for (int r = 0; r < nv; r++) {
                    if (!(W >> r & 1) || c == r) continue;
                    uint8_t best = (uint8_t)size;
                    for (int j = 0; j < deg[r]; j++) {
                        int r2 = nb[r][j];
                        if ((closed[c] >> r2 & 1) || (W >> r2 & 1)) continue; /* caught, or inside W (below) */
                        uint8_t *up = at(W | 1u << r2);
                        uint8_t low = 255;
                        for (int i = 0; i < deg[c]; i++) {
                            uint8_t v = up[nb[c][i] * nv + r2];
                            if (v < low) low = v;
                        }
                        if (low > best) best = low;
                    }
                    base[c][r] = best;
                    cur[c * nv + r] = best;
                }
            for (int changed = 1; changed;) {
                changed = 0;
                sweeps++;
                for (int c = 0; c < nv; c++)
                    for (int r2 = 0; r2 < nv; r2++) {
                        if (!(W >> r2 & 1) || (closed[c] >> r2 & 1)) continue;
                        uint8_t low = 255;
                        for (int i = 0; i < deg[c]; i++) {
                            uint8_t v = cur[nb[c][i] * nv + r2]; /* c2 != r2, as r2 is not in N[c] */
                            if (v < low) low = v;
                        }
                        M[c][r2] = low;
                    }
                for (int c = 0; c < nv; c++)
                    for (int r = 0; r < nv; r++) {
                        if (!(W >> r & 1) || c == r) continue;
                        uint8_t best = cur[c * nv + r];
                        for (int j = 0; j < deg[r]; j++) {
                            int r2 = nb[r][j];
                            if ((closed[c] >> r2 & 1) || !(W >> r2 & 1)) continue;
                            if (M[c][r2] > best) best = M[c][r2];
                        }
                        if (best != cur[c * nv + r]) { cur[c * nv + r] = best; changed = 1; }
                    }
            }
            if (W == last) break;
            uint32_t t = W | (W - 1); /* the next set of the same size */
            W = (t + 1) | (((~t & -~t) - 1) >> (__builtin_ctz(W) + 1));
        }
    }
    int value = 255, values_c0[MAXV];
    for (int c0 = 0; c0 < nv; c0++) {
        int worst = 0;
        for (int r0 = 0; r0 < nv; r0++) {
            if (closed[c0] >> r0 & 1) continue;
            int low = 255;
            uint8_t *cur = at(1u << r0);
            for (int i = 0; i < deg[c0]; i++)
                if (cur[nb[c0][i] * nv + r0] < low) low = cur[nb[c0][i] * nv + r0];
            if (low > worst) worst = low;
        }
        values_c0[c0] = worst;
        if (worst < value) value = worst;
    }
    int same = 1;
    for (int c0 = 0; c0 < nv; c0++) same &= values_c0[c0] == value;
    printf("KG(%d,%d): %d vertices, %llu damaged sets, %llu sweeps; damage number %d; the same for every start of the cop: %s\n", n, kk,
           nv, sets, sweeps, value, same ? "yes" : "NO");
    return same ? 0 : 1;
}
