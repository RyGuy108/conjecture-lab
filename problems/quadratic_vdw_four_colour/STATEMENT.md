# Four-colour quadratic polynomial van der Waerden numbers W(x^2 + jx; 4)

- **Field:** math (Ramsey theory, polynomial van der Waerden numbers)
- **Source:** I. Kumthekar, W. Gasarch, W. Regli, I. Whitehouse, "Exact Values and Bounds for
  Four Color Quadratic Polynomial van der Waerden Numbers", arXiv:2611.14913 (2026),
  Lemma 4.2 and Table 1.
- **Added:** 2026-12-13

## Statement

For a polynomial P with integer coefficients, P not zero and P(0) = 0, and r >= 1 colours,
W(P; r) is the least N such that every colouring of [N] = {1, ..., N} with r colours has two
distinct integers u < v of the same colour with v - u = |P(d)| for some integer d with
P(d) != 0. Equivalently, W(P; r) - 1 is the largest N for which the graph on [N] that joins
u and v when |u - v| is in D(P) = {|P(d)| : d in Z, P(d) != 0} has a proper r-colouring.
(This is Definition 1.3 of arXiv:2611.14913 with its graph reformulation; d ranges over all
integers, so for P = x^2 + jx the set D(P) contains m(j - m) for 0 < m < j as well as
k(k + j) for k >= 1.)

**Target:** the exact value of W(x^2 + jx; 4) for each j in {2, 3, 4, 5, 6, 8}, one value at
a time: a proper 4-colouring of [N - 1] (lower bound W > N - 1) and a checked proof that
[N] has none (upper bound W <= N). Secondary: exact W(ex^2 + fx; 4) for other small (e, f)
not in Table 1 of the source.

## Literature check

- **Searches (2026-12-13, refreshed 2026-12-14):**
  - WebSearch "Canakci square difference van der Waerden W(x^2;4)=58 five colours": found
    arXiv:2611.14913, Gasarch's GKKZP notes (not opened), Wikipedia; nothing later on four
    colours.
  - WebSearch "polynomial van der Waerden numbers four colors x^2+2x exact value 2026":
    arXiv:2611.14913, MathWorld's entry, arXiv:2611.40205 (two-colour Rado numbers for
    polynomial difference equations, a different problem); no exact value for x^2 + 2x.
  - Refresh (2026-12-13, worker on fm/b-qvdw, before the first session):
    - WebFetch arxiv.org/abs/2611.14913: still v1 (12 Nov 2026); no later version.
    - WebSearch "\"polynomial van der Waerden\" four colors \"x^2+2x\" exact value": only
      arXiv:2611.14913, Gasarch's notes (gkkp.pdf, sanepoly.pdf, generalsane.pdf, course
      slides), MathWorld, arXiv:2611.40205; no exact four-colour value for any of the six j.
    - WebSearch "\"van der Waerden\" \"x^2+5x\" OR \"x^2+4x\" four colours exact 89 OR 75
      polynomial": same sources, nothing new.
    - DataCite API, query "polynomial van der Waerden": 14 records seen (Zenodo deposits on
      Hales-Jewett numbers, Erdős #1186, Green's problem 14, causal sets); none on polynomial
      van der Waerden numbers. The listing was cut off after those 14.
    - OEIS search "polynomial van der Waerden": not fetched (oeis.org refuses the fetch tool,
      robots). No sequence identified.
    - GitHub `gh search repos "polynomial van der Waerden"`: one hit, zaprice/polyvdw ("A
      computational exploration of Polynomial van der Waerden numbers", last updated
      2020-01-26). **Not opened**: the fetch service rate-limited github.com twice and the
      session has no GitHub API access to that repo. Z. Price is a coauthor of the GKKP notes
      below, whose four-colour bounds are only the large ones quoted; Gasarch, a coauthor of
      arXiv:2611.14913 (2026), states no exact value for these six j. Still, this repo is
      unchecked possible prior art: open it before any status change. (Opened 2026-12-14
      through raw.githubusercontent.com; see the 2026-12-14 refresh below: no exact
      four-colour values.)
    - `gh search code "x^2+2x van der Waerden"`: no results.
    - Trackers of machine-found results: not searched (no tracker page opened).
  - Refresh (2026-12-14, worker on fm/b-qvdw-2, prior-art check of zaprice/polyvdw):
    - WebFetch github.com/zaprice/polyvdw: rate-limited twice by the fetch service (its cap,
      not GitHub's refusal); `gh api repos/zaprice/polyvdw`: no GitHub access for this
      session (HTTP 403). Not retried further.
    - Opened instead through raw.githubusercontent.com (WebFetch and curl, reading only):
      `master/README.md` and `master/results/bounds.tex` (301,624 bytes; sha256
      f987e357...ad4). Nothing was cloned or run. The README links a PDF of the same paper on
      cryptopocalyp.se (not opened; the TeX is its source). Contents below.
    - WebSearch "zaprice polyvdw \"Polynomial van der Waerden\" computational exploration",
      "\"polyvdw\" zaprice github tex pdf" and "Zachary Price \"Elementary Upper Bounds for
      Polynomial van der Waerden Numbers\"": no separately published paper or thesis by Price
      found; the hits are Gasarch's notes (Price is a coauthor), arXiv:2611.14913 and
      MathWorld.
    - WebSearch "four color quadratic polynomial van der Waerden exact value \"x^2+2x\" OR
      \"x^2+3x\" 82 OR 81 2026": the same sources plus Jungic's Ramsey project pages and
      arXiv:2610.32000 (arithmetic-progression van der Waerden lower bounds, a different
      problem); nothing new on these numbers.
    - WebFetch arxiv.org/abs/2611.14913: v1 only (12 Nov 2026), but the tool served a stored
      copy dated 2026-11-21, so a version after that date would not have shown.
  - Refresh (2026-12-24, searches by a helper that was not shown this folder, then compared with
    it; the hit below was opened again by the writer of this entry):
    - GitHub repository search (11 queries) and code search (about 25 queries: names, ids,
      phrases). **Hit:** charlieoneill11/maths-releases, folder quadratic-differences, which has
      all six values W(x^2 + jx; 4), j = 2, 3, 4, 5, 6, 8 (see Sources). Also
      google-deepmind/formal-conjectures (states C_4 as open), ysmouhib repositories and
      zaprice/polyvdw: none of the values recorded here.
    - arXiv:2611.14913: v1 only, no ancillary files. alphaXiv: 4 searches, 30 hits looked at;
      nothing on these values. The math.CO listings were not walked day by day.
    - DataCite API, "polynomial van der Waerden" (18 records) and "quadratic van der Waerden" (4),
      all looked at; a combined query for 2026 was cut off after about 17. Only W(x^2; 4) = 58.
    - Papers that cite the sources: OpenAlex (5) and Crossref (20), all looked at; none has these
      values. MathWorld: only the nine values of arXiv:2611.14913. leapsinbounds.org and
      zerothesis.com: only arithmetic-progression van der Waerden numbers.
    - W. Gasarch's pages (gkkp.pdf, sq.pdf, justin.pdf, course slides of 2013, 2025 and 2026),
      through fetch summaries, not page by page: no exact four-colour value except W(x^2; 4) = 58.
    - Distance graphs and T-colourings: two web searches, 15 hits looked at by title; nothing.
    - **Could not be read, so no statement about them:** OEIS search, Zenodo's own search and API,
      Semantic Scholar, zbMATH. Not tried: Google Scholar, MathSciNet.
- **Sources opened (2026-12-13, read through a fetch tool's summary; re-read the PDF before
  any claim):**
  - Kumthekar, Gasarch, Regli, Whitehouse, arXiv:2611.14913 (dated Sept 2026 in the PDF,
    11 Nov 2026 per MathWorld). Table 1: exact W(P; 4) = 97 (x^2 + x), 49 (2x^2 + x),
    33 (3x^2 + x), 25 (2x^2 + 7x), 49 (x^2 + 7x), 29 (2x^2 + 9x), 57 (x^2 + 9x),
    41 (3x^2 + 7x), 17 (3x^2 + 11x). Lemma 4.2: W(x^2 + jx; 4) <= 97 for 1 <= j <= 8, by an
    exact DSatur-type search on [97]; no exact value or lower bound beyond the general
    (4/9)(|e| + |f|) + 1 is stated for j = 2, ..., 6, 8. Older upper bounds quoted:
    W(x^2 + 2x; 4) <= 66,287,711,296, W(x^2 + 3x; 4) <= 10,952,789. Cites W(x^2; 4) = 58
    (Canakci et al., SAT). Open question in the paper: the best constant C_4 with
    W(ex^2 + fx; 4) <= C_4(|e| + |f|) + 1, known 57 <= C_4 <= 64.
  - MathWorld, "Polynomial van der Waerden Number" (last modified 13 Nov 2026): lists only the
    nine values above for four colours.
  - Kumthekar, Gasarch, arXiv:2611.40205 (Aug 2026): two-colour Rado numbers of
    x - y = aP(z); not this problem.
  - Re-read 2026-12-13 (fetch tool summary of the PDF arxiv.org/pdf/2611.14913v1, on
    branch fm/b-qvdw): Definition 1.3 has distinct u, v of one colour with v - u = P(d), d in Z,
    P nonzero with P(0) = 0, and the equivalent graph form with D(P) = {|P(d)| : d in Z,
    P(d) != 0}; Lemma 4.2 proves W(x^2 + jx; 4) <= 97 for 1 <= j <= 8 by an exact DSatur
    search on [97] (Brelaz rule, colours up to permutation); no exact value and no
    simulated-annealing colouring is given for j = 2, ..., 6, 8. The fetch summary gives
    57 <= C_4 <= 64 in one place and strict inequalities in Section 4.
  - W. Gasarch, C. Kruskal, J. Kruskal, Z. Price, "High School Proofs for Better Bounds on the
    Quadratic van der Waerden Numbers" (notes, www.cs.umd.edu/users/gasarch/GKKZP/gkkp.pdf;
    footer Amer. Math. Monthly 121:1, 2014), opened 2026-12-13 via fetch summary: Appendix C
    gives only upper bounds for four colours, e.g. W(x^2 + 2x; 4) <= 66,287,711,296,
    W(x^2 + 3x; 4) <= 10,952,789, W(x^2 + 4x; 4) <= 104,019,598, W(x^2 + 5x; 4) <=
    126,618,751, W(x^2 + 6x; 4) <= 175,165,217, W(x^2 + 8x; 4) <= 1,663,987,249.
  - W. Gasarch, "Poly Van Der Warden's (PVDW) Theorem" (course slides, 12 Apr 2025,
    cs.umd.edu/~gasarch/COURSES/752/S25/slides/pvdwtalk.pdf), opened 2026-12-13: no numeric
    four-colour values.
  - Z. Price, "Elementary Upper Bounds for Polynomial van der Waerden Numbers" (George Mason
    University, advised by W. Gasarch; undated, `\date{\today}`), the file
    results/bounds.tex of github.com/zaprice/polyvdw (repo last updated 2020-01-26 per the
    2026-12-13 search), read 2026-12-14 in full as TeX. Definition: PW(c, {p}) with
    a, d in {1, ..., N} (d positive). It gives only upper bounds from "elementary
    configurations" (a rainbow K_4 plus a fifth vertex): PW(4, {x^2}) <= 1 + 290,085,289^2,
    PW(3, {x^2}) <= 1 + 41^2, and Appendix tables of four-colour upper bounds for
    A x^2 + B x with coprime (A, B) (e.g. x^2 + 2x: 66,287,711,296; x^2 + 3x: 10,952,789;
    x^2 + 4x: 104,019,598; x^2 + 5x: 126,618,751; x^2 + 6x: 175,165,217; x^2 + 8x:
    1,663,987,249, the same numbers as the GKKP notes' Appendix C) and of three-colour upper
    bounds. Its only exact value is PW(2, {x^2}) = 5; the abstract calls exact values
    "intractable". **It contains none of the six values here, nor any exact four-colour
    value**; it is not prior art for them.
  - W. Gasarch, C. Kruskal, J. Kruskal, Z. Price, "Combinatorial Proofs of Sane Bounds on Some
    Polynomial van der Waerden Numbers" (course notes,
    cs.umd.edu/~gasarch/COURSES/752/S25/notes/justin.pdf, undated), opened 2026-12-14 via
    fetch summary: three colours, exact W(x^2; 3) = 29, W(a x^2; 3) = 28a + 1,
    W(x^2 + x; 3) = 73, and an Appendix B of computer values for a x^2 + b x with
    0 <= a <= 5, -5 <= b <= 5 (some entries "?"); four colours, only the Appendix C upper
    bounds above. So small three-colour values are already in that source, and this problem
    does not target them.
  - arXiv:2611.14913 re-read 2026-12-14 (fetch summary of the PDF): no three-colour values or
    three-colour open problems; the lower bound 57 on C_4 comes only from W(x^2; 4) = 58
    (Canakci et al.) through Proposition 2.1 (W(E x^2; 4) = 57E + 1); Section 4 writes
    57 < C_4 < 64 and the Conclusion 57 <= C_4 <= 64 (only C_4 >= 57 and C_4 <= 64 are
    shown); no open question about specific (e, f) beyond determining C_4.
  - **C. O'Neill, M. Kirkby and "Astra", "The optimal constant for four-colour quadratic van der
    Waerden numbers", 25 November 2026**, charlesponeill.com/maths-releases/quadratic-differences/
    and github.com/charlieoneill11/maths-releases (folder quadratic-differences; first commit
    2026-11-25). README and LaTeX source (paper/main.tex, sha256 7f67c03c...34fa) opened
    2026-12-24; not found on arXiv. Theorem 2: W(x^2 + jx; 4) = 58, 97, 82, 81, 75, 89, 73, 49, 53
    for j = 0, ..., 8, with colourings printed and DRAT proofs of the upper bounds checked by
    drat-trim; its colourings were re-checked here, its DRAT files were not replayed. Theorem 1:
    W(ex^2 + fx; 4) <= 57|e| + 39|f| + 1 for all (e, f) != (0, 0), hence C_4 = 57. Also
    W <= 57e + 11f + 1 for e >= 6f > 0, and W <= 64e + 10f + 1 - 2 min(8f, e + f, 2e) for
    e, f >= 0 (not both 0) with f not in {e, 2e, ..., 8e}. A remark after the proof of Theorem 2
    names the graphs on 41 and 45 points that belong to 2x^2 + 3x and 2x^2 + 5x.
  - Canakci et al., arXiv:2312.01159, read 2026-12-24: W(x^2; 4) = 58; squares and cubes only.
- **What is known:**
  - Table 1 of arXiv:2611.14913 (nine values) and W(x^2; 4) = 58 (Canakci et al.).
  - W(x^2 + jx; 4) for j = 2, 3, 4, 5, 6, 8, C_4 = 57 and the general bound above: O'Neill, Kirkby
    and Astra, 25 November 2026. The run here was on 13 December 2026, so it is the later one.
  - W(2x^2 + 3x; 4) = (81 + 1)/2 = 41 and W(2x^2 + 5x; 4) = (89 + 1)/2 = 45 follow from that paper
    by Proposition 2.9 of arXiv:2611.14913: W(x^2 + fx; r) = 2 W(2x^2 + fx; r) - 1 for odd f.
  - W(5x^2 + 9x; 4) = 73 is not printed in a source read, but the methods of arXiv:2611.14913 reach
    it in a few steps: its Proposition 3.2 gives the lower bound, and an independent-set count on
    the 37 odd integers, as in its Theorem 2.10, gives the upper bound.
  - By the same Proposition 2.9, W(x^2 + 11x; 4) = 45 and W(2x^2 + 11x; 4) = 23 are one result.
  - Older, much larger upper bounds: the GKKP notes and Price's polyvdw paper. Small three-colour
    values: the GKKP notes (justin.pdf, Appendix B).
- **Verdict (2026-12-24): settled for the target; nothing here is claimed as new.** This replaces the
  verdict of 2026-12-14, which called the values new because the paper of 25 November had not been
  found. The six target values were published before the run here, so this problem reproduces them
  with its own colourings and its own exhaustive search. Two more values follow in one line from
  published ones and one is within reach of published methods. For the other recorded pairs no
  earlier source was found in the places listed above that could be read, but each is a plain finite
  computation that any SAT solver settles, and beside the published bound for all (e, f) it has no
  independent interest. So every claim in claims.toml has novelty "none".

## Target screen

Written on 2026-12-13, before the paper of 25 November 2026 was found; kept as the record of why
the target was picked. The gap it names was already closed then.

- **Why this target:** a named finite gap left by a 2026 paper, with tiny instances (at most
  97 vertices, 4 colours) and a plain pairwise check for the lower bound.
- **Best known and the gap:** W(x^2 + jx; 4) <= 97 for j = 2..8; j = 7 is exact (49) via the
  paper's Proposition 2.9; j = 2, 3, 4, 5, 6, 8 have no exact value.
- **What would count:** an exact value for any of the six j, with a verified colouring of
  [N - 1] and an independently checked proof for [N]. Partial: a lower bound alone (a
  colouring), or an upper bound below 97 alone. Secondary: exact values for further (e, f),
  and whether any (e, f) gives (W - 1)/(|e| + |f|) > 57 (that would raise the lower bound on
  C_4).
- **First attack:** SAT (CaDiCaL through python-sat) with vertex 1's colour fixed, then LRAT
  proofs for the UNSAT side. Screening probe only (2026-12-13, about 1 minute, not a result,
  no proof, script outside the repo): the same encoding reproduces all nine values of Table 1
  under the definition above and suggests W = 82, 81, 75, 89, 73, 53 for j = 2, 3, 4, 5, 6, 8.
- **Risk:** the instances look easy, so the authors or others may publish the values soon;
  re-search before any claim. drat-trim is not installed on this machine, so an independent
  exhaustive search in verify.py (backtracking, under 600 s) may be the better upper-bound
  check.

## Plan

search.py writes, per polynomial, the colouring of [N - 1] (a string of digits 0-3) and the
claimed N to result.json. verify.py rebuilds D(P) from the coefficients with integers,
checks every pair of the colouring, and re-proves that [N] has no proper 4-colouring by its
own exhaustive backtracking (DSatur order, colours tried in first-use order), without the
SAT solver. (Done 2026-12-13; see RESULT.md.)
