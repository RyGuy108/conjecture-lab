/* Counts the labelled support patterns of Section 4 of Paper A (account D, claude-opus-5-6).

       cc -O2 -o choice_support_patterns docs/review-d/choice_support_patterns.c && ./choice_support_patterns

   Seven lists of four colours each. A pattern says, for each set S of at least two lists, how many colours lie in
   exactly the lists of S, so each list is in at most four of the counted sets; its other colours are its own.
   A family is admissible when no three colours meet all seven lists. As every list has a colour, that means: no set
   has five or more lists, no two sets together six or more, no three together seven. Patterns are visited one by one,
   as non-decreasing sequences of sets. */
#include <stdint.h>
#include <stdio.h>

typedef struct { uint64_t lo, hi; } Bits;
static Bits pair_ok[128], triple_ok[128][128], avoid[7];
static int sets[128], number, chosen[16], load[7];

static Bits and(Bits a, Bits b) { return (Bits){a.lo & b.lo, a.hi & b.hi}; }
static void put(Bits *b, int i) { if (i < 64) b->lo |= 1ULL << i; else b->hi |= 1ULL << (i - 64); }

static uint64_t count(int depth, Bits allowed) {
    uint64_t total = 1;
    while (allowed.lo | allowed.hi) {
        int s = allowed.lo ? __builtin_ctzll(allowed.lo) : 64 + __builtin_ctzll(allowed.hi);
        Bits next = and(allowed, pair_ok[s]); /* sets before s are already gone from allowed */
        for (int i = 0; i < depth; i++) next = and(next, triple_ok[s][chosen[i]]);
        for (int x = 0; x < 7; x++)
            if (sets[s] >> x & 1 && ++load[x] == 4) next = and(next, avoid[x]);
        chosen[depth] = s;
        total += count(depth + 1, next);
        for (int x = 0; x < 7; x++) load[x] -= sets[s] >> x & 1;
        if (s < 64) allowed.lo &= allowed.lo - 1; else allowed.hi &= allowed.hi - 1;
    }
    return total;
}

int main(void) {
    Bits all = {0, 0};
    for (int m = 1; m < 128; m++)
        if (__builtin_popcount(m) >= 2 && __builtin_popcount(m) <= 4) sets[number++] = m;
    for (int s = 0; s < number; s++) {
        put(&all, s);
        for (int x = 0; x < 7; x++) if (!(sets[s] >> x & 1)) put(&avoid[x], s);
        for (int t = 0; t < number; t++) {
            if (__builtin_popcount(sets[s] | sets[t]) <= 5) put(&pair_ok[s], t);
            for (int u = 0; u < number; u++)
                if ((sets[s] | sets[t] | sets[u]) != 127) put(&triple_ok[s][t], u);
        }
    }
    printf("%llu labelled support patterns\n", (unsigned long long)count(0, all));
    return 0;
}
