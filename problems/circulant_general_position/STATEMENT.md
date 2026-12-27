# General position sets of the circulant digraphs Circ(n, {1, ..., d})

- **Field:** math (graph theory)
- **Source:** U. Chandran S.V., G. Di Stefano, G. Erskine, Haritha S., E. J. Thomas, J. Tuite, "The general position number of digraphs", arXiv:2604.15909v1 (17 April 2026), Section 3.1, p. 11, the sentence after Theorem 3.3: "Computation shows that the larger of the sets exhibited in Lemma 3.1 and Theorem 3.3 [...] is optimal for n ≤ 50 and d ≤ 15, and we conjecture that this holds for all n and d."
- **Added:** 2026-12-26

## Statement

n and d are integers with n > d >= 1. The digraph Circ(n, {1, ..., d}) has the vertices 0, ..., n − 1 (integers mod n) and an arc from x to x + c for every x and every c in {1, ..., d}. The distance d(u, v) is the number of arcs of a shortest directed
path from u to v. It is finite here, and d(u, v) and d(v, u) may differ.

A set S of vertices is **in general position** if for all distinct u, v in S no shortest directed path from u to v passes through a vertex of S other than u and v (Definition 2.1 of the source). Sets with at most two vertices always are. The
**general position number** gp is the size of a largest such set.

Write n = qd + r with 1 <= r <= d. Then q >= 1.

**Conjecture (source).** gp(Circ(n, {1, ..., d})) = max(r, floor(d/r) + 1).

In the source the residue is written differently: there 2 <= r <= d + 1 in Lemma 3.1, which gives the set {0, ..., r − 1}. For n ≡ a mod d with a >= 2, Theorem 3.3 gives a set of ceil((d + 1)/a) = floor(d/a) + 1 vertices. For n ≡ 1 mod d, Lemma 3.1 has d + 1 vertices, and so has the formula above
with r = 1. So the two statements are the same.

**Further statements of this folder** (PROOF.md):

- Theorem 1: which sets are in general position, by the residues mod d of the gaps between neighbouring elements.
- Theorem 3: the number of sets in general position of each size (the coefficients of the general position polynomial).
- Theorem 4: the sizes of the maximal sets, that is of those to which no vertex can be added, and the smallest of them, the lower general position number.

**Finite range.** All of this for every 1 <= d < n <= 22 by exhaustive computation (`verify.py`).

## The Lean statement (added 2026-12-27)

`ConjectureLab/Challenges/CirculantGeneralPosition.lean` states the conjecture in Lean 4 as `Claim`. It was written and frozen before any Lean proof. Mathlib has no directed distance and no general position sets, so the file defines everything itself:

| Lean | What it is | Why it is the statement above |
| --- | --- | --- |
| `ZMod n` | the integers mod n | the vertices 0, ..., n − 1 |
| `Arc n d x y` | y = x + c in `ZMod n` for some natural number c with 1 <= c <= d | the arcs from x to x + c, c in {1, ..., d} |
| `Walk n d k x y` | a directed walk with exactly k arcs from x to y: built from the empty walk by putting one arc in front | walks in the digraph |
| `dist n d x y` | the least k with `Walk n d k x y` | a walk with the least number of arcs repeats no vertex, so this is the number of arcs of a shortest directed path |
| `OnShortestPath n d u w v` | there are walks with i arcs from u to w and j arcs from w to v, with i + j = `dist n d u v` | the two walks together are a walk from u to v with the least number of arcs, so a shortest path through w; and a shortest path through w splits into two such walks |
| `IsGeneralPosition n d S` | for all u, v, w in the finite set S with u ≠ v, w ≠ u, w ≠ v: not `OnShortestPath n d u w v` | Definition 2.1 of the source; u and v range over all of S, so both directions are covered |
| `gp n d` | the supremum of the sizes of the finite sets in general position | the sizes are at most n, so this is the size of a largest one |
| `Claim` | for all natural numbers n, d, q, r with 1 <= d, d < n, n = q d + r, 1 <= r, r <= d: `gp n d = max r (d / r + 1)` | the conjecture, with r in 1..d as above; `d / r` is division of natural numbers, rounded down |

`Claim` is Theorem 2 of PROOF.md only. Theorems 1, 3 and 4 have no Lean statement.

## Literature check

- **Searches (2026-12-26):**
  - alphaXiv discover_papers, three queries: general position number of directed graphs and circulant digraphs since 2024; general position polynomial and lower general position number, any result for circulants; new papers since 2026-04-01 on general position, mutual visibility or geodesics in digraphs and circulant digraphs. Found the source, the survey below, arXiv:2401.05696, 2603.06930, 2306.09965, 2607.26844, 2611.29136, 2611.41282, 2612.00421 and others. By title and abstract none treats this family.
  - Web search, four queries with "general position", circulant digraph, Circ(n,{1,...,d}), conjecture, proof, Zenodo, and the names Tuite and Erskine: only the source and the survey.
  - OpenAlex: works on general position and digraphs or circulants (two results, one of them the source); works citing the source (one, the survey).
  - GitHub code search: "2604.15909" (47 files; the paths of the first 30 were seen), "2604.15909 circulant" (7), "2604.15909 conjecture" (35, the paths of the first 40 results), "general position" with circulant (87 to 109, first 30), "general position number" with digraph (54, first 30); repository search "general position digraph" (one: Kautz digraphs, Dingmao-wx/kautz-general-position) and "general position circulant" (none); issues and pull requests. C. Davis's repository 1337isnot1337/solved-conjectures has four results on other questions of the same paper
    (oriented trees, permutation digraphs, the lower oriented number, the spectrum) and none on circulants. eliottcassidy2000/math, results/general_position_moore_design_and_pollock_separator_20261127, has the value 9 for (n, d) = (17, 8), which is a case of Theorem 3.2 of the source.
  - By Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here): Theorem 3.3 of the source and the text after its proof, which reports the bound optimal for n <= 50, d <= 15 by computer; GitHub. No general proof found. Its report does not list the queries.
- **Not read, as far as is known:** Google Scholar, MathSciNet, zbMATH, Zenodo's and DataCite's own search (the hosts are not reachable from the machine used), arXiv's own listing, OEIS, Semantic Scholar, and the trackers of machine-found results.
- **Searches (2026-12-27, before the Lean proof):**
  - `uv run conjecture-lab prior circulant_general_position inertia_bound_order11 --term "general position number" --term "inertia bound" --no-fetch`: 24 of 26 repositories, 604300 files. For this source: 1337isnot1337/solved-conjectures, `results/general-position-oriented-trees` (opened: the oriented-tree question of Problem 5.2 of the same paper; its README says it does not settle the other questions of that item, and it has nothing on circulant digraphs), and the-omega-institute/trureturing, two files on mobile general position in cylinders that cite the source for another matter. Not searched: eliottcassidy2000/math, lefttosolve2/open-math-agents (no copy to search).
  - GitHub code search: "2604.15909" (this repository, 1337isnot1337/solved-conjectures and paper lists); "circulant general position" (this repository only).
  - Research-paper search (TinyFish), "general position" circulant digraph Circ(n, {1,...,d}) conjecture proof, 2026 on: no result. alphaXiv discover_papers, general position number of circulant digraphs, newest first: the source only. OpenAlex: works since 2026 on "general position" and circulant digraph (the source only); works citing the source (one, the survey).
  - Zenodo through a web search restricted to zenodo.org, "general position" circulant digraph general position number proof: ten results, none on this.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources opened (2026-12-26):**
  - The source, arXiv:2604.15909v1, Sections 1 to 3 (text extraction).
  - U. Chandran S.V., S. Klavžar, J. Tuite, "The general position problem: a survey", arXiv:2501.19385v5 (16 August 2026), Sections 5.2, 5.6 and 6 (text extraction). Section 5.6: the bounds for Circ(n, [d]) are "conjectured to be best possible". The definition of the lower general position number is quoted there from Di Stefano, Klavžar, Krishnakumar, Tuite, Yero, Discuss. Math. Graph Theory 45 (2025) 509–531, which was not opened.
  - V. Iršič, S. Klavžar, G. Rus, J. Tuite, "General position polynomials", arXiv:2401.05696v1: Definition 1.1 and Proposition 2.1.
- **What is known:**
  - Source, Theorem 3.2: r <= gp <= d + 1 (with its r), and gp = d + 1 if n ≡ 1 mod d. Theorem 3.3: gp >= ceil((d + 1)/a) if n ≡ a mod d, a >= 2. By computer the larger bound is the value for n <= 50, d <= 15.
  - The survey asks for families of graphs with a unimodal general position polynomial (Section 6). It says nothing on the polynomial or the maximal sets of circulant digraphs.
- **Verdict:** the conjecture was open in the sources read, the latest of August 2026. No proof was found, but the search is incomplete (list above). This folder adds a written proof for all n and d, which account D reviewed for correctness on another model (RESULT.md, Review). No claim of priority is made.

## Target screen

- **Why this target:** a conjecture stated in the source for one explicit family, small, with a short proof. It is an easy target, and the record says so.
- **Best known and the gap:** the lower bound for all n and d, the upper bound d + 1, equality for r = 1 and for n <= 50, d <= 15 by computer. Missing: the upper bound max(r, floor(d/r) + 1).
- **What would count:** full: a proof for all n and d. More than asked: a description of all sets in general position, which gives their number and the maximal ones.
- **First attack:** distances depend only on the gap mod n, and a point is on a shortest path if and only if two residues mod d have a sum above d. So residues of gaps add up along the set.

## Plan

- PROOF.md: the proofs for all n and d.
- search.py counts all sets for n <= 22 with the distance formula and records the counts. verify.py counts them again from distances found by breadth-first search in the digraph and compares them with the record and the formulas. A pair (n, d) with a larger set, or another count, would refute a theorem.
- check_lemmas.py tests each numbered statement from the definitions, and has to notice ten wrong variants.
