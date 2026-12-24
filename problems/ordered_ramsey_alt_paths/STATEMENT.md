# Small ordered Ramsey numbers of cliques and monotone cycles versus alternating paths

- **Field:** math (Ramsey theory, ordered graphs)
- **Source:** N. Bašić, I. Damnjanović, D. Stevanović, I. Stošić, "Some results on small
  ordered and cyclic Ramsey numbers", arXiv:2604.16188 (Apr 2026), Conjectures 4.13 and 4.22
  and Tables 9 and 15.
- **Added:** 2026-12-13

## Statement

An ordered graph is a graph on [n] = {1, ..., n} with its vertex order. For ordered graphs G
and H, R_ord(G, H) is the least N such that every red/blue colouring of the edges of K_N on
[N] has a red copy of G or a blue copy of H, where a copy of G is an increasing map
f: [n] -> [N] that sends every edge of G to an edge of that colour.

- K_a: the complete graph on [a].
- C_a^mon: the monotone cycle 1-2-...-a-1.
- P_b^alt: the alternating path on [b] that visits 1, b, 2, b - 1, 3, ..., so its edges are
  {i, b + 1 - i} for 1 <= i <= floor(b/2) and {b + 1 - i, i + 1} for 1 <= i <= floor((b-1)/2).

Conjecture 4.22 (Bašić et al.): R_ord(K_a, P_b^alt) = ceil((3ab - 5a)/2) - 2b + 5 for a >= 2,
b >= 3. Conjecture 4.13: R_ord(C_a^mon, P_b^alt) = ceil((a - 1/2)(b - 1)) for a >= 3, b >= 2.
(For a = 3 both give ceil(5(b - 1)/2), since C_3^mon = K_3.)

**Target, one entry at a time:** settle an entry that the source leaves as a lower bound only,
starting with R_ord(K_3, P_9^alt) (source: >= 20, conjectured 20) and R_ord(K_4, P_6^alt)
(>= 19, conjectured 19); then R_ord(K_3, P_10^alt) (>= 23, conjectured 23), R_ord(K_4,
P_7^alt) (>= 22, conjectured 23) and R_ord(K_4, P_8^alt) (>= 26, conjectured 27).

## Literature check

- **Searches (2026-12-13):**
  - WebSearch "arXiv 2026 SAT solver new exact values Ramsey-type numbers table unknown":
    found arXiv:2604.16188, arXiv:2603.09172 (AlphaEvolve classical Ramsey lower bounds, not
    ordered), arXiv:2509.03784 (multicolour Ramsey numbers, not ordered).
  - WebSearch "ordered Ramsey numbers alternating paths cliques conjecture 2026 SAT Kissat
    follow-up": found arXiv:2611.08375 (follow-up), arXiv:2502.02155 (survey, not opened),
    arXiv:2603.12358 (not opened).
  - WebSearch (2026-12-13, second pass) "Bašić Damnjanović Stevanović Stošić small ordered
    and cyclic Ramsey numbers arXiv 2604.16188": found the source again, arXiv:2611.08375,
    and two newer follow-ups by overlapping authors, arXiv:2607.06817 and arXiv:2611.26896
    (both opened, see below); neither gives an ordered value for these pairs.
  - Refresh 2026-12-14: WebSearch "ordered Ramsey number alternating path K_4 R_ord(K_4,
    P_6^alt) 19 conjecture 4.22", "arXiv December 2026 ordered Ramsey numbers alternating
    paths cliques new values" and "Kucheriya Petr Yan ordered Ramsey alternating path clique
    2026 SAT exact value": no source newer than arXiv:2611.08375 on these numbers. Opened
    arXiv:2603.12358 (abstract: bounds R_<(AP_n) <= (2 + sqrt(2)/2 + o(1))n for the
    alternating path against itself and its ordered Turan number; no clique-versus-path
    values) and arXiv:2511.04364 (Brosch, Lidicky, Miyasaki, Puges, Nov 2025: flag-algebra
    bounds for small canonical and ordered Ramsey numbers of graphs on at most 5 vertices; no
    clique-versus-alternating-path values). Re-read arXiv:2611.08375 (fetch summary): no value
    or bound for R_ord(K_4, P_6^alt), R_ord(K_4, P_8^alt) or R_ord(K_5, P_6^alt); Conjecture
    4.22 listed as open.
  - Not searched: OEIS (no sequence is involved), DataCite, GitHub, trackers of
    machine-found results, the survey arXiv:2502.02155.
- **Sources opened (2026-12-13, read through a fetch tool's summary; re-read the PDFs before
  any claim):**
  - Bašić, Damnjanović, Stevanović, Stošić, arXiv:2604.16188. Kissat-computed tables.
    Table 1 (from earlier work: Balko et al.; Kucheriya et al.; Poljak):
    R_ord(P_n^alt, P_n^alt) = 1, 2, 4, 7, 9, 12, 15, 17, 20, 23, 25, 28, 31 for n = 1..13.
    Table 15 (K_a vs P_b^alt, 3 <= a, b <= 8): row a = 3 is 5, 8, 10, 13, 15, 18 for
    b = 3..8; row a = 4 is 7, 11, 15, >= 19, >= 22, >= 26. Table 9 (C_a^mon vs P_b^alt,
    3 <= a, b <= 10): row a = 3 is 5, 8, 10, 13, 15, 18, >= 20, >= 23; the largest entry
    shown is >= 42 at a = 8, b = 7. States Conjectures 4.13 and 4.22 as above.
  - G. Kucheriya, J. Petr, J. Yan, "New results on cyclic and ordered Ramsey numbers",
    arXiv:2611.08375 (6 Nov 2026): confirms nine of the conjectures of arXiv:2604.16188 and
    disproves 4.36, but says Conjectures 4.13 and 4.22 stay open. Re-read 2026-12-13 (fetch
    summary of the PDF): Table 1 lists 4.13 and 4.22 as "Open"; the text says that for
    these conjectures "we do not even have general lower bound constructions that match the
    conjectured values"; no new value for any K_a or C_a^mon vs P_b^alt entry.
  - Source PDF re-read 2026-12-13 (fetch summary of arxiv.org/pdf/2604.16188): P_n^alt is
    the path with vertex sequence (0, n-1, 1, n-2, 2, ..., floor(n/2)) on {0, ..., n-1}
    (the same graph as above after shifting labels by one); Table 15 and Table 9 entries as
    above; computations by Kissat with one variable per edge and one clause per increasing
    vertex tuple, no symmetry breaking described.
  - I. Damnjanović, I. Đorđević, "Computation of small reflective and dihedral Ramsey
    numbers", arXiv:2607.06817 (opened 2026-12-13, fetch summary): R <= R_ref <= R_ord
    (Corollary 2.3); its Table 10 gives R_ref(P_b^alt, K_a), for example >= 18, >= 22,
    >= 25 for a = 4, b = 6, 7, 8, so no ordered bound beyond Table 15. Lists 4.13 and 4.22
    as conjectures only.
  - I. Damnjanović, D. Furmanov, J. A. Maccarello, J. Menet, "On the cyclic and dihedral
    Ramsey numbers of separated caterpillars and nested matchings", arXiv:2611.26896
    (opened 2026-12-13, fetch summary): cyclic and dihedral results only; does not mention
    Conjectures 4.13 or 4.22.
- **What is known:** the tables and the open status above.
- **Verdict:** open. Settling small entries is a finite check of two named open conjectures;
  an exact value matching the conjecture is evidence for it, a mismatch disproves it. As of
  2026-12-13 (rechecked 2026-12-14) no source found gives R_ord(K_3, P_9^alt) exactly or any K_4 vs P_7^alt bound
  above 22, so no earlier source was found for the results
  in RESULT.md in those searches (the recheck of 2026-12-19, below, found them posted earlier).

### Literature recheck 2026-12-19

D. Gerloski's GitHub repository DylanGerloski/ordered-ramsey-K3-P9alt (commits 19 and 28 Nov
2026) claims R_ord(K_3, P_9^alt) = 20, with 256 SAT cubes whose proofs were checked by
drat-trim, and gives a colouring of ordered K_22 showing R_ord(K_4, P_7^alt) >= 23; its README
says the note was sent to the first author of arXiv:2604.16188 on 25 Nov 2026. Q. Wu, Zenodo
doi:10.5281/zenodo.24854835 (5 Dec 2026), cites it and adds R_ord(K_3, P_10^alt) = 23. Both
entries here are therefore independent reproductions. Citation fix: the K_3 cell (b = 9) is in
Table 9 of arXiv:2604.16188, not Table 15, which covers 3 <= a, b <= 8.

## Target screen

- **Why this target:** two named 2026 conjectures with explicit open table entries, and
  small SAT instances (190 edge variables at N = 20).
- **Best known and the gap:** the >= entries above; no upper bounds stated for them.
- **What would count:** an exact value for any open entry (a lower-bound colouring checked
  by enumeration plus an UNSAT proof with an independently checked certificate). Partial: a
  new lower-bound colouring (for K_4 vs P_7^alt and P_8^alt the conjecture predicts one
  more than the table's bound, so a colouring of K_22 or K_26 is a real step), or UNSAT
  without a checked certificate, recorded as computational evidence.
- **First attack:** CNF with one variable per edge; cube-and-conquer on the colours of the
  edges at vertex 1. Note that reversing the order maps P_b^alt to the reverse alternating
  path, not to itself, so reversal is not a symmetry of these instances. Calibration probe
  (2026-12-13, plain CaDiCaL 1.9 through python-sat, no symmetry breaking, evidence only,
  script outside the repo): reproduces R_ord(K_3, P_7^alt) = 15 (UNSAT at N = 15 in 4 s) and
  R_ord(K_3, P_8^alt) = 18 (UNSAT at N = 18 in 232 s); K_3 vs P_9^alt is SAT at N = 19 in
  under a second; N = 20 was stopped unfinished after about 22 minutes.
- **Risk:** Kucheriya, Petr and Yan are actively working on these conjectures; the
  instances grow fast (each open entry may need hours).

## Plan

search.py builds the CNF, runs the solver, and writes either a colouring (a list of red
edges) or the CNF and its LRAT proof location. verify.py checks a colouring by enumerating
every a-subset (red K_a) and every b-subset (blue P_b^alt) of [N] with integers; for UNSAT
it checks that the recorded CNF is exactly the instance and runs an LRAT checker independent
of the solver.
