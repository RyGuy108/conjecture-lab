# Representation numbers of the cubes Q_4, Q_5 and Q_6

- **Field:** math (graph theory, combinatorics on words)
- **Source:** Z. Hefty, P. Horn, C. Muir, A. Owens, "Word-representable graphs: orientations, posets, and bounds",
  Electron. J. Combin. 31(4) (2024), #P4.2, doi:10.37236/12806, Remark 29 (p. 20); asked again in A. V. Pyatkin, A. I. Safarova,
  "The four-dimensional Boolean cube is not 3-representable", Diskretn. Anal. Issled. Oper. 33(2) (2026) 97-114,
  doi:10.33048/daio.2026.33.858, Conclusion (p. 106)
- **Added:** 2026-12-24

## Statement

Graphs are finite and simple. Two different letters x, y **alternate** in a word w if deleting all other letters from w leaves
a word without a factor xx or yy. A word w over V(G) in which every vertex occurs exactly k times (**k-uniform**) **represents** G
if any two different vertices x, y alternate in w exactly when xy is an edge. The **representation number** R(G) is
the least k for which such a word exists. Q_n is the n-dimensional cube: vertices 0, ..., 2^n − 1, adjacent when their binary
expansions differ in exactly one digit (n ≥ 1).

**Question (Hefty et al., Remark 29).** "While Theorem 28 implies that for n sufficiently large, R(Q_n) is much smaller than n, it is
still interesting to find the lowest such n. In particular, is R(Q_4) = 4?" We read "the lowest such n" as in Pyatkin and
Safarova: the least n for which Q_n is (n − 1)-representable, that is, R(Q_n) < n.

**What is checked here.** R(Q_n) = 1, 2, 3, 4, 4, 4 for n = 1, ..., 6. So the least n with R(Q_n) < n is 5. For n = 7 only
4 ≤ R(Q_7) ≤ 5 is shown.

There is no Lean statement.

## Literature check

- **Searches (2026-12-24):**
  - alphaXiv, discover_papers: "Representation number of hypercubes Q_n: k-uniform words representing the n-cube, is R(Q_n) < n, bounds and
    values for Q_4, Q_5, Q_6, Q_7" (keywords representation number, hypercube, word-representable graphs, k-uniform word): the
    source's topic only; no value for n ≥ 5. "Latest papers on word-representable graphs and representation number ..., cubes, grids,
    Cartesian products, 2026", published after 2025-12-24: arXiv:2609.22311, 2609.20881, 2609.35842, 2605.27183, 2611.08553, 2605.25733,
    2608.24249, 2605.18308; by title and abstract none on cubes beyond what is listed below. "Boxicity, cubicity or order dimension of the
    hypercube as a height-two (even/odd) poset for small n; ... permutation-representation number of hypercube": no value for cubes.
  - Web search: the title of the source; the title of the 2026 JCTA paper of the same authors; "representation number" hypercube "Q_5" OR "Q_6" OR
    "5-cube" OR "6-cube" word-representable 4-representable word SAT github OR zenodo 2026; "word-representable" "hypercube"
    "representation number" least n R(Q_n) < n zenodo OR arXiv OR github December 2026; the Russian title and "представимость пятимерного куба ...":
    nothing on n = 5 or 6.
  - GitHub code search (REST): `"word-representable" hypercube` (45 hits), `hypercube representation number word-representable` (41),
    `cube k-representable word-representable` (4), `"word-representable" "R(Q"` (1): the text fragments shown concern other questions
    (Kitaev's half-order question, Szymanski's conjecture, lists of open problems). The files themselves were not opened.
  - The scouting pass of the same day also searched alphaXiv, the web, GitHub and OEIS through web search, with the same outcome.
  - **Not reachable from this machine:** Zenodo, DataCite, OEIS, House of Graphs (HTTP 403 at the proxy). **Not searched:** Google Scholar,
    MathSciNet, zbMATH, the Leaps in Bounds and zerothesis collections, the full arXiv listing of the last twelve months.
- **Sources, opened 2026-12-24 (text extracted from the PDF) unless noted:**
  - Hefty, Horn, Muir, Owens, EJC 31(4) (2024) #P4.2 (NSF repository copy): Theorem 28, R(Q_n) = O(log n / log log n); Remark 29, quoted above.
  - Pyatkin, Safarova (2026), in Russian: Theorem 1, Q_4 is not 3-representable, by a computer search of about 300 hours. P. 98: R(Q_k) = k
    for k ≤ 3 is known. Conclusion, p. 106 (our translation): "Also open is the more general problem stated in [9]: to
    determine the least k for which the k-dimensional cube is a (k − 1)-representable graph." Statements 2 and 3: there are 36 (Q_2) and 82944
    (Q_3) 3-uniform representants that begin with a fixed letter.
  - B. Broere, H. Zantema, "The k-cube is k-representable", arXiv:1808.01800v1; J. Autom. Lang. Comb. 24 (2019) 3-12: Theorem 7, if G is
    k-representable and k > 1, then G × K_2 is (k + 1)-representable; Theorem 8, R(Q_k) ≤ k. Section 6 (p. 8) says that it remains open
    whether the representation number of Q_k is exactly k: among the sources read, the first printed form of the question.
  - M. J. Colbrook, C. Drysdale, arXiv:2609.35842v1: R(G) ≤ ⌈N/4⌉ for bipartite graphs on N ≥ 9 vertices. This gives 4 for Q_4 and 8 for Q_5.
  - E. Srinivasan, R. Hariharasubramanian, arXiv:2402.17105v1, Corollary 2.1: G × H is (R(G) + R(H) + min(|G|, |H|))-representable. Above 5 for every way to write Q_5 as a product.
  - S. Kitaev, J. Zhong, arXiv:2611.08553v1: nothing on cubes.
  - Read by the scouting pass, not reopened: N. Alshammari, S. Kitaev, A. Pyatkin, arXiv:2507.16469v1, p. 10 (repeats the question whether R(Q_4) = 4);
    B. Broere, master thesis, Radboud University (2018), p. 48, which says without proof that the k-cube has representation number k for k ≤ 4 and
    asks for a k-cube that is l-representable with l < k.
  - **Not read:** Z. Hefty, P. Horn, C. Muir, A. Owens, "Word-representation numbers of graphs: bottlenecks and bounds", J. Combin. Theory Ser. A
    223 (2026) 106215, doi:10.1016/j.jcta.2026.106215 (closed; the publisher's page could not be fetched). Pyatkin and Safarova, submitted in March 2026,
    cite it for R(Q_k) ≥ Ω(log log k) and still call the question open. Colbrook and Drysdale (arXiv:2609.35842v1, p. 2) say that it
    studies lower bounds for random balanced bipartite graphs and hypercubes, so it is the place where values for small cubes would be. It must be read before anything here is called a new answer.
- **What is known:** R(Q_n) ≤ n for all n (Broere and Zantema); equality for n ≤ 3 (classical) and for n = 4 (Pyatkin and Safarova);
  R(Q_n) = O(log n / log log n) (Hefty et al.); R(Q_n) ≥ Ω(log log n) (the unread paper, as cited by Pyatkin and Safarova). No value for n = 5, 6
  and no answer to the question was found in the places listed.
- **Prior art found on 2026-12-24, after the work was done:** M. M. Halldorsson and S. Kitaev, Zenodo, doi:10.5281/zenodo.23296522, 11 Oct 2026 (found by a web search
  limited to zenodo.org; the record page was read, the files were not opened). It announces 4-uniform words for Q_4, Q_5, Q_6, 5-uniform words for Q_7 and Q_8, and an LRAT proof that Q_4 has no 3-uniform word. So
  R(Q_4) = R(Q_5) = R(Q_6) = 4 and R(Q_7) <= 5 were public before this record, which is a reproduction by other words and another search.
- **Verdict:** settled elsewhere, see the previous item. Before that find: the question was printed as open in 2024 and 2026. This problem gives explicit words that answer it, a short independent proof of the
  published lower bound for Q_4, and R(Q_6). No novelty claim is made: see the gaps above.

## Target screen

- **Why this target:** a question stated twice in print, whose positive side is one explicit word that anyone can check.
- **Best known and the gap:** R(Q_4) = 4 and, for n = 5, 6: 4 ≤ R(Q_n) ≤ n.
- **What would count:** full: the least n with R(Q_n) < n, with certificates for both sides. More: the exact value for n = 6 and beyond.
- **First attack:** SAT for a 4-uniform word for Q_5; then words with a cyclic symmetry, which are shorter to state and reach Q_6.

## Plan

search.py finds words w = u s(u) s²(u) ... with an automorphism s of the cube; tree.cpp searches all orders of the letter occurrences and
writes the splits it made; verify.py tests the words from the definition and replays the splits (PROOF.md, Lemma 6). gen_cnf.py gives a second
route to the lower bound for Q_4, with LRAT proofs checked off-CI.
