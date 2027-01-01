/* MODEL: claude-fable-5-2 */
/* Audit of problems/kneser_damage_number/offci/closed_family.cpp.
   Auditor: account D, model claude-fable-5-2, 2027-01-01.

   Question (PROOF.md, Lemma 2, all members near): is there a nonempty family D of at most B
   k-subsets of {0..n-1} such that every R in D has a point y outside R with every k-set F
   that contains y and misses R also in D?

   This program answers it in another way than closed_family.cpp:
     - no choice of the member with the fewest options: always the member of least index
       that has no label yet;
     - mode a: NO symmetry at all: every k-set is tried as the first member;
     - mode s: the two starts of closed_family.cpp (R0 = {0..k-1} with label k, F0 = {k..2k-1}
       with label 0 or 2k);
     - mode p: PLANTED WRONG: only the start with label 0;
     - mode q: PLANTED WRONG: only the start with label 2k;
     - mode o: PLANTED WRONG: mode a with "at most B - 1" in place of "at most B".
   Output: "exists SIZE" with the members, or "none", and the number of nodes.
   Needs C(n, k) <= 128.

     cc -O3 -o kneser_damage_number_audit_fable_own kneser_damage_number_audit_fable_own.c
     ./kneser_damage_number_audit_fable_own n k B mode                                        */
#include <stdio.h>
#include <stdlib.h>

typedef unsigned __int128 Set;

static int n, k, m, B;
static int V[128];
static Set star[128][16];
static long long nodes = 0;
static Set found;

static int count(Set s) {
    return __builtin_popcountll((unsigned long long)s) + __builtin_popcountll((unsigned long long)(s >> 64));
}
static int has(Set s, int i) { return (int)((s >> i) & 1); }

/* labelled = members whose label is already chosen (its star is inside D) */
static int search(Set D, Set labelled) {
    nodes++;
    if (count(D) > B) return 0;
    for (;;) {
        int r = -1;
        for (int i = 0; i < m; i++)
            if (has(D, i) && !has(labelled, i)) { r = i; break; }
        if (r < 0) { found = D; return 1; }
        /* already satisfied by some y? */
        int sat = 0;
        for (int y = 0; y < n && !sat; y++)
            if (!((V[r] >> y) & 1) && (star[r][y] & ~D) == 0) sat = 1;
        labelled |= (Set)1 << r;
        if (sat) continue;
        for (int y = 0; y < n; y++) {
            if ((V[r] >> y) & 1) continue;
            Set D2 = D | star[r][y];
            if (count(D2) > B) continue;
            if (search(D2, labelled)) return 1;
        }
        return 0;
    }
}

int main(int argc, char **argv) {
    if (argc < 5) return 2;
    n = atoi(argv[1]); k = atoi(argv[2]); B = atoi(argv[3]);
    char mode = argv[4][0];
    if (n > 16 || k < 1 || n < 2 * k + 1) return 2;
    m = 0;
    for (int s = 0; s < (1 << n); s++)
        if (__builtin_popcount(s) == k) { if (m >= 128) return 2; V[m++] = s; }
    for (int r = 0; r < m; r++)
        for (int y = 0; y < n; y++) {
            star[r][y] = 0;
            if ((V[r] >> y) & 1) continue;
            for (int f = 0; f < m; f++)
                if ((V[f] & V[r]) == 0 && ((V[f] >> y) & 1)) star[r][y] |= (Set)1 << f;
        }
    if (mode == 'o') B = B - 1;
    int yes = 0;
    if (mode == 'a' || mode == 'o') {
        for (int r0 = 0; r0 < m && !yes; r0++) yes = search((Set)1 << r0, 0);
    } else {
        int r0 = -1, f0 = -1;
        for (int r = 0; r < m; r++) {
            if (V[r] == (1 << k) - 1) r0 = r;
            if (V[r] == (((1 << k) - 1) << k)) f0 = r;
        }
        int ys[2] = {0, 2 * k};
        for (int t = 0; t < 2 && !yes; t++) {
            if (mode == 'p' && t == 1) continue;
            if (mode == 'q' && t == 0) continue;
            Set D = ((Set)1 << r0) | star[r0][k] | star[f0][ys[t]];
            Set lab = ((Set)1 << r0) | ((Set)1 << f0);
            yes = search(D, lab);
        }
    }
    if (yes) {
        printf("exists %d:", count(found));
        for (int i = 0; i < m; i++) if (has(found, i)) printf(" %d", V[i]);
        printf("\n");
    } else printf("none\n");
    printf("nodes %lld\n", nodes);
    return 0;
}
