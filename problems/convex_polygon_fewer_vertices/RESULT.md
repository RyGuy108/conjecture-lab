# Result: Convex polygons with fewer vertices inside and around a convex polygon

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

P is a convex n-gon of area A; k vertices, or k sides, are given up.

- **Written proof, not yet reviewed by a different model** (PROOF.md, Theorem 1): for n >= 24k/7 P contains a convex polygon with n - k vertices and area at least A (1 - (4k/n) sin^2(pi/n)); this is best possible, and only affinely regular n-gons reach it. For k <= 12 the range begins a little earlier, for k = 2 at n = 6; with the known value for n = 5 the case k = 2 is complete.
- **Checked in CI with whole numbers:** a convex 89-gon in which every convex polygon with 59 vertices has less than A (1 - (120/89) sin^2(pi/89)); also a 77-gon with k = 26 and a 135-gon with k = 45. So the formula fails at n = 3k - 1 and n = 3k, although it cannot be refuted there by polygons close to the regular (n-1)-gon.
- **Written proof, same standing** (Theorem 2): the formula fails for 2k < n <= 3k - 2, and for all large n with 2k <= n <= 3.098 k, so at n = 3k + c for every c and all large k. The defect with d = 24 on which 3.098 rests is checked in CI; one with four points gives 3.04 and can be checked by hand.
  The part 2k < n <= 3k - 2 is a short step from the values for regular polygons of Du, Feng and Tan (2013), and for (n, k) = (7, 3) D. Ireland drew this conclusion on 24 December 2026 (STATEMENT.md). The three polygons above and the part for large n beyond 3k - 2 do not follow in this way.
- **Written proof, same standing** (Theorem 3): for k >= 2 and n >= 5k - 1 P lies in a convex polygon with n - k sides and area at most A (1 + (k/n) tan(pi/n) tan(2 pi/n)), with equality only for affinely regular n-gons. The formula fails for 2k < n <= 3k - 2, n >= 11.

The case k = 1 is known inside (Trela, November 2026, through an inequality of L. Fejes Tóth, which is also the key inequality here) and outside (Gronchi and Longinetti 2008, as quoted). Every claim is at novelty level `none`: Gronchi and Longinetti's paper was not read in full, and Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| The three polygons, the two defects and the two finite ranges, with whole numbers and fractions | `uv run python problems/convex_polygon_fewer_vertices/verify.py` | under 1 s |
| The steps of the proofs on examples | `uv run python problems/convex_polygon_fewer_vertices/check_lemmas.py` | 9 s |
| Eleven wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| A search for a defect with four points (reaches 3.045) | `... search.py --climb` | 1 s |
| Controls: 3 good, 33 bad | `uv run conjecture-lab check` | |

Before the folder was made, another program (128-bit integers, all sets of exactly k dropped vertices) found the same least losses for the 77-gon, the 89-gon and the 135-gon, and interval arithmetic with Lemma 6 of PROOF.md gave them once more.

The proof was written by account A. Theorems 1 and 3 were read a second time line by line on the same model before the folder was made, Theorem 2 (b) and (c) when the folder was written. That last reading added the condition G >= 1 to Lemma 6, which its proof needs and which all uses satisfy, and Theorem 3 (b).

## Review

None yet by a different model. A reviewer should begin with Lemma 6 and the end of the proof of Lemma 7 (section 8), then Lemma 2, part (ii), and Case 2 in section 3.

## Dead ends and open points

- Where the formula inside begins to hold is open: between 3.098 k and 24k/7 = 3.4285... k for large k. Longer defects seem to give up to about 3.114 (numerical). For small k no polygon worse than the regular one was found for n >= 3k - 1: k = 3 with n = 8, 9, k = 4 with n = 11, 12 and k = 5 with n = 14, 15, 16 are open. The 77-gon is the smallest counterexample found for n >= 3k - 1, not proved to be the smallest.
- The induction of section 3 uses only the sum of the cube roots of the ears and the induction hypothesis. For k = 3, ..., 12 it stops exactly at N_k. With the harmonic mean of the ears in place of the cube roots the same argument gives only n >= 5k - 1 (and n = 5k - 2 for k = 2, ..., 6).
- Outside, the range n >= 5k - 1 comes from the harmonic mean, and 3k - 2 < n < 5k - 1 is open. The inequality for cube roots has no direct counterpart there, because the triangles over the sides can be infinite. Leaving out non-adjacent sides alone does not give the bound for (n, k) = (7, 2), (8, 2) and (12, 4) (numerical).
- For k = 1 and n = 6, 7 outside, Lemma 11 is not enough: for n = 7 its estimate gives 2 + pi/2 = 3.5707..., the value needed is 3.661....
