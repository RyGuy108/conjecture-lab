# Sun's primitive-root cycles in finite fields, finite check

- **Field:** math (additive combinatorics, finite fields)
- **Source:** Z.-W. Sun, "Some new problems in additive combinatorics", arXiv:1309.1679, Conjectures 3.10 and 3.8 (numbering of the arXiv copy read on 2026-12-13; arXiv:2610.06289 cites 3.10 as "Conjecture 3.8 in [9]", apparently another version)
- **Added:** 2026-12-13

## Statement

A *primitive root* (primitive element) of F_q is a generator of the cyclic group F_q^*.
A *circular permutation* of a finite set S of size m >= 3 is a cyclic ordering
(s_1, ..., s_m) of S; indices are read mod m, so s_{m+1} = s_1.

**Conjecture 3.10 (Sun, 2013-09-17).** Let q > 7 be a prime power and a_0 in F_q any element.
Then there is a circular permutation (a_1, ..., a_{q-1}) of F_q^* such that every
a_0 + a_i a_{i+1} (i = 1..q-1, cyclically) is a primitive root of F_q.
Equivalently the graph G_{q,a_0} on F_q^* with x ~ y iff x != y and a_0 + xy primitive is
Hamiltonian.

**Conjecture 3.8 (Sun).** Let p = 2n + 1 be a prime and R the set of the n nonzero quadratic
residues mod p.
- (sums) If p > 19, there is a circular permutation (a_1..a_n) of R with every a_i + a_{i+1}
  a primitive root mod p.
- (differences) If p > 13, there is a circular permutation (b_1..b_n) of R with every
  b_i - b_{i+1} a primitive root mod p. (The extracted text of the paper prints "b_1 b_2";
  products of residues are residues, never primitive roots, so differences are meant, as the
  word "differences" in the statement says.) For p = 3 mod 4 this is a directed condition:
  exactly one of x - y, y - x is a nonresidue, and only nonresidues can be primitive.

**Conjecture 3.7(ii) (Sun and Hou, optional).** For a prime p = 2n+1, a circular permutation of
1..n with all adjacent sums primitive roots mod p (p > 19), resp. all adjacent differences
i_k - i_{k+1} primitive roots mod p (p > 13).

This problem checks these statements for explicit finite ranges and records which small cases
fail. No Lean challenge.

## Literature check

- **Searches (2026-12-13):**
  - web search "Sun conjecture primitive roots cycle nonzero elements finite field a0 + a_i a_{i+1} arXiv": found arXiv:2610.06289 (Luo, She) and Sun's arXiv:1309.1679.
  - web search "arXiv 2609.19114 circular permutation primitive roots adjacent sums Sun conjecture 562582021": found arXiv:2609.19114 (She).
  - web search '"quadratic residues" "circular permutation" adjacent sums "primitive roots" Sun conjecture proof': only Sun's paper, the two preprints above, and unrelated papers; no proof or check of Conj 3.8 found.
  - web search for OEIS entries of Sun on these cycles: A229232 (products minus 1 prime, integer version), A229878 (squares of a permutation giving all residues mod p, related Conj in the same paper); neither concerns Conj 3.8 or 3.10 directly.
  - arxiv.org and oeis.org were blocked for direct download here; papers were read through a fetch tool (text extraction, so formulas may be garbled).
- **Sources (all opened 2026-12-13 via a fetched text copy):**
  - Z.-W. Sun, Some new problems in additive combinatorics, arXiv:1309.1679 (Sept 2013, later versions). Conj 3.7, 3.8, 3.9, 3.10 and Remarks 3.7, 3.10.
  - X.-Q. Luo, Y.-F. She, A Conjecture on Circular Permutations over Finite Fields, arXiv:2610.06289 (2026).
  - Y.-F. She, Hamiltonicity in graphs defined by primes and primitive elements, arXiv:2609.19114v1 (16 Sep 2026).
  - OEIS A229232 and A229878 (Sun; read 2026-12-13).
- **What is known:**
  - Conj 3.10: Luo and She (arXiv:2610.06289, Thm 1.2) prove it for every prime power q > 18,888,871 and all a_0, and for a_0 = 0 for all q > 4. For a_0 != 0 they use Chvátal–Erdős with alpha(G) <= 2W sqrt(q) + 1 and kappa(G) >= phi(q-1) - W sqrt(q) - 1, W = 2^omega(q-1); their lemmas carry no size hypothesis, so for each single q the argument needs only (4): phi(q-1) >= 3 W(q-1) sqrt(q) + 2. The threshold is where (4) holds for all larger q. Sun gives one example (q = 11, a_0 = -1). No computer check of a_0 != 0 found.
  - Conj 3.8: no proof, no partial result, no stated verification found.
  - Conj 3.7(ii): Sun checked p < 545 (Remark 3.7). She (arXiv:2609.19114, Thm 1.2(2)) proves the sums version for p > 562,582,021 (section 7 assumes p > 1200 for an explicit Pólya–Vinogradov bound) and the differences version for p > 3.661 * 10^52. The text extraction suggests a misprinted Lemma 5.2 (error term without a square root); not checked here.
  - Neither preprint is refereed as far as we can tell; we do not build on them as assumptions.
- **Searches and sources added 2026-12-18 (round 3):**
  - S. B. Sai Smaran, arXiv:2612.16111v1 (10 Dec 2026, unrefereed): proves a_0 = -1 and +1 for
    all q > 7 by Chvátal–Erdős with character-sum bounds on alpha(G) and kappa(G) and a
    Brun-type sieve weight, leaving 44 prime powers (Prop. 5.1) checked by computer. Its
    lemmas need a_0 != 0 non-primitive. Read by the round-3 helper on 2026-12-18 (not
    re-opened on this branch); its 44-element list is reproduced exactly by our criterion
    with eps = 0 (test_problem.py).
  - Anonymous, Zenodo preprint, DOI 10.5281/zenodo.23307915 (12 Oct 2026, unrefereed):
    reported (by the coordinating session, 2026-12-18) to claim the full classification
    "for q > 7, G(q, a_0) is Hamiltonian iff (q, a_0) != (11, 2)" by another route using
    Luo–She. Not opened on this branch (zenodo.org is not reachable from here); cited on that
    report.
- **Sources opened in the review of 2026-12-22 (account D):** arXiv:2612.16111v1 (abstract page
  and full text; submitted 10 Dec 2026, not November: Lemmas 3.1 to 3.4, Theorem 3.5 with
  inequalities (6) to (10), Lemma 4.1, Proposition 4.2, Theorem 4.3, Table 1, Proposition 5.1 with
  its 44-element list); Zenodo record 23307915 (landing page: version 1.1.0-candidate, published
  12 Oct 2026, anonymous, "Hamiltonian exactly outside (11,2)"; the PDF was not read).
- **Verdict (updated 2026-12-18):** the classification "for q > 7, a cycle exists iff
  (q, a_0) != (11, 2)" is claimed in the Zenodo preprint above, so it is **not new**. This
  folder adds a self-contained proof (PROOF.md: Smaran's method re-derived for every a_0,
  including primitive a_0, from Chvátal–Erdős and |J| = sqrt(q) only) and exact checks of every
  computational step (verify_proof.py). Unreviewed.
- **Verdict (updated after the session, 2026-12-13):** Conj 3.10 is false as stated: q = 11, a_0 = 2 has no cycle (RESULT.md). Prior art found by a later search (2026-12-13, "Sun conjecture circular permutation finite field a_0 + a_i a_{i+1} primitive root q>7"): the same counterexample was posted 2026-10-08 in GitHub issue the-omega-institute/trureturing#14536 (unreviewed), and arXiv:2612.16111 (Sai Smaran, 10 Dec 2026) proves a_0 = -1, +1 for all q > 7. So the counterexample here is a reproduction.
- **Verdict (before the session):** Conj 3.10 open for 8 <= q <= 18,888,871 with a_0 != 0; Conj 3.8 fully open; Conj 3.7(ii) open in a finite range (sums) and an astronomically large one (differences). This problem adds exact finite checks (ranges for 3.10 with a_0 != 0 and for 3.8 for which no earlier check was found, searches of 2026-12-13), the list of small exceptions, and the explicit set of q where the Luo–She inequality (4) fails.

## Target screen

- **Why this target:** finite checks of named conjectures with no published verification (3.8, and 3.10 for a_0 != 0); small and exact.
- **Best known and the gap:** 3.10 with a_0 != 0: proved only for q > 18,888,871 (unrefereed); per-q inequality (4) leaves a finite exceptional set E. A complete finite check of E needs q - 1 Hamilton cycles on q - 1 vertices for each q in E, so it is reachable only if E is small and has small elements (to be measured first).
- **What would count:** all a_0 for all prime powers 8 <= q <= Q with explicit cycles verified exactly; Conj 3.8 for all primes p <= P; the exact list of failing small cases; the exceptional set E of (4). Full completion of Luo–She only if E is within computational reach.
- **First attack:** randomized cycle insertion (insert each vertex w between consecutive c_j, c_{j+1} with c_j ~ w ~ c_{j+1}) for the dense graphs, exhaustive backtracking for small cases; exact permutation and primitivity checks.

- **Update 2026-12-18:** Smaran's sieve version of the Chvátal–Erdős argument leaves 44
  prime powers for a_0 = +-1, and 52 (max 4621) for all a_0, so the full completion is
  within reach after all (PROOF.md, verify_proof.py).

## Plan

C helper builds the graphs (prime and prime-power fields via log tables), finds cycles and
checks them; search.py runs ranges and computes E. verify.py is independent pure Python: it
builds each field itself (irreducible polynomial and primitive element found and checked by
trial division of q - 1), regenerates cycles with its own deterministic search, checks the
permutation and each value's primitivity, and proves the small failing cases by exhaustive
search.
