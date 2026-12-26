# Saturation number of the house graph (5-cycle plus a chord)

- **Field:** graph theory (extremal graph theory, saturation)
- **Source:** X. Hua, Y. Peng, "Saturation numbers of some joins of graphs", arXiv:2606.22006v2 (24 Jun 2026),
  Problem 5.2, p. 24: "Determine the saturation number for the house graph."
- **Added:** 2026-12-24

## Statement

All graphs are finite and simple. The house is the 5-cycle with one chord (5 vertices, 6 edges). A graph
G, connected or not, is house-saturated if it has no subgraph, induced or not, isomorphic to the house, and
G + uv has one for every pair uv of distinct non-adjacent vertices. sat(n, house) is the least number of edges of a
house-saturated graph on n vertices, for n >= 5. (For n <= 4 only K_n is house-saturated.)

**Target.** sat(5, house) = 5, sat(8, house) = 10, and sat(n, house) = ceil(3(n-1)/2) for every other n >= 5. Moreover, for
odd n >= 7, all house-saturated graphs with 3(n-1)/2 edges (PROOF.md, Theorem B). There is no Lean statement.

## Literature check

- **Searches** (all 2026-12-24):
  - alphaXiv discover_papers, "saturation number of the house graph (5-cycle plus a chord, complement of P5): exact value
    of sat(n, house)", newest first: 2608.16069, 2606.22006 and saturation papers on other graphs; no value for the house.
  - alphaXiv discover_papers from 2026-06-01, "house-saturated", "theta graph", "C5 plus chord": nothing on the house's
    saturation number (2610.20149 is about commonality of the house).
  - alphaXiv discover_papers from 2026-09-01, "saturation number", "minimum saturated graphs", newest first: eleven papers, by title
    none on the house.
  - Web search: `"house graph" saturation number sat(n, H) minimum house-saturated graphs 3(n-1)/2`; `"house-saturated" graphs OR
    "house saturated graph" minimum number of edges theorem`; `saturation number theta graph theta(1,2,3) OR "complement of P5" OR
    "5-cycle with a chord" ... Hua Peng Ji Cui Bian 2026`; `zenodo "saturation number" house graph C5 with chord exact value 2026`;
    `"saturation number" "house" five-vertex graph Hua Peng Problem 5.2 solved ...`; `leapsinbounds.org OR zerothesis.com graph saturation number
    house graph`: only the sources below and papers on other graphs.
  - GitHub, `gh search repos` and `gh search code`: "house-saturated", "sat(n, house)", "saturation number" "house graph", house_saturated: nothing relevant.
  - **2026-12-25, by Ryan's browser agent in his own browser** (its report, quoted and not checked again here). No value or bound for the house in: Google Scholar, eight queries
    ("saturation number" with "house graph" Hua Peng; "house-saturated"; "complement of P5"; theta graph 1 2 3; Faudree and Gould 2012 to 2014; Ji; the dynamic survey; joins of graphs), 50 to 60 entries screened, no
    list of citing works shown; MathSciNet, "saturation number" AND "house graph" and the title of the source, no match; zbMATH, "saturation number" & "house graph", one record, the source; Zenodo's own search,
    "2606.22006" and "house graph" AND "saturation"; GitHub code, the arXiv number and "house-saturated" (only this repository); arXiv, "house graph" AND "saturation number"; House of Graphs, "house graph", two
    matches (graph 1183 is the house, there also theta_{1,2,3}).
  - **2026-12-26, for the paper** (`papers/house_saturation`): alphaXiv (three queries); arXiv, all results for "saturation number" and for "house graph", and the 100 newest math.CO abstracts on saturation; the arXiv papers of S. Ji;
    OpenAlex, works citing Hua and Peng (bull), arXiv:2606.22006 and Faudree and Gould 2013; Crossref; DataCite; Zenodo; OEIS (the values, no match); GitHub code; clones of FlareZ123/sniper and isitsolved/journal; the home pages of
    leapsinbounds.org, zerothesis.com and isitsolved.com. No value or bound for the house for general n. Read in full: Faudree and Gould 2013 (author's copy; complete graphs minus a graph on at most 4 vertices, not the house) and DS19v2 (text search: no house,
    theta graph or chord). Table 1 and Figure 3 of arXiv:2606.22011v1 show that the announced paper of Ji et al. is on the kite and on K_4 with a subdivided edge, not on the house.
  - **2026-12-26, read since:** the manuscript of Jambulapati and Faudree (18 Nov 2014, supplied by Ryan as the PDF of Memphis Digital Commons), table on p. 6: the house column is 5, 8, 9, 10, 12 for n = 5..9, with the columns in line. No formula or bound
    for general n. Not compared with the printed version (J. Combin. Math. Combin. Comput. 99 (2016) 167-185). By Ryan's browser agent (its reports, not checked again here): Hua and Peng, "Minimum bull-saturated graphs", pp. 1-13 with Figures 1-8, no
    house, and Problem 1 (p. 13) names no graphs; Zhang, Bian, Gould and Ji, SSRN 6642106, all but the lower half of p. 7 and the upper half of p. 11: complete graphs minus a book, on at least 7 vertices, so not the house, which is not mentioned; p. 2 repeats
    a question of Faudree and Gould on K_t minus a tree with fewer than t vertices, and the house (K_5 minus the path P_5) is just outside it.
    Not searched: Chinese-language journals; the arXiv listing of the last twelve months in full.
- **Sources:**
  - arXiv:2606.22006v2, opened 2026-12-24 (full text through alphaXiv). It says that, with earlier results, the house is "the only connected graph on 5 vertices
    whose saturation number is still unknown". That sentence is not repeated here as a fact: see the next source.
  - H. Bian, Q. Cui, S. Ji, F. Ma, "On the saturation number of the kite graph", arXiv:2608.16069v1 (17 Aug 2026), opened 2026-12-24, p. 2: lists
    three connected graphs on 5 vertices with undetermined saturation number, the kite (solved there), H_5 = C_5 plus a chord, and K_4 with an edge replaced by a path of length two.
  - A. Jambulapati, R. Faudree, "A Collection of Results on Saturation Numbers" (2014; archived at
    swap.stanford.edu from icme.stanford.edu), opened 2026-12-24 through a tool that extracts text: its table of values for
    n = 5..9 has a column for the house, read as 5, 8, 9, 10, 12. The columns are misaligned in the extracted text (most of all at n = 5), so this reading was not certain; it was confirmed on 2026-12-26 in the manuscript (above). It states no bound for
    general n for the house. These values are credited to it; the exception n = 8 is visible there.
  - B. L. Currie, J. R. Faudree, R. J. Faudree, J. R. Schmitt, "A survey of minimum saturated graphs", Electron. J. Combin. DS19v2 (2021), searched
    2026-12-24 through a tool that answers questions on the text: no house, theta graph or C_5 plus a chord found.
  - arXiv:2606.22011v3 (Hua, Peng), the later version, opened 2026-12-24: no mention of the house in this version.
  - Not read on 2026-12-24 and 25 (see 2026-12-26 above for what has been read since; the browser agent did not find the first two either, and the PDF of the dynamic survey was blocked for it): R. J. Faudree, R. J. Gould, "Saturation numbers for nearly complete graphs", Graphs Combin. 29 (2013); the forthcoming paper of Ji et al. (below); Hua, Peng, "Minimum bull-saturated graphs",
    Discrete Math. 349 (2026) 114674, where the general question (all graphs on 5 vertices not yet settled) was posed before, as quoted in arXiv:2608.16069, p. 2.
  - arXiv:2606.22011v1 (Hua, Peng, 20 Jun 2026), opened 2026-12-24, p. 17: a forthcoming paper by Ji et al. will give the saturation numbers of two 5-vertex graphs, G_{6,3} and G_7, and
    G_{6,4} is then the only connected graph on 5 vertices left open. Version 2 of arXiv:2606.22006, four days later, names the house as the one graph left, so the announced paper seems to be about two others
    (the figure with the labels was not seen). One of the graphs then open, the kite, was settled in arXiv:2608.16069. Its authors write that they are motivated to go on along this line, so the house may be under work elsewhere:
    search again just before anything is posted.
- **What is known:** the values for n = 5, ..., 9 (Jambulapati and Faudree, by computer). No general bound for the house was found in the places listed.
  Saturation numbers are not monotone in the graph, so the known results for C_5 or for graphs containing the house do not carry over in one step.
- **Verdict:** stated as open in June and August 2026. This problem adds a written proof of the value for every n and of the extremal graphs for odd n. A different model found no error in it (RESULT.md, Review); its novelty has not been reviewed.
  Not found elsewhere in the places listed.

## Target screen

- **Why this target:** a named open problem on a 5-vertex graph, small enough for exhaustive data to guide a proof.
- **Best known and the gap:** values for n <= 9; nothing for general n.
- **What would count:** the value for every n (full); an asymptotic constant or a bound off by a constant (partial); a table of small values alone would not be worth much.
- **First attack:** minimum degree 3 already gives 3n/2, so take a vertex u of degree 1 or 2, sort the vertices by distance from u (at most 3), and show that on average each vertex
  accounts for 3/2 edges.

## Plan

Exhaustive lists for small n (search.py, off-CI programs with nauty's geng), then the written proof in PROOF.md. verify.py recomputes the small values, the extremal graphs and the constructions from the
definition. check_lemmas.py tests the lemmas of the proof on actual house-saturated graphs, and components.py enumerates the finite lists used in it.
