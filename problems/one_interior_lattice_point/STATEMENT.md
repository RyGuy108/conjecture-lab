# Width, inradius, circumradius and diameter of convex sets with one interior lattice point

- **Field:** discrete geometry (lattice points in convex sets)
- **Source:** P. W. Awyong, P. R. Scott, "Circumradius-diameter and width-inradius relations for lattice constrained convex sets", Bull. Austral. Math. Soc. 59 (1999) 147-152, doi:10.1017/S0004972700032706, Conjecture, p. 150.
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the 27 repositories of prior-repos.toml.

## Statement

K is a compact convex set in the plane, w its (minimal) width, r its inradius, R its circumradius and d its diameter. Lattice points are the points of Z^2. A lattice point is interior if it is in the interior of K; others may be on the boundary.

**Conjecture of the source** (p. 150). If K has exactly one interior lattice point, then 2R - d <= sqrt2 (7/6 - sqrt3/2) = 0.4251... and w - 2r <= (sqrt2/12)(5 + sqrt3) = 0.7933..., with equality when and only when K is congruent to the equilateral triangle E_1 of Figure 4 there, whose altitude is (sqrt2/4)(5 + sqrt3) = 2.3801....

**Target.** Decide it, and find the largest values of w - 2r and 2R - d for these sets and the sets that attain them.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, the first four done twice on that day):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the source, "Awyong", "0004972700032706": nothing. One repository could not be updated and was searched in an older copy.
  - GitHub code search: "lattice constrained convex sets", "Awyong Scott lattice convex": a bibliography file and one unrelated text.
  - OpenAlex: the two works listed as citing the source; full-text search for "one interior lattice point" and similar phrases since 2000 (235 works, the first 30 seen by title), and for "Awyong" since 2003 (60 works, the first 30 seen by title). alphaXiv. Nothing on the conjecture.
  - Two web search engines, with "Awyong", "one interior lattice point", "inradius", "Zenodo", "counterexample": the source and other papers of the authors.
  - Not searched: Google Scholar, MathSciNet, zbMATH. Zenodo was searched only through web search and OpenAlex.
- **Sources:**
  - The source, opened 2026-12-27 and read. The two formulas of the conjecture were read from a scan.
  - B. Gonzalez Merino, M. Henze, "A remark on perimeter-diameter and perimeter-circumradius inequalities under lattice constraints", arXiv:1310.6534, one of the two citing works: read; it is about sets without interior lattice points.
  - G. Averkov, G. Codenotti, A. Freyer, K. Huang, arXiv:2604.27260 (2026), on the lattice width of sets with one interior lattice point: read in parts; it does not treat the Euclidean width, the inradius or the circumradius.
  - P. R. Scott's page on sets with one lattice point, https://paulscott.info/lattice-points/10latticepoints.html: read; it gives w <= 1 + sqrt2 and does not mention the conjecture.
  - **Not opened:** P. W. Hillock, P. R. Scott, "Inequalities for lattice constrained planar convex sets", J. Inequal. Pure Appl. Math. 3(2) (2002), article 23, the other citing work (the site refused). Table 6.1, p. 7, seen on 2026-12-28, lists both bounds, 0.425 and 0.793, as conjectures; the rest was not read. P. W. Awyong's thesis, "Convex sets with lattice point constraints", University of Adelaide 1996:
    chapter 9, which has the conjecture, was not in the text we could read. P. R. Scott, Quart. J. Math. Oxford 36 (1985) 105-111: its theorem is used as quoted in the source.
- **What is known** (source): for all planar convex sets 2R - d <= (2/3)(2 - sqrt3) w and w - 2r <= w/3. Equality in the second holds only for equilateral triangles, in the first only for sets that contain an equilateral triangle of altitude w (PROOF.md, Lemma 1); w <= 1 + sqrt2 for sets with one interior lattice point (Scott 1985). So the conjecture was open only for sets wider than E_1, that is for 2.3801... < w <= 2.4142... (source, p. 151).
- **Verdict:** a conjecture of 1999 for which no solution was found in the places above, with one citing paper unread. This folder adds a counterexample and a written proof of the best bounds.

## Target screen

- **Why this target:** a small named conjecture with two citing works.
- **Best known and the gap:** w - 2r <= (1 + sqrt2)/3 = 0.8047... and 2R - d <= 0.4312... follow from the known inequalities; E_1 gives 0.7933... and 0.4251....
- **What would count:** a set that beats E_1; or a proof of the conjecture; or the exact maxima.
- **First attack:** both quantities are largest, for given width, for equilateral triangles; so look for the largest equilateral triangle with one interior lattice point.

## Plan

search.py goes through equilateral triangles with a lattice point on each side. verify.py checks the best one, and the case check of the proof, with integers only.
