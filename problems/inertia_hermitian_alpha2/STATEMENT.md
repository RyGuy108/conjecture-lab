# Least order of a graph with independence number 2 whose inertia bound is attained by no Hermitian weight matrix

- **Field:** spectral graph theory
- **Source:** Zhengbo Chen and Xiao-Dong Zhang, "The Order of the Inertia Bound for Random Graphs", arXiv:2611.27000v1 (20 November 2026): Question 1.3 (page 2, "For which classes of graphs does the equality
  n_{>=0}(G) = alpha(G) hold for every graph G in the class?") and Section 4.2.1 (graphs with independence number two, pages 15 and 16). The question of the least order is our wording; the source does not ask it.
- **Added:** 2026-12-26

## Statement

Graphs are finite and simple; alpha(G) is the independence number. A *Hermitian weight matrix* of a graph G on n vertices is a complex Hermitian n x n matrix W with zero diagonal and W_ij = 0 for every non-edge ij
(an edge may have weight 0). nn(W) is the number of eigenvalues of W that are >= 0, with multiplicity, and nn(G) is the least nn(W) over all Hermitian weight matrices of G (the source writes n_{>=0}(G)).
The inertia bound is alpha(G) <= nn(G). G *attains* the bound if nn(G) = alpha(G).

**Question.** What is the least n such that some graph G on n vertices with alpha(G) = 2 has nn(G) >= 3?

**Target.** n = 15: every graph with independence number 2 on at most 14 vertices attains the bound, and the complement of the Clebsch graph with one vertex removed does not. The Clebsch graph is the
graph on the 16 vectors of F_2^4 in which x and y are adjacent when x + y is one of 1000, 0100, 0010, 0001, 1111; its automorphism group is transitive on vertices, so "one vertex removed" names one graph.
"The least order is 15 or 16" is the result if the graph on 15 vertices cannot be settled.

Graphs with alpha = 1 are complete and attain the bound (W = J - I has one eigenvalue >= 0), so only alpha = 2 is in question; the empty graph on 2 vertices has alpha = 2 = nn.

No Lean challenge: the claims are finite certificates and a written proof (PROOF.md).

## Literature check

- **Searches (2026-12-26, before any computation or proof).**
  - `uv run conjecture-lab prior inertia_bound_order11 --term "inertia bound" --no-fetch` (24 of 26 repositories of other AI projects): the words occur in six repositories, all on other questions (Witsenhausen's
    bound for biclique partitions, inertia of cubic graphs, strong powers of odd cycles). `conjecture-lab new` for this folder searched 25 of 26 repositories for the source: 0 matches. Not searched:
    eliottcassidy2000/math (no copy could be made).
  - GitHub code search "2611.27000": this repository; two paper feeds; AccelerateHumanity/open-math-swarm `cloud/batches/h006.json` (a list entry); Mira-Cult/math
    `notes/combinatorics/shannon-capacity/references.md`. The last was opened, with the first lines of `manuscripts/inertia.md` and `manuscripts/weighted-inertia.md`: they treat the inertia bound on strong
    powers of odd cycles and cite Lemmas 2.1 and 2.2 of the source; nothing on independence number 2 or on small graphs. GitHub code search "Clebsch inertia bound Hermitian": nothing.
  - alphaXiv, by recency: "smallest graph with independence number 2 whose Hermitian inertia bound is not tight; complement of Clebsch graph inertia bound": the source, arXiv:2505.07305, 1609.02826,
    2312.04925, 2605.00524, 2611.24865, 2606.01761, 2502.05031 (two-distinct-eigenvalue matrices of triangle-free strongly regular graphs, another question), and papers on other properties of graphs with independence number 2.
  - Web search (TinyFish): `inertia bound not tight "independence number 2" OR "independence number two" Hermitian "Clebsch" complement triangle-free smallest order`, and, restricted to zenodo.org and
    arxiv.org, `inertia bound Hermitian independence number two smallest counterexample 15 vertices OR 16 vertices`: the same papers; no data set and no statement about 15 or 16 vertices.
  - OpenAlex, works citing the source: none.
  - Not searched: Google Scholar, MathSciNet, zbMATH, Zenodo's own search. The published version of arXiv:2505.07305 (Bull. Lond. Math. Soc. 57, 2025) was not compared with the arXiv version.
- **Sources.**
  - Z. Chen and X.-D. Zhang, arXiv:2611.27000v1, 2026. Read in full on 2026-12-26.
  - Q. Tang, S. Zhang and C. Elphick, "Inertia, Independence and Expanders", arXiv:2505.07305v2, 2025 (Bull. Lond. Math. Soc. 57 (2025), 4076-4095, as cited by Chen and Zhang). Read on 2026-12-26.
  - P. Wocjan and C. Elphick, "An inertial upper bound for the quantum independence number of a graph", arXiv:1808.10820v4, 2018. Read on 2026-12-26.
  - House of Graphs, "Maximal triangle-free graphs", https://houseofgraphs.org/meta-directory/maximal-triangle-free, read on 2026-12-26: the numbers of maximal triangle-free graphs on 3 to 24 vertices
    (1, 2, 3, 4, 6, 10, 16, 31, 61, 147, 392, 1274, 5036, 25617 for 3 to 16 vertices), "independently confirmed by MTF and triangleramsey". Its references (Brandt, Brinkmann and Harmuth 1998; Brinkmann, Goedgebeur
    and Schlage-Puchta 2012; Goedgebeur 2020) are that page's citations and were not opened. The graph lists offered there were not downloaded.
  - `problems/inertia_bound_order11` of this repository (real weights; its item 3: every graph on at most 11 vertices attains the bound with a Hermitian weight matrix). OEIS A216783 is cited there.
  - J. Sinkovic, arXiv:1609.02826, and M. Kwan and Y. Wigderson, arXiv:2312.04925: not opened for this folder; what is said about them below is Chen and Zhang's account.
- **What is known.**
  - Perfect graphs attain the bound (Chen and Zhang, after Question 1.3).
  - For independence number 2 the gap is unbounded: nn(G) = Omega(n^(1/9)) for suitable G on n vertices (Tang, Zhang and Elphick, Theorem 1.2), improved to Omega(n^(1/3)) (Chen and Zhang, Theorem 1.6). Both use
    Alon's triangle-free graphs on 2^(3k) vertices; no small example is given.
  - Chen and Zhang, Theorem 4.1: if the complement of G has a spanning d-regular subgraph with eigenvalues d = lambda_1 >= lambda_2 >= ... >= lambda_n, 0 < d < n - 1, then nn(G) >= (d - lambda_n)/(lambda_2 - lambda_n).
    For the Clebsch graph (5, 1, -3) the right side is exactly 2, so the theorem as stated does not decide its complement. Their proof gives a strict inequality when lambda_2 > 0; this is used in PROOF.md.
  - Wocjan and Elphick, Section 7: the Clebsch graph itself (alpha = 5) attains the bound with its adjacency matrix. Its complement is not treated.
  - Real weights fail earlier: order 11 (`problems/inertia_bound_order11`; Sinkovic's first example was the Paley graph on 17 vertices, by Chen and Zhang's account).
  - No statement was found about the least order for independence number 2, about graphs on 12 to 16 vertices with Hermitian weights, or about the complement of the Clebsch graph.
- **Verdict.** Open as far as this search goes; the search is incomplete (see "Not searched"). This problem adds a check of a finite special case: exact weight matrices for every order up to 14, and what can be
  shown for 15 and 16 vertices. Nothing here is called new.

## Target screen

- **Why this target:** a finite case of Question 1.3 of the source (the class "independence number 2, at most n vertices"); it continues `problems/inertia_bound_order11` from real to Hermitian weights. Obscure and small.
- **Best known and the gap:** Hermitian weights: all graphs on at most 11 vertices attain the bound (this repository). The first proved failure with independence number 2 that follows from the literature is far
  larger. The gap is every order from 12 on.
- **What would count:** the least order (full). Partial: every graph up to some order attains the bound, with exact matrices; one explicit graph that does not, with a proof; "15 or 16".
- **First attack:** an edge can get weight 0, so only the graphs in which every edge is needed for alpha = 2 need a matrix: the complements of the maximal triangle-free graphs (1274 on 14 vertices). For each, look for
  W = Z Z* - Y with Z an n x 2 matrix and Y positive definite; such a W has at most 2 eigenvalues >= 0, and positive definiteness can be checked with integers.

## Plan

- `search.py`: generate the maximal triangle-free graphs up to 14 vertices (each on n + 1 vertices comes from one on n vertices); for each complement find Z and Y in floating point, round to Gaussian integers and
  test exactly; write `result.json`.
- `verify.py`: independent code. Regenerate the lists, compare with the record up to isomorphism, and test for each recorded matrix, with integers only, that W is a Hermitian weight matrix and Z Z* - W is positive definite.
- PROOF.md: why the certificate works; the reduction to the edge-minimal graphs; the complement of the Clebsch graph (16 vertices) by the argument of Chen and Zhang with the strict inequality; `check_lemmas.py` for each step.
- Order 15: numerical search on all 5036 edge-minimal graphs; a proof for the Clebsch complement minus a vertex if one can be found. A counterexample to the target would be an exact matrix for that graph.
- No Lean statement.
