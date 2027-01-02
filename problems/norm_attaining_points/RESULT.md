# Result: At how many points does a matrix from l_2^n to l_p^n attain its norm?

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md): for every real p > 2 and every invertible real matrix the number of these points is finite. There is a bound that depends on n only, the same for all p > 1 other than 2. For even p the number is less than (p-1)^n.
- **By program, in CI, with fractions:** for five 2 x 2 matrices and p = 4, 6 and 8 the exact numbers are 2 or 4. This is a small test and does not support the proof.

The proof for p that is not even uses three deep theorems: Ax's theorem on exponentials of power series, the o-minimality of the real numbers with the exponential function, and the structure of tropical varieties.

Every claim is at novelty level `none`: the usual review databases were searched only in part, and the source was read only in its abstract (STATEMENT.md).

## How it was checked

Python 3.13 with numpy on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The numbers of points for five matrices | `uv run python problems/norm_attaining_points/verify.py` | under 1 s |
| Equation (1) at maxima for seven values of p and n = 2, 3, 4; the maxima of symmetric matrices are isolated | `uv run python problems/norm_attaining_points/check_lemmas.py` | 1 s |
| Two wrong variants, both noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls | `uv run conjecture-lab check` | |

The proof was written by account A and read three times line by line on the same model. The places to attack first are inequality (3), where Ax's theorem is used, and (4) and (5) on the tropical variety. Sections 1, 2 and 5 are elementary.

## Review

### Review by account D, 2027-01-01 (correctness of PROOF.md; no judgement on novelty)

- **Reviewer's model:** claude-fable-5-2 (Claude Fable 5.2). The proof was written on Claude Opus.
- **Commit read:** c49a134d697da755bac07db32fffde84adb7de58. In the checkout (HEAD 21fbcd06) the folder is identical to that commit (`git diff --quiet c49a134d HEAD -- problems/norm_attaining_points`); PROOF.md has SHA-256 2a0b1b25...aff3ff in both.
- **Verdict:** parts (a), (b) and (c) of the Theorem **hold**. I found no false or unproved step that the Theorem needs. The points below are wording points, one gap in the literature record, and remarks.
- **What the verdict rests on:** my own derivation of every step, and three quoted theorems that I did not open and used as I know them: Ax's theorem (1971) in the form "y_1..y_t in sC[[s]] linearly independent over Q gives tr.deg_C C(y, exp y) >= t + 1"; o-minimality of the real exponential field (Wilkie 1996); analytic cell decomposition (van den Dries and Miller 1994). Uniform finiteness in o-minimal structures (part (b)) is standard; not opened either.

#### The questions of the task

1. **Real or complex scalars.** Real, in Linde's paper and in the folder. The proof uses signs of real coordinates. Over the complex numbers the set C contains with z all e^(i theta) z, so the question is only about real scalars.
2. **z and -z.** They count as two points. Linde does the same (p. 149: for p = 2, card(C) = 2 or infinite; p. 146: card(C) = 2k for diagonal SS*). verify.py prints two points for each direction.
3. **Why C is finite, also where |t|^p is not analytic.** The proof does not show that each maximizer is isolated by a Taylor expansion. It fixes the support and the signs of x = Sz. On each such piece the coordinates are positive and satisfy the system (2), which is analytic there. Zero coordinates are outside the unknowns of (2). Finiteness on a piece is the Proposition. An infinite piece would give an analytic arc (o-minimality); sections 3 to 5 exclude an arc. So the case of a non-integer p and a maximizer with a zero coordinate of Sz is covered. Linde's own example (p. 151-152) has a maximum that is flat to order 4, so a Hessian argument cannot work; the proof does not use one.
4. **Invertibility.** Used once, in (1): G = (S S^T)^(-1). Without it the statement is false. The 3 x 3 matrix with rows (1, 0, 0), (1/2, sqrt3/2, 0), (-1/2, sqrt3/2, 0) has |Sz|_4^4 = (9/8)(z_1^2 + z_2^2)^2, so for p = 4 it attains its norm on the whole circle z_3 = 0 (checked exactly, section D of my program). The zero matrix is a trivial example.
5. **The bound in n.** Not Bezout, Khovanskii or Milnor-Thom. Part (b) uses uniform finiteness for a definable family in an o-minimal structure; its only hypothesis is that every member of the family is finite, which is the Proposition for all a > 1 and all real c. No non-degeneracy of solutions is needed. The family (a, c, u) with a > 1 is definable in the real exponential field. The sum over supports and signs is right. No explicit N(n) comes out, as RESULT.md says.
6. **(p-1)^n for even p.** Correct. The n equations x_i^(p-1) = L (Gx)_i have degree p - 1 and no common zero at infinity (there x_i^(p-1) = 0 for all i). So the solution set is finite and Bezout gives at most (p-1)^n points; only finiteness is needed for Bezout's upper bound, not simple zeros. x = 0 is a solution, so card(C) <= (p-1)^n - 1. The count with multiplicity is exactly (p-1)^n in all cases I computed (section C).

#### Place by place

| Place in PROOF.md | By hand | By program |
| --- | --- | --- |
| Section 1, (1): y = L G x | re-derived (Lagrange's rule; F is C^1 for p > 1; the multiplier is L) | exact at 1440 rational critical directions of 2 x 2 matrices with entries -3..3, p = 4, 6, of which 576 at matrices with S S^T != S^T S; the variant with (S^T S)^(-1) fails. Floats: 108 maximizers, p = 1.5, 1.8, 2.5, 3, pi, 4.7, n = 2, 3, 4, rest below 2e-10 |
| Section 1, (2) for p > 2 | re-derived: c_ij = L e_i e_j G_ij (e = signs) does not depend on the point, since L is the same on C; different points with the same support and signs give different r | no |
| Section 1, the case 1 < p < 2 | re-derived: G_I is positive definite; a = 1/(p-1) | floats only (E1, p = 1.5, 1.8, through (1)) |
| Proposition, statement | true also for singular c and for zero rows (then there is no solution). For rational a = k/m I proved it in another way: with r_i = t_i^m the system t_i^k = sum c_ij t_j^m has no zero at infinity | n = 2: finite for all 2500 systems with a = 3/2, 2, 5/3, 3 and whole c_ij in -2..2 (gcd of the two polynomials is 1); the variant a = 1 is not finite |
| Section 2, part (c) | re-derived (see 6 above) | Groebner bases: exactly (p-1)^n solutions with multiplicity for 5 matrices, n = 2, p = 4, 6, two values of L, and 3 matrices, n = 3, p = 4; the variant p = 2 is not finite. n = 2: card(C) <= 4 <= p, proved, for all 248 invertible matrices with entries -2..2 (up to sign), p = 4, 6, 8 |
| Section 3, the arc | re-derived. An infinite definable set has dimension >= 1. Analytic cell decomposition gives the arc; the curve selection lemma for the analytic set would do as well | no |
| Section 3, B, Z | re-derived: Z lies in the coset and is irreducible; t >= 1, e >= 1 | no |
| Section 3, M has real dimension d | re-derived (h and b are complexifications of real spaces) | no |
| Section 3, (3) | re-derived. The l_k are real analytic because a character of B extends to a monomial on T, and the coordinates are positive. No whole-number combination vanishes: else the arc is in a coset of the component of the kernel of a character, of dimension t - 1. (u - u(0), a(u - u(0))) is in b because m.w is real and exp(m.w) = 1. tr.deg C(l) <= d; tr.deg C(e^l) = e because X_1..X_t are coordinates on B. Ax gives d + e >= t + 1 | no |
| Section 4, properties of Trop(Z) | re-derived from the definition as written: the set is closed by definition, lies in b_R, and satisfies "the least valuation occurs twice". The theorem on its structure as a fan is not needed | no |
| Section 4, (4) | re-derived: a zero row of c is impossible on the arc; m_i >= min_j n_j; at the least n_i, (a-1) m >= 0 | brute force, exact: a = sqrt2 with entries p + q sqrt2 (631 vectors, n <= 3, meet the hypothesis), a = 3/2, 2, 3 with whole entries, no violation; a = 1 and a = 1/2 give violations |
| Section 4, (5) | re-derived: rational subspaces are dense in the Grassmannian of b_R; a limit of unit vectors of Trop(Z) in M_k with H <= 0 lies in Trop(Z) and in M and contradicts (4) | no |
| Section 5, the curve Y | re-derived: fibre dimension >= e - (t - d) >= 1; Trop(Y) is inside Trop(Z) and inside M' | no |
| Section 5, punctures | re-derived: Y is affine, so a puncture exists; the order vector is a valuation vector of the generic point; it is not 0 because the normalisation map is finite, so a point of Y' that maps into Y belongs to the normalisation | no |
| Section 5, the contradiction | re-derived: F = f_1...f_n is a unit on Y, has positive order at every puncture, and the orders add up to 0 | no |
| Section 6, part (b) | re-derived (see 5 above) | no |
| Section 7 and verify.py | read verify.py line by line: division by the squared linear factors and Sturm's chain are right; the method is sound | my own method (critical polynomial, rational root isolation, interval values) gives the same 15 numbers; verify.py and my method agree on 104 further cases |

Sections 3 to 5 cannot be tested by a small case; neither the folder's programs nor mine reach (3) and (5).

#### What I only read, and what I did not check

- Only read: search.py, test_problem.py, check_lemmas.py (I ran them), claims.toml, status.toml entry.
- Not opened: Ax (Ann. of Math. 93, 1971), Wilkie (1996), van den Dries and Miller (1994). I did not compare their hypotheses with the printed texts.
- Not run: `make check`, `conjecture-lab check`, `lake build` (repo-wide; two other reviewers were on the machine). No Lean.
- Not done: a new search for prior art, and any judgement of novelty.
- The exact count of maximizers for matrices with irrational maximizers: my program gives a proved upper bound there, not the exact number.

#### Sources opened

- W. Linde, Note di Matematica 12 (1992) 145-155: the full paper, all 11 pages, read as page images from the journal's PDF (https://ese-journals.unisalento.it/index.php/notemat/article/download/i15900932v12p145/1156; the DOI leads there). A copy is in my output folder. The statement of the folder agrees with it: S real, regular, n x n; C = {z in R^n : |z| = 1, |Sz|_p = |S|}; Theorem 1 is the case 1 < p < 2; p = 1 and p = 2 are treated apart (p. 149).
- J. Pila, J. Tsimerman, arXiv:1412.8255, pages 1 to 3, for the statement of Ax's theorem. It gives the geometric form for exp with cosets of subtori; in the text I extracted, the inequality sign is printed as "=". So this confirms the setting, not the exact inequality.
- One web search for a source on uniform finiteness and cell decomposition, and one for earlier answers to Linde's question: nothing that I used.

#### Wrong records

Fed to verify.py by `norm_attaining_points_fable_feed.py`, one file each, all my own (folder `wrong_records/`):

- 337 wrong records: 14 wrong in content by hand (a minimum, a local maximum that is not global, a direction that is not critical, one direction too many, one missing, a singular matrix with its true maximum, parallel directions, odd p, p = 22, a wrong second entry, and others), 19 wrong in form (p as a string, a float, NaN, true, a 3 x 3 matrix, an entry above 1000, a dict, an empty list, no directions, the zero direction, a key twice, a cut file, and others), and 304 made by program from the 104 cases (a matrix with entries -2..2 and p = 4 or 6) whose maximizers are all rational (an extra direction, another direction, one missing, one swapped). **All 337 were refused.**
- 108 true records that are not in the folder (4 by hand, 104 by program): all accepted.
- The 4 good and 19 bad controls of the folder: exit 0 and exit 1 as they should.

#### Errors, gaps and wording points

No error. No gap that the Theorem needs.

1. (Literature record, STATEMENT.md.) The paper can be read: the PDF is a scan of 11 pages. STATEMENT.md and the claim in status.toml say that it could not be read. It says more than the abstract: p. 146, "It seems to be open if always card(C) < infinity also for those p. We conjecture that this is so at least if p is not an even integer."; p. 151 repeats that the question is open. So Linde doubted the even p; the folder's part (c) settles exactly those by Bezout. Also p. 146: for diagonal SS* and p > 2, card(C) = 2k <= 2n, k the multiplicity of the largest eigenvalue; for p < 2 it is open whether card(C) <= 2^n; and the earlier proof of R. Grzaslewicz (Lin. Multilin. Alg. 24 (1989) 117-125) for p < 2 is called incorrect. The record should say this, and the source should be marked as read.
2. (Section 3, wording.) "l_k is a real analytic function" needs one line: a character of B is the restriction of a monomial of T, and the coordinates of P(s)P(0)^(-1) are positive.
3. (Section 3, wording.) Analytic cell decomposition is quoted for the real exponential field; van den Dries and Miller treat the larger structure with restricted analytic functions. That is enough, since a set definable in the smaller structure is definable in the larger one. (Quoted from memory, see above.)
4. (Section 4, wording.) The sentence that Trop(Z) is a finite union of rational cones is true but not used. The proof uses only that the set is closed, which the definition as a set of limits gives at once. So "the structure of tropical varieties" in RESULT.md is not a dependency of the proof.
5. (Section 5, wording.) "the puncture would belong to the normalisation" needs the reason: the normalisation map is finite.
6. (PROOF.md section 7 and METHOD.md section 7.) PROOF.md does not list (3), (4), (5) and section 6 as "not checked by program". check_lemmas.py tests (1), the case p < 2 and numbers of maxima with floats; it reaches none of sections 3 to 6.
7. (RESULT.md, Dead ends.) "The most seen is 2n" can be improved, see the remark below: 12 points for n = 5, p = 4.
8. (Remark.) The five matrices of result.json are all symmetric. This does not matter for verify.py, which does not use G.
9. (Remark, section 2.) The argument gives card(C) <= (p-1)^n - 1. For n = 2 the true bound is much smaller: the critical directions are zeros of a binary form of degree p, so card(C) <= p.
10. (Remark.) The argument of section 2 also proves the Proposition for every rational a > 1 without Ax or o-minimality (substitute r_i = t_i^m). Only irrational p needs sections 3 to 5.

#### Remark: a matrix with more than 2n maximizers (my own work, not reviewed by anyone)

Let n = 5, p = 4, S_c = I + cJ with J the all-ones matrix, c >= 0, e = (1,...,1)/sqrt5, beta = (1+5c)^2, A(c) = |S_c e|_4^4 = beta^2/5. For a unit vector z write z = m(1,...,1) + w with w orthogonal to (1,...,1) and tau = |w|^2. Then (S_c z)_i = mu + w_i with mu^2 = (1 - tau) beta / 5, and

F_c(z) - A(c) <= tau [ -beta^2 (2 - tau)/5 + 6 (1 - tau) beta/5 + 4 sqrt((1 - tau) beta tau/5) + tau ].

- For beta >= 10 the bracket is negative for all tau in (0, 1] (at most -beta^2/5 + 6 beta/5 + 2 sqrt(beta/5) + 1 < 0). So for c >= (sqrt10 - 1)/5 = 0.4325 only e and -e are maximizers.
- At c_1 = 4/25 the direction (6,1,1,1,1) has a larger value than e (exact, section H), so e is not a maximizer.
- Let c* be the supremum of the c at which e is not a maximizer. Then 4/25 < c* <= 0.4325, e is a maximizer at c*, and there are c_k -> c* with maximizers z_k other than e and -e. For 3.24 <= beta <= 10 and 0 < tau <= 10^(-4) the bracket is negative, so the z_k stay away from e and -e. A limit z* is a maximizer at c* other than e, -e.
- On sum z_i = 0 the value is sum z_i^4 <= 1 < A(c*), so sum z*_i != 0 and -z* is not a permutation of z*. z* is not constant, so it has at least 5 permutations. F is invariant under permutations and sign. So S_c* attains its norm at at least 2 + 10 = 12 unit vectors, and it is invertible.

With floats: c* = 0.174165739 and exactly 12 maximizers are seen. In the same family floats show 8 for n = 3, p = 10; 10 for n = 4, p = 6; 12 for n = 5, p = 3, 4, 6; 14 for n = 6, p = 10 (E3; the search for the tie is coarse, "no tie found" says nothing). For random matrices only 2 are seen (E2).

#### Commands

From the checkout root; OUT is my output folder.

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python problems/norm_attaining_points/verify.py` | exit 0, prints the claim | 0.05 s |
| the same on each file of `controls/verify/good` and `bad` | 4 times exit 0, 19 times exit 1 | under 2 s |
| `uv run --no-sync python problems/norm_attaining_points/check_lemmas.py` | ok: equations, ok: number | 0.9 s |
| `... check_lemmas.py --self-test` | both wrong variants noticed | 0.1 s |
| `PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python -m pytest problems/norm_attaining_points -q -p no:cacheprovider` | 27 passed | 1.4 s |
| `uv run --no-sync python OUT/norm_attaining_points_fable_own.py` | checks: 6495, failures: 0 (10 wrong variants inside, all noticed) | 27 s |
| `uv run --no-sync python OUT/norm_attaining_points_fable_feed.py problems/norm_attaining_points/verify.py OUT/wrong_records` | 108 true accepted, 337 wrong refused, exit 0 | 18 s |
| `uv run --no-sync python OUT/norm_attaining_points_fable_explore.py` | exit 0 (floats, evidence only) | 11 s |

The float program had two faulty versions of its part E4 before the one kept (loss of digits for singular c; a relative test that a system without solutions meets near r = 0). Both are described in its text. E4 is a search on a grid and proves nothing.

Nothing was changed, committed or pushed in the checkout.

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0, the same count of checks), copied the reviewer's program to `docs/review-d/norm_attaining_points_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to c49a134d697da755bac07db32fffde84adb7de58, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends

- No explicit bound N(n) comes out of the proof.
- The largest number of points for given n was not studied. The most seen is 2n, for the identity matrix and matrices near to it.
