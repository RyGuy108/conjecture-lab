# Largest subsets of Z/nZ that split into two or three sum-free sets (OEIS A396815, A396816)

- **Field:** math (additive combinatorics, Schur-type colourings, computation)
- **Source:** OEIS A396815 and A396816 (A. R. Towell, Jun 07 2026; read 2026-12-21). A396815's
  data covers n = 2..41 (a(41) added Jul 03 2026), A396816's n = 2..40; both have keyword
  `more`. Towell's tracker page `queelius/computational-frontier`,
  `problems/sumfree-partition-zmod-3/README.md` (read 2026-12-21), lists A396816 a(41) as the
  first open "concrete target".
- **Added:** 2026-12-21

## Statement

For n >= 2 and k >= 1 a set S ⊆ Z/nZ is *sum-free* if there are no x, y, z in S (not
necessarily distinct, so x = y is allowed) with x + y ≡ z (mod n). Let

    S_k(n) = max |A| over A ⊆ Z/nZ with A = A_1 ∪ ... ∪ A_k, the A_i pairwise disjoint
             (empty parts allowed) and each A_i sum-free.

Equivalently, the largest m such that some m elements of Z/nZ can be k-coloured with no
monochromatic solution of x + y ≡ z (mod n). Since 0 + 0 = 0, no sum-free set contains 0, so
A ⊆ {1, ..., n-1} and S_k(n) <= n - 1. OEIS A396815(n) = S_2(n) and A396816(n) = S_3(n)
(offset 2). For example S_2(2) = 1 (A = {1}, A_2 empty).

Questions here: the exact values S_2(n) and S_3(n) for n beyond the OEIS data, each with a
witness (an explicit partition) and a certified impossibility of one more element. No Lean
challenge: the claims are finite computations.

## Literature check

- **Searches:**
  - 2026-12-21, WebFetch https://oeis.org/A396815 and https://oeis.org/A396816 (entries and
    b396816.txt): definitions and data above. A396815 comments: S(G,2) depends only on |G| for
    |G| <= 48; S(Z/49Z,2) = 32 vs S(Z/7Z x Z/7Z,2) = 28; a(n) = 2*A211316(n) for odd n, with a
    proof (S ∪ 2S). These comments imply the author computed S_2 up to order 49, but no value
    beyond n = 41 is published. A396816 comments: a(n) = n - 1 for n <= 14, lifting bound
    a(n) >= (n/d) a(d), a(31) = 26 < a(30) = 27. No conjectures, no "extended by" notes beyond
    A396815's a(41).
  - 2026-12-21, WebFetch https://oeis.org/A211316 (max sum-free subset of Z/nZ, with formula).
  - 2026-12-21, `gh search code A396815` and `A396816`: only Towell's repos `queelius/oeis`
    (sequence metadata S-Zn-2, S-Zn-3) and `queelius/computational-frontier` (problem page for
    A396816). WebFetch of the computational-frontier README: values "certified" for n = 2..40
    with Glucose4, CaDiCaL and CP-SAT (no proof certificates; LRAT/DRAT proposed, none reported);
    a(41) "not computed or certified"; no k = 2 values beyond n = 41. The raw S-Zn-2 metadata
    file gives only the published data (its GitHub tree page was blocked by robots).
  - 2026-12-21, `gh search repos sum-free`: `algebravic/sumfree` (generic sum-free code, no
    table of these values); nothing else relevant.
  - 2026-12-21, DataCite (indexes Zenodo) queries `sum-free cyclic` and `"sum-free" AND
    (partition OR Schur)`: nothing on these quantities. Nearest: A. McKenna, "A correction to a
    prime-power formula for modular Schur numbers", Zenodo 10.5281/zenodo.25440463 (2026),
    a different quantity (colourings of an integer interval, sums mod m).
  - 2026-12-21, WebSearch `"three sum-free sets" OR "two sum-free sets" maximum subset Z/nZ
    partitioned cyclic group exact values`: the OEIS entry, papers on (k,l)-sum-free sets and
    complete sum-free sets in cyclic groups; none tabulates S_2 or S_3 beyond the OEIS ranges.
  - 2026-12-21, WebSearch `Alex Towell sum-free partition cyclic group S(G,2) abelian groups
    computation`: Green-Ruzsa (arXiv:math/0307142) and general sum-free papers only.
  - 2026-12-21, WebFetch leapsinbounds.org and zerothesis.com: only integer Schur and weak Schur
    numbers (zerothesis: "partition {1..N} into r sum-free sets", r = 6..8, no entries); nothing
    on Z/nZ, A396815 or A396816.
- **Sources:**
  - A. R. Towell, OEIS A396815 and A396816, 2026, https://oeis.org/A396815,
    https://oeis.org/A396816 (opened 2026-12-21).
  - A. R. Towell, `queelius/computational-frontier`, `problems/sumfree-partition-zmod-3/README.md`,
    GitHub, 2026 (opened 2026-12-21).
  - OEIS A211316, maximal sum-free subset of Z/nZ, https://oeis.org/A211316 (opened 2026-12-21).
  - B. Green, I. Z. Ruzsa, "Sum-free sets in abelian groups", Israel J. Math. 147 (2005),
    arXiv:math/0307142 (cited from the OEIS entries, not opened).
- **What is known:** S_1(n) = A211316(n) (formula on that entry; Green-Ruzsa for general abelian
  groups). For odd n, S_2(n) = 2 S_1(n) (A396815 comment), so for k = 2 only even n are open;
  S_2 is published for n <= 41. S_3(n) = n - 1 for n <= 14 and S_3 is published for n <= 40,
  computed by SAT without certificates (Towell). Lower bounds: S_k(n) >= (n/d) S_k(d) for d | n
  (preimage of a partition of Z/dZ), and S_3(n) >= S_2(n).
- **Verdict:** open beyond the published data (A396815: even n >= 42; A396816: n >= 41). The
  review of 2026-12-22 found the same values for all n <= 100 on jeffdoesmath.com/research, without
  published proofs, so they are not new. This
  problem adds a witness and an LRAT-certified upper bound for each, and re-derives the
  published terms with certificates where the runs are cheap (a reproduction for those n).

## Target screen

- **Why this target:** an obscure finite family with `more` keywords and a stated open target
  (A396816 a(41)); each term is a finite SAT question.
- **Best known and the gap:** A396815 known to n = 41, A396816 to n = 40, neither with
  checkable impossibility proofs.
- **What would count (as set before the work):** new terms S_2(n) (even n >= 42) and S_3(n) (n >= 41), each with a
  witness re-checked by verify.py and an LRAT refutation of size value + 1 accepted by
  drat-trim's lrat-check. Partial value: lower bounds alone where the refutation does not finish.
- **First attack:** CNF with variables "i has colour c" and "i is used", one clause per colour
  and per Schur triple {x, y, x+y mod n}, a sequential counter for |A| >= m, value precedence on
  colours; CaDiCaL 1.7.3, laddering m up from the lifting bound. Reproduce the published terms
  first as a pipeline check.

## Plan

search.py builds the CNF, finds a witness at m = value and an LRAT refutation at m + 1, and
writes `result.json` (witnesses) and `upper_bounds.json` (CNF hashes, proof hashes, checker
output). verify.py re-checks every witness by direct triple enumeration; verify_upper.py
rebuilds each refuted CNF with its own code and matches the recorded SHA-256 and clause count.
The proofs stay outside the repo; RESULT.md gives the commands that regenerate them. Odd n for
k = 2 are given by the published formula and get witnesses only where we compute them anyway.
