# Result: OEIS A063880: no other primitive term with few distinct primes

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

An exact exhaustive search finds no powerful n with F(n) = prod sigma(p^e)/(p^e+1) = 2 (no
primitive term of A063880) in these classes, every exponent of an odd prime unbounded:

| distinct primes k | class | solutions | nodes | time (1 core) |
| --- | --- | --- | --- | --- |
| 2 | odd, or v_2 = 2..60 | only 108 = 2^2 3^3 | 61 | < 1 s |
| 3 | odd, or v_2 = 2..22 | none | 707,410 | 17 s |
| 4 | odd, or v_2 = 2..11 | none | 2,917,050 | 56 s |
| 4 | v_2 = 12 / 13 / 14 | none | 4,846,593 / 15,337,375 / 49,515,538 | 92 / 256 / 679 s |
| 5 | odd | none | 65,260 | 1 s |
| 5 | v_2 = 2 / 3 / 4 / 5 / 6 | none | 2,009 / 66,114 / 1,918,424 / 1,392,476 / 7,605,475 | < 1 / 1 / 44 / 12 / 81 s |

Consequence for four primes: a primitive term other than 108 with exactly four distinct
primes is even with v_2(n) = a >= 15, and each of its odd primes q satisfies
q > (2^(a+1)-1)/3 - 1 >= 21844 (the odd factors multiply to 1 + 3/(2^(a+1)-1), the other two
exceed 1, and f(q, e) - 1 > 1/(q+1) by F2), so n >= 2^15 (21851 * 21859 * 21863)^2 > 3.5 * 10^30.

Status of each row: k = 3 (all classes shown) and odd k = 4, 5 reproduce, by an independent
method, cases that Math-Eray/001 claims (k <= 3 in Lean; odd k <= 5 by computer; neither
reviewed here). Even k = 4 with 7 <= v_2 <= 14 and even k = 5 with 2 <= v_2 <= 6 are new as
far as the literature check found (Math-Eray/001 records even k = 4 only with every exponent
<= 6, as numerical evidence). Not covered: k = 4 with v_2 >= 15; k = 5 with v_2 >= 7; k >= 6
(odd k = 6 did not finish within 7 minutes).

## Pruning argument

Notation: f(p, e) = sigma(p^e)/(p^e+1), L(p) = p/(p-1), target T = 2. A candidate is a list
of primes p_1 < ... < p_k with exponents e_i >= 2 and prod f(p_i, e_i) = T.

Facts (all checked exactly on a grid by verify.py):

- F1. L(p) - f(p, e) = (p+1)/((p-1)(p^e+1)) > 0, so f(p, e) < L(p), f strictly increasing
  in e, f(p, e) -> L(p). Also f(p, 1) = 1.
- F2. For e >= 2: 1/(p+1) < p/(p^2+1) = f(p, 2) - 1 <= f(p, e) - 1 < L(p) - 1 = 1/(p-1).
- F3. f(p, 2) = 1 + p/(p^2+1) and L(p) are strictly decreasing in p.

Search tree. A node fixes the primes p_1 < ... < p_j (j = k - m), each with an exact exponent
or a *cell* e in [E, infinity). Let P_lo be the product with every cell at its lower end and
P_sup the product with every cell factor replaced by L(p). The true partial product P lies in
[P_lo, P_sup) (strictly below P_sup when a cell is present, by F1), and the m remaining
factors must multiply to R = T/P, so R lies in (R_min, R_max] with R_min = T/P_sup,
R_max = T/P_lo (R = R_min = R_max exactly when there are no cells). Each remaining factor is
> 1 and, for remaining primes > q, < L(q) (F2, F3).

- B1 (prune). If m >= 1 and P_lo >= T there is no solution: the remaining factors exceed 1.
- B2 (next prime, m >= 2). The next prime q must satisfy f(q, 2) < R_max (its own factor is
  at least f(q, 2) by F1 and the other m-1 factors exceed 1) and L(q)^m > R_min (all m
  factors are < L(q) and their product R is >= R_min, > R_min with cells). By F3 the first
  condition holds on an up-set and the second on a down-set of q, so q runs over a finite
  interval. The loop starts at max(last+1, floor(1/(R_max-1)) - 1): below that, F2 gives
  f(q, 2) - 1 > 1/(q+1) > R_max - 1.
- B3 (last prime, m = 1). The last factor f(s, d) = R, so by F2
  1/(R_max-1) - 1 < s < 1/(R_min-1) + 1; with no cells this window has width 2. For each
  prime s in the window, all primes are fixed and B6 solves for the exponents.
- B4 (exponent of a new prime, m >= 2). If L(q) > R_max, every admissible e has
  f(q, e) < R <= R_max, a finite list by F1. Otherwise q gets the cell [2, infinity).
- B5 (refinement). A cell [E, infinity) may be split into e = E exactly and the cell
  [E+1, infinity): a partition, so no solution is lost. The search splits (the cell with the
  most slack L/f) when R_min <= 1, or when the R-interval is wide (m >= 2:
  R_max - 1 > 2(R_min - 1); m = 1: the window of B3 is longer than 6). If P_sup > T this ends:
  splitting raises every lower end, P_lo tends to P_sup > T, and B1 prunes. If P_sup = T
  exactly while m >= 1 (a *closure*: a limit configuration hitting 2), B5 alone does not end,
  and the program stops with an error. No closure occurred in any recorded run.
- B6 (all primes fixed). For cells [E_i, infinity) and a target T': no solution if
  prod f(p_i, E_i) > T' or prod L(p_i) <= T' (F1). With one cell, scan e upward until
  f(p, e) >= T' (finite because T' < L(p)) and test equality. With several, split as in B5;
  this ends because the lower product tends to prod L > T'.

Every candidate lies in exactly one branch of this tree, every discarded branch is empty by
B1-B6, and every leaf test is an exact equality, so a run that finishes without a closure
lists every solution of its class.

Why v_2 is bounded. Giving the prime 2 a cell creates the closure L(2) = 2 at depth one: with
2^a and a large, the odd part must satisfy prod f = 1 + 3/(2^(a+1)-1), which tends to 1, so
B2 gives no upper bound on the odd primes. The program therefore gives 2 only exact
exponents a in a stated range; each a is a separate finite run. (For a fixed a, B2 bounds the
smallest odd prime q of a solution by 1/(q+1) < 3/(2^(a+1)-1).)

## How it was checked

Search (Python 3.13.18, exact integers; deterministic Miller-Rabin below 3.3 * 10^24, which
no run approached: the largest number tested is recorded per run):

```sh
D=problems/a063880_primitive_omega
python3 $D/search.py --quick
python3 $D/search.py --k 2 --odd --amin 2 --amax 60 --out $D/data/k2_odd_a2-60.json
python3 $D/search.py --k 3 --odd --amin 2 --amax 22 --out $D/data/k3_odd_a2-22.json
python3 $D/search.py --k 4 --odd --amin 2 --amax 11 --out $D/data/k4_odd_a2-11.json
for a in 12 13 14; do python3 $D/search.py --k 4 --amin $a --amax $a --out $D/data/k4_a$a.json; done
python3 $D/search.py --k 5 --odd --out $D/data/k5_odd.json
for a in 2 3 4 5 6; do python3 $D/search.py --k 5 --amin $a --amax $a --out $D/data/k5_a$a.json; done
```

Planted-target tests: for random powerful n0 with 2 to 4 primes, the same program run with
target F(n0) in place of 2 finds n0 (a quick version is in test_problem.py).

Each run's record (solutions, nodes, refinements, largest number tested for primality, time)
is in `data/` and collected in `result.json`; no run met a closure. The largest number tested
for primality in any run is about 7.7 * 10^17, far below the 3.3 * 10^24 limit of the test.

verify.py (independent code, Fractions only, no import from this folder; about 12 s): checks
F1-F3 and the B2 start bound on a grid; re-runs k = 2 (odd and v_2 = 2..40: finds exactly
108), k = 3 (odd and v_2 = 2..18) and k = 4 (odd and v_2 = 2..9) with its own enumerator
(different refinement order and thresholds, last prime found by the B2 conditions instead of
the F2 window), plus two planted targets it must find; and checks that the recorded k = 4 runs
cover v_2 = 2..14 and the odd class with no solutions. The runs with v_2 >= 10 for k = 4 and
all k = 5 runs are not repeated by verify.py (too slow); test_problem.py re-runs k = 4 odd and
v_2 = 2..7 with search.py and 30 planted targets. Controls: controls/verify/good (2 files),
controls/verify/bad (6 files: 108 missing, a fake solution, a planted solution missed, a gap
in the v_2 coverage, an exponent 1, a float).

```sh
python3 problems/a063880_primitive_omega/verify.py
python3 -m pytest problems/a063880_primitive_omega -q
```

## Review

Not reviewed.

## Dead ends

- Giving 2 a cell [E, infinity) (the closure L(2) = 2): the search cannot finish, so the even
  case is done one exponent a at a time. Run time grows by a factor of about 2 to 7 per step in
  a (4.8, 15.3 and 49.5 million nodes at a = 12, 13, 14), so a = 15 (estimated 30+ minutes)
  was not run, and larger a needs a new idea,
  for example an arithmetic argument for the odd part 1 + 3/(2^(a+1)-1) such as the one
  Math-Eray/001 describes for k = 3.
- Odd k = 6 did not finish within 7 minutes (stopped; no record kept).
- An earlier version with fractions.Fraction was about 5 times slower; the recorded runs use
  integer pairs (same tree, same node counts at a = 9, 10).
