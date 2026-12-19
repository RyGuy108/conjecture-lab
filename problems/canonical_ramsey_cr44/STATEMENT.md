# Unordered canonical Ramsey number CR(4,4): lower bound

- **Field:** math
- **Source:** D. Brosch, B. Lidický, S. Miyasaki, D. Puges, "Lower and Upper Bounds for Small
  Canonical and Ordered Ramsey Numbers", arXiv:2511.04364 (2025), Definition 1.3 and Table 4;
  the notion is due to Richer (2000).
- **Added:** 2026-12-17

## Statement

An edge-colouring of K_m (any number of colours) is *orderable* if there is an ordering
v_1, ..., v_m of its vertices such that the colour of every edge v_i v_j with i < j depends only
on its lower end v_i, that is, χ(v_i v_j) = χ(v_i v_k) for all i < j < k (arXiv:2511.04364
Definition 1.2; same wording in arXiv:2409.11574 Definition 1.2). Monochromatic colourings are
orderable; the colours used by different lower ends need not differ. A colouring is *rainbow* if
all its edges have distinct colours.

The unordered canonical Ramsey number CR(s,t) is the least n such that every edge-colouring of
K_n, with any number of colours, contains an orderable K_s or a rainbow K_t
(arXiv:2511.04364 Definition 1.3). Here s = t = 4.

For a K_4 on {a,b,c,d}, orderable means: some vertex a has all three of its edges in one colour,
and in the triangle bcd some vertex b has its two edges bc, bd in one colour (the last edge cd is
free). Equivalently: some vertex is a monochromatic star in the K_4 and the opposite triangle is
not rainbow. Rainbow means the six edges have six distinct colours.

Task: explicit edge-colourings of K_n with no orderable K_4 and no rainbow K_4, for n as large as
possible; each shows CR(4,4) >= n + 1. No Lean challenge.

## Literature check

- **Searches (2026-12-17):** arXiv abs and HTML pages of 2511.04364 (opened); arXiv:2409.11574
  abs and PDF (opened); web search `"canonical Ramsey" "CR(4,4)" orderable rainbow K4 lower bound`
  (found 2511.04364, an Emergent Mind topic page, 2409.11574, 2410.08644, nothing newer giving a
  CR(4,4) bound); web search `arXiv 2026 "unordered canonical Ramsey" OR "unordered Erdős-Rado"
  numbers` (found arXiv:2608.22350 and 2610.03358, both opened, see below); web search
  `"CR(4,4)" canonical Ramsey "37" OR "36" OR "38" orderable rainbow coloring K_36` (nothing
  beyond the papers listed); DataCite API `query=canonical Ramsey` (14 records, all 2026 Zenodo
  deposits on other problems; none on CR(s,t) or orderable colourings); GitHub repository search
  `canonical ramsey`, `canonical-ramsey`, `erdos rado canonical`, `unordered canonical ramsey`,
  `orderable coloring` (nothing relevant); GitHub code search `unordered canonical Ramsey` (only
  arXiv RSS mirrors and a generic report), `orderable K4` (nothing), `CR(4,4)` (unrelated code),
  `canonical Ramsey number` (Lean files for Erdős problem 190 and formal-papers on the ordered
  Erdős–Rado theorem; nothing on CR(4,4)); Leaps in Bounds registry
  (daniel-munro/leaps-in-bounds) code search `canonical ramsey` (nothing) and `rainbow` (two
  unrelated geometry files); V3R1T4S target bank (elder-plinius/V3R1T4S, sfbmtud/V3R1T4S-B)
  code search `canonical` and `rainbow` (nothing relevant). arXiv listing pages and DataCite's
  own host could not be reached directly from this machine; the DataCite query went through a
  web fetch.
- **Sources:** D. Brosch, B. Lidický, S. Miyasaki, D. Puges, arXiv:2511.04364 v1 (6 Nov 2025),
  abstract, definitions and Table 4 read 2026-12-17. I. Araujo, D. Peng, "On the off-diagonal
  unordered Erdős-Rado numbers", arXiv:2409.11574 v1 (2024; Electron. J. Combin. 32(2) P2.41),
  read 2026-12-17. X. Li, "Ramsey-type results for threshold graphs and beyond",
  arXiv:2608.22350 (2026), read 2026-12-17. S. Gvozdić, Z. Hunter, A. Milojević, B. Sudakov,
  "Sharp bounds for off-diagonal and tripartite canonical Ramsey numbers", arXiv:2610.03358
  (2026), read 2026-12-17. T. Jiang (2009) and A. Richer (2000) are repeated from the citations
  in 2409.11574 and 2511.04364; not opened.
- **What is known:** Table 4 of 2511.04364 gives CR(3,3) = 3, CR(3,4) = 7, CR(3,5) = 13,
  CR(4,3) = 6, CR(5,3) = 11, CR(6,3) = 26 and 26 <= CR(4,4) <= 45; the lower bound 26 is Richer's
  general bound (C(t,2) - 1)^{s-2} + 1 <= CR(s,t), and the upper bound 45 is theirs (flag
  algebras or integer programming). Li (2608.22350) determines CR(s,3) for all s; it says nothing
  about t = 4. Araujo and Peng prove CR(s,r) = O(r^3/log r)^{s-2} and attribute the matching
  lower bound Ω((r^3/log r)^{s-2}) to Jiang, who "extends the coloring from Babai for o = 3 to
  arbitrary o >= 4 via a blow-up coloring". Gvozdić et al. state CR(a,c) = Θ(c^3/ln c)^{a-2}
  and give no small values. We found no source stating a CR(4,4) lower bound above 26.
- **Verdict:** open. The blow-up behind Jiang's lower bound, applied to a 6-vertex CR(3,4)
  witness (a proper colouring of K_6 with no rainbow K_4), gives a 36-vertex colouring and so
  CR(4,4) >= 37, an improvement on the printed 26 that is a direct corollary of a known
  construction, not a new idea. A colouring on 37 or more vertices would be genuinely new.

### Literature recheck 2026-12-19

Araujo and Peng (arXiv:2409.11574, Electron. J. Combin. 32(2) P2.41), Claim 4.1, give ER(3,
l+1, r) >= (ER(3, l, r) - 1)(ER(3, 3, r) - 1) + 1, and the paper notes CR(l, r) >= ER(3, l, r).
With ER(3, 3, 4) = CR(3, 4) = 7 this gives CR(4, 4) >= 37 directly, so the bound here is a
corollary of their claim; the number 37 is not printed there. arXiv:2511.04364 is still v1 and
still prints 26. Nothing above 37 found.

## Target screen

- **Why this target:** the only non-exact entry of Table 4 in a recent paper, with a wide gap
  [26, 45]; an obscure small case.
- **Best known and the gap:** printed 26 <= CR(4,4) <= 45; the blow-up gives 37 <= CR(4,4)
  without new ideas.
- **What would count:** an explicit colouring of K_37 or larger (CR(4,4) >= 38), new against the
  literature; the 36-vertex blow-up recorded as an honestly labelled corollary.
- **First attack:** reproduce the 36-vertex blow-up; then search structured families
  (weighted blow-ups, Cayley colourings on groups of order 37 to 45) with SAT in a colour-blind
  encoding, and one-vertex extensions of 36-vertex witnesses.

## Plan

search.py builds colourings and records them as symmetric colour matrices in result.json.
verify.py re-checks each recorded matrix directly: for every 4-set it tries all 24 orderings
against the definition of orderable and counts distinct colours for rainbow. The C checker and
SAT models used in the search are search tools only.
