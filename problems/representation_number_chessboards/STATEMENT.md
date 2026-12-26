# Representation numbers of rook and knight graphs

- **Field:** math (graph theory, combinatorics on words)
- **Source:** S. Kitaev, A. Pyatkin, "On the representation number of chessboard graphs", arXiv:2609.22311v1 (15 Sep 2026), p. 14 and
  Section 3 (Open problems), p. 17-18; Acta Informatica 63 (2026), article 33
- **Added:** 2026-12-24

## Statement

Graphs are finite and simple. Two different letters **alternate** in a word if deleting all other letters leaves a word without a factor xx or yy. A
word over V(G) in which every vertex occurs exactly k times (**k-uniform**) **represents** G if two different vertices alternate in it exactly when
they are adjacent. **R(G)** is the least k for which such a word exists.

The m × n board has the squares (r, c), 0 ≤ r < m, 0 ≤ c < n. **Rook_{m,n}**: two different squares are adjacent if they lie in the same row or in the same
column, so Rook_{m,n} = K_m □ K_n. **Knight_{m,n}**: two squares are adjacent if they differ by 1 in one coordinate and by 2 in the other one.

**Open problems of the source, as printed.** "Rook_{m,n} for n ≥ 4 and 3 ≤ m ≤ n (computer experiments suggest that R(Rook_{3,n}) ≥ 4 for n ≥ 4, but this lower bound has not been
proved)" (p. 17) and "Knight_{m,n} for n ≥ m ≥ 3, which is also conceivable to have representation number 3, but again, we cannot prove or disprove it" (p. 18).

**What is recorded here.**

1. For 2 ≤ m ≤ n: R(Rook_{m,n}) = m if m = n, and m + 1 if m < n (written proof, PROOF.md, Theorem 1).
2. For 4 ≤ m ≤ n: R(Knight_{m,n}) = 3 for (4, 4), (4, 5), (4, 6), (4, 7), (5, 5), and R(Knight_{m,n}) ≥ 4 for all other pairs, with equality for n ≤ 8 (computer-assisted). So representation number 3 for all
   n ≥ m ≥ 3 is not possible. Boards with three rows are not treated here.

There is no Lean statement.

## Literature check

- **Searches (2026-12-24):**
  - alphaXiv, discover_papers: "Representation number of rook graphs, Cartesian product of two complete graphs K_m x K_n, and knight graphs by words; exact value"
    (keywords rook graph, representation number, knight graph, Cartesian product of complete graphs, word-representable), and the two searches on word-representable graphs
    listed in problems/representation_number_cube5/STATEMENT.md: the source, and no other paper with a value for rook or knight graphs, by title and abstract.
  - Web search: representation number of rook graphs K_m □ K_n words "word-representable" exact value m+1 knight graph chessboard 2026: only the source.
  - GitHub code search (REST), text fragments only, files not opened: `rook graph representation number word-representable` (17 hits), `"word-representable" rook` (22), `2609.22311` (7),
    `"word-representable" knight` (11), and searches inside google-deepmind/formal-papers-2026 and 10m-u/open-problems-catalog. The first of these formalises the source in Lean 4; its README calls the case
    Rook_{3,4} an "open computational remark". The catalog lists the rook, bishop and knight questions as open (Q3061 to Q3063).
  - The scouting pass of the same day reports GitHub issue the-omega-institute/trureturing #9632 on Rook_{3,n}, closed without a solution. Not reopened here.
  - **2026-12-25, by Ryan's browser agent in his own browser** (its report, quoted and not checked again here): Google Scholar, four queries (Kitaev Pyatkin "rook" "representation number"; Hefty Horn Muir Owens; "rook graphs"
    "word-representable" with "Cartesian" and with "representation number"), about 11 results, no list of citing works shown; MathSciNet, "representation number" AND "rook" and the source (MR5131572, no citations yet), zbMATH 08265521;
    Zenodo's own search and GitHub code, "2609.22311" and "rook graph" with "representation number"; arXiv "rook graph" "word-representable", "chessboard graphs"; House of Graphs "rook graph". It read the text of Hefty and others for rook
    graphs and Cartesian products: nothing. arXiv:2609.20881 (Alshammari) is on tensor products. No general formula found. It did not find the GitHub repositories for m = 3 and m = 4 below, nor Theorem 10 of Broere and Zantema.
  - **Not searched:** DataCite, OEIS, the trackers of machine-found results, the full arXiv listing of the last twelve months.
- **Sources, opened 2026-12-24 (text extracted from the PDF):**
  - Kitaev, Pyatkin, arXiv:2609.22311v1. Table 2a and p. 14: R(Rook_{2,2}) = 2, R(Rook_{2,n}) = 3 for n ≥ 3 (Theorem 8), R(Rook_{3,3}) = 3; a computer search found no 3-uniform word for
    Rook_{3,4}, "We do not regard this computation as a proof; establishing or refuting the suggested lower bound remains open". Proposition 9: bounds for bishop graphs by rook graphs. Table 3: R(Knight_{m,n}) = 2 for the boards with
    m ≤ 2 except (1, 1), where it is 1, and for (3, 3) and (3, 4), and at least 3 for the larger ones with m ≥ 3.
  - B. Broere, H. Zantema, arXiv:1808.01800v1, Theorem 10: if G is k-representable and k > 1, then G □ K_n is (k + n − 1)-representable. With G = K_n and k = 2 this gives R(Rook_{m,n}) ≤ m + 1. The source cites the paper but not this consequence.
    Theorem 9: R(K_n □ K_2) = n for n ≤ 3 and 3 for n > 3, so the case m = 2 of the formula was known in 2018, before Theorem 8 of the source.
  - E. Srinivasan, R. Hariharasubramanian, arXiv:2402.17105v1, on words for Cartesian products: upper bounds only (Corollary 2.1: G □ H is (R(G) + R(H) + min(|G|, |H|))-representable, which is weaker here than Theorem 10 above); no lower bound.
  - **Not read:** the final version of the source, Acta Informatica 63 (2026), article 33, doi:10.1007/s00236-026-00547-w (Springer answered with an error on 2026-12-25), so whether its Section 3 still lists the same open range is not known; Z. Hefty, P. Horn, C. Muir, A. Owens,
    J. Combin. Theory Ser. A 223 (2026) 106215, which has lower bounds for representation numbers, was only searched for words by the browser agent.
- **What is known:** the values above; R(Rook_{m,n}) ≤ m + 1 for 2 ≤ m ≤ n (for m = 1 the value is 1). For K_3 □ K_n with n ≥ 4 the value 4 follows in one step from Theorem 10 and the finite search that the source's authors already report without regarding it as a proof.
  For knight boards with m, n ≥ 7, R ≥ 4 also follows in one step: they contain the cube Q_4 as an induced subgraph (PROOF.md, Remark in Section 5), and Q_4 has no 3-uniform word (A. V. Pyatkin, A. I. Safarova,
  Diskretn. Anal. Issled. Oper. 33(2) (2026) 97-114, doi:10.33048/daio.2026.33.858, Theorem 1; read for problems/representation_number_cube5). The source does not mention this.
  The other values for 4 ≤ m ≤ n, the bound for knight boards with m = 4, 5, 6 and the 4-uniform words were not found in the places listed.
- **Prior art found on 2026-12-24 by GitHub search:** github.com/SaiCateDoan/rook-three-rows and rook-four-rows (29 Nov 2026, Lean) prove the formula for m = 3 and for m = 4 with every n;
  github.com/yLP67/rook-graph-representation (19 Dec 2026) proves m = 3 again. Nothing was found for m >= 5, for all m at once, or for knight graphs.
- **Verdict:** open problems printed in September 2026. This problem adds a proof for all rook graphs, read by one other agent of the same model family and reviewed by another model on 2026-12-25 (RESULT.md, Review) but not by a person, and lower bounds with LRAT proofs checked outside CI and matching words for the knight. No
  novelty claim is made: see the gaps above.

## Target screen

- **Why this target:** two of the four open problems of a recent paper; the rook case is a clean formula.
- **Best known and the gap:** 3 ≤ R(Rook_{m,n}) ≤ m + 1 for n ≥ m ≥ 3 with (m, n) ≠ (3, 3); 3 ≤ R(Knight_{m,n}) for m ≥ 5.
- **What would count:** full: a formula for all m, n. Partial: exact values for small boards with certificates, or one board that excludes the value 3.
- **First attack:** SAT for small boards, then the structure of the words: each row and each column repeats a fixed cyclic order.

## Plan

PROOF.md has the proof for rook graphs. verify.py tests words for small boards from the definition and shows small lower bounds by its own search. The knight bounds are two CNFs with LRAT proofs checked outside CI;
verify_knight.py rebuilds the CNFs.
