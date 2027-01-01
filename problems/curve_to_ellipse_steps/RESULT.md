# Result: turning a closed curve into an ellipse by the steps 1 + D^2/(2 pi k)^2

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): a C^infinity closed curve with a straight piece that is run through with constant velocity keeps this piece in every step, so the sequence does not converge, in no order of the steps and in no usual sense. So Schuster's conjecture of 1998 is false for smooth curves.
- **Same standing** (Theorem 2): in the natural order z_m converges, as distributions, exactly if |a_l| <= C |l|^N (1 + sqrt 2)^(-2|l|) for some C, N. So the conjecture is also false for real-analytic curves, and the number e^2 in his Satz 2 may be replaced by (1 + sqrt 2)^2 = 5.828... and by nothing smaller.
- **Same standing** (Theorem 3): an ellipse in its arc-length parameter diverges if the ratio of its axes is below b* = 0.96862..., and converges otherwise.
- **Same standing** (Theorem 4, Corollary 5): the order matters. One fixed order of the steps k = 2, 3, 4, ... works for all real-analytic closed curves. For the classes C(omega), some order works exactly if the class is quasi-analytic.
- **By program, in CI:** for the curve with a_l = 5^(-|l|), an order of 155 steps that keeps all coefficients with |l| >= 2 small, for every l, while the natural order makes one of them larger than 10^10.

Every claim is at novelty level `none`: Google Scholar and MathSciNet were not searched, and a citing book and two works of Carleman were not read, and a three-page note of 1996 with the same title was seen only through a page reader (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2027-01-01.

| What | Command | Time |
| --- | --- | --- |
| The recorded order, with whole numbers | `uv run python problems/curve_to_ellipse_steps/verify.py` | under 1 s |
| The lemmas and formulas of the proof on examples | `uv run python problems/curve_to_ellipse_steps/check_lemmas.py` | 7 s |
| Twelve wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 5 good, 29 bad | `uv run conjecture-lab check` | |

(3), (4) and the identity behind (5) are checked with exact arithmetic for l <= 90. The other checks use floating-point numbers and are evidence only. PROOF.md, section 6, lists what no program reaches. Every step was derived twice, with separate programs, on the same model family.

## Review

None yet by a different model.

## Dead ends and limits

- Theorem 1 says nothing about real-analytic curves, because such a curve with a straight piece is not closed. Theorem 2 is needed for them.
- The order of Theorem 4 is not a usable procedure: its first block already contains numbers with more than 2000 digits (PROOF.md, remark 2).
- Not settled: whether there is an order that works for all real-analytic curves and can be written down simply.
