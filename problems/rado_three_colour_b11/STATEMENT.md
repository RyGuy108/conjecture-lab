# Three-colour Rado number of ax + 11y = 11z

- **Field:** math (Ramsey theory on the integers)
- **Source:** Conjecture 1.1 of A. Ahmed, L. Zaman and C. Bright, "Symbolic Sets for Proving
  Bounds on Rado Numbers", arXiv:2505.12085 (2025), at b = 11
- **Added:** 2026-12-12

## Statement

For positive integers a and n, R3(a) is the least n such that every 3-colouring of
{1, …, n} has x, y, z of one colour, not necessarily distinct, with a·x + 11·y = 11·z.

**Claim:** for every a coprime to 11 with a > 11 and a² + a + 11 > 11² + 11a,

R3(a) = a³ + a² + 23a + 1.

The inequality holds exactly when a ≥ 17, so the claim covers a = 17, 18, 19, 20, 21, 23, …
(every a ≥ 17 that is not a multiple of 11). For a = 16 the lower-bound colouring below
has a monochromatic solution (`test_construction_needs_the_hypotheses`).

Lean: `ConjectureLab.Challenges.RadoThreeColourB11.Claim` states the hypotheses literally
as above and asks for `IsLeast {n | ∀ c : Fin n → Fin 3, ¬RadoFree a 11 c} (a³ + a² + 23a + 1)`,
where `i : Fin n` stands for the integer i + 1.

## Literature check

- **Searches:** 2026-12-12. Web search for the conjecture's formula and for "three color Rado
  numbers" with "ax+by=bz", "b = 11", and the authors' names; GitHub repository search for
  `rado numbers`, `rado` (newest first), `parametric rado`, `uyar rado`, and three-colour
  Rado repositories; a grep of Cinna Davis's research repos for the paper and its authors.
  The GitHub searches found many recent Rado-number projects on other equations
  (x + y + c = z, a(x − y) = bz, 3x + 6y = 11z, reciprocal and Erdős–Rado variants) and
  nothing on b = 11 of this equation. DataCite and Zenodo could not be searched from here
  (the network refused api.datacite.org and zenodo.org).
- **Searches (refresh, 2026-12-13):** web search for "three-color Rado number ax+by=bz b=11
  upper bound 2026", "Rado numbers a^3+a^2+23a+1 three colours SAT 2026" and
  "Rado number ax + 11y = 11z / b = 11 three colors Uyar Lean". New hits since 2026-12-12:
  T. Sanders, "On Rado's single equation theorem", arXiv:2603.18179 (abstract opened
  2026-12-13; r-colour bounds for ax - ay = bz, nothing on R3 of this equation), and
  Y. Song, Y. Mao, "On two conjectures for generalized off-diagonal Schur numbers",
  arXiv:2604.11030 (opened 2026-12-13; Schur numbers, not this equation). Nothing found
  that gives R3(a) for b = 11 and a >= 31.
- **Searches (second refresh, 2026-12-13, before extending the record past a = 50):** web
  search for "three-colour Rado number ax+11y=11z upper bound", "\"Rado numbers\"
  \"a^3+a^2+\" three colors conjecture b=11 proof 2026", "parametric Rado numbers three
  colors Lean 4 ax+by=bz Uyar b >= 11" and "LRAT proof checker independent verification Rado
  number SAT 2026". Only the sources already listed came up (arXiv:2505.12085, 2611.01714,
  2603.18179, 2210.03262, the Zaman-Bright report, and older two-colour papers); nothing gives
  R3(a) at b = 11 for a >= 31 or proves the upper bound. The arXiv abstract page of
  2505.12085 (opened 2026-12-13) still shows v3 of 2025-10-26 and names the first author
  Tanbir Ahmed (the line above abbreviates the first author as "A. Ahmed"; the arXiv page
  is the authority). For the second proof checker the LRAT format was taken from
  L. Cruz-Filipe, M. Heule, W. Hunt, M. Kaufmann, P. Schneider-Kamp, "Efficient Certified
  RAT Verification" (venue and year not shown in the text read), https://www.cs.utexas.edu/~marijn/publications/lrat.pdf,
  opened 2026-12-13 (format description only).
- **Prior art found later (2026-12-13), unreviewed:** another account-B agent, while
  screening Conjecture 1.1 of arXiv:2505.12085 for a different problem, found a December 2026
  preprint by GitHub user arihantlodha-cmd (repository `rado-azb-conjecture`; Zenodo
  doi:10.5281/zenodo.25131076) that claims a proof of Conjecture 1.1 for every b ≥ 3: a Lean
  lower bound, Lean-checked LRAT upper bounds for 741 pairs with 4 ≤ a ≤ 64, and a paper
  proof for a ≥ 65. Only its README was read, by that agent; it was not opened for this
  record, and it is unreviewed. If it holds, the b = 11 values here for a ≤ 64 are
  reproductions, not new, and the full claim of this problem is already proved there.
- **Sources:**
  - A. Ahmed, L. Zaman, C. Bright, arXiv:2505.12085 (v3, 2025-10-26; SC² 2025,
    CEUR-WS Vol. 4116). Opened on 2026-12-12 (the HTML version, read up to Section 2; the
    tables of computed values at the end were not read).
  - Their code, https://github.com/laminazaman/RadoNumbers, opened on 2026-12-12:
    `AutoCase/thm.a.b.b.py` gives the colouring behind Theorem 1.3, and
    `generate_clauses.py` shows that x, y, z need not be distinct.
  - A. Uyar, a Zenodo preprint (December 2026) on three-colour parametric Rado numbers in
    Lean 4. Not opened: only a summary on scholarbro.com was read, on 2026-12-12. Not
    peer reviewed. Nothing from it is used here.
  - A. Khamseh, M. H. Safareh, "A 33-polynomial proof of a three-color Rado number
    formula", arXiv:2611.01714 (2026). Abstract opened on 2026-12-12; the PDF was read by a
    helper agent the same day (pool of 910 polynomials, case analysis, 33-element subset).
  - L. Zaman, C. Bright, "Rado Numbers and SAT Solvers" (report,
    cs.uwaterloo.ca/~cbright/group/lamina-report.pdf) and Chang, De Loera, Wesley,
    arXiv:2210.03262: the polynomial-pool method. Read by the helper agent on 2026-12-12. It is about
    x + (k − 1)y = z, a different equation, but its method is the model for the first attack.
- **What is known:**
  - Lower bound, proved for every a in the claim's domain: R3(a) ≥ a³ + a² + 23a + 1
    (Theorem 1.3 of arXiv:2505.12085, any b ≥ 3).
  - Exact values by SAT for b ≤ 15 and a ≤ 30 (arXiv:2505.12085), from which the
    conjecture was made. At b = 11 that is a = 17, …, 30 without 22 (Table 1, read by the
    helper agent: 5594 at a = 17, …, 28591 at a = 30, all equal to the formula).
  - arXiv:2505.12085 proves no upper bound by symbolic means; its AutoCase scripts certify
    lower-bound colourings only (helper agent's reading of the paper and repository).
  - According to the summary of Uyar's preprint, the conjecture is proved there for every
    b from 3 to 10 and every a, and "remains open for b ≥ 11". Unreviewed and unread here.
- **Verdict:** open at b = 11 as far as these searches show. This problem asks for the
  upper bound R3(a) ≤ a³ + a² + 23a + 1 for every admissible a. A proof for b ≤ 10 may
  already exist, so the same method could reach b = 11 soon, here or elsewhere. An
  unreviewed December 2026 preprint claims the whole conjecture for b ≥ 3 (entry dated
  2026-12-13 above); not checked here.

## Target screen

- **Why this target:** a special case (one value of b) of a named conjecture. Small and
  obscure on purpose: one equation, one infinite family in a.
- **Best known and the gap:** the lower bound holds for every a, and SAT gives the exact
  value for a ≤ 30. Nothing bounds R3(a) from above by the conjectured value for a ≥ 31.
- **What would count:**
  - the full claim, ideally as a Lean proof of the frozen `Claim`;
  - the upper bound for one residue class of a (mod 11, or mod 121), stated exactly;
  - SAT-certified exact values past a = 30, with checkable proofs;
  - a Lean proof of the lower bound for every admissible a (half of `Claim`).
- **First attack:** look for a small set of integers, each a polynomial in a, on which
  every 3-colouring already has a monochromatic solution, one set per residue class of a
  mod 11. Find candidates with SAT on the small cases (a = 17 to 30), then check the
  polynomial identities symbolically. This is how arXiv:2611.01714 handled
  x + (k − 1)y = z with 33 polynomials, and the rigid interval shape of the extremal
  colouring suggests a short set exists.

## Plan

- `search.py` builds the Theorem 1.3 colouring of {1, …, a³ + a² + 23a} and records it for
  a = 17, 18, 19 in `lower_bounds.json`. `verify.py` re-checks, with no solver and no shared
  code, that no colour class has a solution. That confirms the lower bound for those a and
  that this record reads the equation the way the paper does. It is not progress on the
  upper bound.
- `sat_upper.py` checks the upper bound at single values of a with SAT, with proofs verified
  by drat-trim's `lrat-check` (RESULT.md); `forcing_pool.py` searches for polynomial forcing sets.
- `subset_sat.py` (2026-12-13) refutes the instance restricted to S(a) = {1} ∪ {x ≤ N(a) :
  x ≡ 1 (mod a) or 11 | x}, which is enough for the upper bound and small enough for
  a ≤ 50; `verify_subset.py` re-derives those CNFs and checks that they are sub-instances.
- `lrat_check.c` is a second LRAT checker and `gen_subset.c` a memory-lean C generator for
  CNF(S(a)) (2026-12-13, later session); `lrat_second_check.json` records both checkers'
  verdicts on every subset proof.
- Session 1 (2026-12-12): `sessions/2026-12-12-sat-reproduce-and-forcing-sets.md`.
- Session 2 (2026-12-13): `sessions/2026-12-13-subset-sat-a34.md`.
- Session 3 (2026-12-13): `sessions/2026-12-13-second-checker-and-larger-a.md`.
