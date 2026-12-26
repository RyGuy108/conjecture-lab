# Where to look for earlier work

The one list of places to search before work starts, before a status changes, and for a claim of novelty
(METHOD.md, sections 2 and 10). Each heading is a `source` in `novelty.toml`; `conjecture-lab check` knows
the same names, and a test compares the two lists. **When earlier work turns up in a place that is not
here, add the place, and a line under Misses.**

Say for each source how much of it was read: `full`, `partly` with what was left out, or `no`. A page that asks
whether you are human, refuses the tool, or shows only a summary of itself was not read in full.

### `leaps-in-bounds`

leapsinbounds.org: recent records with certificates for Ramsey, Schur, van der Waerden and similar
numbers. The front page has the table of families; the longer constants page is separate.

### `zerothesis`

zerothesis.com: the page with all challenges.

### `zenodo`

Zenodo's own search, sorted by newest, and DataCite (`https://api.datacite.org/dois?query=...`), which also
indexes figshare and ResearchGate preprints that title searches miss. Read the files, not only the description.

### `oeis`

The entry, its b-file, its links and its internal page; a search for the values; the neighbouring entries.

### `arxiv-12-months`

Every listing of the last twelve months in the subject class, not only a keyword search; then keyword
searches over all years.

### `github`

Code search (`gh search code "<value or name>"`) as well as repository search: a record may exist only as
a data file. Lean and proof repositories, Mathlib and `google-deepmind/formal-conjectures`, whose docstrings often record
solutions. Search issues and pull requests too (`gh api -X GET search/issues -f q="<words> is:issue"`, and again with `is:pull-request`): code search leaves out some repositories, large ones above all.
Code search finds little of what other AI projects publish, so run `uv run conjecture-lab prior <slug> --term "<key words>"` as well: it searches a copy
of each repository in `prior-repos.toml` (README, "Other AI projects"). Read what it finds, and add a repository when earlier work turns up in one that is not listed.

### `house-of-graphs`

House of Graphs, for any graph or graph record: the search for single graphs and the lists in the meta-directory.

### `surveys-tables`

The standard survey or table for the quantity (the dynamic survey, Brouwer's tables, erdosproblems.com for
an Erdős problem), naming the cell that was read; zbMATH and MathSciNet.

### `google-scholar`

Google Scholar usually answers an agent with a human check. Then it is `read = "no"`, and `forward-citations` stands
in for it. Nothing stands in for any other source.

### `record-holder`

The recent papers, preprints, home page and repositories of whoever holds the previous best.

### `ai-trackers`

Trackers of machine-found results, which list recent AI and agent claims: Lee Marshall's ai-math-results, the
Omega Institute tracker and Principia Math. The last two are also in `prior-repos.toml`. Name each tracker that was read. An unreviewed claim found there
is prior art to check, never a result to build on.

### `forward-citations`

Everything that cites the source of the problem, the previous best, and the papers whose method is used:
OpenAlex and Semantic Scholar, by the works themselves and not only by title.

## Misses

Results first recorded here as new, or as without an earlier source, and where the earlier work was.

| What was missed | Where it was |
| --- | --- |
| OA(80; 5^1 2^12; 3) | one step from a printed array: doubling (`construction`) |
| a point set in the cube | one step from a public record: deleting points (`construction`) |
| T(16,7,4) <= 107 | a lemma of 2007 on doubled Steiner systems |
| circuits for SORT_12, SORT_16, MAJ_13 | `github`, a personal repository a few days old |
| t_2(6), t_2(7) | `zenodo`, a preprint of the same week |
| R_ord(K_3, P_9^alt) = 20 | `github`, a repository of the month before |
| a(28..35) of A108301 | `zenodo`, an anonymous preprint |
| R(6,6;4) >= 633, the cages n(6,9) and n(6,10) | `zenodo`; `house-of-graphs` |
| W(x^2 + jx; 4) for six values of j | `github`, a paper that is on no preprint server |
| the density of hexagonal strips, the words for Q_5 to Q_8 | `zenodo`, found through `github` |
| iota <= rho and gamma <= 2 rho - 1 for maximal outerplanar graphs | `zenodo`: a preprint three weeks old and already removed; its abstract is still in DataCite |
| iota <= rho for chordal graphs without K4; a 17-vertex counterexample to a published bound | `github`, github.com/FlareZ123/sniper: found by issue search, not returned by code search |
| Conjecture 4.16 of arXiv:1408.4713 (stable second hypersimplices) | `github`, github.com/octopus-sios/math-killer, four weeks before; not returned by code search, found by `conjecture-lab prior` |
| a(29), a(35) of A013927 | `github`, github.com/FlareZ123/sniper, eight days before; found by `conjecture-lab prior` |
