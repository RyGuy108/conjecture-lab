# Upper bounds for the smallest 5-chromatic graphs of girth 6 and 7 from LPS Ramanujan graphs

- **Field:** math (graph colouring, extremal graph theory)
- **Source:** G. Exoo and J. Goedgebeur, "Bounds for the smallest k-chromatic graphs of given
  girth", DMTCS 21:3 (2019) #9, arXiv:1805.06713, Table 1, where the cells n_6(5) and n_7(5)
  have lower bounds (33 and 66) and no upper bound.
- **Added:** 2026-12-18

## Statement

For integers k, g >= 3 let n_g(k) be the smallest number of vertices of a graph with chromatic
number k and girth at least g (Exoo-Goedgebeur's definition). Claim: n_6(5) <= 721,392 and
n_7(5) <= 6,004,380.

Since deleting a vertex lowers the chromatic number by at most one, a graph with chromatic
number >= 5 and girth >= g on N vertices contains an induced subgraph with chromatic number
exactly 5 and girth >= g on at most N vertices, so it suffices to exhibit graphs with chi >= 5.

Witnesses: the LPS Ramanujan graphs X^{41,113} (Cayley graph of PSL(2,113), 721,392 vertices,
42-regular, girth 6) and X^{37,229} (Cayley graph of PSL(2,229), 6,004,380 vertices, 38-regular,
girth 7). Generators: for each integer solution of a0^2 + a1^2 + a2^2 + a3^2 = p with a0 > 0 odd
and a1, a2, a3 even (there are p+1), the matrix [[a0 + a1 i, a2 + a3 i], [-a2 + a3 i, a0 - a1 i]]
mod q, where i^2 = -1 mod q, taken projectively.

No Lean challenge: the chromatic bound uses the LPS eigenvalue theorem, which is far beyond
what this repo can formalize.

## Literature check

- **Searches (2026-12-18):** alphaXiv semantic search for "smallest k-chromatic graphs of given
  girth", "Ramanujan graphs chromatic number girth Hoffman bound", "explicit small graphs with
  girth at least 6 and chromatic number at least 5" (found Exoo-Goedgebeur 2019; Rampone,
  arXiv:2608.23652, Aug 2026, on n_6(4); unit-distance papers arXiv:2611.10735, 2612.10125,
  2611.06269; nothing on n_6(5) or n_7(5)). Web search: "smallest 5-chromatic graph girth 6
  upper bound vertices"; "5-chromatic" "girth 6" smallest known graph order upper bound
  (extended); Ramanujan graph LPS chromatic number at least 5 girth explicit small (found the
  same papers and LPS lecture notes; no explicit numeric bound for these cells). GitHub
  repository search "k-chromatic girth": nothing. DataCite: not reachable from this machine
  (proxy refused). House of Graphs: not reachable earlier (re-evaluation-2026-12-18). Not
  searched: MathSciNet, zbMATH, Google Scholar citations of Exoo-Goedgebeur.
- **Sources (opened 2026-12-18 unless noted):** Exoo and Goedgebeur, DMTCS 21:3 (2019) #9,
  arXiv:1805.06713 (Table 1, Sections 1 and 3). P. Rampone, "Improved bounds for the smallest
  4-chromatic graph of girth six", arXiv:2608.23652 (abstract). A. Lubotzky, R. Phillips,
  P. Sarnak, "Ramanujan graphs", Combinatorica 8 (1988) 261-277 (not opened; theorem as stated
  in Davidoff, Sarnak, Valette, "Elementary number theory, group theory and Ramanujan graphs",
  LMS Student Texts 55, 2003, Ch. 4, also not opened; the construction and spectral bound were
  re-checked numerically on small cases here). A. J. Hoffman, "On eigenvalues and colorings of
  graphs", in Graph Theory and its Applications, Academic Press 1970, 79-91 (standard; not
  opened).
- **What is known:** n_6(5) >= 33 and n_7(5) >= 66 (Moore-type bounds, Exoo-Goedgebeur Lemma
  1 and 3), with no upper bound listed in their Table 1; they note that classical
  constructions (Descartes, Kelly-Kelly, Lovasz, Nesetril-Rodl and others) give graphs that
  are "extremely large", and that Descartes' construction already needs 352,735 vertices for
  k = 4, g = 6. LPS 1988 proved that X^{p,q} is a (p+1)-regular Ramanujan graph, non-bipartite when
  (p/q) = 1, with girth growing logarithmically in q; their paper also uses the eigenvalue bound to
  show the chromatic number of these graphs is large (recalled from the literature, not re-read
  here), so the bounds below are a numerical evaluation of known theory, not a new method.
- **Verdict:** partly settled: n_6(5) and n_7(5) are open, with lower bounds only. This problem
  records the first explicit numeric upper bounds that we found, as a direct consequence of
  LPS and Hoffman applied to the smallest suitable (p, q). It is not a new technique, only the
  first time (as far as checked) that the numbers were worked out for these cells.

### Recheck by account D, 2026-12-23

Sources opened by the reviewer (saved copies, 2026-12-23): Lubotzky, Phillips, Sarnak, Ramanujan
graphs, Combinatorica 8 (1988) 261-277, doi:10.1007/BF02126799 (scan with OCR text): hypotheses
"p and q unequal primes congruent to 1 mod 4", case (p/q) = 1 not bipartite on q(q^2-1)/2 vertices,
Theorem 4.1; Brouwer, Haemers, Spectra of Graphs, Theorem 3.6.2 (Hoffman's bound); Exoo, Goedgebeur,
arXiv:1805.06713v4, Table 1; Romero, Tuncel, arXiv:2212.05365v1, eq. (1.3): n(g, k) <= 9 g k^(6g+1),
credited to S. Marshall, Amer. Math. Monthly 115 (2008) 68-70. So the earlier entries "not opened"
for the LPS paper are replaced by this reading. Opened by the helper only: Hoory, Linial, Wigderson
(2006); Z. Stier's note on nonbipartite LPS graphs; Rampone, arXiv:2608.23652; Araujo-Pardo et al.
(2025). Not opened: Davidoff, Sarnak, Valette (2003); Marshall 2008; Hoffman 1970. Not searched:
House of Graphs, MathSciNet, zbMATH, Google Scholar.

Verdict: the bounds are a direct evaluation of known theory and are not the first numeric bounds
(a general formula is in print); no smaller explicit bound was found.

## Target screen

- **Why this target:** two empty cells of a well-known table of small extremal graphs; any
  finite explicit witness is a recordable improvement.
- **Best known and the gap:** no upper bound recorded; lower bounds 33 and 66.
- **What would count:** an explicit graph with chi >= 5 and girth >= 6 (or >= 7) and a check.
  Much smaller witnesses (hundreds of vertices, decided by SAT with a certificate) would be the
  real goal; this record is the first, large step.
- **First attack:** Hoffman's bound chi >= 1 + (p+1)/(2 sqrt p) for LPS graphs exceeds 4 once
  p >= 37; scan q for the smallest |PSL(2,q)| with girth >= g.

## Plan

search.py scans (p, q) and runs a full BFS on candidates (order, connectivity, exact girth).
verify.py rebuilds the generators independently and checks the LPS hypotheses, order, degree,
girth >= g (BFS ball from the identity, enough depth to see every shorter cycle), and the
integer inequality (p+1)^2 > 36p that turns Hoffman's bound into chi >= 5.
