# Distance to the normal matrices: a fixed fraction of the departure from normality

- **Field:** linear algebra (matrix nearness problems)
- **Source:** L. Laszlo, Math. Inequal. Appl. 6 (2003) 223-228, p. 223: "His results raise the problem of finding a formula for x_n with x_n > 1/n for n >= 3." The conjecture behind it, on p. 306 of A. Barrlund, "On a conjecture on the closest normal matrix", Math. Inequal. Appl. 1 (1998) 305-318, doi:10.7153/mia-01-30: "If A in M_n, then ||A-N_n||_F^2 <= ((n-1)/n) dep^2(A)."
  N_n is the set of normal matrices of order n, and x_n is a number with dist(A)^2 <= (1 - x_n) dep(A)^2 for all A in M_n.
- **Added:** 2026-12-28
- **Other AI projects on this source:** no match in the 29 repositories of prior-repos.toml (two of them not in their newest state, see below).

## Statement

M_n is the set of complex n x n matrices, n >= 1, and ||A||_F the Frobenius norm, the square root of the sum of |A_ij|^2. A is normal if AA* = A*A. The distance dist(A) is the least ||A - N||_F over all normal N in M_n. With the eigenvalues lambda_1, ..., lambda_n of A, counted with multiplicity, dep(A)^2 = ||A||_F^2 - sum |lambda_i|^2 is the square of
Henrici's departure from normality. It is 0 exactly for normal A.

**Target.** There is a constant c > 0 with dist(A)^2 <= (1 - c) dep(A)^2 for every n and every A in M_n.

So x_n can be taken as the same positive number for all n. The quoted sentence asks for a formula with x_n > 1/n, and the source answers it with x_n = n/(n(n - 1) + 2) and, for large n, about 1.27/n. Whether a constant works is not asked there; it is the next question after that one. For small n the formula of the source is better: the proof here gives a c far below 1/n.

There is no Lean statement.

## Literature check

- **Searches** (2026-12-27 and 28):
  - `conjecture-lab prior` in the repositories of prior-repos.toml (27, and again all 29 on 28 December, with the copies of aadrianvv/kiwi-math-slopdrop and lefttosolve2/open-math-agents not in their newest state): the DOI of Barrlund's paper, "departure from normality", "nearest normal matri", "closest normal matri", "distance to the normal", "distance to normal", "Henrici", "normal completion", "Barrlund", "normal matrices": nothing on this question.
  - OpenAlex: works citing Barrlund 1998 (1), Laszlo 2003 (0), Laszlo 1994 (16), Friedland 2002 (6), Gabriel 1979 (36), and the 50 newest citing Elsner and Paardekooper 1987 and Ruhe 1987, by title; about 100 titles on the topic; on 2026-12-28 again 41 titles since 2001 with "departure from normality", "nearest normal matrix" or "closest normal matrix" in title or abstract. No title or abstract states a bound with
    a constant that does not depend on n.
  - alphaXiv, GitHub code search and web search engines, repeated on 2026-12-28 just before this folder was added, with OpenAlex since 2019 (22 titles): nothing. Zenodo was searched only the first time: nothing. The titles of the 148 public repositories of D. Ireland, one for each paper, read on 2026-12-28: nothing on this question.
  - Not searched: Google Scholar, MathSciNet, zbMATH.
- **Sources opened:**
  - Laszlo 2003, read in full. Its Theorem (p. 226) gives for k <= (1 - 1/sqrt(e)) n the bound x_n = 1/(n + k - 2(n - k)(1/n + 1/(n - 1) + ... + 1/(n - k + 1))); k = 1 is x_n = n/(n(n - 1) + 2), which is larger than 1/n for every n >= 3. The table on p. 227 has the best values 3/8, 2/7, 10/43, 15/76, 21/124, 84/559, 42/313 for n = 3 to 9, above those of Barrlund for n = 5, 6, 7. The Corollary on p. 228 gives liminf n x_n >= 1.2707 for the largest k allowed. On p. 225 it uses dist(A)^2 = dep(A)^2/2 for triangular A of order 2, without a proof.
  - Barrlund 1998, at the pages quoted: the conjecture for all even n and for n = 3, 5, 7, by linear programs, and sharper bounds for n = 3, 5, 6, 7 (Theorems 1, 4, 5, 6): x_n = 3/8, 71/342, 217/1184, 9393/64921. On p. 306 it calls the case n = 2 of the conjecture well known and writes down a normal matrix at the squared distance dep(A)^2/2.
  - L. Laszlo, Annales Univ. Sci. Budapest. Sect. Comp. 21 (2004) 209-217: repeats dist(A)^2 <= (1 - 1/n) dep(A)^2 as a theorem and says only that this is not attained.
  - Text searches in arXiv:2405.06190 (Needham, Shonkwiler), arXiv:2608.19513 (Bierly), arXiv:2608.28545 (Noferini, Zhukov), arXiv:2610.40313 (Noferini, Poloni, a survey) and arXiv:2610.10158 (Long): no bound of this kind.
  - J. Dazord, Linear Algebra Appl. 254 (1997) 67-77 and "Comparison of two norms of matrices", 280 (1998) 173-187, doi:10.1016/s0024-3795(98)10016-2, both read in full on 2027-01-01. They study the norm ||A||_d = max over unitary U of ||diag(U*AU)||_F, the quantity in PROOF.md, (1.1), but compare it with the trace norm and the numerical radius: ||A||_1 <= n^(1/2) ||A||_d <= n r(A)
    (1997, Theorem 3.1, p. 69) and the matrices with equality (1997, Theorem 7.3, pp. 75-76; 1998 for the first inequality, complete only for n = 2, Theorem 4.2, p. 178). Neither paper has the eigenvalues in a bound, a distance to the normal matrices or a constant independent of n, so they do not touch Theorem 1. Nearest to it: for the 3 x 3 weighted shift with weights a, b, 1998, Theorem 6.7, p. 185, puts
    ||A||_d^2 between (a^2 + b^2)/2 and 2(a^2 + b^2)/3, that is, dist(A)^2 between 1/3 and 1/2 of dep(A)^2.
  - By abstract or review only: L. Laszlo, Linear Multilinear Algebra 30 (1991) 283-301 (upper bounds for the diagonal, the other direction).
- **Not opened, and important:**
  - R. Gabriel, "Matrizen mit maximaler Diagonale bei unitaerer Similaritaet", J. reine angew. Math. 307/308 (1979) 31-52, doi:10.1515/crll.1979.307-308.31, and Math. Z. (1989), doi:10.1007/bf01160957. They study max over unitary U of ||diag(U*AU)||_F, which is
    the same problem (PROOF.md, (1.1)).
  - S. Friedland, "Normal matrices and the completion problem", SIAM J. Matrix Anal. Appl. 23 (2002) 896-902, doi:10.1137/s0895479801386444; L. Laszlo, Math. Pannonica 9 (1998) 121-129 (the conjecture itself); L. Elsner, M. H. C. Paardekooper 1987; E. B. Davies, "Approximate diagonalization", 2007.
  - I. C. Gohberg, M. G. Krein, Theory and Applications of Volterra Operators in Hilbert Space (triangular truncation).
- **What is known:** x_n = 1/n (conjectured by Laszlo 1998, partly proved by Barrlund 1998, a theorem through Friedland 2002); in the sharper form dist(A)^2 <= sum over i < j of ((j-i)/(j-i+1)) |t_ij|^2 for an upper triangular A with strictly upper part T (known here from later papers); the larger x_n of Barrlund 1998 for n = 3, 5, 6, 7; x_n = n/(n(n - 1) + 2) > 1/n for every n >= 3, and for large n about 1.27/n (Laszlo 2003).
- **Verdict:** the formula with x_n > 1/n that the quoted sentence asks for is given in the same paper (Laszlo 2003), for every n >= 3. All the x_n found here are of the order 1/n. Whether one constant serves for all n: no answer found in the places above. Several papers on the same functional and the usual review databases were not read. This folder adds a written proof that a constant works for all n, and a check that the best constant is at most 3/8.

## Target screen

- **Why this target:** a basic question on matrix nearness where the known gain, about 1.27/n, disappears for large n.
- **Best known and the gap:** x_n of order 1/n; nothing was found that says whether this order is right.
- **What would count:** a positive lower bound for x_n that does not depend on n, or matrices with dist(A)^2/dep(A)^2 -> 1.
- **First attack:** numerical search for the worst matrices for n = 2 to 7; the smallest gains found were 0.5, 0.396, 0.369, 0.347, 0.350, 0.338, which suggests a constant.

## Plan

Written proof: sort the singular values of the strictly triangular part into scales, split by the distance of the eigenvalues at each scale, and rotate. verify.py checks with whole numbers a matrix of order 5 with dist(A)^2 >= (5/8) dep(A)^2. check_lemmas.py tests the steps of the proof.
