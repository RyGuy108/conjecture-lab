# Least order of a graph needing four cops against an attacking robber

- **Field:** math
- **Source:** F. Brendle, A. Lacaze-Masmonteil, T. Ueckerdt, "The game of Cops and Attacking Robbers: when the
  cops need backup", arXiv:2612.35905v1 (21 Dec 2026), Section 7 (p. 29), Question 7.2 and the sentences after it.
- **Added:** 2026-12-24

## Statement

**The game** (Section 1 of the source; Bonato et al. 2013). G is a finite simple graph. First k cops are placed on
vertices (several may share one), then the robber chooses a vertex; choosing a vertex with a cop on it is not an attack.
Then the cops and the robber alternate, the cops first. In the cops' turn every cop stays or moves to an adjacent vertex.
In the robber's turn he stays or moves to an adjacent vertex; if there are cops on the vertex he moves to, he removes
exactly one of them from the game and is then on that vertex. The cops win if after some cops' turn at least one cop is on the
robber's vertex. The robber wins if he avoids this for ever. All positions are known to both sides.
cc(G), the cc-number, is the least k for which k cops can force a win. The cop number c(G) is the least such k in the usual game, without
attacks.

Edge cases. A robber who chooses a vertex with a cop on it is caught in the first cops' turn. If two cops are on a vertex and
the robber moves there, one is removed and the other catches him in the next cops' turn. The original paper
(arXiv:1308.2843, p. 2) states the rule in the same way.

**Question 7.2** of the source, quoted: "Let G be a connected graph on n vertices such that cc(G) - c(G) >= k. What is the smallest n
for which k = 2? k = 3?" It is followed by: "It would also be interesting to find the minimum order of a connected graph with
cc-number four and obtain a result analogous to [29]" ([29]: 4-cop-win graphs have at least 19 vertices).

**What is asked here.** Let n_cc(k) be the least number of vertices of a connected graph G with cc(G) >= k, and n_gap(k) the least number of
vertices of a connected graph with cc(G) - c(G) >= k. Find n_cc(4) and n_gap(2), and the graphs that attain them.
"Connected" matters: disjoint unions reach larger values with fewer vertices.

## Literature check

- **Searches:** all on 2026-12-24.
  - alphaXiv `discover_papers`: "Cops and Attacking Robbers", "cc-number", "minimum order" (minimum order of a connected graph with
    cc-number four; bounds in terms of order or domination number); "cop number", "domination number", "3n/8", "attacking robber"
    (published after 2025-12-24); "attacking robbers", "cop number", "smallest graph", "exhaustive search" (newest first); "domination",
    "vertices of degree at least 3", "Reed", "3n/8". Found: the source, arXiv:2408.02225 and arXiv:1308.2843, and nothing else on this game's
    small graphs; nothing stating Theorem A of PROOF.md or the domination of high-degree vertices by 3n/8 vertices.
  - Web search: "attacking robbers" "cc-number" smallest graph order; "attacking cop number" OR "cc-number" smallest order 12
    vertices; upper bound cc-number domination number 3n/8; the three authors with "minimum order"; the same limited to zenodo.org, houseofgraphs.org, oeis.org and
    figshare.com; leapsinbounds.org OR zerothesis.com with cops and robbers. Nothing on n_cc(4) or n_gap(2) beyond the sources below.
  - GitHub: `gh search repos` "attacking robbers", "cops robbers attacking"; `gh search code` "attacking robber" cops graph,
    "attacking robber cc-number", "2612.35905", "attacking robber Question 7.2", "Question7-2 Attacking Cop", and the canonical graph6 string `Ks?A@SUH?oh_`. The string
    occurs only in lists of all cubic graphs. One repository, blakestone-x/math, has a folder on Question 7.3 of the source (ratios cc/c), whose
    prior-art note says that it does not treat the order thresholds of Question 7.2; only the search excerpts were read, because
    the repository could not be opened from this machine.
  - By Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here): Google Scholar ("attacking robbers" Brendle Ueckerdt; "attacking cop number" "smallest"; the arXiv number), MathSciNet, zbMATH, GitHub, Zenodo, House of Graphs. No minimum order found. github.com/alvinhhh/solved-conjectures,
    results/attacking-robber/PROOF.md (commit 1fabcff), is on Question 7.1 of the source; its opening sections were read and its text searched on the same day, nothing on small orders.
  - Not searched: OEIS and DataCite directly (hosts not reachable from this machine), Leaps in Bounds and zerothesis.com
    directly, and the full arXiv listing of the last twelve months.
- **Sources:**
  - The source above. Text read on 2026-12-24: Sections 1-3 and 7 in full; Sections 4 to 6 skimmed for statements on small graphs.
  - A. Bonato, S. Finbow, P. Gordinowicz, A. Haidar, W. B. Kinnersley, D. Mitsche, P. Pralat, L. Stacho, "The robber strikes back",
    arXiv:1308.2843v1 (2013). Read 2026-12-24. Its Theorem 3 (girth at least 5 gives cc >= delta + 1) needs gamma > delta: the Petersen graph has
    cc <= gamma = 3. arXiv:2408.02225, Theorem 3.2, states it with that condition.
  - A. Clow, M. A. Huggan, M. E. Messinger, "Cops and Attacking Robbers with cycle constraints", arXiv:2408.02225v1 (2024; Discrete Appl. Math. 373 (2025),
    not opened). Pages 1-8, 14, 19 and 21-24 read 2026-12-24. Conjecture 5.7: cc - c >= 2 needs n >= 15, cc - c >= 3 needs n >= 58.
  - F. Brendle, "On the Attacking Cop Number of a Graph", bachelor's thesis, KIT, 30 July 2025. The chapters' first pages and the conclusion were read through a page
    reader on 2026-12-24; no enumeration of small graphs and no minimum order there.
  - A. Lacaze-Masmonteil, slides "Inspire-Attacking" and "PIMS-Attacking" (author's web page), read only through a page reader's summary on 2026-12-24:
    the second asks for the minimum order with cc - c >= k as "Problem 1"; no answer given.
  - B. Reed, "Paths, stars and the number three", Combin. Probab. Comput. 5 (1996) 277-295: not opened. Its theorem (minimum degree 3 gives gamma <= 3n/8) was read as Theorem 1.1
    of C. Bujtas, M. A. Henning, S. Klavzar, "Partial domination in supercubic graphs", arXiv:2305.19820, and in the abstract of A. V. Kostochka, B. Y. Stodolsky, Discrete Math. 309 (2009) 1142-1162. The publisher's abstract says the same (browser agent, 2026-12-26); it reports that the MathSciNet
    review (MR1411088) gives a weaker bound for minimum degree at least 3 than for cubic graphs. This was not resolved here.
- **What is known:**
  - c(G) <= cc(G) <= min(gamma(G), 2c(G)) (Bonato et al., Theorem 1).
  - C_7 is a smallest graph with cc = 3; the source (p. 3) reports a computer check that all connected graphs on at most six vertices have cc <= 2. So n_cc(3) = 7.
  - The source's Construction 3.2 is a graph on 14 vertices with c = 2 and cc = 4, so n_cc(4) <= 14 and n_gap(2) <= 14. This disproves the first part of Conjecture 5.7 of Clow et al.
  - Construction 3.4 has 45 vertices, c = 3 and cc = 6, so n_gap(3) <= 45.
  - Lemma 3.1 of the source: no 4-cycle subgraph gives cc >= min(gamma, delta), and cc >= min(gamma, delta + 1) if no vertex of minimum degree is in a triangle.
- **Verdict:** open in the source, which calls the case k = 2 "very tractable". This problem determines n_cc(4) and n_gap(2) and the
  graphs of order 12 and 13. No earlier determination was found in the places listed above.

## Target screen

- **Why this target:** a finite question asked three days before this record, with a known example at 14 vertices.
- **Best known and the gap:** n_cc(4) and n_gap(2) are at most 14 and at least 7 in print.
- **What would count:** full: both values with the extremal graphs. Partial: a better example, or a lower bound by proof or by exhaustive search.
- **First attack:** three cops who stand on a set dominating all vertices of degree at least 3 win. This leaves few graphs
  on 12 vertices, which can be generated from the vertices far from a vertex of maximum degree, and solved exactly.

## Plan

Prove the guard lemma (PROOF.md, Lemma 2). Use it by hand for n <= 11 and in a generator for n = 12. verify.py repeats the
generation and the exact solution of the game for every n <= 12 in plain Python; search.cpp is a separate program in C++ with nauty.
