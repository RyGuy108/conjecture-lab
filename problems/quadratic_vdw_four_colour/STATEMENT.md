# Four-colour quadratic polynomial van der Waerden numbers W(x^2 + jx; 4)

- **Field:** math (Ramsey theory, polynomial van der Waerden numbers)
- **Source:** I. Kumthekar, W. Gasarch, W. Regli, I. Whitehouse, "Exact Values and Bounds for
  Four Color Quadratic Polynomial van der Waerden Numbers", arXiv:2611.14913 (2026),
  Lemma 4.2 and Table 1.
- **Added:** 2026-12-13

## Statement

For a polynomial P with integer coefficients, P not zero and P(0) = 0, and r >= 1 colours,
W(P; r) is the least N such that every colouring of [N] = {1, ..., N} with r colours has two
distinct integers u < v of the same colour with v - u = |P(d)| for some integer d with
P(d) != 0. Equivalently, W(P; r) - 1 is the largest N for which the graph on [N] that joins
u and v when |u - v| is in D(P) = {|P(d)| : d in Z, P(d) != 0} has a proper r-colouring.
(This is Definition 1.3 of arXiv:2611.14913 with its graph reformulation; d ranges over all
integers, so for P = x^2 + jx the set D(P) contains m(j - m) for 0 < m < j as well as
k(k + j) for k >= 1.)

**Target:** the exact value of W(x^2 + jx; 4) for each j in {2, 3, 4, 5, 6, 8}, one value at
a time: a proper 4-colouring of [N - 1] (lower bound W > N - 1) and a checked proof that
[N] has none (upper bound W <= N). Secondary: exact W(ex^2 + fx; 4) for other small (e, f)
not in Table 1 of the source.

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "Canakci square difference van der Waerden W(x^2;4)=58 five colours": found
    arXiv:2611.14913, Gasarch's GKKZP notes (not opened), Wikipedia; nothing later on four
    colours.
  - WebSearch "polynomial van der Waerden numbers four colors x^2+2x exact value 2026":
    arXiv:2611.14913, MathWorld's entry, arXiv:2611.40205 (two-colour Rado numbers for
    polynomial difference equations, a different problem); no exact value for x^2 + 2x.
  - Not searched yet: OEIS (no sequence identified), DataCite, GitHub, trackers of
    machine-found results. Do these before the first session.
- **Sources opened (2026-12-13, read through a fetch tool's summary; re-read the PDF before
  any claim):**
  - Kumthekar, Gasarch, Regli, Whitehouse, arXiv:2611.14913 (dated Sept 2026 in the PDF,
    11 Nov 2026 per MathWorld). Table 1: exact W(P; 4) = 97 (x^2 + x), 49 (2x^2 + x),
    33 (3x^2 + x), 25 (2x^2 + 7x), 49 (x^2 + 7x), 29 (2x^2 + 9x), 57 (x^2 + 9x),
    41 (3x^2 + 7x), 17 (3x^2 + 11x). Lemma 4.2: W(x^2 + jx; 4) <= 97 for 1 <= j <= 8, by an
    exact DSatur-type search on [97]; no exact value or lower bound beyond the general
    (4/9)(|e| + |f|) + 1 is stated for j = 2, ..., 6, 8. Older upper bounds quoted:
    W(x^2 + 2x; 4) <= 66,287,711,296, W(x^2 + 3x; 4) <= 10,952,789. Cites W(x^2; 4) = 58
    (Canakci et al., SAT). Open question in the paper: the best constant C_4 with
    W(ex^2 + fx; 4) <= C_4(|e| + |f|) + 1, known 57 <= C_4 <= 64.
  - MathWorld, "Polynomial van der Waerden Number" (last modified 13 Nov 2026): lists only the
    nine values above for four colours.
  - Kumthekar, Gasarch, arXiv:2611.40205 (Aug 2026): two-colour Rado numbers of
    x - y = aP(z); not this problem.
- **What is known:** the nine exact values and the bounds above, all from arXiv:2611.14913.
- **Verdict:** open for j = 2, 3, 4, 5, 6, 8 as of 2026-12-13 (only W <= 97 is known). This
  problem would add exact values; a matching upper and lower bound would be new unless a later
  source turns up.

## Target screen

- **Why this target:** a named finite gap left by a 2026 paper, with tiny instances (at most
  97 vertices, 4 colours) and a plain pairwise check for the lower bound.
- **Best known and the gap:** W(x^2 + jx; 4) <= 97 for j = 2..8; j = 7 is exact (49) via the
  paper's Proposition 2.9; j = 2, 3, 4, 5, 6, 8 have no exact value.
- **What would count:** an exact value for any of the six j, with a verified colouring of
  [N - 1] and an independently checked proof for [N]. Partial: a lower bound alone (a
  colouring), or an upper bound below 97 alone. Secondary: exact values for further (e, f),
  and whether any (e, f) gives (W - 1)/(|e| + |f|) > 57 (that would raise the lower bound on
  C_4).
- **First attack:** SAT (CaDiCaL through python-sat) with vertex 1's colour fixed, then LRAT
  proofs for the UNSAT side. Screening probe only (2026-12-13, about 1 minute, not a result,
  no proof, script outside the repo): the same encoding reproduces all nine values of Table 1
  under the definition above and suggests W = 82, 81, 75, 89, 73, 53 for j = 2, 3, 4, 5, 6, 8.
- **Risk:** the instances look easy, so the authors or others may publish the values soon;
  re-search before any claim. drat-trim is not installed on this machine, so an independent
  exhaustive search in verify.py (backtracking, under 600 s) may be the better upper-bound
  check.

## Plan

search.py writes, per polynomial, the colouring of [N - 1] (list of colours 0..3) and the
claimed N to result.json. verify.py rebuilds D(P) from the coefficients with integers,
checks every pair of the colouring, and re-proves that [N] has no proper 4-colouring by its
own exhaustive backtracking (colour of vertex 1 fixed, colours used in first-appearance
order), without the SAT solver.
