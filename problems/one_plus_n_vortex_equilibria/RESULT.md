# Result: The (1+N)-vortex problem with identical weak vortices has exactly three relative equilibria

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Two results of different strength.

1. **Exact check, in CI, N = 3 to 100.** The limit potential V of Barry, Hall and Wayne (arXiv:1012.1002) has exactly three critical points up to rotation and relabelling, each
   nondegenerate. The Hessian indices are 2 (regular N-gon), 0 (class A) and 1 (class B). The source proves N = 3 and reports numerical searches for N <= 100.
2. **Written proof, every N >= 3, no review by a person or another model** (PROOF.md). The same for every N, and for V_kappa with every kappa > (N-1)/N (Theorem 1'). Two critical points for the log gas on the circle in a cosine field (Proposition 3). Exactly
   three relative equilibria of the true (N+1)-vortex problem for small eps != 0 whose weak vortices have mutual distances >= m in the scaling with angular velocity 1 or -1,
   counted up to rotation, translation, scaling and relabelling (Corollary 2).

What each part rests on:

| Step | Checked by | In CI |
| --- | --- | --- |
| Critical points are eigenpolynomials with N zeros on the circle (Lemmas 1, 2, equation (3.3)) | by hand, PROOF.md; the identity behind Lemma 1 expanded by verify.py for N = 3, 4, 5 | partly |
| The count, nondegeneracy and indices for 3 <= N <= 100, given these lemmas | verify.py, integers and integer intervals | yes |
| One zero-count class per sector for every N (Lemma 3, Sturm-Liouville) | by hand | no |
| One solution of c(a) = a^2/kappa per sector for every N (Lemma 5) | by hand; tests check it in floating point for N <= 12 and three kappa | tests only |
| Indices for every N (Lemmas 6, 7, section 8) | by hand; the same tests check the identities used | tests only |
| Corollary 2 | by hand, plus Theorem 2 of the source for stability; tests find the three classes at eps = +-0.001, N = 3, 4, 5 | tests only |

Not shown: anything for unequal weak circulations, for kappa <= (N-1)/N, or a count of all relative equilibria at small eps > 0. Further equilibria with merging weak
vortices exist for eps > 0 (PROOF.md, section 9). That V has no local maximum for N >= 4 is a result of X. Wang (GitHub vexpaer/justsomepaper, December 2026) and is not claimed.

Values of |S| = a (rounded; result.json has them to 2^-40):

| N | class A (index 0) | class B (index 1) |
| --- | --- | --- |
| 3 | 2.41421 = 1 + sqrt 2 | 0.41421 = sqrt 2 - 1 |
| 4 | 3.06992 | 1 |
| 5 | 3.70846 | 1.58633 |
| 6 | 4.33467 | 2.16831 |
| 10 | 6.76162 | 4.45791 |
| 30 | 18.18712 | 15.49623 |
| 100 | 56.06310 | 52.76037 |

**Comparison with the numbers printed by Barry, Hall and Wayne.** verify.py checks: N = 3, the pair at 3 pi/4 from the third point (B), and gaps of pi/4 (A); N = 4, B with points at 1, -1 and at pi/3 from the axis, Hessian eigenvalues 4, 1, -3/2, 0; the square with
2, -1/2, -1/2, 0; A with eigenvalues within 0.05 of 12.4, 8.4 and 3.7. All agree. One phrase in the source does not fit fully: it says that for N = 4 the vortices of A "are separated by an angle slightly less than pi/5" (36 degrees). The computed gaps are 33.67 degrees
(middle) and 37.87 degrees (outer two), so this holds for the middle gap only. The printed eigenvalues belong to the configuration found here.

**An observation about lower eigenvalues.** For 3 <= N <= 77, a^2 meets one eigenvalue only in each sector as a runs over (0, infinity). For 78 <= N <= 100 two further zeros of det(a^2 - T(a)) appear in the sector of A, from lower eigenvalues, both below a_1. Their
polynomials have a real zero off the unit circle, so they are not critical points; result.json lists them under `not_on_circle`, and verify.py shows this for each. The sentence "det(a^2 - T(a)) has exactly one positive zero in each sector", true in the range N <= 30 where the first
notes tested it, is therefore not true for every N. The proof does not use it: Lemma 5 is about the largest eigenvalue.

## How it was checked

Python 3.13.18, sympy 1.14.0, mpmath 1.3.0, numpy 2.5.5, one core, 2026-12-24.

- `uv run python problems/one_plus_n_vortex_equilibria/verify.py` (48 s): exit 0 on result.json. For each N it builds the matrix of the differential operator from its action on powers of z, folds it, computes the integer polynomial F_s(a) = det(a^2 - T_s(a)), isolates all its positive zeros by
  Descartes' rule on subintervals, and decides for each whether the eigenpolynomial has N distinct zeros on the circle. It then checks, with integer intervals rounded outward (340 binary digits), the original equations, |S| = a, and the signs of the pivots of the Hessian without its last row and column.
- Controls in controls/verify: good (2: N = 3 to 4, N = 3 to 9), bad (22: wrong a, cosine, index or sector, a missing, repeated or extra case, class or level, a range that starts at 4, B replaced by a copy of A, a float, `true` for 1, a truncated file, a wrong scale).
- `uv run python problems/one_plus_n_vortex_equilibria/search.py` (7 min 23 s): writes result.json (mpmath, 90 digits). Not a proof.
- `uv run python problems/one_plus_n_vortex_equilibria/search.py --random` (2 min 44 s with other jobs running): evidence only. Newton's method on grad V from 1500 random starts for each N = 3..10, without the eigenvalue problem. It met exactly the three values of |S| in the table, with 2, 1 and 0 negative eigenvalues.
- `uv run python problems/one_plus_n_vortex_equilibria/check_lemmas.py` (21 s, one core, run in CI by test_problem.py): exit 0, 151 statements and displayed formulas of PROOF.md, sections 1 to 10, each compared in floating
  point with values computed from the definitions for small N. 114 of them are run again with one coefficient changed, and each of these must fail. Evidence, not a proof; PROOF.md, section 12, lists what it does not reach.
- `uv run pytest problems/one_plus_n_vortex_equilibria`: controls; the product of the two sector polynomials against the determinant of the unfolded matrix for N = 3..14 (sympy), with Sturm counts; the loss of a further level at N = 78 is refused; floating-point tests of (3.3), Lemma 3, Lemma 5 with (5.1), Lemma 7 and
  the two identities of section 8 for N = 3..12 and kappa - (N-1)/N = 0.001, 0.05, 2; Newton's method on the true vortex equations for eps = +-0.001.

## Review

No review by a person or another model yet. A second agent of the same model read PROOF.md and verify.py on 2026-12-24 with its own check code (complex
zeros of the full determinant for N = 3 to 100 in ball arithmetic; the full problem for N = 3 to 6 at small eps): no wrong step; its wording repairs are in.
What a reviewer should look at first: Lemma 5 (the chain, all four parity and sector cases), section 8 (the odd part, which uses (5.1)), and the reduction in section 9. The three textbook theorems cited were quoted from memory.

## Dead ends

- Sturm sequences for the count of positive zeros of F_s: correct but too slow for odd N near 100 (over 2 s for each sector). Replaced by Descartes' rule on subintervals.
- Descartes' rule on the whole half-line is not enough: for example 99 sign changes at N = 101, s = -1, and 3 at N = 12, 20, 24, 50, 100, s = +1.
- "a^2 meets only the largest eigenvalue" cannot replace Lemma 3: it fails from N = 78 on (above).
- kappa below (N-1)/N: notes from the scouting report, in floating point only, a window with more classes for N >= 5. Not reproduced here and not used.
