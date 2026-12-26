# Least order of a graph whose inertia bound is attained by no real symmetric weight matrix

- **Field:** spectral graph theory
- **Source:** our phrasing. The question behind it is Godsil's (does every graph have an optimal weight
  matrix?), printed as Question 6.2 in Elzinga and Gregory (2010) and Question 1 in Sinkovic,
  arXiv:1609.02826. "What is the smallest order of a graph without one" was not found as a printed question.
- **Added:** 2026-12-24

## Statement

Graphs are finite and simple; alpha(G) is the independence number. A *real weight matrix* of G is a real
symmetric matrix W indexed by the vertices with zero diagonal and W_ij = 0 for every non-edge ij (edges may
have weight 0 too). With n+, n0, n- the numbers of positive, zero and negative eigenvalues, the inertia
(Cvetkovic) bound is

    alpha(G) <= n0(W) + min(n+(W), n-(W)).

G *attains* the bound over the reals if equality holds for some real weight matrix W. Otherwise its inertia
bound is "not tight" in the literature's words. The three statements treated here:

1. **Real weights, least order.** Every graph on at most 10 vertices attains the bound over the reals and
   some graph on 11 vertices does not.
2. **Real weights, order 11.** Exactly three graphs on 11 vertices, up to isomorphism, do not attain it over
   the reals: the complement of the Groetzsch graph (35 edges), the graph B with graph6 code `JA]E`IqrAm?`
   (23 edges), and B plus one edge, isomorphic to `JsOgyOdCzb_` (24 edges).
3. **Hermitian weights.** Every graph on at most 11 vertices attains the bound with a complex Hermitian
   weight matrix (zero diagonal, zeros at non-edges).

Statements 1 and 2 are about **real symmetric** matrices only. With "Hermitian" in place of "real" they are
false, by statement 3. Connectedness is not assumed anywhere.

No Lean challenge: the claims are finite certificates and enumerations, checked by verify.py, with a
written proof in PROOF.md.

## Literature check

- **Searches (2026-12-24).** Two passes: a scouting pass and a separate pass that tried to break the result
  (both by this account's helpers, notes kept outside the repository), and a third while this record was
  written. "Pass 1/2/3" says which.
  - Web, extended (pass 1): "inertia bound not tight complement of Groetzsch graph 11 vertices", "smallest graph
    inertia bound Paley 13": nothing with fewer than 16 vertices.
  - Web, extended (pass 2): Groetzsch complement with inertia bound; inertia tight with 11 or 12 vertices and
    Paley 17 subgraphs; real versus Hermitian inertia bound; Dockstader with Sinkovic: only the 2017 abstract
    below.
  - Web, extended (pass 3): "smallest graph inertia bound (Cvetkovic bound) not tight 11 vertices Sinkovic
    Dockstader real weight matrix complement of Groetzsch graph": Sinkovic's paper, Kwan-Wigderson, the 2017
    abstract. "zenodo dataset inertia bound independence number weight matrices small graphs certificates;
    github ...": the same papers, no data set.
  - alphaXiv (passes 1 to 3): "inertia bound", "weight matrix", "independence number", "not tight", also by
    recency and since June 2025: the arXiv papers listed below; none gives an example with fewer than 16
    vertices.
  - Counts of alpha-critical graphs (pass 3), to compare with ours: web searches "number of connected
    alpha-critical graphs on n vertices 1, 1, 1, 2, 2, 5, 10, 31, 113, 573", "Small alpha-critical graphs
    enumeration thesis Washington State University" and a search for OEIS sequences on K_4-saturated or
    alpha-critical graphs: no published count found at that time. (Two sources that this pass missed were named by a
    second agent the same day and are listed below: Larson's blog post and Small's thesis.) OEIS A216783 (entry page read) has the number of maximal
    triangle-free graphs, 1, 1, 2, 3, 4, 6, 10, 16, 31, 61 for n = 2..11; these are the complements of the
    alpha-critical graphs with alpha = 2 (connected or not), and the lists here agree with it (RESULT.md).
  - House of Graphs (pass 3): the page "Graph meta-directory" was read; it has no list of alpha-critical
    graphs. Its search for single graphs was not used.
  - GitHub (pass 3), `gh search repos`: "inertia bound" (3 repositories: k-independence MILP code, a repository
    on downsets and Schrijver's theta, the preprint 2611.27000), "Cvetkovic bound", "alpha-critical graphs",
    "alpha critical graph" (none). `gh search code` for "inertia bound" with "independence number", for the
    graph6 code of the Groetzsch complement, for "alpha-critical" with geng, and for "weight matrix" with
    "inertia bound" and sinkovic: nothing.
  - leapsinbounds.org and zerothesis.com front pages (pass 3): no topic of this kind.
  - **2026-12-25, by Ryan's browser agent in his own browser** (its report, quoted and not checked again here): Google Scholar, all 14 works
    citing Sinkovic, all 14 citing Elzinga and Gregory, and about 30 results of six queries ("inertia bound" with Sinkovic, with
    Paley, with Rooney and Small; "minimum Witt index"); MathSciNet MR3757148 (three citations) and MR2735968 (five) with both zbMATH
    records; Zenodo's own search and GitHub code, "1609.02826" and "inertia bound"; arXiv "inertia bound", 16 records; House of Graphs
    "inertia bound", no match. Screened by title, abstract or snippet: nothing on order 11 or on exactly three graphs.
  - **Not searched:** OEIS search pages and DataCite (not reachable in pass 3), the trackers of machine-found results. No walk through a full
    year of arXiv math.CO was made.
- **Sources opened** (pass 3 unless said otherwise; 2026-12-24):
  - J. Sinkovic, A graph for which the inertia bound is not tight, arXiv:1609.02826v1, whole text (published in
    J. Algebraic Combin. 47 (2018) 39-50, only the abstract seen, pass 2). Paley 17 (Theorem 21) and Paley 17
    minus a vertex (Theorem 22) do not attain the bound over the reals. Page 2: tight for all graphs on 10 or
    fewer vertices, citing Elzinga's thesis and Elzinga-Gregory. Page 12, Question 25: "Which of the proper
    induced subgraphs of P(17) are inertia tight?" The method used here is that of his Lemmas 3, 11, 14 and
    Observation 15.
  - R. J. Elzinga, D. A. Gregory, Weighted matrix eigenvalue bounds on the independence number of a graph,
    Electron. J. Linear Algebra 20 (2010) 468-489; page 486 read through a page-reading tool, not line by line.
    After Question 6.2 it reduces, citing Elzinga's thesis, to connected alpha-critical graphs of minimum degree at
    least 3 with no inclusion between closed neighbourhoods, and names the only two of them for n <= 8: K_2 (whose
    degree is 1; the page is loose there) and the square of the 8-cycle. Our list agrees. It reports a
    computer search with McKay's generator: "the answer is also positive for all graphs of order n <= 10", and the same
    for vertex-transitive graphs with n <= 12. No matrices or lists are given; order 11 is not mentioned otherwise.
    Their weight matrices must also have a nonzero entry. This changes nothing for a graph with an edge: there W = 0
    has n nonnegative eigenvalues, more than alpha, so it never attains the bound.
  - R. J. Elzinga, The minimum Witt index of a graph, PhD thesis, Queen's University, August 2007 (Library and Archives Canada, TC-OKQ-682):
    found by the browser agent; chapter 8, printed pages 88 and 89, opened here on 2026-12-26. Page 88: "A machine search showed that all
    graphs on at most 10 vertices attain the bound, as do all vertex transitive graphs on at most 12 vertices." So the statement for order
    at most 10 is from 2007, three years before the paper above. The same page gives the reduction (connected, alpha-critical, minimum
    degree at least 3, no two equal closed neighbourhoods; referred to his page 81), and page 89 names Paley 13 as the smallest
    vertex-transitive graph left open. Nothing on order 11. The rest of the thesis was not read.
  - B. L. Small, On alpha-critical graphs and their construction, PhD thesis, Washington State University, May 2015 (text opened here on
    2026-12-26). Table 4.1, printed page 17, first column, counts all alpha-critical graphs, connected or not, by order:
    1, 2, 3, 5, 8, 13, 22, 40, 85, 227, 867, 5539, 63524 for orders 1 to 13. **This confirms 573:** the numbers of connected ones here, 1, 1, 1, 1, 2, 2,
    5, 10, 31, 113, 573, give exactly his first eleven totals when every graph is counted by its components. So the count for order 11
    was known, in this form, in 2015. The thesis does not treat the inertia bound.
  - C. E. Larson, "Alpha-critical Graphs", blog post of 21 September 2014
    (independencenumber.wordpress.com/2014/09/21/alpha-critical-graphs/), through a page-reading tool: the connected
    alpha-critical graphs of order 6 to 9 other than complete graphs and odd cycles number 1, 3, 9, 29. With the
    complete graph and, for odd order, the odd cycle added back this is 2, 5, 10, 31, as here.
  - J. Sinkovic, The inertia bound of a graph, abstract, CMS Winter Meeting, December 2017
    (www2.cms.math.ca/Events/winter17/res/pdf/agt-js.pdf): announces results of an undergraduate project with
    Zach Dockstader on finding graphs for which the bound is not tight. It names no graph and no order.
    No paper from it was found; his research page and publication list do not mention it.
  - F. Ihringer, blog post of 27 July 2019 (pass 2, through a summary tool): remarks that, as one vertex can be
    deleted from Paley 17, "the smallest graph for which the inertia bound is not tight, has 16 vertices".
    Statement 1 contradicts this if it is read literally.
  - A 2018 student project at Aalborg University on the tightness of the inertia bound
    (projekter.aau.dk, file 281499630), through a page-reading tool: only Paley 17 and its subgraphs; page 33
    raises a Hermitian matrix for Paley 17 as a question.
  - Pass 2 read, whole or mostly: M. Kwan, Y. Wigderson, arXiv:2312.04925v3; arXiv:2505.07305v2; 2611.27000v1;
    2611.24865v2; 1808.10820v4; 1910.07339v2; 2606.01761v1; 2605.00524v3; parts of B. Rooney's thesis (Waterloo
    2014). Several of these (1808.10820, 1910.07339, 2505.07305, 2611.24865, 2611.27000) state the bound with
    Hermitian matrices. None names a graph on 11 to 15 vertices, or a graph on which real and Hermitian weights
    differ.
- **Sources not read:** the published version of Sinkovic's paper, Godsil's 2004 lecture notes, Dockstader's project, and Elzinga's thesis outside
  pages 88 and 89.
- **What is known:** the bound is attained over the reals for n <= 10 (stated by Elzinga in 2007 and by Elzinga and Gregory in 2010 from a
  computer search, without certificates); it is not attained over the reals for a graph on 16 vertices
  (Sinkovic). So the least order was known to be between 11 and 16.
- **Verdict:** the first half of statement 1 repeats a published statement, with certificates. The value 11,
  statement 2 and statement 3 were not found in the places listed. Whether they are known is open: the 2017
  project searched for exactly such graphs and its results could not be read, so J. Sinkovic has to be asked
  before anything is said about novelty. Every claim here has novelty level `none`.

## Target screen

- **Why this target:** a finite question about a well-known bound, with a gap from 11 to 16 left by two
  published statements.
- **Best known and the gap:** n <= 10 attained, n = 16 not always attained; nothing in between.
- **What would count:** full: the least order with a proof that can be read by hand and certificates below it.
  Partial: a graph on fewer than 16 vertices without a real weight matrix, or certificates for n <= 10.
- **First attack:** in an alpha-critical graph an optimal real matrix has no zero edge weight, and each principal
  minor on a set S with alpha(G[S]) = alpha(G) that is a single monomial has a forced sign; look for a set of
  minors whose signs conflict. For all other graphs find integer matrices numerically and check them exactly.

## Plan

search.py proposes integer weight matrices for a list of alpha-critical graphs; critical_cover.c and
critical_extend.c make the list for order 11 in two ways; verify.py checks matrices, minors and the list up to
order 10 from the definitions. PROOF.md has the reduction from all graphs to these and the hand proofs.
