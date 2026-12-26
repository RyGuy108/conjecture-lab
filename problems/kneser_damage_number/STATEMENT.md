# Damage number of Kneser graphs KG(n, k)

- **Field:** graph theory (pursuit games on graphs)
- **Source:** P. Gledel, W. B. Kinnersley, B. Patkós, M. Stojaković, "On the damage number of graphs", arXiv:2608.15226v1 (15 Aug 2026), Section 5, p. 24, unnumbered:
  "Determining dmg(KG(n, k)) is a natural open problem."
- **Added:** 2026-12-26

## Statement

k >= 2 and n >= 2k+1 are integers. KG(n, k) has the k-subsets of an n-set as vertices, two of them adjacent if they are disjoint. The game has one cop and one robber, who see everything. The cop
chooses a vertex, then the robber does. In each round the cop moves to a neighbour or stays, then the robber does the same. The cop catches the robber by being on the same vertex, and the game is then over.
A vertex is damaged if the robber is on it at the end of a round (or after choosing the start) and is not caught in the next cop move. dmg(G) is the number of damaged vertices when the cop plays to make it small and the robber to make it large.

**Target.** dmg(KG(n, k)) = 2 C(n-2, k-1) for all k >= 2 and n >= 2k+2 (PROOF.md, Theorem A). For n = 2k+1 the same number is an upper bound, and C(2k+1, k)/2 is a lower bound (Theorem B). There is no Lean statement.

## Literature check

- **Searches** (all 2026-12-26):
  - GitHub, `gh api search/code`: "2608.15226" (7 hits, all lists of papers or of open problems, no solution; chy4pro/automath lists the question as an open candidate); "damage number" Kneser (1 hit, unrelated); dmg Kneser robber; "damage number" "odd graph";
    KneserGraph damage cop: nothing.
  - alphaXiv discover_papers, damage number of graphs, cops and robber damage, Kneser graphs, newest first: the source paper and papers on other graph classes.
  - OpenAlex: "damage number" (10 works, none on Kneser graphs); Kneser graph with cops and robbers (none relevant).
  - Web search, several wordings with "damage number", "Kneser graph", "odd graph", "cops and robbers", 2026: no solution.
  - By Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here): the source, A. Porter's thesis, arXiv:2312.06370 and arXiv:2004.08718, and a search for the formula. It found no statement of the value for general n and k. Its report does not list the queries.
  - Not searched, as far as is known: Google Scholar, MathSciNet, zbMATH, OEIS, House of Graphs, the arXiv listing of the last twelve months in full, Leaps in Bounds, zerothesis.com, the trackers of machine-found results; Zenodo and DataCite could not be reached from the machine used.
- **Sources:**
  - arXiv:2608.15226v1, opened 2026-12-26, read in full. Section 5 shows C(2k-1, k-1) <= dmg(KG(2k+1, k)) <= 2 C(2k-1, k-1). It does not mention the Petersen graph; an earlier version of this file said so by mistake. "We could not close the gap between the lower and upper bounds."
  - D. Cox, A. Sanaei, "The damage number of a graph", Australas. J. Combin. 75(1) (2019), 1-16, https://ajc-new.maths.uq.edu.au/pdf/75/ajc_v75_p001.pdf, opened 2026-12-26 as extracted text. It introduces the parameter.
    Theorem 4.2, p. 12: the Petersen graph has damage number 5. Theorem 2.9, p. 4: dmg(G) <= |V(G)| - Δ(G) - 1, by a cop who never moves; for KG(n, 2) this is 2(n-2), so the upper bound of Theorem A for k = 2 is theirs.
    Theorem 4.3, p. 13, on strongly regular graphs gives dmg(KG(n, 2)) >= n-2, half the value. Kneser graphs are not named.
  - arXiv:2612.06931, opened 2026-12-26 in part: on cop-win graphs, nothing on Kneser graphs.
  - Read by the browser agent only: A. Porter, "Exploring the Damage Number of a Graph", thesis, Mount Allison University 2022, p. 22, Theorem 1.16, gives damage number 5 for the Petersen graph and credits Cox and Sanaei (2019). arXiv:2312.06370 and
    arXiv:2004.08718 are on degrees in induced subgraphs of Kneser graphs.
- **What is known:** the two bounds above for n = 2k+1, from the source paper; the value 5 for the Petersen graph and n-2 <= dmg(KG(n, 2)) <= 2(n-2) for n >= 6, from the theorems of Cox and Sanaei (2019).
  Nothing for k >= 3 and n >= 2k+2 was found.
- **Known results that PROOF.md uses:**
  - Pfaff-Saalschütz sum (Lemma 4): 3F2(a, b, -t; c, 1+a+b-c-t; 1) = (c-a)_t (c-b)_t / ((c)_t (c-a-b)_t) with rising factorials, t >= 0 an integer. MathWorld, "Saalschütz's Theorem", equation (1),
    https://mathworld.wolfram.com/SaalschuetzsTheorem.html, opened 2026-12-26; it cites W. N. Bailey, Generalised Hypergeometric Series (1935), p. 9, not opened here.
  - Irreducibility of the Specht modules and Young's rule (section 5): D. Ellis, E. Friedgut, H. Pilpel, "Intersecting families of permutations", arXiv:1011.3342v2, Theorems 14 and 15, pp. 17 and 18, opened 2026-12-26; they follow
    B. E. Sagan, The Symmetric Group, not opened here. The rule is stated for a partition; (m-1, k, 1) is one, since m-1 >= k+1.
  - The eigenvalues of Kneser graphs and the bound for the edges that leave a set (section 8): short proofs are in RESULT.md, "Notes on PROOF.md".
- **Verdict:** stated as open in August 2026. This folder adds a written proof of the value for all n >= 2k+2 and a lower bound for n = 2k+1 that is (2k+1)/(2k+2) times the upper one. Reviewed for correctness by account D on another model (RESULT.md, Review), not read by a person, and not found elsewhere in the places listed.

## Target screen

- **Why this target:** a question posed by name in a recent paper, with a simple conjectured answer that small cases confirm.
- **Best known and the gap:** a factor 2 between the bounds for n = 2k+1, nothing stated for larger n.
- **What would count:** the value for all n >= 2k+2 (full, together with n = 2k+1); the value for k = 2, or for each k and large n (partial).
- **First attack:** a strategy that keeps the cop at distance 2 for the upper bound. For the lower bound, look at the vertices the robber can visit after the damage has stopped growing; they form a family with a simple closure property,
  and a semidefinite bound of Lovász-Schrijver type uses it.

## Plan

search.py writes the values, verify.py recomputes them from the game for small n: exhaustive search over closed families for the lower bound, the cop's strategy for the upper bound. The semidefinite program for small (n, k) shows which
matrices to use; then the entries are found in closed form for all n and k (certificate.py), and check_lemmas.py compares every formula with the definitions.
