# Lengthening all edges of a simplex: the sharp volume bound in every dimension

- **Field:** metric geometry (volumes of simplices)
- **Source:** R. E. Schwartz, "Lengthening a tetrahedron", Geom. Dedicata (2014), doi:10.1007/s10711-014-0007-y, arXiv:1407.4104v5 (there with the title "Unit Lengthenings of Tetrahedra"). p. 6: "It would be nice to find a conceptual proof of Theorem 1.4, because my techniques are unlikely to be feasible in higher dimensions." and "It would be very nice to prove hyperbolic or spherical versions of these results, and then
  deduce the Euclidean results as limiting cases. I have no idea how to do this."
- **Added:** 2026-12-28
- **Other AI projects on this source:** no match in the 27 repositories of prior-repos.toml.

## Statement

X is a nondegenerate simplex in R^n, n >= 2, with edges d_ij and mean edge dbar; t > 0. X_t is the simplex with the edges d_ij + t.

**Target 1.** X_t exists and vol(X_t)/vol(X) >= (1 + t/dbar)^n, with equality only for the regular simplex. For n = 3 this is Theorem 1.1 of the source (computer proof, stated for t = 1, which gives every t by scaling); for other n the source has vol(X_t) > vol(X) (Theorem 1.2). The source does not state the general case as a question; it wishes for a conceptual proof of its Theorem 1.4, where only some of the edges grow, since its own method is unlikely to work in higher dimensions. Theorem 1.4 is not treated here.

**Target 2.** The same for simplices in hyperbolic and spherical space: does the longer simplex exist, and is its volume larger?

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27 and 28, the first two done on both days):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: "1407.4104", "Finsler-Hadwiger", "Lengthening a tetrahedron", "Neuberg-Pedoe", "Leng Gangsong", "metric addition": nothing on simplices. One repository could not be updated and was searched in an older copy.
  - OpenAlex: the three works listed as citing the source (two by Schwartz, a book chapter by Maehara and Martini) and the eleven citing Leng 1997, by title and abstract; searches for inequalities between edge lengths and volumes of simplices. alphaXiv, two web search engines, GitHub code search. Nothing on lengthening all edges beyond the source.
  - Not searched: Google Scholar, MathSciNet, zbMATH (only the reviews copied to the MaRDI portal), the Chinese journals on simplex inequalities.
- **Sources read:**
  - The source, opened 2026-12-27.
  - I. Rivin, arXiv:math/0308239: Remark 3.6 and Corollary 4.3 are close in method and do not contain the result.
  - L. Yang, J.-Z. Zhang, "A generalisation to several dimensions of the Neuberg-Pedoe inequality, with applications", Bull. Austral. Math. Soc. 27 (1983) 203-214, doi:10.1017/S0004972700025673, opened 2026-12-28. Two simplices with a_ij <= b_ij, the second without obtuse dihedral angles, have V(A) <= V(B) (Theorem 2). In the hyperbolic plane that fails (Theorem 3.1), so Theorem 3 of PROOF.md
    needs that all edges grow by the same amount. No powers and no equal lengthening of the edges.
  - S. Yang, Math. Inequal. Appl. 4 (2001) 625-630, doi:10.7153/mia-04-55, opened 2026-12-28. It quotes from Leng 1997 (below), for 0 < theta <= 1, an inequality between the powers a_ij^(2 theta) of the edges of two simplices and their volumes. With two equal simplices it bounds (sum a_ij^(2 theta))^2 - 2 sum a_ij^(4 theta) from below by a constant times V^(4 theta/n). For n = 2 the
    left side is 16 times the squared area of the triangle with edges a_ij^theta, and this is Theorem 1 (c) of PROOF.md; for n >= 3 it is not the volume of that simplex.
  - K. Wirth, A. Dreiding, Elem. Math. 68 (2013), conjecture on p. 64 (existence for n = 3), settled by the source.
- **Not opened, and important:** G. Leng, "Inequalities for edge lengths and volumes of two simplexes", Geom. Dedicata 68 (1997) 43-48, doi:10.1023/A:1004910326914 (known here only from the quotation above and its zbMATH review); S. Yang, W. Wang, J. Inequal. Appl. 2015, 56, doi:10.1186/s13660-015-0572-0 (Finsler-Hadwiger inequalities for simplices; opened, but without its formulas);
  D. Wu, G. Leng, Y. Zhou, "Inequalities for vertex distances of two simplices", J. Math. Anal. Appl. 300 (2004), doi:10.1016/j.jmaa.2001.11.001; J. Pan, X. Zuo, Heliyon 2023, doi:10.1016/j.heliyon.2023.e22418; L. Yang, H. Shen 1992, H. Su 1993, Zhu 2000 (in Chinese); D. Mitrinovic, J. Pecaric, V. Volenec, Recent Advances in Geometric Inequalities, chapter XVIII;
  A. Oppenheim 1974 and Ji Chen 1989 (n = 2). One of them may have Theorem 1 (c) of PROOF.md for s = 1/2, from which the bound follows in three lines.
- **What is known:** n = 2 classical (Finsler-Hadwiger, Oppenheim); n = 3 the source; for other n only that the volume grows (source, Theorem 1.2).
- **Verdict:** no solution found in the places above, with several likely sources unread. This folder adds written proofs.

## Target screen

- **Why this target:** a computer proof in one dimension that asks for an idea, and a stated wish for the hyperbolic case.
- **Best known and the gap:** the sharp factor for n = 3; no quantitative bound for n >= 4; nothing in curved space.
- **What would count:** the factor for all n; or existence and growth in hyperbolic space.
- **First attack:** (d + t)^2 = d^2 + 2td + t^2 is a sum of three arrays of squared edges, those of X, of the simplex with edges sqrt(d_ij), and of a regular simplex; then Minkowski's determinant inequality.

## Plan

Bound the volume of the simplex with edges d_ij^s from below. verify.py checks the final inequality with integers for all simplices with small integer edges.
