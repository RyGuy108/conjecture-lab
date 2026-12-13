# Schrijver–Seymour–Winkler ring loading constant: lower bound by finite certificate

- **Field:** math (combinatorial optimization / discrepancy)
- **Source:** constant C_95 of T. Tao's "Optimization Constants in Mathematics"
  (https://teorth.github.io/optimizationproblems/constants/95a.html, page read from a local
  clone on 2026-12-12); originally Schrijver–Seymour–Winkler (1998); Problem 61 of
  Georgiev–Gómez-Serrano–Tao–Wagner (arXiv:2511.02864).
- **Added:** 2026-12-12

## Statement

For an integer m ≥ 1 and reals u_i, v_i ≥ 0 with u_i + v_i ≤ 1 (1 ≤ i ≤ m), let

    alpha(u, v) = min over z in prod_i {v_i, -u_i} of max over k in {1..m} of |P_k - (S - P_k)|,

where P_k = z_1 + ... + z_k and S = P_m. (k = 0 would give |S|, the same as k = m.)
The constant is beta = C_95 = sup over all m, u, v of alpha(u, v). Equivalently beta is the
least alpha such that every (u, v) admits a choice z with all those quantities ≤ alpha.

**Target of this problem (one bound only):** a lower bound beta ≥ alpha(u, v) from one explicit
rational instance (u, v), checked exactly by enumerating all 2^m sign choices.

Index convention: some sources use k in {1..m-1} only. That convention gives a value ≤ the one
above; appending a pair (u, v) = (0, 0) turns an instance's value under our convention into its
value under the stricter one, so the two conventions have the same supremum. Every certificate
here is recorded and checked under k in {1..m}, and verify.py also reports the k ≤ m-1 value.

## Literature check

- **Searches (2026-12-12):**
  - Local clone of teorth/optimizationproblems (single commit 201e014, 12 Dec 2026): page 95a and
    README "Recent progress". Last entry for C_95 is dated 8 Oct 2026 (lower bound 9/8); no
    December 2026 change. Bounds: 9/8 ≤ C_95 ≤ 13/10.
  - WebSearch "ring loading problem Schrijver Seymour Winkler constant lower bound 9/8": found
    SSW1998, Skutella 2016 (arXiv:1405.0789), Däubel (arXiv:1904.02119); nothing above 9/8.
  - WebSearch "\"ring loading\" unsplittable lower bound 2026 arXiv beta greater than 9/8": only the
    same papers plus unrelated outerplanar unsplittable-flow papers; nothing above 9/8.
  - WebSearch "alphaevolve_repository_of_problems \"Problem 61\" ring loading issue": only the
    AlphaEvolve paper and unrelated evolution-framework papers.
  - DataCite API and arXiv API: blocked by this environment's network proxy (not searched).
- **Searches (2026-12-13, refresh):**
  - WebFetch of https://teorth.github.io/optimizationproblems/constants/95a.html (stored copy dated
    2026-12-12 21:54 UTC): bounds still 9/8 ≤ C_95 ≤ 13/10; the only entry after October 2026 is
    rozetyp (23 Nov 2026), a CP-SAT computational follow-up, not a new bound.
  - WebSearch "ring loading problem lower bound beta 9/8 Schrijver Seymour Winkler new instance 2026"
    and "\"ring loading\" constant lower bound improved December 2026 OR November 2026 arXiv": only
    Skutella 2016, Däubel, and unrelated outerplanar/unsplittable-flow papers; nothing above 9/8.
  - WebSearch "alphaevolve_repository_of_problems ring loading issue 9/8 improvement": the
    AlphaEvolve paper and evolution-framework papers only.
  - WebFetch of issue #12 returned a stored copy dated 2026-10-12 (two comments, both 8 Oct 2026;
    nothing above 9/8). The AlphaEvolve repository's issue list could not be read (GitHub API
    access not enabled for this session; repository page rate-limited by the fetch service), so
    issues newer than #12 were not checked directly.
  - DataCite and arXiv APIs: still blocked by the network proxy (not searched).
- **Sources opened:**
  - teorth/optimizationproblems, constants/95a.md and README.md (clone, read 2026-12-12).
  - M. Skutella, "A note on the ring loading problem", SIAM J. Discrete Math. 30 (2016),
    arXiv:1405.0789 (read 2026-12-12, via summary of the PDF): definition of beta, 19/14 upper
    bound, 11/10 lower-bound instance, conjecture that 11/10 is tight.
  - Maks23, AlphaEvolve problem repository issue #12, 8 Oct 2026,
    https://github.com/google-deepmind/alphaevolve_repository_of_problems/issues/12 (stored copy
    read 2026-12-12): m = 14 certificate, all entries in (1/16)Z, value 9/8, 52 of 2^14 choices
    attain 9/8; numerical (MILP) local optimality within l_inf radius 0.02; replay by V. Yadav.
  - T. V. Nguyen, ring-loading-9-8 README at commit 58dd7e8
    (raw.githubusercontent.com, read 2026-12-12): independent m = 15 instance with value 9/8,
    two more 9/8 instances (m = 15, m = 16 with denominator 48), search by branch and bound,
    LP ascent, iterated local search, MILP; no value above 9/8 reported.
  - rozetyp, ring-loading-47-42 README (https://github.com/rozetyp/ring-loading-47-42, read
    2026-12-13): symmetric 15-demand 47/42 instance, ring-loading instances built from the 12-demand
    (Däubel) and 14-demand (Maks23) 9/8 certificates with L computed by CP-SAT/HiGHS; reports the
    window [9/8, 13/10] and no value above 9/8.
  - Repeated from page 95a, not opened: SSW1998 (101/100), Däubel 2022 (13/10, SIAM J. Discrete
    Math. 36), Yadav issue #11 (47/42).
- **What is known:** 9/8 ≤ beta ≤ 13/10. Lower bounds: 101/100 (SSW1998), 11/10 (Skutella 2016,
  conjectured tight), ≈1.11905 AlphaEvolve (2025), 47/42 (Yadav, Oct 2026), 9/8 (Maks23,
  8 Oct 2026; found again by Däubel with m = 12 and Nguyen with m = 15). Upper: 19/14 (Skutella),
  13/10 (Däubel). Several independent local searches stalled at exactly 9/8.
  As of the 2026-12-13 refresh no source reports anything above 9/8.
- **Verdict:** open. This problem adds an exact reproduction of 9/8 and bounded attempts to
  exceed it (annealing, 2026-12-12; on 2026-12-13 account A's exact-model LP branch and bound,
  lp_ascent.py, and account B's LP/MILP ascent and block search, extra/); anything above 9/8
  with a passing verify.py would be new.

## Target screen

- **Why this target:** one bound of a listed constant, quiet since October 2026, whose lower
  bound is certified by a finite object (an m-term rational sequence) checkable by brute force
  over 2^m choices in exact integer arithmetic. Small.
- **Best known and the gap:** 9/8 (Maks23) vs upper 13/10; repeated searches plateau at 9/8,
  which may be the true value of small instances.
- **What would count:** an explicit instance with alpha > 9/8 (new lower bound). Partial: an exact
  reproduction of 9/8, and a recorded negative search (ranges of m and denominators tried).
- **First attack:** simulated annealing on integer numerators with fixed denominator N
  (N in {16, 20, 24, 32}), m in 12..22, scoring (alpha, then fewer minimizing z), evaluated
  exactly by a C depth-first enumeration. Differs from prior work in using larger m and other
  denominators than 16/48.

## Plan

search.py drives a C helper (ring_sa.c) that evaluates alpha exactly on integers (numerators
over N) and anneals. Results go to result.json as integer numerators and a denominator.
verify.py re-reads the record, checks 0 ≤ u, v and u + v ≤ N, enumerates all 2^m choices with
Python ints, and checks the claimed alpha as a Fraction. No Lean.
