# Turning a closed curve into an ellipse by the steps 1 + D^2/(2 pi k)^2

- **Field:** geometry of curves, Fourier series
- **Source:** W. Schuster, "Die Transformation einer geschlossenen Kurve in eine Ellipse", Elem. Math. 53 (1998) 61-72, doi:10.1007/s000170050034, free at https://ems.press/content/serial-article-files/45070 (read in full 2026-12-31). The passages, in the original and translated here:
  - p. 63, at the start of section 1: "Wir nehmen an, daß die Funktion z an jeder Stelle t ∈ R in eine Taylorreihe entwickelt werden kann." (We assume that the function z can be expanded in a Taylor series at every point t of R.)
  - p. 65: "Es ist daher zu vermuten, daß die Funktionenfolge z_m(t) = (P_m z_(m-1))(t), m = 2, 3, ..., (7) mit z_1(t) = z(t) für m → ∞ gegen eine Ellipse z_∞(t) konvergiert, sofern nur die Anfangsfunktion z(t) hinreichend glatt, d.h. hinreichend oft stetig differenzierbar, ist. [...] Die Vermutung ist sicher richtig, wenn die Reihe (5) endlich ist." (It is therefore to be conjectured that the sequence of functions z_m = P_m z_(m-1), m = 2, 3, ..., with z_1 = z converges to an ellipse z_∞ for m → ∞, provided only that the initial function z(t) is sufficiently smooth, that is, sufficiently often continuously differentiable. [...] The conjecture is certainly right if the series (5) is finite.) Series (5) is the Fourier series of z.
  - p. 70, after the estimate for the remainder behind his Satz 2: "Diese Abschätzung kann sicherlich noch verbessert werden." (This estimate can surely be improved.)
  - pp. 71-72, closing remark: with the arc length as the parameter the steps turn the curve into an ellipse "sofern z(s) eine hinreichend glatte Kurve ist" (provided that z(s) is a sufficiently smooth curve).
- **Added:** 2027-01-01
- **Other AI projects on this source:** no match in 34 of the 35 repositories of prior-repos.toml (2027-01-01); one could not be fetched.

## Statement

A closed curve is a 1-periodic function z: R -> C, and D is the derivative by t. For k = 1, 2, ... let P_k = 1 + D^2/(2 pi k)^2. In geometric terms (p. 64): to each point of the curve one adds the normal vector of length |z'|/(2 pi k) to one side, and then does the same with the new curve to the other side. The steps come from the construction that turns a polygon into an affinely regular one (his Satz 1).

Let z_1 = z and z_m = P_m z_(m-1), so z_m = P_m ... P_3 P_2 z, and let a_l be the Fourier coefficients of z. All P_k can be applied only to C^infinity functions. The expected limit is Ez = a_0 + (1/2)(a_1 e^(2 pi i t) + a_(-1) e^(-2 pi i t)), an ellipse that may degenerate to a segment or a point.

**Target.** Decide whether z_m converges to an ellipse for every sufficiently smooth closed curve, in any parameter and in the arc-length parameter; if not, for which curves it does, and whether the order of the steps matters.

**Two readings.** Taken literally, p. 65 speaks of curves that are sufficiently often differentiable, and then C^infinity curves are included. A reader may also carry over the assumption of p. 63, that z is given by its Taylor series near every point, that is, real-analytic. The answer is no in both readings: Theorem 1 of PROOF.md treats the first, and Theorems 2 and 3 the second.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-31 to 2027-01-01):
  - The repositories of prior-repos.toml, fetched 2027-01-01 (34 of 35; aadrianvv/kiwi-math-slopdrop could not be fetched, and one was an older copy), by both addresses of the source and with "Petr-Douglas", "Douglas-Neumann", "affinely regular", "closed curve into an ellipse", the German title and "quasi-analytic"; an earlier copy of 28 of them also with "Napoleon" and "Denjoy": nothing on this question. GitHub code and repository search: nothing (one code query failed with an error of the server).
  - OpenAlex: one work is listed as citing the source, M. Trott, "The Mathematica GuideBook for Graphics" (2004), chapter 1. It was not read.
  - zbMATH: "Petr-Douglas-Neumann" (8 entries, all on polygons, titles read), and the review of the source by D. Lesley (Zbl 0923.53003). The review says that the steps map an analytic Jordan curve onto an ellipse and does not mention the conjecture. By Theorem 2 of PROOF.md this is not true of every analytic curve.
  - Web and paper search, six wordings, the last three on 2027-01-01: nothing on this question; they led to the note of 1996 below.
  - Not searched: Google Scholar, MathSciNet.
- **Sources:**
  - The source, read in full.
  - G. Nicollier (2013) on polygons and convolution filters: title and abstract data only. arXiv:2601.06812, on moment summation in Carleman classes: read in part; no products of the P_k there.
  - W. Schuster, "Die Transformation einer geschlossenen Kurve in eine Ellipse", Differ. Geom. Mnogoobr. Figur 27 (1996) 139-141, Zbl 0930.51013, https://journals.kantiana.ru/upload/iblock/04b/23-Шустер_139-141.pdf: seen 2027-01-01 only through a page reader that summarises and quotes, not in its own pages. By that, it is a short version of the source: the polygon theorem, then Satz 2 for f holomorphic on a region that contains e^(-2) <= |z| <= e^2, under the same assumption of a Taylor series at every point, and the closing remark on the arc length. It says nothing on other curves as a conjecture, and it has no counterexample.
  - **Not read:** W. Schuster, "Regularisierung von Polygonen", Math. Semesterber. 45 (1998) 77-94, his later notes, and Trott's book.
  - **Not read, known from citations only:** T. Carleman, C. R. Acad. Sci. Paris 176 (1923) 64-65, and "Les fonctions quasi analytiques" (1926). Theorem 4 of PROOF.md is close in theme to his reconstruction of a quasi-analytic function from its derivatives at one point.
- **What is known:** convergence for curves with finitely many Fourier coefficients (p. 65) and for z(t) = f(e^(2 pi i t)) with f holomorphic on a region that contains e^(-2) <= |w| <= e^2 (Satz 2, p. 70). For polygons finitely many steps are enough, in any order (Satz 1, p. 62).
- **Verdict:** open in the source. No earlier answer was found in the places listed here, with the gaps named above. This folder adds written proofs that the conjecture is false for C^infinity curves and for real-analytic ones, the exact range of analytic curves for which it is true, the exact threshold for ellipses in the arc-length parameter, and that one other order of the steps works for all real-analytic curves.

## Target screen

- **Why this target:** a printed conjecture with a complete definition, in an expository journal and in German, with almost no citations.
- **Best known and the gap:** convergence for curves that are analytic in a fixed strip; the conjecture asks for finite or infinite smoothness only.
- **What would count:** a proof, or one smooth closed curve for which the sequence diverges; further, the exact class.
- **First attack:** the steps are differential operators, so they do not change a straight piece.

## Plan

PROOF.md treats straight pieces, then the size of the product of |1 - l^2/k^2|, then ellipses, then other orders. search.py writes an explicit order of 155 steps for one curve, and verify.py checks it with whole numbers.
