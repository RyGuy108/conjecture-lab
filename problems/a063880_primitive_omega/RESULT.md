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
| 4 | v_2 = 15 / 16 (C port) | none | 229,683,739 / 885,584,479 | 394 / 1205 s |
| 5 | odd | none | 65,260 | 1 s |
| 5 | v_2 = 2 / 3 / 4 / 5 / 6 | none | 2,009 / 66,114 / 1,918,424 / 1,392,476 / 7,605,475 | < 1 / 1 / 44 / 12 / 81 s |
| 5 | v_2 = 7 (C port) | none | 38,165,457 | 47 s |

The rows k = 4, v_2 = 15, 16 and k = 5, v_2 = 7 were run with search_fast.c, a node-for-node
C port of search.py (same tree, same tests B1-B6, GMP integers). Before these runs the port
reproduced every counter (nodes, refinements, leaf tests, largest prime tested, solutions) of
the recorded search.py runs for k = 4, v_2 = 12, 13, 14 and k = 5, v_2 = 2..6, and of search.py
on the small classes and 40 planted targets ("How it was checked"). Its times are wall-clock
on a shared machine (load about 8 on 4 cores);
on v_2 = 12..14 it ran 9-13 times faster than search.py.

Consequence for four primes: a primitive term other than 108 with exactly four distinct primes
is even with v_2(n) = a >= 17, and each of its odd primes q satisfies
q > (2^(a+1)-1)/3 - 1 >= 87380 (the odd factors multiply to 1 + 3/(2^(a+1)-1), the other two
exceed 1, and f(q, e) - 1 > 1/(q+1) by F2), so n >= 2^17 (87383 * 87403 * 87407)^2 > 5.8 * 10^34.
By the 2-adic lemma ("Theory") one of its three odd exponents is = 3 (mod 4).

Status of each row: k = 3 (all classes shown) and odd k = 4, 5 reproduce, by an independent
method, cases that Math-Eray/001 claims (k <= 3 in Lean; odd k <= 5 by computer; neither
reviewed here). Even k = 4 with 7 <= v_2 <= 16 and even k = 5 with 2 <= v_2 <= 7 are new as
far as the literature check found (Math-Eray/001 records even k = 4 only with every exponent
<= 6, as numerical evidence; rechecked 2026-12-21, round 8). Not covered: k = 4 with
v_2 >= 17; k = 5 with v_2 >= 8; k >= 6 (odd k = 6 did not finish within 7 minutes).

No argument closing k = 4 for every v_2 was found; what was proved on the way (a 2-adic
lemma and an exact two-prime identity) and why it does not bound v_2 is in "Theory".

## Theory (round 8): the odd part for k = 4

Write n = 2^a q1^e1 q2^e2 q3^e3 with odd primes q1 < q2 < q3, a >= 1, every e_i >= 2, and
M = 2^(a+1) - 1. Since f(2, a) = M/(2^a + 1), F(n) = 2 is the equation

    f(q1, e1) f(q2, e2) f(q3, e3) = 2(2^a+1)/M = 1 + 3/M.                  (*)

T1 (ordering and size; F2, F3). For odd q < q' and any e, e' >= 2,
f(q', e') < L(q') = 1 + 1/(q'-1) <= 1 + 1/(q+1) < f(q, 2) <= f(q, e) (q' >= q + 2). So
x_i = f(q_i, e_i) - 1 satisfies x1 > x2 > x3 > 0, and (*) gives 3/M > x1 > 1/(q1+1) and
(1 + x1)^3 > 1 + 3/M. Hence (2^(a+1)-1)/3 - 1 < q1 and every odd prime exceeds that bound.

T2 (2-adic lemma). For an odd prime q and e >= 1, with c(e) := v_2(f(q, e)),
c(e) = -1 if e is even and c(e) = v_2(e+1) - 1 if e is odd. Proof: for e even, sigma(q^e)
is a sum of e + 1 odd terms, so odd, and q^e + 1 = 2 (mod 4). For e odd,
q^e + 1 = (q+1)(q^(e-1) - q^(e-2) + ... + 1) with an odd second factor (e odd terms), and
sigma(q^e) = (q^(e+1) - 1)/(q - 1) has v_2 = v_2(q+1) + v_2(e+1) - 1 by the lifting-the-exponent
lemma (v_2(q^m - 1) = v_2(q - 1) + v_2(q + 1) + v_2(m) - 1 for even m). Also f(2, a) is odd
over odd. So every term n of A063880 (F(n) = 2, v_2(2) = 1) satisfies
sum over odd p | n of c(v_p(n)) = 1; as c(e) >= 1 only for e = 3 (mod 4), some odd prime has
exponent = 3 (mod 4). (Math-Eray/001, docs/A063880.md, states a 2-adic identity for all members
and uses congruences e = 3 (mod 8), e = 7 (mod 16) in its three-prime analysis; T2 is that
identity, re-derived here, not new.) For k = 4 it says c(e1) + c(e2) + c(e3) = 1: for instance
not all three exponents are even, and if exactly one is even the other two have
c = 1, 1 (both = 3 mod 8) or c = 2, 0 or 0, 2 (one = 7 mod 16, the other = 1 mod 4).

T3 (exact two-prime identity). Fix q1, e1 and write f(q2, e2) f(q3, e3) = (1 + 3/M)/f(q1, e1)
= (w + u)/w with integers w, u > 0. Put y_j = 1/(f(q_j, e_j) - 1) = A_j/H_j in lowest terms
(y = (q^e + 1)/(q + q^2 + ... + q^(e-1)) before reduction). Then
(1 + 1/y2)(1 + 1/y3) = (w + u)/w is equivalent to

    (u y2 - w)(u y3 - w) = w (w + u) =: N.

With P_j = u A_j - w H_j and gamma_j = gcd(u, H_j) = gcd(P_j, H_j), the integers
P_j' = P_j/gamma_j and H_j' = H_j/gamma_j are coprime and P2' P3' = N H2' H3', so H3' | P2',
H2' | P3', and s = P2'/H3', t = P3'/H2' are integers with s t = N. (For e1 = 2,
N = M (M+3) (q1^2 + q1 + 1)(q1^2 + 1).) So for each (q1, e1, e2, e3) a solution gives a
divisor s of a number that factors into pieces of size about M^2, and (q2, q3) is a common
integer root of the two equations P2' = s H3', P3' = t H2'. verify.py checks T2 on a grid and on
every term below 200000, and T3 on 60 planted cases.

Why this does not close k = 4. T1 and T2 restrict exponents and sizes but leave, for every a,
about M^2/ln M pairs (q1, q2) with no contradiction: the q3 that (*) forces always lies in a
window of width 2, and nothing above excludes it. T3 replaces the scan over q2 by a scan over
divisors s of N and an elimination of q3 (a quartic in q2 when e2 = e3 = 2, higher degree
otherwise), for every q1 and every exponent pair; that is a different finite search per a,
not a bound on a. Bounding a would need an argument that the near-solutions of (*) (q1 between M/3 and M + 1,
q2 and q3 larger) cannot be exact, which was not found. The scan over pairs (q1, q2) is what
makes the search cost grow by a factor of 3 to 5 per step in a.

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

C port (round 8). search_fast.c builds with the system GMP library (gmp.h is not installed
here, so it declares the few mpz prototypes it uses):

```sh
D=problems/a063880_primitive_omega
gcc -O2 -o /tmp/a063880_fast $D/search_fast.c -l:libgmp.so.10        # gcc 13.3, libgmp 6.3
for a in 12 13 14; do /tmp/a063880_fast --k 4 --amin $a --amax $a; done   # port check
for a in 15 16; do nice -n 10 /tmp/a063880_fast --k 4 --amin $a --amax $a > $D/data/k4_a$a.json; done
for a in 2 3 4 5 6; do /tmp/a063880_fast --k 5 --amin $a --amax $a; done   # port check, k = 5
nice -n 10 /tmp/a063880_fast --k 5 --amin 7 --amax 7 > $D/data/k5_a7.json
```

(The JSON files in data/ were re-indented; their content is the program's output.)

Port check: on k = 4, v_2 = 12, 13, 14 the port printed exactly the recorded search.py counters
(4,846,593 / 15,337,375 / 49,515,538 nodes; refinements, leaf tests, largest prime tested and
the empty solution lists equal too) in 7 / 20 / 75 s, and on k = 5, v_2 = 2..6 the counters of data/k5_a2.json .. k5_a6.json
(data/port_check_k5_a2-6.json); the k = 4 records are in data/port_check_a12-14.json and in result.json under port_check, which verify.py compares with
the search.py runs field by field. test_problem.py builds the port and compares it with
search.py on k = 2 (odd, v_2 <= 40), k = 3 (odd, v_2 <= 12), k = 4 (odd, v_2 <= 6, and v_2 = 8),
k = 5 (v_2 = 2) and on 15 planted targets; a separate run compared 6 classes up to
k = 5, v_2 <= 3 and 40 planted targets (all equal). Primality in the port: a segmented sieve of
Eratosthenes for ranges longer than 4096, otherwise Miller-Rabin with Montgomery arithmetic and
the deterministic base sets {2..13} below 3,474,749,660,383, {2..17} below 341,550,071,728,321,
{2..23} below 3,825,123,056,546,413,051, the first 12 primes below 2^63 (Jaeschke 1993;
Sorenson and Webster 2017); the port stops if a number >= 2^63 needs a test. It was compared
with search.py's test on 60,000 numbers (all of 0..19999, random below 10^13 and 2^63, and
known strong pseudoprimes): no difference. The largest number tested at v_2 = 16 is
243,816,614,109,454,849 (about 2.4 * 10^17).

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

### Review by account D, 2026-12-23

Reviewer: account D, model `claude-fable-5-2`. Commit reviewed: 78ab5cb43e4c464701bc0bb4132a22dbff047638
(this folder is the same on main at c75a3d3). Written by another account; the author's model is not
recorded in this folder. No receipt: the status stays `partial`.

Who did what. A helper session of the same model re-ran the repository's checks, wrote the separate
checker in `docs/review-d/` and drafted findings. The lead reviewer re-derived every lemma below by
hand, ran short programs of their own (not in the repository), fed the verify script near misses of
their own, opened the sources marked "read by the reviewer", and decided the verdict. Runs are marked
"helper" or "reviewer".

**Verdict: HOLDS WITH CORRECTIONS.** The lemmas, the search's completeness argument and every class
in the claim hold. The corrections are to novelty: most of what was called new was already claimed
in public repositories.

Re-derived (reviewer), with f(p, e) = sigma(p^e)/(p^e + 1) and L(p) = p/(p-1).
- L(p) - f(p, e) = (p+1)/((p-1)(p^e+1)), so f(p, .) increases strictly to L(p); f(p, 1) = 1;
  1/(p+1) < f(p, e) - 1 < 1/(p-1) for e >= 2.
- Primitive terms are exactly the powerful terms (a prime with exponent 1 can be removed; a proper
  divisor of a powerful term has a strictly smaller product).
- 2-adic lemma: for odd q, v_2(sigma(q^e)) - v_2(q^e + 1) is -1 for even e and v_2(e+1) - 1 for odd
  e (lifting the exponent), and f(2, a) is odd over odd; the sum over odd primes is 1, so some odd
  prime has exponent 3 mod 4. Correct, for every term.
- Size of the odd primes: the odd factors multiply to 1 + 3/M, M = 2^(a+1) - 1, so 3q + 4 > 2^(a+1)
  for every odd prime q. For a >= 17: q > 87380, and n >= 2^17 (87383 * 87403 * 87407)^2 >
  5.8*10^34 (primes and product recomputed by the reviewer).
- Completeness of the search (B1 to B6 in "Pruning argument"): every candidate lies in exactly one
  branch, every discarded branch is empty by a strict inequality in the right direction, every
  acceptance is an exact equality. Read against `search.py`; no reversed or non-strict test found.
- Two primes, every v_2 (helper's derivation, re-checked by the reviewer): from
  q^e (M + 3 - 3q) = qM + 3q - 3 one gets D q (q^(e-1) - 1) = 3(q-1)(q+1) with D = M + 3 - 3q, so
  q = 3 and D(3^(e-1) - 1) = 8: only e = 3, M = 7, n = 108. So the limit "v_2 <= 60" for two primes
  is not needed.

Runs.
- Helper: `verify.py` exit 0; controls 3 good accepted, 8 bad rejected; pytest 15 passed, 2 skipped
  (the two tests that build the C port need a Linux GMP path and never run on macOS).
- Helper, separate code (`docs/review-d/a063880_primitive_omega_check.py` and `.c`, its own branch
  and bound with a different split rule): every class of the claim re-run with no solution other
  than 108: k = 2 (v_2 <= 60), k = 3 (v_2 <= 22), k = 4 (odd, v_2 <= 16; v_2 = 16: 843,122,739
  nodes, largest prime tested 243816614109454849), k = 5 (odd, v_2 <= 7). The repository's port
  `search_fast.c`, built by hand, gives the recorded counters for v_2 = 12..16 and k = 5, v_2 = 7.
- Reviewer, own program: all 1128 terms n <= 400000 by plain divisor sums: the only primitive term
  and the only powerful term is 108, and every term has an odd prime with exponent 3 mod 4. Every
  powerful n <= 10^13 (any number of primes): sigma = 2 usigma only at 108.

Near misses (reviewer): 108 written as 2^2 3^4; a second, false solution 2^2 5^2; the non-powerful
term 540 as a three-prime solution: exit 1 each. A true extra class (three primes, v_2 <= 5, no
solution): exit 0. Helper's findings, which stand: `verify.py` never reads `other_runs` (all k = 5
statements, k = 3 for v_2 = 19..22, k = 2 for v_2 = 41..60), and a `large_runs` entry is checked for
shape only, so an invented run for v_2 = 16 is accepted.

Prior art (fetched by the reviewer on 2026-12-23).
- Math-Eray/001, `docs/A063880-k3-small-a-and-233.md`, committed 2026-12-01: "Theorem 1 (No k = 3
  Even Core with a <= 15)" for n = 2^a q_1^e_1 q_2^e_2 q_3^e_3 with 3 not dividing n, all exponents,
  by an exact C and GMP search; "Corollary 1: every k = 3 even core satisfies a >= 16". That
  repository counts the odd primes, so this is four distinct primes. For a >= 3 the size bound above
  excludes 3 | n, so Theorem 1 covers this record's class for v_2 = 7..15 completely. The literature
  record of 2026-12-21 missed it.
- Same repository, `docs/A063880.md`: "every core with at most three primes equals 108", "fully
  formalized in Lean" (not built here); "No core consists of exactly four odd primes"; no odd member
  with at most 5 primes.
- chy4pro/automath, `notes/proofs/a63880_v2.md` and `a63880_v3.md`, committed 2026-09-25, not cited
  in this record: Theorem A (two primes, every exponent of 2), a search for at most three primes and
  v_2 <= 21, Lemma Z4 (the bound 3p + 4 > 2^(a+1), same proof), Theorem F and Corollary F1 (6 | n
  and at most 5 primes forces 108).
- All of these are unrefereed repositories; none of their code was run here. Not searched:
  MathSciNet, zbMATH, Google Scholar.
- What was not found elsewhere: four primes with v_2 = 16, and five primes with 3 not dividing n and
  2 <= v_2 <= 7.

Claim changed: the novelty sentence, as above; the claim now says which runs `verify.py` does not
read. Smaller findings: `search_fast.c` line 547 can wrap silently if a last-prime window ends within
2 of 2^64 (the helper's instrumented copy shows the largest value reached at v_2 = 16 is 71% of
2^64, so it did not happen; the port should not be used for v_2 = 17 as written); the docstring of
`verify.py` names older re-run ranges; this file says 2 good and 6 bad controls where there are 3
and 8; the documented link flag `-l:libgmp.so.10` works on Linux only (`-lgmp` elsewhere).

Least sure: the classes k = 4, v_2 = 15, 16 and k = 5, v_2 = 7 rest on two C programs (the port and
the helper's), both by Claude models, run once each here.

What could become `proved`: nothing for the conjecture. "No powerful 4-prime term with v_2 <= 16"
could be its own problem; missing: a frozen statement, a check in the repository that covers the
range (verify.py stops at v_2 = 9, the port is not built in CI), a corrected literature record and a
receipt. The two-prime case for every v_2 is provable by hand (above) and is not new. Needs a review
by a different model: both programs in `docs/review-d/`, the two-prime derivation, the reworded claim.

## Dead ends

- Giving 2 a cell [E, infinity) (the closure L(2) = 2): the search cannot finish, so the even
  case is done one exponent a at a time. Run time grows by a factor of about 3 to 5 per step in
  a (4.8, 15.3, 49.5, 229.7 and 885.6 million nodes at a = 12..16). Round 6 stopped at a = 14
  with search.py; round 8 reached a = 16 with the C port (394 s and 1205 s). a = 17 (estimated
  over an hour on one core) was not run.
- Round 8, theory: no bound on a for k = 4 (see "Theory": T1-T3 hold but leave about M^2
  pairs (q1, q2) per a open). The 3-adic valuations (v_3(f(q, e)) = v_3(e+1) for q = 1 mod 3;
  0 or v_3(e+1) - v_3(e) for q = 2 mod 3) were also worked out by hand; they allow zero
  contributions for every residue of q, so they give no restriction like T2's (not checked
  by verify.py, not used).
- Round 8: k = 5, v_2 = 8 with the C port did not finish within 900 s (stopped; no record).
- Odd k = 6 did not finish within 7 minutes (stopped; no record kept).
- An earlier version with fractions.Fraction was about 5 times slower; the recorded runs use
  integer pairs (same tree, same node counts at a = 9, 10).
