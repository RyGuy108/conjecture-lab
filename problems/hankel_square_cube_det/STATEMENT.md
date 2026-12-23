# Nonzero determinants of square-sum and cube-sum 0/1 Hankel matrices (A228624), finite check

- **Field:** math (combinatorial matrix theory, computation)
- **Source:** OEIS A228624 (Zhi-Wei Sun, Aug 28 2013), comments; formalized in
  google-deepmind/formal-conjectures `FormalConjectures/OEIS/228624.lean` as
  `OeisA228624.conjecture_1` (squares, n > 21) and `conjecture_2` (cubes, n > 176), both
  `@[category research open, AMS 11]`.
- **Added:** 2026-12-13

## Statement

For n >= 1 let S_n and C_n be the n x n 0/1 matrices with rows and columns indexed by
i, j in {1, ..., n} (one-based, as in OEIS offset 1 and in formal-conjectures, where the
entry uses `i.val + j.val + 2`) and

- S_n(i,j) = 1 if i + j is a perfect square, else 0;  a(n) = det S_n (OEIS A228624);
- C_n(i,j) = 1 if i + j is a perfect cube, else 0;    b(n) = det C_n.

Both are Hankel matrices: S_n(i,j) = s_{i+j-2} with s_k = [k+2 is a square] (k >= 0), and
likewise for cubes. Sun's conjectures: a(n) != 0 for all n > 21; b(n) != 0 for all n > 176.

**Target of this problem (finite):** for every n <= N (N stated in status.toml), decide
whether a(n) = 0 and whether b(n) = 0, exactly. A nonzero value is certified by
det != 0 (mod p) for some prime p; a zero value by an explicit nonzero integer vector x with
S_n x = 0 (resp. C_n x = 0), checked exactly. This does not settle either conjecture.

## Literature check

- **Searches:**
  - 2026-12-13, WebSearch `determinant matrix entry 1 if i+j is a square nonzero Sun conjecture A228624` -> OEIS A228624 and sibling entries (A228549, A228591, A228615), arXiv 2305.16064 (Legendre matrices, unrelated).
  - 2026-12-13, WebSearch (extended) `"i+j is a square" determinant 0-1 matrix nonsingular Hankel conjecture proof` -> two Zenodo preprints by Yi Yu (below); nothing else on this matrix.
  - 2026-12-13, `gh search code "A228624"` -> joeis, gfis/OEIS-prog (PARI, bfimax=400), formal-conjectures, lefttosolve2/open-math-agents (reductions and a proof file, below).
  - 2026-12-13, DataCite and oeis.org direct download: blocked by this session's network (not searched).
  - 2026-12-13, WebSearch `Jonckheere Ma "simple Hankel interpretation of the Berlekamp-Massey algorithm"` -> MaRDI record (below), used only for the BM/Hankel background.
- **Sources (opened 2026-12-13):**
  - OEIS A228624 (WebFetch): name, Sun's two conjectures (squares n > 21; cubes n > 176), Mathematica/PARI programs with i, j from 1, b-file n = 1..400 by Sun (zeros exactly at n = 1, 2, 4, 6, 7, 11, 14, 15, 21; a(400) ~ -1.39e34).
  - formal-conjectures `FormalConjectures/OEIS/228624.lean` (raw GitHub): definitions `a`, `b` with one-based sums; both conjectures open.
  - Yi Yu, "Bounded-ratio nonvanishing and linear rank for the square-sum Hankel matrices of OEIS A228624", Zenodo preprint, 2026-11-30, doi:10.5281/zenodo.24699977 (record page only): claims every [N, KN] has some m with a(m) != 0 and rank S_n >= cn; AI-generated, not peer reviewed; no computation; cubes not treated.
  - Yi Yu, "Sun's Square-Determinant Problem Has a Nonsingular Size in [N, C(N+1)] for Every N >= 1", Zenodo preprint, 2026-12-03, doi:10.5281/zenodo.24802181 (record page only): interval nonvanishing and rank bounds for quadratic-value sets; states the n > 21 conjecture remains open; AI-generated, unreviewed.
  - lefttosolve2/open-math-agents, `reductions/OeisA228624.conjecture_1.R1.lean` (raw GitHub, unreviewed): mod-4 reduction credited to @Pixelstorm44: eliminating indices 4k-1, 4k, 4k+1 (1 <= k <= floor((n-1)/4)) gives a block-triangular pivot with three copies of S_m, m = floor((n-1)/4), so a(n) != 0 follows from a(m) != 0 and nonsingularity of a Schur complement of order n - 3m (hypothesis H2, open); H1 is the range 21 < n < 89 (a proof file `proofs/...conjecture_1.R1.H1.lean` exists; not opened, rate-limited).
  - lefttosolve2/open-math-agents, `reductions/OeisA228624.conjecture_2.R1.lean` (raw GitHub, unreviewed): reduction of the cube conjecture to an F_2 hypothesis (an odd leading minor within 2 log2 n) and a 2-adic Schur-complement hypothesis; its comment claims exact computations "tested H1 through 2000000" and audited all pairs "through order 350000", no failure. Only a comment; no checkable data opened.
  - MaRDI record of C. Ma, E. Jonckheere, "A simple Hankel interpretation of the Berlekamp-Massey algorithm", Linear Algebra Appl. (1989), doi:10.1016/0024-3795(89)90032-3 (abstract only).
- **What is known:** exact a(n) for n <= 400 (OEIS b-file): zero only at the nine listed n <= 21. For cubes no checked range is published; an unreviewed comment (open-math-agents) implies b(n) != 0 for 176 < n <= 350000 if its audit is correct. Unreviewed AI preprints claim nonvanishing infinitely often (bounded-ratio intervals) for squares. Both conjectures are open.
- **Verdict:** open. A certified finite range beyond n = 400 for squares would extend the published b-file; for cubes it would be the first published, checkable range (it reproduces, at smaller scale, an unreviewed claim). The exact zero sets are a reproduction (squares) / new record (cubes).

### Recheck by account D, 2026-12-23

Sources opened: OEIS A228624 and its b-file (helper, 2026-12-22); lefttosolve2/open-math-agents,
`reductions/OeisA228624.conjecture_2.R1.lean`, commits of 2026-11-28 (reviewer; the comment "Exact
computations tested H1 through 2000000 and audited all 5788408 eligible pairs through order 350000.
No pair failed."; the reproduction branch it names does not exist); Yi Yu, Zenodo
doi:10.5281/zenodo.24699977, 24706845 and 24802181 (helper, metadata and two TeX sources; no computed
range). Not opened: Massey 1969; Ma-Jonckheere 1989. Not searched: MathSciNet, zbMATH, Google Scholar.

What is known now: squares, nothing public beyond n = 400; cubes, a larger range (350,000) asserted
in a public comment with no data. Verdict: open; this record's cube range is the first found with a
public check that can be re-run, not the first asserted.

## Target screen

- **Why this target:** a named open conjecture (Sun) with a cheap exact certificate per n (one prime); finite case only.
- **Best known and the gap:** squares: exact values n <= 400 (b-file). Cubes: no published checked range; unreviewed claim to 350000.
- **What would count:** full: a proof for all n (not attempted as a target). Partial: certified nonvanishing for all 21 < n <= N (squares) and 176 < n <= N (cubes), N >= 3000, with the exact zero sets below; a structural explanation (proved lemma) would be a bonus.
- **First attack:** leading principal minors of a Hankel matrix over F_p are read off the linear-complexity profile (Berlekamp-Massey), O(N^2) total; cross-check with a generic O(N^3) bordered-inverse method that uses no Hankel theory.

## Plan

search.py drives a C helper (bordered inverse with Schur look-ahead mod p, and BM mod p) and
writes result.json: the primes, N, the zero sets with integer kernel vectors. verify.py
(independent code, pure Python ints) recomputes the BM profile mod each prime for the full
range, applies the lemma "H_n nonsingular iff L(s_0..s_{2n-2}) = n" (proof in RESULT.md),
re-derives the zero sets on a small range by direct elimination over Q, and checks the kernel
vectors exactly.
