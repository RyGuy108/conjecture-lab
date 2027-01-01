# How large can the yolk of a spatial election be?

- **Field:** social choice (spatial voting), with convex geometry
- **Source:** C. A. Tovey, "The almost surely shrinking yolk", Math. Social Sciences 59 (2010) 74-87, doi:10.1016/j.mathsocsci.2009.09.006, read in the author's version of July 2009, https://isye.gatech.edu/~ctovey/publications/papers/yolkshrink.pdf, section 6, p. 17:
  "The results on non-shrinkage suggest some extremal problems: given m and n, for what configuration of n points within a unit ball in ℜ^m is the yolk radius maximal? Given m, for what probability distribution µ, restricted to have support within a unit ball in ℜ^m, is the expected sample yolk radius r(µ_n) maximal as n → ∞?"
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the 27 repositories of prior-repos.toml, searched on 2026-12-27 and 2026-12-28.

## Statement

The voters are n points of R^m, called ideal points; repetitions are allowed. A hyperplane is median if each of its two closed sides holds at least n/2 of the voters. The yolk is a smallest ball that meets every median hyperplane, and r is its radius. (This is the definition of the source, p. 4, for even and odd n.)

**Target.** For given m and n, the largest value r_max(m, n) of r for n voters in a closed ball of radius 1, and all configurations with this value.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the source, and the terms "yolk", "Feld, Grofman", "median hyperplane", "Tovey": nothing on the question (Tovey is cited for other papers, and "yolk" occurs only in encoded data and as a name in programs).
  - GitHub code search: "yolk radius" (40 files, of which the first 8 were looked at: a demonstration program, a library for spatial voting, lists of papers, and eggs), "yolk" "median hyperplane" (10, the same projects). GitHub repository search: "yolk spatial voting" and "yolk radius majority": 0 each.
  - OpenAlex: the 8 works that cite the source, by title; "spatial voting" with yolk since 2016: 10 works together with the other solution points. alphaXiv ("yolk radius", "median hyperplane", "enclosing ball") and two plain web searches: nothing on the largest radius in a ball beyond the paper of 1988 below.
  - Repeated on 2026-12-28, also for the hyperbolic form: `conjecture-lab prior` with the source and "yolk", "median hyperplane", "Feld, Grofman", "ideal triangle": nothing on the question (two of the 27 copies could not be updated and were searched as they were on 2026-12-27). GitHub code search: "yolk radius" (42 files, the first 8 seen), "median hyperplane" yolk (11), "median hyperplanes" "hyperbolic" (0). GitHub repository search: "yolk spatial voting", "yolk radius majority", "median hyperplanes hyperbolic": 0 each.
    OpenAlex: the 8 works that cite the source, and 17 works since 2016 for yolk with "spatial voting" or "median hyperplane", "median hyperplanes" with hyperbolic, and halfspace depth with hyperbolic, by title. alphaXiv ("yolk radius", "median hyperplane", "spatial voting") and one web search ("largest yolk radius voters in unit ball R^m odd number of voters bound median hyperplanes hyperbolic Klein model"): nothing beyond the paper of 1988 and the paper of Hu and Bailey below.
  - Repeated on 2026-12-31: `conjecture-lab prior` with the source and "yolk", "median hyperplane", "Feld, Grofman", "ideal triangle" in 29 repositories (two of them in an older copy): nothing on the question. GitHub code search: "yolk radius" (42 files, the first 12 seen by name), "median hyperplane" yolk (11), "median hyperplanes" hyperbolic (0). OpenAlex: 53 works since 2010 on the yolk in voting, its radius, size and centres, by title; the only ones of 2026 on voting are the journal version of Hu and Bailey and arXiv:2611.18468, on another question. The preprints of hexagonmath.org with the words yolk or "spatial voting": none. alphaXiv and one web search: the papers named here and works on other questions.
  - Not searched: Google Scholar, MathSciNet, zbMATH, and Zenodo's own search (only through a web search).
  - A separate check through a browser, 2027-01-01: searches for the yolk radius and for median hyperplanes found neither the largest radius in dimension m nor an answer to the question of the source (section 6, p. 17 of the author's copy). Of Bailey's paper only the abstract was seen (on the dimension of the set of centres). Not read: the full texts of Koehler and of Bailey. Limits of the whole check: the lists of citing works are incomplete, MathSciNet gave no usable list, zbMATH asked for a human check, and there was no full sweep of Zenodo or of arXiv for October to December 2026. Its report was used here; the pages were not opened again.
- **Sources, opened 2026-12-27:**
  - The source, in full. Its section 4 has the example of three equal masses at the corners of an equilateral triangle, with yolk radius 1/2 in the limit.
  - S. L. Feld, B. Grofman, N. Miller, "Centripetal forces in spatial voting: on the size of the yolk", Public Choice 59 (1988) 37-50, https://sites.socsci.uci.edu/~bgrofman/, file R29, in full. They take n odd. p. 39: "While our results hold for any number of dimensions unless otherwise specified, our illustrations and terminology will be two-dimensional." p. 40: "Theorem 1: The radius of the yolk is at most one half of the radius of any circle which includes all voter ideal points."
    The appendix (p. 42) states and proves it "in two dimensions", from three median lines tangent to the yolk and the inequality between the two radii of a triangle. p. 42-43: "In two dimensions, the radius of the yolk r can equal r_p/2 only if there are just three ideal points forming an equilateral triangle, or all ideal points are 'piled on top of each other' at just three locations (with fewer than half of the ideal points at any one location) likewise forming an equilateral triangle."
  - R. Hu, J. P. Bailey, arXiv:2410.10788 (Social Choice and Welfare 2026), searched for the words of the question: it compares the yolk with the smallest ball that meets the median hyperplanes through m voters, and does not bound the radius by the size of the set of voters.
  - G. Louvet, D. Paindaveine, "Halfspace depth on metric spaces: axioms and geometry", arXiv:2612.28949v1 (17 December 2026), extracts read on 2026-12-28: it uses Klein's model for the halfspace depth in hyperbolic space and shows that some point has depth at least 1/(d + 1) there (Propositions 4.6 and 4.7). Nothing in the extracts on a ball that meets all half spaces or hyperplanes of mass 1/2.
- **Not read:** J. G. Ratcliffe, Foundations of Hyperbolic Manifolds (section 6.1 is cited through the paper of Louvet and Paindaveine); J. P. Bailey, "On the dimension of the set of yolk centers", Oper. Res. Lett. (2023), doi:10.1016/j.orl.2023.11.004; D. H. Koehler, Soc. Choice Welf. 7 (1990) 231-245; the journal version of the source (only the author's version).
- **What is known:** in the plane, for odd n, r is at most half the radius of the enclosing circle (1988). The source cites this paper and asks its question for all m and n without mentioning the bound.
- **Verdict:** partly settled. The bound in the plane is known. The words of 1988 can be read as announcing the bound 1/2 for every dimension, but the proof covers the plane only. Nothing found for higher dimensions, for even n, or for the list of extremal configurations, in the places above. This folder adds written proofs of the bound 1/2 for odd n in dimension 3 and 4 and for up to five voters in every dimension, of the bound sqrt((n - 1)/(3n - 1)) for odd n in every dimension, of the value for even n, and a description of all extremal configurations in dimension 2 and 3. The list of 1988 for the plane turns out to be incomplete from five voters on. The largest value for m >= 5 and odd n >= 7 stays open.

## Target screen

- **Why this target:** the yolk bounds how far majority rule can wander, and its size in relation to the spread of the voters is the first question about it.
- **Best known and the gap:** 1/2 in the plane for odd n; for other dimensions nothing but the trivial bound 1.
- **What would count:** the largest value for all m and n, or for one dimension; the list of all extremal configurations.
- **First attack:** write the radius as the least largest distance from the convex hulls of all majorities, and use Helly's theorem. This settled dimension 3. For dimension 4 the ball of the voters is read as a model of hyperbolic space, so that both centres can be put at one point.

## Plan

search.py writes extremal configurations with whole-number coordinates. verify.py computes the yolk radius of each from the definition in exact arithmetic. The theorems are proved by hand.
