# Chromatic Gallai-Ramsey numbers for cliques (Budden-Poudel)

- **Field:** combinatorics (Gallai-Ramsey theory)
- **Source:** the closing section ("Conclusion") of M. Budden and P. Poudel, "3-Color
  (1, 2)-Chromatic Gallai-Ramsey Numbers Involving Stars", arXiv:2612.23738 (15 Dec 2026),
  which names gr^3_{1,2}(K3, K3, K3, K_i, K_j, K_k), gr^4_{1,3}(K3, K3, K3, K3, K_i, K_j, K_k,
  K_m) and gr^4_{1,2}(K3, K3, K3, K3, K_i, K_j, K_k, K_m, K_n, K_p) as next steps after the star
  version it evaluates.
- **Added:** 2026-12-21

## Statement

A t-colouring of K_n is a map from its edges to {0, …, t − 1} (not necessarily onto). It is
a **Gallai colouring** if no triangle gets three distinct colours. For a set S of colours, a
clique "in the colours S" (an "S-coloured K_m") is a K_m all of whose edges have colours in S;
in particular a monochromatic K_m in a colour of S counts (as in arXiv:2612.23738, where a
"red/blue K_{1,i}" is a K_{1,i} whose edges are red or blue).

Following arXiv:2612.23738, with red, blue, green = colours 0, 1, 2 (and a fourth colour 3):

- **G3(i, j, k)** = gr^3_{1,2}(K3, K3, K3, K_i, K_j, K_k) is the least n such that every
  Gallai 3-colouring of K_n contains a monochromatic K3, a {0,1}-coloured K_i, a
  {0,2}-coloured K_j or a {1,2}-coloured K_k.
- **G4_12(p01, p02, p03, p12, p13, p23)** = gr^4_{1,2}(K3 × 4; K_{p01}, …, K_{p23}) is the least
  n such that every Gallai 4-colouring of K_n contains a monochromatic K3 or, for some pair
  {a, b} of colours, an {a, b}-coloured K_{p_ab}.
- **G4_13(q0, q1, q2, q3)** = gr^4_{1,3}(K3 × 4; K_{q0}, …, K_{q3}) is the least n such that
  every Gallai 4-colouring of K_n contains a monochromatic K3 or, for some colour c, a K_{q_c}
  whose edges avoid colour c (that is, use only the other three colours).

All clique sizes are integers ≥ 2 (a K_1 has no edges, so any size-1 argument makes the
number 1). Each number is finite: it is at most the Gallai-Ramsey number gr_t(K3), which is
11 for t = 3 and 26 for t = 4 (Chung and Graham 1983). Edge cases: the empty colouring of K_1
contains nothing; a K_2 is an S-coloured K_2 exactly when its edge has a colour in S.

**Facts used to organise the tables** (each proved in one line):

1. *Symmetry.* Permuting colours permutes the colour sets, so G3 is symmetric in (i, j, k)
   (S_3 acts on the three pairs as on the three colours), G4_13 is symmetric in
   (q0, q1, q2, q3), and G4_12 is invariant under the action of S_4 on the six pairs.
2. *Monotonicity.* Each number is non-decreasing in each argument (forbidding a larger clique
   is a weaker requirement), and "every Gallai colouring of K_n has a forbidden structure"
   passes from n to n + 1 (restrict to n vertices), so one witness colouring of K_{n−1} and
   one refutation at n give the exact value n.
3. *Saturation.* A 2-coloured K_m with no monochromatic triangle has m ≤ 5 (R(3, 3) = 6), and
   a 3-coloured Gallai K_m with no monochromatic triangle has m ≤ 10 (gr_3(K3) = 11). So in
   G3 and G4_12 every argument ≥ 6 may be replaced by 6, and in G4_13 every argument ≥ 11 by 11.

**Claims worked on here** (the record in status.toml says which are established, and how):

- (A) the complete table of G3(i, j, k) for 2 ≤ i ≤ j ≤ k ≤ 6, which with facts 1 and 3
  gives G3 for all arguments;
- (B) the diagonal values G4_12(m, …, m) for m = 3, 4, 5, 6 and G4_13(q, q, q, q) for small q;
- (C) further cells of G4_12 and G4_13 as compute allows.

No Lean statement (the claims are finite computations and case analyses; Lean cannot be
built here, since cache.mathlib.org is refused on this machine).

## Literature check

- **Searches:** 2026-12-21.
  - alphaXiv full text of arXiv:2612.23738 (Budden-Poudel) and arXiv:2610.41971
    (Budden-DeJonge), read for definitions, results and open directions.
  - alphaXiv `lookup_paper` "chromatic Gallai-Ramsey numbers" and `discover_papers` with
    keywords Gallai-Ramsey / chromatic Gallai-Ramsey / Gallai coloring, question "chromatic
    Gallai-Ramsey numbers gr^3_{1,2}(K3,K3,K3,K_i,K_j,K_k) with 2-colored cliques, or 4-color
    (1,2)- and (1,3)-chromatic Gallai-Ramsey numbers with monochromatic triangles": found
    arXiv:2612.23738, arXiv:2610.41971, arXiv:2611.40188 (Aggarwal-Alexander-Bierly-Dawson,
    gr^2_3(K7) = 17) and general Gallai-Ramsey papers; nothing on the clique versions with a
    monochromatic K3 argument.
  - DataCite (`https://api.datacite.org/dois?query=...`): `Gallai-Ramsey` (about 35 records:
    the three papers above, Budden-Gregory arXiv:2608.12673 on books, Budden et al. on
    ℓ-connected graphs, Mouhib's ramsey-vdw-upper-bounds Zenodo releases v1.3-v1.7, older
    Gallai-Ramsey papers; none on these numbers); `Gallai Ramsey two-colored clique` (0
    records); `ramsey-vdw-upper-bounds Gallai` (5 Mouhib releases; their descriptions mention
    "oriented Gallai" and "1D Gallai SOS" certificates, not chromatic Gallai-Ramsey numbers).
    `chromatic Gallai-Ramsey` returned a server error.
  - GitHub `gh search repos`: `gallai ramsey`, `chromatic gallai`, `weakened ramsey`,
    `gallai coloring` all returned empty lists; the repository ysmouhib/ramsey-vdw-upper-bounds
    could not be opened from this session (GitHub access to it is not enabled), so only its
    DataCite records were read.
  - Web search: `"chromatic Gallai-Ramsey" OR "Gallai-Ramsey" "K_3, K_3, K_3" two-colored
    complete graph Budden` (found arXiv:2610.41971 and general Gallai-Ramsey papers);
    `Budden "Weakened Ramsey Theory" CRC Press 2026` (publisher page, below).
  - arXiv, OEIS, Leaps in Bounds and zerothesis.com could not be reached from this machine
    (the network refuses them); arXiv papers were read through alphaXiv instead.
- **Sources:**
  - M. Budden, P. Poudel, "3-Color (1,2)-Chromatic Gallai-Ramsey Numbers Involving Stars",
    arXiv:2612.23738v1 (2026). Full text read 2026-12-21.
  - M. Budden, E. DeJonge, "The 3-Color 2-Chromatic Gallai-Ramsey Number for Complete
    Graphs", arXiv:2610.41971v1 (2026). Read 2026-12-21 (introduction, Section 2 and
    conclusion in full; the case proofs skimmed).
  - M. Aggarwal, A. Alexander, K. Bierly, J. Dawson, "The weakened Gallai-Ramsey number
    gr^2_3(K7) = 17", arXiv:2611.40188v1 (2026). Full text read 2026-12-21.
  - M. Budden, *Weakened Ramsey Theory*, CRC Press (ISBN 9781032807027). Only the publisher's
    page was opened (2026-12-21): release 12 Aug 2026, chapters "Foundations in Ramsey
    Theory", "Chromatic Ramsey Numbers", "Weakened Ramsey Numbers", "Weakened Ramsey Theory on
    the Integers", "Going Forward"; the book itself was not available.
  - Repeated from arXiv:2611.40188 (not opened here): F. R. K. Chung and R. L. Graham,
    Combinatorica 3 (1983) 315-324 (gr_t(K3) = 5^{t/2} + 1 for even t, 2·5^{(t−1)/2} + 1 for
    odd t, so gr_3(K3) = 11 and gr_4(K3) = 26); X. Li, H. Broersma, L. Wang, J. Graph Theory
    101 (2022) 242-264 (gr^2_t(K5) = 2^t + 1, so gr^2_4(K5) = 17); M. Budden, T. Wimbish,
    Australas. J. Combin. 84 (2022) 375-387 (gr^2_3(K4) = 5, gr^2_3(K5) = 9); Z. Wang, Y. Zhang,
    Acta Math. Appl. Sin. (2026) (gr^2_3(K6) = 12; gr^2_t(K6) ≥ 5^{t/2} + 1 for even t).
  - Repeated from arXiv:2612.23738 (not opened here): A. Gyárfás, G. Simonyi, J. Graph Theory
    46 (2004) 211-216 (Gallai partitions); Lemma 1.2 = Lemma 3.1 of Magnant and Salehi
    Nowbandegani, *Topics in Gallai-Ramsey Theory* (2020).
- **What is known:**
  - arXiv:2612.23738 evaluates the star version gr^3_{1,2}(K3, K3, K3, K_{1,i}, K_{1,j},
    K_{1,k}) for all i, j, k ≥ 2, using gr^3_{1,2}(…) ≤ gr_3(K3) = 11, and lists the clique
    versions above as open next steps. It gives no values for them.
  - arXiv:2610.41971 evaluates gr^3_2(K_i, K_j, K_k) (no monochromatic-K3 argument) whenever
    r(K_i, K_j) is known; arXiv:2611.40188 adds g(4, 6, 6) = 9, g(5, 5, 7) = 11,
    g(6, 6, 7) = 13 and gr^2_3(K7) = 17. Since a monochromatic K3 is a further forbidden
    structure, G3(i, j, k) ≤ min(11, gr^3_2(K_i, K_j, K_k)); these values are used only as a
    cross-check of the table, not in any proof.
  - For four colours, gr^2_4(K5) = 17 (Li-Broersma-Wang, as cited above) gives
    G4_12(5, …, 5) ≤ 17, and gr_4(K3) = 26 gives every G4_12 and G4_13 value ≤ 26.
  - No source found computes G3, G4_12 or G4_13 for any clique arguments.
- **Verdict:** open (named as a next step in December 2026). This problem adds a
  complete G3 table and four-colour cells (with witnesses checked exactly and refutations with
  stored, checked proofs), and reproduces the saturation values that follow from Chung-Graham.
  The review of 2026-12-22 found some of the cells known (RESULT.md).

## Target screen

- **Why this target:** an obscure, freshly named finite variant (the "next step" of
  arXiv:2612.23738), small enough to settle by SAT with certificates, with a structural
  Gallai-partition argument available for cross-checks.
- **Best known and the gap:** nothing is published for the clique versions; only the bounds
  G ≤ gr_t(K3) and G ≤ gr^s_t(…) above.
- **What would count:** (full) the G3 table for all arguments with witnesses and checked
  refutations; (partial) G4_12 and G4_13 diagonals and cells, each stated with its proof
  status; any value whose upper bound rests on our own LRAT checker is computational evidence.
- **First attack:** direct CNF (edge colour variables, Gallai and monochromatic-triangle
  clauses, one clause per forbidden S-coloured clique), CaDiCaL for witnesses and text LRAT
  proofs at the threshold; colour-permutation symmetry breaking where the cell allows it;
  Gallai-partition blow-ups for large four-colour witnesses.

## Plan

`search.py` builds the canonical CNF (documented in its docstring), finds witnesses below each
threshold and LRAT-logged refutations at it, and checks each proof with `check_lrat.py`.
`verify.py` re-checks each witness directly (Gallai, no monochromatic triangle, and the largest
S-coloured clique for each S by its own bitmask clique search) and, for each refutation,
rebuilds the CNF with its own code and compares the clause count and SHA-256 with the record.
