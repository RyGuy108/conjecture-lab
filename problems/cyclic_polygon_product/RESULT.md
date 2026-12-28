# Result: Area of a cyclic polygon against the product of s - a_i

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof with a small computation in CI, reviewed for correctness by account D on another model (Review below)** (PROOF.md, Theorem): for n >= 5 and every convex n-gon inscribed in a circle, A <= (n/(n-2))^2/(n tan(pi/n)) * (product of (s - a_i))^(2/n), with equality only for the regular n-gon.
- **By program, in CI:** six inequalities in one variable on six intervals (Lemma 9), proved with fractions and outward rounding. Their least values are between 0.038 and 0.105.

With (16) and (18) of the source this answers the first half of its Question 3.5, inequality (21), with yes. The second half, inequality (22), is not treated.

Every claim is at novelty level `none`. Two papers of X.-M. Zhang (1997 and 1998) that may contain a proof have not been read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Lemma 9 | `uv run python problems/cyclic_polygon_product/verify.py` | 1 s |
| The lemmas from the definitions: identities, derivatives from the side lengths alone, 3,000 merges, about 17,000 random polygons for section 5, 20,000 for the Theorem | `uv run python problems/cyclic_polygon_product/check_lemmas.py` | 4 s |
| Four wrong variants of the lemmas, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Random polygons with n = 5 to 12 | `uv run python problems/cyclic_polygon_product/search.py` | 5 s |
| Controls: 2 good, 17 bad, among them for each case a margin just above the least value | `uv run conjecture-lab check` | |

Before the folder was made, a direct numerical minimisation for n = 5 to 12 found the regular polygon and the ratio 1. The proof was written and re-derived by account A, on one model.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** section 1 has a proof that (2) has exactly one solution, which was taken as well known, and section 7 says what verify.py proves in case F. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `a0751ae023b9215be27dbd7933f6c1545ba2ff1c`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** Section 1, "(2) has exactly one solution": derived again by hand, both kinds of solutions. With u = 1/(2R) and the largest side a_1, the left side of the first kind increases strictly, so it has one solution exactly if h(1/a_1) >= pi/2; for the second kind, f'(0) = 2(s - a_1) > 0, and at a zero u f'(u) = sum of tan t_i minus the tangent of the sum, which is negative because at least two of the t_i are positive and the sum is below pi/2; and for h(1/a_1) >= pi/2 a zero would force f(1/a_1) = 0 with f' tending to minus infinity, which contradicts f <= 0 after the zero. By program, in floating point: for 2,438 random lists of 3 to 9 sides, 30 per cent of them with one long side, the two equations together have exactly one solution (1,417 times of the first kind, 1,021 of the second). The new sentences of section 7 on verify.py and check_lemmas.py were read and agree with the review below; the two programs were not run again. Program: `docs/review-d/proof_wording_fable_checks.py`, which imports nothing from this folder (`uv run python docs/review-d/proof_wording_fable_checks.py`, exit 0).

### Review by account D, 2026-12-27 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model that read the proof on its own and wrote the test program; I then re-derived every step myself and read `verify.py` line by line. Author:
account A on another model (COLLAB.md), so this is a review by a different model for correctness. It is not a novelty review, and nothing here is called new.

Commit read: 85308d5540ba622a94ca2c42c44ef7dbafcd8a19, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the Theorem holds, with the equality case. No failing step found. Three remarks on wording and one fact taken from the literature are listed below.**

| Statement | By hand | By the reviewer's program |
| --- | --- | --- |
| Section 1: (2), smoothness, (3), (4) | re-derived: the kernel of the derivative of (2) is 0 also for t_1 = pi/2 (a side is a diameter) and t_1 > pi/2 (centre outside) | the determinant at 300 points, sides 0 included; (3), (4) from side lengths at 90 digits |
| Lemma 1 | re-derived; at d = 0 the area is an even function of z, so a function of p | derivative from side lengths, also one-sided at a side 0 |
| Lemma 2, (6) | re-derived | 60,000 lists of angles, sums up to pi - 1e-14 |
| Lemma 3 | re-derived | 75,000 pairs of sides, sides 0 allowed |
| Lemma 4, with sides 0 | re-derived: a side 0 has b_i = s and is left out; for four sides Brahmagupta, for three Heron; the two smallest sides have sum at most 4/n < 1 | equality with exactly four positive sides, strict otherwise |
| Lemma 5, Theorem from Proposition 6 | re-derived; the move towards each other stays in the domain when a_2 = 0 | 50,000 polygons, 576 extreme ones at 100 digits; n = 4 equal, n = 3 reversed |
| (8), (9), Lemma 7, (10), (11) | re-derived: N m >= 2v and X_0 >= 2v sin(m)/m both need that the two largest angles are merged, as the proof says; C(6 + C) > 4 with C >= sin(2/3) > 50/81 | 76,000 merging steps, least K = 0.077 |
| (12), (13), Lemma 8, (14), (15), (16) | re-derived | 43,000 polygons over the six cases; the number in Lemma 8 is 0.020511 |
| Case table of section 5 | re-derived: n = 5 is covered by B and A, n = 6 by D, C and A, n >= 7 by F, E, C and A; in F, 7 <= nu <= n | |
| Lemma 9 | | least values on a grid: 0.050, 0.041, 0.054, 0.104, 0.045, and 0.039 for the right side of (16); a second proof on whole intervals with the interval arithmetic of mpmath |

**Does `verify.py` prove Lemma 9 on whole intervals with outward rounding? Yes.** I read it in full. Every number is a fraction. Sines and cosines are enclosed by two consecutive partial sums of the alternating series for arguments in [0, 2], rounded outwards to
10^-15; pi is enclosed by 3.14159265 and 3.14159266. On a part [u, v] each term is bounded at its worse end, in the direction the proof names: (a - 1)(pi - q) at v with the lower pi, 1/tan(q/2) at u with a lower bound for the tangent, the last term at v with upper
bounds; in (15) the first two terms at the smallest pi - q, which is right by the monotonicity shown in the proof; in (16) each of the four terms on its own. The ranges are those of the table, widened to rational ends, and the parts cover them. A record can only change the number of parts
and the margin, and the margin must be positive.

**Remarks.** Nothing was changed in PROOF.md.

1. Section 1, first sentence: that a cyclic polygon with given sides exists and is unique is taken as well known, without a reference. The smoothness of R and the t_i on the whole domain rests on it (the implicit function theorem gives a smooth solution of (2) near each point, and
   uniqueness identifies it with the polygon). The helper's program found exactly one solution for 400 lists of sides; this is a test, not a proof.
2. Case F: `verify.py` proves that the right side of (16) is positive. That L(5/2, 1 + pi/q, q) is at least that right side is by hand (I re-derived it). Section 5 says so; section 7 and `claims.toml` say that `verify.py` proves Lemma 9, which for case F means this.
3. Lemma 7 holds only for the order of merging that the proof fixes. With an arbitrary pair K can be negative (777 of 20,000 trials).

The statement was compared with A. R. Chouikha, arXiv:math/0103210v1, Conjecture 2 (p. 5), which the helper opened: it is the inequality (1), stated there for every n. For n = 4 it is an identity and for n = 3 it is reversed, so n >= 5 is the right range. In the paper of Ku, Ku and Zhang the
displayed formula (21) could not be read in the copy opened; H. C. Jung's announcement and X.-M. Zhang's papers were not opened by the reviewer.

| Command | Result | Time |
| --- | --- | --- |
| `uv run python docs/review-d/cyclic_polygon_product_fable_check.py` | 24 groups of checks, no failure | 45 s |
| `verify.py` on wrong records: margin of case B 42/1000 (the least value is 0.0413), margin of case F 39/1000 (0.0389) | both refused | |
| `verify.py` on case D with 4 parts instead of 400 | accepted, rightly: a coarser cut still proves the case | |

The program imports nothing from the repository. It uses floating point and mpmath, so it is a test of the written proof, not a proof.

Only read: `check_lemmas.py`, `search.py`. Not checked: the uniqueness in remark 1 beyond the test; the history in STATEMENT.md; the correctness of mpmath.

## Dead ends

- In a first version the step for large q (section 4) rested on an inequality in two variables checked on a grid. The bound sin(m)/m >= (1 + cos m)/2 made it a hand proof.
- Bounding each angle's part by a line through 0 (Lemma 8(i)) is not enough for n = 5 with q near pi/4 and for n = 6 with q near pi/5, where the other angles are nearly equal. Jensen's inequality closes these cases.
