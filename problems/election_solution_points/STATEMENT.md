# Which solution points of a spatial election are unique?

- **Field:** social choice (spatial voting), with plane and space geometry
- **Source:** C. A. Tovey, "The finagle point and the epsilon-core: a comment on Bräuninger's proof", J. Theoretical Politics 23 (2011) 135-139, doi:10.1177/0951629810390901, read in the author's copy of 12 August 2010, https://www2.isye.gatech.edu/~ctovey/publications/papers/brauningercomment.pdf, p. 3:
  "The Finagle point is defined as the point at which f(x) is minimized (though, strictly speaking, it has never been shown that arg min f(x) occurs at a single point)."
  Second source: Z. Nganmeni, "Essais en théorie des jeux et choix social", thesis, Université de Cergy-Pontoise 2016, https://theses.fr/2016CERG0810/document, p. 112 (accents restored, the text comes through a reader that garbles them):
  "Toutefois, l'unicité du point fort demeure une question ouverte en dimension 3 ou plus. De même, l'unicité du Finagle point [101] en dimension 2 ou plus, est une question ouverte [97]. L'unicité du ε*-cœur [28], [98] est également non établie."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the 27 repositories of prior-repos.toml, searched on 2026-12-27 and 2026-12-28.

## Statement

The voters are points v_1, ..., v_n of R^m, called ideal points; repetitions are allowed. A point y beats x under majority rule if more than half of the voters are strictly closer to y than to x. Win(x) is the set of the points that beat x. A core point is a point that nothing beats.

- The finagle radius f(x) is the least d >= 0 such that for every y other than x some point x' with |x' - x| <= d is not beaten by y. (Tovey writes this as x' ≽ y: at least half of the voters are not farther from x' than from y.) A finagle point is a point where f is least.
- A strong point, or Copeland winner, is a point x for which Win(x) has the least volume.
- The epsilon radius eps(x) is the least e >= 0 such that for every y at least half of the voters v have |v - x| <= |v - y| + e. The eps\*-core is the set of the points where eps is least.

(The definition of the epsilon radius is that of Tovey's paper of 2010 below, p. 1: "a point x ∈ ℜ² is in the ϵ-core if for all y ≠ x, ||v − x|| ≤ ||v − y|| + ϵ for a simple majority (at least |V|/2) of voters v ∈ V".)

**Target.** For an odd number of voters, in each dimension m >= 2: is there only one finagle point, only one strong point, only one point in the eps\*-core?

Tovey states his definitions for the plane and an odd number of voters, and one theorem for all dimensions. The thesis asks for all dimensions. There is no Lean statement.

PROOF.md treats these questions for every proper simple game, that is, for a family of winning sets of voters of which any two have a common voter. Majority rule with an odd or even number of voters and weighted votes are examples.

## Literature check

- **Searches** (2026-12-27):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: both sources, and the terms "finagle", "spatial voting", "median hyperplane", "yolk radius", "Owen and Shapley": nothing on the question (one file uses the words "median hyperplane" for another subject).
  - GitHub code search: "finagle point" (2 files, both lists of publications or passages of arXiv:1902.04735), "finagle radius" (0), "solution points" election "finagle" (0), "epsilon-core" voting spatial unique (5, all bibliographies); one query, "win set" "strong point" spatial voting, was refused by the site. GitHub repository search: "finagle point voting", "strong point win set voting", "spatial election epsilon core", "yolk spatial voting": 0 each.
  - OpenAlex: full text "finagle point": 23 works, seen by title; "spatial voting" with strong point, finagle, epsilon-core or yolk since 2016: 10 works; the 11 works that cite the first source. alphaXiv and two plain web searches: nothing that answers the question.
  - Repeated on 2026-12-28 for the eps\*-core in the plane: `conjecture-lab prior` with the sources of this folder and "epsilon-core", "finagle", "spatial voting", "win set": nothing (two of the 27 copies could not be updated and were searched as they were on 2026-12-27). GitHub code search: "finagle point", "epsilon-core" "spatial voting", "epsilon core" voting unique plane Tovey: only this repository, a list of publications and extracts of arXiv:1902.04735. GitHub repository search: "finagle point voting", "epsilon core spatial voting", "spatial election epsilon core uniqueness", "yolk spatial voting": 0 each.
    alphaXiv ("epsilon-core", "finagle point", "spatial voting") and one web search: nothing on the number of points or of local minima.
  - Not searched: Google Scholar, MathSciNet, zbMATH, and Zenodo's own search (only through a web search).
- **Sources, opened 2026-12-27:**
  - Both sources: the first in full, the second searched by keywords in the text of all its pages, with the passages on these points read.
  - E. F. Tchouante Ngamo, thesis, CY Cergy Paris Université 2023, https://theses.fr/2023CYUN1159/document, p. 48, footnote 1, searched by keywords: "We think that the strong point may not be unique. It is possible to have two different points for which the winset have the same Lebesgue measure".
  - C. A. Tovey, "A finite exact algorithm for epsilon-core membership in two dimensions", Math. Social Sciences 60 (2010) 178-180, author's copy of 16 August 2010, https://www2.isye.gatech.edu/~ctovey/publications/papers/epscoremembership.pdf, in full (again on 2026-12-28). p. 1: "If the function ϵ(x) were strictly convex this would lead to a convergent algorithm to compute ϵ∗ and the corresponding point." p. 4, section 5: "Here is a counterexample to convexity, in which the function ϵ(x) has at least three local minima", with the five voters
    (4, 8), (6, 3), (11, 14), (1, 5), (9, 2.5), and "the smallest level set is disconnected, which makes it clear that there are multiple local minima." This does not agree with Theorem 1 of PROOF.md. The values printed for the three places are 0.261, 0.235 and 0.251; the exact lower bounds of verify_plane.py are 0.798, 0.643 and 1.005. PROOF.md, section 5, shows this by hand and says where the printed numbers may come from. That the function is not convex is right. The journal version was not read.
  - The program epscore5.c on the same author's page, https://www2.isye.gatech.edu/~ctovey/publications/papers/epscore5.c, read as text on 2026-12-28 and not run. It has the same five voters, with the comment "above is my nonconvex case".
  - S. L. Feld, B. Grofman, N. Miller, Public Choice 59 (1988) 37-50, in full: the boundary of the win set on a ray is at twice the distance of the median line (p. 40), which is formula (1) of PROOF.md for majority rule.
  - M. Martin, Z. Nganmeni, C. A. Tovey, THEMA working paper 2019-02 ("Dominance in spatial voting with imprecise ideals"), searched for the words of the question: only the yolk. arXiv:2611.18468 (November 2026), the same: nothing.
- **Not read:** A. Wuffle, S. L. Feld, G. Owen, B. Grofman, Amer. J. Political Science 33 (1989) 348-375 (where the finagle point comes from); G. Owen, L. S. Shapley, Int. J. Game Theory 18 (1989) 339-356; G. Owen, Math. Social Sciences 19 (1990) 269-279, and his chapter "The finagle point for characteristic function games" (1992); M. Martin, Z. Nganmeni, Oper. Res. Lett. 47 (2019) and 48 (2020) 336-341; Z. Nganmeni, C. A. Tovey, "The finagle point is close to the yolk",
  Oper. Res. Lett. 51 (2023) 501-506 (the publisher and HAL refused the tool); M. Martin, Z. Nganmeni, C. A. Tovey, "On the uniqueness of the yolk", Soc. Choice Welf. 47 (2016) 511-518 (abstract only). Any of these may hold Lemma 1 or Theorem 2 of PROOF.md, whose proof is short.
- **What is known:** in the plane the strong point is unique (Owen and Shapley 1989, as quoted in the thesis). The yolk, a related ball, is unique in the plane for an odd number of voters and not always in space (Martin, Nganmeni and Tovey 2016, abstract). For three voters the finagle point is known (thesis, p. 104).
- **Verdict:** open in both sources; nothing found that answers it in the places above, but papers that could hold parts of the answer were not read. This folder adds written proofs for all six cases (plane or higher dimension, three kinds of points); for the strong point in the plane the result was known. The answers in the plane need an odd number of voters or the absence of a core point.

## Target screen

- **Why this target:** the three points are used to predict the outcome of votes, and the authors who work with them say that they do not know whether each is one point.
- **Best known and the gap:** the strong point in the plane is settled; the other five cases are open in the sources.
- **What would count:** a proof or a counterexample for each case.
- **First attack:** the finagle radius as the radius of the largest ball in the win set; symmetric voters in space whose symmetry has no fixed best point.

## Plan

search.py writes nine voters in space and a finite list of cubes that shows that a point off the plane of symmetry is better than every point in it. verify.py re-checks the list in whole numbers. verify_plane.py checks bounds for the five voters of the printed example. The uniqueness theorems are proved by hand.
