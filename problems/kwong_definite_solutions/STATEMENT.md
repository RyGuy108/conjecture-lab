# Kwong's constants for definite solutions of A^2 X + X A^2 + t A X A = B

- **Field:** matrix equations, positive definite kernels
- **Source:** M. K. Kwong, M. B. Dever, "Computer-aided study of a problem in Hermitian matrix theory", J. Symbolic Comput. 9 (1990) 87-112, https://doi.org/10.1016/S0747-7171(08)80009-0, read 2026-12-31.
  - It continues M. K. Kwong, "On the definiteness of the solutions of certain matrix equations", Linear Algebra Appl. 108 (1988) 177-197, https://doi.org/10.1016/0024-3795(88)90187-5 (not read), and the report ANL-87-31 (1987), abstract at https://www.osti.gov/biblio/6197025 (abstract read 2026-12-27).
  - p. 89, on the criterion that X is positive definite if and only if no vector in the null space of B is an eigenvector of A: "Whether this is true when t ∈ (2, t_n] and n > 3 is still an open question." The same page ends with the conjecture that t_n tends to 2.
- **Added:** 2026-12-28, all orders n on 2027-01-01
- **Other AI projects on this source:** no match in the repositories of prior-repos.toml.

## Statement

A is a positive definite and B a positive semidefinite Hermitian n x n matrix, and X solves A^2 X + X A^2 + t A X A = B. t_n is the least upper bound of the t > -2 for which X is always positive semidefinite.

**Target.** The exact value of t_n for every n >= 3; the limit of t_n; and whether the criterion quoted above holds for 2 < t <= t_n.

There is no Lean statement.

## Literature check

- **Searches:**
  - 2026-12-27: `conjecture-lab prior` in the 27 repositories of prior-repos.toml, for the equation: nothing. OpenAlex: all 26 works citing the paper of 1988 and both citing the paper of 1990, by title: none treats a fixed n. Two web search engines and alphaXiv, for the kernel 1/(cosh x + c) or the equation together with alternating sign matrices: nothing. GitHub code search: nothing.
  - 2026-12-28: Google Scholar (by title: 1 citing work of the paper of 1990) and MathSciNet (review of the source, if any): a first look through a browser, no earlier answer to the target seen. It was not a complete search.
  - 2026-12-31, for all n and for the kernel: a web search engine (5 queries, airr.science among them), alphaXiv (1 query), OpenAlex (title and abstract; the works citing Simon 2014 (7), Simon 2016 (2) and Bondesson and Simon (6), by title): no answer for c > 1 or for all n.
  - 2027-01-01, before the folder was added: `conjecture-lab prior` in 33 of the 35 repositories of prior-repos.toml (the two of D. Ireland had no copy to search), for the three sources and the words "Kwong", "Lyapunov", "Dever", "Drissi", "Cauchy kernel", "totally positive of order" and "alternating sign matri": nothing on this question. Among them for the first time alexlegeartis/MathNotSlop, alvinhhh/solved-conjectures, Theo7c/open-maths-results, 73is37backwards/loose-ends and LuminaBench/solved-conjectures. A web search engine (2 queries) and alphaXiv (1 query): nothing for a fixed n. The nearest recent papers treat other matrices: A. Ferrante, arXiv:2606.11100 (Cauchy-like matrices from symmetric functions; read through a page reader), and arXiv:2611.40877 (Kwong matrices of operator monotone functions; abstract).
  - Not searched: zbMATH; for the kernel ("Cauchy kernel", "total positivity") also Google Scholar, MathSciNet, Zenodo and GitHub code search.
- **Sources:**
  - Kwong and Dever (1990): read.
  - Not read: **Kwong (1988)**. Kwong and Dever cite from it, as their Theorem 2 (p. 89), that t is in (-2, t_n] if and only if det[1/(a_i^2 + a_j^2 + t a_i a_j)] > 0 for all distinct positive a_1, ..., a_n. As printed, with the strict sign and with the end point t_n, this implies the criterion for 2 < t <= t_n (by the argument for Theorem 3 in PROOF.md, section 13). So the paper of 1988 may already contain the answer to the question that the paper of 1990 calls open. It must be read before any claim on the criterion.
  - Not read: **R. Bhatia, D. Drissi**, "Generalized Lyapunov equations and positive definite functions", SIAM J. Matrix Anal. Appl. 27 (2005) 103-114. It is said to contain that X is positive semidefinite for all n, A and B if and only if t <= 2. This gives the limit of t_n at once (t_n does not increase with n). So the limit alone is credited to it.
  - T. Simon, two papers: J. Approx. Theory 184 (2014) 238-258, arXiv:1305.1173, treats 1/(x^2 + 2 cos(πa) xy + y^2) and has the determinant of derivatives as a sum over alternating sign matrices; Constr. Approx. 44 (2016) 103-120 shows that this kernel is totally positive of order n if and only if a < 1/n or 1/a is a whole number. Here |c| <= 1, that is t <= 2.
  - L. Bondesson, T. Simon, "Stieltjes functions of finite order and hyperbolic monotonicity", Trans. Amer. Math. Soc. 370 (2018), https://doi.org/10.1090/tran/7123, arXiv:1604.05267, Remark 7(d), on 1/(1 + 2 cosh(πa) x + x^2): "the further total positivity properties of this interesting kernel do not seem easy to investigate at first sight." Theorem 4 of PROOF.md is about this kernel.
  - L. Eriksson, "Strict total positivity of the Cauchy kernel", airr.science ARR-2026-0HMB6NHSDJ8GKB8B, 22 December 2026: the strict form of Simon's theorem, again for |c| <= 1.
  - I. J. Schoenberg, "On the zeros of the generating functions of multiply positive sequences and functions", Ann. of Math. 62 (1955) 447-471, https://doi.org/10.2307/1970073, used in PROOF.md, section 9: read as quoted in A. Khare, arXiv:2008.05121, Theorem 1.5.
  - Not read: A. G. Izergin, D. A. Coker, V. E. Korepin, "Determinant formula for the six-vertex model", J. Phys. A 25 (1992) 4315-4334, https://doi.org/10.1088/0305-4470/25/16/010: the formula behind (2) in PROOF.md, section 4. check_lemmas.py compares (2) with counts of alternating sign matrices for small n.
- **What is known** (these texts): t_2 = infinity and t_3 = 8 (1988), t_4 = 4 (proved in 1990); only upper bounds for n = 5, ..., 8 (1990): 3.02048507, 2.62120330, 2.41771665 and 2.29972483. Each of the four is the number of this folder rounded up in the eighth decimal. They come from nearly equal eigenvalues of A, as here. So the upper bounds for n <= 8 are theirs. The criterion for -2 < t <= 2 and all n is in their Theorem 1, from 1988. For |c| <= 1 the total positivity is settled by Simon.
- **Verdict:** no exact value of t_n for n >= 5 and no order of total positivity for c > 1 found in the places above. The limit 2 follows from a result of 2005 that we know only from a description. The criterion may be settled by Kwong (1988).

## Target screen

- **Why this target:** exact numbers behind bounds that were found by computer algebra in 1987 and 1990, and two questions printed there.
- **Best known and the gap:** for n = 5 to 8 upper bounds with eight decimals, no lower bound above 2; nothing for larger n.
- **What would count:** the exact values, or a description for all n.
- **First attack:** the case of nearly equal eigenvalues of A, and its determinant.

## Plan

verify.py checks the certificate for n <= 14 and matrices for the upper bounds, verify_chain.py the computations for n >= 15. PROOF.md has the general statements.
