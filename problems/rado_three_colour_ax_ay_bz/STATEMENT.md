# Three-colour Rado numbers of ax + ay = bz at a = 15, b = 26, 28, 29

- **Field:** math (Ramsey theory on the integers)
- **Source:** Conjecture 1.2 of A. Ahmed, L. Zaman and C. Bright, "Symbolic Sets for Proving
  Bounds on Rado Numbers", arXiv:2505.12085 (2025), at the three admissible pairs (a, b) that
  lie outside the range of the paper's computed table (Table 2 stops at b = 25)
- **Added:** 2026-12-13

## Statement

For positive integers a, b, write R3(a, b) for the least n such that every 3-colouring of
{1, …, n} has x, y, z of one colour, not necessarily distinct, with a·x + a·y = b·z
(R3(a, b) = ∞ if no such n exists).

**Conjecture 1.2 (arXiv:2505.12085):** for coprime a, b with a odd and 3 ≤ a < b ≤ 2a − 1,
R3(a, b) = a³·b.

**Claim (this problem):** for a = 15 and b ∈ {26, 28, 29},

- R3(15, 26) = 15³·26 = 87,750,
- R3(15, 28) = 15³·28 = 94,500,
- R3(15, 29) = 15³·29 = 97,875.

These are the admissible pairs with a = 15 (gcd(15, b) = 1, 16 ≤ b ≤ 29) that are missing from
Table 2 of arXiv:2505.12085, which covers 1 ≤ a ≤ 15 and 1 ≤ b ≤ 25 only. Each value splits
into a lower bound (a 3-colouring of {1, …, a³b − 1} with no monochromatic solution) and an
upper bound (every 3-colouring of {1, …, a³b} has one).

Since gcd(a, b) = 1, a solution has z = a·t and x + y = b·t for a positive integer t, so the
instance is "x + y = b·t, z = a·t".

No Lean statement (Lean cannot be built on the machine this record was started on).

## Literature check

- **Searches:** 2026-12-13.
  - arXiv HTML and PDF of arXiv:2505.12085 (v3), for its conjectures, theorems and the ranges
    of Tables 1 and 2.
  - Web search: `arXiv 2505.12085 Symbolic Sets for Proving Bounds on Rado Numbers`;
    `three-color Rado numbers "ax+by=bz" conjecture a^3+a^2+(2b+1)a+1`;
    `"Rado numbers" "Ahmed" "Zaman" "Bright" 2026 three-color ax+by=bz b ≥ 11`;
    `arXiv 2026 three-colour Rado number "a(x-y)=bz" OR "ax+by=bz" OR "ax+ay=bz" SAT exact values`;
    `"Rado number" "b = 13" OR "b=13" three colors "ax + by = bz" OR "ax+13y=13z"`;
    `"ax+ay=bz" OR "ax + ay = bz" Rado three colors a^3 b conjecture upper bound`.
    They found the papers below, the Uyar preprint, an SSRN abstract on x + by = bz (a = 1, a
    different family; its page did not load), arXiv:2603.18179 (ax − ay = bz, general r,
    asymptotic) and arXiv:2603.28216 (two-colour off-diagonal x + y + c = z); nothing that
    computes R3(a, a, b) for b > 25 or a > 15.
  - Semantic Scholar citations of arXiv:2505.12085: three citing papers (Wesley 2026 on
    Pythagorean triples and R(K4 − e, K7); Barnoff–Bright 2026 on Latin squares), none on
    this equation.
  - GitHub (`gh search repos`): `rado numbers` (newest first) found, among others,
    arihantlodha-cmd/rado-azb-conjecture (a proof of Conjecture 1.1, below),
    IchiTaku326/rado-ab (a(x − y) = bz with a < b), crabsatellite/rado-numbers-sat
    (x + by = bz) and laminazaman/RadoNumbers (the paper's code). `ax+ay=bz`,
    `Conjecture 1.2 Rado`, `rado a^3b`, `Ahmed Zaman Bright`, `three-colour Rado`,
    `three-color Rado`, `parametric rado`: nothing relevant.
  - OEIS could not be searched from here (the network refused oeis.org, and the fetch tool is
    disallowed by its robots.txt). DataCite was not tried.
- **Sources:**
  - A. Ahmed, L. Zaman, C. Bright, "Symbolic Sets for Proving Bounds on Rado Numbers",
    arXiv:2505.12085 v3 (SC² 2025, CEUR-WS Vol. 4116). Read on 2026-12-13 through a
    summarising fetch tool (HTML and PDF), not in full: Conjecture 1.2, Theorem 1.4, the
    stated table ranges and the closing remarks were quoted to me; Table 2 itself was not
    reproduced cell by cell.
  - laminazaman/RadoNumbers (GitHub), the paper's code: front page opened 2026-12-13; it holds
    no table of values.
  - A. Uyar, "Three-Color Parametric Rado Numbers in Lean 4: The Exact Formula for
    3 ≤ b ≤ 10 and Every a, the Full Lower Bound a³b, and Polynomial Obstructions", Zenodo
    preprint, 2026-12-03, doi:10.5281/zenodo.24765096. The record page (description) was
    opened on 2026-12-13; the PDF did not load. Not peer reviewed; nothing from it is used.
  - arihantlodha-cmd/rado-azb-conjecture (GitHub; preprint doi:10.5281/zenodo.25131076),
    "A proof of Conjecture 1.1 of Ahmed, Zaman and Bright". README opened on 2026-12-13 (the
    research log could not be read: the fetch service was rate-limited). Not peer reviewed.
- **What is known:**
  - Conjecture 1.2 is stated in arXiv:2505.12085 from its SAT data (Table 2: exact R3(a, a, b)
    for 1 ≤ a ≤ 15, 1 ≤ b ≤ 25; entries for a, b ≤ 10 were computed earlier by Chang, De Loera
    and Wesley, arXiv:2210.03262, as cited there). The paper says the case of even a could not
    be characterised from its data.
  - Lower bound: Theorem 1.4 of arXiv:2505.12085 proves R3(a, a, a + 1) ≥ a³(a + 1) for odd
    a ≥ 7 only. Uyar's preprint claims the lower bound a³b on the whole domain of
    Conjecture 1.2 (unreviewed, unread). No source checked gives a lower-bound colouring for
    (15, 26), (15, 28) or (15, 29).
  - Upper bound: only SAT values in Table 2. Uyar's record states that the upper bound of
    Conjecture 1.2 "remains open" for a ≥ 7 (i.e. no symbolic proof); no source checked has
    the values for b > 25.
  - Related, not this target: Conjecture 1.1 (ax + by = bz) is claimed proved in full by the
    arihantlodha-cmd preprint (Lean-checked lower bound; LRAT-certified upper bounds for
    741 pairs with 4 ≤ a ≤ 64; paper proof for a ≥ 65). That is why this record is not about
    ax + 13y = 13z, the first candidate (see Target screen).
- **Verdict:** open as far as these searches show: the three values R3(15, b), b = 26, 28,
  29, are conjectured (Conjecture 1.2) but not computed or proved in any source found. This
  problem would add them, as SAT results with checked LRAT proofs where possible, together
  with explicit lower-bound colourings re-checked exactly.

## Target screen

- **Why this target:** the smallest finite gap in the published data behind a named
  conjecture: Table 2 of arXiv:2505.12085 covers b ≤ 25, and the conjecture's range at a = 15
  runs to b = 2a − 1 = 29. Three exact values, each with a predicted answer.
- **Candidates screened and dropped (2026-12-13):**
  - ax + 13y = 13z (Conjecture 1.1 at b = 13, a ≥ 31): the paper computed a ≤ 30, but the
    arihantlodha-cmd preprint claims a full proof of Conjecture 1.1 with LRAT certificates for
    a ≤ 64, so it is settled in a (unreviewed) preprint. The same preprint covers b = 11, the
    lab's `rado_three_colour_b11`.
  - Conjecture 1.2 at a = 17 (b = 18, …, 33): no earlier source found (searches of 2026-12-13), but n = 17³b ≥ 88,434 for every b; kept as
    a follow-up once a = 15 works.
  - Even a in ax + ay = bz: no conjectured formula (the paper says the data do not allow one).
  - a(x − y) = bz: settled for a ≥ b + 2 (Chang–De Loera–Wesley, as cited by
    arXiv:2505.12085) and under active work for a < b elsewhere (IchiTaku326/rado-ab).
- **Best known and the gap:** Theorem 1.4 gives the lower bound only for b = a + 1; Table 2
  gives exact values only for b ≤ 25. For (15, 26), (15, 28), (15, 29) nothing is computed or
  proved (an unreviewed preprint claims the lower bound).
- **What would count:**
  - all three values, each with an explicit lower-bound colouring re-checked by verify.py and
    an upper bound by SAT with an independently checked LRAT proof;
  - any one value, or one bound for one pair (a lower-bound colouring alone is a partial
    result; an upper bound without a checked proof is computational evidence only);
  - a structured subset S ⊂ {1, …, a³b} whose restricted instance is unsatisfiable, checked on
    the known values a ≤ 13 first, which would make a = 17 reachable too.
- **First attack:** the full instance has about 10⁸ solutions at these sizes, too many for
  one core and 2 GB. As in `rado_three_colour_b11` (restricted-subset SAT, where the clauses
  over a subset S are a subset of the full CNF, so UNSAT(S) implies the upper bound), find
  the integers used by refutations at small known cases (a = 5, 7, 9, with Table 2's
  values a³b), look for a pattern (a-adic valuation, residues), test it on a = 11, 13 and
  then on a = 15, b = 26, 28, 29. For lower bounds, read off the structure of satisfying
  colourings at n = a³b − 1 for small a and generalise it to an explicit rule.

## Plan

- `search.py`: builds the instance for given (a, b, n), finds refutation cores and subset
  refutations with CaDiCaL (python-sat), and lower-bound colourings from an explicit rule.
- `verify.py`: re-checks recorded lower-bound colourings exactly (no solver, no shared code)
  and re-derives each recorded subset CNF and its SHA-256.
- `check_lrat.py` (own copy, see RESULT.md): checks LRAT proofs of the subset CNFs.
- Sessions: `sessions/2026-12-13-structure-and-subset-sat.md` (the three targets),
  `sessions/2026-12-13-a17-and-reproductions.md` (a = 13, 15 reproductions and a = 17).
