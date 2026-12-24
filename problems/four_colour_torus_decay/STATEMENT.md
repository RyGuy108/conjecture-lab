# Exponential decay of correlations for uniform 4-colourings of the square lattice on tori

- **Field:** mathematical physics (statistical mechanics), probability
- **Source:** A. D. Sokal, "A Personal List of Unsolved Problems Concerning Lattice Gases and
  Antiferromagnetic Potts Models", arXiv:cond-mat/0004231v3 (2000), Problem 3.2: "Prove uniqueness
  of the infinite-volume Gibbs measure and exponential decay of correlations for q = 3 on the
  hexagonal lattice, q = 4, 5, 6 on the square lattice, etc." This folder treats a part of the case
  q = 4 on the square lattice.
- **Added:** 2026-12-24

## Statement

Colourings are proper colourings with 4 colours. For n, m >= 2, P_{n,m} is the uniform measure on
the colourings of the torus Z_n x Z_m (nearest neighbours; for a side of length 2 the double edge
counts once). T_W is the 0/1 matrix on colourings of the cycle C_W with T_W(s,t) = 1 iff s_i != t_i
for all i. X is the set of colourings of Z^2, and Gibbs measures are those whose conditional law in
every finite set, given the colours outside, is uniform on the allowed colourings.

- **A.** For every W >= 2 the largest eigenvalue L_W of T_W is simple and every other eigenvalue
  has modulus at most 0.96 L_W; for even W, at most 0.94 L_W.
- **B.** For all n, m >= 2, and real functions A, B of the colours in two boxes with sides at most r at
  l-infinity torus distance d,
  |Cov_{n,m}(A,B)| <= 2 exp(max(20, r/50)) |A|_inf |B|_inf exp(-d/100).
- **C.** As min(n,m) -> infinity in any way, P_{n,m} converges weakly to one Gibbs measure mu, with an
  exponentially small error on local functions. If A depends on {x_1 <= 0} and B on {x_1 >= d}, both
  square integrable, then |Cov_mu(A,B)| <= 0.94^d (Var A Var B)^(1/2).
- **D.** mu is the only translation-invariant Gibbs measure, the only one invariant under some
  finite-index subgroup of Z^2, and the only translation-invariant measure of maximal entropy.
  Averages of local functions over an l x l box concentrate at their mu-value with an error
  probability exp(-c l^2), uniformly in the boundary condition.

The precise statements, with all constants, are in Section 0 of PROOF.md.

**Not shown:** that mu is the only Gibbs measure among all Gibbs measures (the uniqueness half of
Sokal's problem in the usual sense); decay of correlations in a finite box with given boundary
colours; extremality of mu; anything at positive temperature, for other numbers of colours, or for
Glauber dynamics. There is no Lean challenge.

## Literature check

**Searches (all 2026-12-24).** Two passes: the scouting pass of round 7, whose log is repeated here, and
a second pass on the same day while this folder was written.

- alphaXiv paper search, second pass: "Exponential decay of correlations or uniqueness of
  (translation-invariant) Gibbs measure / measure of maximal entropy for uniform proper 4-colorings of
  the square lattice Z^2 ..., including via purity bootstrap / doubling criterion": 12 results, nothing
  on decay or uniqueness for q = 4 on Z^2. "Uniqueness of the translation-invariant (periodic) Gibbs
  state or ground state deduced from torus partition function doubling / purity bootstrap criterion;
  classical lattice models" (since 2026-09-01): 10 results, only Grover's paper and quantum chains.
- alphaXiv, scouting pass, five searches: the doubling criterion on classical models since September 2026;
  4-colourings of Z^2, uniqueness, maximal entropy; finite-lattice criteria for hard squares, Potts,
  dimers; papers that follow Grover or the Haldane-gap proof; four-state antiferromagnet and
  Ashkin-Teller. Nothing on q = 4 decay or uniqueness.
- Web search, second pass (extended): "proper 4-colorings of Z^2 unique measure of maximal entropy
  exponential decay correlations torus doubling criterion partition function 2026": nothing on the
  statement. Scouting pass: 8 further queries (4-colouring decay 2026; unique maximal entropy;
  doubling criterion for classical models; Z(2L,2L)/Z(L,L)^4 criterion; Sussman and Alpoge;
  hexagonmath; Zenodo colourings; sharp purity bootstrap): nothing on q = 4.
- GitHub issue and pull request search, second pass: '"antiferromagnetic Potts" "square lattice"' (3
  issues), '"antiferromagnetic Potts"' (21 pull requests), '"purity bootstrap"' (90 issues, 331 pull
  requests, the 8 most recent of each looked at by title), '"4-colorings" "maximal entropy"' (1),
  '"four-colorings" "square lattice"' (0 pull requests), and within OpenRSI-Foundation/physics-commons
  '"four-colour"' (4 issues): titles only, none claims this statement. Repository search: "purity
  bootstrap" (10; lluiseriksson/sharp-purity-bootstrap and rs9io/haldane-purity-lean are related, both on
  quantum chains), "4-colorings square lattice" (0). Scouting pass: "PC-932", "PC-657", "colorings
  square lattice", "purity bootstrap", "Potts", "Sokal" in the two large agent repositories, and code
  search with two wordings: nothing on q = 4.
- **Not searched or not readable:** Zenodo and DataCite (hosts blocked from this machine), zbMATH,
  MathSciNet, Google Scholar, citation lists of Sokal's paper. The page of
  physics-commons issue 1258 ("PC-932, Clarify the zero-temperature four-colour exception to strong
  spatial mixing"; search shows it closed, last updated 2026-12-24) could not be opened in the second pass; the scouting pass read it
  as a challenge without a solution, on the related question of strong spatial mixing. It must be
  read before anything is said about priority.

**Sources opened on 2026-12-24** (full text through alphaXiv, the parts named):

- Sokal, arXiv:cond-mat/0004231v3: Section 3 and Problem 3.2, quoted above.
- T. Grover, "Extensions of the Haldane gap proof: higher dimensions, near degeneracy, fermions and
  tensor-network states", arXiv:2611.07400v1: Sections I, II, VI, Appendix A.1, reference list. Section
  VI gives the criterion for two-dimensional tensor-network norms with Hermitian transfer operators in both
  directions: a finite test, all even widths, decay on cylinders and squares, one limit along growing even
  rectangles. Its simple example has classical Ising weights at tanh K = 1/10. No colourings, no odd
  sides, no statement on Gibbs measures.
- S. Lu, "Bridging Gaps with Tensor Networks: From the Haldane Gap and Beyond", arXiv:2611.11049v1: main
  text and SI.B to SI.F. The sharp squaring inequality (Lemma 2 of PROOF.md) is its equation (5), the
  recursion with two purities its equation (6).
- H. Tasaki, "On the uniqueness of translation-invariant ground states of the S = 1 Heisenberg and J-D
  antiferromagnetic chains", arXiv:2610.34330v2: Sections 1, 2, 5 and 11. The scheme "small free-energy error plus
  exponential moments per block" for uniqueness in the translation-invariant class; also the step to
  periodic states.
- N. Alon, R. Briceno, N. Chandgotia, A. Magazinov, Y. Spinka, "Mixing properties of colorings of the Z^d
  lattice", arXiv:1903.11685v2, read in full: Theorem 4.4 (for d + 2 <= q <= 2d the colourings have the
  finite extension property but are not topologically strong spatial mixing), and Question 5.2 ("For
  what values of q and d does X have a unique Gibbs measure?"), for which q = 4, d = 2 is a case not settled there.
- J. Platnick and D. Randall, "Efficient algorithms for uniformly sampling four- and five-colorings of
  grid regions", arXiv:2611.35288v1: Sections 1, 2, 4. For q = 4 a randomized approximation scheme; "we do not
  know whether Glauber dynamics for four colors is rapidly mixing" on rectangles; no statement on
  correlations for q = 4.

**Sources read only in the scouting pass** (not opened again): L. A. Goldberg, M. Jalsenius, R. Martin, M.
Paterson, arXiv:math-ph/0507067 (strong spatial mixing for q >= 6, and for q = 4 at equal-pair weight at least
0.262); R. Peled and Y. Spinka, arXiv:2001.11566 (end of Section 1.3); M. Dober, arXiv:2406.06266
(Ashkin-Teller, a region that does not contain this model); hexagon 2612.00919 (gauge theory, same criterion),
which attributes a statement on unique periodic Gibbs states to a manuscript of Sussman and Alpoge.

**Not opened:** that manuscript; the OpenAI preprint on the Haldane gap (24 September 2026); K. Schmidt, Pacific J.
Math. 170 (1995); R. Burton and J. Steif, Ergodic Theory Dynam. Systems 14 (1994); Lanford and Ruelle. None is used in the
proof.

**What is known.** Uniqueness and decay are proved for q >= 6 on the square lattice (the paper of Goldberg
et al., and Achlioptas, Molloy, Moore, Van Bussel, as cited by Platnick and Randall). For q = 4 at zero
temperature no proof of decay in any periodic or infinite setting was found. The doubling criterion is
known and is due to the papers above.

**Verdict:** partly settled here, by a written proof read once by a second agent of the same model, by no person and no other model. The proof covers decay on all
tori and uniqueness among Gibbs measures invariant under a finite-index group of translations. Uniqueness
among all Gibbs measures for q = 4 stays open. No statement about novelty is made.

## Target screen

- **Why this target:** a named open problem in a list by a leading author, and a part of it that one exact finite
  computation decides. The transfer matrices of the colouring model are symmetric in both directions, which
  is what the doubling criterion needs.
- **Best known and the gap:** strong spatial mixing for q >= 6; for q = 4 nothing at zero temperature. Mixing in
  arbitrary regions is false for q = 4, so the usual finite-size conditions with arbitrary boundary do not apply directly.
- **What would count:** full: uniqueness of the Gibbs measure and decay in it. Partial: a uniform gap of the transfer
  matrices; decay on all tori; one limit; uniqueness in the translation-invariant class.
- **First attack:** find the smallest N at which 1 - Z(2N,2N)/Z(N,2N)^2 is below the fixed point 0.206 of the
  recursion. N = 8 works (0.1765); the scouting pass found that N = 4 and N = 6 do not (0.634, 0.365, floating point).

## Plan

crosscheck.c counts colourings modulo three primes; search.py joins the residues and writes result.json with
upward rounded recursion bounds. verify.py counts again by a different method, for the strips along the other
direction, in exact integers, and checks every inequality that Theorem A needs. PROOF.md holds the steps to
all widths, all tori, the limit and the uniqueness statement. Nothing is formalized in Lean.
