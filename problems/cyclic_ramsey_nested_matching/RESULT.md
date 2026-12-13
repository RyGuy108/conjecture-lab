# Result: Small cyclic Ramsey numbers of nested matchings

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

New exact values (lower bound: a colouring checked by verify.py; upper bound: CaDiCaL UNSAT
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
is known (below).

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

All data are in `result.json`; `verify.py` re-checks every colouring and rebuilds every CNF
(about 30 s).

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

## Review

None yet.

## Dead ends

- **Circulant colourings above kl.** For (k, l) = (5, 4), (7, 3), (8, 3), (6, 4), (4, 6),
  (3, 8) no circulant colouring of K_kl^cyc avoids both a red NM_2k and a blue K_l (all
  2^floor(kl/2) circulants, by CNF and by direct enumeration). So a counterexample to 4.36 this
  small, if any, is not circulant; and for (5, 4), (7, 3), (4, 6), (3, 8) there is none.
- **(k, l) = (8, 3), N = 24 undecided:** CaDiCaL with lex-leader clauses ran 1200 s without an
  answer (5.9 million clauses); a second run is recorded in the session file.
- **(k, l) = (6, 4), N = 24 not tried with a general solver:** the CNF has about 16 million
  clauses and CaDiCaL ran out of the 2 GB memory budget while loading it.
- **Larger kl** (25 and up) was not attempted for K_l beyond circulant lower bounds: the
  NM_2k clause count C(N, 2k) k exceeds 16 million there for k >= 5.
- **4.32 upper bound, other open cells** ((3, 10), (4, 9), (4, 10), (5, 6), (5, 7), (6, 6),
  (7, 5), (7, 6), (8, 5)) not attempted: 26 to 131 million clauses.
- **check_lrat.py on large proofs:** it holds the whole proof in memory and failed on the
  247 MB proof under 2 GB; lrat_check.c (streaming) checked it.
