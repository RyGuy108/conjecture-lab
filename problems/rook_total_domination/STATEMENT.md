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

The formula of this folder is f(n, m, k): the minimum over a = 0, ..., k, with b = k - a, of the least integer T with T >= an, T >= bm and T + a floor((T - an)/2) + b floor((T - bm)/2) >= an + bm. There is no Lean statement.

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
