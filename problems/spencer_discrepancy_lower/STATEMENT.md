# Spencer discrepancy constant (Tao C_10c): lower bound from small matrices

- **Field:** math (combinatorics / discrepancy theory)
- **Source:** constant C_10c of T. Tao et al., "Optimization constants in mathematics"
  (https://teorth.github.io/optimizationproblems/constants/10c.html, read 2026-12-13);
  Spencer, "Six standard deviations suffice", Trans. AMS 289 (1985); open problem 11 of
  Bandeira's Randomstrasse101 post (19 Dec 2024) for sign matrices.
- **Added:** 2026-12-13

## Statement

For an integer n >= 1 and a real matrix A in [-1,1]^{n x n}, let

    disc(A) = min over x in {-1,+1}^n of max over i in {1..n} of |(A x)_i|.

C_10c is the least K with disc(A) <= K sqrt(n) for every n and every A in [-1,1]^{n x n};
equivalently C_10c = sup over n and A of disc(A) / sqrt(n).

**Target of this problem (one bound only):** a lower bound C_10c >= disc(A)/sqrt(n) from one
explicit n x n matrix A with rational entries in [-1,1], with disc(A) computed exactly by
enumerating all 2^n sign vectors (x and -x give the same value, so 2^(n-1) suffice).
A certificate *beats* the bound d0/sqrt(n0) when disc(A)^2 * n0 > d0^2 * n, an exact
comparison of rationals; the current record is d0/sqrt(n0) = 5/sqrt(8).

Non-square inputs: a d x m matrix with d, m <= n padded by zero rows/columns is an n x n matrix
with the same discrepancy; verify.py only accepts square matrices, so padding is explicit.

## Literature check

- **Searches (2026-12-13):**
  - Tao's table (https://teorth.github.io/optimizationproblems, read 2026-12-13): C_10c bounds
    1.767766 <= C_10c <= 3.999112 (2.899* unverified, Iqbal, 8 Dec 2026). "Recent progress"
    entries for 8-12 Dec 2026 touch only the upper bound of 10c; no lower-bound change.
  - Constant page 10c (read 2026-12-13, stored copy): lower-bound records listed below; section
    "No improvement is possible for n <= 12" (counting for n <= 9 and n = 12, Xiao's f(10) = 5,
    f(11) <= 5 sqrt(11/8)); Leo2026 (4 Dec 2026): every 13 x 13 matrix with entries in {-1,0,1}
    has disc <= 6, so ternary matrices need n >= 14 to improve; "whether real entries at n = 13
    can improve the lower bound remains open". It mentions K(15,4) <= 32 giving 7/4 < 5/sqrt 8.
    It describes no attempt at n = 14, 15, 16.
  - WebSearch "Spencer six standard deviations constant lower bound small sign matrix
    discrepancy 5/sqrt(8)": found Reis–Song arXiv:2609.34471, the Épi paper arXiv:2610.24944,
    the 10c page, Spencer 1985; nothing above 5/sqrt(8).
  - WebSearch "\"discrepancy\" n×n matrix entries [-1,1] lower bound constant \"sqrt(n)\"
    exhaustive small n 2026 arXiv": only average-case and zero-sum-square papers, the Épi paper
    and Randomstrasse101 open problems; nothing above 5/sqrt(8).
  - Kéri's covering-code tables (http://old.sztaki.hu/~keri/codes/2_tables.pdf, read
    2026-12-13): bounds on K(n,R) used in the target screen below.
  - Not searched: OEIS (no integer sequence is involved beyond f(n), which has no entry we
    know of), DataCite and MathSciNet (not reachable from this machine).
- **Sources opened (2026-12-13):**
  - Tao et al., Optimization constants, page 10c (URL above).
  - V. Reis, Z. Song, "Three standard deviations suffice while one does not", arXiv:2609.34471:
    disc <= sqrt(3 n arsinh(10)) + 4 for all n; Hadamard matrices give 1; mentions an 8 x 8
    matrix with discrepancy 5 (D_8 >= 5/sqrt 8); limsup for sign matrices > 1.0000002.
  - Y. Huang et al., "Épi: towards a persistent, self-improving agent for autonomous research",
    arXiv:2610.24944, Sec. 5.5 / App. A.3: the 8 x 8 matrix over {-1,0,1} with disc 5 (record
    5/sqrt 8, improving 7/sqrt 17); comparisons as of 16 Sep 2026. This is [H2026] on page 10c.
  - A. S. Bandeira, "How many deviations?", Randomstrasse101 blog, 19 Dec 2024: sup over sign
    matrices posed as open problem; 2 x 2 example gives sqrt 2.
  - G. Kéri, tables of bounds on binary covering codes K(n,R) (URL above).
  - Repeated from page 10c, not opened: G2026 (6 x 6, 4/sqrt 6), X2026 (9 x 9, 5/3), L2026
    (17 x 17, 7/sqrt 17), Xiao2026 (f(10) = 5), Leo2026 (ternary 13 x 13), Spencer 1985,
    Pesenti–Vladu arXiv:2211.05509, Belshaw 2013.
- **What is known:** 5/sqrt 8 ~ 1.767767 <= C_10c (Épi / H2026, about Sep–Oct 2026, optimal
  at n = 8 by counting); earlier 7/sqrt 17, 5/3, 4/sqrt 6, sqrt 2, 1. Upper: 3.999112 (Reis–Song,
  all n), 2.899* (Iqbal, unverified). No improvement possible for n <= 12 (page 10c) nor for
  ternary n = 13 (Leo2026, unrefereed). Open: real entries at n = 13; any n >= 14.
- **Verdict:** open. This problem adds an exact reproduction of 5/sqrt 8 with an independent
  checker and a bounded search for a matrix beating it at 13 <= n <= 20; anything found that
  passes verify.py would be new (to be re-checked against page 10c first).

## Target screen

- **Why this target:** one bound of a listed constant whose lower bound is a finite matrix
  checkable by brute force over 2^n sign vectors in integer arithmetic; lower bound unchanged
  since about October 2026 while the page shows activity only on the upper bound this week.
- **Best known and the gap:** 5/sqrt 8 from an 8 x 8 ternary matrix built from the [7,4]
  Hamming code; beating it needs disc(A) > 5 sqrt(n/8): for ternary A, disc >= 7 at n = 14, 15,
  disc >= 8 at n = 18..20; for entries in (1/2)Z, disc >= 13/2 at n = 13. Pure covering-code
  constructions (all rows with one common support of size s, codewords up to sign, covering
  radius r, ratio (s-2r)/sqrt n) would need antipodal codes beyond Kéri's table (K(15,4) <= 30
  vs known 22..32; K(19,5) <= 50 vs 40..64; K(25,8) <= 50 vs 25..64), so mixed supports or
  fractional entries are the hope.
- **What would count:** a matrix with 8 disc(A)^2 > 25 n (new lower bound). Partial: exact
  reproduction of 5/sqrt 8; a recorded negative search with its (n, target, entry set) ranges.
- **First attack:** simulated annealing on integer matrices with entries in {-q..q} (q = 1 or
  2, i.e. entries in (1/q)Z), minimising the number of sign vectors x (mod ±) with all
  |(Ax)_i| below the target, evaluated exactly in C with incremental row updates.

## Plan

search.py drives a C annealer (disc_sa.c) and records any matrix it finds; verify.py
re-computes disc(A) from the recorded rationals by a Gray-code walk over x with Python ints
(after clearing denominators), checks entries in [-1,1], squareness, the claimed value, and
whether it beats a stated record, all exactly. No Lean statement (no --lean).
