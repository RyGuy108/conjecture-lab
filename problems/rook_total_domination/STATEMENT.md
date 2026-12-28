# Total k-domination of the rook's graph

- **Field:** graph theory (domination)
- **Source:** W. Carballosa, J. Wisby, "Total k-domination in Cartesian product of complete graphs", arXiv:2001.07850v4 (10 May 2022), Discrete Appl. Math. (2023), doi:10.1016/j.dam.2023.04.008, p. 19 of the preprint:
  "Open Problem 1. Find a closed formula for gamma_kt(Kn [] Km) for every even number k >= 2. Open Problem 2. Find a closed formula for gamma_kt(Kn [] Kn), or lim gamma_kt(Kn [] Kn)/n for every odd number k >= 3."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the copies searched

## Statement

gamma_kt(G) is the least size of a set S of vertices of G such that every vertex, in S or not, has at least k neighbours in S. The vertices of K_n [] K_m are the cells of an n x m board, and two cells are adjacent if they share a row or a column. In chess words: the fewest rooks such that each cell is attacked by at
least k of them, where rooks do not block each other.

**Target.** A formula for gamma_kt(K_n [] K_m) for every k >= 2, and the limit of gamma_kt(K_n [] K_n)/n for odd k.

The formula of this folder is f(n, m, k): the minimum over a = 0, ..., k, with b = k - a, of the least integer T with T >= an, T >= bm and T + a floor((T - an)/2) + b floor((T - bm)/2) >= an + bm. The Lean statement is described below.

## The Lean statement (added 2026-12-28)

`ConjectureLab/Challenges/RookTotalDomination.lean` states Theorems A and C of PROOF.md in Lean 4 as `Claim`. It was written from the source's definitions (p. 1 and 2 of the preprint) and, for the formula f, from the paragraph above, and frozen before any Lean proof. Mathlib has simple graphs, complete graphs and the Cartesian product, but no dominating sets of graphs, so the file defines these itself:

| Lean | What it is | Why it is the statement above |
| --- | --- | --- |
| `V`, `G` | a type `V` and a simple graph `G` on it (Mathlib's `SimpleGraph V`) | the graph G = (V, E) of the source; the boards below are finite |
| `IsTotalDominating G k S` | `S` is a finite set of vertices, and for every vertex v the number of vertices w with w in S and w adjacent to v is at least k | the source, p. 1: "total k-dominating if every vertex in V is adjacent to at least k vertices in S". A vertex is not adjacent to itself, so a cell of S does not count for itself: "no rook dominated the square where it is placed" (Problem 1, p. 2) |
| `gammaT G k` | the infimum of the set of numbers t for which some total k-dominating set has exactly t elements | gamma_kt(G), "the minimum cardinality of a total k-dominating set". A non-empty set of natural numbers has a least element, and the infimum is it. If there is no such set (a 1 x 1 board with k = 1), the source does not define gamma_kt, and Lean's infimum of the empty set is 0; both parts of `Claim` are stated so that this value is never used |
| `rook n m` | Mathlib's Cartesian product of the complete graphs on `Fin n` and on `Fin m`: (i, j) and (i', j') are adjacent exactly if i ≠ i' and j = j', or i = i' and j ≠ j' (`boxProd_adj`) | K_n [] K_m with the source's definition of the Cartesian product (p. 1): the cells of a board with n rows and m columns, adjacent if they share a row or a column |
| `Admissible n m a b T` | a n ≤ T, b m ≤ T and a n + b m ≤ T + a ((T - a n) / 2) + b ((T - b m) / 2), with the division of natural numbers, which rounds down | the three conditions on T in the paragraph above. Lean's subtraction of natural numbers gives 0 where the ordinary one is negative; under the first two conditions that does not happen |
| `fPart n m k a` | the infimum of the set of T with `Admissible n m a (k - a) T` | "the least integer T with ..." for this a and b = k - a. T = an + bm satisfies the conditions, so the set is not empty |
| `f n m k` | the infimum of `fPart n m k a` over a in `Fin (k + 1)`, that is a = 0, ..., k | f(n, m, k), the minimum over a = 0, ..., k |
| `Claim`, first part | for all n, m, k: if some `S` is total k-dominating in `rook n m`, then `f n m k ≤ gammaT (rook n m) k` | Theorem A of PROOF.md: "gamma_kt(K_n [] K_m) >= f(n, m, k) for all n, m, k for which a total k-dominating set exists". PROOF.md has k, n, m >= 1 throughout; the Lean statement also covers the trivial cases with a 0 |
| `Claim`, second part | for all n, m, k with 2 ≤ n, k ≤ m and (2k + 1) n ≤ 3m: some total k-dominating set of `rook n m` has exactly k n elements, `gammaT (rook n m) k = k * n`, and `f n m k = k * n` | Theorem C of PROOF.md: "If n >= 2, m >= k and m >= (2k + 1)n/3, then gamma_kt(K_n [] K_m) = f(n, m, k) = kn". The set with kn cells is said separately so that the equation cannot hold through the value 0 for "no set" |

`Claim` leaves out Theorem B (gamma_kt = f for k >= 2 and m >= n >= 6k + 12) and Corollary D (the limit of gamma_kt(K_n [] K_n)/n), and with them Lemma 1 and the finite check of section 4. Lemma 1 takes its 0/1 matrix from a network flow with integral bounds, and Mathlib v4.36.0 has no network flows and no theorem on integral flows (searched 2026-12-28; it has totally unimodular matrices only as a definition with a few lemmas). An explicit matrix in place of the flow would need row and column sums rounded together in three blocks; that was not attempted. So the Lean statement contains the lower bound on every board and the equality on long boards, and not the equality on large boards that answers the source's questions.

The definitions were tested before the freeze: `lean_definitions_check.py` writes them out in Python and compares what they give with the source (the rook wording of Problem 1 on all boards up to 4 x 4 and three more for k = 1, ..., 4, the values on p. 6 and in Propositions 2.9 and 3.1, the bounds of Lemma 2.1, Theorems 2.6 and 2.7 and Proposition 4.1), and the formula f with a second program for all n, m < 14 and k < 7 and with the four values printed in PROOF.md: 159 comparisons, 0 failures, 2 s. Three wrong variants (a cell counts for itself; rows only; rounding up in the third condition) fail 52, 77 and 332 comparisons (`--mutant=closed`, `--mutant=king`, `--mutant=ceil`).

## Literature check

- **Searches** (2026-12-26 and 2026-12-27):
  - `conjecture-lab prior` in the 26 repositories of prior-repos.toml, fetched the same day (one, lefttosolve2/open-math-agents, could not be updated; its earlier copy was searched): arXiv number, "total k-domination", "rook's graph": nothing on the question.
  - GitHub code search: the arXiv number, "tuple total domination" with rook, "total k-domination": nothing.
  - OpenAlex: 8 works citing the source, by title; full-text search for "tuple total domination" with "rook's graph" (11 hits, by title and abstract). Web search, several wordings.
  - Not searched: Google Scholar, MathSciNet, zbMATH. Zenodo and DataCite could not be reached from the machine used.
- **Sources:**
  - The source, preprint v4, opened 2026-12-26, read in full.
  - A. P. Kazemi, B. Pahlavsay, R. J. Stones, arXiv:1509.08208 (Filomat 32 (2018)): the values for k = 2 and all n, m; opened, the statements read. The source does not cite it.
  - B. Pahlavsay, E. Palezzato, M. Torielli, arXiv:1807.08104v1 (Discuss. Math. Graph Theory 42 (2022)): the values for k = 3; opened, the statements read. The journal version was not read. The source does not cite it.
  - P. Burchett (2025), Utilitas Math. 124: queens and bishops, searched as text.
  - **Not read:** Burchett, Lane, Lachniet, Congr. Numer. 199 (2009) 187-204, and Burchett, Congr. Numer. 209 (2011) 179-187, on k-domination and similar conditions on the square rook's graph.
- **What is known:** k = 2 and k = 3 for all boards (the two papers above). For even k the value for n = m = p(k + 2) and the limit (source, Proposition 2.12 and Theorem 2.15). gamma_kt <= kn for k <= n <= m.
- **Verdict:** open in the source for general k. This folder adds a formula that is a lower bound on every board and exact for m >= n >= 6k + 12, by a written proof.

## Target screen

- **Why this target:** two open problems of a published paper, with a small, concrete object.
- **Best known and the gap:** k = 2, 3 and special square boards for even k.
- **What would count:** a formula for all large boards; one for all boards; the limit for odd k.
- **First attack:** split rows and columns into those with few rooks and those with many, and count.

## Plan

verify.py checks explicit sets and, for k <= 20, the finitely many boards between n = 2k + 2 and the range of the theorem. check_lemmas.py compares the formula with exhaustive search on small boards.
