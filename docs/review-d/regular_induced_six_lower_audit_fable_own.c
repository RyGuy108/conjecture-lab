/* MODEL: claude-fable-5-2 */
/* Audit of the Cayley screen of problems/regular_induced_six_lower (cayley.c, search.py).
   Auditor: account D, model claude-fable-5-2, 2027-01-01.  Written without cayley.c open.

   Input (stdin): n, then the n*n multiplication table t[i][j] = index of g_i * g_j.
   The program checks the group axioms itself, finds the classes {g, g^-1}, g != 1, and for
   every union S of classes builds the graph and looks for a regular induced subgraph on 6
   vertices.  Modes:
     full   g_i ~ g_j iff g_i^-1 g_j in S; every 6-set is tested (the definition of R_6)
     v0     the same graph; only the 6-sets that contain vertex 0 (the folder's reduction)
     v0123  PLANTED WRONG: only the 6-sets that contain vertices 0, 1, 2 and 3
     ffull  PLANTED: the Cayley graph with vertex 0 made adjacent to every other vertex (not
            vertex-transitive in general); every 6-set
     fv0    the same changed graph; only the 6-sets that contain vertex 0
     sfull, sv0  the graph g_i ~ g_j iff g_i g_j in S or g_j g_i in S (not left-invariant);
            every 6-set, and only the 6-sets through vertex 0
   Output: "PASS mask" for each S with no regular 6-set found, then "SUMMARY n k passes". */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n, t[40][40], inv[40], cl[40], k;
static uint32_t adj[40];

static int regular6(const int *s) {
    uint32_t m = 0;
    for (int i = 0; i < 6; i++) m |= 1u << s[i];
    int d = __builtin_popcount(adj[s[0]] & m);
    for (int i = 1; i < 6; i++)
        if (__builtin_popcount(adj[s[i]] & m) != d) return 0;
    return 1;
}

/* need = number of forced first vertices (0: none, 1: vertex 0, 4: vertices 0, 1, 2, 3) */
static int has_regular(int need) {
    int s[6];
    for (s[0] = 0; s[0] < n; s[0]++) {
        if (need >= 1 && s[0] != 0) break;
        for (s[1] = s[0] + 1; s[1] < n; s[1]++) {
            if (need >= 2 && s[1] != 1) break;
            for (s[2] = s[1] + 1; s[2] < n; s[2]++) {
                if (need >= 3 && s[2] != 2) break;
                for (s[3] = s[2] + 1; s[3] < n; s[3]++) {
                    if (need >= 4 && s[3] != 3) break;
                    for (s[4] = s[3] + 1; s[4] < n; s[4]++)
                        for (s[5] = s[4] + 1; s[5] < n; s[5]++)
                            if (regular6(s)) return 1;
                }
            }
        }
    }
    return 0;
}

int main(int argc, char **argv) {
    const char *mode = argc > 1 ? argv[1] : "full";
    if (scanf("%d", &n) != 1 || n < 1 || n > 32) return 2;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (scanf("%d", &t[i][j]) != 1 || t[i][j] < 0 || t[i][j] >= n) return 2;
    /* group axioms */
    int e = -1;
    for (int i = 0; i < n && e < 0; i++) {
        int ok = 1;
        for (int j = 0; j < n; j++) if (t[i][j] != j || t[j][i] != j) ok = 0;
        if (ok) e = i;
    }
    if (e < 0) { fprintf(stderr, "no identity\n"); return 3; }
    for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) for (int c = 0; c < n; c++)
        if (t[t[a][b]][c] != t[a][t[b][c]]) { fprintf(stderr, "not associative\n"); return 3; }
    for (int a = 0; a < n; a++) {
        inv[a] = -1;
        for (int b = 0; b < n; b++) if (t[a][b] == e && t[b][a] == e) inv[a] = b;
        if (inv[a] < 0) { fprintf(stderr, "no inverse\n"); return 3; }
    }
    k = 0;
    for (int a = 0; a < n; a++) cl[a] = -1;
    for (int a = 0; a < n; a++) {
        if (a == e || cl[a] >= 0) continue;
        cl[a] = cl[inv[a]] = k++;
    }
    int sum = (mode[0] == 's');
    int flip = (mode[0] == 'f' && mode[1] != 'u');
    int need = strcmp(mode, "full") == 0 || strcmp(mode, "sfull") == 0 || strcmp(mode, "ffull") == 0 ? 0
             : strcmp(mode, "v0123") == 0 ? 4 : 1;
    long passes = 0;
    for (uint64_t mask = 0; mask < (1ULL << k); mask++) {
        for (int i = 0; i < n; i++) {
            adj[i] = 0;
            for (int j = 0; j < n; j++) {
                if (i == j) continue;
                int in;
                if (!sum) {
                    int g = t[inv[i]][j];
                    in = (int)((mask >> cl[g]) & 1);
                } else {
                    int g = t[i][j], h = t[j][i];
                    in = (g != e && ((mask >> cl[g]) & 1)) || (h != e && ((mask >> cl[h]) & 1));
                }
                if (in) adj[i] |= 1u << j;
            }
        }
        if (flip) for (int j = 1; j < n; j++) { adj[0] |= 1u << j; adj[j] |= 1u; }
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++)
            if (((adj[i] >> j) & 1) != ((adj[j] >> i) & 1)) { fprintf(stderr, "not symmetric\n"); return 3; }
        if (has_regular(need)) continue;
        passes++;
        printf("PASS %llu\n", (unsigned long long)mask);
    }
    printf("SUMMARY %d %d %ld\n", n, k, passes);
    return 0;
}
