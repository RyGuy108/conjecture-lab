# Magnetic n-vortices of degree n >= 3 become degenerate at some coupling

- **Field:** math (elliptic PDE, spectral theory; mathematical physics)
- **Source:** S. Wang, J. Wei, Z. Ye, arXiv:2612.07059 (4 Dec 2026), "Further questions (1)": "For n >= 3 and
  lambda > 1, are the standard vortices nondegenerate? The instability argument of Gustafson-Sigal [11, §7] gives
  ind_R L^(n) >= 2(n - 1). Is this lower bound sharp?"
- **Added:** 2026-12-24

## Statement

For psi: R^2 -> C, A: R^2 -> R^2 and lambda > 0 let D_A = grad - iA and

E_lambda(psi, A) = 1/2 int_{R^2} |D_A psi|^2 + (curl A)^2 + (lambda/4)(1 - |psi|^2)^2 dx.

For an integer n >= 1 and lambda >= 1, the standard n-vortex is psi = U(r) e^{in theta}, A = n V(r) grad theta, where (U, V) is
the unique solution of the radial Euler-Lagrange equations on (0, oo) with U > 0, U, V -> 0 at 0 and U, V -> 1 at infinity
(existence and uniqueness: PROOF.md, Lemma 4). L = L_{n,lambda} is the gauge-fixed linearised operator on
L^2(R^2; C + R^2): the self-adjoint operator of the quadratic form "second variation of E_lambda plus
||Im(conj(psi) xi) - div C||^2". ind L is the number of its negative eigenvalues, with real multiplicity. It equals the index of the second variation (PROOF.md,
Lemma 5). The vortex is nondegenerate if the L^2 kernel of L is spanned by the two translation modes, and
degenerate otherwise. Mode m of a perturbation (xi, C) means the Fourier modes +m and -m of xi e^{-in theta} and of
(C_1 + i C_2) e^{-i theta}. This is the setting of the source paper, with n in place of 2.

**Question 1.** Is the standard n-vortex nondegenerate for every n >= 3 and every lambda > 1?
**Question 2.** Is ind L_{n,lambda} = 2(n - 1) for every n >= 3 and every lambda > 1?

**Theorem 1.** Let n >= 3.
(a) ind L_{n,lambda} >= 2n for every lambda >= 900.
(b) There is a lambda* in (1, 900), depending on n, at which the n-vortex is degenerate: ker L contains two more real dimensions, in mode
n + 1.
(c) There is a delta_n > 0 such that for 1 < lambda < 1 + delta_n, ind L_{n,lambda} = 2(n - 1) and the n-vortex is nondegenerate.

**Theorem 2.** For every delta in (0, 1/2) there are M >= 1 and n_0 such that for all n >= n_0: ind L_{n,lambda} >= (1/2 - delta) n^2 for every lambda >= M n^2;
and for every integer m with n < m <= (2 - delta) n there is a lambda in (1, M n^2) at which ker L contains two real dimensions in mode m.

So the answer to both questions is no, for every n >= 3. The bound 2(n - 1) is attained near lambda = 1 and is not attained for lambda >= 900.

Not claimed: that lambda* is unique or its value; the exact index or kernel for any n >= 3 at a given lambda above 1 + delta_n (n = 3 included); that 900 or
1/2 is best possible; monotonicity in lambda; anything for lambda < 1; any numerical value from `search.py --numerics`. There is no Lean challenge.

## Literature check

- **Searches (2026-12-24).**
  - alphaXiv, by relevance and recency: "Morse index and degeneracy of the standard magnetic Ginzburg-Landau n-vortex with n >= 3 for coupling lambda > 1"
    (keywords magnetic Ginzburg-Landau vortex, Morse index, nondegeneracy, Abelian Higgs). It found 2612.07059, 2608.04976, 2612.04434, 2611.11360, 2612.37158, 2410.08705,
    2105.12137, 2507.10438, 2612.24720, 2609.19411. None states Theorem 1 or 2 in the abstract; the ones opened are listed below.
  - alphaXiv, published after 2026-11-20: "Do higher winding magnetic vortices acquire additional unstable modes with angular number above n at large coupling, giving zero
    modes at some coupling?" It found 2612.07059, 2612.13682, 2612.37158, 2612.20838, 2612.18113, 2612.20873, 2612.32715 (titles and abstracts read): none.
  - Web search: "Almeida Bethuel Guo 'A remark on the instability of symmetric vortices with large coupling constant' abstract second variation Fourier mode";
    "abelian Higgs n-vortex type II Morse index larger than 2(n-1) mode n+1 unstable large coupling degenerate vortex December 2026": nothing beyond the sources below.
  - GitHub repository search: "ginzburg landau vortex morse index", "abelian higgs vortex stability", "magnetic vortex degenerate": no result. Code search "2612.07059":
    arXiv feeds, an author's home page, and two repositories on the non-magnetic index (OpenRSI-Foundation/openrsi-physics, DelicateNorman/pc-open-questions-20261216), seen as
    search hits only. Code search "Gustafson Sigal vortex index": nothing.
  - Earlier on the same day the scouting notes for this problem recorded further queries ("bifurcation, large coupling", "Guo instability large charge",
    "giant vortex ... Landau levels", "decay modes k greater than n", "giant vortex strings stability tachyonic", nine GitHub queries): nothing found.
  - 2026-12-25, by Ryan's browser agent in his own browser (its report, quoted and not checked again here): Google Scholar, "magnetic vortices" Wang Wei Ye "Morse index"; "Instability of symmetric vortices" Guo; "The stability of
    magnetic vortices" Gustafson Sigal: about 13 results, no list of citing works shown. MathSciNet and zbMATH: "magnetic vortices" AND "Morse index", the title of the source, "Instability of symmetric vortices", the
    arXiv number: the reviews of the two older papers below and the preprint record. Zenodo's own search and GitHub code: the arXiv number; "magnetic vortex" with "Morse index". arXiv: "magnetic vortex" "Ginzburg-Landau", ten
    records. Nothing that states Theorem 1 or 2. arXiv:2511.20527 and the page PC-090156 (OpenRSI-Foundation/openrsi-physics) were looked at: no equivalent theorem seen in the parts read.
- **Sources opened (2026-12-24, as extracted text).**
  - Wang, Wei, Ye, arXiv:2612.07059: read in full. n = 2, lambda > 1: nondegenerate, index 2. Source of the questions.
  - S. Gustafson, I. M. Sigal, The stability of magnetic vortices, arXiv:math/9904158 (Comm. Math. Phys. 212 (2000) 257-275): read in full. Theorem 2 (existence
    and properties of the profile), Section 4 (blocks), Section 7 (modes m = 2..n are negative for lambda > 1), Remark 6 (the rescaled vortex tends to the
    non-magnetic one as lambda -> oo).
  - K. Murakami, arXiv:2611.11360 (preprint, 8 Nov 2026): Sections 1 to 4 read. Theorem A: uniqueness for every n >= 1, lambda > 0. Proposition 4.4: analytic
    dependence on lambda. Not used in PROOF.md.
  - M. del Pino, Y. Liu, M. Musso, J. Wei, W. Yang, arXiv:2608.04976 (preprint): introduction and Section 3 read in extracts. Theorem 1.2: for the
    non-magnetic 3-vortex the blocks m = 2, 3, 4 have index 1 each.
  - A. Alonso Izquierdo, D. Miguelez-Caballero, J. Queiruga, arXiv:2505.05039 (Physica D 492 (2026) 135235, as cited in 2612.07059): Sections 1, 2, 5, 6 read in extracts. Section 5 says "for
    n > 1 and lambda > 1 every vortex has n - 1 negative eigenvalues" (counting doubly degenerate values once). Its tables cover lambda from 0.6 to 1.4 and its
    plots stop at 2.5.
  - M. Goodband, M. Hindmarsh, hep-ph/9503457 (1995): read. Numerics. For global strings (no gauge field) of winding N <= 5 there are negative modes for 2 <= m <= 2N - 2, so
    also m > N. For local strings the table has N <= 3, coupling ratio 1/4, 1, 4, and splitting modes m <= N only.
  - L. Almeida, Y. Guo, Dynamical instability of symmetric vortices, Rev. Mat. Iberoam. (EMS Press article 5059): read as poorly extracted text. It passes from linear to
    nonlinear instability and recalls that negative directions exist for large coupling. It does not count modes.
- **Read by Ryan's browser agent only** (2026-12-26, full PDFs in his own browser; its report, quoted and not checked again here). None of the three shows a negative direction in a mode m > n:
  - Y. Guo, Instability of symmetric vortices with large charge and coupling constant, Comm. Pure Appl. Math. 49 (1996) 1051-1080: perturbation in Corollary 2.2, p. 1066, with cos(m theta) relative to the vortex; Theorem 2.6, p. 1073,
    takes (m/n)^2 = c_0/2, where c_0 > 0 is the constant of (2.42), p. 1072. The agent concludes m < n because c_0 can be taken small. For n and coupling both large.
  - L. Almeida, F. Bethuel, Y. Guo, A remark on the instability of symmetric vortices with large coupling constant, Comm. Pure Appl. Math. 50 (1997) 1295-1300: (1.10)-(1.13), pp. 1298-1299, a test function of Hagan, rescaled, with no
    magnetic part, for |n| >= 2 and large coupling. The paper does not name the mode.
  - P. S. Hagan, Spiral waves in reaction-diffusion equations, SIAM J. Appl. Math. 42 (1982) 762-786: (4.10)-(4.11), p. 775, mode 2 (his n and m are ours exchanged). So the paper of 1997 has mode 2 for every n >= 2.
- **Not read or searched.** DataCite, the trackers of
  machine-found results, arXiv listings walked in full; 2511.20527 and the page PC-090156 not read in full.
- **What is known.** n = 1: stable for every lambda; n >= 2: stable for lambda < 1, and for lambda > 1 the modes 2..n are negative, so ind L >= 2(n - 1) (Gustafson and Sigal).
  n = 2, lambda > 1: index 2 and nondegenerate (Wang, Wei, Ye). For n = 3 the qualitative part of Theorem 1(a), (b) (for some large lambda in place of 900) is close to known results:
  Remark 6 of Gustafson-Sigal with Theorem 1.2 of 2608.04976 suggests three negative modes 2, 3, 4 for large lambda, and continuity from lambda = 1 then gives a degenerate coupling. We
  did not find this written anywhere.
  For the non-magnetic vortex, notes on a public problem page (Physics Commons, PC-90156) give index/n^2 -> 0.7577... for large n (unrefereed; only part of the page was read).
  So the constant 1/2 of Theorem 2 is not expected to be sharp.
- **Verdict:** both questions were posed as open on 2026-12-04, and no answer was found in the places listed. The record is incomplete (see "Not read or searched"), so the novelty level is `none`.
  This problem adds a written proof, read once by a second agent of the same model and reviewed by account D on another model on 2026-12-25 with no error found (a review of correctness, not of novelty), by no person, and an exact check of the numbers in it.

## Target screen

- **Why this target:** an explicit open question of a recent paper, with a finite certificate at its core.
- **Best known and the gap:** ind L >= 2(n - 1) for lambda > 1 (Gustafson and Sigal); index and kernel known only for n <= 2.
- **What would count:** full: a degenerate coupling, or a proof of nondegeneracy, for every n >= 3, and whether 2(n - 1) is sharp. Partial: one n, or one lambda.
- **First attack:** show that mode n + 1 is positive at lambda = 1 and negative at some explicit lambda, and use continuity.

## Plan

At lambda = 1 the kernel is explicit and mode n + 1 is positive. For large lambda bound the profile from above by an explicit cubic barrier and test the
form with an explicit function; both reduce to inequalities between polynomials with rational coefficients. `search.py` builds the record with sympy; `verify.py`
recomputes it with its own polynomial code and Sturm sequences. PROOF.md holds the analysis.
