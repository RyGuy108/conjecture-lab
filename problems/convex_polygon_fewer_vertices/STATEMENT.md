# Convex polygons with fewer vertices inside and around a convex polygon

- **Field:** discrete geometry (areas of convex polygons)
- **Source:** D. Ismailescu, M. J. Kim, E. Wang, "On the maximum area of inscribed polygons", Elem. Math. 76 (2021) 45-61, doi:10.4171/em/442, arXiv:2104.12172, section 1, with a question of R. Fleischer, K. Mehlhorn, G. Rote, E. Welzl, C. Yap (Algorithmica 8 (1992) 365-389). P is a convex n-gon and Q a largest convex m-gon in it: "How small can Delta(Q)/Delta(P), the ratio of the areas of these two polygons, be?" (Delta is the area.)
  - For polygons around P: S. Hong, D. Ismailescu, A. Kwak, G. Y. Park, Period. Math. Hungar. 87 (2023) 394-403, doi:10.1007/s10998-023-00527-4, arXiv:2108.00326, abstract: "given integers 3<=n<=m-1, find the value or an estimate of r(n,m)=max...", the largest value over convex m-gons of the least area of a convex n-gon around the m-gon, divided by its area.
- **Added:** 2026-12-31
- **Other AI projects on this source:** one match in the 27 repositories of prior-repos.toml. 1337isnot1337/solved-conjectures, results/erdos-purdy-straus-areas (26 December 2026), quotes Theorem 2.2 of the source, the largest triangle in a convex pentagon, for a question of Erdős, Purdy and Straus on triangles spanned by n points. It does not treat the question here. Its Appendix B has a proof of our Lemma 1.

## Statement

A convex n-gon has n vertices, all of them corners; n, m, k are integers, n, m >= 3, k >= 1. All polygons are in the plane.

    f(n, m) = the infimum over convex n-gons P of (largest area of a convex polygon with at most m vertices inside P)/(area of P)
    g(n, m) = the supremum over convex n-gons P of (least area of a convex polygon with at most m sides around P)/(area of P)

("At most" makes no difference for m <= n inside, since vertices can be added.) A polygon is affinely regular if it is the image of a regular one under an invertible affine map.

**Target.** Find f(n, n - k) and g(n, n - k): for which n and k are they the values of the regular n-gon,

    1 - (4k/n) sin^2(pi/n)   and   1 + (k/n) tan(pi/n) tan(2 pi/n) ?

**What is shown here** (PROOF.md, Theorems 1 to 3):

1. f(n, n - k) = 1 - (4k/n) sin^2(pi/n) for all n >= 24k/7 (n >= 4), attained only by affinely regular polygons; also for n >= N_k with N_1, ..., N_12 = 4, 6, 10, 13, 17, 20, 24, 27, 30, 34, 37, 41. For k = 2 this and the known value of f(5, 3) cover all n >= 5.
2. The formula is false for 2k < n <= 3k - 2; for (n, k) = (77, 26), (89, 30), (135, 45), so at n = 3k - 1 and n = 3k; and for all large n with 2k <= n <= 3.098 k, so at n = 3k + c for every integer c and all large k. There f(n, n - k) is smaller.
3. g(n, n - k) = 1 + (k/n) tan(pi/n) tan(2 pi/n) for k >= 2 and n >= 5k - 1, and for k = 1 and n >= 8, attained only by affinely regular polygons. For 2k < n <= 3k - 2 and n >= 11 g(n, n - k) is larger.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27 and 2026-12-28):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml (2026-12-28): the sources, "affinely regular", "Ismailescu", "2611.33233", "inscribed polygons", "circumscribed polygon", "Gronchi", "affine perimeter", "largest area inscribed", "fewer vertices". Found: the match above; aliromman/math, conjectures/StrausBoundaryPolygon (a conjecture of Straus of 1978 on largest m-gons with a side on the boundary, false for m = 4);
    Toolbloxindex/solved-problems, research/kuperberg-chord-conjecture (quadrilaterals around polygons, T. Correia, Zenodo 24944320). An earlier search with other words found k = 1 outside in lefttosolve2/open-math-agents, in Lean. Nothing on k >= 2 for general n.
  - OpenAlex: all works listed as citing Ismailescu, Kim and Wang (3), Trela (1), Hong and others (6), Gronchi and Longinetti (16); phrase searches. alphaXiv, web search engines, GitHub code search, Zenodo through its search: nothing on leaving out two or more vertices or sides for general n.
  - Repeated on 2026-12-31, just before this folder was added: `prior` in all 29 repositories (aadrianvv/kiwi-math-slopdrop and lefttosolve2/open-math-agents not in their newest state) with the three arXiv numbers and "Ismailescu", "affinely regular", "inscribed polygons", "affine perimeter", "fewer vertices", "largest quadrilateral"; OpenAlex for 2026 (21 titles) and the works citing Ismailescu, Kim and Wang (3); alphaXiv; a web search engine; GitHub code search: nothing new on the question.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
  - A separate check through a browser, 2027-01-01: Theorems 2.2 and 3.2 of arXiv:2104.12172 (f(5, 3) = 1/sqrt5 and f(6, 4) = 2/3, pp. 5 and 8) and p. 273 of Gronchi and Longinetti (one vertex or side left out) were read. The descriptions on Zenodo of 24617073 and 24757847 (Hendren) and 24575634 (Schubr): the first and the last are on local stability, the second on the least area of a triangle. By these descriptions they do not settle leaving out several vertices. Not verified: Theorem 2.2 of the journal version of Hong and others. Not read: Fleischer and others; of Meyer and Reisner only the title data were seen. Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources** (opened 2026-12-28 unless it says otherwise):
  - Ismailescu, Kim, Wang, arXiv:2104.12172: read in full.
  - Hong, Ismailescu, Kwak, Park: arXiv:2108.00326v1 opened; the journal version was seen only in excerpts. The value conjectured in the arXiv version, 1 + tan(2 pi/n)/(n cos(pi/n)), is a misprint: it gives 4/3 instead of 7/6 for n = 6.
  - D. Trela, "The smallest vertex triangle in a fixed polygon", arXiv:2611.33233 (24 November 2026): read in full.
  - V. Vígh, arXiv:2610.08168 (October 2026): opened; it is about quadrilaterals around convex bodies.
  - Y. Du, R. Ding, Elem. Math. 63 (2008) 88-96, and Y. Du, H. Feng, H. Tan, Int. J. Appl. Math. 26 (2013) 701-712: read in full.
  - Fleischer and others (1992): not opened; the question is quoted from Ismailescu, Kim and Wang.
  - **Not opened, first of all:** P. Gronchi, M. Longinetti, "Affinely regular polygons as extremals of area functionals", Discrete Comput. Geom. 39 (2008) 273-297 (the site refused). It treats one vertex or one side by its abstract. The parts seen on 2026-12-28 (p. 273 and around Theorem 4.1) are about single triangles, with nothing on two or more vertices, but it was not read in full.
  - **Not opened:** L. Fejes Tóth, Lagerungen in der Ebene, 2nd edition 1972 (its inequality is quoted from Trela); A. Rényi, R. Sulanke 1963; Du and Ding 2006 (pentagons in convex n-gons; abstract only); E. G. Straus 1978, and Erdős, Purdy, Straus, Discrete Math. 40 (1982) 45-52, Problem 3.5 (known from aliromman/math).
    Notes of Hendren on Zenodo, 24617073 (stability of the smallest ear) and 24757847 (small triangles), and of Schubr, 24575634 (quadrilaterals around convex bodies): the files could not be opened or read, known by title and abstract only.
- **What is known:**
  - *One vertex.* f(n, n - 1) = 1 - (4/n) sin^2(pi/n) for every n: Trela, Proposition 4.1, from the inequality of L. Fejes Tóth on affine perimeters. This inequality is our Lemma 1, on the sum of the cube roots of the corner triangles. It also follows from the inequality for the product of these triangles (Rényi and Sulanke 1963, Gronchi and Longinetti 2008, as quoted).
  - *One side.* g(n, n - 1) = 1 + tan(pi/n) tan(2 pi/n)/n for n >= 6: Gronchi and Longinetti, as quoted in Theorem 2.2 of the journal version of Hong and others (known from excerpts only; in arXiv:2108.00326v1 2.2 is a conjecture and Gronchi and Longinetti are not named there). g(5, 4) and g(6, 5) are in Hong and others.
  - *Small cases.* f(5, 4), f(5, 3) = 1/sqrt5, f(6, 5), f(6, 4) = 2/3 and f(6, 3) = 4/9 (Ismailescu, Kim and Wang, and the papers they quote), and f(n, m) >= m/n for m >= 5.
  - *Regular polygons that are not the worst.* The largest m-gons in regular n-gons are known (Du and Ding 2008, Lemma A, for m = 4; Du, Feng and Tan 2013, Lemma 1, for all m). These papers use them as upper bounds for f(n, m) (Theorem 3 of the second), so f(n, n - 1) and f(n, n - 2) are at most the values in the formula, Theorem 5 of the first and Theorem 4 of the second. Their lower bounds are 1/(2 - f(n - 1, n - 2)) for f(n, n - 1), 1/(3 - 2 f(n - 2, n - 3)) for f(n, n - 2), and (m/(2 pi)) sin(2 pi/m) for f(n, m); none of them reaches the formula.
    The remark there that the regular value decreases with n for fixed m is not right: for m = 4 it is 0.667 for n = 6 and 0.707 for n = 8. With a small corner cut off a regular polygon with fewer vertices this already refutes the formula for some pairs; Theorem 2 (a) is of this kind. D. Ireland, "Regular polygons and the convex hull of two touching copies", github.com/dylanireland/convex-hull-second-copy, commit 058c721 (24 December 2026, opened 2026-12-28), says so for m = 4: the regular n-gon is not the worst for any n >= 7 that is not of the form 4j + 2. Of the pairs (n, k) here this gives (7, 3) and (8, 4); for larger n it is about n < 2k.
    The paper also shows that only affinely regular hexagons reach f(6, 4) = 2/3.
  - *Published close by since October 2026:* Vígh (quadrilaterals around convex bodies), Trela (the case k = 1 inside and the use of Fejes Tóth's inequality for it), Ireland (m = 4, just above), and Hendren (the smallest ear, not read). In what could be read there is nothing on the formula for general n and k >= 2.
- **Verdict:** partly settled in the literature (k = 1, and n <= 6 inside). For k >= 2 and general n nothing was found in the places above, which leave out the usual review databases and one paper that could contain more. This folder adds written proofs for two ranges and polygons for which the formula fails, reviewed for correctness by account D on another model (RESULT.md, Review). Nothing is called new.

## Target screen

- **Why this target:** a question of 1992 with a simple statement, repeated in 2021 and 2023, answered inside only for one vertex and for n <= 6.
- **Best known and the gap:** the case k = 1; for k >= 2 single small cases and the bound m/n.
- **What would count:** the exact value for a range n >= Ck; or a polygon worse than the regular one there.
- **First attack:** leave out k vertices, no two adjacent, whose corner triangles are small together; bound the least such sum by linear programming duality and an inequality for all corner triangles.

## Plan

Written proofs for the ranges. search.py writes three polygons with integer coordinates, two defects for the case of large n, and the ranges of two finite checks; verify.py checks them with whole numbers and fractions. check_lemmas.py tests the steps of the proofs.
