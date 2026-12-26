# Exponential decay of correlations on tori for 4-colourings of the square lattice and the antiferromagnetic Potts model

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
colours; extremality of mu; anything for Glauber dynamics. There is no Lean challenge.

### Positive temperature and 3 or 5 colours

The antiferromagnetic Potts model gives a colouring with q colours, proper or not, the weight w^(number of
equal neighbouring pairs), w = exp(-beta) in [0,1]; w = 0 is the uniform measure on proper colourings. On a torus
with a side of length 2 the edges in that direction are double. T_W is the symmetric transfer matrix on Q^W
with entries w^(e(s)/2 + #{i : s_i = t_i} + e(t)/2), e(s) = equal neighbours in s on the cycle C_W. The
statements hold for all w in U, with constants that do not depend on w, in three cases:

| q | U | all W: ratio at most | even W: ratio at most | rate a |
|---|---|---|---|---|
| 4 | [0, 1] | 24/25 | 47/50 | 1/100 |
| 5 | [0, 1] | 77/100 | 37/50 | 1/100 |
| 3 | [61/256, 1] | 973/1000 | 97/100 | 1/125 |

- **A.** The largest eigenvalue of T_W is simple and every other one has at most the given multiple as modulus.
- **B.** On every torus covariances are at most 2 exp(max(20, 2ar)) |A|_inf |B|_inf exp(-a d).
- **C.** The torus measures converge to one Gibbs measure mu_w, at an exponential rate uniform in w.
- **D.** mu_w is the only translation-invariant Gibbs measure, the only one invariant under some finite-index
  subgroup, and the only equilibrium state; box averages concentrate with error probability exp(-c l^2),
  uniformly in w and in ALL boundary conditions, those with equal neighbours included.
- **E.** The free energy per site is continuously differentiable in beta with a Lipschitz derivative.

The precise statements are in Section 0 of PROOF_POTTS.md. **Not shown:** uniqueness among all Gibbs measures or
decay with given boundary colours where it is not published already (q = 4 with w < 0.262, q = 5 with w < 0.127, q = 3
with w < 0.393); anything for q = 3 and w < 61/256; analyticity; w > 1.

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
- **Third pass (literature agent, same day).** Zenodo search page: 4 results, only 24987788 is near (certified
  entropy of 4-colourings, no gap or uniqueness). DataCite: 55 records, first 50 read by title: none. arXiv advanced
  search, December 2025 to December 2026: 16 results, none covers q = 4 on Z^2. OpenAlex citing lists of Sokal's list,
  Goldberg et al., Alon et al., Peled and Spinka (86 titles), Ferreira and Sokal (75), Grover and Lu (11): none.
  leapsinbounds.org and zerothesis.com: nothing on lattice colourings. The page of PC-932 says "partly
  solved" (last checked there 2026-12-19) and asks for uniqueness among all Gibbs measures at q = 4; it cites
  Briceno, arXiv:1411.2289, Prop. 6.6, for the failure of strong spatial mixing on arbitrary regions. The result here is
  partial progress on that question.
- **For the Potts part (fourth pass, same day).** alphaXiv, "Uniqueness of Gibbs measure, spectral gap of the transfer
  matrix or exponential decay of correlations for the 3-, 4- and 5-state antiferromagnetic Potts model on the square
  lattice at low positive temperature, for all temperatures": 14 results, on trees, random graphs and ferromagnets,
  none on this. Web, "antiferromagnetic Potts model square lattice q=4 OR q=5 OR q=3 rigorous proof uniqueness Gibbs
  measure exponential decay all temperatures 2026 transfer matrix finite criterion" (extended) and "Markus
  Jalsenius PhD thesis Warwick Potts model strong spatial mixing square lattice q=3 q=4 q=5 improved lambda
  machine-assisted": only the known papers. **The thesis was not found and not read. Goldberg et al. say that better
  bounds for q = 3, 4, 5 "will appear" in it, so the published ranges of strong spatial mixing may be larger
  than the ones quoted here.**
- By Ryan's browser agent in his own browser, 2026-12-26 (its report, not checked again here): Google Scholar, all 60 works citing Sokal's list and keyword searches; MathSciNet
  (MR1835744) and zbMATH (Zbl 0999.82021), citation lists not read through; Zenodo; GitHub. No decay theorem on tori or in infinite volume for q = 4 or
  5 at every temperature. Of Jalsenius's thesis only the ProQuest preview was seen, so its ranges are still not known.
- **Not searched or not readable from here:** zbMATH and Google Scholar (bot checks), MathSciNet, OEIS (request
  blocked). At the second pass Zenodo and DataCite were blocked too. The page of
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
- L. A. Goldberg, M. Jalsenius, R. Martin, M. Paterson, "Improved mixing bounds for the anti-ferromagnetic Potts model on
  Z^2", arXiv:math-ph/0507067v3 (LMS J. Comput. Math. 9 (2006)): Theorem 3, strong spatial mixing for q >= 6 and all w,
  q = 5 and w >= 0.127, q = 4 and w >= 0.262, q = 3 and w >= 0.393; it implies uniqueness among all Gibbs measures. The
  paper says that it is believed for all w in [0,1] if q > 3 and all w > 0 if q = 3.
- M. Dober, "On antiferromagnetic regimes in the Ashkin-Teller model", arXiv:2406.06266v3. The 4-state Potts
  antiferromagnet is its model with J = J' = U = -K, K > 0. Flipping both Ising spins on one sublattice turns this into J = J' = K, U =
  -K, which is in the regime J, J' > 0 > U that the paper studies. It is still not covered: the region with
  correlation inequalities is tanh U >= -tanh J tanh J', which fails for U = -J at every finite J > 0, and Theorem 1 needs J
  small and |U| large.
- The manuscript of Sussman and Alpoge (GitHub, ethanwsussman/Yang--Mills-LLM-experiment, YM3/YM3_II.tex, section "A
  finite-lattice criterion for confinement"), statements read by the literature agent, proofs not read. For SU(2) lattice gauge
  theory in three dimensions: one inequality on doubled boxes gives one limit of all periodic boxes, which is the only
  periodic Gibbs state, and exponential convergence for periodic boxes of every shape. This is the scheme used
  here. No spin model or colouring is treated there. Its repository calls it largely machine written and not vetted.

**Sources read only in the scouting pass** (not opened again): R. Peled and Y. Spinka, arXiv:2001.11566 (end of Section
1.3); Francescato, number 2612.00919 **on hexagonmath.org** (https://hexagonmath.org/pdf/2612.00919v3; this is not the arXiv paper
with the same number), gauge theory with the same criterion, which describes the uniqueness of the periodic Gibbs
state in the manuscript above as "the DLR equation together with the chessboard estimate on the torus".

**Not opened:** the OpenAI preprint on the Haldane gap (24 September 2026); K. Schmidt, Pacific J.
Math. 170 (1995); R. Burton and J. Steif, Ergodic Theory Dynam. Systems 14 (1994); Lanford and Ruelle. None is used in the
proof.

**What is known.** Uniqueness and decay are proved for q >= 6 on the square lattice (the paper of Goldberg
et al., and Achlioptas, Molloy, Moore, Van Bussel, as cited by Platnick and Randall). For q = 4 at zero
temperature no proof of decay in any periodic or infinite setting was found. The doubling criterion is
known and is due to the papers above, and so is the scheme that leads from it to uniqueness in the periodic
class. For q = 5 at w = 0, Platnick and Randall prove a contraction estimate on two-row strips (Lemma 3.1), and
repositories of December 2026 claim uniqueness (challenge PC-657 of physics-commons; seen by title, not checked). For q = 3 at w = 0
algebraic decay is expected.

**Verdict:** partly settled here, by a written proof that no person has read (reviewed by another model on
2026-12-25: RESULT.md, Review). The proof covers decay on all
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
all widths, all tori, the limit and the uniqueness statement. For positive temperature crosscheck_potts.c computes the
partition functions as polynomials in w, search_potts.py writes the records, verify_potts.py checks them and the
inequalities for all w at once, and PROOF_POTTS.md is the written proof. Nothing is formalized in Lean.
