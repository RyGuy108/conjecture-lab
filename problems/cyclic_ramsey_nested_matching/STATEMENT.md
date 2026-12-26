# Small cyclic Ramsey numbers of nested matchings

- **Field:** math (Ramsey theory, cyclically ordered graphs)
- **Source:** N. Bašić, I. Damnjanović, D. Stevanović, I. Stošić, arXiv:2604.16188 (Apr 2026),
  Conjectures 4.32 and 4.36; G. Kucheriya, J. Petr, J. Yan, arXiv:2611.08375 (Nov 2026),
  Theorem 4.1 and Proposition 3.9.
- **Added:** 2026-12-13

## Statement

A cyclically ordered graph has its vertices on a circle. R_cyc(H, H') is the least N such
that every red/blue colouring of the edges of K_N^cyc (N points on a circle) has a red copy of
H or a blue copy of H' whose vertices appear in the same cyclic order as in H (respectively
H'); equivalently, an order-preserving copy of some rotation of H's vertex order.

- NM_2k: the nested matching on 2k vertices: in some rotation, vertices
  x_1 < ... < x_k < y_k < ... < y_1 with edges {x_i, y_i} (k pairwise nested chords).
- MP_l: the monotone path on l vertices, visited in their cyclic order.
- K_l: the complete graph on l vertices.

Conjecture 4.32 (Bašić et al.): R_cyc(NM_2k, MP_l) = kl - k + 1 - (l - 2)[k even] for
k >= 1, l >= 3. Conjecture 4.36 (Bašić et al.): R_cyc(NM_2k, K_l) = kl for k >= 1, l >= 2.

**Target:** for small k and l, one value at a time: (a) the upper bound of Conjecture 4.32
(the lower bound is proved); (b) the exact value of R_cyc(NM_2k, K_l), and the smallest
(k, l) with R_cyc(NM_2k, K_l) > kl.

## Literature check

- **Searches (2026-12-13, first pass):** as for ordered_ramsey_alt_paths (same two WebSearch
  queries); the second found arXiv:2611.08375.
- **Searches (2026-12-13, refresh before the first session):** WebSearch "arXiv 2604.16188
  cyclic Ramsey numbers Bašić Damnjanović Stevanović Stošić" (found arXiv:2604.16188,
  arXiv:2611.08375, and two newer related papers, arXiv:2611.26896 and arXiv:2607.06817, both
  opened, below); WebSearch "github Damnjanović ordered cyclic Ramsey numbers SAT kissat nested
  matching repository" (no code repository or data file found, only the same papers);
  WebSearch "\"nested matching\" cyclic Ramsey number complete graph exact values 2026" (only
  the same papers plus the static Ramsey survey DS1 and arXiv:1808.04025 on ordered matchings,
  neither about cyclic nested matchings versus K_l). Not searched: OEIS (the values are a
  two-parameter table, no sequence), DataCite, trackers of machine-found results.
- **Sources opened (2026-12-13; arXiv PDFs read through a fetch tool, so table entries were
  read twice with different prompts and agree; the controls below re-derive several):**
  - I. Bašić, I. Damnjanović, D. Stevanović, I. Stošić, "Some results on small ordered and
    cyclic Ramsey numbers", arXiv:2604.16188 (2026). Notation M_a^nest (a = 2k vertices) and
    K_b (b = l). Computed with Kissat (no certificates mentioned; time limit not stated in
    the paper). Table 28, R_cyc(M_a^nest, K_b), even 4 <= a <= 16, 3 <= b <= 10, in our
    notation (k, l):
    k = 2: 2l for l = 3..10 (6, 8, ..., 20);
    k = 3: l = 3..7 give 9, 12, 15, 18, 21; l = 8: >= 24; l = 9: >= 26;
    k = 4: l = 3, 4, 5 give 12, 16, 20; l = 6: >= 23; l = 7: >= 26; l = 8: >= 28;
    k = 5: l = 3: 15; l = 4: >= 20; l = 5: >= 24; l = 6: >= 26;
    k = 6: l = 3: 18; l = 4: >= 23; l = 5: >= 25; l = 6: >= 27;
    k = 7: l = 3: >= 21; l = 4: >= 25; l = 5: >= 26;
    k = 8: l = 3: >= 23; l = 4: >= 27.
    Table 20, R_cyc(M_a^nest, P_b^mon) (our MP_l): k = 2: l + 1 for l = 3..20; k = 3:
    7, 10, ..., 25 for l = 3..9, >= 28 at l = 10; k = 4: 8, 11, 14, 17, 20, 23 for l = 3..8,
    >= 26, >= 29 at l = 9, 10; k = 5: 11, 16, 21 for l = 3, 4, 5, >= 23, >= 28 at l = 6, 7;
    k = 6: 12, 17 for l = 3, 4, >= 22, >= 26 at l = 5, 6; k = 7: 15, 22 for l = 3, 4, >= 25,
    >= 27 at l = 5, 6; k = 8: 16 at l = 3, >= 23, >= 26 at l = 4, 5. Conjecture 4.32 (stated
    with a = 2k as ab/2 - a/2 - b + 3 for 4 | a, ab/2 - a/2 + 1 otherwise) and Conjecture
    4.36 (R_cyc(M_a^nest, K_b) = ab/2) as in the Statement.
  - G. Kucheriya, J. Petr, J. Yan, "New results on cyclic and ordered Ramsey numbers",
    arXiv:2611.08375 (6 Nov 2026): R_cyc defined as above; Proposition 3.9 proves the lower
    bound of 4.32 (circulant colouring for odd k; an explicit near-circulant one for even k);
    the upper bound is open ("LB" in their Table 1). Theorem 4.1: for each fixed l >= 3
    there are arbitrarily large k with R_cyc(NM_2k, K_l) >= (l - 1 + sqrt(l - 1) + o(1))k >
    kl, so 4.36 is false; for l = 3 the necklace-folding construction of Csóka, Blázsik,
    Király and Lenger (cited there, not opened here) gives (2 + sqrt 2 + o(1))k. They write
    that this "raises the question of determining the true values", "for which we do not
    have a good guess". No small values or table for NM_2k versus K_l.
  - I. Damnjanović, D. Furmanov, J. A. Maccarello, J. Menet, "On the cyclic and dihedral
    Ramsey numbers of separated caterpillars and nested matchings", arXiv:2611.26896
    (2026): exact multicolour values for stars and nested matchings; nothing on NM_2k
    versus K_l or MP_l.
  - I. Damnjanović, I. Đorđević, "Computation of small reflective and dihedral Ramsey
    numbers", arXiv:2607.06817 (2026): Kissat computations (3 minutes per instance, order
    up to 30, no certificates); Corollary 2.5 there: R_dih = R_cyc when every graph is
    reflection-symmetric (true of NM_2k and K_l). No new cyclic values for NM_2k versus K_l
    or MP_l.
- **Searches (2026-12-14, refresh):** WebSearch "arXiv 2611.08375 Kucheriya Petr Yan cyclic
  ordered Ramsey numbers nested matching" and WebSearch "cyclic Ramsey number nested matching
  complete graph lower bound kl Conjecture 4.36 2026": only the papers above plus
  arXiv:2201.07637, arXiv:1808.04025, arXiv:1411.4058 (ordered, not cyclic, matchings), the
  survey arXiv:2502.02155 and an open-problem list arXiv:2511.02892 (titles only, not opened);
  nothing newer than the record on NM_2k versus K_l. Re-opened arXiv:2611.08375 (Proposition
  3.9 and its proof, Theorem 4.1, concluding remarks) and arXiv:2604.16188 (text around
  Conjecture 4.36): neither states a general lower bound R_cyc(NM_2k, K_l) >= kl; 3.9 is for
  MP_l only (RESULT.md, "A general lower bound").
- **Recheck (2026-12-17):** forward citations of arXiv:2604.16188 (OpenAlex) found the Zenodo record
  doi:10.5281/zenodo.24954490 (D. Stephen, v1.1.0, 2026-12-08): R_cyc(NM_2k, K_3) = 3k for k = 7..9
  (LRAT and Lean 4), k = 10 by SAT (LRAT only), and R_cyc(NM_2k, K_3) >= 3k for all k in Lean. So the
  l = 3 results here are reproductions. Re-read arXiv:2611.08375 Table 1: Conjecture 4.36 is false
  only for large k (Theorem 4.1); no small values are stated.
- **Refresh (2026-12-24; exact queries in `novelty.toml`):**
  - Conjecture 4.32 (monotone paths): public claimed proofs in the repositories
    ProofFactory/cyclic-ramsey-conjecture-4-32 (29 Nov 2026) and AlessandroTesi8/cyclic-ramsey-lean (22 Dec
    2026, Lean), and for k >= 3, l >= 5 in yukun-impa/papers (Dec 2026). None was checked here. S. Jung, Zenodo 25548745
    (first version 24788023), has the cases NM_4 for all l and MP_3 for all k; Bai, Zenodo 25332343,
    has NM_6 for all l.
  - Conjecture 4.36 (K_l): nothing found on l >= 4 beyond Table 28 of arXiv:2604.16188 and Theorem 4.1 of
    arXiv:2611.08375. Explicit pairs (k, l) with a value above kl are in ../cyclic_ramsey_nested_words.
  - Could not be read from here: Google Scholar and zbMATH (human checks), the OEIS search page (refused).
  - By Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here): Google Scholar, the four works citing
    arXiv:2604.16188 and the one citing arXiv:2611.08375, and keyword searches; zbMATH; GitHub; Zenodo. Nothing on the six cells
    beyond Table 28, whose lower bounds it read as 20, 23, 21, 23, 24, 25 in the order of the verdict below.
- **What is known (2026-12-24):** Table 28 (Kissat, no certificates); l = 3 for k <= 10 (Stephen); 4.32, by
  claimed proofs; 4.36 is false for large k (Theorem 4.1 of arXiv:2611.08375), and already at (k, l) = (18, 10)
  by an explicit word in ../cyclic_ramsey_nested_words.
- **Verdict:** no earlier source was found for six cells with l >= 4, but the search has gaps (`novelty.toml`): (k, l) = (5, 4), (4, 6), (3, 8), (6, 4), (5, 5), (7, 4).
  Each is the exact value kl. The lower bound kl is elementary; the content is the upper bound, a finite SAT
  computation with a checked proof. The l = 3 cells and the two monotone-path cells are reproductions.

## Target screen

- **Why this target:** a question the Nov 2026 paper asks explicitly, with finite SAT
  instances (N about kl, so N <= 30 covers k, l <= 5).
- **Best known and the gap:** 4.32: lower bound proved, upper bound open beyond whatever
  arXiv:2604.16188 computed. 4.36: false asymptotically, no small counterexample stated.
- **What would count:** an exact value (colouring of K_(R-1)^cyc checked by enumeration plus
  an UNSAT proof with an independently checked certificate) for any (k, l) not already in
  arXiv:2604.16188's tables; the smallest counterexample to 4.36; or an upper bound
  confirming 4.32 for a new (k, l). Partial: lower-bound colourings, or UNSAT as computational
  evidence.
- **First attack:** read the cyclic tables of arXiv:2604.16188 to list the entries it left
  open, then SAT with symmetry breaking for the dihedral group of the N-gon (rotations and
  reflections map nested matchings, monotone paths and cliques to themselves).
- **Risk:** Kucheriya, Petr and Yan, and the authors of arXiv:2604.16188, are active on this;
  small cases may already be in their tables.

## Plan

search.py enumerates the copies (nested chord sets and target patterns on the N-gon), builds
the CNF and writes a colouring or a CNF with LRAT proof. verify.py checks a colouring by
enumerating every 2k-subset and l-subset of the N-gon with integers, independently of the
CNF builder.
