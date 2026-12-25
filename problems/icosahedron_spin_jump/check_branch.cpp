// Second checker for branch.json.gz, written separately from verify_branch.py and with other methods.
//
//     g++ -O2 -std=c++17 -o check_branch check_branch.cpp
//     gunzip -c branch.json.gz > /tmp/branch.json && ./check_branch /tmp/branch.json result.json
//
// What differs from verify_branch.py:
//   graph       distance-regular with intersection array {5,2,1;1,2,5}, which characterizes the icosahedron
//               graph (Brouwer, Cohen, Neumaier, Distance-Regular Graphs, 1989)
//   identity    real polynomials in the 36 Cartesian variables x_i, y_i, z_i, reduced by z_i^2 = 1 - x_i^2 - y_i^2. The
//               polynomial p is expanded in full, its 120 images under the automorphisms are added, and every
//               coefficient is compared with 120 f. No classes of monomials or of pairs are used. Numbers a + b sqrt 5 are
//               pairs of residues modulo seven 61-bit primes; a bound for the size of a and b, computed from
//               the record, shows that zero residues mean zero.
//   positivity  X Z X^T is strictly diagonally dominant for an integer lower triangular X, with error terms for the
//               rounding of Z to multiples of 2^-56 (verify_branch.py: exact principal minors)
//   relations   exact expansion in Cartesian variables, then linear algebra over the rationals
//   ring        the integer matrix B of the ten-vertex graph satisfies (B-4)(B^2-5)(B+1)B = 0
// 128-bit additions and multiplications are overflow-checked. Floating point is used only to guess X and to print.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
typedef __int128 I;
typedef unsigned __int128 U;
typedef uint64_t W;

[[noreturn]] void fail(const string &why) { cerr << "REJECTED: " << why << "\n"; exit(1); }
void need(bool ok, const string &why) { if (!ok) fail(why); }
I add(I a, I b) { I r; if (__builtin_add_overflow(a, b, &r)) fail("128-bit overflow"); return r; }
I mul(I a, I b) { I r; if (__builtin_mul_overflow(a, b, &r)) fail("128-bit overflow"); return r; }
I absolute(I a) { return a < 0 ? mul(a, -1) : a; }
I gcd(I a, I b) { a = absolute(a); b = absolute(b); while (b) { I t = a % b; a = b; b = t; } return a; }

// Integers below 2^767 in absolute value: sign and 12 words. Every operation checks that nothing is lost.
struct Big {
    static const int N = 12;
    bool neg = false; array<W, N> w{};
    Big(long v = 0) { neg = v < 0; w[0] = neg ? 0 - (W)v : (W)v; }
    bool zero() const { for (W x : w) if (x) return false; return true; }
    int bits() const { for (int i = N - 1; i >= 0; i--) if (w[i]) return 64 * i + 64 - __builtin_clzll(w[i]); return 0; }
};
int compare(const Big &a, const Big &b) { for (int i = Big::N - 1; i >= 0; i--) if (a.w[i] != b.w[i]) return a.w[i] < b.w[i] ? -1 : 1; return 0; }  // absolute values
Big sumAbs(const Big &a, const Big &b) { Big r; U c = 0; for (int i = 0; i < Big::N; i++) { c += (U)a.w[i] + b.w[i]; r.w[i] = (W)c; c >>= 64; } need(!c, "number too large"); return r; }
Big subAbs(const Big &a, const Big &b) { Big r; I c = 0; for (int i = 0; i < Big::N; i++) { c += (I)a.w[i] - b.w[i]; r.w[i] = (W)c; c >>= 64; } need(!c, "internal: subtraction"); return r; }
Big operator+(const Big &a, const Big &b) {
    if (a.neg == b.neg) { Big r = sumAbs(a, b); r.neg = a.neg; return r; }
    bool first = compare(a, b) >= 0; Big r = first ? subAbs(a, b) : subAbs(b, a); r.neg = first ? a.neg : b.neg; if (r.zero()) r.neg = false; return r;
}
Big operator*(const Big &a, const Big &b) {
    Big r; for (int i = 0; i < Big::N; i++) if (a.w[i]) { U c = 0; for (int j = 0; j < Big::N; j++) {
        if (i + j >= Big::N) { need(!b.w[j] && !c, "number too large"); continue; }
        c += (U)a.w[i] * b.w[j] + r.w[i + j]; r.w[i + j] = (W)c; c >>= 64; } need(!c, "number too large"); }
    r.neg = !r.zero() && a.neg != b.neg; return r;
}
Big magnitude(Big a) { a.neg = false; return a; }
Big power2(int k) { need(k >= 0 && k < 64 * Big::N, "number too large"); Big r; r.w[k / 64] = (W)1 << (k % 64); return r; }
W residue(const Big &a, W p) { U r = 0; for (int i = Big::N - 1; i >= 0; i--) r = ((r << 64) | a.w[i]) % p; return a.neg && r ? p - (W)r : (W)r; }
// the integer q with q = a / d rounded towards 0, for d > 0; it must be below 2^120
I quotient(const Big &a, const Big &d) {
    int top = a.bits() - d.bits(); Big rest = magnitude(a); I q = 0; need(!d.neg && !d.zero() && top < 120, "matrix entry too large");
    for (int k = top; k >= 0; k--) { Big s = d * power2(k); if (compare(rest, s) >= 0) { rest = subAbs(rest, s); q += (I)1 << k; } }
    return a.neg ? -q : q;
}

// JSON: integers, strings, lists, objects; anything else is refused.
struct J {
    char kind = 0;  // i, s, l, o
    Big i; string s; vector<J> l; map<string, J> o;
    const J &at(const string &k) const { need(kind == 'o' && o.count(k), "no key " + k); return o.at(k); }
    const J &at(size_t k) const { need(kind == 'l' && k < l.size(), "list too short"); return l[k]; }
    const vector<J> &list(size_t n = 0) const { need(kind == 'l' && !l.empty() && (!n || l.size() == n), "wrong length of a list"); return l; }
    const Big &big() const { need(kind == 'i', "not an integer"); need(i.bits() <= 330, "integer too large"); return i; }
    long num() const { need(kind == 'i' && i.bits() <= 40, "not a small integer"); return i.neg ? -(long)i.w[0] : (long)i.w[0]; }
};
struct Parser {
    string t;
    size_t p = 0;
    char peek() { while (p < t.size() && isspace((unsigned char)t[p])) p++; need(p < t.size(), "record cut short"); return t[p]; }
    void take(char c) { need(peek() == c, "bad JSON"); p++; }
    string str() { take('"'); string r; while (p < t.size() && t[p] != '"') { need(t[p] != '\\', "escape in a string"); r += t[p++]; } take('"'); return r; }
    J value() {
        J v; char c = peek();
        if (c == '"') { v.kind = 's'; v.s = str(); }
        else if (c == '[') { v.kind = 'l'; take('['); if (peek() == ']') { p++; return v; } while (true) { v.l.push_back(value()); if (peek() == ',') { p++; continue; } take(']'); break; } }
        else if (c == '{') { v.kind = 'o'; take('{'); while (true) { string k = str(); need(!v.o.count(k), "key twice"); take(':'); v.o[k] = value(); if (peek() == ',') { p++; continue; } take('}'); break; } }
        else {
            v.kind = 'i'; bool neg = c == '-'; if (neg) p++; size_t from = p;
            while (p < t.size() && isdigit((unsigned char)t[p])) { U carry = t[p++] - '0'; for (W &x : v.i.w) { carry += (U)x * 10; x = (W)carry; carry >>= 64; } need(!carry, "integer too large"); }
            need(p > from && (p >= t.size() || !strchr(".eE", t[p])), "not an integer"); v.i.neg = neg && !v.i.zero();
        }
        return v;
    }
};
J read(const char *name) { ifstream file(name); need(bool(file), string("cannot open ") + name); stringstream text; text << file.rdbuf(); Parser parser{text.str()}; return parser.value(); }

struct Q { I n = 0, d = 1; };  // reduced fraction, d > 0
Q frac(I n, I d) { need(d != 0, "division by zero"); I g = gcd(n, d); if (d < 0) g = -g; return {n / g, d / g}; }
Q operator+(Q a, Q b) { return frac(add(mul(a.n, b.d), mul(b.n, a.d)), mul(a.d, b.d)); }
Q operator*(Q a, Q b) { Q x = frac(a.n, b.d), y = frac(b.n, a.d); return frac(mul(x.n, y.n), mul(x.d, y.d)); }
Q operator-(Q a, Q b) { return a + Q{-b.n, b.d}; }
bool operator<(Q a, Q b) { return (a - b).n < 0; }
Q rational(const J &v) {
    need(v.kind == 's', "not a rational"); size_t c = v.s.find('/'); auto whole = [](const string &x) {
        need(!x.empty() && x.find_first_not_of("0123456789", x[0] == '-') == string::npos && x != "-", "not a rational");
        I r = 0; for (char ch : x) if (ch != '-') r = add(mul(r, 10), ch - '0'); return x[0] == '-' ? -r : r; };
    return c == string::npos ? frac(whole(v.s), 1) : frac(whole(v.s.substr(0, c)), whole(v.s.substr(c + 1)));
}
// is a + b sqrt 5 > 0?
bool positive(Q a, Q b) {
    if (a.n >= 0 && b.n >= 0) return a.n > 0 || b.n > 0;
    if (a.n <= 0 && b.n <= 0) return false;
    bool larger = Q{5, 1} * b * b < a * a; return larger == (a.n > 0);
}

const int V = 12;
bool near[V][V];
int dist[V][V], anti[V];
vector<pair<int, int>> edges;
vector<vector<int>> group;

void graph(const J &list) {
    for (const J &e : list.list(30)) {
        long a = e.list(2)[0].num(), b = e.at(1).num();
        need(0 <= a && a < b && b < V && !near[a][b], "bad edge"); near[a][b] = near[b][a] = true; edges.push_back({(int)a, (int)b});
    }
    for (int s = 0; s < V; s++) {
        fill(dist[s], dist[s] + V, -1); vector<int> todo{s}; dist[s][s] = 0;
        for (size_t k = 0; k < todo.size(); k++) for (int w = 0; w < V; w++) if (near[todo[k]][w] && dist[s][w] < 0) { dist[s][w] = dist[s][todo[k]] + 1; todo.push_back(w); }
        need(todo.size() == V, "graph not connected");
    }
    const int up[4] = {5, 2, 1, 0}, down[4] = {0, 1, 2, 5};
    for (int s = 0; s < V; s++) for (int v = 0; v < V; v++) {
        int d = dist[s][v], b = 0, c = 0; need(d <= 3, "diameter is not 3"); if (d == 3) anti[s] = v;
        for (int w = 0; w < V; w++) if (near[v][w]) { b += dist[s][w] == d + 1; c += dist[s][w] == d - 1; }
        need(b == up[d] && c == down[d], "not distance-regular with array {5,2,1;1,2,5}");
    }
}
void automorphisms(vector<int> &g) {
    int k = (int)g.size(); if (k == V) { group.push_back(g); return; }
    for (int w = 0; w < V; w++) {
        bool ok = true; for (int j = 0; j < k && ok; j++) ok = g[j] != w && near[g[j]][w] == near[j][k];
        if (ok) { g.push_back(w); automorphisms(g); g.pop_back(); }
    }
}

// The ten vertices other than 0 and its antipode: B is their adjacency matrix. (B-4)(B^2-5)(B+1)B = 0 leaves only the eigenvalues
// 4, sqrt 5, -sqrt 5, -1, 0. The multiplicities are 1 for 4 (connected, 4-regular), equal for +-sqrt 5 (integer matrix), and the traces
// of B and B^2 give 4 for -1 and 2 for each of +-sqrt 5. In a cyclic order with neighbours one or two steps apart the vectors c_{3k} and
// c_{3k+1}, c_j = 2 cos(36 j degrees), are independent eigenvectors for -sqrt 5, so they span its eigenspace.
void ring() {
    vector<int> site; for (int v = 0; v < V; v++) if (v != 0 && v != anti[0]) site.push_back(v);
    for (int pole : {0, anti[0]}) { int c = 0; for (int v : site) c += near[pole][v]; need(c == 5, "a pole does not have 5 neighbours in the ring"); }
    typedef vector<vector<long>> Mat; Mat B(10, vector<long>(10)); for (int i = 0; i < 10; i++) for (int j = 0; j < 10; j++) B[i][j] = near[site[i]][site[j]];
    auto shift = [&](const Mat &m, long c) { Mat r = m; for (int i = 0; i < 10; i++) r[i][i] += c; return r; };
    auto prod = [&](const Mat &a, const Mat &b) { Mat r(10, vector<long>(10)); for (int i = 0; i < 10; i++) for (int j = 0; j < 10; j++) for (int k = 0; k < 10; k++) r[i][j] += a[i][k] * b[k][j]; return r; };
    Mat B2 = prod(B, B), zero = prod(prod(shift(B, -4), shift(B2, -5)), prod(shift(B, 1), B)); long tr = 0, tr2 = 0;
    for (int i = 0; i < 10; i++) { long row = 0; tr += B[i][i]; tr2 += B2[i][i]; for (int j = 0; j < 10; j++) { need(zero[i][j] == 0, "wrong eigenvalues of the ring"); row += B[i][j]; } need(row == 4, "the ring is not 4-regular"); }
    need(tr == 0 && tr2 == 40, "wrong traces");  // 4 - m(-1) = 0 and 16 + m(-1) + 10 m(sqrt 5) = 40
    vector<int> order{0}; auto place = [&](auto &&self) -> bool {
        int k = (int)order.size(); if (k == 10) return true;
        for (int w = 0; w < 10; w++) { bool ok = true; for (int j = 0; j < k && ok; j++) { int s = (k - j) % 10; ok = order[j] != w && B[order[j]][w] == (s == 1 || s == 2 || s == 8 || s == 9); }
            if (ok) { order.push_back(w); if (self(self)) return true; order.pop_back(); } }
        return false; };
    need(place(place), "the ring has no cyclic order");
    const long c[10][2] = {{4, 0}, {1, 1}, {-1, 1}, {1, -1}, {-1, -1}, {-4, 0}, {-1, -1}, {1, -1}, {-1, 1}, {1, 1}};  // 4 cos = a + b sqrt 5
    for (int off = 0; off < 2; off++) for (int k = 0; k < 10; k++) {
        long a = 0, b = 0; for (int j = 0; j < 10; j++) if (B[order[k]][order[j]]) { a += c[(3 * j + off) % 10][0]; b += c[(3 * j + off) % 10][1]; }
        const long *v = c[(3 * k + off) % 10]; need(a == -5 * v[1] && b == -v[0], "not an eigenvector for -sqrt 5");  // -sqrt 5 (a + b sqrt 5)
    }
}

// Polynomials in x_i, y_i, z_i with z_i^2 reduced. Key: 10 bits a site, exponents of x (4), y (4), z (1).
struct Hash { size_t operator()(U k) const { W a = (W)k * 0x9E3779B97F4A7C15ull ^ (W)(k >> 64) * 0xC2B2AE3D27D4EB4Full; return a ^ (a >> 29); } };
U key(int site, int x, int y, int z) { return (U)(unsigned)(x | y << 4 | z << 8) << (10 * site); }
struct Term { int x, y, z; long re, im; };
typedef array<int, 3> Part;  // site, power of z, charge
typedef vector<Part> Mono;
struct Run { U k; long re, im; };

// conj(z^k u^q) z^l u^r on one site, u^(-1) standing for conj(u), in Cartesian variables
const vector<Term> &onSite(int k, int q, int l, int r) {
    static map<array<int, 4>, vector<Term>> store; auto &out = store[{k, q, l, r}]; if (!out.empty()) return out;
    map<array<int, 3>, pair<long, long>> p; p[{0, 0, 0}] = {1, 0};
    auto timesU = [&](int sign) { map<array<int, 3>, pair<long, long>> n; for (auto &[e, c] : p) {
        auto &a = n[{e[0] + 1, e[1], e[2]}]; a.first += c.first; a.second += c.second;                 // x
        auto &b = n[{e[0], e[1] + 1, e[2]}]; b.first -= sign * c.second; b.second += sign * c.first; }  // sign i y
        p = n; };
    for (int t = 0; t < abs(q); t++) timesU(q > 0 ? -1 : 1);
    for (int t = 0; t < abs(r); t++) timesU(r > 0 ? 1 : -1);
    int zz = k + l;
    for (int t = 0; t < zz / 2; t++) { map<array<int, 3>, pair<long, long>> n; for (auto &[e, c] : p) {
        const int dx[3] = {0, 2, 0}, dy[3] = {0, 0, 2};
        for (int w = 0; w < 3; w++) { auto &a = n[{e[0] + dx[w], e[1] + dy[w], e[2]}]; int s = w ? -1 : 1; a.first += s * c.first; a.second += s * c.second; } }
        p = n; }
    for (auto &[e, c] : p) if (c.first || c.second) { need(e[0] < 14 && e[1] < 14, "degree too high"); out.push_back({e[0], e[1], zz % 2, c.first, c.second}); }
    return out;
}
// conj(a) b in Cartesian variables; a key can occur more than once
void expand(const Mono &a, const Mono &b, vector<Run> &run) {
    static vector<Run> next; run.assign(1, {0, 1, 0}); size_t i = 0, j = 0;
    while (i < a.size() || j < b.size()) {
        int s = min(i < a.size() ? a[i][0] : V, j < b.size() ? b[j][0] : V), k = 0, q = 0, l = 0, r = 0;
        if (i < a.size() && a[i][0] == s) { k = a[i][1]; q = a[i][2]; i++; }
        if (j < b.size() && b[j][0] == s) { l = b[j][1]; r = b[j][2]; j++; }
        next.clear();
        for (const Run &u : run) for (const Term &t : onSite(k, q, l, r)) next.push_back({u.k | key(s, t.x, t.y, t.z), u.re * t.re - u.im * t.im, u.re * t.im + u.im * t.re});
        run.swap(next);
    }
}
// a polynomial times z_s: the exponent of z_s goes from 0 to 1, or z_s^2 = 1 - x_s^2 - y_s^2 is used
template <class F> void timesZ(U k, int s, F put) {
    U bit = key(s, 0, 0, 1); if (!(k & bit)) { put(k | bit, 1); return; }
    k ^= bit; put(k, 1); put(k + key(s, 2, 0, 0), -1); put(k + key(s, 0, 2, 0), -1);
}
U permuted(U k, const vector<int> &g) { U r = 0; for (int s = 0; s < V; s++) r |= ((k >> (10 * s)) & 1023) << (10 * g[s]); return r; }

// Residues modulo seven primes, for a and b of a + b sqrt 5
const int PR = 7;
W prime[PR];
bool isPrime(W n) {  // Miller-Rabin with the first 12 primes as bases, correct for all n < 2^64
    for (W a : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37}) {
        W d = n - 1; int s = 0; while (d % 2 == 0) { d /= 2; s++; }
        U x = 1, b = a; for (; d; d /= 2) { if (d & 1) x = x * b % n; b = b * b % n; }
        bool ok = x == 1 || x == n - 1; for (int t = 1; t < s && !ok; t++) { x = x * x % n; ok = x == n - 1; } if (!ok) return false;
    }
    return true;
}
struct R { W a[PR] = {}, b[PR] = {}; };
W small(long v, W p) { return v < 0 ? p - (W)(-v) % p : (W)v % p; }  // may be p itself; only used in products
void accumulate(R &t, const R &x, long c) { for (int k = 0; k < PR; k++) { W p = prime[k], m = small(c, p); t.a[k] = (W)(((U)x.a[k] * m + t.a[k]) % p); t.b[k] = (W)(((U)x.b[k] * m + t.b[k]) % p); } }
void accumulate(R &t, const R &x, long c, long d) {  // t += x (c + d sqrt 5)
    for (int k = 0; k < PR; k++) { W p = prime[k], m = small(c, p), n = small(d, p); U five = (U)5 * n % p;
        t.a[k] = (W)(((U)x.a[k] * m % p + (U)x.b[k] * five % p + t.a[k]) % p); t.b[k] = (W)(((U)x.a[k] * n % p + (U)x.b[k] * m % p + t.b[k]) % p); }
}
R residues(const Big &a, const Big &b) { R r; for (int k = 0; k < PR; k++) { r.a[k] = residue(a, prime[k]); r.b[k] = residue(b, prime[k]); } return r; }
R plain(const R &x) { R r; accumulate(r, x, 1); return r; }

struct Block { vector<map<int, pair<long, long>>> forms; vector<vector<pair<Big, Big>>> z; };
struct Sector { bool factor; vector<Mono> monomials; vector<Block> blocks; };

// Is Z = (a + b sqrt 5) / D positive definite? N = 2^56 Z up to an error below 2 in each entry; see the head of the file.
bool definite(const Block &block, const Big &D, const Big &root, double &worst) {
    int n = (int)block.z.size(); typedef long double F; vector<vector<I>> q(n, vector<I>(n));
    // |root - 2^200 sqrt 5| <= 1 and |b| < 2^140 D (checked), so replacing sqrt 5 changes 2^56 Z by less than 2^-4; the division rounds by less than 1
    Big scale = D * power2(200);
    for (int i = 0; i < n; i++) for (int j = 0; j <= i; j++) {
        const auto &[a, b] = block.z[i][j]; need(b.bits() < D.bits() + 139, "matrix entry too large");
        q[i][j] = q[j][i] = quotient((a * power2(200) + b * root) * power2(56), scale);
    }
    F one = 72057594037927936.0L; vector<vector<F>> L(n, vector<F>(n)), X(n, vector<F>(n));
    for (int i = 0; i < n; i++) for (int j = 0; j <= i; j++) {
        F t = (F)q[i][j] / one; for (int k = 0; k < j; k++) t -= L[i][k] * L[j][k];
        if (i == j) { if (!(t > 0)) return false; L[i][i] = sqrtl(t); } else L[i][j] = t / L[j][j];
    }
    for (int j = 0; j < n; j++) for (int i = j; i < n; i++) { F t = i == j; for (int k = j; k < i; k++) t -= L[i][k] * X[k][j]; X[i][j] = t / L[i][i]; }
    vector<vector<I>> x(n, vector<I>(n)), half(n, vector<I>(n)); vector<I> size(n);
    for (int i = 0; i < n; i++) for (int j = 0; j <= i; j++) { F t = roundl(X[i][j] * 65536.0L); need(fabsl(t) < 1e12L, "factor too large"); x[i][j] = (I)t; size[i] = add(size[i], absolute(x[i][j])); }
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) for (int k = 0; k <= i; k++) half[i][j] = add(half[i][j], mul(x[i][k], q[k][j]));
    for (int i = 0; i < n; i++) {
        if (x[i][i] == 0) return false;  // X must be invertible
        I diagonal = 0, others = 0;
        for (int j = 0; j < n; j++) {
            I v = 0; for (int k = 0; k <= j; k++) v = add(v, mul(half[i][k], x[j][k]));
            others = add(others, mul(2, mul(size[i], size[j])));  // the entry of X (2^56 Z) X^T differs from v by at most this
            if (i == j) diagonal = v; else others = add(others, absolute(v));
        }
        if (diagonal <= others) return false;
        worst = min(worst, 1 - (double)others / (double)diagonal);
    }
    return true;
}

// Vectors for polynomials of degree at most 2 in the six axis values z_a: constant, z_a, z_a z_b
struct Space {
    vector<vector<Q>> rows; vector<int> lead;
    vector<Q> reduce(vector<Q> v) const { for (size_t r = 0; r < rows.size(); r++) { Q f = v[lead[r]]; if (f.n) for (size_t c = 0; c < v.size(); c++) v[c] = v[c] - f * rows[r][c]; } return v; }
    void insert(vector<Q> v) {
        v = reduce(v); size_t c = 0; while (c < v.size() && !v[c].n) c++; if (c == v.size()) return;
        Q inv = frac(v[c].d, v[c].n); for (Q &x : v) x = x * inv;
        for (auto &row : rows) { Q f = row[c]; if (f.n) for (size_t k = 0; k < v.size(); k++) row[k] = row[k] - f * v[k]; }
        rows.push_back(v); lead.push_back((int)c);
    }
    bool has(const vector<Q> &v) const { for (Q x : reduce(v)) if (x.n) return false; return true; }
};

int relations(const J &list, const Sector &sector) {
    int axis[V], axes = 0; for (int v = 0; v < V; v++) axis[v] = v < anti[v] ? axes++ : axis[anti[v]];
    const int size = 28; auto at = [](int a, int b) { if (a > b) swap(a, b); return 7 + a * 6 - a * (a - 1) / 2 + b - a; };
    Space space; bool first = true; vector<Run> run;
    for (const J &relation : list.list()) {
        long unit = relation.at("denominator").num(); need(unit > 0, "bad denominator"); map<U, array<I, 4>> total;  // re = a + b sqrt 5, im = c + d sqrt 5
        for (const J &term : relation.at("terms").list()) {
            term.list(5); long b = term.at(0).num(), f = term.at(1).num(), c = term.at(3).num(), d = term.at(4).num();
            need(b >= 0 && b < (long)sector.blocks.size() && f >= 0 && f < (long)sector.blocks[b].forms.size(), "a relation uses a form that does not exist");
            vector<int> g; for (const J &v : term.at(2).list(V)) g.push_back((int)v.num()); need(find(group.begin(), group.end(), g) != group.end(), "a relation uses a map that is not an automorphism");
            for (auto &[m, w] : sector.blocks[b].forms[f]) {
                I x = add(mul(c, w.first), mul(5, mul(d, w.second))), y = add(mul(c, w.second), mul(d, w.first)); expand({}, sector.monomials[m], run);
                for (const Run &u : run) { auto &t = total[permuted(u.k, g)]; t[0] = add(t[0], mul(x, u.re)); t[1] = add(t[1], mul(y, u.re)); t[2] = add(t[2], mul(x, u.im)); t[3] = add(t[3], mul(y, u.im)); }
            }
        }
        // read the polynomial off: constant, z_v, z_v z_w, and q (x_v^2 + y_v^2) = q (1 - z_v^2)
        I constant = 0, linear[V] = {}, quad[V][V] = {}, xx[V] = {}, yy[V] = {};
        for (auto &[k, t] : total) {
            need(t[1] == 0 && t[2] == 0 && t[3] == 0, "a relation is not rational"); if (t[0] == 0) continue; I x = t[0]; vector<int> z, sx, sy; int degree = 0;
            for (int s = 0; s < V; s++) { int e = (int)((k >> (10 * s)) & 1023), a = e & 15, b = (e >> 4) & 15, c = e >> 8; degree += a + b + c; if (c) z.push_back(s); if (a == 2) sx.push_back(s); if (b == 2) sy.push_back(s); }
            if (degree == 0) constant = x; else if (degree == 1 && z.size() == 1) linear[z[0]] = x; else if (degree == 2 && z.size() == 2) quad[z[0]][z[1]] = x;
            else if (degree == 2 && sx.size() == 1) xx[sx[0]] = x; else if (degree == 2 && sy.size() == 1) yy[sy[0]] = x; else fail("a relation contains x or y");
        }
        for (int v = 0; v < V; v++) { need(xx[v] == yy[v], "a relation contains x or y"); quad[v][v] = -xx[v]; constant = add(constant, xx[v]); }
        if (first) {  // it must be a multiple of z_v - z_v' for antipodes v, v'; the automorphisms move this pair to all others
            int v = 0; while (v < V && !linear[v]) v++; need(v < V && linear[anti[v]] == -linear[v] && constant == 0, "the first relation is not z_v = z_v'"); linear[v] = linear[anti[v]] = 0;
            for (int s = 0; s < V; s++) { need(linear[s] == 0, "the first relation is not z_v = z_v'"); for (int t = 0; t < V; t++) need(quad[s][t] == 0, "the first relation is not z_v = z_v'"); }
            bool seen[V] = {}; for (auto &g : group) { need(anti[g[v]] == g[anti[v]], "internal: antipodes"); seen[g[v]] = true; } for (bool s : seen) need(s, "not transitive"); first = false; continue;
        }
        for (auto &g : group) {
            vector<Q> p(size); p[0] = frac(constant, 1);
            for (int v = 0; v < V; v++) { Q &l = p[1 + axis[g[v]]]; l = l + frac(linear[v], 1); for (int w = 0; w < V; w++) { Q &q = p[at(axis[g[v]], axis[g[w]])]; q = q + frac(quad[v][w], 1); } }
            space.insert(p);
        }
    }
    // the wanted polynomials, as sums of products of linear functions (constant, six coefficients)
    typedef array<long, 7> Lin; auto put = [&](vector<Q> &p, long c, const Lin &f, const Lin &g) {
        for (int i = 0; i < 7; i++) for (int j = 0; j < 7; j++) { Q &q = p[i && j ? at(i - 1, j - 1) : i + j]; q = q + frac(c * f[i] * g[j], 1); } };
    auto y = [](int a) { Lin f{}; f[0] = 1; f[1 + a] = -1; return f; }; auto minus = [](int a, int b) { Lin f{}; f[1 + a]++; f[1 + b]--; return f; }; Lin all{6, -1, -1, -1, -1, -1, -1}; int count = 12;
    vector<Q> last(size);
    for (int a = 0; a < 6; a++) {
        put(last, 5, y(a), y(a));
        for (int b = a + 1; b < 6; b++) {
            vector<Q> p(size); put(p, 5, y(a), y(a)); put(p, -5, y(b), y(b)); put(p, -1, minus(b, a), all); need(space.has(p), "5 (y_a^2 - y_b^2) = (y_a - y_b) Y is not shown"); count++;
            for (int c = a + 1; c < 6; c++) for (int d = c + 1; d < 6; d++) if (c != b && d != b) { vector<Q> r(size); put(r, 1, minus(a, b), minus(c, d)); need(space.has(r), "(z_a - z_b)(z_c - z_d) = 0 is not shown"); count++; }
        }
    }
    put(last, -1, all, all); need(space.has(last), "5 sum y^2 = Y^2 is not shown"); count++;
    vector<Q> wrong(size); put(wrong, 1, minus(0, 1), Lin{1, 0, 0, 0, 0, 0, 0}); need(!space.has(wrong), "internal: z_a = z_b would follow, but it is false for decagon states");
    return count;
}

int main(int argc, char **argv) {
    need(argc == 3, "usage: check_branch branch.json result.json"); J rec = read(argv[1]), old = read(argv[2]);
    graph(rec.at("edges")); vector<int> start; automorphisms(start); need(group.size() == 120, "not 120 automorphisms"); ring();
    printf("graph and ring hold\n");

    // the deduction: mu(h) = 2 + 10 (h - 1) / (4 + sqrt 5) = 2 + 10 (h - 1) (4 - sqrt 5) / 11
    Q low = rational(old.at("window").at("low")), high = rational(old.at("window").at("high")), above = rational(old.at("critical_field").at("above")), below = rational(old.at("critical_field").at("below"));
    auto mu = [](Q h) { Q d = (h - Q{1, 1}) * frac(10, 11); return pair<Q, Q>{Q{2, 1} + d * Q{4, 1}, Q{0, 1} - d}; };
    need(!(high < Q{5, 1}) && Q{1, 1} < above && above < below && positive(Q{5, 1} - below, Q{1, 1}), "wrong premises");
    auto [la, lb] = mu(above); auto [ha, hb] = mu(below); Q ua = rational(rec.at("upper_end").at("above")), ub = rational(rec.at("upper_end").at("below")), jump = rational(rec.at("jump"));
    need(positive(la - ua, lb), "the lower bound for the upper end is not shown"); need(positive(ub - ha, Q{0, 1} - hb), "the upper bound for the upper end is not shown");
    need(positive(la - low - jump, lb), "the jump is not shown to be this large");
    printf("deduction holds: upper end between %s and %s, jump > %s\n", rec.at("upper_end").at("above").s.c_str(), rec.at("upper_end").at("below").s.c_str(), rec.at("jump").s.c_str());

    // the certificate
    int found = 0; for (W p = ((W)1 << 61) - 1; found < PR; p -= 2) if (isPrime(p)) prime[found++] = p;
    Big D = rec.at("denominator").big(); need(!D.neg && !D.zero(), "bad denominator");
    const int charges[7] = {0, 1, 2, 3, 0, 1, 2}; vector<Sector> sectors; const J &list = rec.at("sectors"); list.list(7);
    for (int n = 0; n < 7; n++) {
        const J &s = list.at(n); Sector sector; sector.factor = n >= 4; need(s.at("factor").kind == 's' && s.at("factor").s == (n < 4 ? "1" : "M-5") && s.at("charge").num() == charges[n], "wrong sector");
        for (const J &m : s.at("monomials").list()) {
            Mono mono; int last = -1; long charge = 0; need(m.kind == 'l', "bad monomial");
            for (const J &x : m.l) { x.list(3); long a = x.at(0).num(), k = x.at(1).num(), q = x.at(2).num(); need(last < a && a < V && k >= 0 && k < 5 && labs(q) < 5 && (k || q), "bad monomial"); last = (int)a; charge += q; mono.push_back({(int)a, (int)k, (int)q}); }
            need(charge == charges[n], "a monomial of the wrong charge"); sector.monomials.push_back(mono);
        }
        for (const J &b : s.at("blocks").list()) {
            Block block; for (const J &f : b.at("forms").list()) { map<int, pair<long, long>> w; for (const J &t : f.list()) { t.list(3); long k = t.at(0).num(); need(k >= 0 && k < (long)sector.monomials.size() && w.insert({(int)k, {t.at(1).num(), t.at(2).num()}}).second, "bad form"); } block.forms.push_back(w); }
            size_t size = block.forms.size(); const J &z = b.at("matrix"); z.list(size); for (size_t i = 0; i < size; i++) { vector<pair<Big, Big>> row; for (const J &x : z.at(i).list(i + 1)) { x.list(2); row.push_back({x.at(0).big(), x.at(1).big()}); } block.z.push_back(row); }
            sector.blocks.push_back(block);
        }
        sectors.push_back(sector);
    }
    printf("%d relations hold\n", relations(rec.at("relations"), sectors[4]));

    Big root, five = Big(5) * power2(400); for (int k = 202; k >= 0; k--) { Big t = root + power2(k); if (compare(t * t, five) <= 0) root = t; }  // floor(2^200 sqrt 5)
    double worst = 1; int count = 0; for (const Sector &s : sectors) for (const Block &b : s.blocks) { need(definite(b, D, root, worst), "matrix " + to_string(count) + " is not shown positive definite"); count++; }
    printf("%d matrices positive definite (smallest dominance margin %.3f)\n", count, worst);

    // p in Cartesian variables, times D, modulo the primes. nu(a + b sqrt 5) = |a| + 3 |b| is submultiplicative and bounds |a| and |b|.
    unordered_map<U, R, Hash> p; Big bound; vector<Run> run;
    for (const Sector &s : sectors) {
        int size = (int)s.monomials.size(); vector<R> x((size_t)size * size); Big weight; long largest = 0;
        for (const Block &b : s.blocks) {
            int n = (int)b.forms.size(); vector<vector<R>> z(n, vector<R>(n)); vector<Big> nu(n);
            for (int i = 0; i < n; i++) for (auto &[m, w] : b.forms[i]) nu[i] = nu[i] + Big(labs(w.first)) + Big(3) * Big(labs(w.second));
            for (int i = 0; i < n; i++) for (int j = 0; j <= i; j++) { const auto &[a, c] = b.z[i][j]; z[i][j] = z[j][i] = residues(a, c); weight = weight + Big(i == j ? 1 : 2) * (magnitude(a) + Big(3) * magnitude(c)) * nu[i] * nu[j]; }
            for (int i = 0; i < n; i++) {
                map<int, R> y; for (int j = 0; j < n; j++) for (auto &[m, w] : b.forms[j]) accumulate(y[m], z[i][j], w.first, w.second);
                for (auto &[k, w] : b.forms[i]) for (auto &[m, v] : y) accumulate(x[(size_t)k * size + m], v, w.first, w.second);
            }
        }
        // the sum over k, m of X[k,m] conj(p_k) p_m with X symmetric: the imaginary parts cancel
        for (int k = 0; k < size; k++) for (int m = k; m < size; m++) {
            const R &v = x[(size_t)k * size + m]; expand(s.monomials[k], s.monomials[m], run); long total = 0; int twice = k == m ? 1 : 2;
            for (const Run &u : run) if (u.re) {
                if (!s.factor) { accumulate(p[u.k], v, twice * u.re); total += labs(u.re); }
                else {
                    accumulate(p[u.k], v, -5 * twice * u.re); total += 5 * labs(u.re);
                    for (int t = 0; t < V; t++) timesZ(u.k, t, [&](U w, int sign) { accumulate(p[w], v, sign * twice * u.re); total += labs(u.re); });
                }
            }
            largest = max(largest, total);
        }
        bound = bound + weight * Big(largest);
    }
    unordered_map<U, R, Hash> sum; sum.reserve(2 * p.size());
    for (auto &[k, v] : p) for (auto &g : group) accumulate(sum[permuted(k, g)], v, 1);
    bound = bound * Big(120);

    // 20 f = 20 H_0 + 100 r - 20 (M - 2) - (4 + r)(M^2 - 4 M + 4); the identity says sum = 120 D f = 6 D (20 f)
    map<U, pair<long, long>> want; auto put = [&](U k, long a, long b) { want[k].first += a; want[k].second += b; };
    for (auto [i, j] : edges) { put(key(i, 1, 0, 0) | key(j, 1, 0, 0), 20, 0); put(key(i, 0, 1, 0) | key(j, 0, 1, 0), 20, 0); put(key(i, 0, 0, 1) | key(j, 0, 0, 1), 20, 0); }
    put(0, 40 - 16, 100 - 4);
    for (int i = 0; i < V; i++) { U z = key(i, 0, 0, 1); put(z, -20 + 16, 4); for (int j = 0; j < V; j++) timesZ(z, j, [&](U w, int sign) { put(w, -4 * sign, -sign); }); }
    R unit = residues(D * Big(6), Big(0)); long largest = 0; for (auto &[k, v] : want) { sum[k]; largest = max(largest, labs(v.first) + 3 * labs(v.second)); }
    bound = bound + D * Big(6 * largest);
    Big modulus(1); for (W q : prime) { Big t; t.w[0] = q; modulus = modulus * t; } need(compare(bound, modulus) < 0, "the primes are too small for this record");
    size_t nonzero = 0;
    for (auto &[k, v] : sum) {
        R w; auto it = want.find(k); if (it != want.end()) accumulate(w, unit, it->second.first, it->second.second);
        R a = plain(v), b = plain(w); bool same = true, any = false; for (int q = 0; q < PR; q++) { same &= a.a[q] == b.a[q] && a.b[q] == b.b[q]; any |= a.a[q] || a.b[q]; } need(same, "the two sides of the identity are different polynomials"); nonzero += any;
    }
    printf("identity holds: %zu Cartesian monomials compared, %zu with a nonzero coefficient; coefficients below 2^%d, modulus above 2^%d\n", sum.size(), nonzero, bound.bits(), modulus.bits() - 1);
    printf("ACCEPTED: H_0 >= -5 sqrt 5 + (M - 2) + (4 + sqrt 5)(M - 2)^2 / 20 for M >= 5, and the relations for equality\n");
    return 0;
}
