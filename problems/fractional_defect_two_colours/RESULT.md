# Result: Two-colourings with fractional defect: outerplanar graphs and rook's graphs

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): D(G, 2) < 2 for every outerplanar graph G. This is Conjecture 1 of arXiv:1702.01442.
- **Written proof, same standing** (Theorem 2): D(K_m [] K_n, 2) < (m + n)/2 - 1 for all odd m, n >= 3 with mn > 9. This is Conjecture 3(b).
- **By program, in CI:** Theorem 1 for all outerplanar graphs with at most 10 vertices, from the 2,055 triangulated polygons, and Theorem 2 for all boards up to 11 x 11, with explicit boards in result.json.

Not treated: Conjectures 3(a) and 4 of the source. Every claim is at novelty level `none`: the page on Conjecture 1 at mathdb.com and other places were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Both finite ranges | `uv run python problems/fractional_defect_two_colours/verify.py` | 1 s |
| Lemmas from the definitions: all connected outerplanar graphs with at most 5 vertices, 400 random ones with 6 to 14, boards | `uv run python problems/fractional_defect_two_colours/check_lemmas.py` | 1 s |
| Three wrong variants of the lemmas, all noticed | `... check_lemmas.py --self-test` | 1 s |
| Controls: 2 good, 17 bad, one of them a board whose largest defect is exactly the bound | `uv run conjecture-lab check` | |

The proof was written and re-derived line by line by account A, on one model. Before the folder was made, separate code tested the colouring on 1,500 random outerplanar graphs with up to 45 vertices.

## Review

None yet by a different model.

## Dead ends

- Conjecture 3(a), the value (m + n - 3)/2 for m + n odd: plain averaging gives a lower bound that is too small by almost 1/2. A local search over boards up to 8 x 5 found no counterexample.
