# Result: Exponential decay of correlations for uniform 4-colourings of the square lattice on tori

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

A written proof (PROOF.md, read once by a second agent of the same model, by no person and no other model) with an exact finite input that `verify.py` recomputes.

- **A. Uniform gap.** For every W >= 2 the largest eigenvalue of T_W is simple and every other eigenvalue
  has modulus at most 0.96 of it (0.94 for even W).
- **B. Decay on all tori**, any parity and any aspect ratio, with the explicit bound
  2 exp(max(20, r/50)) |A| |B| exp(-d/100).
- **C. One limit measure** mu along all tori, with decay 0.94^d between half planes.
- **D. Uniqueness in the translation-invariant class:** mu is the only Gibbs measure invariant under a
  finite-index group of translations, and the only translation-invariant measure of maximal entropy.

This answers a part of the case q = 4 of Sokal's Problem 3.2. Uniqueness among all Gibbs measures is
not shown and stays open; neither is decay in boxes with arbitrary boundary colours. The doubling
criterion is known (Grover, arXiv:2611.07400; Lu, arXiv:2611.11049), and Theorem D follows a scheme
of Tasaki (arXiv:2610.34330). Nothing is claimed about novelty.

## What a script checks, and what rests on the text

| Part | Checked by |
| --- | --- |
| Z(W,8), Z(W,16) for W = 2..8, N_5, N_7 | `verify.py` (exact integers); `crosscheck.c` (second method) |
| recursion bounds q_N, p_N for N = 8..128, all inequalities behind Theorem A | `verify.py` (exact fractions) |
| Lemmas 1 to 7: from these numbers to every W | PROOF.md only |
| Theorems B, C, D | PROOF.md only |
| small instances of three steps (sharpness of Lemma 2, lists on even cycles, reflected strips) | `test_problem.py` |

## How it was checked

Python 3.13.18, gcc 13.3.0, one core of an Intel Xeon at 2.6 GHz.

- `uv run python problems/four_colour_torus_decay/verify.py`: 2 to 4 s. Counts by one trace for each
  symmetry class of starting words, in plain integers (no primes, no rounding). The strips C_16 x P_h
  are read along C_16 as tr M_h^16 (at most 2916 states). It then checks the recorded recursion
  bounds, which are rounded up to 12 decimals, and the gap constants for every range of widths.
- `gcc -O3 -march=native -o crosscheck problems/four_colour_torus_decay/crosscheck.c && ./crosscheck`:
  78 s, 1.3 GB. Output in `crosscheck_output.txt`. It counts modulo three primes near 2^62 and uses no
  symmetry: Z(W,n) from all starting rows, site by site, and N_3, N_5, N_7 along the other direction, with rows
  of length 16 (57,395,628 path words, 43,046,724 of them closed), as |T_16^k 1|^2. The three residues
  determine each count (bound in `search.py`).
- `uv run python problems/four_colour_torus_decay/search.py`: joins the residues and writes
  `result.json`. All integers agree with `verify.py`, and with two earlier programs of the scouting pass (numpy, not in the
  repository). The colourings of C_8 x P_h agree when read along the two directions, for h = 2,...,5 (test).
- For Z(8,16) the two programs use the same direction (rows of length 8): rows of length 16 would need the trace
  of a matrix of size 43 million. They differ in method (symmetry classes with exact integers, against all rows modulo primes).
- `uv run pytest problems/four_colour_torus_decay`: 24 tests, about 45 s.
- Controls: two good (the record; weaker constants with coarser rounding) and fourteen bad: each main
  count off by one, one digit of Z(8,16) changed, a changed small-width count, the two gap constants exchanged,
  each gap constant too small, p and q exchanged, q_16 rounded down by one unit, a shortened chain, a
  missing width, a float, an empty record.

## Changes against the notes this came from

The scouting notes had a sketch of the proof. These points were changed or made precise here.

- The gluing step in Theorem D no longer needs the published strong irreducibility theorem. A ring of thickness one is an even
  cycle on which every site keeps two colours, and even cycles are 2-choosable (PROOF.md, 5.2). The hypotheses of the published theorem
  (arXiv:1903.11685, Theorem 4.4(2)) were checked at the source; it is cited only for context.
- The part on maximal entropy is proved directly from the counting bound. The theorem of Lanford and Ruelle (see Burton and Steif)
  and the variational existence argument are not used. Neither source could be opened.
- The first uniqueness step needs no ergodic theorem: translation invariance and convergence in probability suffice.
- The cells in the reflection step share boundary lines. The notes assign each window to one cell but do not say how; for
  windows of size 1 this matters. Here the windows are counted in half-open cells (5.3), which keeps the reflected sums
  equal in law.
- The constants in Theorems B and C are explicit (rate 1/100 and 1/200). The notes had only existence.
- For 9 <= W <= 31 the notes use fractional powers for each odd width; here one bound each for [8,16] and [16,32] suffices, in rational arithmetic.
- The notes' tail constant "p_{2N} <= .51 q_N^2" from N = 128 on is right (0.501), and their even-width constant .71 is replaced by .72 after rounding.
- Tasaki's paper, which has the closest argument to Theorem D, was not in the notes. It is now credited.

## Review

None yet. A reader should look first at PROOF.md 5.3 (cells that share lines, and the two changes of reading
direction), 5.4 (uniformity in the boundary condition), Lemma 8, and Case 2 of Theorem B.

## Dead ends

- The recursion fails to start at N = 4 and N = 6: the defects are 0.634 and 0.365, above the fixed point 0.206
  (scouting pass, floating point).
- Lu's two-number recursion does not converge from the seed at N = 8 (scouting pass, floating point). The one-number form, which
  uses Z(n,m) = Z(m,n), does.
- For odd widths between 16 and 32 the general bound (Lemma 6) at N = 16 gives only a ratio near 0.978; the exact numbers at N = 8 are used instead.
- A gap alone does not give decay on tori, because the number of eigenvalues grows exponentially with the width. The purity gives the needed trace bound (Lemma 8).
- Uniqueness among all Gibbs measures: the argument never sees a boundary on all four sides. On a cylinder the dependence on the top and bottom rows is
  forgotten only at heights of the order of the circumference. Not attempted further.
- Positive temperature: not attempted here. The scouting pass suggests that seeds N = 6 or 8 work for all equal-pair weights in [0, 0.262] (floating point).
