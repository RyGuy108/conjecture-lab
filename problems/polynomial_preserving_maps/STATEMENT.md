# Maps that preserve a polynomial and are not linear

- **Field:** linear preserver problems, polynomials over finite fields
- **Source:** A. Yurkov, "Nonlinear maps preserving the polynomial", arXiv:2604.23690v1, https://arxiv.org/abs/2604.23690; published in J. Algebra 709 (2026) 582-617.
  - Remark 5.6, p. 20: "It is not known for the author if is it possible to omit the condition dim(L_P)+dim(rad(P)) = n from the statement of Lemma 5.2 and Theorem 5.5."
  - Section 7, p. 31: "The author supposes that it is not possible to omit the conditions deg(P) > |F| and dim(L_P) + dim(rad(P)) = n in the statement of Theorem 5.5, but did not succeed to provide an example proving it. Any progress in this direction will be interesting." The first condition is meant as deg P < |F|, as in the theorem.
  - p. 32: "If deg(P) > |F|, then author tried the brute-force computer search, but it did not help."
- **Added:** 2026-12-28
- **Other AI projects on this source:** the repository kolinhuang0427/open-math-results names the paper once, as background for another question.

## Statement

P is a homogeneous polynomial in n variables over a field F, L_P is the span of its gradients at the points of F^n, and rad P is the set of all u with P(a + cu) = P(a) for all a and c. Theorem 5.5 of the source: if deg P < |F|, dim L_P + dim rad P = n, and P(x + cy) = P(φ(x) + cψ(y)) for all x, y in F^n and c in F, then φ and ψ are one linear map modulo rad P.

**Target.** Can one of the two conditions be omitted? If not, give examples.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27, repeated 2026-12-28):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: the arXiv number: one mention, as above; nothing on this question.
  - OpenAlex: one citing work, by the same author, arXiv:2610.14060, on the discriminant. Two web search engines, alphaXiv, GitHub code search: nothing. Hexagon (hexagonmath.org), through OpenAlex and a web search, 2026-12-28: nothing. The arXiv listing still has one version.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources:**
  - The arXiv version, opened and read 2026-12-27.
  - Not read: the version in J. Algebra. Its section 7 may be different, and it must be read before any claim.
- **What is known** (source): the theorem with both conditions.
- **Verdict:** open in the arXiv version; no answer found in the places above. This folder adds examples for both conditions, already with φ = ψ.

## Target screen

- **Why this target:** the author asks for an example, and examples over small fields can be checked completely.
- **Best known and the gap:** no example for either condition.
- **What would count:** one example for each condition, checked for all points.
- **First attack:** the determinant of symmetric 3 x 3 matrices in characteristic 2, whose gradients span only 3 of 6 dimensions.

## Plan

verify.py checks examples over the fields with 2 to 5 elements. PROOF.md has examples in every positive characteristic.
