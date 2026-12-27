/*
 * inertia_hermitian_mtf.cpp -- reviewer's own list of maximal triangle-free graphs (account A), for problems/inertia_hermitian_alpha2.
 *
 *   g++ -O2 -std=c++17 -o mtf inertia_hermitian_mtf.cpp
 *   ./mtf N          one graph6 string for each maximal triangle-free graph on 2..N vertices (N <= 15), up to isomorphism
 *
 * Lemma 3 of PROOF.md: every such graph on n + 1 vertices is one on n vertices without its edges inside a set S, with a new vertex
 * joined to S. Here S runs over ALL sets, and the result is tested pair by pair from the definition. Canonical form by refinement.
 */
#include <bits/stdc++.h>
using namespace std;
typedef unsigned short M; typedef vector<M> G;
#define FOR(b,m) for(unsigned _m=(m),b;_m&&(b=__builtin_ctz(_m),1);_m&=_m-1)
// canonical form: colour refinement + individualisation, twins collapsed
struct Canon{int n;const M*g;string best;bool have;
 void refine(vector<int>&c){ while(true){ vector<pair<vector<int>,int>>k(n);
   for(int v=0;v<n;v++){vector<int>w{c[v]};vector<int>x;FOR(u,g[v])x.push_back(c[u]);sort(x.begin(),x.end());w.insert(w.end(),x.begin(),x.end());k[v]={w,v};}
   sort(k.begin(),k.end()); vector<int>d(n);int col=0;for(int i=0;i<n;i++){if(i&&k[i].first!=k[i-1].first)col=i;d[k[i].second]=col;}
   if(d==c)return; c=d;}}
 void rec(vector<int>c){refine(c); vector<int>cnt(n);for(int x:c)cnt[x]++; int cell=-1;for(int i=0;i<n;i++)if(cnt[i]>1){cell=i;break;}
  if(cell<0){string s; vector<int>inv(n);for(int v=0;v<n;v++)inv[c[v]]=v; for(int i=0;i<n;i++){unsigned m=0;FOR(u,g[inv[i]])m|=1u<<c[u];s.push_back(m&255);s.push_back(m>>8);}
   if(!have||s<best){best=s;have=true;}return;}
  vector<int>tr;for(int v=0;v<n;v++)if(c[v]==cell){bool tw=false;for(int u:tr)if((g[u]&~(1u<<v))==(g[v]&~(1u<<u))){tw=true;break;}if(!tw)tr.push_back(v);}
  for(int v:tr){auto d=c;for(int u=0;u<n;u++)if(u!=v&&c[u]==cell)d[u]=cell+1;rec(d);}}
 string run(const M*G_,int N){g=G_;n=N;have=false;rec(vector<int>(n,0));return best;}};

static bool maximal(const M* g, int n) {  // triangle-free, and two non-adjacent vertices have a common neighbour
    for (int a = 0; a < n; a++)
        for (int b = a + 1; b < n; b++)
            if (((g[a] >> b) & 1) == ((g[a] & g[b]) != 0)) return false;
    return true;
}
static string graph6(const M* g, int n) {
    string bits, out(1, char(63 + n));
    for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) bits.push_back((g[i] >> j) & 1);
    while (bits.size() % 6) bits.push_back(0);
    for (size_t k = 0; k < bits.size(); k += 6) { int c = 0; for (int t = 0; t < 6; t++) c = 2 * c + bits[k + t]; out.push_back(char(63 + c)); }
    return out;
}
int main(int ac, char** av) {
    int N = ac == 2 ? atoi(av[1]) : 0;
    if (N < 2 || N > 15) return 2;
    set<string> level;
    M first[2] = {2, 1};
    { Canon c; level.insert(c.run(first, 2)); }
    for (int n = 2;; n++) {
        set<string> next;
        for (auto& s : level) {
            M g[16];
            for (int i = 0; i < n; i++) g[i] = (unsigned char)s[2 * i] | ((unsigned char)s[2 * i + 1] << 8);
            printf("%s\n", graph6(g, n).c_str());
            if (n == N) continue;
            for (unsigned S = 1; S < (1u << n); S++) {
                M h[16];
                for (int i = 0; i < n; i++) h[i] = (S >> i & 1) ? (g[i] & ~S) | (1u << n) : g[i];
                h[n] = S;
                if (maximal(h, n + 1)) { Canon c; next.insert(c.run(h, n + 1)); }
            }
        }
        if (n == N) return 0;
        level.swap(next);
    }
}
