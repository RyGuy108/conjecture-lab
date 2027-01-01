# Claw-free graphs inside minimal claw-free graphs

- **Field:** graph theory (forbidden subgraphs)
- **Source:** P. Dankelmann, H. C. Swart, P. van den Berg, W. Goddard, M. D. Plummer, "Minimal claw-free graphs", Czech. Math. J. 58 (2008) 787-798, doi:10.1007/s10587-008-0051-6, p. 798, item 5:
  "In the other direction: Is every claw-free graph an induced subgraph of an m.c.f. graph?"
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml (searched 2026-12-27 and 2026-12-31; two of the 29 copies could not be updated on the second day).

## Statement

A claw is an induced star with three leaves. A graph is minimal claw-free (m.c.f.) if it is claw-free, has no isolated vertex, and the removal of any edge gives a graph with a claw.

**Target.** Decide whether every claw-free graph is an induced subgraph of an m.c.f. graph. If not, find a smallest claw-free graph that is not.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, the first three again 2026-12-31):
  - The AI repositories of prior-repos.toml: the DOI, "minimal claw-free", "minimal claw free": no match.
  - OpenAlex: one work cites the source, the thesis named below.
  - alphaXiv, GitHub code search, two web search engines: nothing on the question.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
  - A separate check through a browser, 2027-01-01: the question was read in the source (item 5, p. 798). Searches for its exact words and on arXiv: no answer found. One paper on extending induced subgraphs was seen; it uses another kind of minimality. Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources:**
  - The source, opened 2026-12-27, read.
  - P. van den Berg, thesis, University of KwaZulu-Natal (2007), opened 2026-12-28; chapter 4, on minimal claw-free graphs: its introduction and the statements of its results were read as extracted text. It says that not every claw-free graph contains an m.c.f. graph (line graph of K4), which is a different question; nothing on m.c.f. graphs that contain a given one was found.
  - X. Fan, S. Hajebi, S. Hajebi, S. Spirkl, "Asymmetric induced saturation", arXiv:2606.24763 (2026), searched for the claw 2026-12-31: for many graphs H there are graphs without an induced H in which the removal of any edge gives one. For the claw these are the m.c.f. graphs, but which graphs lie in one is not asked there.
- **What is known:** the source treats the structure of m.c.f. graphs and their orders and degrees; for this question it gives no partial answer.
- **Verdict:** open in the source; no answer found in the places above. This folder adds a written proof and a finite check that the answer is no.

## Target screen

- **Why this target:** a yes or no question whose negative answer is a finite check.
- **Best known and the gap:** nothing.
- **What would count:** a claw-free graph with an edge that can never be the missing edge of a claw, or a construction that works for all claw-free graphs.
- **First attack:** for small claw-free graphs look for hosts with a SAT solver, and look at those without one.

## Plan

Find an edge for which every choice of the centre and the third leaf forces a claw. verify.py tries all choices.
