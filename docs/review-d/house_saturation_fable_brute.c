/*
 * house_saturation_fable_brute.c -- reviewer's cross-check (account D, claude-fable-5-2).
 * Counts ALL labelled house-saturated graphs on N <= 9 vertices (connected or not) by number of
 * edges, by a depth-first walk over the N(N-1)/2 pairs that abandons a branch as soon as the chosen
 * edges contain a house (every supergraph then has one).  No isomorphism code, no connectivity
 * assumption.  The counts must equal the sum of N!/|Aut| over the classes printed by
 * house_saturation_fable_gen.c (mode "orbits" of house_saturation_fable_check.py).
 * Usage: brute N
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

static int N, npairs, pa[40], pb[40];
static uint16_t adj[9];
static long long counts[40], housefree, disconnected;

static int has_house(void)
{
    for (int a = 0; a < N; a++) {
        unsigned na = adj[a];
        for (unsigned bs = na; bs; bs &= bs - 1) {
            int b = __builtin_ctz(bs);
            for (unsigned xs = na & adj[b]; xs; xs &= xs - 1) {
                int x = __builtin_ctz(xs);
                for (unsigned cs = adj[b] & ~((1u << a) | (1u << x)); cs; cs &= cs - 1) {
                    int c = __builtin_ctz(cs);
                    if (adj[c] & na & ~((1u << b) | (1u << x) | (1u << c))) return 1;
                }
            }
        }
    }
    return 0;
}

static void leaf(int edges)
{
    housefree++;
    for (int i = 0; i < npairs; i++) {
        int a = pa[i], b = pb[i];
        if (adj[a] >> b & 1) continue;
        adj[a] |= 1u << b; adj[b] |= 1u << a;
        int h = has_house();
        adj[a] &= ~(1u << b); adj[b] &= ~(1u << a);
        if (!h) return;
    }
    counts[edges]++;
    unsigned seen = 1, front = 1;
    while (front) { int x = __builtin_ctz(front); front &= front - 1; unsigned nw = adj[x] & ~seen; seen |= nw; front |= nw; }
    if (seen != (1u << N) - 1) disconnected++;
}

static void walk(int i, int edges)
{
    if (i == npairs) { leaf(edges); return; }
    walk(i + 1, edges);
    int a = pa[i], b = pb[i];
    adj[a] |= 1u << b; adj[b] |= 1u << a;
    if (!has_house()) walk(i + 1, edges + 1);
    adj[a] &= ~(1u << b); adj[b] &= ~(1u << a);
}

int main(int argc, char **argv)
{
    N = argc > 1 ? atoi(argv[1]) : 7;
    if (N < 2 || N > 9) return 2;
    for (int a = 0; a < N; a++) for (int b = a + 1; b < N; b++) { pa[npairs] = a; pb[npairs] = b; npairs++; }
    walk(0, 0);
    printf("brute N=%d: house-free labelled graphs %lld; house-saturated labelled graphs by edges: {", N, housefree);
    int first = 1;
    for (int e = 0; e <= npairs; e++) if (counts[e]) { printf("%s%d: %lld", first ? "" : ", ", e, counts[e]); first = 0; }
    printf("}; disconnected ones: %lld\n", disconnected);
    return 0;
}
