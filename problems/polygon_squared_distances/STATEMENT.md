# Least sum of squared distances in a convex polygon of given perimeter

- **Field:** discrete geometry (metric inequalities)
- **Source:** G. Larcher, F. Pillichshammer, "The Sum of Distances Between Vertices of a Convex Polygon with Unit Perimeter", Amer. Math. Monthly 115 (2008) 350-355, doi:10.1080/00029890.2008.11920535, p. 354, remaining open problem 1:
  "Give a best possible lower bound for T_n and a corresponding convex polygon."
  Second source, for closed polygons: A. Dumitrescu, "Metric inequalities for polygons", J. Comput. Geom. 4 (2013) 79-93, arXiv:0912.3929v4, Theorems 1 and 3.
- **Added:** 2026-12-27
- **Other AI projects on this source:** **one, and it was first:** A. Kravatskiy, alexlegeartis/MathNotSlop, `results/geometry/sharp-minimum-squared-vertex-distances` (https://github.com/alexlegeartis/MathNotSlop, commit 11982ad of 23 December 2026), has the same constant with a proof (Literature check). No other match is on this question. FlareZ123/sniper names a theorem of Pillichshammer on squared distances for points of given diameter, a different problem.

## Statement

Let n >= 3 and let x_1, ..., x_n be the vertices of a convex n-gon in the plane with perimeter 1. T_n is the sum of |x_i - x_j|^2 over all pairs i < j. Repeated vertices and angles of 180 degrees are not allowed; allowing them does not change the constant.

**Target.** The largest constant c_n with T_n >= c_n for all such polygons, and the polygons that come closest to it.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-26 and 2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml, fetched on 2026-12-27: both sources, "Pillichshammer", "sum of squared distances": no work on it.
  - OpenAlex: the 13 papers listed as citing the first source and the 3 citing the second, by title and abstract, and searches for the words of the problem. alphaXiv, two web search engines, GitHub code search: nothing with the constant (n^2-1)/(8n).
  - Not searched: Google Scholar, MathSciNet, zbMATH. Zenodo was searched only through web search.
  - 2027-01-01, six more repositories of other AI projects (now in prior-repos.toml): **an earlier proof of the constant was found.** A. Kravatskiy, "The Sharp Minimum of Squared Vertex Distances", alexlegeartis/MathNotSlop, `results/geometry/sharp-minimum-squared-vertex-distances`, commit 11982ad of 23 December 2026 (22:31, UTC+3), four days before this folder (27 December). The README, the proof and the list of references were read there;
    the proof was compared for its statements, not checked line by line. It proves that the infimum is (n^2 - 1)/(8n) for every n >= 3, with the same limiting triangle (base (n-1)/(2n), the other points at the midpoint of the base) and with equality for a convex polygon only for n = 3. It starts as ours does (the nearest boundary point, the equations at a minimum) and then compares turning angles.
    It credits the value to Januszewski, who asked in a summary of his work (an "Autoreferat", p. 15, not opened here) whether T_n is always greater than n/8 - 1/(8n), which is the same number, after his construction of 2012.
- **Sources:**
  - Both sources, opened 2026-12-26 and read.
  - Not opened, no copy found: P. Novotny, Geombinatorics XVIII(4) (2009) and XX(3) (2011) 115-116; J. Januszewski, Geombinatorics XX(3) (2011) 110-114; and **J. Januszewski, "A convex polygon with small sum of squared distances between its vertices", Geombinatorics XXI(3) (2012) 97-100**. By its title the last one may already have the extremal
    polygon, and even the constant. It has to be read before anything here is called new.
  - arXiv:2612.35033 (21 December 2026), read through its abstract: a relative of the problem for area measure, not this one.
- **What is known:** T_n > n/(4 pi^2) (first source) and 2n/(3 pi^2) (Januszewski 2011, as quoted by Dumitrescu, who calls it the current best); examples with n/8 (Novotny 2009, quoted there too). For closed polygons that need not be convex, Dumitrescu has the value 1/4 for even n and, for odd n, the star polygon with 1/(4 cos^2(pi/(2n))), which are the equality examples of Theorem 2; his lower bound is 1/8. The largest value of T_n is known (first source).
- **Verdict:** answered first by Kravatskiy (23 December 2026), with the value that Januszewski had proposed. The proof of Theorem 1 here was written without knowledge of that note and is a second one. What his note does not have: the bounds of Theorem 2 for closed polygons that need not be convex, and the checked polygons for n = 3 to 24.

## Target screen

- **Why this target:** a short question in a much-read journal with only a handful of follow-ups.
- **Best known and the gap:** between about 0.068 n and 0.125 n.
- **What would count:** the best constant for every n; or the best constant for large n.
- **First attack:** the sum is n times the moment about the centroid, so extra vertices go to the nearest boundary point; then few corners are left.

## Plan

A minimum exists for polygons with repeated and flat vertices. The equations at a minimum bound the perimeter when there are four or more corners, and triangles are done by hand. search.py writes polygons close to the bound; verify.py re-checks them with integers.
