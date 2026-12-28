// Reviewer's program for the token game of problems/token_game_mod_three (account A).
// Every position with exactly K piles of sizes 0, ..., n (0 is an empty pile, as in the Lean file) gets its outcome from the rules,
// in order of the number of tokens. Input: lines "n a_1 ... a_n"; output: the line, the number of tokens T, and P or N.
//     g++ -O2 -o token_game_outcomes token_game_outcomes.cpp && echo "7 2 2 2 2 2 2 3" | ./token_game_outcomes
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
typedef uint64_t u64;

int main() {
    map<int, map<int, vector<vector<int>>>> ask;  // n -> piles -> positions
    string line;
    while (getline(cin, line)) {
        istringstream in(line);
        int n;
        if (!(in >> n)) continue;
        vector<int> a(n + 1, 0);
        int piles = 0;
        for (int i = 1; i <= n; i++) { in >> a[i]; piles += a[i]; }
        ask[n][piles].push_back(a);
    }
    for (auto& [n, by] : ask) {
        int K = by.rbegin()->first;  // the most piles asked for; smaller positions get empty piles
        // C[p][q] = number of ways to put p piles into sizes 0..q-1
        vector<vector<u64>> C(K + 1, vector<u64>(n + 2, 0));
        for (int p = 0; p <= K; p++)
            for (int q = 0; q <= n + 1; q++) C[p][q] = p == 0 ? 1 : q == 0 ? 0 : C[p][q - 1] + C[p - 1][q];
        // A position is the sorted list of its piles, x_1 <= ... <= x_K. Its rank is the sum of C[i][x_i]: the lists of length i whose
        // largest member is below x_i come first. One move lowers members, so its rank is smaller: ranks can be filled in order.
        vector<bool> lose(C[K][n + 1]);
        vector<int> x(K + 1, 0), first(n + 2);
        for (u64 r = 0;; r++) {
            u64 check = 0;
            // first[s] = least index i with x_i >= s; taking a token from a pile of size s lowers the first of them
            int i = 1;
            for (int s = 0; s <= n + 1; s++) { while (i <= K && x[i] < s) i++; first[s] = i; }
            for (int j = 1; j <= K; j++) check += C[j][x[j]];
            if (check != r) { puts("rank error"); return 1; }
            auto drop = [&](int j) { return C[j][x[j]] - C[j][x[j] - 1]; };
            bool win = false;
            for (int s = 1; s <= n && !win; s++) {
                int j = first[s];
                if (j == first[s + 1]) continue;  // no pile of size s
                if (lose[r - drop(j)]) win = true;
                if (first[s + 1] - j >= 2 && lose[r - drop(j) - drop(j + 1)]) win = true;
                for (int t = s + 1; t <= n && !win; t++) {
                    int k = first[t];
                    if (k == first[t + 1]) continue;
                    // after the pile of size s has become s - 1 the list is still sorted, and so it is with t - 1 >= s - 1 at place k
                    if (lose[r - drop(j) - drop(k)]) win = true;
                }
            }
            lose[r] = !win;
            int j = 1;  // next list in rank order: raise the least index that can go up, and put zeros below it
            while (j < K && x[j] == x[j + 1]) j++;
            if (x[j] == n) break;
            x[j]++;
            for (int k = 1; k < j; k++) x[k] = 0;
        }
        for (auto& [piles, list] : by)
            for (auto& a : list) {
                u64 r = 0;
                int j = K - piles, T = 0;
                for (int s = 1; s <= n; s++)
                    for (int c = 0; c < a[s]; c++) { r += C[++j][s]; T += s; }
                printf("%d", n);
                for (int s = 1; s <= n; s++) printf(" %d", a[s]);
                printf(" T=%d %s\n", T, lose[r] ? "P" : "N");
            }
    }
}
