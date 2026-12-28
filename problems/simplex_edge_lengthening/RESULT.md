# Result: Lengthening all edges of a simplex

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 2): if every edge of a simplex in R^n grows by t > 0, the new simplex exists and its volume is at least (1 + t/(mean edge))^n times the old one, with equality only for the regular simplex. The source has this for n = 3, by a long computation.
- **Same standing** (Theorem 3): in hyperbolic space the longer simplex always exists and has larger volume. (Proposition 4): on a sphere it can fail to exist; it exists for t <= arcsin(cos^2 r) if the corners lie on a small sphere of angular radius r < pi/2.
- **On the way** (Theorem 1): sharp inequalities between the circumradius, altitudes, volume and inradius of a simplex and of the one with edges d_ij^s, 0 < s < 1. For n = 2, s = 1/2 the one for the area is the Finsler-Hadwiger inequality.
- **By program, in CI, with integers:** the bound of Theorem 2 for every simplex with integer edges in the ranges of result.json (n = 2 to 5).

Every claim is at novelty level `none`: several papers on inequalities for simplices could not be read (STATEMENT.md).

## How it was checked

| What | Command | Time |
| --- | --- | --- |
| 64,290 simplices, in integers | `uv run python problems/simplex_edge_lengthening/verify.py` | 3 s |
| The steps of the proof on random simplices, 40 digits | `uv run python problems/simplex_edge_lengthening/check_lemmas.py` | 4 s |
| Three wrong variants, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 2 good, 15 bad | `uv run conjecture-lab check` | |

## Review

None yet by a different model.

## Dead ends

- Not settled: whether the volume grows on a sphere; a sharp factor in hyperbolic space; the source's Theorem 1.4 (only some edges grow) in higher dimensions.
