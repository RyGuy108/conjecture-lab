// Second checker for result.json, written separately from verify.py and with other methods.
//
//     g++ -O2 -std=c++17 -o check2 check2.cpp && ./check2 result.json
//
// What differs from verify.py:
//   graph       distance-regular with intersection array {5,2,1;1,2,5}, which characterizes the icosahedron
//               graph (Brouwer, Cohen, Neumaier, Distance-Regular Graphs, 1989)
//   identity    real polynomials in the 36 Cartesian variables x_i, y_i, z_i, reduced by
//               z_i^2 = 1 - x_i^2 - y_i^2; every product of the full matrices is expanded and every
//               coefficient is compared; no symmetry of the polynomials is used
//   positivity  X Q X^T is computed exactly for an integer lower triangular X with nonzero diagonal (a rounded
//               inverse Cholesky factor) and is strictly diagonally dominant with positive diagonal
//   deduction   fixed point numbers with 60 binary digits and a tolerance far above the rounding error
// The certificate steps use 128-bit integers with overflow-checked additions and multiplications, so an
// overflow stops the program. Floating point is used only to guess X and to print.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
typedef __int128 I;
typedef unsigned __int128 U;

[[noreturn]] void fail(const string &why) { cerr << "REJECTED: " << why << "\n"; exit(1); }
void need(bool ok, const string &why) { if (!ok) fail(why); }
I add(I a, I b) { I r; if (__builtin_add_overflow(a, b, &r)) fail("128-bit overflow"); return r; }
I mul(I a, I b) { I r; if (__builtin_mul_overflow(a, b, &r)) fail("128-bit overflow"); return r; }
I absolute(I a) { return a < 0 ? mul(a, -1) : a; }
I gcd(I a, I b) { a = absolute(a); b = absolute(b); while (b) { I t = a % b; a = b; b = t; } return a; }

// JSON: integers, strings, lists, objects; anything else is refused.
struct J {
    char kind = 0;  // i, s, l, o
    I i = 0;
    string s;
    vector<J> l;
    map<string, J> o;
    const J &at(const string &k) const { need(kind == 'o' && o.count(k), "no key " + k); return o.at(k); }
    const J &at(size_t k) const { need(kind == 'l' && k < l.size(), "list too short"); return l[k]; }
    I num() const { need(kind == 'i', "not an integer"); return i; }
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
            while (p < t.size() && isdigit((unsigned char)t[p])) v.i = add(mul(v.i, 10), t[p++] - '0');
            need(p > from && (p >= t.size() || !strchr(".eE", t[p])), "not an integer"); if (neg) v.i = -v.i;
        }
        return v;
    }
    static const char *strchr(const char *a, char c) { for (; *a; a++) if (*a == c) return a; return nullptr; }
};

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

const int V = 12;
bool near[V][V];
vector<pair<int, int>> edges;
vector<vector<int>> group;

void graph(const J &list) {
    need(list.l.size() == 30, "not 30 edges");
    for (const J &e : list.l) {
        need(e.l.size() == 2, "bad edge"); int a = (int)e.at(0).num(), b = (int)e.at(1).num();
        need(0 <= a && a < b && b < V && !near[a][b], "bad edge"); near[a][b] = near[b][a] = true; edges.push_back({a, b});
    }
    int dist[V][V];
    for (int s = 0; s < V; s++) {
        fill(dist[s], dist[s] + V, -1); vector<int> todo{s}; dist[s][s] = 0;
        for (size_t k = 0; k < todo.size(); k++) for (int w = 0; w < V; w++) if (near[todo[k]][w] && dist[s][w] < 0) { dist[s][w] = dist[s][todo[k]] + 1; todo.push_back(w); }
        need(todo.size() == V, "graph not connected");
    }
    const int up[4] = {5, 2, 1, 0}, down[4] = {0, 1, 2, 5};
    for (int s = 0; s < V; s++) for (int v = 0; v < V; v++) {
        int d = dist[s][v], b = 0, c = 0; need(d <= 3, "diameter is not 3");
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

// Polynomials in x_i, y_i, z_i with z_i^2 reduced. Key: 10 bits a site, exponents of x (4), y (4), z (1).
struct Hash { size_t operator()(U k) const { uint64_t a = (uint64_t)k * 0x9E3779B97F4A7C15ull ^ (uint64_t)(k >> 64) * 0xC2B2AE3D27D4EB4Full; return a ^ (a >> 29); } };
typedef unordered_map<U, I, Hash> Poly;
U key(int site, int x, int y, int z) { return (U)(unsigned)(x | y << 4 | z << 8) << (10 * site); }
struct Term { int x, y, z; long re, im; };
typedef array<int, 3> Part;  // site, power of z, charge
typedef vector<Part> Mono;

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
    for (auto &[e, c] : p) if (c.first || c.second) { need(e[0] < 16 && e[1] < 16, "degree too high"); out.push_back({e[0], e[1], zz % 2, c.first, c.second}); }
    return out;
}
// total += weight * Re(conj(a) b)
void expand(Poly &total, const Mono &a, const Mono &b, I weight) {
    struct Run { U k; long re, im; }; static vector<Run> run, next; run.assign(1, {0, 1, 0}); size_t i = 0, j = 0;
    while (i < a.size() || j < b.size()) {
        int s, k = 0, q = 0, l = 0, r = 0; s = min(i < a.size() ? a[i][0] : V, j < b.size() ? b[j][0] : V);
        if (i < a.size() && a[i][0] == s) { k = a[i][1]; q = a[i][2]; i++; }
        if (j < b.size() && b[j][0] == s) { l = b[j][1]; r = b[j][2]; j++; }
        next.clear();
        for (const Run &u : run) for (const Term &t : onSite(k, q, l, r)) next.push_back({u.k | key(s, t.x, t.y, t.z), u.re * t.re - u.im * t.im, u.re * t.im + u.im * t.re});
        run.swap(next);
    }
    for (const Run &u : run) if (u.re) { I &c = total[u.k]; c = add(c, mul(weight, u.re)); }
}

const I W64 = (I)1 << 64;
// Is Q positive definite? See the head of the file.
bool positive(const vector<vector<I>> &q, I unit, double &worst) {
    int n = (int)q.size(); typedef long double R; vector<vector<R>> L(n, vector<R>(n)), X(n, vector<R>(n));
    for (int i = 0; i < n; i++) for (int j = 0; j <= i; j++) {
        R t = (R)q[i][j] / (R)unit; for (int k = 0; k < j; k++) t -= L[i][k] * L[j][k];
        if (i == j) { if (!(t > 0)) return false; L[i][i] = sqrtl(t); } else L[i][j] = t / L[j][j];
    }
    for (int j = 0; j < n; j++) for (int i = j; i < n; i++) { R t = i == j; for (int k = j; k < i; k++) t -= L[i][k] * X[k][j]; X[i][j] = t / L[i][i]; }
    vector<vector<int64_t>> x(n, vector<int64_t>(n));
    for (int i = 0; i < n; i++) for (int j = 0; j <= i; j++) { R t = roundl(X[i][j] * 16777216.0L); need(fabsl(t) < 1e15L, "factor too large"); x[i][j] = (int64_t)t; }
    // numbers are kept as hi * 2^64 + lo; lo is brought back to [0, 2^64) after each sum
    auto split = [](I &hi, I &lo) { I c = lo >> 64; hi = add(hi, c); lo -= c * W64; };
    vector<vector<I>> hi(n, vector<I>(n)), lo(n, vector<I>(n)); worst = 1e9;
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
        I h = 0, l = 0; for (int k = 0; k <= i; k++) { I c = q[k][j] >> 64, d = q[k][j] - c * W64; h = add(h, mul(c, x[i][k])); l = add(l, mul(d, x[i][k])); }
        split(h, l); hi[i][j] = h; lo[i][j] = l;
    }
    for (int i = 0; i < n; i++) {
        if (x[i][i] == 0) return false;  // X must be invertible
        I diagonal = 0, others = 0;
        for (int j = 0; j < n; j++) {
            I h = 0, l = 0; for (int k = 0; k <= j; k++) { h = add(h, mul(hi[i][k], x[j][k])); l = add(l, mul(lo[i][k], x[j][k])); }
            split(h, l); if (i == j) diagonal = h; else others = add(others, add(absolute(h), 1));  // |h 2^64 + l| < (|h| + 1) 2^64
        }
        if (diagonal <= others) return false;
        worst = min(worst, 1 - (double)others / (double)diagonal);
    }
    return true;
}

// Fixed point: the integer v stands for v / 2^60.
const I ONE = (I)1 << 60;
I fixed(Q a) { I w = a.n / a.d, r = a.n % a.d; return add(mul(w, ONE), mul(r, ONE) / a.d); }  // error below 1
I times(I a, I b) { return mul(a, b) / ONE; }                                                  // error below 1

int main(int argc, char **argv) {
    need(argc == 2, "usage: check2 result.json"); ifstream file(argv[1]); need(bool(file), "cannot open the record");
    stringstream text; text << file.rdbuf(); Parser parser{text.str()}; J rec = parser.value();
    graph(rec.at("edges")); vector<int> g; automorphisms(g); need(group.size() == 120, "not 120 automorphisms");
    Q h0 = rational(rec.at("field")), floor = rational(rec.at("energy_floor"));
    const J &wc = rec.at("window_certificate"); Q c = rational(wc.at("c")), m = rational(wc.at("m")), gg = rational(wc.at("g"));
    Q a = rational(rec.at("window").at("low")), b = rational(rec.at("window").at("high"));

    // test states: exact unit vectors, then M and energy in fixed point
    I mag[2], en[2]; const char *names[2] = {"low_state", "high_state"};
    for (int t = 0; t < 2; t++) {
        const J &list = rec.at(names[t]); need(list.l.size() == V, "not 12 spins"); I f[V][3];
        for (int i = 0; i < V; i++) {
            need(list.at(i).l.size() == 3, "not a vector"); Q s[3]; I d = 1;
            for (int k = 0; k < 3; k++) { s[k] = rational(list.at(i).at(k)); d = mul(d / gcd(d, s[k].d), s[k].d); }
            I sum = 0; for (int k = 0; k < 3; k++) { I n = mul(s[k].n, d / s[k].d); sum = add(sum, mul(n, n)); f[i][k] = fixed(s[k]); }
            need(sum == mul(d, d), "a test spin is not a unit vector");
        }
        mag[t] = 0; for (auto &v : f) mag[t] += v[2];
        I e = 0; for (auto [i, j] : edges) for (int k = 0; k < 3; k++) e += times(f[i][k], f[j][k]);
        en[t] = e - times(fixed(h0), mag[t]);
    }
    // The numbers below come from fewer than 200 operations, each with an error below 13 units of 2^-60 (all factors
    // are below 13 in absolute value), so an error below 2^20 units in all; TOL is 2^24 units.
    const I TOL = (I)1 << 24; I A = fixed(a), B = fixed(b), H = fixed(h0), F0 = fixed(floor);
    need(!(c.n < 0) && a < b && mag[0] + TOL < A && B + TOL < mag[1], "window not between the test states");
    Q dl = a - m, dh = b - m, far = dl * dl < dh * dh ? dh * dh : dl * dl; I bound = fixed(gg - c * far);
    need(bound > max(en[0], en[1]) + TOL, "window not excluded");
    I lowH = fixed(rational(rec.at("critical_field").at("above"))), highH = fixed(rational(rec.at("critical_field").at("below")));
    need(H - lowH > 0 && times(H - lowH, B - mag[0]) > en[0] - F0 + TOL, "lower bound for h* not shown");
    need(highH - H > 0 && times(highH - H, mag[1] - A) > en[1] - F0 + TOL, "upper bound for h* not shown");
    need(!(b - a < rational(rec.at("jump"))), "jump not shown");
    printf("graph, test states and deduction hold: M = %.10f, %.10f; H = %.12f, %.12f; bound on the window %.12f\n", (double)mag[0] / (double)ONE,
           (double)mag[1] / (double)ONE, (double)en[0] / (double)ONE, (double)en[1] / (double)ONE, (double)bound / (double)ONE);

    for (int n = 0; n < 2; n++) {  // the two certificates
        const char *name = n ? "energy_certificate" : "window_certificate"; I unit = rec.at(name).at("denominator").num(); need(unit > 0, "bad denominator");
        Poly total;
        for (const J &block : rec.at("blocks").l) {
            map<Mono, int> index; vector<Mono> basis; map<pair<int, int>, I> entry;
            for (const J &e : block.l) {
                need(e.l.size() == 4, "bad entry"); Mono pq[2];
                for (int s = 0; s < 2; s++) { int last = -1; for (const J &x : e.at(s).l) { need(x.l.size() == 3, "bad monomial"); Part y{(int)x.at(0).num(), (int)x.at(1).num(), (int)x.at(2).num()};
                    need(last < y[0] && y[0] < V && y[1] >= 0 && y[1] < 8 && abs(y[2]) < 8, "bad monomial"); last = y[0]; pq[s].push_back(y); } }
                I value = e.at(2 + n).num(); map<pair<int, int>, I> here;
                for (auto &sigma : group) {
                    int at[2]; for (int s = 0; s < 2; s++) { Mono w = pq[s]; for (Part &y : w) y[0] = sigma[y[0]]; sort(w.begin(), w.end());
                        auto [it, fresh] = index.insert({w, (int)basis.size()}); if (fresh) basis.push_back(w); at[s] = it->second; }
                    here[{at[0], at[1]}] = here[{at[1], at[0]}] = value;
                }
                for (auto &[where, v] : here) need(entry.insert({where, v}).second, "entry given twice");
            }
            int size = (int)basis.size(); vector<vector<I>> q(size, vector<I>(size)); for (auto &[where, v] : entry) q[where.first][where.second] = v;
            for (int i = 0; i < size; i++) for (int j = 0; j <= i; j++) { need(q[i][j] == q[j][i], "not symmetric"); if (q[i][j]) expand(total, basis[i], basis[j], mul(i == j ? 1 : 2, q[i][j])); }
            double worst; need(positive(q, unit, worst), string(name) + ": a matrix is not shown positive definite");
            printf("%s: matrix of size %d positive definite (dominance margin %.3f)\n", name, size, worst);
        }
        map<U, Q> want; auto put = [&](U k, Q v) { auto [it, fresh] = want.insert({k, v}); if (!fresh) it->second = it->second + v; };
        Q cc = n ? Q{0, 1} : c, mm = n ? Q{0, 1} : m, low = n ? floor : gg, one{1, 1}, two{2, 1};
        for (auto [i, j] : edges) { put(key(i, 1, 0, 0) | key(j, 1, 0, 0), one); put(key(i, 0, 1, 0) | key(j, 0, 1, 0), one); put(key(i, 0, 0, 1) | key(j, 0, 0, 1), one); }
        put(0, cc * mm * mm - low);
        for (int i = 0; i < V; i++) {
            put(key(i, 0, 0, 1), Q{0, 1} - h0 - two * cc * mm);
            put(0, cc); put(key(i, 2, 0, 0), Q{0, 1} - cc); put(key(i, 0, 2, 0), Q{0, 1} - cc);  // c z_i^2
            for (int j = 0; j < i; j++) put(key(i, 0, 0, 1) | key(j, 0, 0, 1), two * cc);
        }
        for (auto &[k, v] : want) total.insert({k, 0});
        for (auto &[k, s] : total) { Q v = want.count(k) ? want[k] : Q{0, 1}; need(mul(s, v.d) == mul(v.n, unit), string(name) + ": the two sides are different polynomials"); }
        printf("%s: identity holds, %zu Cartesian monomials compared\n", name, total.size());
    }
    printf("ACCEPTED: window [%s, %s], h* in (%s, %s), jump > %s\n", rec.at("window").at("low").s.c_str(), rec.at("window").at("high").s.c_str(),
           rec.at("critical_field").at("above").s.c_str(), rec.at("critical_field").at("below").s.c_str(), rec.at("jump").s.c_str());
    return 0;
}
