# Result: Small cyclic Ramsey numbers of nested matchings

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Where this stands (2026-12-24).** The notes below this paragraph were written earlier; where they say "new",
read this paragraph instead.

- Six cells with l >= 4: R_cyc(NM_2k, K_l) = kl for (k, l) = (5, 4), (4, 6), (3, 8), (6, 4), (5, 5),
  (7, 4). No earlier source for the upper bounds was found (`novelty.toml`, with the places that could not be read).
- Reproductions: the l = 3 cells (D. Stephen, Zenodo 24954490), and the two monotone-path cells (6, 5) and (8, 4),
  which follow from claimed public proofs of Conjecture 4.32 (named in STATEMENT.md; not checked here).
- The lower bound kl for all k and l is elementary and is not claimed. For odd k the colouring of
  Proposition 3.2 of arXiv:2611.08375, on kl - 1 points, already gives it.
- The value kl does not persist: ../cyclic_ramsey_nested_words has explicit pairs with a larger value, the smallest k found
  being 18 (with l = 10).

**Second computation (2026-12-24, off-CI).** A helper of account B that was given only the statements wrote its own
encoding and its own LRAT checker. For the six cells and the l = 3 and monotone-path cells it found a colouring at one point
less and a refutation at the value, each proof accepted. The encoding was tested against the literal definition on
all colourings of up to 5 points and on random ones of up to 10. Cell (7, 4) needs symmetry breaking in both computations.

**Off-CI evidence, not claimed.** R_cyc(NM_8, K_7) = 28: colouring of 27 points, refutation at 28 accepted by that
checker, proof not stored. (6, 5) at 30 points and (8, 4) at 32 gave no answer in 2400 s each. Conjecture 4.32 also held in 25
further cells with 3 <= k <= 12.

**2026-12-17 prior-art note (literature recheck).** The l = 3 values below, R_cyc(NM_14, K_3) = 21,
R_cyc(NM_16, K_3) = 24, R_cyc(NM_18, K_3) = 27 and R_cyc(NM_20, K_3) = 30, and the l = 3 lower bound
R_cyc(NM_2k, K_3) >= 3k for every k, were published before this folder's runs (2026-12-13/14) in
D. Stephen, "Cyclic Ramsey numbers R_cyc(NM2k, K3) for k = 7-9: SAT certificates and kernel-checked
Lean 4 proofs", Zenodo, doi:10.5281/zenodo.24954490 (v1.1.0 dated 2026-12-08; v1.0.0 had k = 7, 8).
That record proves k = 7, 8, 9 with LRAT certificates and Lean 4 proofs, gives k = 10 as a SAT
result with LRAT only, and proves the 3k lower bound in Lean for all k. Here these four values are
independent reproductions. The l >= 4 values and the general lower bound for l >= 4 were not found
there or elsewhere.

**2026-12-14 update.** With a new interval-DP encoding of "no red cyclic NM_2k"
(`search_dp.py`; tens of thousands of clauses instead of millions), CaDiCaL settles the two
cells left open below in seconds, and four more in up to about 15 minutes each, each with an LRAT proof checked by this
repo's checkers (both, except the 1.4 GB proofs for (10, 3) and (7, 4): lrat_check.c only):

- R_cyc(NM_16, K_3) = 24 (k = 8, l = 3) [Table 28: >= 23]
- R_cyc(NM_12, K_4) = 24 (k = 6, l = 4) [>= 23]
- R_cyc(NM_10, K_5) = 25 (k = 5, l = 5) [>= 24]
- R_cyc(NM_14, K_4) = 28 (k = 7, l = 4) [>= 25]
- R_cyc(NM_18, K_3) = 27 (k = 9, l = 3) [outside Table 28, which stops at k = 8]
- R_cyc(NM_20, K_3) = 30 (k = 10, l = 3) [outside Table 28]

So every cell of Table 28 with kl <= 25 now has R_cyc(NM_2k, K_l) = kl, and so do (7, 4),
(9, 3) and (10, 3); for l = 3, R_cyc(NM_2k, K_3) = 3k for every k <= 10.
None is a counterexample to Conjecture 4.36. The lower bounds come from a general
construction proved below: R_cyc(NM_2k, K_l) >= kl for all k >= 1, l >= 2 (short argument,
reviewed by account D on another model, by no person; checked exactly by verify.py for k <= 10, 2 <= l <= 10). We found it stated in
neither arXiv:2604.16188 nor arXiv:2611.08375 (section "A general lower bound").

2026-12-13 results follow. New exact values (lower bound: a colouring checked by verify.py; upper bound: CaDiCaL UNSAT
with an LRAT proof accepted by this repo's own checkers, see below). Bracketed: the entry in
arXiv:2604.16188.

- R_cyc(NM_10, K_4) = 20 (k = 5, l = 4) [>= 20]
- R_cyc(NM_14, K_3) = 21 (k = 7, l = 3) [>= 21]
- R_cyc(NM_8, K_6) = 24 (k = 4, l = 6) [>= 23]
- R_cyc(NM_6, K_8) = 24 (k = 3, l = 8) [>= 24]
- R_cyc(NM_12, MP_5) = 22 (k = 6, l = 5) [>= 22]: the upper bound of Conjecture 4.32 holds
  here; the lower bound is Prop. 3.9 of arXiv:2611.08375 (its colouring, re-checked).
- R_cyc(NM_16, MP_4) = 23 (k = 8, l = 4) [>= 23]: likewise for Conjecture 4.32.

All four values of R_cyc(NM_2k, K_l) equal kl, so none is a counterexample to Conjecture 4.36.
With the published exact entries, every cell of Table 28 (2 <= k <= 8, 3 <= l <= 10) with
kl <= 24 now has R_cyc(NM_2k, K_l) = kl, except (k, l) = (8, 3) and (6, 4), where only >= 24
is known (below). [Both settled on 2026-12-14, see the update above.]

New lower bounds (circulant colourings of K_(kl-1), so each equals kl): R_cyc(NM_2k, K_l) >= kl
for (k, l) = (8, 3), (6, 4), (4, 7), (4, 8), (8, 4), (6, 5) [Table 28: >= 23, 23, 26, 28, 27,
25]. For even k the colouring is the circulant on kl - 1 vertices with red distances
{jl - 1, jl : 1 <= j <= k/2}; a scratch check (not recorded, rotation-invariant DP from one
cut) found it good for every even k <= 10 and 2 <= l <= 10. For odd k, red iff cyclic distance
<= k - 1 on kl - 1 vertices always works (the argument of arXiv:2611.08375 Prop. 3.9, odd
case: some chord of a cyclic NM_2k has distance >= k, and l vertices pairwise at distance >= k
need kl vertices), so Table 28's odd-k entries below kl ((3, 9), (5, 5), (5, 6), (7, 4),
(7, 5)) are already superseded by that observation; they are not claimed here.

Reproductions (controls): R_cyc(NM_6, K_3) = 9, R_cyc(NM_4, K_4) = 8 (Table 28) and
R_cyc(NM_6, MP_4) = 10 (Table 20).

No (k, l) with R_cyc(NM_2k, K_l) > kl was found; see Dead ends for the ranges.

All data are in `result.json`; `verify.py` re-checks every colouring and every member of the
construction family and rebuilds every CNF (about 2 minutes).

## How it was checked

Definitions are those of STATEMENT.md: the colouring of K_n^cyc is a symmetric n x n matrix of
R/B; a red cyclic NM_2k is a set of 2k vertices with a rotation x_1 < ... < x_k < y_k < ... < y_1
of their cyclic order whose k chords {x_i, y_i} are red; a blue K_l is l vertices with all pairs
blue; a blue cyclic MP_l is l vertices with a rotation v_1, ..., v_l of their cyclic order whose
l - 1 consecutive pairs are blue.

**Lower bounds (colourings).** `verify.py` checks each colouring with integer code only:
- largest red cyclic nested matching, by interval dynamic programming over each of the n cut
  points (a cyclic nested matching is nested in the linear order starting at some vertex; in
  [a, b] either an end is unused or the outermost chord is (a, b));
- blue K_l by clique search; blue cyclic MP_l by longest increasing blue path for each cut.
`test_problem.py` checks these three functions against the literal definitions (all subsets
and rotations) on 1200 random colourings of K_6 and K_7.

**Upper bounds (UNSAT).** `search.py unsat <kind> k l n proof.lrat f.cnf lex` writes the CNF
(one variable per edge, true = red; one clause per cyclic nested matching on each 2k-subset,
k of them per subset; one clause per l-subset for K_l, or per l-subset and rotation for MP_l;
then the lex-leader clauses below) and solves it with CaDiCaL 1.9.5 (python-sat 1.9.dev27,
options lrat=1, binary=0), writing a text LRAT proof. The proof is checked by
- `check_lrat.py`, copied unchanged from problems/rado_three_colour_b11/check_lrat.py on
  branch fm/b-rado-a34 (commit 9caae05), a Python RUP-only LRAT checker; and
- `lrat_check.c`, copied unchanged from problems/rado_three_colour_b11/lrat_check.c on branch
  fm/b-rado-ext (commit 07463b3), a second LRAT checker in C (`gcc -O2 -o lrat_check
  lrat_check.c`).
Both were written by agents of this repo, independently of CaDiCaL and of each other; both
accepted every proof recorded in `result.json` (`lrat_checked: true` there means both did).
`verify.py` rebuilds each CNF with its own code and checks the clause count and SHA-256 of the
recorded solver input. Proofs are not committed (they are 1 to 30 MB); CaDiCaL runs are
deterministic, so the commands below regenerate them, and the recorded `lrat_sha256` pins
the proof that was checked.

**Symmetry breaking (`sb = "lex"`).** Let D_n be the 2n symmetries of the n-gon (rotations
v -> v + t and reflections v -> t - v, mod n). For g in D_n and a colouring x, x o g (edge {a, b}
gets the colour of {g(a), g(b)}) is again a colouring. A rotation keeps the cyclic order of any
vertex set, and a reflection reverses it; reversing x_1 < ... < x_k < y_k < ... < y_1 gives
y_1 < ... < y_k < x_k < ... < x_1, again a nested matching, and reversing a monotone path gives a
monotone path, while cliques are unaffected. So x has a red cyclic NM_2k, a blue K_l or a blue
cyclic MP_l if and only if x o g has. Order the edges by variable number and colours by blue <
red, and let x* be the lexicographically least colouring in the orbit {x o g}. Then
x* <= x* o g for every g. The CNF adds, for every g != id, the clauses
"x <=_lex x o g" over the edges g moves (auxiliary e_i forced true when the first i pairs agree;
see `symmetry_clauses` in search.py). x* with e_i set to "the first i pairs agree" satisfies
them. Hence if any good colouring of K_n exists, the CNF with these clauses is satisfiable, so
UNSAT of that CNF implies every colouring of K_n has a red NM_2k or a blue K_l (MP_l). Sanity
check: on six small instances the number of models with these clauses equals the number of
D_n-orbits of models without them (counted separately in Python).

Commands (repo root, tools venv for python-sat):

    P=problems/cyclic_ramsey_nested_matching
    python $P/search.py sat K 3 3 8 c.json          # control colouring, likewise K 2 4 7, MP 3 4 9
    python $P/search.py circ K 5 4 19 c.json        # circulant colouring (also K 7 3 20, K 8 3 23, K 4 6 23)
    python $P/search.py unsat K 5 4 20 p.lrat f.cnf lex
    python $P/check_lrat.py f.cnf p.lrat && ./lrat_check f.cnf p.lrat
    uv run python $P/verify.py

The circulant colouring of K_23 for (k, l) = (6, 4) has red distances {3, 4, 7, 8, 11} (the
CNF route ran out of memory there; it was found by enumerating all 2^11 circulants).

| (kind, k, l, n) | clauses | CaDiCaL | proof | checkers |
| --- | --- | --- | --- | --- |
| K, 2, 4, 8 | 1332 | UNSAT, 0 s | 2357 bytes, sha256 319fe7edc5a9... | check_lrat.py, lrat_check.c |
| K, 3, 3, 9 | 2030 | UNSAT, 0 s | 2295 bytes, sha256 acaec5a9ba05... | check_lrat.py, lrat_check.c |
| K, 3, 8, 24 | 1177181 | UNSAT, 84 s | 55201313 bytes, sha256 48a1898eaf93... | check_lrat.py, lrat_check.c |
| K, 4, 6, 24 | 3114402 | UNSAT, 559 s | 246668608 bytes, sha256 88f0f479bfef... | lrat_check.c |
| K, 5, 4, 20 | 950147 | UNSAT, 59 s | 28389047 bytes, sha256 7741a8699137... | check_lrat.py, lrat_check.c |
| K, 7, 3, 21 | 840408 | UNSAT, 96 s | 18572231 bytes, sha256 6a9935b7a455... | check_lrat.py, lrat_check.c |
| MP, 3, 4, 10 | 3832 | UNSAT, 0 s | 683 bytes, sha256 1164d3a9af91... | check_lrat.py, lrat_check.c |
| MP, 6, 5, 22 | 4040500 | UNSAT, 30 s | 2469171 bytes, sha256 63a3b44851b9... | check_lrat.py, lrat_check.c |
| MP, 8, 4, 23 | 2029982 | UNSAT, 61 s | 20976592 bytes, sha256 5a57dae46df6... | check_lrat.py, lrat_check.c |

The Python checker ran out of the 2 GB memory budget on the 247 MB proof for (K, 4, 6, 24)
(it keeps the whole proof in memory); only lrat_check.c checked that one. Each check took
under 25 s. The SAT colourings were found in under 10 s each; UNSAT runs without symmetry
breaking took 110 s for (K, 5, 4, 20) and 265 s for (K, 7, 3, 21) (no proof kept).

**Interval-DP encoding (2026-12-14, `search_dp.py`, `enc = "dp"` in result.json).** Instead
of one clause per cyclic nested matching (C(n, 2k) k clauses), auxiliary variables F(a, L, t),
for a vertex a, 1 <= L <= n - 1 and 1 <= t <= k - 1 with 2t - 1 <= L, stand for "the arc
a, a+1, ..., a+L (mod n) holds t red chords pairwise nested in the arc's order". Clauses (only
the direction "structure present => F true"): F(a+1, L-1, t) -> F(a, L, t) and
F(a, L-1, t) -> F(a, L, t) (an end of the arc unused); red(a, a+L) -> F(a, L, 1) and
red(a, a+L) and F(a+1, L-2, t-1) -> F(a, L, t) (the arc's ends are the outermost chord); and
for L >= 2k - 1 the clause not(red(a, a+L) and F(a+1, L-2, k-1)). A cyclic NM_2k is exactly a
red chord {x_1, y_1} with k - 1 nested red chords strictly inside the clockwise arc from x_1 to
y_1 (in the rotation x_1 < ... < x_k < y_k < ... < y_1 every vertex lies on that arc). So a
good colouring extends to a model (give each F its true value; each clause holds), and in any
model F(a, L, t) is true whenever the arc really holds t nested red chords (induction on L),
so the last clauses exclude every red cyclic NM_2k. Hence the CNF (plus one clause per
l-subset for blue K_l) is satisfiable iff a good colouring of K_n exists. With `sb = "lex"`
the dihedral lex-leader clauses above are appended over the edge variables only (auxiliary
variables numbered after the F's); sound for the same reason as before, since the lex-least
colouring of an orbit is good and its F variables take its own DP values. `verify.py`
rebuilds this CNF with its own code (`dp_cnf_lines`, `lex_lines_after`) and checks count and
SHA-256; `test_problem.py` checks that search_dp.py and verify.py give byte-identical CNFs,
and that with the edge variables fixed the dp CNF is satisfiable iff the colouring is good
(literal definition; the residue colouring of K_(kl-1), all its single-edge flips, and random
colourings). Controls: the dp CNF reproduces SAT at kl - 1 and UNSAT at kl for (3, 3), (2, 4),
(5, 4), (7, 3) (all under 1 s, against 59 s and 96 s for the direct encoding at (5, 4) and
(7, 3)), and UNSAT at 24 for (4, 6) and (3, 8) (4 s and 16 s, against 559 s and 84 s).

    python $P/search_dp.py unsat 8 3 24 p.lrat f.cnf none    # likewise the rows below
    python $P/check_lrat.py f.cnf p.lrat && ./lrat_check f.cnf p.lrat

| (k, l, n) | sb | clauses | CaDiCaL | proof | checkers |
| --- | --- | --- | --- | --- | --- |
| 8, 3, 24 | none | 10472 | UNSAT, 1 s | 10848110 bytes, sha256 972936f0ad51... | check_lrat.py, lrat_check.c |
| 6, 4, 24 | none | 17538 | UNSAT, 12 s | 93114530 bytes, sha256 0cb79b252a3e... | check_lrat.py, lrat_check.c |
| 9, 3, 27 | none | 15075 | UNSAT, 84 s | 252524094 bytes, sha256 2d0aca119d07... | check_lrat.py, lrat_check.c |
| 5, 5, 25 | lex | 102732 | UNSAT, 27 s | 60837987 bytes, sha256 2c696ac9e1ce... | check_lrat.py, lrat_check.c |
| 10, 3, 30 | lex | 96342 | UNSAT, 916 s | 1434896678 bytes, sha256 395e5669415a... | lrat_check.c |
| 7, 4, 28 | lex | 92689 | UNSAT, 585 s | 1371707131 bytes, sha256 442042831221... | lrat_check.c |

Solver times are wall-clock on a shared 4-core machine (other agents' jobs running). The proofs
are kept outside the repo (run directory r5-cyclic-n24/proofs on the machine that ran them), not in the
repo; the commands regenerate them (CaDiCaL is deterministic) and result.json pins each by
SHA-256. check_lrat.py ran out of the 3 GB budget on the 1.4 GB proofs for (10, 3, 30) and
(7, 4, 28) (it holds the whole proof in memory); lrat_check.c, which streams, accepted each in
under a minute.

## A general lower bound: R_cyc(NM_2k, K_l) >= kl for all k >= 1, l >= 2 (reviewed by account D, by no person)

**Status: a short human-checkable argument written on 2026-12-14, reviewed for correctness by account D on
another model on 2026-12-25 (Review below: no error found) and by no person.** `verify.py` checks the construction exactly for 1 <= k <= 10, 2 <= l <= 10 (the
"constructions" record in result.json) as finite evidence only.

**Construction.** Let n = kl - 1 and put the vertices 0, ..., n-1 on the circle in this order.
For distinct u, v let delta(u, v) in {1, ..., n-1} be the clockwise difference (v - u) mod n.
Colour {u, v} red iff delta(u, v) mod l is 0 or l - 1, and blue otherwise.
This is well defined: delta(v, u) = n - delta(u, v) = -1 - delta(u, v) (mod l), because
n = kl - 1, and r -> -1 - r swaps the residues 0 and l - 1. Equivalently it is the circulant
whose red cyclic distances are the d <= n/2 with d = 0 or -1 (mod l). For even k these are
exactly {jl - 1, jl : 1 <= j <= k/2} below n/2 (jl = kl/2 > n/2 never occurs), i.e. the
colouring that the first session's scratch check found for even k <= 10; the (6, 4) colouring
of K_23 recorded above (red distances 3, 4, 7, 8, 11) is this one.

**No red cyclic NM_2k.** Suppose red chords {x_i, y_i}, i = 1..k, with
x_1 < x_2 < ... < x_k < y_k < ... < y_1 in the clockwise order starting at x_1. Write
p(v) = delta(x_1, v) for v != x_1 and p(x_1) = 0; p increases along that order and is at most
n - 1. Let L_i = p(y_i) - p(x_i) = delta(x_i, y_i). Then
L_i - L_(i+1) = (p(y_i) - p(y_(i+1))) + (p(x_(i+1)) - p(x_i)) >= 2, so any two of L_1, ..., L_k
differ by at least 2. Each chord is red, so L_i = 0 or -1 (mod l), and 1 <= L_i <= n - 1 =
kl - 2. The integers in [1, kl - 2] that are 0 or -1 mod l are exactly jl - 1 and jl for
1 <= j <= k - 1 (as l >= 2, (k-1)l <= kl - 2, and kl - 1 is too large). They form k - 1 blocks
{jl - 1, jl} of two consecutive integers, and each block holds at most one L_i. So at most
k - 1 chords, a contradiction.

**No blue K_l.** Suppose v_1, ..., v_l are pairwise joined by blue edges. Since the colour of
{u, v} depends only on delta(u, v), rotate so that their positions are 0 <= p_1 < ... < p_l
<= n - 1 (indices by position). For i < j, delta(v_i, v_j) = p_j - p_i, so blue means
p_j - p_i is neither 0 nor -1 mod l. Let r_i = p_i mod l. The r_i are pairwise distinct (no
difference is 0 mod l), so they are all of Z_l, each once; let s(r) be the index with
r_(s(r)) = r. For every r in Z_l: if s(r - 1) > s(r), then i = s(r) < j = s(r - 1) has
r_j = r_i - 1, i.e. p_j - p_i = -1 mod l, which is red. So s(r - 1) < s(r) for every r, and
s(0) < s(1) < ... < s(l - 1) < s(0) (as l >= 2), a contradiction.

So the colouring of K_(kl-1)^cyc has no red cyclic NM_2k and no blue K_l, and
R_cyc(NM_2k, K_l) >= kl for all k >= 1, l >= 2: the lower bound half of Conjecture 4.36 of
arXiv:2604.16188. The same rule on kl vertices is not even a colouring (not symmetric) for
l >= 3, which `test_problem.py` checks.

**Is it new?** Not as far as we found. arXiv:2604.16188 states the value kl only as Conjecture
4.36, with Kissat lower bounds below kl in Table 28 (for example >= 23 at (8, 3) and (6, 4)),
and proves no general lower bound for NM versus K_l (its proved circulant bounds are for NM
versus NM, Theorem 4.29, and NM versus stars, Propositions 4.34 and 4.35). arXiv:2611.08375
Proposition 3.9 is about MP_l, not K_l: its odd-k colouring (red iff cyclic distance <= k - 1)
on kl - k vertices, and an explicit non-circulant colouring for even k; it states no bound
for K_l except Theorem 4.1 (asymptotic, > kl for some large k). The odd-k observation in the
Outcome above (red iff cyclic distance <= k - 1 on kl - 1 vertices) adapts its odd case; the
residue colouring here is a different colouring and works for every k. Both papers opened on
2026-12-14 through a fetch tool (text read by a model, so a missed remark is possible). The
argument is short, so it may well be known to the authors; we found no statement of it.

## Review

### Review by account D, 2026-12-25 (a review of correctness, not of novelty)

Reviewer: account D on `claude-fable-5-2`; the authors' runs were on Claude Opus models, so this is another model, and no
person has reviewed the folder. Commit reviewed: f4f14abc537b1f1513107c464b8a283f301a6dd7.

**Verdict: every recorded value holds on every check made.** For each of the 15 cells with a recorded refutation
(the six cells with l >= 4, the l = 3 cells k = 7, 8, 9, 10, the two monotone-path cells and the three controls) a formula
written by the reviewer has a good colouring on one point less and is unsatisfiable at the recorded value. Which of
these values are reproductions is said under Outcome; this review made no literature search.

What was done.

- `docs/review-d/cyclic_ramsey_nested_matching_fable_check.py`, written from STATEMENT.md before `search.py`,
  `search_dp.py` and the text above about the dp encoding were read; nothing is imported from the folder. Its formula has
  a variable g(a, m, j) for "the arc of m vertices from a holds j nested red chords" and three implications; it is the
  same recursion over arcs as the folder's dp encoding, found separately, with other variables and no shared code.
  - `selftest` (26 s): the definitions, taken literally (all vertex sets and starting points), against the faster
    functions on all 1,024 colourings of 5 points and 700 random ones of 6 to 9 points, 21,946 comparisons, 0 differences;
    the formula with every edge fixed against the definitions, 584 colourings, 0 differences; "a good colouring
    exists" by a search through all colourings of 2 to 6 points against the formula, for nine (kind, k, l), with and
    without the symmetry clauses, 90 formulas, 0 differences; and the symmetry clauses: every colouring of 4 and 5
    points has an image under a rotation or reflection that satisfies them.
  - `solve`, for each cell: on one point less than the recorded value CaDiCaL 3.1.1 finds a
    colouring, which the reviewer's functions accept; at the recorded value it answers UNSATISFIABLE and the LRAT
    proof is accepted by the LRAT checker written for these reviews (not an established checker). No symmetry
    clauses were needed for: K (2,4) at 8, (3,3) at 9, (5,4) at 20 (1 s), (7,3) at 21, (8,3) at 24 (3 s), (3,8) at 24
    (32 s), (4,6) at 24 (9 s), (6,4) at 24 (26 s), (5,5) at 25 (73 s), (9,3) at 27 (76 s), (10,3) at 30 (1,075 s, a
    proof of 3.3 GB); MP (3,4) at 10, (6,5) at 22 (2 s), (8,4) at 23 (2 s). With the symmetry clauses: K (7,4) at 28 (809 s, a proof of 1.7 GB; without
    them no answer in 1,500 s, as in the folder's two computations) and (10,3) at 30 again (719 s).
  - `record`: all 15 recorded colourings are good by the reviewer's functions, and the residue colouring on kl - 1
    points is symmetric with no red NM_2k and no blue K_l for all 90 pairs k <= 10, 2 <= l <= 10 (21 of them also by
    the literal definitions).
- The general lower bound (section above) was read and reworked by hand: the colouring is well defined; the lengths
  L_i of nested red chords differ by at least 2 and lie in k - 1 blocks {jl - 1, jl}; a blue K_l would order the
  residues cyclically. No error found. The paragraph on symmetry breaking and the one on the dp encoding were read:
  both arguments are sound.
- The folder's checks, run again: `verify.py` exit 0 (2 min 18 s); controls 3 good and 26 bad, as they must; pytest
  37 passed. Near misses of the reviewer's own for `verify.py`: an upper bound with no refutation behind it (three
  kinds), a value of 21 for (5,4), a refutation recorded as not checked or filed under another k, and one edge
  changed in the colourings for (6,4), (4,8) and MP (6,5) (two edges each) were all rejected; a rotated colouring was
  accepted, as it must be; the record without the colouring for (6,4) at 23 was accepted, because the residue
  construction, which `verify.py` checks for k, l <= 10, already gives that lower bound.

Not checked: the folder's 15 stored proofs and their checks by cake_lpr in CI (cake_lpr and drat-trim are not
installed here; the reviewer's pass of 2026-12-22 named in the claim was on those proofs); `search.py`, `search_dp.py`,
`check_lrat.py` and `lrat_check.c` were not read line by line; `verify.py` was run and not read line by line; the
second computation of 2026-12-24 by account B's helper is not in the repo and was not seen; the cell (4,7) at 28
(off-CI evidence above) and the dead ends; D. Stephen's Zenodo record, the two public proofs of Conjecture 4.32,
arXiv:2604.16188 and arXiv:2611.08375 were not opened in this review; the literature search and novelty.toml. The
note in `result.json` still calls the general argument "unreviewed": the record was left as it is.

## Dead ends

- **Circulant colourings above kl.** For (k, l) = (5, 4), (7, 3), (8, 3), (6, 4), (4, 6),
  (3, 8) no circulant colouring of K_kl^cyc avoids both a red NM_2k and a blue K_l (all
  2^floor(kl/2) circulants, by CNF and by direct enumeration). So a counterexample to 4.36 this
  small, if any, is not circulant; and for (5, 4), (7, 3), (4, 6), (3, 8) there is none.
- **(k, l) = (8, 3), N = 24 undecided [settled 2026-12-14 by the dp encoding]:** CaDiCaL with lex-leader clauses ran 1200 s without an
  answer (5.9 million clauses), and a second run of 2700 s also gave none.
- **(k, l) = (6, 4), N = 24 not tried with a general solver [settled 2026-12-14 by the dp
  encoding]:** the CNF has about 16 million
  clauses and CaDiCaL ran out of the 2 GB memory budget while loading it.
- **Larger kl** (25 and up) was not attempted for K_l beyond circulant lower bounds: the
  NM_2k clause count C(N, 2k) k exceeds 16 million there for k >= 5.
- **4.32 upper bound, other open cells** ((3, 10), (4, 9), (4, 10), (5, 6), (5, 7), (6, 6),
  (7, 5), (7, 6), (8, 5)) not attempted: 26 to 131 million clauses.
- **check_lrat.py on large proofs:** it holds the whole proof in memory and failed on the
  247 MB proof under 2 GB; lrat_check.c (streaming) checked it.
- **dp encoding, cells not settled (2026-12-14; shared machine, solver often at about half a
  core):** (4, 7) and (6, 5) at N = kl: no answer in 480 s with lex clauses (N = 28 and 30;
  the l-subset clauses, C(28, 7) and C(30, 5), dominate). (7, 4) at 28: no answer in 600 s
  without symmetry breaking, nor in 480 s with lex clauses (it then took 585 s with lex
  clauses, recorded above). (5, 6), (8, 4), (4, 8)
  and larger were not run. The lower bound kl holds for all of them (residue construction).
- **Structured counterexamples to Conjecture 4.36 for l = 3 (2026-12-14, dp encoding plus
  equality clauses, no proofs kept, computational evidence only):** no circulant colouring of
  K_3k^cyc has no red cyclic NM_2k and no blue K_3, for k = 10..16, 20, 24, 28, 32 (k = 36, 40
  not finished in 60 s); no colouring invariant under the rotation v -> v + 2, nor under
  v -> v + 3, for k = 10, 12, ..., 20 (all UNSAT in under 10 s). Theorem 4.1 of
  arXiv:2611.08375 gives R_cyc(NM_2k, K_3) > 3k only for some large k; whatever colourings
  do it at N = 3k, none is circulant or 2- or 3-rotation-invariant in these ranges.
