# Area of a cyclic polygon against the product of s - a_i

- **Field:** geometry (isoperimetric inequalities for polygons)
- **Source:** H.-T. Ku, M.-C. Ku, X.-M. Zhang, Bull. Austral. Math. Soc. 56 (1997) 409-420, doi:10.1017/S0004972700031191, Question 3.5 (pp. 415-416), inequality (21). Its strongest case is Conjecture 2 of A. R. Chouikha, "Problems on polygons and Bonnesen-type inequalities",
  arXiv:math/0103210v1, p. 5, credited there to X.-M. Zhang, J. Geom. 60 (1997), p. 196: "For any cyclic n-gon [...] Equality holds if and only if [it] is regular."
- **Added:** 2026-12-27
- **Other AI projects on this source:** no match in the copies searched

## Statement

A convex n-gon inscribed in a circle has sides a_1, ..., a_n > 0, semiperimeter s and area A.

**Target.** For n >= 5,

    A <= (n/(n-2))^2 / (n tan(pi/n)) * ( (s - a_1)(s - a_2)...(s - a_n) )^(2/n),

with equality only for the regular n-gon.

In the source's words: the pseudo-perimeter L' = L (n/(n-2)) (product of (1 - 2a_i/L))^(1/n) satisfies L'^2 >= 4 n tan(pi/n) A. For n = 4 there is always equality, and for n = 3 the inequality is reversed. By (16) and (18) of the source, the target implies (21) for all of its perimeters.
There is no Lean statement.

## Literature check

- **Searches** (2026-12-26 and 2026-12-27):
  - `conjecture-lab prior` in the 26 repositories of prior-repos.toml, fetched the same day (one, lefttosolve2/open-math-agents, could not be updated; its earlier copy was searched): both sources, "cyclic polygon", "Zhang's conjecture", "pseudo-perimeter". Nothing on this inequality.
  - GitHub code search: both DOIs, "pseudo-perimeters", "cyclic polygon" with isoperimetric and Zhang: nothing on it.
  - OpenAlex: 26 works citing Zhang (1997), 15 citing the source, 6 citing Chouikha (1999), by title: none announces it. alphaXiv and web search, several wordings: the papers below.
  - Not searched: Google Scholar, MathSciNet, zbMATH. Zenodo and DataCite could not be reached from the machine used.
- **Sources:**
  - The source and arXiv:math/0103210v1, opened 2026-12-26, read. The second calls the inequality a conjecture in 2001.
  - Read in full, without the inequality: H.-T. Ku and M.-C. Ku, Math. Inequal. Appl. 3 (2000) 459-472; Hitt and Zhang (2001); B. Bogosel, arXiv:2611.32244; A. R. Chouikha, arXiv:2607.07095, arXiv:2609.00963 (hal-05722132) and arXiv:2611.36157; C. Zeng and X. Dong, arXiv:2306.15208.
  - **Not read:** X.-M. Zhang, "Bonnesen-style inequalities and pseudo-perimeters for polygons", J. Geom. 60 (1997) 188-201, and "Schur-convex functions and isoperimetric inequalities", Proc. Amer. Math. Soc. 126 (1998) 461-470; Ku, Ku and Zhang, J. Geom. 53 (1995); a book chapter of Chouikha (2006). An earlier proof
    would most likely be there.
  - H. C. Jung, doi:10.5281/zenodo.25228629 and doi:10.5281/zenodo.25228363 (15 December 2026): the abstracts, seen in a search, announce proofs for P. Levy's problem of 1966 by merging two angles. The files could not be opened.
- **What is known:** Levy's problem compares A with the square root of the product: with phi = A / (s^(2-n/2) (product of (s - a_i))^(1/2)), he asked whether phi_regular <= phi <= 1. The right-hand part is Lemma 4 of PROOF.md. It is not claimed here: Jung's records announce it, and Chouikha (arXiv:2611.36157) treats both
  parts, the right one under a condition on the sides.
- **Verdict:** a question of 1997, called a conjecture in 2001; no proof found in the places above, but the two papers most likely to have one were not read. This folder adds a written proof.

## Target screen

- **Why this target:** a sharp inequality with a simple statement that puts a product as in Heron's formula in place of the perimeter.
- **Best known and the gap:** A <= s^2/(n tan(pi/n)) is classical, and the target is stronger, by the inequality of the means. The source proves other bounds of this kind (its Theorem 3.4).
- **What would count:** a proof for all n, for one n, or a counterexample.
- **First attack:** hold all sides but two and move these two towards each other.

## Plan

The proof reduces the claim to one inequality for each pair of sides, most of it by hand. What is left are six inequalities in one variable and one number, which verify.py proves with fractions.
