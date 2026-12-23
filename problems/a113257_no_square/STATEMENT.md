# No square in OEIS A113257 beyond a(1) = 1, finite range

- **Field:** math (elementary number theory, computation)
- **Source:** OEIS A113257 comment "What is the first square value after 1?"; formalized in
  google-deepmind/formal-conjectures (clone at commit `fcc65ae9`), file
  `FormalConjectures/OEIS/113257.lean`, declaration `OeisA113257.conjecture2`,
  `@[category research open, question value, AMS 11]`.
- **Added:** 2026-12-13

## Statement

For n >= 1 let a(n) = sum_{i=1}^{n} (i^2)^((n-i+1)^2) (a(0) = 0, empty sum). The Lean statement is

```lean
def a (n : ℕ) : ℕ := ∑ i ∈ Finset.Icc 1 n, (i ^ 2) ^ ((n - i + 1) ^ 2)
theorem conjecture2 : conjecture2.answer = a (sInf {n : ℕ | 1 < n ∧ IsSquare (a n)})
```

The question is the least n > 1 with a(n) a perfect square (a(1) = 1 is the trivial one). This
problem's target is the finite statement **"a(n) is not a perfect square for 2 <= n <= N"**, which
gives sInf > N if a square exists. It does not settle `conjecture2`.

Matching check: the Lean `a` is the OEIS formula term for term (natural subtraction is harmless,
i <= n). Note: if no square exists, `sInf ∅ = 0` and the formal answer is a(0) = 0, so a full
negative answer would make the formal statement degenerate; this is recorded, not fixed here.

Certificate: a(n) is not a square if, for some m, a(n) mod m is not a square mod m. We use m = 4
(residue 2 or 3) or an odd prime q with a(n)^((q-1)/2) ≡ -1 (mod q) (Euler's criterion).
Second certificate (periodic sieve, session `covering-sieve`): for a prime power m, a(n) mod m is
periodic in n (n >= 1 or 2) with an explicit period T_m (lemma in verify.py); a list of prime powers
whose non-square classes cover every n in a range certifies that range.

## Literature check

- **Searches:**
  - 2026-12-13, WebSearch `A113257 "ascending descending base exponent transform" squares prime` -> OEIS A113257 and sibling entries; no result on squares.
  - 2026-12-13, WebSearch `"A113257" square OR "perfect square" "sum" "(k^2)^((n-k+1)^2)"` -> OEIS pages and an unrelated arXiv paper (1809.09167, sums of squares of APs); nothing on this sequence.
  - 2026-12-13, `gh search code "A113257"` -> joeis, loda, OEIS-Spider, formal-conjectures, BoltonBailey/formal-conjectures-ai-review (faithfulness audit, "Faithful"), Aperturesurvivor/SolveEveryProblem (import, unvetted), Kuberwastaken/c5-k4 audit (below).
  - 2026-12-13, grep of the formal-conjectures clone for `113257` -> only the file above.
  - 2026-12-13 (before the sieve claim), WebSearch `A113257 OEIS square terms congruence sieve "a(n)" not a square` -> unrelated OEIS entries only; nothing new on this sequence.
- **Sources (opened 2026-12-13):**
  - OEIS A113257 (via WebFetch): data a(1..9), b-file n = 1..30 (G. C. Greubel), only comment is the prime/square question; no search bound stated.
  - formal-conjectures `FormalConjectures/OEIS/113257.lean` (clone `fcc65ae9`, read locally).
  - Kuberwastaken/c5-k4, `results/expansion/oeis2_20260826/a113257.md` and `a113257_q2_squares.py` (raw GitHub, unreviewed): reports no square for 3 <= n <= 2500 via quadratic non-residues mod primes 3..41, with n = 1914 needing q = 113; and no prime for 3 <= n <= 95.
  - Aperturesurvivor/SolveEveryProblem `problems/fc/oeis/fc-oeis-113257-conjecture2/problem.md`: import only, no result.
- **What is known:** a(n) for n <= 30 (OEIS). An unreviewed audit (c5-k4) claims no square for 3 <= n <= 2500. Nothing published.
- **Verdict:** open. No earlier source for a checked range beyond n = 2500 was found (searches of 2026-12-13); the 2500 bound
  is unreviewed, so it is re-checked here, not assumed.

## Target screen

- **Why this target:** an obscure `research open` value question where a non-square has a tiny exact certificate (one modulus), so a large finite range is cheap and fully checkable.
- **Best known and the gap:** unreviewed c5-k4 audit, no square for n <= 2500. Gap: n > 2500.
- **What would count:** full: an n > 1 with a(n) a square (would need an exact isqrt). Partial: "a(n) not a square for 2 <= n <= N" with N > 2500 and a certificate for every n.
- **First attack:** a(n) mod m costs n small modular powers; try m = 4, then odd primes in order. Python verify does ~2*10^6 terms/s, so N = 20000 (2*10^8 terms) fits in a few minutes.

## Plan

search.py drives a C helper (`a113257_cert.c`) that computes a(n) mod m with exponents reduced
mod q-1 (Fermat) and picks the first certifying modulus; it writes result.json
({"n", "m", "r"} per n, r = a(n) mod m). verify.py recomputes r = sum pow(i*i, (n-i+1)**2, m)
directly in Python with full exponents, checks m is 4 or an odd prime (trial division), checks r
is a non-square mod m (residue set for 4, Euler's criterion for q), and that the n cover 2..N
exactly. No Lean work.
Sieve (second session): search.py `sieve` mode runs `a113257_sieve.c` and adds {"range", "moduli"} to
result.json; verify.py rebuilds each modulus's table from the definition via the period lemma
(cross-checked against the plain sum for small n) and checks the range with exact big-integer bitsets.
