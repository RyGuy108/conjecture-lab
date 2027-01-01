# Maps on symmetric matrices that keep det(A + tB)

- **Field:** linear preserver problems, symmetric matrices
- **Source:** C. Cao, X. Tang, "Determinant preserving transformations on symmetric matrix spaces", Electron. J. Linear Algebra 11 (2004) 205-211, https://doi.org/10.13001/1081-3810.1133.
  - Theorem 1.1, p. 206: "Let F be a field with |F| ≥ n, |F| > 3 and chF ≠ 2, or F = F_2 and n = 2. Then φ : S_n(F) → S_n(F) is a transformation which satisfies the condition det(A + λB) = det(φ(A) + λφ(B)), for all A,B ∈ S_n(F) and all λ ∈ F (1.2) if and only if φ has the form φ(A) = αPAP^t, for all A ∈ S_n(F) (1.3) where α ∈ F*, P ∈ GL_n(F) [...] and det(αP²) = 1."
  - p. 211: "We do not know whether Theorem 1.1 can be extended to include the cases chF = 2 (but not F = F2 and n = 2, which is already covered), and |F| = 3 with n = 2 or 3."
- **Added:** 2026-12-28
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

S_n(F) is the space of the symmetric n x n matrices over a field F. φ is any map of S_n(F) into itself, not assumed to be linear, with det(A + tB) = det(φ(A) + tφ(B)) for all A, B in S_n(F) and t in F.

**Target.** Describe these maps for char F = 2, |F| >= n, and for |F| = 3, n = 2 or 3.

There is no Lean statement.

**The second half is answered since 2005:** Yang characterises the maps for |F| = 3 and n = 2, 3 (see Sources). Open, as far as the searches below show, is characteristic 2.

## Literature check

- **Searches** (2026-12-27, repeated and widened 2026-12-28, also in Chinese):
  - `conjecture-lab prior` in the 27 repositories of prior-repos.toml: determinant preservers on symmetric matrices: nothing on this question.
  - OpenAlex: the 14 works citing the source, by title: only R. Sanguanwong, K. Rodtes, "Determinants preserving maps on the spaces of symmetric matrices and skew-symmetric matrices", Vietnam J. Math. 52 (2024) 129-137, https://doi.org/10.1007/s10013-022-00569-0 (arXiv:2103.11725), is on this question, for char F != 2 and |F| >= n^2 + 1. Two web search engines, alphaXiv, GitHub code search: nothing.
  - OpenAlex by title and abstract, 2026-12-28: Yang's paper for |F| = 3, which OpenAlex does not list as citing the source. For characteristic 2, in English and Chinese: papers on maps that keep inverses, group inverses or idempotents, none on determinants.
  - Google Scholar (by title: 25 citing works) and MathSciNet (review of the source, if any): a first look through a browser, 2026-12-28, no earlier answer to the target seen. It was not a complete search.
  - Not searched: zbMATH, the Chinese journals in which the authors' group publishes.
- **Sources:**
  - The source, opened and read 2026-12-27.
  - Y. Yang (杨雅琴), "Determinant preserving maps on 2×2 and 3×3 symmetric matrix spaces" (Chinese), Journal of Shenyang University of Technology 27 (2005), no. 5, 593-595. Abstract read 2026-12-28, in both languages: the form of all maps with the condition above is found for |F| = 3 and n = 2, 3, and "this has solved a problem which is open". The paper itself was not read.
  - W. C. Waterhouse, "Symmetric determinants and Jordan norm similarities in characteristic 2", Proc. Amer. Math. Soc. 93 (1985) 583-589, https://doi.org/10.1090/S0002-9939-1985-0776183-2. Abstract read 2026-12-28, the paper not: "We first determine all linear changes of variable formally preserving symmetric determinants in characteristic 2; there are just slightly more of them than in other characteristics." That is about linear maps; the maps here are not assumed to be linear, and the second family is not additive. The publisher's site refused the tools of both accounts, last on 2026-12-31, so the paper was not compared with Theorem 2, by which the linear maps over a field F with |F| >= n are the maps A -> a PAP^T alone. One thing that "formally" may mean: over a commutative ring of characteristic 2 with an element e != 0, e^2 = 0, there are more linear maps. If B is linear in A and B(A) has diagonal 0, then det(A + e B(A)) = det A + e tr(adj(A) B(A)) = det A, because the terms off the diagonal occur twice. A field has no such e. That this is what the paper counts is a guess.
  - Not read: X. Zhang, X. Tang, C. Cao, "Preserver Problems on Spaces of Matrices" (Science Press, 2007), the likeliest place for the case of characteristic 2.
- **What is known:** the theorem quoted above (source); the case |F| = 3 (Yang 2005).
- **Verdict:** the case |F| = 3 was settled by Yang in 2005, before this folder; the proof here is a second one, found without that paper. For characteristic 2 no answer was found in the places above, but the book by the authors of the source was not read. For that case this folder adds a complete answer for |F| >= n: a second family of maps, not additive, for odd n over perfect fields, and no others.

## Target screen

- **Why this target:** two cases left open in plain words; small cases can be counted completely by program.
- **Best known and the gap:** characteristic 2 (three elements: Yang 2005).
- **What would count:** a proof or a map that is not of the known form.
- **First attack:** count all maps for the smallest spaces.

## Plan

verify.py counts all maps on small spaces and checks the map that is not additive. PROOF.md has the general statements.
